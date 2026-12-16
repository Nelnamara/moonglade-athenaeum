/* videoDrawerCore.js -- the pure data + helpers of the video Generate drawer, ported VERBATIM
   from static/mg-generate-drawer.js (no-vanilla campaign, component 7 -- the last one). No
   DOM/React dependency, exported individually so the loom node-tests import the real values +
   functions instead of regex-extracting them from a vanilla file. The <VideoDrawer> React
   component consumes all of these. */

// Full site roster, in PixAI's real model-picker order -- newest first, V2.7 last
// (private/VIDEO_MODELS.md, owner screenshots 2026-07-18; the two Tsubaki engines slot in after
// the V4.0 pair exactly where tools.json i2vPro.models lists them, 2026-09-26). All nine are
// selectable; the grid grows to 9 chips.
// This REAL roster is the data source (drift 22): the DC's demo VIDEO_MODELS (rates, demo caps)
// is the visual spec for the ENGINE card / chips / palette only, never swapped in here. The
// '~2.5× cost' chip on V4.0 Preview is not in the DC's caps (fidelity checklist, EXTRA) -- kept:
// it is the roster's own cost caution for the dearest engine, and the roster is the source.
export const MODELS = [
  // V4.2 and V4.2 Lite (3.24, DESIGN_3.24 3.2): the board's tags (LOOK_BOARD_2026-12-11_v42-video
  // mock 1A), "new" drawn as the emerald chip (CAP_KIND).
  { value: "v4.2", label: "V4.2", caps: ["new", "multi-image ref", "video ref", "end frame"] },
  { value: "v4.2.1", label: "V4.2 Lite", caps: ["new", "multi-image ref", "video ref", "end frame"] },
  { value: "v4.0", label: "V4.0 Preview", caps: ["multi-ref", "audio", "15s", "top quality", "~2.5× cost"] },
  { value: "v4.0.1", label: "V4.0 Lite Preview", caps: ["multi-ref", "audio", "15s", "end-frame"] },
  // The version titles PixAI returns for these two ids (PROBE_2026-09-26 V01). tbkv1.0 prices
  // at 2,380/s on the wire against 4,200+/s for tbkv1.0.1 -- hence its 'cheap' chip.
  { value: "tbkv1.0.1", label: "Tsubaki Video", caps: ["multi-ref", "audio", "15s", "end-frame"] },
  { value: "tbkv1.0", label: "Tsubaki Video Flash", caps: ["multi-ref", "audio", "15s", "end-frame", "cheap"] },
  { value: "v3.2", label: "V3.2", caps: ["audio", "prompt-following"] },
  { value: "v3.0.2", label: "V3.0 Lite", caps: ["complex motion", "cheap"] },
  { value: "v3.0", label: "V3.0 (High Consistency)", caps: ["high-consistency", "action presets", "start/end"] },
  { value: "v3.0.1", label: "V3.0 Flash", caps: ["multi-shot", "hires", "fastest", "no card"] },
  { value: "v2.7", label: "V2.7 (High Dynamics)", caps: ["camera moves", "dynamic", "no card"] },
];
// The engines any picker offers, in the fallback order (C1: gen_params.VIDEO_PICKER_ENGINES).
// MODELS keeps V3.2, V3.0, V3.0 Flash and V2.7 so old videos keep their labels and still read,
// collect and remix; they leave the picker as they left PixAI's (DESIGN_3.24 3.2). The live
// order is PixAI's config, through GET /api/video/catalog (pickerModels' `order`).
export const PICKER_ENGINES = ["v4.2", "v4.2.1", "v4.0", "v4.0.1", "tbkv1.0.1", "tbkv1.0", "v3.0.2"];
// The engine the drawer opens on. The DC marks it with an emerald 'default' chip (DC 1846 V4.0
// Lite caps end with ['default','hot']); modelCaps() appends that chip to THIS engine's real caps.
export const DEFAULT_MODEL = "v4.0.1";

// PixAI retires V3.2 video on 2026-11-23 03:00 UTC (their announcement, 10 Nov 2026). Mirror of
// moonglade.backup.VIDEO_MODEL_RETIRED (a parity test holds the two together). MODELS keeps the
// retired engine so old V3.2 videos keep their "V3.2" label; the PICKER and every recipe that
// names a retired engine go through the helpers below. `now` (ms or Date) is an injectable clock.
export const VIDEO_MODEL_RETIRED = { "v3.2": "2026-11-23T03:00:00Z" };
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
// Test seam: pin "now" for every retirement check that is not handed its own instant. It lives on
// globalThis so a bundled copy of this module (the mounted tests build one) reads the same pin.
const videoClock = () => (typeof globalThis.__mgVideoNow === "function" ? globalThis.__mgVideoNow() : Date.now());
export function setVideoClock(fn) { globalThis.__mgVideoNow = typeof fn === "function" ? fn : null; }
export function modelRetired(v, now) {
  const when = VIDEO_MODEL_RETIRED[String(v == null ? "" : v).trim()];
  if (!when) return false;
  const t = now == null ? videoClock() : +now;
  return t >= Date.parse(when);
}
// The engines the picker offers, minus any retired at `now`. `order` is the catalog's engine
// list (GET /api/video/catalog models, PixAI's config order): an engine it lists and this table
// knows is shown in that order; one this table does not know is not shown. No order (the call
// failed, or listed nothing this table knows) falls back to PICKER_ENGINES.
export function pickerModels(now, order) {
  const known = (v) => PICKER_ENGINES.indexOf(v) >= 0 && MODELS.some((m) => m.value === v);
  let vals = Array.isArray(order) ? order.map((v) => String(v == null ? "" : v).trim()).filter(known) : [];
  vals = vals.filter((v, i) => vals.indexOf(v) === i);
  if (!vals.length) vals = PICKER_ENGINES.slice();
  return vals.map((v) => MODELS.find((m) => m.value === v)).filter((m) => m && !modelRetired(m.value, now));
}
// The engine order a catalog answer gives (its models' values), or null when it has none.
export function catalogOrder(catalog) {
  const ms = catalog && Array.isArray(catalog.models) ? catalog.models : null;
  if (!ms || !ms.length) return null;
  return ms.map((m) => (m && typeof m === "object" ? m.value : m));
}
// The one-line note when a retired engine falls to the default.
export function retiredNote(v) {
  const m = MODELS.find((x) => x.value === v);
  const d = MODELS.find((x) => x.value === DEFAULT_MODEL);
  const when = new Date(VIDEO_MODEL_RETIRED[v]);
  return (m ? m.label : v) + " was retired by PixAI on " + when.getUTCDate() + " " + MONTHS[when.getUTCMonth()]
    + "; using " + (d ? d.label : DEFAULT_MODEL) + " instead.";
}
// Free-card eligibility per engine (real roster: the two 'no card' engines). Absent => cards
// apply. Static capability knowledge for the ENGINE card's meta line (DC 2900 videoModelMeta) --
// the PRICE, and whether a card actually covers THIS clip, stays CostBadge's truth.
// null => NO claim either way: the Tsubaki engines' card coverage is unobserved (and the site
// lets a non-member generate on them without a card), so the meta line defers to the badge.
export const MODEL_CARD = { "v3.0.1": false, "v2.7": false, "tbkv1.0": null, "tbkv1.0.1": null,
  // V4.2's card coverage is unobserved (the account holds no cards, DESIGN_3.24 6): no claim.
  "v4.2": null, "v4.2.1": null };
// The meta-line / chip-title wording for each MODEL_CARD value, in one place.
export function cardClaim(v) {
  const c = MODEL_CARD[v];
  return c === false ? "never card-covered" : c === null ? "card coverage checked at price time" : "V4.0 cards apply";
}
// The DC's capStyle kind tiers (DC 1877-1880): 'hot' = emerald, 'crown' = pink, else plain.
// Mapped by cap TEXT so the real caps above stay plain strings.
export const CAP_KIND = { "top quality": "crown", "cheap": "hot", "fastest": "hot", "default": "hot", "new": "hot" };
// [label, kind] pairs for the chip row: the engine's real caps, plus 'default' on DEFAULT_MODEL.
export function modelCaps(v) {
  const m = MODELS.find((x) => x.value === v);
  const caps = (m ? m.caps : []).map((c) => [c, CAP_KIND[c] || ""]);
  if (v === DEFAULT_MODEL) caps.push(["default", "hot"]);
  return caps;
}
// DC 2900: videoModelMeta = maxDur + 's max · ' + (card ? 'V4.0 cards apply' : 'never card-covered').
export function modelMeta(v) {
  return rangeTop(durationRange(v)) + "s max · " + cardClaim(v);
}
export const SHOT_LABEL = { i2v: "First Frame", flf: "First & Last", r2v: "Multi-Reference" };

// Per-model reference/frame-mode gating -- which of the i2v/flf/r2v vmode buttons a given model
// supports (private/GENERATOR_SURFACE.md, owner screenshots 2026-07-18): Multi-Reference (r2v)
// is exclusive to the V4.0 pair; First+Last (flf) is on the three V3.0-gen models; V2.7 and V3.0
// Flash are First Frame only.
//
// The Tsubaki engines take all three (owner ruling 2, 2026-09-26). Their First Frame / First &
// Last half (i2vPro) is BUNDLE-GROUNDED (helper--EEE6Q9r.js `I()`, the field picker `X`) and
// price-quoted (21,000 for 5 s, 63,000 for 15 s on tbkv1.0.1); no tbkv i2vPro task is on the
// wire yet -- the owner's first First Frame run is the dispatch proof. Multi-Reference's STORED
// shape is on the wire (both of his tbkv tasks), but those were made on the site's REST
// reference-video route with no numeric modelId; this app submits referenceVideo over GraphQL
// with tbkv's own modelId, and that submit has not run yet -- a drawer Multi-Reference run on
// tbkv is its own dispatch proof. The tbkv i2vPro block carries only picker X's fields:
// model, mediaId, usePromptsHelper, prompts, mode, duration, tailMediaId, generateAudio,
// audioLanguage (no negative, no camera -- see MODEL_FIELDS).
export const MODEL_VMODES = {
  "v4.2": ["i2v", "flf", "r2v"],
  "v4.2.1": ["i2v", "flf", "r2v"],
  "v4.0": ["i2v", "flf", "r2v"],
  "v4.0.1": ["i2v", "flf", "r2v"],
  "tbkv1.0.1": ["i2v", "flf", "r2v"],
  "tbkv1.0": ["i2v", "flf", "r2v"],
  "v3.2": ["i2v", "flf"],
  "v3.0.2": ["i2v", "flf"],
  "v3.0": ["i2v", "flf"],
  "v3.0.1": ["i2v"],
  "v2.7": ["i2v"],
};

// LENGTHS (3.24, DESIGN_3.24 3.2 and 4; contract C1). One range per engine replaces the old
// MODEL_MAXDUR / MODEL_DURATIONS / durationAllowed / DURATIONS / snapDuration: any whole second
// from lo to hi (6 s included wherever the range has it), or a short list of stops (V3.0 Lite:
// 5 or 10). gen_params.video_durations is the Python twin, and a test holds the two tables equal.
export const DURATION_RANGE = {
  "v4.2": [5, 30, 1], "v4.2.1": [5, 30, 1],
  "v4.0": [5, 15, 1], "v4.0.1": [5, 15, 1],
  "tbkv1.0": [5, 15, 1], "tbkv1.0.1": [5, 15, 1],
  "v3.0.2": { stops: [5, 10] },
};
// The engines whose reference video seconds count against the output: input + output <= 30.
export const MAX_TOTAL = { "v4.2": 30, "v4.2.1": 30 };
export const TOTAL_SLACK = 0.25; // PixAI's quarter-second slack on the reference + output limit
// Every other engine (V3.2, V3.0, V3.0 Flash, V2.7: read-only, no picker offers them) keeps the
// lengths it took before 3.24, as stops.
const LEGACY_STOPS = [5, 6, 10];

// {lo, hi, step} or {stops} for an engine. `inputSeconds` (optional) is the reference video
// seconds the output shares a total with -- a template's own clip, the owner's video refs -- and
// lowers hi on a MAX_TOTAL engine to total - input (never below lo: the server refuses past it).
export function durationRange(model, inputSeconds) {
  const r = DURATION_RANGE[String(model == null ? "" : model).trim()];
  if (!r) return { stops: LEGACY_STOPS.slice() };
  if (!Array.isArray(r)) return { stops: r.stops.slice() };
  const [lo, top, step] = r;
  let hi = top;
  const cap = MAX_TOTAL[model];
  const extra = Number(inputSeconds);
  // PixAI's form: floor(cap - raw reference seconds + 0.25) -- gen_params.video_output_top.
  if (cap && isFinite(extra) && extra > 0) hi = Math.max(lo, Math.min(top, Math.floor(cap - extra + TOTAL_SLACK)));
  return { lo, hi, step };
}
export function rangeBottom(r) { return r.stops ? r.stops[0] : r.lo; }
export function rangeTop(r) { return r.stops ? r.stops[r.stops.length - 1] : r.hi; }
// "5–30 s", or "5 or 10 s" for stops (the board's words).
export function rangeText(r) {
  if (!r.stops) return r.lo + "–" + r.hi + " s";
  const st = r.stops;
  return (st.length > 1 ? st.slice(0, -1).join(", ") + " or " + st[st.length - 1] : String(st[0])) + " s";
}
export function rangeFits(r, d) {
  d = Number(d);
  if (r.stops) return r.stops.indexOf(d) >= 0;
  return Number.isInteger(d) && d >= r.lo && d <= r.hi;
}
export function durationFits(model, d, inputSeconds) { return rangeFits(durationRange(model, inputSeconds), d); }
// A length the engine takes: clamped into the range (whole seconds), or the nearest stop (a tie
// goes to the shorter one). Not a number reads as the engine's shortest.
export function clampDuration(model, d, inputSeconds) {
  const r = durationRange(model, inputSeconds);
  d = Number(d);
  if (!isFinite(d)) return rangeBottom(r);
  if (r.stops) return r.stops.reduce((best, v) => (Math.abs(v - d) < Math.abs(best - d) ? v : best));
  return Math.min(r.hi, Math.max(r.lo, Math.round(d)));
}

// Per-engine fields, mirroring moonglade_backup.VIDEO_NO_NEGATIVE_MODELS / VIDEO_NO_CAMERA_MODELS:
// the Tsubaki panel has no negative prompt and no camera. The drawer shows both controls
// disabled there, and buildPayload sends '' / 'unset' -- typed text stays in the box, unsent.
// Absent => both taken (v4.0.1 with a negative is on the wire and rendered).
export const MODEL_FIELDS = {
  // V4.2's panel has no camera and no negative prompt (PROBE_2026-12-11 2).
  "v4.2": { negative: false, camera: false },
  "v4.2.1": { negative: false, camera: false },
  "tbkv1.0": { negative: false, camera: false },
  "tbkv1.0.1": { negative: false, camera: false },
};
export function modelTakes(model, field) {
  const f = MODEL_FIELDS[model];
  return !f || f[field] !== false;
}

// Per-engine Multi-Reference caps, mirroring moonglade_backup.VIDEO_REF_CAPS (the tbkv panel's
// multiReference: 6 images, 0 videos, 3 audio). Absent => this drawer's own banks (6 images,
// 3 videos, 1 audio slot). A video cap of 0 HOLDS the video refs (never deletes them) and keeps
// them out of the payload; the server refuses them on such an engine as a backstop.
export const MODEL_REFCAPS = {
  // V4.2: 6 images, 2 videos, 2 audios as the site offers them (the server allows 10/5/5).
  "v4.2": { images: 6, videos: 2, audios: 2 },
  "v4.2.1": { images: 6, videos: 2, audios: 2 },
  "tbkv1.0": { images: 6, videos: 0, audios: 3 },
  "tbkv1.0.1": { images: 6, videos: 0, audios: 3 },
};
const DEFAULT_REFCAPS = { images: 6, videos: 3, audios: 1 };
export function refCap(model, kind) {
  const c = MODEL_REFCAPS[model];
  return (c && c[kind] != null) ? c[kind] : DEFAULT_REFCAPS[kind];
}

// The primary bank's label per mode (DC 2851/2858 bank.label; casing is the DC's).
export const MODE_LBL = { i2v: "Start frame", flf: "Start frame", r2v: "Image references" };
export const MODE_PH = {
  i2v: "Describe the motion — ‘slow cinematic pan right, gentle waves…’",
  flf: "Describe the transition from start frame to end frame…",
  r2v: "Type @image1 / @video1 / @audio1 to cite a ref — it becomes a chip — ‘the girl from @image1 dances to @audio1…’",
};
// The channel captions, PixAI's own. The internal value "enhanced" is HISTORICAL: the site
// renamed this channel Normal/Enhanced -> Normal/Private on 2026-08-18 and this is a
// display-only relabel by decision -- the value stays "enhanced" and the wire field stays
// is_private/isPrivate, so nothing about what gets submitted moved.
export const CHANNEL_CAP = {
  normal: "Please keep creations SFW",
  enhanced: "Private — when selected, your generated works cannot be published",
};
// The CAMERA <select>'s options, value + label, in the DC's exact order (DC 1405-1411). The
// values are PixAI's i2vPro.cameraMovement keys (unchanged); the labels are the DC's.
export const CAMERA_OPTS = [
  ["unset", "Unset"], ["horizontal", "Horizontal"], ["pan", "Pan"], ["roll", "Roll"],
  ["tilt", "Tilt"], ["vertical-pan", "Vertical pan"], ["zoom", "Zoom"],
];
// The audio-language <select>'s options (DC 1435-1438 draws the first four). 'none' = SE only
// is a REAL PixAI value (moonglade_backup.VIDEO_AUDIO_LANGS), so it stays -- real capability
// over the DC's demo list, the same call as the engine roster; owner to rule if it should go.
export const AUDIO_LANGS = [
  ["english", "English"], ["japanese", "Japanese"], ["chinese", "Chinese"], ["korean", "Korean"],
  ["none", "SE only (no dialogue)"],
];

// The output aspect ratio (reference 36, PixAI's Tsubaki Video Multi-Reference popover on the
// prompt bar; lane w2-small 2026-09-28). Mirrors moonglade_backup.VIDEO_RATIOS and
// VIDEO_RATIO_MODELS: the Tsubaki pair, Multi-Reference only, PixAI's own set and order.
// "adaptive" is Auto -- PixAI infers the frame from the references, and nothing is sent.
export const VIDEO_RATIOS = ["adaptive", "1:1", "2:3", "3:2", "3:4", "4:3", "9:16", "16:9", "21:9"];
export const RATIO_MODELS = { "tbkv1.0": true, "tbkv1.0.1": true, "v4.2": true, "v4.2.1": true };
// An engine's own ratio list where it is not all of VIDEO_RATIOS: V4.2 offers 7 of the 9
// (PROBE_2026-12-11 2: adaptive, 21:9, 16:9, 4:3, 1:1, 3:4, 9:16), kept in VIDEO_RATIOS' order.
const MODEL_RATIOS = {
  "v4.2": ["adaptive", "1:1", "3:4", "4:3", "9:16", "16:9", "21:9"],
  "v4.2.1": ["adaptive", "1:1", "3:4", "4:3", "9:16", "16:9", "21:9"],
};
export function ratiosFor(model) { return MODEL_RATIOS[model] || VIDEO_RATIOS; }

// QUALITY, Basic | Professional (3.24, DESIGN_3.24 3.3). The drawer opens on the owner's saved
// choice -- one choice, kept when he switches engine (board, "Already settled") -- else the
// engine's own default: Basic on V4.2 and V4.2 Lite, Professional on the rest (today's). The
// choice lives in the account's prefs store (/api/account/prefs) under VIDEO_PREFS_KEY, the same
// store and shape the Generate dock keeps its settings in (genPrefs.js, key gen.image). The
// Loom keeps its own rule (the project's draft flag) and states quality in every prefill.
export const VIDEO_PREFS_KEY = "gen.video";
export const QUALITIES = ["basic", "professional"];
const BASIC_FIRST = ["v4.2", "v4.2.1"];
export const defaultQuality = (model) => (BASIC_FIRST.indexOf(model) >= 0 ? "basic" : "professional");
// The saved choice read back from the store, checked: anything else is no choice ("").
export const savedQuality = (v) => (v && typeof v === "object" && !Array.isArray(v) && QUALITIES.indexOf(v.quality) >= 0 ? v.quality : "");
export const openingQuality = (saved, model) => (QUALITIES.indexOf(saved) >= 0 ? saved : defaultQuality(model));
export const ratioLabel = (r) => (r === "adaptive" || !r ? "Auto" : r);
// Offered only where the server can send it: a ratio engine in Multi-Reference. A template
// never hides it: its recipe only sets the starting value (C5 `defaults`), as PixAI's form does.
export function ratioOffered(s) {
  return !!(s && s.mode === "r2v" && RATIO_MODELS[s.model]);
}
// The audio switch is always the owner's: a template only sets where it starts (C5 `defaults`).
export function audioOffered() { return true; }
// What the payload carries: the pick, when it is offered, this engine has it and it is not
// Auto; else "" (key absent).
export function ratioForPayload(s) {
  const r = s && s.ratio;
  return ratioOffered(s) && r && r !== "adaptive" && ratiosFor(s.model).indexOf(r) >= 0 ? r : "";
}

// A slot item: {media_id, thumb, is_nsfw[, duration]}. Accepts either media_id or the mid alias,
// and fills a default /thumbs/<id>.jpg when no thumb is given (a prefilled slot may carry a local
// data-URL). A video's seconds ride along when the host knows them (V4.2 counts them against
// its 30 s total -- inputSeconds); never sent, the payload carries media ids only.
export function refItem(r) {
  const mid = String(r.media_id || r.mid);
  const out = { media_id: mid, thumb: r.thumb || ("/thumbs/" + mid + ".jpg"), is_nsfw: !!r.is_nsfw };
  const d = Number(r.duration != null ? r.duration : r.video_duration);
  if (isFinite(d) && d > 0) out.duration = d;
  return out;
}

/* ---- PURE spend-critical state transitions -------------------------------------------------
   These operate on a plain drawer-state object -- {mode, slots, imgSlots, vidSlots, audSlot,
   model, duration, camera, quality, channel, audioGen, audioLanguage, videoHelper, negative,
   modeNote} -- with
   NO DOM and NO React. They are the SAME functions the <VideoDrawer> component drives AND the loom
   node-tests hit directly (med-mg-generate-drawer-mode-carry, med2-mg-generate-drawer-prefill-leak,
   ...), so the money-bug regressions they pin -- one shot's media reaching another shot's PAID
   payload -- are verified by executing the real transition, not a source-presence proxy. The
   vanilla entangled this logic in <mg-generate-drawer>'s class methods (this._slots + this.
   _renderSlots()); the no-vanilla port (2026-08-08) is where it finally separates from the paint.

   Mode/slot banks: i2v/flf keep their frames in `slots` ([0]=Start, [1]=End for flf); r2v (Multi-
   Reference) keeps picks in the separate imgSlots/vidSlots/audSlot banks. A mode switch NEVER
   writes a priced slot from the r2v banks (that was M27's reverted "carry" -- it put a style-
   reference the user picked into the primary input of a paid render). */

export function primaryBank(s) { return s.mode === "r2v" ? s.imgSlots : s.slots; }
export function setPrimaryBank(s, arr) { if (s.mode === "r2v") s.imgSlots = arr; else s.slots = arr; }

// The DC's Multi-Reference bank shape (DC 2847-2856): the FILLED slots plus ONE trailing empty
// '+ image' / '+ video' slot auto-appended while under the cap -- no separate add control, and
// never two empty slots at once. The backing arrays may still carry an explicit null (the [null]
// seed applyMode/prefill leave), so this maps the paint back onto real indices: `filled` are the
// picks with the index a remove/re-pick must address; `nextIndex` is where the trailing slot's
// pick lands (the first hole, else the end), or -1 at the cap.
export function bankView(arr, max) {
  const filled = [];
  let hole = -1;
  (arr || []).forEach((item, index) => {
    if (item && item.media_id) filled.push({ item, index });
    else if (hole < 0) hole = index;
  });
  const nextIndex = filled.length >= max ? -1 : (hole >= 0 ? hole : (arr || []).length);
  return { filled, nextIndex };
}

// What the Multi-Reference banks are holding, as the DC phrases it (DC 2222-2226): comma-joined
// '<n> image ref(s)', '<n> video ref(s)'. The audio ref rides along when one is held -- the DC has
// no audio bank to name, but this drawer does (owner-locked PixAI parity), and a notice that
// stays silent about a held audio ref is the M27 shape again.
export function heldList(s) {
  const imgs = s.imgSlots.filter((x) => x && x.media_id).length;
  const vids = s.vidSlots.filter((x) => x && x.media_id).length;
  const held = [];
  if (imgs) held.push(imgs + (imgs === 1 ? " image ref" : " image refs"));
  if (vids) held.push(vids + (vids === 1 ? " video ref" : " video refs"));
  if (s.audSlot && s.audSlot.media_id) held.push("the audio ref");
  return held;
}

// The notice shown when a USER gesture leaves Multi-Reference for a mode that can't display its
// picks: NAME what is held (nothing is destroyed -- the r2v banks are untouched), never carry it.
// Copy is the DC's pickShot heldNote verbatim (DC 2225-2227). `_m` (the target mode) is kept for
// the call signature; the DC copy does not name it.
export function heldRefsNotice(s, _m) {
  const held = heldList(s);
  if (!held.length) return "";
  return "Still held for Multi-Reference: " + held.join(", ") + ". Nothing was deleted.";
}

// Slot-bank transition for a mode change. `userDriven` gates ONLY the held-refs notice: a real
// click leaving r2v names what it can't carry; a host re-sync (prefill/gating) stays silent, so a
// sentence about the PREVIOUS shot's refs never sits over the NEW shot's slots. Mutates s.
export function applyMode(s, m, userDriven) {
  const from = s.mode;
  s.mode = m;
  if (m === "i2v") s.slots = [s.slots[0] || null];
  else if (m === "flf") s.slots = [s.slots[0] || null, s.slots[1] || null];
  else {
    // r2v: ensure each bank carries at least its one empty slot, matching the vanilla's
    // _renderSlots/_renderVidSlots normalization. Without normalizing vidSlots here the render's
    // `vidSlots.length ? vidSlots : [null]` fallback fabricates a slot the backing array doesn't
    // have, so a first "+ add" click just re-derives the same single slot (a no-op).
    if (!s.imgSlots.length) s.imgSlots = [null];
    if (!s.vidSlots.length) s.vidSlots = [null];
  }
  s.modeNote = (userDriven && from === "r2v" && m !== "r2v") ? heldRefsNotice(s, m) : "";
}

// The held-video-refs note an engine with a video cap of 0 shows (see applyModelGating).
const NO_VIDEO_REFS_NOTE = " takes no video references.";

// Where a (mode, duration) lands on an engine: the mode it supports (the LAST supported one when
// it lacks this one, as the DC picks it -- V3.2 from Multi-Reference lands on First & Last), and
// the duration clamped into its range (durationRange; `inputSeconds` is the reference video
// seconds a V4.2 total counts -- see inputSeconds). Pure, and the ONE copy of that
// rule: applyModelGating below applies it to the drawer's state, and the Loom computes a shot's
// mode/duration from it (issue #90, C5) so a card prices and sends what the drawer would show.
// `mode` is a drawer vmode in any case ("R2V" reads as "r2v"); out is always lowercase. Anything
// that is not i2v/flf (V2V, blank) is a mode no engine lists, so it lands on the engine's last
// one -- r2v where the engine has it -- which is exactly drawerModeFor's collapse followed by
// gating, so a raw card mode and its drawer mode give the same answer.
export function gatedShot(mode, duration, model, inputSeconds) {
  const allowed = MODEL_VMODES[model] || ["i2v", "flf", "r2v"];
  const want = String(mode == null ? "" : mode).toLowerCase();
  const m = allowed.indexOf(want) === -1 ? allowed[allowed.length - 1] : want;
  const d = durationFits(model, duration, inputSeconds) ? Number(duration) : clampDuration(model, duration, inputSeconds);
  return { mode: m, duration: d };
}

/* ---- VIDEO TEMPLATES (3.24, DESIGN_3.24 5; board 2A) -----------------------------------------
   A template is one of PixAI's recipes, read from GET /api/video/catalog (contract C2):
   {toolId, recipeId, name, engine, engineLabel, membershipTier, art, prompt, slots, clipSeconds},
   each slot {kind: text|image|video|setting, owner: user|pixai, duration}. The slots drive the
   drawer, never one fixed layout (review 8): an image the owner fills is a slot box ("Your
   picture"); a clip, a picture or the prompt PixAI fills is shown, fixed, with no remove; the
   owner's setting is the length. A slot this table does not know hides the template, and so does
   an engine the picker does not offer. */
// The role of a slot, by its kind (the owner only splits an image or a text). C5 adds the kinds
// PixAI's publicSlots name: duration (the slider's start), aspectRatio and audio (the owner's
// settings); C2's "setting" is the length too.
export function templateSlotRole(slot) {
  const kind = String((slot && slot.kind) || "");
  const owner = String((slot && slot.owner) || "").toLowerCase();
  if (kind === "image") return owner === "pixai" ? "pixai-picture" : "picture";
  if (kind === "video") return "clip";
  if (kind === "text") return owner === "user" ? "own-prompt" : "prompt";
  if (kind === "setting" || kind === "duration") return "length";
  if (kind === "aspectRatio") return "ratio";
  if (kind === "audio") return "audio";
  return "";
}
export function templateUsable(t, now) {
  if (!t || !t.toolId || !t.recipeId || !t.engine) return false;
  if (!pickerModels(now).some((m) => m.value === t.engine)) return false;
  const slots = Array.isArray(t.slots) ? t.slots : [];
  // A clip of unknown length is refused, never guessed (DESIGN_3.24 3.2): the server leaves such
  // a template out, and so does the shelf.
  return slots.every((sl) => !!templateSlotRole(sl) && (templateSlotRole(sl) !== "clip" || Number(sl.duration) > 0));
}
// "open-the-door" -> "Open the door" (the board's labels until PixAI's English names are read).
export function templateWords(toolId) {
  const w = String(toolId || "").split("-").filter(Boolean);
  return w.map((x, i) => (i ? x : x.charAt(0).toUpperCase() + x.slice(1))).join(" ");
}
// The templates a catalog answer offers, usable ones only, in its order, each with a name.
export function catalogTemplates(catalog, now) {
  const ts = catalog && Array.isArray(catalog.templates) ? catalog.templates : [];
  return ts.filter((t) => templateUsable(t, now)).map((t) => ({ ...t, name: t.name || templateWords(t.toolId) }));
}
// The template's slots by role, in its own order.
export function templateSlots(t) {
  return (t && Array.isArray(t.slots) ? t.slots : []).map((sl) => ({ role: templateSlotRole(sl),
    duration: Number(sl && sl.duration) > 0 ? Number(sl.duration) : null }));
}
export function templatePictureCount(t) { return templateSlots(t).filter((x) => x.role === "picture").length; }
export function templateHasPixaiPrompt(t) { return templateSlots(t).some((x) => x.role === "prompt"); }
// The seconds of the clips PixAI's recipe adds: the catalog's clipSeconds (the raw sum, unrounded,
// so the slider's top is the server's floor(30 - raw + 0.25)), else the clips' own lengths. A clip
// without one makes the template unusable (templateUsable), so it never reaches here.
export function templateClipSeconds(t) {
  if (t && t.clipSeconds != null && isFinite(Number(t.clipSeconds))) return Math.max(0, Number(t.clipSeconds));
  return templateSlots(t).filter((x) => x.role === "clip").reduce((n, x) => n + (x.duration != null ? x.duration : 0), 0);
}
// The form's starting values a recipe names (C5 `defaults`: seconds, ratio, audio), each null
// when it names none. The first 3.24 catalog shape carried only defaultSeconds.
export function templateDefaults(t) {
  const d = (t && t.defaults && typeof t.defaults === "object") ? t.defaults : {};
  const secs = d.seconds != null ? d.seconds : (t ? t.defaultSeconds : null);
  return { seconds: secs != null && isFinite(Number(secs)) ? Number(secs) : null,
    ratio: typeof d.ratio === "string" && d.ratio ? d.ratio : null,
    audio: typeof d.audio === "string" && d.audio ? d.audio.toLowerCase() : null };
}
// The words the drawer shows (and the badge's idle note) while a shot names a template this
// drawer cannot apply: the catalog has not loaded, failed, or no longer lists it. Go and the
// price are blocked -- a template shot is never sent as a plain reference video.
export const TEMPLATE_UNAVAILABLE = "This shot's template isn't available right now — nothing will be sent";
export function templateBlocked(s) { return !!(s && s.templateMissing); }
// What a send carries for the template (contract C3/C5): its two ids, never the fill values --
// the server fills the body from its own catalog.
export function templatePayload(t) { return { recipe_id: String(t.recipeId), tool_id: String(t.toolId) }; }

// The reference video seconds an output on `model` shares its total with: the template's clips,
// plus the owner's own video references that go out on that engine whose seconds are known
// (an unknown one is the server's to refuse -- DESIGN_3.24 3.2). Only Multi-Reference sends
// video references. 0 on an engine with no total rule.
export function inputSeconds(s, model) {
  const m = model || (s && s.model);
  if (!s || !MAX_TOTAL[m]) return 0;
  if (s.template) return templateClipSeconds(s.template);
  if (s.mode !== "r2v") return 0;
  return (s.vidSlots || []).filter((x) => x && x.media_id).slice(0, refCap(m, "videos"))
    .reduce((n, x) => n + (Number(x.duration) > 0 ? Number(x.duration) : 0), 0);
}

// Picking a template (or the one already on: that removes it). The drawer as it was is kept,
// once, so Remove puts back the engine, the shot mode, the length and the slots; the prompt box is never
// touched (the drawer shows the template's prompt in its place). The engine is the template's,
// the shot mode Multi-reference, the owner's first picture carries into "Your picture", and his
// video and audio references are not sent beside a recipe (one recipe, alone -- DESIGN_3.24
// 5.4). Length and Basic / Professional stay his; gating clamps the length to the template's
// range. Mutates s.
export function applyTemplate(s, t, now) {
  if (!t) return removeTemplate(s, now);
  if (s.template && s.template.toolId === t.toolId) return removeTemplate(s, now);
  if (!s.template) {
    s.preTemplate = { model: s.model, mode: s.mode, duration: s.duration, slots: (s.slots || []).slice(),
      imgSlots: (s.imgSlots || []).slice(), vidSlots: (s.vidSlots || []).slice(), audSlot: s.audSlot || null,
      ratio: s.ratio, audioGen: s.audioGen, audioLanguage: s.audioLanguage };
  }
  s.templateMissing = "";
  holdTemplate(s, t);
  s.modeNote = "";
  // The form starts where the recipe says (C5 `defaults`), as PixAI's own form pre-fills it, and
  // every one of these stays the owner's to change: the length (gating clamps it into the
  // template's range -- V4.2: 30 - the clip's seconds), the ratio, and the audio language: any
  // value turns audio on in that language, and "none" is PixAI's "SE Only" (sound effects, no
  // speech) -- its label in PixAI's own strings; audio OFF is a separate switch no recipe sets.
  const d = templateDefaults(t);
  if (d.seconds != null) s.duration = Math.round(d.seconds);
  if (d.ratio && VIDEO_RATIOS.indexOf(d.ratio) >= 0) s.ratio = d.ratio;
  if (d.audio && AUDIO_LANGS.some(([v]) => v === d.audio)) { s.audioGen = true; s.audioLanguage = d.audio; }
  applyModelGating(s, false, now);
}
// What a template holds while it is on: its engine, Multi-reference, the owner's first picture in
// "Your picture" (and empty boxes for any more it takes), none of his video or audio references.
function holdTemplate(s, t) {
  const first = (primaryBank(s) || []).find((x) => x && x.media_id) || null;
  s.template = t;
  s.model = t.engine;
  s.mode = "r2v";
  const n = Math.max(1, templatePictureCount(t));
  s.imgSlots = [first].concat(Array(n - 1).fill(null));
  s.vidSlots = [null];
  s.audSlot = null;
}
export function removeTemplate(s, now) {
  const was = s.preTemplate;
  s.template = null;
  s.preTemplate = null;
  if (was) {
    s.model = was.model; s.mode = was.mode; s.slots = was.slots; s.imgSlots = was.imgSlots;
    if (was.duration != null) s.duration = was.duration;
    s.vidSlots = was.vidSlots; s.audSlot = was.audSlot;
    if (was.ratio !== undefined) s.ratio = was.ratio;
    if (was.audioGen !== undefined) s.audioGen = was.audioGen;
    if (was.audioLanguage !== undefined) s.audioLanguage = was.audioLanguage;
  }
  s.modeNote = "";
  applyModelGating(s, false, now);
}

// Dims modes a model doesn't support (MODEL_VMODES) + switches off an invalid one; clamps
// duration to the model's cap. `userDriven` gates the notice: a real engine pick that drops the
// shot mode explains itself in the DC's pickVideoModel words (DC 2232-2246) -- '<engine> has no
// <dropped mode>, so the shot mode switched to <new mode>.' + what the r2v banks still hold; a
// host re-sync (prefill) stays silent. The target is the LAST supported mode, as the DC picks
// it (V3.2 from Multi-Reference lands on First & Last, not First Frame). Spend-safe either way:
// applyMode only ever re-shapes the i2v/flf `slots` bank the user filled; the r2v banks are
// never carried into it.
export function applyModelGating(s, userDriven, now) {
  if (modelRetired(s.model, now)) s.model = DEFAULT_MODEL;   // safety net: a retired engine is never priced or sent
  // A template holds the engine and the shot mode (DESIGN_3.24 5.2): nothing moves them off.
  if (s.template) { s.model = s.template.engine; s.mode = "r2v"; }
  const g = gatedShot(s.mode, s.duration, s.model, inputSeconds(s));
  if (g.mode !== s.mode) {
    const from = s.mode, to = g.mode;
    applyMode(s, to, userDriven);
    if (userDriven) {
      const m = MODELS.find((x) => x.value === s.model);
      const held = heldList(s);
      s.modeNote = (m ? m.label : s.model) + " has no " + (SHOT_LABEL[from] || from) + ", so the shot mode switched to "
        + SHOT_LABEL[to] + "." + (held.length ? " Still held: " + held.join(", ") + ". Nothing was deleted." : "");
    }
  }
  // Clamp duration to the model's cap UNCONDITIONALLY -- the vanilla _applyModelGating fell
  // through to this after the mode switch. An earlier `return` right after applyMode() skipped it,
  // so switching from a V4.0/15s state to a 10s-cap engine (its mode ALSO unsupported, e.g.
  // r2v->i2v) left duration:15 in the priced + submitted payload. That is a real spend-path
  // divergence (~84,000 credits for a V2.7 15s clip, before 3.24).
  // Since 3.24 it is the engine's range (durationRange): the priced + submitted payload must
  // carry a length this engine takes, a V4.2 total included. The server clamps identically, so
  // this only keeps the quote honest about it. It is gatedShot's.
  if (g.duration !== s.duration) s.duration = g.duration;
  // An engine that takes NO video references (Tsubaki: 0) HOLDS them -- the bank keeps every
  // pick, buildPayload leaves them out, and the note says so. Never deleted: switch back to an
  // engine that takes them and they go out again. The note is NOT userDriven-gated: a Loom shot
  // or a handoff that prefills video refs into a drawer already on Tsubaki would otherwise quote
  // and submit a job without them with only a dimmed slot to show it (review V-R5). Unlike the
  // re-sync silence above, this sentence is about the CURRENT banks, never the previous shot's.
  // Only the clearing branch stays userDriven: a prefill resets modeNote itself.
  const heldVids = (s.vidSlots || []).filter((x) => x && x.media_id).length;
  if (s.mode === "r2v" && heldVids && refCap(s.model, "videos") === 0) {
    const m = MODELS.find((x) => x.value === s.model);
    s.modeNote = (m ? m.label : s.model) + NO_VIDEO_REFS_NOTE + " Still held: " + heldVids
      + (heldVids === 1 ? " video ref" : " video refs") + ". Nothing was deleted.";
  } else if (userDriven && s.modeNote && s.modeNote.indexOf(NO_VIDEO_REFS_NOTE) >= 0) {
    s.modeNote = "";   // that sentence is about the PREVIOUS engine -- never leave it standing
  }
}

// The gallery lightbox / bulk-bar "Send to Video" entry. Image refs only. >1 forces r2v. Writes
// slots[0] and DELIBERATELY leaves flf's End Frame alone (wiping a hand-picked End Frame is data
// loss) -- the whole-bank clear is prefill()'s business, not this. Mutates s.
export function applySetRefs(s, refs) {
  if (!Array.isArray(refs)) return;
  refs = refs.slice(0, 6);
  if (refs.length > 1) applyMode(s, "r2v");
  const slots = refs.map(refItem);
  if (refs.length > 1) setPrimaryBank(s, slots);
  else if (s.mode === "r2v") setPrimaryBank(s, [slots[0] || null]);
  else s.slots[0] = slots[0] || null;
}

// Shot-context prefill: only keys present are applied. Mutates s; returns { setPrompt } -- the
// prompt is a contenteditable side effect the caller applies (this layer stays DOM-free). An
// explicit images array is the COMPLETE list for its shot: the flf branch writes BOTH frame slots
// POSITIONALLY (images[0]->Start, images[1]->End; a null is a positional hole that CLEARS the
// slot), so an unfilled End Frame is nulled rather than inheriting the previous shot's frame (the
// wrong-shot spend bug of 2026-07-27). setRefs cannot do that -- it writes slots[0] only.
//
// `o.same_shot` (issue #90): the host is re-syncing the shot the drawer ALREADY shows -- the one
// echo prefill that follows a commit from this drawer (an engine pick that moved the shot mode,
// say). That echo must not wipe what the owner just did on it: the ratio stays (unless the
// prefill names one) and so does the mode note ("V3.2 has no Multi-Reference, so the shot mode
// switched..." would otherwise vanish the instant it appeared). Everything else is applied as
// for any prefill. Without it (a different shot) both reset, as before. The no-video-refs note
// is never kept: the gate below re-derives it from the banks this prefill leaves, so a kept copy
// could only ever be the stale one.
export function applyPrefill(s, o) {
  o = o || {};
  // A template belongs to its shot: a new shot drops it (its prefill sets the engine, the mode
  // and the banks itself), the same shot keeps it, and a prefill that names one (or null)
  // decides. Dropped without putting the pre-template drawer back -- this prefill is the drawer.
  // The one exception is the echo of the drawer's own pick (the same shot, naming the template
  // already on): it keeps the template AND the drawer as it was before it, so Remove still puts
  // the owner's engine and references back (the echo's banks are the shot's, not his).
  const keepTpl = !!(o.same_shot && o.template && s.template && o.template.toolId === s.template.toolId);
  const keptPre = keepTpl ? s.preTemplate : null;
  if (!keepTpl && (o.template !== undefined || !o.same_shot)) { s.template = null; s.preTemplate = null; }
  // A shot naming a template the drawer could not apply (`template_missing`, its tool id): held
  // as such, so Go and the price stay blocked until the catalog lists it -- never sent as a plain
  // reference video. A prefill that names a template (or none) decides; the same shot's echo
  // without a word on it keeps what was there.
  if (o.template_missing) s.templateMissing = String(o.template_missing);
  else if (o.template !== undefined || !o.same_shot) s.templateMissing = "";
  const note = s.modeNote || "";
  const keptNote = (o.same_shot && note.indexOf(NO_VIDEO_REFS_NOTE) < 0) ? note : "";
  s.modeNote = "";
  // A prefill is a NEW shot: its ratio is the one it names, else Auto -- the previous shot's
  // pick never rides into it (spend review N7). The same shot keeps its own.
  s.ratio = VIDEO_RATIOS.indexOf(o.ratio) >= 0 ? o.ratio : (o.same_shot ? s.ratio : "adaptive");
  if (o.mode && MODE_LBL[String(o.mode).toLowerCase()]) applyMode(s, String(o.mode).toLowerCase());
  if (o.video_model != null) {
    s.model = o.video_model;
    if (modelRetired(s.model, o.now)) { const gone = s.model; s.model = DEFAULT_MODEL; s.modeNote = retiredNote(gone); }
  }
  // Any length; the gate below clamps it into the engine's range (whole seconds).
  if (o.duration != null && isFinite(Number(o.duration))) s.duration = Math.round(Number(o.duration));
  if (o.quality != null) s.quality = o.quality;
  if (o.is_private != null) s.channel = o.is_private ? "enhanced" : "normal";
  if (o.audio != null) s.audioGen = !!o.audio;
  if (o.audio_language != null) s.audioLanguage = o.audio_language;
  if (o.prompt_helper != null) s.videoHelper = !!o.prompt_helper;
  if (o.negative != null) s.negative = o.negative;
  // camera (i2vPro.cameraMovement) rides the priced payload, so a video Remix that recovers it
  // must set it here -- BEFORE the model-gating call below, which stays last. It is meaningless
  // in r2v (buildPayload sends "" there), and gating never touches camera, so ordering only has
  // to keep it out from behind gating's mode switch, not react to it.
  if (o.camera != null) s.camera = o.camera;
  const imgList = Array.isArray(o.images) ? o.images : (Array.isArray(o.refs) ? o.refs : null);
  if (imgList && s.mode === "flf" && imgList.length <= 2) {
    const flfSlots = imgList.map((r) => (r ? refItem(r) : null));
    s.slots = [flfSlots[0] || null, flfSlots[1] || null];
  } else {
    if (o.refs) applySetRefs(s, o.refs);
    if (o.images) applySetRefs(s, o.images);
  }
  if (Array.isArray(o.video_refs)) s.vidSlots = o.video_refs.slice(0, 3).map(refItem);
  if (o.audio_ref !== undefined) s.audSlot = o.audio_ref ? { media_id: String(o.audio_ref.media_id), filename: o.audio_ref.filename || "audio ref" } : null;
  // An explicit list that landed in the Multi-Reference bank is the whole of this shot's
  // pictures, so the Start/End Frame bank holds NONE of them -- and must hold nothing else
  // either. Left alone it still carries the PREVIOUS shot's frames, and the gating below, on an
  // engine without Multi-Reference (V3.2, V2.7), switches to First & Last / First Frame and puts
  // exactly those frames into a paid payload (issue #90, C4; measured on this module). Emptied,
  // never filled from the r2v bank (the M27 rule): the gated drawer asks for a frame instead.
  if (imgList && s.mode === "r2v") s.slots = [null];
  if (keptNote) s.modeNote = keptNote;   // before the gate: a note it raises about these banks wins
  if (keepTpl) { holdTemplate(s, o.template.engine ? o.template : s.template); s.preTemplate = keptPre; }
  else if (o.template && o.template.toolId && o.template.engine) applyTemplate(s, o.template, o.now);
  applyModelGating(s);   // gate LAST, after refs/mode settle
  return { setPrompt: (o.prompt != null) ? o.prompt : null };
}

// The submit/price payload. promptText is passed in (it comes from the contenteditable). Pure.
export function buildPayload(s, promptText) {
  // A template send (contract C3): Multi-reference on the template's engine, the owner's
  // picture(s), no video or audio references of his own beside the recipe, and the prompt
  // PixAI's recipe supplies when it supplies one (the box shows it read-only).
  const t = s.template || null;
  if (t) promptText = templateHasPixaiPrompt(t) ? (t.prompt || "") : promptText;
  let images = primaryBank(s).filter((x) => x && x.media_id).map((x) => x.media_id);
  if (t) images = images.slice(0, Math.max(1, templatePictureCount(t)));
  // Held video refs past the engine's cap (all of them on a Tsubaki engine) stay in the bank
  // and out of the payload -- what is priced is what is sent.
  const video_refs = (s.mode === "r2v" && !t)
    ? s.vidSlots.filter((x) => x && x.media_id).map((x) => x.media_id).slice(0, refCap(s.model, "videos"))
    : [];
  const audio_refs = (s.mode === "r2v" && !t && s.audSlot && s.audSlot.media_id) ? [s.audSlot.media_id] : [];
  const ratio = ratioForPayload(s);
  return {
    mode: s.mode.toUpperCase(),
    prompt: promptText || "",
    // An engine without the field gets '' / 'unset' (MODEL_FIELDS); the typed text stays in
    // the box (s.negative / s.camera untouched), it is just not sent.
    negative: modelTakes(s.model, "negative") ? (s.negative || "").trim() : "",
    images, video_refs, audio_refs,
    duration: +s.duration,
    // Always the owner's switch; a template only sets where it starts (C5 `defaults`).
    audio: s.audioGen,
    video_model: s.model,
    camera_movement: (s.mode !== "r2v" ? (modelTakes(s.model, "camera") ? s.camera : "unset") : ""),
    quality: s.quality,
    audio_language: s.audioLanguage,
    is_private: (s.channel === "enhanced"),
    // The DC's 'Video prompt helper' switch (DC 2921, off by default -- the opposite of image
    // gen). Rides the payload -> i2vPro.usePromptsHelper on the server (I2V/FLF only; the
    // verified referenceVideo shape has no such field), and so lives in priceKey like every
    // other submitted field.
    prompt_helper: !!s.videoHelper,
    // The Tsubaki Multi-Reference aspect ratio -> referenceVideo.ratio. Only when offered and
    // not Auto; ABSENT otherwise, so every other video payload is byte-identical to before.
    ...(ratio ? { ratio } : {}),
    // The template, when one is on (contract C3); absent otherwise, so every other payload is
    // byte-identical to before.
    ...(t ? { template: templatePayload(t) } : {}),
  };
}

export function hasAnyRef(p) { return !!(p.images.length || p.video_refs.length || p.audio_refs.length); }

/* ---- price identity + the fetch timeout: MOVED to gen/priceProbeCore.js (2026-08-22) --------
   priceKey / canSubmit / PRICE_KEY_SKIP / PRICE_FETCH_TIMEOUT_MS were written here, for this
   drawer alone, after issue #15. They are now the shared price probe's -- every cost line in the
   suite rides the same gate (gen/priceProbeCore.js + gen/usePriceProbe.js), and the long WHY
   comments moved with them. Re-exported so this module stays the video drawer's one import
   surface and every existing import/test keeps working. Note the shared PRICE_KEY_SKIP also
   drops `seed`, which video payloads do not carry -- inert here. */
export {
  PRICE_KEY_SKIP, PRICE_FETCH_TIMEOUT_MS, priceKey, canSubmit,
} from "./priceProbeCore.js";

// FLF with an End Frame but NO Start Frame is a DIFFERENT generation -- one predicate for Go AND
// the cost badge (pricing what Go would refuse is the split that let a disabled control charge).
export function flfMissingStart(s) {
  return s.mode === "flf" && !(s.slots[0] && s.slots[0].media_id) && !!(s.slots[1] && s.slots[1].media_id);
}

/* WHICH RESULT LINES THE DRAWER DRAWS. In the gallery's Generate dock only its refusals and
   submit-time errors (the RUNS reel and History carry the rest); in mobile's Video mode every
   line. In the Loom (`loom`) the drawer is one panel shared by every shot, so a line belongs to
   the shot it was pushed for (`line.shot`, stamped at the click) and only the BOUND shot's lines
   are drawn (`shot`: the drawer's current target, "" for none). Owner walk 2026-09-30: with E·02
   bound, the panel still showed "✓ Rendered — 70,000 credits" and E·01's picture, and E·02's
   own "Rendering…" line went in underneath it. Lines are never dropped -- binding E·01 again
   shows its lines again. */
export function linesShown(results, { dock, loom, shot } = {}) {
  const rs = Array.isArray(results) ? results : [];
  if (dock) return rs.filter((l) => l && l.kind === "error");
  if (loom) return rs.filter((l) => l && (l.shot || "") === (shot || ""));
  return rs;
}

/* LOCAL PORT of loom/src/loom-mutations.js's friendlyGenErr(raw) -- same regex patterns, same
   replacement text, verbatim -- so a generation rejected by PixAI's content filter (or stopped
   short on insufficient balance) reads IDENTICALLY whether it surfaced via the Loom's own poll
   path or this drawer's independent submit/poll cycle. The mapping is intentionally duplicated
   (there is no shared module the Loom bundle and this can both import at build time without
   pulling in loom-core). A friendly label NEVER replaces the raw text -- it is APPENDED
   (guidance AND ground truth, always). KEEP IN SYNC with loom-mutations.js by hand. */
export function friendlyGenErr(raw) {
  const s = String(raw || "");
  if (!s) return "generation failed";
  let hint = "";
  if (/insufficient|INSUFFICIENT_BALANCE|40300010/i.test(s)) {
    hint = "Out of balance for this model — no free card matched and credits are 0. Claim your daily rewards, or pick a card-covered model.";
  } else if (/maxLength|too long|exceeds maximum/i.test(s)) {
    hint = "That prompt is too long for video — PixAI allows 2000 characters. Trim it and resubmit; nothing was created or charged.";
  } else if (/image contains (sensitive|nsfw|prohibited)|NSFW_DETECTED|40300032/i.test(s)) {
    hint = "PixAI refused the SOURCE IMAGE on content grounds, not the prompt — rewriting the text will not help. Try a different frame.";
  } else if (/moderat|content.?polic|flagged|nsfw/i.test(s)
    || (/prohibit|sensitive|not.?allowed|violat/i.test(s) && /content|prompt|polic|guideline|term|image/i.test(s))) {
    hint = "PixAI's content filter blocked this generation — that's decided on PixAI's side, not here.";
  } else if (/inferenceProfile|i2vPro[./]mode|unknown mode/i.test(s)) {
    hint = "That quality setting isn't available for this model — try a different Mode.";
  }
  return hint ? hint + " (PixAI said: " + s.slice(0, 160) + ")" : s;
}
