"""3.24 review L7: PixAI's four real video-template recipes, end to end without the network.

Each recipe (read with GET on 2026-12-11: open-the-door V4.2 Lite, push-the-button V4.0 Lite,
yummy-sweet-potato Tsubaki Video Flash, knights-waterloo Tsubaki Video) is trimmed to the fields
the app reads, with the prompt cut to its opening words. It goes through the real
moonglade.video_catalog shaping (its three reads stubbed), the real gen_road.build_request, and
the real create door on a recording session, and the flat body that would have left is checked:
PixAI's prompt, PixAI's clip and its seconds, the owner's picture at 0, recipeIds, the engine,
the V4.2 total, and the recipe's ratio and audio as starting values.
"""
import copy
import json

import pytest

from moonglade import backup as core
from moonglade import cards as cards_mod
from moonglade import gen_road
from moonglade import pixai_client as pc
from moonglade import video_catalog as vc


def _rv(path):
    return "/referenceVideo/" + path


RECIPES = {
    "open-the-door": {
        "detail": {"toolId": "open-the-door", "recipeId": "2088069539411259426",
                   "modelId": "2087325148297515304", "requiredMembershipTier": None},
        "recipe": {
            "slotSpecs": [{"slotIndex": 0, "kind": "text", "length": 1117},
                          {"slotIndex": 1, "kind": "image", "width": 1920, "height": 1920},
                          {"slotIndex": 2, "kind": "video", "width": None, "height": None,
                           "duration": 10.041667},
                          {"slotIndex": 3, "kind": "setting"}],
            "publicSlots": [
                {"kind": "text", "path": _rv("prompt"),
                 "text": "Use @video1 as the reference for the scene, camera composition, and "
                         "character movements."},
                {"kind": "image", "path": _rv("referenceImageMediaIds/0"),
                 "mediaId": "797757572677910081"},
                {"kind": "video", "path": _rv("referenceVideoMediaIds/0"),
                 "mediaId": "797757699263470526"},
                {"kind": "duration", "path": _rv("duration"), "seconds": 10}],
            "coverMedia": {"thumbnailUrl": "https://images-ng.pixai.art/images/thumb/da5bb94e"}},
    },
    "push-the-button": {
        "detail": {"toolId": "push-the-button", "recipeId": "2085258697268903973",
                   "modelId": "2003969750675682808", "requiredMembershipTier": None},
        "recipe": {
            "slotSpecs": [{"slotIndex": 0, "kind": "text", "length": 822},
                          {"slotIndex": 1, "kind": "image", "width": 1920, "height": 1920},
                          {"slotIndex": 2, "kind": "video", "width": None, "height": None,
                           "duration": 5.041667},
                          {"slotIndex": 3, "kind": "setting"}, {"slotIndex": 4, "kind": "setting"}],
            "publicSlots": [
                {"kind": "text", "path": _rv("prompt"),
                 "text": "Follow the motion and actions of @video1, replacing the original "
                         "character with the character from @image1."},
                {"kind": "image", "path": _rv("referenceImageMediaIds/0"),
                 "mediaId": "794959013377954405"},
                {"kind": "video", "path": _rv("referenceVideoMediaIds/0"),
                 "mediaId": "794959055060187848"},
                {"kind": "duration", "path": _rv("duration"), "seconds": 5},
                {"kind": "audio", "path": _rv("audioLanguage"), "audio": "none"}]},
    },
    "yummy-sweet-potato": {
        "detail": {"toolId": "yummy-sweet-potato", "recipeId": "2085440488909893866",
                   "modelId": "2042030623542642408", "requiredMembershipTier": None},
        "recipe": {
            "slotSpecs": [{"slotIndex": 0, "kind": "text", "length": 3213},
                          {"slotIndex": 1, "kind": "image", "width": 1920, "height": 1920},
                          {"slotIndex": 2, "kind": "setting"}, {"slotIndex": 3, "kind": "setting"},
                          {"slotIndex": 4, "kind": "setting"}],
            "publicSlots": [
                {"kind": "text", "path": _rv("prompt"),
                 "text": "Use @image1 as the character reference."},
                {"kind": "image", "path": _rv("referenceImageMediaIds/0"),
                 "mediaId": "795140703344048172"},
                {"kind": "duration", "path": _rv("duration"), "seconds": 5},
                {"kind": "aspectRatio", "path": _rv("ratio"), "ratio": "1:1"},
                {"kind": "audio", "path": _rv("audioLanguage"), "audio": "none"}]},
    },
    "knights-waterloo": {
        "detail": {"toolId": "knights-waterloo", "recipeId": "2085445849078342391",
                   "modelId": "2054378086834851904", "requiredMembershipTier": None},
        "recipe": {
            "slotSpecs": [{"slotIndex": 0, "kind": "text", "length": 3771},
                          {"slotIndex": 1, "kind": "image", "width": 1920, "height": 1920},
                          {"slotIndex": 2, "kind": "setting"}, {"slotIndex": 3, "kind": "setting"},
                          {"slotIndex": 4, "kind": "setting"}],
            "publicSlots": [
                {"kind": "text", "path": _rv("prompt"),
                 "text": "Real live-action footage feel, telephoto lens from a distance."},
                {"kind": "image", "path": _rv("referenceImageMediaIds/0"),
                 "mediaId": "795146285720516883"},
                {"kind": "duration", "path": _rv("duration"), "seconds": 15},
                {"kind": "aspectRatio", "path": _rv("ratio"), "ratio": "9:16"},
                {"kind": "audio", "path": _rv("audioLanguage"), "audio": "none"}]},
    },
}
OWNER = "555000111"


class _Answer:
    status_code = 200
    ok = True
    headers = {}
    text = '{"id": "T1"}'

    @staticmethod
    def json():
        return {"id": "T1"}


class _Session:
    def __init__(self):
        self.posts = []
        self.headers = {}

    def post(self, url, **kw):
        self.posts.append((url, json.loads(kw["data"].decode("utf-8"))))
        return _Answer()

    def get(self, *a, **k):                                  # pragma: no cover
        raise AssertionError("the door never GETs")


@pytest.fixture
def held(monkeypatch):
    """The four recipes behind video_catalog's three reads; returns the dict to edit."""
    data = copy.deepcopy(RECIPES)
    by_rid = {v["detail"]["recipeId"]: k for k, v in data.items()}

    def _rest(session, path, params=None, **_):
        if path == "/ai-tools/video-templates":
            return {"data": [{"toolId": t} for t in data]}
        if path.startswith("/ai-tools/video-templates/"):
            return data[path.rsplit("/", 1)[1]]["detail"]
        if path.startswith("/recipes/"):
            return data[by_rid[path.rsplit("/", 1)[1]]]["recipe"]
        raise AssertionError(path)
    monkeypatch.setattr(core, "_rest_get", _rest)
    monkeypatch.setattr(core, "_make_session", lambda *a, **k: object())
    monkeypatch.setattr(vc, "_read_names", lambda: {})
    vc.clear_cache()
    yield data
    vc.clear_cache()


@pytest.fixture
def door(monkeypatch):
    """The REAL create door behind core._create, on a recording session."""
    sess = _Session()
    monkeypatch.setattr(core, "READ_ONLY", False)
    monkeypatch.setattr(core, "_read_only_now", lambda: False)
    monkeypatch.setattr(pc, "VIDEO_RECIPES_READY", True)
    monkeypatch.setattr(core, "_create", lambda session, kind, body:
                        pc.PixAIClient(sess, auth_kind="web-jwt").create(kind, body))
    monkeypatch.setattr(core, "gql_mutate",
                        lambda *a, **k: pytest.fail("a GraphQL create was reached"))
    monkeypatch.setattr(cards_mod, "_apply_kaisuuken", lambda *a, **k: None)
    return sess


def _send(door, tool_id, **payload):
    t = vc.template(tool_id)
    base = {"mode": "R2V", "images": [OWNER], "prompt": "the owner's own words",
            "template": {"tool_id": tool_id, "recipe_id": t["recipeId"]}}
    base.update(payload)
    req = gen_road.build_request(base, mode="video")
    gen_road.submit(object(), req, no_card=True)
    (url, body), = door.posts
    assert url.endswith("/reference-video/create")
    return req, body


def test_all_four_recipes_are_offered(held):
    assert [t["toolId"] for t in vc.templates()] == list(RECIPES)
    by = {t["toolId"]: t for t in vc.templates()}
    assert by["open-the-door"]["engine"] == "v4.2.1" and by["push-the-button"]["engine"] == "v4.0.1"
    assert by["yummy-sweet-potato"]["engine"] == "tbkv1.0"
    assert by["knights-waterloo"]["engine"] == "tbkv1.0.1"
    assert by["open-the-door"]["clipSeconds"] == 10.041667
    assert by["open-the-door"]["defaults"] == {"seconds": 10, "ratio": None, "audio": None}
    assert by["push-the-button"]["defaults"] == {"seconds": 5, "ratio": None, "audio": "none"}
    assert by["yummy-sweet-potato"]["defaults"] == {"seconds": 5, "ratio": "1:1", "audio": "none"}
    assert by["knights-waterloo"]["defaults"] == {"seconds": 15, "ratio": "9:16", "audio": "none"}


@pytest.mark.parametrize("tool_id, engine, clip, secs", [
    ("open-the-door", "v4.2.1", ("797757699263470526", 10.041667), 10),
    ("push-the-button", "v4.0.1", ("794959055060187848", 5.041667), 5),
])
def test_a_clip_template_sends_pixais_clip_and_the_owners_picture(held, door, tool_id, engine,
                                                                    clip, secs):
    req, body = _send(door, tool_id, duration=secs)
    pubs = RECIPES[tool_id]["recipe"]["publicSlots"]
    assert body["prompt"] == pubs[0]["text"]
    assert body["referenceImageMediaIds"] == [OWNER]
    assert body["referenceVideoMediaIds"] == [clip[0]]
    assert body["inputVideoDurations"] == [clip[1]]
    assert body["recipeIds"] == [RECIPES[tool_id]["detail"]["recipeId"]]
    assert body["model"] == engine and body["duration"] == secs
    assert body["referenceAudioMediaIds"] == []
    assert "priority" not in body and "modelId" not in body


def test_open_the_door_tops_out_at_twenty_on_v42_lite(held, door):
    req, body = _send(door, "open-the-door", duration=30)
    assert body["duration"] == 20                          # floor(30 - 10.041667 + 0.25)
    assert any(a["field"] == "duration" and a["used"] == 20 for a in req.adjusted)


@pytest.mark.parametrize("tool_id, engine, ratio", [
    ("yummy-sweet-potato", "tbkv1.0", "1:1"), ("knights-waterloo", "tbkv1.0.1", "9:16")])
def test_a_tsubaki_template_has_no_clip_and_starts_on_the_recipes_settings(held, door, tool_id,
                                                                         engine, ratio):
    req, body = _send(door, tool_id, duration=RECIPES[tool_id]["recipe"]["publicSlots"][2]["seconds"])
    assert body["model"] == engine
    assert body["referenceVideoMediaIds"] == [] and body["inputVideoDurations"] == []
    assert body["referenceImageMediaIds"] == [OWNER]
    assert body["prompt"] == RECIPES[tool_id]["recipe"]["publicSlots"][0]["text"]
    assert body["ratio"] == ratio                          # the recipe's, the payload named none
    assert body["generateAudio"] is True and body["audioLanguage"] == "none"   # "SE Only"
    assert body["recipeIds"] == [RECIPES[tool_id]["detail"]["recipeId"]]


def test_the_owners_settings_win_over_the_recipes(held, door):
    _req, body = _send(door, "knights-waterloo", duration=15, ratio="16:9", audio=True,
                       audio_language="japanese")
    assert body["ratio"] == "16:9"
    assert body["generateAudio"] is True and body["audioLanguage"] == "japanese"


def test_push_the_button_starts_on_sound_effects_only(held, door):
    # Its audio slot is "none": PixAI's "SE Only" (audio on, no speech), not audio off.
    _req, body = _send(door, "push-the-button", duration=5)
    assert body["generateAudio"] is True and body["audioLanguage"] == "none"
    assert "ratio" not in body


def test_a_clip_template_of_unknown_length_is_left_out(held):
    held["open-the-door"]["recipe"]["slotSpecs"][2].pop("duration")
    assert vc.template("open-the-door") is None
    assert [t["toolId"] for t in vc.templates()] == ["push-the-button", "yummy-sweet-potato",
                                                     "knights-waterloo"]
    with pytest.raises(core.LocalRefusal):
        gen_road.build_request({"mode": "R2V", "images": [OWNER], "prompt": "x",
                                "template": {"tool_id": "open-the-door",
                                             "recipe_id": "2088069539411259426"}}, mode="video")
