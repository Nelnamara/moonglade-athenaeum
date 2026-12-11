"""moonglade/video_catalog.py -- the read-only video catalog (3.24, DESIGN_3.24 3.1 and 5.1-5.3).

Two lists the Video drawer and the Loom read through GET /api/video/catalog:

* models(): the engines PixAI's public config lists (`tools.i2vPro.models`, read through
  backup._cached_config("tools") -- the ONE config reader and its cache), kept to the engines this
  app knows (gen_params.VIDEO_PICKER_ENGINES), in the config's order. v3.0.2 is kept although the
  config marks it hidden. When the config cannot be read the picker's own order is used.
* templates(): PixAI's video templates, each shaped from its detail and its recipe. Three GET
  reads on the API key through backup._rest_get (the road every other /v2 read here uses):
  GET /ai-tools/video-templates, GET /ai-tools/video-templates/<toolId>, GET /recipes/<recipeId>.
  A template whose detail or recipe cannot be read, whose engine or slot kind is unknown, is left
  out. Cached for a day; clear_cache() is the Control Panel refresh's hook.

Nothing here writes or spends.
"""
import logging
import threading
import time

_log = logging.getLogger(__name__)

# The C1 table, kept as a fallback only: gen_params.video_durations / video_max_total are the truth
# and are read lazily; this copy answers while they are missing.
_FALLBACK_ENGINES = ("v4.2", "v4.2.1", "v4.0", "v4.0.1", "tbkv1.0.1", "tbkv1.0", "v3.0.2")
_FALLBACK_RANGE = {
    "v4.2": {"lo": 5, "hi": 30, "step": 1}, "v4.2.1": {"lo": 5, "hi": 30, "step": 1},
    "v4.0": {"lo": 5, "hi": 15, "step": 1}, "v4.0.1": {"lo": 5, "hi": 15, "step": 1},
    "tbkv1.0": {"lo": 5, "hi": 15, "step": 1}, "tbkv1.0.1": {"lo": 5, "hi": 15, "step": 1},
    "v3.0.2": {"stops": [5, 10]},
}
_FALLBACK_MAX_TOTAL = {"v4.2": 30, "v4.2.1": 30}
_FALLBACK_LABELS = {"v4.2": "V4.2", "v4.2.1": "V4.2 Lite", "v4.0": "V4.0 Preview (full)",
                    "v4.0.1": "V4.0 Lite Preview", "tbkv1.0.1": "Tsubaki Video",
                    "tbkv1.0": "Tsubaki Video Flash", "v3.0.2": "V3.0 Lite"}
_FALLBACK_VERSION_IDS = {"v4.2": "2079432504955111333", "v4.2.1": "2087325148297515304"}

_KNOWN_SLOT_KINDS = {"text": "pixai", "video": "pixai", "image": "user", "setting": "user"}
_UNTIMED_CLIP_S = 15.0           # a clip with no duration counts 15 s, as PixAI's own pricing does
_TTL = 86400.0
_FAIL_TTL = 60.0
_CDN_HOST = "images-ng.pixai.art"

_cache = {}                      # key -> (at, value)
_cache_lock = threading.Lock()
_unknown_logged = set()


def clear_cache():
    with _cache_lock:
        _cache.clear()


def _picker_engines():
    try:
        from moonglade import gen_params as gp
        eng = getattr(gp, "VIDEO_PICKER_ENGINES", None)
        if eng:
            return tuple(eng)
    except Exception:                                           # noqa: BLE001
        pass
    return _FALLBACK_ENGINES


def _range_of(engine):
    try:
        from moonglade import gen_params as gp
        fn = getattr(gp, "video_durations", None)
        if fn:
            return fn(engine)
    except Exception:                                           # noqa: BLE001
        pass
    return _FALLBACK_RANGE.get(engine) or {"stops": [5, 10]}


def _max_total(engine):
    try:
        from moonglade import gen_params as gp
        fn = getattr(gp, "video_max_total", None)
        if fn:
            return fn(engine)
    except Exception:                                           # noqa: BLE001
        pass
    return _FALLBACK_MAX_TOTAL.get(engine)


def _label_of(engine):
    try:
        from moonglade import gen_params as gp
        lab = (gp.VIDEO_MODELS.get(engine) or {}).get("label")
        if lab:
            return lab
    except Exception:                                           # noqa: BLE001
        pass
    return _FALLBACK_LABELS.get(engine) or engine


def _family_of(engine):
    if engine.startswith("tbk"):
        return "Tsubaki"
    if engine.startswith("v4"):
        return "V4.x"
    if engine.startswith("v3"):
        return "V3.x"
    return "Other"


def _model_row(engine, cfg=None):
    sp = (cfg or {}).get("supportsPrivateMode")
    return {"value": engine, "label": _label_of(engine), "family": _family_of(engine),
            "range": _range_of(engine), "maxTotal": _max_total(engine),
            "supportsPrivate": sp if isinstance(sp, bool) else None,
            "hiddenOnPixai": bool((cfg or {}).get("hidden"))}


def models():
    """(rows, source): the picker's engines. source is "pixai" or "fallback"."""
    from moonglade import backup as core
    known = _picker_engines()
    try:
        cfg = core._cached_config("tools")
    except Exception:                                           # noqa: BLE001
        cfg = None
    listed = (((cfg or {}).get("i2vPro") or {}).get("models")) if isinstance(cfg, dict) else None
    if not isinstance(listed, list) or not listed:
        return [_model_row(e) for e in known], "fallback"
    rows, seen = [], set()
    for ent in listed:
        name = str((ent or {}).get("model") or "").strip()
        if not name or name in seen:
            continue
        if name not in known:
            if name not in _unknown_logged:
                _unknown_logged.add(name)
                _log.info("PixAI lists a video engine this version doesn't know: %s", name)
            continue
        seen.add(name)
        rows.append(_model_row(name, ent))
    if not rows:
        return [_model_row(e) for e in known], "fallback"
    return rows, "pixai"


# --- templates ------------------------------------------------------------------------

def _engine_of_version(model_id):
    mid = str(model_id or "")
    if not mid:
        return None
    try:
        from moonglade import gen_params as gp
        for name, ent in gp.VIDEO_MODELS.items():
            if str(ent.get("model_id") or "") == mid:
                return name
    except Exception:                                           # noqa: BLE001
        pass
    for name, vid in _FALLBACK_VERSION_IDS.items():
        if vid == mid:
            return name
    return None


def _words(tool_id):
    s = str(tool_id or "").replace("-", " ").replace("_", " ").strip()
    return s[:1].upper() + s[1:]


_NAMES_URL = "https://cdn.pixai.art/i18n-konjac/en/growth.json"
_NAMES_HOST = "cdn.pixai.art"
_PUB_KINDS = ("text", "image", "video", "duration", "aspectRatio", "audio")


def _read_names():
    """{toolId: English title}: one plain GET of PixAI's public locale file (host-checked,
    short timeout, no credential). {} on any failure."""
    import urllib.parse as _up
    import requests
    if _up.urlparse(_NAMES_URL).netloc != _NAMES_HOST:
        return {}
    r = requests.get(_NAMES_URL, timeout=10)
    if not r.ok:
        return {}
    scenes = (r.json() or {}).get("chat-editing-scene") or {}
    out = {}
    for tid, ent in scenes.items():
        title = (ent or {}).get("title") if isinstance(ent, dict) else None
        if isinstance(title, str) and title.strip():
            out[tid] = title.split(" | ")[0].strip()
    return out


def _names():
    now = time.monotonic()
    with _cache_lock:
        hit = _cache.get("names")
        if hit and (now - hit[0]) < (_TTL if hit[1] else _FAIL_TTL):
            return hit[1]
    try:
        val = _read_names()
    except Exception:                                            # noqa: BLE001
        val = {}
    with _cache_lock:
        _cache["names"] = (now, val)
    return val


def _public(recipe, specs):
    """The publicSlots -> (prompt, fill, imageIndex, defaultSeconds, userSettings) or None."""
    pubs = recipe.get("publicSlots")
    if not isinstance(pubs, list) or not pubs:
        return None
    fill, prompt, img_idx, secs, settings = [], None, None, None, []
    vdurs = [sp.get("duration") for sp in sorted(
        (x for x in specs if isinstance(x, dict) and x.get("kind") == "video"),
        key=lambda x: x.get("slotIndex") or 0)]
    nvid = 0
    for ps in pubs:
        if not isinstance(ps, dict) or ps.get("kind") not in _PUB_KINDS:
            return None
        path = str(ps.get("path") or "")
        if not path.startswith("/referenceVideo/"):
            return None
        kind = ps["kind"]
        if kind == "text":
            if not ps.get("text"):
                return None
            prompt = str(ps["text"])
            fill.append({"path": path, "value": prompt})
        elif kind == "image":
            if img_idx is not None:
                return None                                      # exactly one image slot
            try:
                img_idx = int(path.rsplit("/", 1)[1])
            except (ValueError, IndexError):
                return None
        elif kind == "video":
            if not ps.get("mediaId"):
                return None
            d = vdurs[nvid] if nvid < len(vdurs) else None
            nvid += 1
            try:
                d = float(d) if d else _UNTIMED_CLIP_S
            except (TypeError, ValueError):
                d = _UNTIMED_CLIP_S
            idx = path.rsplit("/", 1)[1]
            fill.append({"path": path, "value": str(ps["mediaId"])})
            fill.append({"path": "/referenceVideo/inputVideoDurations/" + idx, "value": d})
        elif kind == "duration":
            try:
                secs = ps["seconds"] if isinstance(ps["seconds"], int) else float(ps["seconds"])
            except (KeyError, TypeError, ValueError):
                return None
        else:                                                    # aspectRatio, audio
            settings.append(kind)
    if img_idx is None:
        return None
    return prompt, fill, img_idx, secs, settings


def _shape(detail, recipe):
    """One template -> (public object, art url) or None when it must be left out."""
    tool_id = str(detail.get("toolId") or "")
    recipe_id = str(detail.get("recipeId") or "")
    if not tool_id or not recipe_id:
        return None
    engine = _engine_of_version(detail.get("modelId"))
    if engine is None or engine not in _picker_engines():
        return None
    specs = recipe.get("slotSpecs")
    if not isinstance(specs, list) or not specs:
        return None
    slots, clip = [], 0.0
    for sp in sorted((s for s in specs if isinstance(s, dict)),
                     key=lambda s: s.get("slotIndex") or 0):
        kind = sp.get("kind")
        if kind not in _KNOWN_SLOT_KINDS:
            return None                                          # a slot kind we do not know
        dur = sp.get("duration") if kind == "video" else None
        if dur is not None:
            try:
                dur = round(float(dur), 2)
            except (TypeError, ValueError):
                dur = None
        if kind == "video":
            clip += dur if dur else _UNTIMED_CLIP_S
        slots.append({"kind": kind, "owner": _KNOWN_SLOT_KINDS[kind], "duration": dur})
    pub = _public(recipe, specs)
    if pub is None:
        return None
    prompt, fill, img_idx, def_secs, settings = pub
    cover = recipe.get("coverMedia") or {}
    art_url = str(cover.get("thumbnailUrl") or "")
    if not art_url.startswith("https://" + _CDN_HOST + "/"):
        art_url = ""
    tier = detail.get("requiredMembershipTier")
    obj = {"toolId": tool_id, "recipeId": recipe_id, "name": _names().get(tool_id) or _words(tool_id), "engine": engine,
           "engineLabel": _label_of(engine), "membershipTier": tier,
           "art": ("/api/video/template-art/" + tool_id) if art_url else None,
           "prompt": prompt, "slots": slots, "clipSeconds": round(clip, 2),
           "fill": fill, "imageIndex": img_idx, "defaultSeconds": def_secs,
           "userSettings": settings}
    return obj, art_url


def _read_all(session):
    """{"list": [objects], "art": {toolId: url}} or None when the list itself is unreadable."""
    from moonglade import backup as core
    if session is None:
        session = core._make_session(None)
    lst = core._rest_get(session, "/ai-tools/video-templates")
    items = (lst.get("data") if isinstance(lst, dict) else lst) or []
    out, art = [], {}
    for it in items:
        tid = str((it or {}).get("toolId") or "")
        if not tid:
            continue
        try:
            detail = core._rest_get(session, "/ai-tools/video-templates/" + tid) or {}
            rid = str(detail.get("recipeId") or "")
            if not rid.isdigit():
                continue
            recipe = core._rest_get(session, "/recipes/" + rid) or {}
            shaped = _shape(detail, recipe)
        except Exception:                                        # noqa: BLE001
            continue                                             # unreadable recipe: left out
        if shaped:
            out.append(shaped[0])
            if shaped[1]:
                art[tid] = shaped[1]
    return {"list": out, "art": art}


def _loaded(session=None, force=False):
    now = time.monotonic()
    with _cache_lock:
        hit = _cache.get("templates")
        if hit and not force and (now - hit[0]) < (_TTL if hit[1] is not None else _FAIL_TTL):
            return hit[1]
    try:
        val = _read_all(session)
    except Exception:                                            # noqa: BLE001
        val = None
    with _cache_lock:
        _cache["templates"] = (now, val)
    return val


def templates(session=None, force=False):
    val = _loaded(session, force)
    return list(val["list"]) if val else []


def template(tool_id, session=None):
    for t in templates(session):
        if t["toolId"] == str(tool_id or ""):
            return t
    return None


def template_art_url(tool_id):
    val = _loaded()
    return (val or {}).get("art", {}).get(str(tool_id or "")) if val else None


def templates_ready():
    try:
        from moonglade import pixai_client as pc
        return bool(getattr(pc, "VIDEO_RECIPES_READY", False))
    except Exception:                                            # noqa: BLE001
        return False


def catalog(session=None):
    rows, source = models()
    return {"models": rows, "templates": templates(session),
            "templatesReady": templates_ready(), "source": source}
