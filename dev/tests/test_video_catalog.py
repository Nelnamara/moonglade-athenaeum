"""The read-only video catalog (3.24): moonglade/video_catalog.py and routes_video.py.

Shapes are held against real answers read 2026-12-11 (config tools.i2vPro, a template detail
and its recipe), trimmed to the fields the app reads. No network: core._config_get and
core._rest_get are stubbed (the autouse conftest fixtures block them otherwise).
"""
import pytest

from moonglade import backup as core
from moonglade import video_catalog as vc

from tests.conftest import login_client


def _m(name, hidden=False, private=True):
    return {"model": name, "hidden": hidden, "supportsPrivateMode": private,
            "text": {"en": {"label": "", "desc": ""}}}


# config order as PixAI answered it, plus an engine this app does not know
CONFIG = {"i2vPro": {"models": [
    _m("v4.2"), _m("v4.2.1"), _m("v4.0"), _m("v4.0.1"), _m("tbkv1.0.1"), _m("tbkv1.0"),
    _m("v3.0.2", hidden=True), _m("v2.5.1", hidden=True), _m("v9.9")]}}

_CDN = "https://images-ng.pixai.art/images/thumb/"
LIST = {"data": [{"toolId": "open-the-door"}, {"toolId": "knights-waterloo"},
                 {"toolId": "no-recipe"}, {"toolId": "odd-engine"}, {"toolId": "odd-slot"},
                 {"toolId": "null-slot"}]}


def _detail(tool, model, rid, tier=None):
    return {"toolId": tool, "recipeId": rid, "modelId": model, "requiredMembershipTier": tier}


DETAILS = {
    "open-the-door": _detail("open-the-door", "2087325148297515304", "2088069539411259426"),
    "knights-waterloo": _detail("knights-waterloo", "2054378086834851904", "2000000000000000002", 1),
    "no-recipe": _detail("no-recipe", "2087325148297515304", "2000000000000000003"),
    "odd-engine": _detail("odd-engine", "1111", "2000000000000000004"),
    "null-slot": _detail("null-slot", "2087325148297515304", "2000000000000000006"),
    "odd-slot": _detail("odd-slot", "2087325148297515304", "2000000000000000005"),
}
RECIPES = {
    "2088069539411259426": {
        "slotSpecs": [{"slotIndex": 0, "kind": "text", "length": 1117},
                      {"slotIndex": 1, "kind": "image", "width": 1920, "height": 1920},
                      {"slotIndex": 2, "kind": "video", "duration": 10.041667},
                      {"slotIndex": 3, "kind": "setting"}],
        "publicSlots": [
            {"kind": "text", "path": "/referenceVideo/prompt", "text": "Use @video1 as the reference."},
            {"kind": "image", "path": "/referenceVideo/referenceImageMediaIds/0", "mediaId": "797757572677910081"},
            {"kind": "video", "path": "/referenceVideo/referenceVideoMediaIds/0", "mediaId": "797757699263470526"},
            {"kind": "duration", "path": "/referenceVideo/duration", "seconds": 10}],
        "coverMedia": {"thumbnailUrl": _CDN + "da5bb94e"}},
    "2000000000000000002": {
        "slotSpecs": [{"slotIndex": 0, "kind": "image"}, {"slotIndex": 1, "kind": "setting"}],
        "publicSlots": [
            {"kind": "text", "path": "/referenceVideo/prompt", "text": "Use @image1 as the character."},
            {"kind": "image", "path": "/referenceVideo/referenceImageMediaIds/0", "mediaId": "795140703344048172"},
            {"kind": "duration", "path": "/referenceVideo/duration", "seconds": 5},
            {"kind": "aspectRatio", "path": "/referenceVideo/ratio", "ratio": "1:1"},
            {"kind": "audio", "path": "/referenceVideo/audioLanguage", "audio": "none"}],
        "coverMedia": {"thumbnailUrl": "https://elsewhere.example/x.webp"}},
    "2000000000000000004": {"slotSpecs": [{"slotIndex": 0, "kind": "image"}],
                            "publicSlots": [{"kind": "image", "path": "/referenceVideo/referenceImageMediaIds/0"}]},
    "2000000000000000005": {"slotSpecs": [{"slotIndex": 0, "kind": "hologram"}],
                            "publicSlots": [{"kind": "image", "path": "/referenceVideo/referenceImageMediaIds/0"}]},
    "2000000000000000006": {"slotSpecs": [{"slotIndex": 0, "kind": "image"}],
                            "publicSlots": [None, {"kind": "image", "path": "/referenceVideo/referenceImageMediaIds/0"}]},
}


def _rest(path, params=None, **_):
    if path == "/ai-tools/video-templates":
        return LIST
    if path.startswith("/ai-tools/video-templates/"):
        return DETAILS[path.rsplit("/", 1)[1]]
    if path.startswith("/recipes/"):
        return RECIPES[path.rsplit("/", 1)[1]]            # no-recipe's id raises KeyError
    raise AssertionError(path)


@pytest.fixture(autouse=True)
def _fresh():
    vc.clear_cache()
    yield
    vc.clear_cache()


@pytest.fixture
def live(monkeypatch):
    monkeypatch.setattr(core, "_config_get", lambda key, timeout=10: CONFIG)
    monkeypatch.setattr(core, "_rest_get", lambda s, path, params=None, **k: _rest(path, params))
    monkeypatch.setattr(core, "_make_session", lambda *a, **k: object())
    monkeypatch.setattr(vc, "_read_names", lambda: {"open-the-door": "Open the door!"})


def test_models_follow_config_order_and_drop_unknown(live):
    rows, source = vc.models()
    assert source == "pixai"
    assert [r["value"] for r in rows] == ["v4.2", "v4.2.1", "v4.0", "v4.0.1", "tbkv1.0.1",
                                          "tbkv1.0", "v3.0.2"]
    assert all(set(r) == {"value", "label", "family", "range", "maxTotal", "supportsPrivate",
                          "hiddenOnPixai"} for r in rows)


def test_v302_kept_with_hidden_flag(live):
    rows, _ = vc.models()
    by = {r["value"]: r for r in rows}
    assert by["v3.0.2"]["hiddenOnPixai"] is True
    assert by["v4.2"]["hiddenOnPixai"] is False
    assert by["v3.0.2"]["range"] == {"stops": [5, 10]}
    assert by["v4.2"]["range"] == {"lo": 5, "hi": 30, "step": 1} and by["v4.2"]["maxTotal"] == 30
    assert by["v4.0"]["maxTotal"] is None and by["v4.2"]["supportsPrivate"] is True


def test_models_fall_back_when_config_unreadable():
    # the autouse fixture makes core._config_get raise
    rows, source = vc.models()
    assert source == "fallback"
    assert [r["value"] for r in rows] == list(vc._picker_engines())
    assert all(r["supportsPrivate"] is None and r["hiddenOnPixai"] is False for r in rows)


def test_template_shape(live):
    t = vc.template("open-the-door")
    assert t["recipeId"] == "2088069539411259426" and t["name"] == "Open the door!"
    assert t["engine"] == "v4.2.1" and t["engineLabel"] in ("V4.2 Lite", vc._label_of("v4.2.1"))
    assert t["membershipTier"] is None and t["prompt"] == "Use @video1 as the reference."
    assert t["art"] == "/api/video/template-art/open-the-door"
    assert [(s["kind"], s["owner"], s["duration"]) for s in t["slots"]] == [
        ("text", "pixai", None), ("image", "user", None), ("video", "pixai", 10.041667),
        ("setting", "user", None)]
    assert t["clipSeconds"] == 10.041667            # unrounded: the server's own count
    assert t["fill"] == [
        {"path": "/referenceVideo/prompt", "value": "Use @video1 as the reference."},
        {"path": "/referenceVideo/referenceVideoMediaIds/0", "value": "797757699263470526"},
        {"path": "/referenceVideo/inputVideoDurations/0", "value": 10.041667}]
    assert t["imageIndex"] == 0 and t["defaultSeconds"] == 10
    assert t["defaults"] == {"seconds": 10, "ratio": None, "audio": None}
    assert "userSettings" not in t                  # nothing is locked by a missing slot
    assert vc.template_art_url("open-the-door") == _CDN + "da5bb94e"


def test_unreadable_unknown_engine_and_unknown_slot_are_left_out(live):
    ids = [t["toolId"] for t in vc.templates()]
    assert ids == ["open-the-door", "knights-waterloo"]
    k = vc.template("knights-waterloo")
    assert k["engine"] == "tbkv1.0.1" and k["membershipTier"] == 1
    assert k["art"] is None and k["clipSeconds"] == 0 and k["name"] == "Knights waterloo"
    assert not any("referenceVideoMediaIds" in f["path"] for f in k["fill"])
    assert k["defaults"] == {"seconds": 5, "ratio": "1:1", "audio": "none"}
    assert k["imageIndex"] == 0 and k["defaultSeconds"] == 5
    assert vc.template("nope") is None


def test_name_parsing_takes_the_part_before_the_bar(monkeypatch):
    import requests

    class R:
        ok = True

        @staticmethod
        def json():
            return {"chat-editing-scene": {"a-b": {"title": "Nice one | Sub line"},
                                           "c-d": {"title": "Plain"}, "e-f": {}}}
    monkeypatch.setattr(requests, "get", lambda url, timeout=0: R)
    assert vc._read_names() == {"a-b": "Nice one", "c-d": "Plain"}


def test_names_fail_soft_to_words(monkeypatch):
    def boom():
        raise OSError("down")
    monkeypatch.setattr(vc, "_read_names", boom)
    assert vc._names() == {}


def test_templates_empty_when_list_unreadable(monkeypatch):
    monkeypatch.setattr(core, "_make_session", lambda *a, **k: object())
    assert vc.templates() == []                     # the conftest block raises


def test_templates_ready_mirrors_the_constant(monkeypatch):
    from moonglade import pixai_client as pc
    monkeypatch.setattr(pc, "VIDEO_RECIPES_READY", True, raising=False)
    assert vc.templates_ready() is True
    monkeypatch.setattr(pc, "VIDEO_RECIPES_READY", False, raising=False)
    assert vc.templates_ready() is False


def test_catalog_route_returns_the_c2_keys(live, tmp_path):
    c = login_client(tmp_path)
    r = c.get("/api/video/catalog")
    assert r.status_code == 200
    d = r.get_json()
    assert set(d) == {"models", "templates", "templatesReady", "source"}
    assert d["source"] == "pixai" and d["models"][0]["value"] == "v4.2"
    assert d["templates"][0]["toolId"] == "open-the-door"
    assert set(d["templates"][0]) == {"toolId", "recipeId", "name", "engine", "engineLabel",
                                      "membershipTier", "art", "prompt", "slots", "clipSeconds",
                                      "fill", "imageIndex", "defaults", "defaultSeconds"}
    assert isinstance(d["templatesReady"], bool)


def test_art_route_404_for_unknown_template(live, tmp_path):
    c = login_client(tmp_path)
    assert c.get("/api/video/template-art/nope").status_code == 404


# ---------------------------------------------------------------------------
# 3.24 review: lengths never guessed (M3), paths tied to kinds (L1), short failure TTL (L6)
# ---------------------------------------------------------------------------

_DOOR_RID = "2088069539411259426"


def _door_with(monkeypatch, live, **changes):
    import copy
    rec = copy.deepcopy(RECIPES[_DOOR_RID])
    for k, v in changes.items():
        rec[k] = v
    monkeypatch.setitem(RECIPES, _DOOR_RID, rec)
    vc.clear_cache()
    return rec


def test_a_clip_of_unknown_length_is_left_out(monkeypatch, live):
    specs = [dict(sp) for sp in RECIPES[_DOOR_RID]["slotSpecs"]]
    specs[2].pop("duration")
    _door_with(monkeypatch, live, slotSpecs=specs)
    assert vc.template("open-the-door") is None


def test_a_clip_length_comes_from_the_same_slot(monkeypatch, live):
    # publicSlots[2] is the clip; slotSpecs' slotIndex 2 must be its video spec
    specs = [dict(sp) for sp in RECIPES[_DOOR_RID]["slotSpecs"]]
    specs[2], specs[3] = dict(specs[3], slotIndex=2), dict(specs[2], slotIndex=3)
    _door_with(monkeypatch, live, slotSpecs=specs)
    assert vc.template("open-the-door") is None


@pytest.mark.parametrize("i, path", [
    (0, "/referenceVideo/negativePrompt"),                       # text off its path
    (1, "/referenceVideo/referenceImageMediaIds/1"),             # the one image not at 0
    (1, "/referenceVideo/referenceVideoMediaIds/0"),             # an image at a clip's path
    (2, "/referenceVideo/referenceImageMediaIds/0"),             # a clip at an image's path
    (2, "/referenceVideo/referenceVideoMediaIds/1"),             # a clip index with a gap
    (3, "/referenceVideo/inputVideoDurations/0"),                # duration off its path
])
def test_a_public_slot_off_its_kinds_path_is_left_out(monkeypatch, live, i, path):
    pubs = [dict(ps) for ps in RECIPES[_DOOR_RID]["publicSlots"]]
    pubs[i]["path"] = path
    _door_with(monkeypatch, live, publicSlots=pubs)
    assert vc.template("open-the-door") is None


def test_an_empty_template_read_is_held_for_the_failure_ttl_only(monkeypatch, live):
    calls = []
    monkeypatch.setattr(core, "_rest_get",
                        lambda s, path, params=None, **k: calls.append(path) or (
                            {"data": []} if path == "/ai-tools/video-templates" else _rest(path)))
    clock = [1000.0]
    monkeypatch.setattr(vc.time, "monotonic", lambda: clock[0])
    assert vc.templates() == []
    clock[0] += vc._FAIL_TTL - 1
    assert vc.templates() == [] and len(calls) == 1
    clock[0] += 2
    assert vc.templates() == [] and len(calls) == 2, "an empty read is not kept for a day"
