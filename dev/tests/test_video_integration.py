"""3.24 integration pins across the lanes: the Python and JavaScript length tables agree, the
reference + output limit is PixAI's (raw clip seconds, quarter-second slack), a template's 30 s
engine leaves the room PixAI's form leaves, and a private send on an engine PixAI marks
`supportsPrivateMode: false` is refused before anything is priced or sent."""
import json
import pathlib
import re
import sys
import types

import pytest

import moonglade
from moonglade import gen_params as gp
from moonglade import gen_road
from moonglade.backup import LocalRefusal

ROOT = pathlib.Path(__file__).resolve().parents[2]
CORE_JS = (ROOT / "gallery" / "src" / "gen" / "videoDrawerCore.js").read_text(encoding="utf-8")


def _js_object(name):
    m = re.search(r"export const " + name + r" = (\{.*?\n?\});", CORE_JS, re.S)
    assert m, name
    src = m.group(1)
    src = re.sub(r"([{,]\s*)(stops)\s*:", r'\1"\2":', src)       # bare key -> JSON
    src = re.sub(r",(\s*[}\]])", r"\1", src)                      # trailing commas
    return json.loads(src)


def test_python_and_js_length_tables_agree():
    js = _js_object("DURATION_RANGE")
    for engine in gp.VIDEO_PICKER_ENGINES:
        py = gp.video_durations(engine)
        j = js[engine]
        if "stops" in py:
            assert j == {"stops": py["stops"]}, engine
        else:
            assert j == [py["lo"], py["hi"], py["step"]], engine
    assert set(js) == set(gp.VIDEO_PICKER_ENGINES)


def test_python_and_js_total_caps_agree():
    js = _js_object("MAX_TOTAL")
    for engine in gp.VIDEO_PICKER_ENGINES:
        assert js.get(engine) == gp.video_max_total(engine), engine
    slack = re.search(r"export const TOTAL_SLACK = ([0-9.]+);", CORE_JS)
    assert slack and float(slack.group(1)) == gp.VIDEO_TOTAL_SLACK == 0.25


@pytest.mark.parametrize("clips, top", [
    ([10.041667], 20),      # open-the-door: PixAI's form offers 5-20 s
    ([10.9], 19),           # floored clips would say 20; PixAI refuses 10.9 + 20 > 30.25
    ([5.041667], 25),       # push-the-button's 5 s clip
    ([10.0, 10.0], 10),
    ([], 30),
])
def test_output_top_is_pixais_rule(clips, top):
    assert gp.video_output_top(30, clips) == top


def test_billing_still_floors_each_clip():
    # The price counts whole seconds per clip; only the length LIMIT uses the raw sum.
    assert gp.input_seconds([10.9, 4.5]) == 14
    assert gp.raw_input_seconds([10.9, 4.5]) == pytest.approx(15.4)


def test_check_video_total_refuses_past_pixais_limit():
    gp.check_video_total("v4.2", 20, [10.041667], ["9"])
    with pytest.raises(Exception):
        gp.check_video_total("v4.2", 20, [10.9], ["9"])


@pytest.fixture
def no_private_catalog(monkeypatch):
    fake = types.ModuleType("moonglade.video_catalog")
    fake.models = lambda: ([{"value": "v4.2.1", "supportsPrivate": False},
                            {"value": "v4.2", "supportsPrivate": True}], "pixai")
    fake.template = lambda tool_id, session=None: None
    monkeypatch.setitem(sys.modules, "moonglade.video_catalog", fake)
    monkeypatch.setattr(moonglade, "video_catalog", fake, raising=False)


def test_private_send_refused_on_an_engine_without_private_mode(no_private_catalog):
    with pytest.raises(LocalRefusal):
        gen_road.build_request({"mode": "I2V", "images": ["1"], "prompt": "x", "duration": 5,
                                "video_model": "v4.2.1", "is_private": True}, mode="video")


def test_private_send_allowed_where_pixai_offers_it(no_private_catalog):
    req = gen_road.build_request({"mode": "I2V", "images": ["1"], "prompt": "x", "duration": 5,
                                  "video_model": "v4.2", "is_private": True}, mode="video")
    assert req.kind == "video"


def test_private_guard_fails_open_without_a_catalog(monkeypatch):
    fake = types.ModuleType("moonglade.video_catalog")          # no models(): unreadable
    monkeypatch.setitem(sys.modules, "moonglade.video_catalog", fake)
    monkeypatch.setattr(moonglade, "video_catalog", fake, raising=False)
    assert gen_road._engine_takes_private("v4.2.1") is True
