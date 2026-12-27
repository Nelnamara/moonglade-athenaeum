"""A picture PixAI fails to serve once must not stay out of the library (2026-12-25).

The owner's first Sync onto a NAS met two 503s in 35,000 pictures. resolve_media asked once,
so each became a catalog row without a file; and because that same walk reached the end of
history, every later Sync would stop at the newest known pages and never return for them.

Two halves, both held here: resolve_media asks again after a failure that may pass, and every
download run ends by going back for the rows that still have no file.
"""
from types import SimpleNamespace

import pytest
import requests

from moonglade import backup as core
from moonglade import history as history_mod
from moonglade import media_fetch as media_fetch_mod
from moonglade import sync as sync_mod
from moonglade.catalog import CATALOG_FIELDS, load_catalog, save_catalog
from tests.conftest import record_own_sleeps


# ---------------------------------------------------------------------------
# resolve_media asks again, but only when asking again can help
# ---------------------------------------------------------------------------

class _Answer:
    def __init__(self, status):
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError("{} error".format(self.status_code), response=self)

    def json(self):
        return {"urls": [{"variant": "PUBLIC", "url": "http://x/full"}],
                "width": 8, "height": 8, "type": "IMAGE"}


class _Session:
    """Answers with the given statuses (or raises the given exceptions), in order."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.asked = 0

    def get(self, url, **kw):
        self.asked += 1
        a = self.answers.pop(0)
        if isinstance(a, Exception):
            raise a
        return _Answer(a)


@pytest.mark.parametrize("trouble", [503, 429, 408, requests.ConnectionError("reset"),
                                     requests.Timeout("slow")],
                         ids=["503", "429", "408", "dropped", "timeout"])
def test_a_passing_failure_is_asked_again(monkeypatch, trouble):
    naps = record_own_sleeps(monkeypatch)
    s = _Session(trouble, 200)
    url, info = media_fetch_mod.resolve_media(s, "m1")
    assert url == "http://x/full" and info["width"] == 8
    assert s.asked == 2 and naps == [1]


def test_it_gives_up_softly_after_three_tries(monkeypatch):
    naps = record_own_sleeps(monkeypatch)
    s = _Session(503, 503, 503)
    assert media_fetch_mod.resolve_media(s, "m1") == (None, {})
    assert s.asked == 3 and naps == [1, 2]


@pytest.mark.parametrize("answer", [404, 403, requests.exceptions.SSLError("bad cert")],
                         ids=["404", "403", "tls"])
def test_a_real_answer_is_not_asked_again(monkeypatch, answer):
    naps = record_own_sleeps(monkeypatch)
    s = _Session(answer)
    assert media_fetch_mod.resolve_media(s, "m1") == (None, {})
    assert s.asked == 1 and naps == []


def test_the_broken_files_fix_still_asks_once(monkeypatch):
    from moonglade import integrity
    record_own_sleeps(monkeypatch)
    s = _Session(503, 200)
    assert integrity._full_size_url(core, s, {"is_video": ""}, "m1") == (None, "no_file")
    assert s.asked == 1


# ---------------------------------------------------------------------------
# The last step of a run: go back for the rows without a file
# ---------------------------------------------------------------------------

def _row(mid, **kw):
    r = {f: "" for f in CATALOG_FIELDS}
    r.update(media_id=mid, task_id="t_" + mid, prompt_preview="p", status="completed",
             created_at="2026-06-10T19:05:38Z")
    r.update(kw)
    return r


def _args(out, workers, **kw):
    base = dict(
        out=str(out), token="t", page_size=20, max=0, delay=0, workers=workers,
        name_length=40, name_sep="_", convert=None, jpeg_quality=92, jpeg_bg="white",
        keep_webp=False, collect_only=False, full_meta=False, update=True, update_grace=2)
    base.update(kw)
    return SimpleNamespace(**base)


def _pages(mids):
    """One task a page, newest first. Returns a gql stand-in and the list of pages it served."""
    served = []

    def gql(session, variables, *a, **k):
        i = len(served)
        served.append(mids[i])
        return {"user": {"taskSummaries": {
            "edges": [{"node": {"id": "t_" + mids[i], "mediaId": mids[i], "batchMediaIds": [],
                                "createdAt": "2026-06-10T19:05:38", "promptsPreview": "p",
                                "status": "ok"}}],
            "pageInfo": {"hasPreviousPage": i + 1 < len(mids), "startCursor": str(i)}}}}
    return gql, served


@pytest.fixture
def pixai(monkeypatch):
    """A PixAI that serves everything except the ids in `down`. `asked` lists every id asked."""
    p = SimpleNamespace(down=set(), asked=[], down_once=set())

    def resolve(session, mid):
        p.asked.append(mid)
        if mid in p.down_once:
            p.down_once.discard(mid)
            return None, {}
        if mid in p.down:
            return None, {}
        return "http://x/" + mid, {"width": 8, "height": 9}

    def download(session, url, stem, **kw):
        dest = stem.with_name(stem.name + ".webp")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"img")
        return "ok", dest

    monkeypatch.setattr(core, "_make_session", lambda *a, **k: SimpleNamespace())
    monkeypatch.setattr(core, "_quick_count", lambda *a, **k: 0)
    monkeypatch.setattr(media_fetch_mod, "page_variables", lambda *a, **k: {})
    monkeypatch.setattr(core._pixai_client, "_client_of",
                        lambda s: SimpleNamespace(user_id="u1"))
    monkeypatch.setattr(media_fetch_mod, "resolve_media", resolve)
    monkeypatch.setattr(media_fetch_mod, "download", download)
    return p


def _library(tmp_path, *rows):
    """A library whose walk has reached the end, with n1 and n2 (the two newest pages) here."""
    img = tmp_path / "images"
    img.mkdir()
    for mid in ("n1", "n2"):
        (img / "p_t_{0}_{0}.webp".format(mid)).write_bytes(b"img")
    db = tmp_path / "catalog.db"
    save_catalog(db, [_row(m, filename="p_t_{0}_{0}.webp".format(m)) for m in ("n1", "n2")]
                 + list(rows))
    sync_mod.mark_walk_end_reached(tmp_path)
    return db


def _by_id(db):
    return {r["media_id"]: r for r in load_catalog(db)}


@pytest.mark.parametrize("workers", [1, 4], ids=["serial", "parallel"])
def test_a_sync_that_stops_early_still_goes_back_for_an_old_gap(
        tmp_path, monkeypatch, pixai, workers, capsys):
    db = _library(tmp_path, _row("old", rating="5", collections="Keepers"))
    gql, served = _pages(["n1", "n2", "x3", "old"])
    monkeypatch.setattr(history_mod, "gql", gql)

    dl = sync_mod.run_download(_args(tmp_path, workers))

    assert served == ["n1", "n2"] and dl["stopped_early"], "the early stop itself must stand"
    row = _by_id(db)["old"]
    assert (tmp_path / "images" / row["filename"]).is_file()
    assert (row["url"], row["width"], row["height"]) == ("http://x/old", "8", "9")
    assert (row["rating"], row["collections"]) == ("5", "Keepers")
    assert (dl["ok"], dl["missing"], dl["fail"]) == (1, 0, 0)
    assert pixai.asked == ["old"]
    assert "Went back: 1 fetched, 0 still not available." in capsys.readouterr().out


@pytest.mark.parametrize("workers", [1, 4], ids=["serial", "parallel"])
def test_a_miss_in_this_run_is_fetched_before_it_ends(tmp_path, monkeypatch, pixai, workers):
    db = _library(tmp_path)
    pixai.down_once = {"new"}
    gql, _served = _pages(["new", "n1", "n2"])
    monkeypatch.setattr(history_mod, "gql", gql)

    dl = sync_mod.run_download(_args(tmp_path, workers))

    assert _by_id(db)["new"]["filename"]
    assert pixai.asked == ["new", "new"]
    assert (dl["ok"], dl["missing"], dl["fail"]) == (1, 0, 0), "counted once, as fetched"


def test_a_picture_still_out_is_counted_once_and_asked_for_again_next_time(
        tmp_path, monkeypatch, pixai, capsys):
    db = _library(tmp_path)
    pixai.down = {"new"}
    gql, _s = _pages(["new", "n1", "n2"])
    monkeypatch.setattr(history_mod, "gql", gql)
    dl = sync_mod.run_download(_args(tmp_path, 4))
    assert (dl["ok"], dl["missing"]) == (0, 1)
    assert _by_id(db)["new"]["filename"] == ""
    assert "1 still not available (the next Sync asks again)" in capsys.readouterr().out

    pixai.down = set()
    gql, _s = _pages(["n1", "n2", "new"])       # by now it is behind the early stop
    monkeypatch.setattr(history_mod, "gql", gql)
    assert sync_mod.run_download(_args(tmp_path, 4))["ok"] == 1
    assert _by_id(db)["new"]["filename"]


def test_it_leaves_alone_what_is_not_a_gap(tmp_path, monkeypatch, pixai, capsys):
    """A video belongs to --sync-videos; a picture PixAI no longer has cannot be fetched."""
    _library(tmp_path, _row("vid", is_video="1"), _row("gone", deleted_remote="1"),
             _row("dropped", cloud_deleted_at="2026-11-19T00:00:00Z"))
    gql, _s = _pages(["n1", "n2"])
    monkeypatch.setattr(history_mod, "gql", gql)
    sync_mod.run_download(_args(tmp_path, 4))
    assert pixai.asked == []
    assert "Going back" not in capsys.readouterr().out


@pytest.mark.parametrize("told", [{"max": 1}, {"collect_only": True}], ids=["max", "collect-only"])
def test_a_run_told_to_do_less_does_not_go_back(tmp_path, monkeypatch, pixai, told):
    db = _library(tmp_path, _row("old"))
    gql, _s = _pages(["n1", "n2"])
    monkeypatch.setattr(history_mod, "gql", gql)
    sync_mod.run_download(_args(tmp_path, 1, **told))
    assert "old" not in pixai.asked and _by_id(db)["old"]["filename"] == ""


def test_a_row_deleted_while_it_was_being_fetched_does_not_come_back(
        tmp_path, monkeypatch, pixai):
    from moonglade.catalog import delete_from_catalog
    db = _library(tmp_path, _row("old"))
    gql, _s = _pages(["n1", "n2"])
    monkeypatch.setattr(history_mod, "gql", gql)
    real = media_fetch_mod.resolve_media

    def resolve(session, mid):
        delete_from_catalog(db, mid)
        return real(session, mid)
    monkeypatch.setattr(media_fetch_mod, "resolve_media", resolve)
    sync_mod.run_download(_args(tmp_path, 4))
    assert "old" not in _by_id(db)
