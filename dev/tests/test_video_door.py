"""3.24: video and reference video on the create door (DESIGN_3.24 2, 3.2, 5.4, 6, 7, 8).

The two door kinds `video` (POST /v2/task/create, {"parameters": P}) and `refvideo` (POST
/v2/reference-video/create, the flat body PixAI's site sends), the kind build_request records,
the reference-video P without priority/modelId, flatten_refvideo, the value rules, the template
gate and fill, the resubmit exemption, the observation step on the final body, the length table
and the CLI's refusals, and the removal of the GraphQL create. Each test named for a mutation
target of design 8.2 turns red when that mutation is applied.

No network: the door is driven over a recording session stand-in (as test_create_door.py does),
the road over a recording `_create`, and the template catalog is a stand-in module. Nothing here
needs an optional dependency.
"""
import ast
import json
import re
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest
import requests

import moonglade
from moonglade import backup as core
from moonglade import cards as cards_mod
from moonglade import gen_cli
from moonglade import gen_params as gp
from moonglade import gen_road
from moonglade import pixai_client as pc
from moonglade import recipes as recipes_mod
from moonglade import task_reads as task_reads_mod


# ---------------------------------------------------------------------------
# Stand-ins
# ---------------------------------------------------------------------------

class _Answer:
    def __init__(self, status=200, body=None, not_json=False):
        self.status_code = status
        self._body = body
        self._not_json = not_json
        self.text = "" if body is None else json.dumps(body)
        self.headers = {}

    @property
    def ok(self):
        return 200 <= self.status_code < 400

    def json(self):
        if self._not_json:
            raise ValueError("not json")
        return self._body


class _Session:
    def __init__(self, answer=None, raises=None):
        self.posts = []
        self._answer = answer if answer is not None else _Answer(200, {"id": "T1"})
        self._raises = raises
        self.headers = {}

    def post(self, url, **kw):
        self.posts.append((url, kw))
        if self._raises is not None:
            raise self._raises
        return self._answer

    def get(self, *a, **k):                                  # pragma: no cover
        raise AssertionError("the door never GETs")


def _client(answer=None, raises=None):
    s = _Session(answer, raises)
    return pc.PixAIClient(s, auth_kind="web-jwt"), s


def _sent(s):
    (url, kw), = s.posts
    return url, json.loads(kw["data"].decode("utf-8"))


@pytest.fixture(autouse=True)
def _writable(monkeypatch):
    monkeypatch.setattr(core, "READ_ONLY", False)
    monkeypatch.setattr(core, "_read_only_now", lambda: False)


@pytest.fixture
def door(monkeypatch):
    """Every create that reaches core._create: (kind, body), answered with an id."""
    calls = []

    def _create(session, kind, body):
        calls.append((kind, json.loads(json.dumps(body))))
        return {"id": "T{}".format(len(calls))}
    monkeypatch.setattr(core, "_create", _create)
    monkeypatch.setattr(core, "gql_mutate",
                        lambda *a, **k: pytest.fail("a GraphQL create was reached"))
    monkeypatch.setattr(cards_mod, "_apply_kaisuuken", lambda *a, **k: None)
    return calls


CLIP_ID = "797757699263470526"
TEMPLATE = {"toolId": "open-the-door", "recipeId": "2088069539411259426",
            "engine": "v4.2.1", "name": "Open the door",
            "fill": [{"path": "/referenceVideo/prompt", "value": "PixAI's own prompt"},
                     {"path": "/referenceVideo/referenceVideoMediaIds/0", "value": CLIP_ID},
                     {"path": "/referenceVideo/inputVideoDurations/0", "value": 10.041667}],
            "imageIndex": 0, "defaultSeconds": 10,
            "defaults": {"seconds": 10, "ratio": None, "audio": None}}
TPL_SPEC = {"tool_id": "open-the-door", "recipe_id": "2088069539411259426"}


@pytest.fixture
def catalog(monkeypatch):
    """A stand-in for lane C's moonglade.video_catalog: template(tool_id) -> dict | None."""
    held = {"open-the-door": dict(TEMPLATE)}
    fake = types.ModuleType("moonglade.video_catalog")
    fake.template = lambda tool_id, session=None: held.get(str(tool_id))
    monkeypatch.setitem(sys.modules, "moonglade.video_catalog", fake)
    monkeypatch.setattr(moonglade, "video_catalog", fake, raising=False)
    return held


def _video_req(**payload):
    base = {"prompt": "x", "duration": 5}
    base.update(payload)
    return gen_road.build_request(base, mode="video")


I2V_P = {"priority": 1000, "modelId": "2087325148297515304", "channel": "normal",
         "i2vPro": {"model": "v4.2.1", "mediaId": "111", "usePromptsHelper": False,
                    "prompts": "x", "mode": "basic", "duration": "5",
                    "generateAudio": False, "audioLanguage": "english"}}
R2V_P = {"channel": "normal",
         "referenceVideo": {"mode": "basic", "model": "v4.2.1", "prompt": "@image1",
                            "duration": 5, "inputVideoDurations": [],
                            "referenceAudioMediaIds": [], "referenceImageMediaIds": ["111"],
                            "referenceVideoMediaIds": [], "generateAudio": False,
                            "audioLanguage": "english"}}


# ---------------------------------------------------------------------------
# 2.1 The door's two new kinds, the tripwire and the shape agreement
# ---------------------------------------------------------------------------

def test_the_two_video_kinds_post_to_their_routes():
    client, s = _client()
    client.create("video", I2V_P)
    url, body = _sent(s)
    assert url == core.REST_API_BASE + "/task/create"
    assert body == {"parameters": I2V_P}                    # video wraps
    client, s = _client()
    client.create("refvideo", R2V_P)
    url, body = _sent(s)
    assert url == core.REST_API_BASE + "/reference-video/create"
    assert body == dict(R2V_P["referenceVideo"], channel="normal")   # refvideo flattens
    assert "parameters" not in body and "referenceVideo" not in body


def test_the_tripwire_pins_exactly_the_five_routes():
    assert sorted(set(pc.CREATE_PATHS.values())) == [
        "/reference-video/create", "/task/chat-editing-scene", "/task/create",
        "/task/enhance", "/task/fixer"]
    assert pc.CREATE_WRAPPED_KINDS == frozenset(("image", "edit", "video"))
    assert not set(pc.CREATE_PATHS.values()) & pc.CREATE_QUOTE_PATHS
    src = Path(pc.__file__).read_text(encoding="utf-8")
    assert '"/reference-video/create",\n' in src and "five create routes" in src


@pytest.mark.parametrize("kind, body", [
    ("video", R2V_P), ("video", dict(I2V_P, referenceVideo={})),
    ("video", dict(I2V_P, chat={"prompts": "x"})),
    ("refvideo", I2V_P), ("refvideo", dict(R2V_P, i2vPro={})),
    ("refvideo", dict(R2V_P, chat={"prompts": "x"})),
    ("image", R2V_P), ("edit", dict(I2V_P, chat={"prompts": "x"}))])
def test_the_shape_must_agree_with_the_kind(kind, body):
    client, s = _client()
    with pytest.raises(core.LocalRefusal):
        client.create(kind, body)
    assert s.posts == []


@pytest.mark.parametrize("kind, body, where", [
    ("video", dict(I2V_P, stray=1), "stray"),
    ("video", dict(I2V_P, i2vPro=dict(I2V_P["i2vPro"], controlMediaId="9")), "controlMediaId"),
    ("video", dict(I2V_P, extra={"naturalPrompts": "a", "sneaky": "b"}), "sneaky"),
    ("refvideo", dict(R2V_P, stray=1), "stray"),
    ("refvideo", dict(R2V_P, referenceVideo=dict(R2V_P["referenceVideo"], negativePrompts="n")),
     "negativePrompts"),
    ("refvideo", dict(R2V_P, referenceVideo=dict(R2V_P["referenceVideo"],
                                                 referenceImageMediaIds=[{"id": "1"}])),
     "referenceImageMediaIds")])
def test_mutation_3_an_unknown_key_is_refused_never_stripped(kind, body, where):
    client, s = _client()
    with pytest.raises(core.LocalRefusal, match=where):
        client.create(kind, body)
    assert s.posts == []


# ---------------------------------------------------------------------------
# 2.2 / 2.3 The wire: known drops, the flatten, the value rules
# ---------------------------------------------------------------------------

def test_the_known_drops_and_the_channel_rule_on_both_kinds():
    legacy = {"isPrivate": True, "enablePreview": True, "hidePrompts": False}
    client, s = _client()
    client.create("video", dict({k: v for k, v in I2V_P.items() if k != "channel"}, **legacy))
    _url, body = _sent(s)
    assert body["parameters"]["channel"] == "private"
    assert not set(legacy) & set(body["parameters"])
    client, s = _client()
    with pytest.raises(core.LocalRefusal, match="disagree"):
        client.create("refvideo", dict(R2V_P, isPrivate=True))      # channel says normal
    assert s.posts == []


def test_mutation_2_the_reference_p_never_holds_priority_or_model_id():
    """The builder writes neither, the wire step drops a --params-json P's, and the flatten
    never sends them (DESIGN_3.24 2.3, review 1)."""
    p = gp.build_reference_video_parameters("@image1", image_media_ids=["1"], model="v4.2.1")
    assert "priority" not in p and "modelId" not in p
    req = _video_req(mode="R2V", images=["1"], video_model="v4.2")
    assert req.kind == "refvideo"
    assert "priority" not in req.parameters and "modelId" not in req.parameters
    old = dict(R2V_P, priority=1000, modelId="2087325148297515304")
    assert "priority" not in gp.to_wire("refvideo", old)
    assert "modelId" not in gp.to_wire("refvideo", old)
    flat = gp.flatten_refvideo(old)
    assert "priority" not in flat and "modelId" not in flat


def test_mutation_8_flatten_keeps_every_key_and_the_card():
    p = dict(R2V_P, kaisuukenId="K1", recipeIds=["2088069539411259426"],
             isPrivate=False, enablePreview=True, hidePrompts=False,
             priority=1000, modelId="9")
    flat = gp.flatten_refvideo(p)
    assert flat == dict(R2V_P["referenceVideo"], channel="normal", kaisuukenId="K1",
                        recipeIds=["2088069539411259426"])
    client, s = _client()
    client.create("refvideo", dict(R2V_P, kaisuukenId="K1"))
    assert _sent(s)[1]["kaisuukenId"] == "K1"                # top level on the flat route
    client, s = _client()
    client.create("video", dict(I2V_P, kaisuukenId="K1"))
    assert _sent(s)[1]["parameters"]["kaisuukenId"] == "K1"  # inside parameters on /task/create


def test_flatten_refuses_what_it_cannot_place():
    for bad in ({"channel": "normal"},
                dict(R2V_P, sceneId="x"),
                dict(R2V_P, referenceVideo=dict(R2V_P["referenceVideo"], channel="normal"))):
        with pytest.raises(core.LocalRefusal):
            gp.flatten_refvideo(bad)


@pytest.mark.parametrize("dur, ok", [("30", True), ("5", True), ("31", False), ("4", False),
                                     ("05", False), ("7.5", False), (30, False)])
def test_mutation_7_the_i2v_duration_is_a_digit_string_in_range(dur, ok):
    client, s = _client()
    body = dict(I2V_P, i2vPro=dict(I2V_P["i2vPro"], model="v4.2", duration=dur))
    if ok:
        client.create("video", body)
        assert len(s.posts) == 1
    else:
        with pytest.raises(core.LocalRefusal):
            client.create("video", body)
        assert s.posts == []


@pytest.mark.parametrize("change, ok", [
    ({"duration": 30}, True), ({"duration": 31}, False), ({"duration": "10"}, False),
    ({"duration": True}, False), ({"mode": "pro"}, False), ({"mode": None}, False),
    ({"ratio": "16:9"}, True), ({"ratio": "2:3"}, False),              # V4.2 takes 7 of 9
    ({"referenceImageMediaIds": [str(i) for i in range(7)]}, False),   # cap 6
    ({"referenceAudioMediaIds": ["a1", "a2", "a3"]}, False),           # cap 2
    ({"referenceVideoMediaIds": ["v1"], "inputVideoDurations": [10.0]}, True),
    ({"referenceVideoMediaIds": ["v1"], "inputVideoDurations": []}, False),   # unknown length
    ({"referenceVideoMediaIds": ["v1"], "inputVideoDurations": [0]}, False),
    ({"referenceVideoMediaIds": ["v1", "v2"], "inputVideoDurations": [3.0]}, False),
    ({"referenceVideoMediaIds": ["v1"], "inputVideoDurations": [26.5], "duration": 5}, False),
    ({"referenceVideoMediaIds": ["v1"], "inputVideoDurations": [25.9], "duration": 5}, False),  # 30.9 > 30.25
    ({"referenceVideoMediaIds": ["v1"], "inputVideoDurations": [25.2], "duration": 5}, True)])  # PixAI's 0.25 slack
def test_the_reference_value_rules(change, ok):
    rv = dict(R2V_P["referenceVideo"], model="v4.2", **change)
    client, s = _client()
    if ok:
        client.create("refvideo", dict(R2V_P, referenceVideo=rv))
        assert len(s.posts) == 1
    else:
        with pytest.raises(core.LocalRefusal):
            client.create("refvideo", dict(R2V_P, referenceVideo=rv))
        assert s.posts == []


def test_a_tsubaki_reference_takes_no_video_and_the_nine_ratios():
    rv = dict(R2V_P["referenceVideo"], model="tbkv1.0.1", ratio="2:3")
    client, s = _client()
    client.create("refvideo", dict(R2V_P, referenceVideo=rv))
    client, s = _client()
    with pytest.raises(core.LocalRefusal):
        client.create("refvideo", dict(R2V_P, referenceVideo=dict(
            rv, referenceVideoMediaIds=["v1"], inputVideoDurations=[3.0])))
    assert s.posts == []


# ---------------------------------------------------------------------------
# 2.1 The kind comes from the road build_request chose (mutation 1)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("payload, kind", [
    ({"mode": "I2V", "images": ["1"]}, "video"),
    ({"mode": "FLF", "images": ["1", "2"]}, "video"),
    ({"mode": "FLF", "images": ["1"]}, "refvideo"),              # a one-frame FLF (N6)
    ({"mode": "R2V", "images": ["1"]}, "refvideo"),
    ({"images": ["1"]}, "refvideo"),                             # the Loom's unnamed shot
    ({"mode": "I2V", "images": []}, "refvideo")])
def test_mutation_1_the_kind_is_the_road(payload, kind, door):
    req = gen_road.build_request(dict(payload, prompt="x", video_model="v4.2.1"), mode="video")
    assert req.kind == kind
    if req.parameters is None:
        return
    assert ("i2vPro" in req.parameters) is (kind == "video")
    gen_road.submit(object(), req, no_card=True)
    assert [k for k, _b in door] == [kind]


def test_a_video_request_without_a_kind_is_refused_unsent(door):
    req = gen_road.GenerationRequest(mode="video", parameters=dict(I2V_P), no_card=True)
    with pytest.raises(core.LocalRefusal):
        gen_road.submit(object(), req)
    assert door == []


# ---------------------------------------------------------------------------
# Priced = sent (key equality), and the observation step reads the final body
# ---------------------------------------------------------------------------

def _priced_and_sent(monkeypatch, door, req):
    seen = {}
    monkeypatch.setattr(gen_road._pricing, "price_task",
                        lambda s, params: seen.setdefault("priced", json.loads(json.dumps(params)))
                        and 18000)
    monkeypatch.setattr(gen_road._cards, "match_kaisuuken",
                        lambda s, params, **k: seen.setdefault("carded",
                                                               json.loads(json.dumps(params)))
                        and None)
    gen_road.price(object(), req)
    gen_road.submit(object(), req, no_card=True)
    (kind, body), = door
    return seen, kind, body


@pytest.mark.parametrize("payload", [
    {"mode": "I2V", "images": ["1"]}, {"mode": "FLF", "images": ["1", "2"]},
    {"mode": "FLF", "images": ["1"]}, {"mode": "R2V", "images": ["1", "2"]}])
def test_priced_equals_sent_on_every_road(payload, door, monkeypatch):
    req = gen_road.build_request(dict(payload, prompt="x", video_model="v4.2"), mode="video")
    seen, kind, body = _priced_and_sent(monkeypatch, door, req)
    assert seen["priced"] == seen["carded"] == req.parameters == body
    final = gp.final_body(kind, body)
    if kind == "video":
        assert final == {"parameters": req.parameters}
    else:
        p = req.parameters
        want = dict(p["referenceVideo"], **{k: v for k, v in p.items() if k != "referenceVideo"})
        assert final == want
        assert "priority" not in final and "modelId" not in final


def test_the_observation_step_compares_the_flat_body_not_p(door, caplog):
    """A reference video's P never reaches PixAI with priority/modelId, so comparing P would
    warn on every send (review 12); the final body is compared, the stored block key by key."""
    sent = gen_road._sent_body("refvideo", dict(R2V_P, priority=1000, modelId="9"))
    assert "priority" not in sent and "modelId" not in sent
    stored = {"id": "T1", "parameters": {"channel": "normal",
                                         "referenceVideo": dict(R2V_P["referenceVideo"])}}
    assert gen_road._observe_created("refvideo", sent, stored) == []
    stored["parameters"]["referenceVideo"]["duration"] = 10
    warns = gen_road._observe_created("refvideo", sent, stored)
    assert warns == ["referenceVideo.duration sent 5, stored 10"]
    i2v_sent = gen_road._sent_body("video", I2V_P)
    bad = {"id": "T2", "parameters": dict(I2V_P, i2vPro=dict(I2V_P["i2vPro"], model="v4.2"))}
    assert gen_road._observe_created("video", i2v_sent, bad) == [
        "i2vPro.model sent 'v4.2.1', stored 'v4.2'"]


def test_a_card_on_a_video_answered_with_a_charge_is_a_warning():
    sent = gen_road._sent_body("refvideo", dict(R2V_P, kaisuukenId="K1"))
    warns = gen_road._observe_created("refvideo", sent, {"id": "T1", "paidQuota": 18000})
    assert any("paidQuota 18000" in w for w in warns)


# ---------------------------------------------------------------------------
# 2.5 Outcomes and the resubmit exemption (mutation 12)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("kind, body", [("video", I2V_P), ("refvideo", R2V_P)])
@pytest.mark.parametrize("how, outcome", [
    (dict(answer=_Answer(200, {"id": "T1"})), None),
    (dict(answer=_Answer(200, {"task": {}})), "unknown"),
    (dict(raises=requests.ReadTimeout("slow")), "unknown"),
    (dict(answer=_Answer(307, None)), "unknown"),
    (dict(answer=_Answer(400, {"code": "BAD_REQUEST"})), "refused"),
    (dict(answer=_Answer(403, None, not_json=True)), "unknown"),
    (dict(answer=_Answer(402, {"code": "INSUFFICIENT_BALANCE"})), "refused"),
    (dict(answer=_Answer(503, {"code": "SERVICE_UNAVAILABLE"})), "unknown")])
def test_outcomes_on_both_kinds(kind, body, how, outcome):
    client, s = _client(**how)
    if outcome is None:
        assert client.create(kind, body)["id"] == "T1"
    else:
        with pytest.raises(Exception) as ei:
            client.create(kind, body)
        assert gen_road.classify_outcome(ei.value) == outcome
    assert len(s.posts) == 1


@pytest.mark.parametrize("kind, body", [("video", I2V_P), ("refvideo", R2V_P)])
def test_mutation_12_a_video_kind_is_never_resubmitted(kind, body, monkeypatch):
    """A definite REQUIRE_MEMBERSHIP on a Turbo-priority P, and a refusal naming
    inferenceProfile: on an image road each buys one resubmit; on a video kind neither."""
    calls = []

    def _create(session, k, b):
        calls.append(k)
        raise core.PixAIRestError("REST POST -> 403", status=403,
                                  body={"code": "REQUIRE_MEMBERSHIP"})
    monkeypatch.setattr(core, "_create", _create)
    p = dict(body, priority=gp.PRIORITY_TURBO)
    with pytest.raises(core.PixAIRestError):
        gen_road.submit_generation(object(), p, kind=kind)
    assert calls == [kind]
    calls.clear()

    def _profile(session, k, b):
        calls.append(k)
        raise core.PixAIRestError("REST POST -> 400", status=400, body={
            "code": "BAD_REQUEST", "data": {"issues": [{"path": ["inferenceProfile"]}]}})
    monkeypatch.setattr(core, "_create", _profile)
    with pytest.raises(core.PixAIRestError):
        gen_road.submit_generation(object(), dict(body, inferenceProfile="pro"), kind=kind)
    assert calls == [kind]


# ---------------------------------------------------------------------------
# 7 No GraphQL create left (mutation 5)
# ---------------------------------------------------------------------------

# DESIGN_3.24 8.2 target 5, as written: a document, not prose that names the old mutation.
_CREATE_MUTATION_DOC = re.compile(r"mutation\s+\w*\s*\(?.*createGenerationTask\(")


def test_mutation_5_no_module_holds_a_create_mutation_document():
    root = Path(moonglade.__file__).resolve().parent
    hits = []
    for f in sorted(root.rglob("*.py")):
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) \
                    and _CREATE_MUTATION_DOC.search(node.value):
                hits.append(f.name)
    assert hits == [], "a createGenerationTask mutation document is still in " + ", ".join(hits)
    assert set(gen_road.CREATE_ROAD.values()) == {"rest"}
    assert not hasattr(gen_road, "_GEN_MUTATION") and not hasattr(gen_road, "_cli_create_once")


def test_mutation_5_submit_generation_has_no_graphql_branch(monkeypatch, door):
    gen_road.submit_generation(object(), dict(I2V_P), kind="video")
    gen_road.submit_generation(object(), dict(R2V_P), kind="refvideo")
    assert [k for k, _b in door] == ["video", "refvideo"]
    with pytest.raises(core.LocalRefusal):
        gen_road.submit_generation(object(), dict(I2V_P), kind="graphql-video")
    src = Path(gen_road.__file__).read_text(encoding="utf-8")
    body = src[src.index("def submit_generation("):src.index("# THE SPEND MARK")]
    assert "gql_mutate(" not in body


def test_the_inspector_names_each_route():
    v = gen_road.request_record("video", dict(I2V_P, isPrivate=False))
    assert (v["operation"], v["route"], v["dropped"]) == (
        "task.createTask", "POST /v2/task/create", ["isPrivate"])
    r = gen_road.request_record("refvideo", dict(R2V_P, priority=1000))
    assert (r["operation"], r["route"], r["dropped"]) == (
        "referenceVideo.create", "POST /v2/reference-video/create", ["priority"])


# ---------------------------------------------------------------------------
# 5.4 Templates: the gate, one recipe alone, the fill (mutations 6, 9, 11)
# ---------------------------------------------------------------------------

def test_a_template_fills_p_server_side_and_forces_the_engine(catalog):
    req = _video_req(mode="R2V", images=["555"], video_model="v4.0", duration=8,
                     template=dict(TPL_SPEC), ratio="16:9")
    assert req.kind == "refvideo"
    p = req.parameters
    rv = p["referenceVideo"]
    assert p["recipeIds"] == ["2088069539411259426"]
    assert rv["model"] == "v4.2.1"
    assert rv["prompt"] == "PixAI's own prompt"
    assert rv["referenceImageMediaIds"] == ["555"]
    assert rv["referenceVideoMediaIds"] == [CLIP_ID]
    assert rv["inputVideoDurations"] == [10.041667]
    assert rv["duration"] == 8 and rv["ratio"] == "16:9"
    assert {"field": "video_model", "asked": "v4.0", "used": "v4.2.1",
            "why": "the template sets the engine"} in req.adjusted


def test_a_template_length_counts_its_clip_against_the_cap(catalog):
    req = _video_req(mode="R2V", images=["555"], duration=25, template=dict(TPL_SPEC))
    assert req.parameters["referenceVideo"]["duration"] == 20     # 30 - floor(10.04)
    assert [a["field"] for a in req.adjusted] == ["duration"]


@pytest.mark.parametrize("spec", [
    {"tool_id": "no-such-template", "recipe_id": "2088069539411259426"},
    {"tool_id": "open-the-door", "recipe_id": "1111"},                 # not the catalog's
    {"tool_id": "open-the-door"}, "open-the-door"])
def test_a_template_the_catalog_does_not_hold_is_refused_first(catalog, spec):
    with pytest.raises(core.LocalRefusal):
        _video_req(mode="R2V", images=["555"], template=spec)


def test_a_catalog_that_cannot_be_imported_is_not_found(monkeypatch):
    monkeypatch.setitem(sys.modules, "moonglade.video_catalog", None)
    monkeypatch.delattr(moonglade, "video_catalog", raising=False)
    with pytest.raises(core.LocalRefusal):
        _video_req(mode="R2V", images=["555"], template=dict(TPL_SPEC))


@pytest.mark.parametrize("payload", [
    {"mode": "R2V", "images": ["555"], "video_refs": ["777"]},
    {"mode": "R2V", "images": ["555"], "audio_refs": ["888"]},
    {"mode": "R2V", "images": ["555", "556"]},
    {"mode": "I2V", "images": ["555"]}, {"mode": "FLF", "images": ["555", "556"]}])
def test_a_template_rides_alone_and_only_as_a_reference_video(catalog, payload):
    with pytest.raises(core.LocalRefusal):
        _video_req(template=dict(TPL_SPEC), **payload)


def test_mutation_6_a_template_is_quoted_on_the_p_it_sends(catalog, door, monkeypatch):
    req = _video_req(mode="R2V", images=["555"], template=dict(TPL_SPEC))
    seen, kind, body = _priced_and_sent(monkeypatch, door, req)
    assert kind == "refvideo"
    assert seen["priced"] == seen["carded"] == req.parameters == body
    p = req.parameters
    final = gp.final_body("refvideo", body)
    assert final == dict(p["referenceVideo"], **{k: v for k, v in p.items()
                                                 if k != "referenceVideo"})
    assert final["recipeIds"] == ["2088069539411259426"]
    assert seen["priced"]["referenceVideo"]["referenceVideoMediaIds"] == [CLIP_ID]
    assert seen["priced"]["referenceVideo"]["inputVideoDurations"] == [10.041667]
    # The /task-price query differs from the card-checked and sent P in exactly one key: no
    # recipeIds (PixAI's video form quotes `pe`, without them; only the card check `Oe` and the
    # send carry them -- 3.24 review L3).
    from moonglade import pricing as pricing_mod
    q = pricing_mod._task_price_query(object(), body)
    priceable = pricing_mod._PRICE_NESTED | pricing_mod._PRICE_SCALARS
    assert {k for k in body if k in priceable} - set(q) == {"recipeIds"}
    assert set(q) - set(body) == set()
    assert json.loads(q["referenceVideo"]) == body["referenceVideo"]
    assert body["recipeIds"] == ["2088069539411259426"]          # the send keeps it


def test_mutation_9_a_template_never_rides_video(monkeypatch):
    monkeypatch.setattr(pc, "VIDEO_RECIPES_READY", True)
    client, s = _client()
    with pytest.raises(core.LocalRefusal, match="Multi-reference"):
        client.create("video", dict(I2V_P, recipeIds=["2088069539411259426"]))
    assert s.posts == []
    with pytest.raises(core.PixAIError):
        gp.build_shot_video_params("I2V", "x", image_ids=["1"], model="v4.2.1",
                                   recipe_ids=["2088069539411259426"])
    with pytest.raises(core.LocalRefusal):
        recipes_mod.check_params(dict(I2V_P, recipeIds=["2088069539411259426"]))


@pytest.mark.parametrize("ids", [["1", "2"], [], [2088069539411259426], ["abc"], "1"])
def test_one_recipe_id_at_most(ids):
    client, s = _client()
    with pytest.raises(core.LocalRefusal):
        client.create("refvideo", dict(R2V_P, recipeIds=ids))
    assert s.posts == []


def test_one_recipe_on_a_reference_video_passes_the_door():
    client, s = _client()
    client.create("refvideo", dict(R2V_P, recipeIds=["2088069539411259426"]))
    assert _sent(s)[1]["recipeIds"] == ["2088069539411259426"]


def test_the_gate_constant_is_the_doors_one_copy(monkeypatch):
    assert gen_road.VIDEO_RECIPES_READY is pc.VIDEO_RECIPES_READY
    monkeypatch.setattr(pc, "VIDEO_RECIPES_READY", False)
    assert gen_road.VIDEO_RECIPES_READY is False


def _ref_args(tmp_path, **kw):
    base = dict(out=str(tmp_path), token=None, reference_video=True, ref_image=["10"],
                ref_video=None, ref_audio=None, params_json="", prompt="@image1",
                video_model="v4.2.1", duration=5, vmode="basic", audio=False,
                audio_language="english", vchannel="private", kaisuuken_id="", no_card=True,
                confirm=False, task_id="", poll_timeout=600, name_length=60,
                dump_params=False, video_ratio="")
    base.update(kw)
    return SimpleNamespace(**base)


@pytest.fixture
def cli_send(monkeypatch, door):
    """The CLI runners as far as their one create: a session, no card, no polling."""
    monkeypatch.setattr(core, "_make_session", lambda token=None, **k: object())
    monkeypatch.setattr(task_reads_mod, "_poll_task_status", lambda *a, **k: None)
    monkeypatch.setattr(task_reads_mod, "task_detail_gql", lambda *a, **k: {})
    monkeypatch.setattr(gen_cli, "_maybe_dump_params", lambda *a, **k: None)
    monkeypatch.setattr(gen_cli, "_download_video_task", lambda *a, **k: [])
    monkeypatch.setattr(cards_mod, "_preview_card_note", lambda *a, **k: None)
    return door


@pytest.fixture
def real_door(monkeypatch):
    """The REAL create door behind core._create, on a recording session: every check the door
    makes runs, and `posts` shows whether anything would have left."""
    sess = _Session()
    monkeypatch.setattr(core, "_create", lambda session, kind, body:
                        pc.PixAIClient(sess, auth_kind="web-jwt").create(kind, body))
    monkeypatch.setattr(core, "gql_mutate",
                        lambda *a, **k: pytest.fail("a GraphQL create was reached"))
    monkeypatch.setattr(cards_mod, "_apply_kaisuuken", lambda *a, **k: None)
    monkeypatch.setattr(core, "_make_session", lambda *a, **k: object())
    return sess


def test_mutation_11_params_json_recipes_are_refused_by_the_gate(tmp_path, monkeypatch,
                                                                 real_door):
    """While VIDEO_RECIPES_READY is False, any recipeIds on a video kind is refused by the
    door itself -- both CLI runners' --params-json, preview and --confirm alike."""
    monkeypatch.setattr(pc, "VIDEO_RECIPES_READY", False)
    monkeypatch.setattr(task_reads_mod, "_poll_task_status", lambda *a, **k: None)
    monkeypatch.setattr(gen_cli, "_maybe_dump_params", lambda *a, **k: None)
    monkeypatch.setattr(gen_cli, "_download_video_task", lambda *a, **k: [])
    raw = json.dumps(dict(R2V_P, recipeIds=["2088069539411259426"]))
    with pytest.raises(core.LocalRefusal, match="Templates need an update"):
        gen_cli.run_reference_video(_ref_args(tmp_path, params_json=raw))      # the preview
    with pytest.raises(core.LocalRefusal, match="Templates need an update"):
        gen_cli.run_reference_video(_ref_args(tmp_path, params_json=raw, confirm=True))
    vraw = json.dumps(dict(I2V_P, recipeIds=["2088069539411259426"]))
    vargs = dict(out=str(tmp_path), image="111", tail="", prompt="x", negative="", model="",
                 video_model="v4.2.1", duration=5, vmode="basic", audio=False,
                 audio_language="english", video_prompt_helper=False, params_json=vraw,
                 task_id="", token=None, kaisuuken_id="", no_card=True)
    for confirm in (False, True):
        with pytest.raises(core.LocalRefusal, match="Multi-reference"):
            gen_cli.run_generate_video(SimpleNamespace(confirm=confirm, **vargs))
    assert real_door.posts == []
    with pytest.raises(core.LocalRefusal, match="Templates need an update"):
        recipes_mod.check_params(json.loads(raw))


def test_the_gate_closed_refuses_the_web_road_and_the_loom(catalog, monkeypatch, tmp_path,
                                                           real_door):
    from moonglade.gallery import create_app
    from tests.conftest import login_test_client
    monkeypatch.setattr(pc, "VIDEO_RECIPES_READY", False)
    req = _video_req(mode="R2V", images=["555"], template=dict(TPL_SPEC))
    with pytest.raises(core.LocalRefusal, match="Templates need an update"):
        gen_road.submit(object(), req, no_card=True)
    assert real_door.posts == []

    cli = login_test_client(create_app(tmp_path))
    r = cli.post("/api/loom/generate", json={
        "mode": "R2V", "images": ["555"], "prompt": "x", "duration": 5, "origin": "loom-shot",
        "submit_id": "sT", "loom_target": {"board_id": "b1", "card_id": "c1"},
        "template": dict(TPL_SPEC)})
    body = r.get_json() or {}
    assert body.get("state") in ("refused", "not_sent"), body
    assert "Templates need an update" in json.dumps(body)
    assert real_door.posts == []
    monkeypatch.setattr(pc, "VIDEO_RECIPES_READY", True)
    r = cli.post("/api/loom/generate", json={
        "mode": "R2V", "images": ["555"], "prompt": "x", "duration": 5, "origin": "loom-shot",
        "submit_id": "sT2", "loom_target": {"board_id": "b1", "card_id": "c2"},
        "template": dict(TPL_SPEC)})
    assert len(real_door.posts) == 1, r.get_json()
    url, sent = _sent(real_door)
    assert url.endswith("/reference-video/create") and sent["recipeIds"] == [TPL_SPEC["recipe_id"]]


# ---------------------------------------------------------------------------
# 3.2 The length table and its readers (CLI refuses, web snaps)
# ---------------------------------------------------------------------------

def test_the_cli_takes_six_on_v4_and_refuses_out_of_range_before_any_network(tmp_path,
                                                                             cli_send):
    gen_cli.run_reference_video(_ref_args(tmp_path, video_model="v4.0", duration=6))
    for model, d in (("v4.2", 31), ("v3.0.2", 7), ("v4.2.1", 4)):
        with pytest.raises(core.PixAIError, match="nothing was created"):
            gen_cli.run_reference_video(_ref_args(tmp_path, video_model=model, duration=d,
                                                  confirm=True))
        with pytest.raises(core.PixAIError, match="nothing was created"):
            gen_cli.run_generate_video(SimpleNamespace(
                out=str(tmp_path), image="55", tail="", prompt="p", negative="", model="",
                video_model=model, duration=d, vmode="basic", audio=False,
                audio_language="english", video_prompt_helper=False, params_json="",
                task_id="", confirm=True, token=None, kaisuuken_id="", no_card=True))
    assert cli_send == []


def test_the_cli_runners_send_through_the_door_once(tmp_path, cli_send):
    gen_cli.run_reference_video(_ref_args(tmp_path, confirm=True, duration=12))
    gen_cli.run_generate_video(SimpleNamespace(
        out=str(tmp_path), image="55", tail="", prompt="p", negative="", model="",
        video_model="v4.2", duration=30, vmode="basic", audio=False, audio_language="english",
        video_prompt_helper=False, params_json="", task_id="", confirm=True, token=None,
        kaisuuken_id="", no_card=True, camera_movement="", vchannel="private"))
    (k1, b1), (k2, b2) = cli_send
    assert (k1, b1["referenceVideo"]["duration"]) == ("refvideo", 12)
    assert "priority" not in b1 and "modelId" not in b1
    assert (k2, b2["i2vPro"]["duration"]) == ("video", "30")


def test_the_v42_total_on_the_web_road(monkeypatch):
    lens = {"777": 12.4}
    rs = gen_road.RequestResolver(video_duration=lens.get)
    req = gen_road.build_request({"mode": "R2V", "images": ["1"], "video_refs": ["777"],
                                  "prompt": "x", "video_model": "v4.2", "duration": 25},
                                 mode="video", resolve=rs)
    assert req.parameters["referenceVideo"]["duration"] == 17          # floor(30 - 12.4 + 0.25)
    assert req.adjusted[-1]["field"] == "duration" and req.adjusted[-1]["used"] == 17
    with pytest.raises(core.PixAIError, match="couldn't be read"):     # unknown length
        gen_road.build_request({"mode": "R2V", "images": ["1"], "video_refs": ["999"],
                                "prompt": "x", "video_model": "v4.2", "duration": 5},
                               mode="video", resolve=rs)
    # V4.0 has no total rule: the same length is unchanged
    req = gen_road.build_request({"mode": "R2V", "images": ["1"], "video_refs": ["777"],
                                  "prompt": "x", "video_model": "v4.0", "duration": 15},
                                 mode="video", resolve=rs)
    assert req.parameters["referenceVideo"]["duration"] == 15


def test_the_v42_hand_tables():
    for m in ("v4.2", "v4.2.1"):
        assert m in gp.VIDEO_AUDIO_MODELS and m in gp.VIDEO_NO_NEGATIVE_MODELS
        assert m in gp.VIDEO_NO_CAMERA_MODELS and m in gp.VIDEO_RATIO_MODELS
        assert gp.VIDEO_REF_CAPS[m] == {"images": 6, "videos": 2, "audios": 2}
        assert m not in gp.VIDEO_I2V_NO_MODELID_MODELS
        assert gp.VIDEO_MODEL_RATIOS[m] == ("adaptive", "21:9", "16:9", "4:3", "1:1", "3:4",
                                            "9:16")
    assert gp.VIDEO_MODELS["v4.2"]["model_id"] == "2079432504955111333"
    assert gp.VIDEO_MODELS["v4.2.1"]["model_id"] == "2087325148297515304"
    with pytest.raises(core.PixAIError):
        gp.build_reference_video_parameters("x", audio_media_ids=["a", "b", "c"], model="v4.2")
    p = gp.build_shot_video_params("I2V", "x", image_ids=["1"], model="v4.2", negative="n",
                                   camera_movement="zoom")
    assert p["modelId"] == "2079432504955111333"
    assert "negativePrompts" not in p["i2vPro"] and "cameraMovement" not in p["i2vPro"]


def test_the_picker_engines_are_the_cli_choices(monkeypatch, tmp_path):
    captured = {}
    monkeypatch.setattr(gen_cli, "run_reference_video", lambda a: captured.setdefault("a", a))
    monkeypatch.setattr("sys.argv", ["prog", "--reference-video", "--ref-image", "1",
                                     "--video-model", "v4.2", "--out", str(tmp_path)])
    core.main()
    assert captured["a"].video_model == "v4.2"
    monkeypatch.setattr("sys.argv", ["prog", "--reference-video", "--ref-image", "1",
                                     "--video-model", "v3.0", "--out", str(tmp_path)])
    with pytest.raises(SystemExit):
        core.main()


def test_the_cards_text_no_longer_states_a_ticket_rule(monkeypatch, capsys):
    from moonglade import account_api
    monkeypatch.setattr(core, "_make_session", lambda token=None, **k: object())
    monkeypatch.setattr(cards_mod, "list_kaisuukens", lambda s: [
        {"count": 3, "name": "V4.0 card", "category": "video", "model_version_id": "1",
         "task_types": [], "expires": "2026-12-31"}])
    account_api.run_cards(SimpleNamespace(token=None))
    out = capsys.readouterr().out
    assert "PixAI decides how many tickets a clip" in out
    assert "PixAI decides how many a clip takes" in out
    assert "needs 3" not in out and "5s of video each" not in out


# ---------------------------------------------------------------------------
# 3.24 review: fill paths tied to kinds (L1), the recipe's defaults (M1), the CLI (L5)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("fill, image_index", [
    ([{"path": "/referenceVideo/duration", "value": 10}], 0),               # duration is a default
    ([{"path": "/referenceVideo/ratio", "value": "9:16"}], 0),               # so is the ratio
    ([{"path": "/referenceVideo/referenceImageMediaIds/0", "value": "9"}], 0),  # never PixAI's image
    ([{"path": "/referenceVideo/negativePrompt", "value": "x"}], 0),
    ([{"path": "/referenceVideo/prompt", "value": 5}], 0),                   # text only
    ([{"path": "/referenceVideo/referenceVideoMediaIds/0", "value": CLIP_ID}], 0),   # no length
    ([{"path": "/referenceVideo/inputVideoDurations/0", "value": 10.0}], 0),          # no clip
    ([{"path": "/referenceVideo/referenceVideoMediaIds/0", "value": CLIP_ID},
      {"path": "/referenceVideo/inputVideoDurations/1", "value": 10.0}], 0),          # not paired
    ([{"path": "/referenceVideo/referenceVideoMediaIds/0", "value": CLIP_ID},
      {"path": "/referenceVideo/inputVideoDurations/0", "value": None}], 0),
    ([{"path": "/referenceVideo/prompt", "value": "p"}], 1),                 # the owner's at 1
])
def test_a_fill_off_its_kinds_path_is_refused(catalog, fill, image_index):
    catalog["open-the-door"] = dict(TEMPLATE, fill=fill, imageIndex=image_index)
    with pytest.raises(core.LocalRefusal, match="can't be applied"):
        _video_req(mode="R2V", images=["555"], template=dict(TPL_SPEC))


def test_the_recipes_defaults_fill_only_what_the_payload_leaves_out(catalog):
    catalog["open-the-door"] = dict(TEMPLATE, defaults={"seconds": 10, "ratio": "9:16",
                                                        "audio": "japanese"})
    rv = _video_req(mode="R2V", images=["555"], template=dict(TPL_SPEC)).parameters["referenceVideo"]
    assert rv["ratio"] == "9:16" and rv["generateAudio"] is True and rv["audioLanguage"] == "japanese"
    rv = _video_req(mode="R2V", images=["555"], template=dict(TPL_SPEC), ratio="1:1", audio=False,
                    audio_language="english").parameters["referenceVideo"]
    assert rv["ratio"] == "1:1" and rv["generateAudio"] is False and rv["audioLanguage"] == "english"
    catalog["open-the-door"] = dict(TEMPLATE, defaults={"seconds": 10, "ratio": None,
                                                        "audio": "none"})
    rv = _video_req(mode="R2V", images=["555"], template=dict(TPL_SPEC)).parameters["referenceVideo"]
    # No ratio named by either: V4.2 still carries the site's starting one.
    assert rv["ratio"] == "adaptive"
    assert rv["generateAudio"] is True and rv["audioLanguage"] == "none"
    rv = _video_req(mode="R2V", images=["555"], template=dict(TPL_SPEC),
                    audio=False).parameters["referenceVideo"]
    assert rv["generateAudio"] is False, "the owner's switch wins over the recipe's start"


def test_the_cli_refuses_private_mode_where_the_config_has_none_before_any_upload(
        tmp_path, monkeypatch, cli_send):
    monkeypatch.setattr(gen_road, "_engine_takes_private", lambda vmodel: vmodel != "v4.2.1")
    uploads = []
    monkeypatch.setattr(core, "upload_media", lambda *a, **k: uploads.append(a) or "1")
    local = tmp_path / "me.png"
    local.write_bytes(b"x")
    for confirm in (False, True):
        with pytest.raises(core.LocalRefusal, match="private mode"):
            gen_cli.run_reference_video(_ref_args(tmp_path, ref_image=[str(local)],
                                                  confirm=confirm))
    assert uploads == [] and cli_send == []
    gen_cli.run_reference_video(_ref_args(tmp_path, vchannel="normal", confirm=True))
    assert len(cli_send) == 1


def test_the_cli_checks_the_v42_total_before_any_upload(tmp_path, monkeypatch, cli_send):
    uploads = []
    monkeypatch.setattr(core, "upload_media", lambda *a, **k: uploads.append(a) or "1")
    monkeypatch.setattr(gen_cli._media_tools, "duration", lambda path: 22.0)
    clip = tmp_path / "clip.mp4"
    clip.write_bytes(b"x")
    with pytest.raises(core.PixAIError, match="at most 8 s"):
        gen_cli.run_reference_video(_ref_args(tmp_path, ref_video=[str(clip)], duration=10,
                                              video_model="v4.2", vchannel="normal",
                                              confirm=True))
    assert uploads == [] and cli_send == []
