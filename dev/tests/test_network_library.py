"""A library on a network drive (moonglade/catalog_work.py, 2026-12-11): the Mac works on its own
copy of the catalog and saves it back.

What is held here is the owner's data: the library's catalog is only ever replaced whole, only
while it is the one this Mac started from, and a change is never lost to a crash, a dropped drive
or another computer. `drive` stands in for the network: an ordinary folder that is_network()
calls one."""
import os
import sqlite3
import subprocess
import sys
import textwrap

import pytest

from moonglade import catalog, catalog_work, gallery, mac, paths
from tests.conftest import REPO_ROOT

pytestmark = pytest.mark.skipif(catalog_work.fcntl is None, reason="a working copy is for the Mac")


def _rows(db):
    con = sqlite3.connect(str(db))
    try:
        return dict(con.execute("SELECT media_id, rating FROM catalog"))
    finally:
        con.close()


def _rate(db, mid, rating):
    """A change made straight in one file: what another computer does to the library."""
    con = sqlite3.connect(str(db))
    con.execute("UPDATE catalog SET rating=? WHERE media_id=?", (rating, mid))
    con.commit()
    con.close()


@pytest.fixture
def drive(tmp_path, monkeypatch):
    lib = tmp_path / "drive" / "pixai_backup"
    lib.mkdir(parents=True)
    db = lib / "catalog.db"
    catalog.save_catalog(db, [{"media_id": "m1", "rating": "1"}, {"media_id": "m2", "rating": "2"}])
    local = tmp_path / "local"
    monkeypatch.setattr(paths, "local_dir", lambda: local)
    monkeypatch.setattr(catalog_work, "is_network", lambda folder: True)
    monkeypatch.setattr(catalog_work, "_WORKS", {})
    monkeypatch.setattr(catalog_work, "TICK_S", 3600)       # the tests do the looking
    monkeypatch.setattr(catalog_work.time, "sleep", lambda s: None)
    yield db
    for w in catalog_work._WORKS.values():
        if w is not None:
            _let_go(w)
            w._finished = True


def _let_go(work):
    """What the end of a process does to its locks."""
    work._stop.set()
    for name in ("_using", "_keeping"):
        f = getattr(work, name)
        if f is not None:
            f.close()
            setattr(work, name, None)


def _work(db):
    catalog_work.path_for(db)
    return catalog_work._WORKS[str(db)]


def _restart(db):
    """This process's Moonglade ended without a last save, and a new one starts."""
    old = catalog_work._WORKS.pop(str(db))
    _let_go(old)
    old._finished = True
    return _work(db)


def _change(db, mid, rating):
    """A change made in Moonglade."""
    with catalog.catalog(db) as con:
        con.execute("UPDATE catalog SET rating=? WHERE media_id=?", (rating, mid))
        con.commit()


def test_a_library_on_this_computer_is_opened_directly(tmp_path, monkeypatch):
    monkeypatch.setattr(catalog_work, "_WORKS", {})
    monkeypatch.setattr(paths, "local_dir", lambda: tmp_path / "local")
    db = tmp_path / "catalog.db"
    catalog.save_catalog(db, [{"media_id": "m1"}])
    assert catalog_work.path_for(db) == db
    assert not (tmp_path / "local").exists()
    assert not catalog_work.is_network(tmp_path)


def test_changes_stay_on_the_mac_until_saved_then_reach_the_library(drive):
    _change(drive, "m1", "5")
    assert catalog.load_catalog(drive)[0]["rating"] == "5"
    assert _rows(drive)["m1"] == "1"
    w = _work(drive)
    assert w.unsaved() and w.save()
    assert _rows(drive) == {"m1": "5", "m2": "2"} and not w.unsaved()
    assert _rows(w.dir / "previous.db")["m1"] == "1"         # as it was before, even the first time
    assert sorted(p.name for p in drive.parent.iterdir()) == ["catalog.db"]
    _change(drive, "m2", "4")                                # and again, from the new base
    assert w.save() and _rows(drive) == {"m1": "5", "m2": "4"}


def test_a_library_changed_elsewhere_is_never_overwritten(drive):
    _change(drive, "m1", "5")
    _rate(drive, "m2", "9")
    before = drive.read_bytes()
    with pytest.raises(catalog_work.Conflict):
        _work(drive).save()
    assert drive.read_bytes() == before and _rows(_work(drive).db)["m1"] == "5"


def test_a_change_during_the_save_itself_stops_it(drive, monkeypatch):
    _change(drive, "m1", "5")
    w, real = _work(drive), catalog_work._sha

    def meanwhile(path):
        _rate(drive, "m2", "9")
        return real(path)
    monkeypatch.setattr(catalog_work, "_sha", meanwhile)
    with pytest.raises(catalog_work.Conflict):
        w.save()
    assert _rows(drive) == {"m1": "1", "m2": "9"}
    assert sorted(p.name for p in drive.parent.iterdir()) == ["catalog.db"]


def test_two_computers_saving_the_same_number_of_times_are_still_told_apart(drive):
    """SQLite's backup starts every copy's commit counter at 1: without _count_on a saved catalog
    could carry the very stamp it replaced."""
    w = _work(drive)
    stamps = [catalog_work._stamp(drive)]
    for n in "345":
        _change(drive, "m1", n)
        assert w.save()
        stamps.append(catalog_work._stamp(drive))
    assert len(set(stamps)) == 4


def test_a_crash_before_the_save_loses_nothing(drive):
    _change(drive, "m1", "5")
    w = _restart(drive)
    assert w.unsaved() and catalog.load_catalog(drive)[0]["rating"] == "5"
    assert w.save() and _rows(drive)["m1"] == "5"


def test_a_crash_after_the_library_got_it_is_not_a_conflict(drive, monkeypatch):
    _change(drive, "m1", "5")
    w, real = _work(drive), catalog_work.Work._write_state

    def dies(self, **c):
        if "saved_at" in c:
            raise SystemExit
        return real(self, **c)
    monkeypatch.setattr(catalog_work.Work, "_write_state", dies)
    with pytest.raises(SystemExit):
        w.save()
    monkeypatch.setattr(catalog_work.Work, "_write_state", real)
    assert not _restart(drive).unsaved() and _rows(drive)["m1"] == "5"


def test_a_process_killed_mid_change_leaves_a_whole_catalog(drive):
    """A real process, killed inside a write with its journal on disk: the next one rolls it back
    and keeps what was committed."""
    w = _work(drive)
    code = textwrap.dedent("""
        import os, signal, sqlite3, sys
        con = sqlite3.connect(sys.argv[1], isolation_level=None)
        con.execute("UPDATE catalog SET rating='5' WHERE media_id='m1'")
        con.execute("PRAGMA cache_size=1")
        con.execute("BEGIN IMMEDIATE")
        con.execute("UPDATE catalog SET rating='7'")
        con.execute("CREATE TABLE filler AS WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i+1 "
                    "FROM n WHERE i<20000) SELECT i, hex(randomblob(50)) h FROM n")
        os.kill(os.getpid(), signal.SIGKILL)
    """)
    subprocess.run([sys.executable, "-c", code, str(w.db)], cwd=str(REPO_ROOT))
    assert os.path.getsize(str(w.db) + "-journal") > 0
    w = _restart(drive)
    assert w.save() and _rows(drive) == {"m1": "5", "m2": "2"}


def test_a_dropped_drive_keeps_the_changes_and_saves_when_it_is_back(drive):
    _change(drive, "m1", "5")
    w, away = _work(drive), drive.parent.with_name("away")
    drive.parent.rename(away)
    w.tick(0)
    w.tick(30)                                               # quiet long enough: tries, can't
    assert w.problem is None and w.unsaved()
    _change(drive, "m2", "4")                                # Moonglade goes on working
    w.tick(700)
    w.tick(800)
    assert w.problem == "unsaved" and "safe on this Mac" in catalog_work.notice()[1]
    away.rename(drive.parent)
    w.tick(900)
    assert w.problem is None and _rows(drive) == {"m1": "5", "m2": "4"}


def test_the_saver_waits_for_quiet_but_not_for_ever(drive, monkeypatch):
    w, saves = _work(drive), []
    monkeypatch.setattr(w, "save", lambda: saves.append(1))
    for n in range(40):                                      # a sync writing every ten seconds
        _change(drive, "m1", str(n))
        w.tick(n * 10)
        if saves:
            break
    assert n * 10 == catalog_work.SAVE_AT_LATEST_S
    saves.clear()
    _change(drive, "m1", "x")
    w.tick(1000)
    w.tick(1010)
    assert not saves
    w.tick(1020)
    assert saves


def test_changes_made_elsewhere_are_picked_up_at_the_next_start_and_said_meanwhile(drive):
    w = _work(drive)
    w.tick(0)
    assert w.problem is None and catalog_work.notice() is None
    _rate(drive, "m2", "9")
    w.tick(100)
    assert w.problem == "newer" and "Restart" in catalog_work.notice()[1]
    assert _rows(_restart(drive).db)["m2"] == "9"


def test_a_copy_another_process_is_using_is_never_swapped(drive):
    first = _work(drive)
    _rate(drive, "m2", "9")
    second = catalog_work.Work(drive)
    second.open()
    assert _rows(second.db)["m2"] == "2"                     # the same file `first` has open
    assert first._own() and not second._own()                # and one saver
    _let_go(second)


def test_an_unfinished_write_on_the_library_is_not_copied(drive):
    journal = drive.with_name("catalog.db-journal")
    journal.write_bytes(b"half a write")
    with pytest.raises(catalog_work.CatalogWorkError, match="being changed by another computer"):
        catalog_work.path_for(drive)
    journal.unlink()
    assert catalog_work.path_for(drive) != drive


def test_stopping_saves(drive):
    _change(drive, "m1", "5")
    catalog_work.finish()
    assert _rows(drive)["m1"] == "5"


@pytest.mark.parametrize("pick, m1, m2, kept", [("Use the library's", "1", "9", "kept-mac-"),
                                                ("Use this Mac's", "5", "2", "kept-library-")])
def test_the_person_chooses_after_a_conflict_and_the_other_is_kept(drive, monkeypatch, pick, m1,
                                                                   m2, kept):
    _change(drive, "m1", "5")
    _rate(drive, "m2", "9")
    old = catalog_work._WORKS.pop(str(drive))
    _let_go(old)
    old._finished = True
    monkeypatch.setattr(mac, "dialog", lambda *a, **k: "Not now")
    assert "Nothing was overwritten" in gallery._ready_catalog(drive)
    monkeypatch.setattr(mac, "dialog", lambda *a, **k: pick)
    assert gallery._ready_catalog(drive) == ""
    w = _work(drive)
    assert len(list(w.dir.glob(kept + "*.db"))) == 1
    w.save()
    assert _rows(drive) == {"m1": m1, "m2": m2}


def test_every_tab_is_told_and_the_notice_goes_when_it_is_over(drive):
    w = _work(drive)
    w.problem = "conflict"
    said = gallery.server_notice(local=False)
    assert "nothing was overwritten" in said["msg"] and "fix" not in said
    w.problem = None
    assert gallery.server_notice(local=False) is None
