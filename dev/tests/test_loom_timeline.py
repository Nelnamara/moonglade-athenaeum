"""The Loom's "Timeline for iMovie" export: moonglade/loom_timeline.py and POST
/api/loom/export-timeline.

The shape pinned here is the one iMovie 10.4.4 was seen to open (the owner's Mac, 2026-12-26):
FCPXML 1.10, one asset per shot, clips addressed relative to the file, a marker on every shot,
every time a whole number of frames. Neither ffprobe nor iMovie is needed: the measurements are
handed in.
"""
import io
import xml.etree.ElementTree as ET
import zipfile
from fractions import Fraction
from urllib.parse import unquote

import pytest

from moonglade import loom_timeline as tl
from moonglade import media_tools as media_tools_mod
from moonglade import paths as _paths
from tests.test_loom_p_routes import FLAC, OGG, _other, _upload, clips, rig, traps  # noqa: F401 (fixtures)


def clip(w=1248, h=700, rate=30, frames=900, audio=True, **kw):
    return {"w": w, "h": h, "rate": Fraction(rate), "frames": frames, "audio": audio,
            "audio_rate": 44100, "audio_channels": 2, **kw}


def shot(i, c=None, total=9, title="", **kw):
    label, stem = tl.shot_names(i, total, "A·%02d" % i, title)
    return {"label": label, "file": stem + ".mp4", "act": "Act 1 — Setup", "clip": c or clip(),
            "tin": 0, "tout": None, "crop": None, "own_audio": False, **kw}


def secs(t):
    return Fraction(t[:-1])


def read(shots, music=None, name="Moonwell"):
    root = ET.fromstring(tl.build_fcpxml(name, shots, music).split("<!DOCTYPE fcpxml>")[1])
    return root, root.findall(".//spine/asset-clip")


MUSIC = {"label": "Elune", "file": "Music.mp3", "db": -8, "info": {"dur": 200.0, "rate": 44100, "channels": 2}}


# ---- names ------------------------------------------------------------------------------------

@pytest.mark.parametrize("args,label,stem", [
    ((4, 34, "A·04", ""), "04_A04", "04_A04"),                       # unnamed: still told apart
    ((1, 34, "A·01", "Establishing shot"), "01_A01_Establishing shot", "01_A01_Establishing shot"),
    ((7, 120, "B·02", "x"), "007_B02_x", "007_B02_x"),               # the numbers keep sorting
    ((1, 3, "A·01", "Crème — ☾"), "01_A01_Crème — ☾", "01_A01_Creme"),
    ((1, 3, "A·01", "☾☾"), "01_A01_☾☾", "01_A01"),
    ((1, 3, "../..", "../../etc/passwd\r\n"), "01_SHOT_../../etc/passwd", "01_SHOT_etcpasswd"),
    ((1, 3, "A·01", "a\x00b\ud800c"), "01_A01_a b c", "01_A01_a b c"),
])
def test_every_shot_is_named_by_its_place_and_code(args, label, stem):
    assert tl.shot_names(*args) == (label, stem)


# ---- frames -----------------------------------------------------------------------------------

def test_a_trim_becomes_whole_frames_inside_the_clip():
    r = Fraction(30)
    assert tl.shot_frames(0, None, clip(), r) == (0, 900)
    assert tl.shot_frames(0, 12.942410146310433, clip(), r) == (0, 388)
    assert tl.shot_frames(18.820769, 24.007037, clip(), r) == (565, 155)
    assert tl.shot_frames(0, 99, clip(), r) == (0, 900)              # an out past the end
    assert tl.shot_frames(50, None, clip(), r) == (899, 1)           # an in past the end: never empty
    assert tl.shot_frames(5, 2, clip(), r) == (150, 1)


def test_a_clip_of_another_rate_never_asks_for_a_frame_it_does_not_have():
    for rate, frames in ((24, 121), (16, 81), (32, 161), (Fraction(30000, 1001), 100)):
        c = clip(rate=rate, frames=frames)
        for tin in (0, 0.4, 1.03, 2.77):
            first, n = tl.shot_frames(tin, None, c, Fraction(30))
            assert Fraction(first) / c["rate"] + Fraction(n, 30) <= Fraction(frames) / c["rate"]


def test_the_project_takes_the_rate_most_shots_have():
    f = Fraction
    assert tl.cut_rate([f(24), f(30), f(30)]) == 30
    assert tl.cut_rate([f(24), f(30)]) == 24
    assert tl.cut_rate([f(16), f(16), f(24)]) == 24                  # 16 is no project rate
    assert tl.cut_rate([f(32)]) == 30


# ---- the file ---------------------------------------------------------------------------------

def test_shots_meet_exactly_and_the_sequence_is_their_sum():
    shots = [shot(1), shot(2, tout=12.942), shot(3, clip(rate=24, frames=121), tin=0.4), shot(4)]
    root, spine = read(shots)
    at = Fraction(0)
    for c in spine:
        assert secs(c.get("offset")) == at
        assert (secs(c.get("duration")) * 30).denominator == 1
        at += secs(c.get("duration"))
    assert secs(root.find(".//sequence").get("duration")) == at
    assert root.get("version") == "1.10"


def test_each_shot_has_its_own_clip_beside_the_file_and_a_marker_that_names_it():
    root, spine = read([shot(1, title="Night & <day>"), shot(2, act="")])
    assets = {a.get("id"): a for a in root.iter("asset")}
    srcs = [assets[c.get("ref")].find("media-rep").get("src") for c in spine]
    assert [unquote(s) for s in srcs] == ["./Clips/01_A01_Night day.mp4", "./Clips/02_A02.mp4"]
    assert " " not in srcs[0]
    assert [c.get("name") for c in spine] == ["01_A01_Night & <day>", "02_A02"]
    marks = [c.findall("marker") for c in spine]
    assert [len(m) for m in marks] == [1, 1]
    assert [m[0].get("value") for m in marks] == ["01_A01_Night & <day> · Act 1 — Setup", "02_A02"]


def test_a_marker_sits_on_the_first_frame_shown():
    _root, spine = read([shot(1, tin=5, tout=9)])
    assert spine[0].get("start") == spine[0].find("marker").get("start") == "150/30s"


def test_a_near_wide_clip_fills_the_frame_and_other_shapes_show_whole():
    _root, spine = read([shot(1), shot(2, clip(786, 1056)), shot(3, clip(1376, 1376))])
    assert [c.find("adjust-conform") is not None for c in spine] == [True, False, False]


def test_a_crop_is_given_in_percent_of_the_clips_height():
    _root, spine = read([shot(1, clip(1600, 800), crop={"x": 0.25, "y": 0.1, "w": 0.5, "h": 0.6})])
    r = spine[0].find("adjust-crop/crop-rect")
    assert [float(r.get(k)) for k in ("left", "top", "right", "bottom")] == pytest.approx([50, 10, 50, 30])
    assert spine[0].find("adjust-conform") is None


def test_a_silent_clip_claims_no_sound():
    root, _ = read([shot(1, clip(audio=False)), shot(2)])
    assert [a.get("hasAudio") for a in root.iter("asset")] == [None, "1"]


# ---- the music --------------------------------------------------------------------------------

def _music(shots, **kw):
    root, spine = read(shots, {**MUSIC, **kw})
    m = spine[0].find("asset-clip")
    return root, spine, m, m.find("adjust-volume")


def test_the_music_runs_under_the_cut_at_its_level_with_the_loom_s_fades():
    root, spine, m, vol = _music([shot(1, tin=2), shot(2)])
    assert m.get("lane") == "-1" and m.get("offset") == spine[0].get("start")
    assert secs(m.get("duration")) == 58                              # cut to the cut
    assert vol.get("amount") == "-8dB"
    assert secs(vol.find(".//fadeIn").get("duration")) == 2 and secs(vol.find(".//fadeOut").get("duration")) == 3
    assert vol.find(".//keyframe") is None
    src = [a for a in root.iter("asset") if a.get("id") == "music"][0].find("media-rep").get("src")
    assert src == "./Music/Music.mp3"
    kinds = [c.tag for c in spine[0]]
    assert kinds.index("asset-clip") < kinds.index("marker")          # the order the format demands


def test_short_music_ends_where_it_ends():
    _r, _s, m, vol = _music([shot(1), shot(2)], info={"dur": 4.0, "rate": 48000, "channels": 2})
    assert secs(m.get("duration")) == 4
    assert secs(vol.find(".//fadeOut").get("duration")) == 2


def test_music_under_nothing_but_sounding_shots_sits_at_the_lower_level():
    _r, _s, _m, vol = _music([shot(1, own_audio=True), shot(2, own_audio=True)])
    assert vol.get("amount") == "-20dB" and vol.find(".//keyframe") is None


def test_music_dips_under_a_sounding_shot_only():
    _r, _s, _m, vol = _music([shot(1), shot(2, own_audio=True), shot(3)])
    keys = [(float(secs(k.get("time"))), k.get("value")) for k in vol.iter("keyframe")]
    assert [v for _t, v in keys] == ["-8dB", "-20dB", "-20dB", "-8dB"]
    assert keys[1][0] == 30 and keys[2][0] == 60
    assert [t for t, _v in keys] == sorted({t for t, _v in keys})
    _r, _s, _m, vol = _music([shot(1, own_audio=True), shot(2)])
    first = next(vol.iter("keyframe"))
    assert (first.get("time"), first.get("value")) == ("0s", "-20dB")


# ---- the route --------------------------------------------------------------------------------

@pytest.fixture
def measured(monkeypatch):
    monkeypatch.setattr(media_tools_mod, "ffprobe_path", lambda: "/x/ffprobe")
    monkeypatch.setattr(tl, "probe_clip", lambda p: clip())
    monkeypatch.setattr(tl, "probe_music", lambda p: {"dur": 90.0, "rate": 44100, "channels": 2})


def _body(cli, **kw):
    return {"csrf": cli.csrf, "name": "Moonwell · ep 1", "shots": [
        {"mid": "7001", "code": "A·01", "title": "Opening", "act": "Act 1", "in": 0, "out": None, "crop": None, "own_audio": False},
        {"mid": "7001", "code": "A·02", "title": "", "act": "Act 1", "in": 1, "out": 3.5, "crop": None, "own_audio": True},
        {"mid": "7002", "code": "B·01", "title": "", "act": "Act 2", "in": 0, "out": None, "crop": None, "own_audio": True}], **kw}


def _post(cli, **kw):
    return cli.post("/api/loom/export-timeline", json=_body(cli, **kw))


def _zip(r):
    assert r.status_code == 200, r.data[:200]
    return zipfile.ZipFile(io.BytesIO(r.data))


def test_the_zip_holds_the_timeline_and_every_clip_it_names(clips, measured):  # noqa: F811
    r = _post(clips["cli"])
    z = _zip(r)
    assert sorted(z.namelist()) == ["Clips/01_A01_Opening.mp4", "Clips/02_A02.mp4", "Clips/03_B01.mp4",
                                    "How to open this.txt", "Moonwell  ep 1.fcpxml"]
    assert r.headers["Content-Disposition"] == 'attachment; filename="Moonwell  ep 1 for iMovie.zip"'
    assert r.headers["X-Timeline-Missing-Count"] == "0"
    root = ET.fromstring(z.read("Moonwell  ep 1.fcpxml").split(b"<!DOCTYPE fcpxml>")[1].decode())
    assert {unquote(m.get("src")) for m in root.iter("media-rep")} == {"./" + n for n in z.namelist() if n.startswith("Clips/")}
    assert root.find(".//project").get("name") == "Moonwell · ep 1"
    assert z.read("Clips/03_B01.mp4").endswith(b"clip-two"), "the clip itself, untouched"
    assert clips["traps"] == []


def test_a_clip_that_is_not_here_is_named_and_the_rest_still_export(clips, measured):  # noqa: F811
    b = _body(clips["cli"])
    b["shots"][1]["mid"] = "7003"                                     # a download that did not finish
    r = clips["cli"].post("/api/loom/export-timeline", json=b)
    z = _zip(r)
    assert "Clips/02_A02.mp4" not in z.namelist() and "02_A02" in z.read("MISSING.txt").decode()
    assert "02_A02" not in z.read("Moonwell  ep 1.fcpxml").decode()
    assert r.headers["X-Timeline-Missing-Count"] == "1"


def test_a_clip_that_cannot_be_measured_is_left_out(clips, measured, monkeypatch):  # noqa: F811
    monkeypatch.setattr(tl, "probe_clip", lambda p: None if "7002" in str(p) else clip())
    z = _zip(_post(clips["cli"]))
    assert "03_B01" in z.read("MISSING.txt").decode()
    monkeypatch.setattr(tl, "probe_clip", lambda p: None)
    assert _post(clips["cli"]).status_code == 400


def test_the_music_rides_along_from_the_callers_folder_only(clips, measured, monkeypatch):  # noqa: F811
    cli = clips["cli"]
    bed = _upload(cli, FLAC).get_json()["file"]
    made = []

    def ffmpeg(args, *, timeout, input=None):
        made.append(args)
        with open(args[-1], "wb") as fh:
            fh.write(b"m4a")
        return media_tools_mod.ToolResult(True, 0, "", "", False)
    monkeypatch.setattr(media_tools_mod, "run_ffmpeg", ffmpeg)
    z = _zip(_post(cli, bed={"file": bed, "name": "Elune theme.flac", "db": -8}))
    assert z.read("Music/Music.m4a") == b"m4a" and len(made) == 1, "iMovie doesn't read flac: converted"
    assert 'name="Elune theme"' in z.read("Moonwell  ep 1.fcpxml").decode()
    assert not list((_paths.loom_root(clips["tmp"]) / "_exports").glob("*.m4a"))
    theirs = _upload(_other(clips["app"]), OGG).get_json()["file"]
    assert _post(cli, bed={"file": theirs, "name": "x", "db": -8}).status_code == 400
    assert _post(cli, bed={"file": "../../catalog.db", "name": "x", "db": -8}).status_code == 400


def test_music_that_cannot_be_converted_is_named_and_the_cut_still_exports(clips, measured, monkeypatch):  # noqa: F811
    bed = _upload(clips["cli"], FLAC).get_json()["file"]
    monkeypatch.setattr(media_tools_mod, "run_ffmpeg",
                        lambda a, *, timeout, input=None: media_tools_mod.ToolResult(False, 1, "", "no", False))
    z = _zip(_post(clips["cli"], bed={"file": bed, "name": "Elune.flac", "db": -8}))
    assert "Music: Elune" in z.read("MISSING.txt").decode()
    assert not [n for n in z.namelist() if n.startswith("Music/")]


@pytest.mark.parametrize("bad", [{"mid": "../7001"}, {"mid": ""}, {"in": "x"}, {"out": "nan"}, {"in": float("inf")},
                                 {"crop": {"x": "a"}}])
def test_a_shot_that_does_not_read_is_refused(clips, measured, bad):  # noqa: F811
    b = _body(clips["cli"])
    b["shots"][0].update(bad)
    assert clips["cli"].post("/api/loom/export-timeline", json=b).status_code == 400


def test_the_door(clips, measured, monkeypatch):  # noqa: F811
    cli = clips["cli"]
    assert _post(cli, csrf="nope").status_code == 403
    assert _post(cli, shots=[]).status_code == 400
    assert _post(cli, shots=["x"]).status_code == 400
    assert clips["app"].test_client().post("/api/loom/export-timeline", json=_body(cli)).status_code in (302, 401, 403)
    monkeypatch.setattr(media_tools_mod, "ffprobe_path", lambda: "")
    r = _post(cli)
    assert r.status_code == 400 and "ffprobe" in r.get_json()["error"]


def test_the_zip_is_deleted_once_the_download_closes(clips, measured):  # noqa: F811
    r = clips["cli"].post("/api/loom/export-timeline", json=_body(clips["cli"]), buffered=True)
    assert r.status_code == 200
    r.close()
    assert not list((_paths.loom_root(clips["tmp"]) / "_exports").iterdir())
