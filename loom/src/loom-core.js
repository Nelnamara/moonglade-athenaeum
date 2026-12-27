/* =========================================================================
   loom-core.js — pure, framework-agnostic logic extracted out of
   master-storyboard.jsx (Phase 1 tooling pass, 2026-07-16).

   NO React import, no DOM/window access, no `fetch` -- everything here is
   deterministic given its arguments, so it is safe to `node --test` directly
   (see loom/test/loom-core.test.js).

   Two consumers, both must keep working:
     1. master-storyboard.jsx imports this as a real ES module and esbuild
        bundles the two together (loom/scripts/build.mjs -> loom/dist/).
     2. The Flask /loom route (moonglade_gallery.py, `loom()`) ALSO inlines this
        file's source ahead of the JSX for the in-browser Babel-standalone
        fallback path -- stripping the `export` keywords the same way it
        already strips `export default function App()`. That keeps the
        Babel-standalone path behaviorally identical to the esbuild path
        without a build step, so do not add anything here a classic
        (non-module) <script> couldn't also run: no top-level await, no
        import.meta, no imports of anything but this file itself.
   ========================================================================= */

// The per-card take walk the spend ledger uses (Session P), and the ★ take's view for the
// apply-to-every-shot audio rule. The Loom is bundle-only (the in-browser Babel inline path
// this header describes was retired 2026-08-08). loom-takes-core.js imports engineOf back from
// here for its settings snapshot: a cycle, safe because neither file calls the other at load
// time -- every use is inside a function -- so keep it that way.
import { spendMidsOf, selectedTakeView } from "./loom-takes-core.js";
// The video drawer's own roster and gating (issue #90), so a Loom shot is priced, sent and
// refused on exactly the engine rules the drawer shows -- no second roster. The loom bundle
// already holds this module through VideoDrawer.jsx. priceKey is the drawer's price identity,
// re-exported there from priceProbeCore.js.
import {
  MODELS, DEFAULT_MODEL, modelRetired, MODEL_VMODES, SHOT_LABEL, refCap, gatedShot, priceKey,
  clampDuration,
} from "../../gallery/src/gen/videoDrawerCore.js";

// ---------- continuity / connection-method metadata ----------

export const CONNECT = {
  new:    { label: "New scene",     hint: "intentional break — fresh look/place" },
  cut:    { label: "Cut (in edit)", hint: "hard/match cut joined in your editor — rhyme the frames" },
  flf:    { label: "First→Last",    hint: "land on an exact end frame; prompt the motion between" },
  extend: { label: "Extend prev",   hint: "feed previous clip as @video1; continue seamlessly" },
};

export const CONTINUITY_PHRASE = "Smooth, continuous, seamless — no hard cut.";

// ---------- small pure formatter shotText/flat depend on ----------

export const actLetter = (i) => (i < 26 ? String.fromCharCode(65 + i) : `A${i}`);

/* ---------- shared helpers (Phase 0, 2026-07-16) ----------
   These replace ~7 independently-reimplemented copies of the same two ideas
   (tag numbering, frame-identity comparison) that had silently drifted into
   3 different algorithms and caused real collisions. One implementation now,
   called from classic, V2, and every mutator. */

// Highest existing "<prefix>N" tag number among items' `.tag` fields (anchored
// regex-max — the one call site, V2's cast-add, that already had this right).
export const maxTagNum = (items, prefix) => {
  const re = new RegExp("^" + prefix + "(\\d+)$");
  return (items || []).reduce((mx, x) => { const m = re.exec(x.tag || ""); return m ? Math.max(mx, +m[1]) : mx; }, 0);
};
// The next free "<prefix>N" tag for a single add. For a BATCH add, call
// maxTagNum once and increment locally instead (see importCollection/cast-import).
export const nextTag = (items, prefix) => prefix + (maxTagNum(items, prefix) + 1);

// The number a tag CLAIMS in the "@imageN" namespace, or 0 for "claims nothing at all"
// (empty, "hero", "ref3", "@video2"). Anchored on purpose, and deliberately the SAME reading
// maxTagNum uses above: for a while shotImageRefs()'s slot ordering and pickTarget()'s tag
// arithmetic ran two different parsers over one namespace -- an anchored `^@image(\d+)$` for
// the max, an unanchored `(\d+)` for the sort -- so an owner-typed "ref3" was worth nothing to
// one and slot 3 to the other, and a freshly picked reference landed in a different slot than
// the drawer had just reported picking. Zero is safe as the "no claim" answer because live
// positions are 1-based, so it can never be mistaken for one.
const imageClaim = (tag) => { const m = /^@image(\d+)$/.exec(tag || ""); return m ? +m[1] : 0; };

// Is `s` a catalog media_id -- i.e. something /thumbs/<id>.jpg will actually serve?
//
// TWO id families, and the Loom knew only one. A PixAI generation's media_id is all digits;
// an imported local file's is `local_<12 hex>` (moonglade_backup.local_media_id, content-
// addressed since the path-hash collision fix). Both get a thumbnail written to the same
// place and both are served by the same /thumbs/<media_id>.jpg route -- but eight separate
// `/^\d+$/` tests across this file, loom-mutations.js, master-storyboard.jsx and
// mg-generate-drawer.js each independently decided a media_id was digits, so every imported
// picture was invisible to the Loom: dropped by the gallery's "Send to cast" import, then
// unresolvable as a cast picture, then unthumbnailable in the drawer's preview. The owner
// found it the honest way -- selected two imported images plus a video, sent them to the
// cast, and the Loom opened empty (2026-07-28).
//
// Deliberately NOT the same question as parseCastIdsFromSearch()'s filter, which is a URL
// *sanitiser* and stays a character allowlist: a sanitiser that also encodes the id grammar
// has to be edited every time a third id family appears, which is how this one rotted.
export const isCatalogMediaId = (s) => /^(?:\d+|local_[0-9a-f]{12})$/.test(String(s == null ? "" : s));

// Two frames are "linked" (continuous) if they share EITHER identity field —
// mediaId (gallery-picked / generated-in-Loom frames) or thumbId (locally
// uploaded ones). The old check only looked at thumbId, so it was blind to
// exactly the frames "↳ inherit close" produces (it copies mediaId and clears
// thumbId), guaranteeing a false "needs link" warning on the tool's own
// recommended workflow.
export const frameLinked = (a, b) => !!a && !!b && (
  (!!a.mediaId && !!b.mediaId && a.mediaId === b.mediaId) ||
  (!!a.thumbId && !!b.thumbId && a.thumbId === b.thumbId)
);

// Board-level continuity indicator built on frameLinked (2026-07-23 rebuild -- frameLinked
// itself had zero callers anywhere in V2; this is the first one). Is `entryId`'s OPENING
// frame already linked to the immediately-preceding shot's CLOSING frame? `entries` must be
// the project's full, flattened, cross-act shot list (flat(project)) -- continuity is a
// timeline concept, not an act-scoped one, the same convention the frame-handoff button's
// own "previous shot" lookup already follows (see prevEntry/weavePrevEntry in
// master-storyboard.jsx). The first shot in the project -- or an id entries doesn't contain
// at all -- has no predecessor to compare against, so it is never "linked".
//
// NOT the same concept as CONNECT/connectMeta's "Continuity" chip (setShotMode/setShotConnect
// in loom-mutations.js): that couples a single shot's own Mode to its connect field (how
// THIS shot's own video generation should behave). This checks actual frame images across
// a cut; that never does.
export const continuityLinked = (entries, entryId) => {
  const idx = (entries || []).findIndex((x) => x.c.id === entryId);
  if (idx <= 0) return false;
  return frameLinked(entries[idx - 1].c.closeFrame, entries[idx].c.openFrame);
};

// CONNECT[x] where x is a falsy/stale/legacy value throws. Every direct index
// now goes through this instead, falling back to "new scene" (the safest,
// most neutral default) rather than crashing shotText/export/render.
export const connectMeta = (connect) => CONNECT[connect] || CONNECT.new;

// ---------- a new shot's shape ----------

// Every default field a shot card carries, in ONE place (Session P, Stage B1: moved here from
// master-storyboard.jsx's newCard(), which now calls this with uid(), so the pure
// collection -> shots builder (loom-shots-core.js) makes cards of exactly the same shape).
// The id is an ARGUMENT: generating it is a side effect that stays in the caller.
export const emptyFrameShape = () => ({ thumbId: "", source: "", desc: "", tag: "" });
export const newCardShape = (id, extra = {}) => ({
  id, title: "", status: "todo", mode: "I2V", duration: 8, connect: "cut",
  prompt: "", openFrame: emptyFrameShape(), closeFrame: emptyFrameShape(),
  cast: [], refs: [], camera: "", lighting: "", audioCue: "",
  // audioGen/audioLanguage are the actual generation request (does PixAI render sound at
  // all, and in what language) -- distinct from audioCue above, which is prompt TEXT
  // ("ambient room tone") that only ever influences wording, never the real generateAudio/
  // audioLanguage params. Neither surface exposed this until now (private/GENERATOR_SURFACE.md
  // had it reverse-engineered but never wired to a control): the server already accepts
  // generate_audio/audio_language on /api/loom/generate, this was purely a missing control.
  audioGen: false, audioLanguage: "english",
  transIn: "", transOut: "", notes: "", discreet: false, trimIn: 0, trimOut: null,
  // promptOverride/promptOverrideText: a hand-edit made directly in the drawer's composed-
  // prompt box, durable across shot reselect/reload. When set, shotText() returns
  // promptOverrideText verbatim instead of composing from camera/lighting/cast/etc --
  // see shotText() and effectivePrompt() below.
  promptOverride: false, promptOverrideText: "",
  // The shot's engine, Channel and prompt helper (issue #90): the drawer's Engine card,
  // Normal/Private and helper switch, kept per SHOT. They used to live only in the drawer, so
  // every price, Generate all and card Render went out on the default engine whatever the
  // drawer showed. videoModel "" means "no engine chosen" and reads as DEFAULT_MODEL through
  // engineOf() below -- which is also how a board saved before these keys existed reads.
  videoModel: "", isPrivate: false, videoHelper: false,
  ...extra,
});

// ---------- the shot's engine (issue #90) ----------

// The engine id a stored value means: blank, whitespace or an id the drawer's roster does not
// list reads as DEFAULT_MODEL, so nothing downstream ever prices or sends an unknown string.
const engineId = (v) => {
  const s = String(v == null ? "" : v).trim();
  return MODELS.some((m) => m.value === s) && !modelRetired(s) ? s : DEFAULT_MODEL;
};
// A shot can hold a video template (3.24, DESIGN_3.24 5.5): `recipe {id, toolId, model}`, the
// owner's picture its R2V image reference. The template holds the engine (as the drawer locks
// it) and the shot goes out as Multi-Reference carrying the recipe (contract C3/C5: only the two
// ids; the server fills the rest from its own catalog). null when the shot holds none.
// A shot's video template (3.24, DESIGN_3.24 5.5): card.recipe as the drawer's
// mg-template-commit records it, {recipe_id, tool_id, name, model}; the design note's
// {id, toolId, model} spelling reads the same. Null when the shot holds none.
export const shotTemplate = (c) => {
  const r = c && c.recipe;
  if (!r || typeof r !== "object") return null;
  const recipeId = r.recipe_id || r.id, toolId = r.tool_id || r.toolId;
  return recipeId && toolId ? { recipe_id: String(recipeId), tool_id: String(toolId),
    name: String(r.name || ""), model: String(r.model || "") } : null;
};
/** The shot's send record line (DESIGN_3.24 5.5): "Rendering… (task 123456)", naming the
    template when the shot holds one ("… · template Open the door"). */
export const renderingLine = (c, taskId) => {
  const t = shotTemplate(c);
  return "Rendering… (task " + String(taskId).slice(-6) + ")" + (t && t.name ? " · template " + t.name : "");
};
/** The engine a card renders on: its template's, else its videoModel when that is a real engine,
    else the default. */
export const engineOf = (c) => { const t = shotTemplate(c); return engineId(t && t.model ? t.model : (c && c.videoModel)); };
/** The drawer's name for an engine ("Tsubaki Video"); an unknown id names the default's. */
export const engineLabel = (v) => { const id = engineId(v); const m = MODELS.find((x) => x.value === id); return m ? m.label : id; };

// The card mode <-> drawer vmode pair. The drawer has three vmodes; a card has four modes, and
// V2V shares the drawer's Multi-Reference (r2v) with R2V -- so the way back is not an exact
// mirror: r2v always means R2V. (master-storyboard.jsx holds a local copy of each.)
export const drawerModeFor = (m) => { const u = (m || "R2V").toUpperCase(); return u === "FLF" ? "flf" : u === "I2V" ? "i2v" : "r2v"; };
export const cardModeForVmode = (v) => (v === "flf" ? "FLF" : v === "i2v" ? "I2V" : "R2V");

// The card mode a shot is SENT in: its own when its engine has that mode, else the mode the
// drawer's gating lands it on (gatedShot: the engine's last supported one -- V3.2 takes a
// Multi-Reference shot to First & Last). The card's own string survives whenever the drawer
// mode agrees, so a V2V shot on an engine with Multi-Reference stays V2V.
export const shotModeOf = (c) => {
  const x = c || {};
  if (shotTemplate(x)) return "R2V";   // a template shot is Multi-Reference, whatever the card says
  const g = gatedShot(drawerModeFor(x.mode), x.duration, engineOf(x));
  return g.mode === drawerModeFor(x.mode) ? (x.mode || "R2V") : cardModeForVmode(g.mode);
};
// The entry as it is sent: the SAME object when its mode stands, else a copy whose card carries
// the gated mode -- so the images, their @imageN numbering and the prompt that cites them are
// all composed for the one mode that goes out (the closing frame joins the numbering for some
// modes and not others; see usesCloseFrame).
export const gatedEntry = (entry) => {
  const mode = shotModeOf(entry.c);
  return mode === entry.c.mode ? entry : { ...entry, c: { ...entry.c, mode } };
};

// ---------- what a new shot inherits (issue #90, part 1 of the ask) ----------

// The five per-shot generation settings: what "Use these settings for every shot" writes and
// what a picture-built shot inherits. A missing key reads as its default.
export const SHOT_SETTINGS_FIELDS = ["videoModel", "isPrivate", "videoHelper", "audioGen", "audioLanguage"];
export const shotSettingsOf = (c) => {
  const x = c || {};
  return { videoModel: String(x.videoModel || ""), isPrivate: !!x.isPrivate, videoHelper: !!x.videoHelper,
    audioGen: !!x.audioGen, audioLanguage: x.audioLanguage || "english" };
};

// What a new shot takes from the one before it: a WHITELIST of seven, never a spread of the
// card (connect, frames, cast, prompt and every render field stay the new shot's own). Mode
// and duration are the values the drawer would show for `prev` -- gated onto its engine -- so
// the new shot starts coherent even when `prev` was not. {} for no card: the defaults stand.
export const inheritedShotSettings = (prev) => {
  if (!prev) return {};
  const s = shotSettingsOf(prev);
  const g = gatedShot(drawerModeFor(prev.mode), prev.duration, engineOf(prev));
  return { videoModel: s.videoModel, isPrivate: s.isPrivate, videoHelper: s.videoHelper,
    audioGen: s.audioGen, audioLanguage: s.audioLanguage, mode: shotModeOf(prev), duration: g.duration };
};

// The card a new shot inherits from: the nearest preceding card that is not imported footage
// (borrowed clips were never rendered with this board's settings), searched from the END of
// the target act, then each earlier act. No act id -- or one not on the board -- searches from
// the end of the board (a picture-built act is appended there). null when there is none.
export const inheritSourceCard = (project, actId) => {
  const acts = (project && project.acts) || [];
  let i = acts.findIndex((a) => a && a.id === actId);
  if (i < 0) i = acts.length - 1;
  for (; i >= 0; i--) {
    const cards = (acts[i] && acts[i].cards) || [];
    for (let j = cards.length - 1; j >= 0; j--) if (cards[j] && !cards[j].imported) return cards[j];
  }
  return null;
};

// "Use these settings for every shot" (issue #90, part 2; the owner's yes 2026-10-25): the five
// settings onto every card of every act. `settings` is the drawer's mg-apply-all-request detail,
// {model, isPrivate, audioGen, audioLanguage, videoHelper} (`videoModel` is read in place of
// `model` when given). Mode and duration are never touched -- a shot's frames and refs are
// shaped by its mode.
//
// A card comes back as the SAME object when nothing on it changes, and as a spread (never a
// JSON clone) when something does, so cast/refs/openFrame/closeFrame keep their identity and
// the drawer's prefill effect has nothing to echo. An engine is compared through engineOf, so
// a card on "" is already on V4.0 Lite and is left alone when that is the pick. Acts and the
// project keep their identity too when none of their cards changed.
//
// Left as they are, and counted:
//   - imported footage (`imported`): a borrowed clip, never rendered with these settings;
//   - a card whose mode the engine has no road for (MODEL_VMODES): V3.2 on a Multi-Reference
//     shot would gate it to First & Last -- that is the owner's call on that shot, not this
//     button's. `modes` lists the drawer modes that were missing, for the confirm;
//   - a Multi-Reference card (R2V/V2V, the one mode that sends video references) holding more
//     of them than the engine takes (refCap: none on Tsubaki): the button would quietly make it
//     a job without them -- a V2V shot of a picture and two clips going out picture-only (issue
//     #90 review). `videoLacking` counts these, and `videoCap` is the engine's cap, for the
//     confirm;
// and, for the AUDIO fields only, a card whose ★ take recorded no settings snapshot (a legacy
// or attached take): hasOwnAudio (loom-bed-core.js) reads such a take's audio off the card, so
// writing audioGen would change how the music bed ducks under a clip that is already made.
// Its engine, channel and helper are still written (`audioKept` counts these).
export const applySettingsToAllCards = (project, settings) => {
  const s = settings || {};
  const engine = engineId(s.videoModel != null ? s.videoModel : s.model);
  const want = { isPrivate: !!s.isPrivate, videoHelper: !!s.videoHelper, audioGen: !!s.audioGen,
    audioLanguage: s.audioLanguage || "english" };
  const allowed = MODEL_VMODES[engine] || ["i2v", "flf", "r2v"];
  const vcap = refCap(engine, "videos");
  const counts = { shots: 0, changed: 0, imported: 0, modeLacking: 0, videoLacking: 0, videoCap: vcap, audioKept: 0, modes: [] };
  if (!project || !Array.isArray(project.acts)) return { project, ...counts, left: 0 };
  let anyAct = false;
  const acts = project.acts.map((a) => {
    if (!a || !Array.isArray(a.cards)) return a;
    let anyCard = false;
    const cards = a.cards.map((c) => {
      if (!c) return c;
      counts.shots += 1;
      if (c.imported) { counts.imported += 1; return c; }
      const vm = drawerModeFor(c.mode);
      if (allowed.indexOf(vm) < 0) {
        counts.modeLacking += 1;
        if (counts.modes.indexOf(vm) < 0) counts.modes.push(vm);
        return c;
      }
      if (vm === "r2v" && shotVideoRefs({ c }).length > vcap) { counts.videoLacking += 1; return c; }
      const v = selectedTakeView(c);
      const keepAudio = !!(v && !v.settings);
      if (keepAudio) counts.audioKept += 1;
      const patch = {};
      if (engineOf(c) !== engine) patch.videoModel = engine;
      if (!!c.isPrivate !== want.isPrivate) patch.isPrivate = want.isPrivate;
      if (!!c.videoHelper !== want.videoHelper) patch.videoHelper = want.videoHelper;
      if (!keepAudio && !!c.audioGen !== want.audioGen) patch.audioGen = want.audioGen;
      if (!keepAudio && (c.audioLanguage || "english") !== want.audioLanguage) patch.audioLanguage = want.audioLanguage;
      if (!Object.keys(patch).length) return c;
      counts.changed += 1;
      anyCard = true;
      return { ...c, ...patch };
    });
    if (!anyCard) return a;
    anyAct = true;
    return { ...a, cards };
  });
  return { project: anyAct ? { ...project, acts } : project, ...counts,
    left: counts.imported + counts.modeLacking + counts.videoLacking };
};

// ---------- board flattening + shot-text assembly ----------

export const flat = (p) => p.acts.flatMap((a, ai) => a.cards.map((c, ci) => ({ c, a, ai, ci, code: `${actLetter(ai)}·${String(ci + 1).padStart(2, "0")}` })));

// effectivePrompt: the prompt text a shot actually means, honoring a hand-edited override
// over the raw field. A card in "override" mode has promptOverride:true and
// promptOverrideText holding VERBATIM text the owner typed directly into the drawer's
// composed-prompt box (Camera/Lighting/cast/etc already folded in by hand, not re-composed).
export const effectivePrompt = (c) => (c.promptOverride ? (c.promptOverrideText || "") : (c.prompt || ""));

// ---------- shot-level "what image is this" list (single source of truth for BOTH the
// composed prompt's @imageN citations AND the Multi-Reference drawer's own image bank) ----
//
// the 2026-07-21 audit's owner-filed "Loom shot-card reference sending bugs out past 2
// images" row traced the corruption to two DIFFERENT, un-synced numbering systems that both
// happen to use the same "@imageN" syntax:
//   1. A project-GLOBAL tag on each cast asset (assigned once, in cast-add order -- see
//      nextTag/maxTagNum above -- e.g. a cast member added 4th is "@image4" forever, project-
//      wide, regardless of which shots actually use them).
//   2. The Multi-Reference drawer's OWN per-shot numbering (the React <VideoDrawer>'s refMap(),
//      gallery/src/components/VideoDrawer.jsx), which has zero concept of a global tag namespace -- it always
//      labels whatever lands in its image bank "@image1", "@image2", ... purely by ARRAY
//      POSITION, in the exact order shotPayload()/buildShotPayload() hands it (see that
//      function's own prefill-effect comment in master-storyboard.jsx).
// These only agree when a shot happens to use every cast member from @image1 up with no gaps.
// The moment a shot uses a LATER-numbered cast member (e.g. a 4th-added "Greg" = @image4)
// without also using every earlier one, shotText() used to cite Greg's real, stable @image4 --
// but the drawer's image bank, fed the SAME image tag-less and re-numbered by position, calls
// that same picture something else entirely (e.g. @image1 or @image2). Once anything forces
// the drawer to round-trip the composed prompt through its own chip/reference system (opening
// the "Pick from your gallery" picker steals DOM focus off the drawer's prompt box, and its
// blur handler synchronously re-chipifies), a real "@imageN" citation can get silently
// reinterpreted against the WRONG picture, or a mismatched round-trip freezes the (now wrong)
// text as a hand-edited override. shotImageRefs()/positionTag() are the single place that
// numbers a shot's own images -- shotText() and shotPayload() both go through them now, so
// whatever @imageN the composed prompt names for a picture is, by construction, the exact same
// @imageN the drawer's own Image References panel shows for that same picture.
//
// The ONE image-resolution rule every consumer shares: a durable gallery mediaId wins, else
// whatever the injected imgSrc lookup can make of a local thumbId/source pair. Extracted
// (2026-07-27, closing-frame pass) because castMissingImages()/castPastBudget() below need
// to ask "does this entity HAVE a picture" separately from "did it WIN a slot" -- two
// questions PixAI's 6-slot cap makes genuinely different -- and a second hand-rolled copy
// of this expression is exactly the silent-drift failure this file's header catalogs.
export const resolvedImage = (x, resolve) => (x && (x.mediaId || resolve(x.thumbId, x.source))) || null;

// CLOSING-FRAME PARTICIPATION (2026-07-27 -- the FIFTH manifestation of this file's
// un-synced-@imageN-numbering bug class; the FRAME RESERVATION and REF ORDER comments below
// are the third and fourth). The closing frame used to join the numbering only for
// `c.mode === "FLF"`, a leftover from when FLF was the only mode whose generation was
// thought to consume an end frame. But the server treats R2V and V2V identically at submit
// (both resolve to the same build_shot_video_params path -- see CHANGELOG; the owner
// confirms end-frame reference works on V4.0), and R2V's payload is built from
// buildShotPayload() -> shotImageRefs(), so an R2V shot with both frames attached produced
// every symptom in the owner's filing at once: the card's Closing Frame read "--"
// (positionTag() had no item to number), cast counted from @image2 instead of @image3, and
// the closing frame never reached the generator at all -- silently absent from
// payload.images on a paid render. The mode list is a named, exported predicate so no other
// surface ever re-derives it ad hoc and drifts (the two-numbering-systems corruption above
// started exactly that way). I2V stays out: its generation consumes only the opening frame,
// and closeFrame's mode-INDEPENDENT roles (continuityLinked(), the "inherit close" handoff)
// read c.closeFrame directly, never this list.
//
// A frame still only enters `items` when it RESOLVES to an image -- no placeholders. Round 1
// of this fix was refuted in adversarial review for "reserving" @image2 while the closing
// slot was still EMPTY: that put two entities on screen claiming one @imageN (the empty
// slot's hold-tag vs a live cast member's tag), this bug class's founding sin re-introduced
// on purpose. An empty frame claims NOTHING; cast numbers shift up the moment a frame is
// attached, and that is correct -- do not reintroduce reserved-empty entries here.
export const CLOSE_FRAME_MODES = ["FLF", "R2V", "V2V"];
export const usesCloseFrame = (mode) => CLOSE_FRAME_MODES.includes(mode);

// `imgSrc(thumbId, source)` is injected rather than closed-over so this stays pure: in
// master-storyboard.jsx it resolves against the component's `thumbs` state; here (and in
// tests) callers pass whatever lookup they like.
export const shotImageRefs = (entry, project, imgSrc) => {
  const c = entry.c;
  const items = [];
  (project.assets || []).filter((as) => as.kind === "image" && c.cast.includes(as.id))
    .forEach((as) => { const d = resolvedImage(as, imgSrc); if (d) items.push({ tag: as.tag, d, kind: "cast", id: as.id }); });
  // Untagged open/close frames need DISTINCT fallback tags -- both defaulting to the
  // same literal meant an FLF shot with two untagged frames silently sent duplicate
  // @image9 tags, and the model only ever saw one of the two images. No code READS those two
  // literals: they are invented for one render pass, never written back to the frame (whose
  // own .tag stays empty), the ordering below ignores them (frames rank by KIND), and every
  // citation the composed prompt emits comes from positionTag()'s live position. pickTarget()
  // counting them as numbers the shot had claimed is what stamped "@image10" on a 3-image
  // shot -- see its own comment.
  [["@image8", "openFrame", c.openFrame], ["@image9", "closeFrame", usesCloseFrame(c.mode) ? c.closeFrame : null]].forEach(([fallbackTag, key, f]) => {
    if (!f) return; const d = resolvedImage(f, imgSrc); if (d) items.push({ tag: f.tag || fallbackTag, d, kind: "frame", id: key }); });
  (c.refs || []).filter((r) => r.kind === "image").forEach((r) => {
    const d = resolvedImage(r, imgSrc); if (d) items.push({ tag: r.tag, d, kind: "ref", id: r.id }); });
  // FRAME RESERVATION (2026-07-23, "frame/cast @imageN slot collision" -- the THIRD
  // manifestation of this file's un-synced-numbering bug class; follow-up to commit 2e714fd
  // and commit c7aaff2). Opening/Closing Frame now ALWAYS sort ahead of cast/refs, by KIND,
  // regardless of whatever their own raw .tag field says. A frame's .tag is independently
  // owner-editable (master-storyboard.jsx's FrameSlot tag input) and can carry any text,
  // including one that happens to collide with a cast member's real, stable project-global
  // tag (e.g. both claiming "@image1"). Sorting by raw tag text let whichever entry got
  // pushed into `items` first -- always a cast asset, by construction above -- silently win
  // the disputed slot, bumping the frame to a DIFFERENT number than the one its own UI
  // statically displayed (the owner's report: a cast member "usurped" the frame's slot).
  // Frame identity now wins the first slot(s) by construction instead: Opening Frame is
  // always @image1 and Closing Frame (FLF only) is always @image2, whenever each resolves to
  // an actual image, because they are structurally load-bearing for FLF/i2v generation itself
  // (not flavor, like a cast portrait or an extra reference) and the UI already presents them
  // first, above "Other references & @tags". Cast/refs fill in from @image3 on. Two frame
  // items never compete with each other on tag text either (both get sortNum 0) -- their
  // relative order is Open-before-Close by construction (the push order above), never by
  // whatever stale text either one's .tag holds. See positionTag()'s callers (shotText's
  // frame-description lines, FrameSlot's own live-tag display) -- none of them may trust a
  // frame's raw .tag as anything but a fallback for when it has no resolvable image at all.
  // REF ORDER (2026-07-27, M35 -- the FOURTH manifestation, and the reason the third's
  // "rank by KIND, never by raw tag text" rule now extends one tier down). A shot-level ref's
  // .tag is free text too (Deep Focus's per-ref tag input), and addRef() numbers a new one
  // only against the CARD's own refs -- so a shot holding cast "@image3" and a first ref
  // "@image1" sorted the ref ahead of the cast member, while every surface that shows the two
  // lists shows cast first ("Keep consistent:" above "Other references:" in shotText(), Cast
  // & assets above Other references in Deep Focus). Refs now take their own rank behind cast
  // and keep c.refs array order among themselves -- the same order shotText() prints them in,
  // so that block's citations read 1, 2, 3 down the page instead of jumping.
  // The load-bearing consequence is pickTarget(): once slot order no longer depends on the
  // appended ref's own tag, that tag is free to BE the ref's real position -- which is what
  // the drawer, the prompt and the owner all read it as -- instead of a number inflated past
  // everything else in the shot purely to win a sort. Cast keeps sorting by its own claim
  // (a project-global number, assigned in cast-add order); a cast tag that claims nothing in
  // the @imageN namespace sorts to the back of the cast tier rather than silently borrowing
  // whatever digits happen to be in it.
  const kindRank = (it) => (it.kind === "frame" ? 0 : it.kind === "cast" ? 1 : 2);
  const sortNum = (it) => (it.kind === "cast" ? (imageClaim(it.tag) || Number.MAX_SAFE_INTEGER) : 0);
  items.sort((a, b) => kindRank(a) - kindRank(b) || sortNum(a) - sortNum(b));
  // PixAI's real cap: a generation takes at most 6 image refs. Reserving frames first means
  // a shot that has to drop something under this cap always drops a lower-priority cast/ref,
  // never a structurally load-bearing frame -- the same "keep the highest-priority N, leave
  // the rest out" truncation moonglade_gallery.py's bulkSendVideo()/Gen.addVideoRefs() already
  // apply to the gallery's own bulk-send-to-video path (same real 6-image limit, trimmed
  // before ever reaching submit). shotPayload() is what actually builds the /api/loom/
  // generate body (both batchGenerate's direct call and the drawer's own prefill route
  // through it), so capping here guarantees the real submit never exceeds it either way.
  return items.slice(0, 6);
};

// No-op resolver for shotText() callers that have no live `thumbs` state to close over (the
// shot-list export, copyShot, the several "did the hand-edit actually change anything"
// comparisons) -- trusts only mediaId, the same thing shotPayload's own imgSrc contract
// already means for an asset/ref with no gallery media_id yet. Keeps shotText() callable as
// shotText(entry, project) everywhere it already is today (every master-storyboard.jsx call
// site but the live drawer-prefill one, and every test in loom-core.test.js).
const noImgSrc = () => null;

// This shot's OWN "@imageN" for one cast asset or c.refs entry, numbered purely by POSITION
// within shotImageRefs()'s sorted list -- see that function's own comment for why this must
// replace a raw, project-global .tag anywhere the text is going to reach the Multi-Reference
// drawer. Returns null when `id` has no resolvable image in THIS shot (nothing for the drawer
// to number at all); callers fall back to the entity's own stored .tag in that case, exactly
// matching prior behavior for a not-yet-resolvable reference.
export const positionTag = (entry, project, imgSrc, id) => {
  const items = shotImageRefs(entry, project, imgSrc);
  const idx = items.findIndex((it) => it.id === id);
  return idx < 0 ? null : "@image" + (idx + 1);
};

// Multi-Reference drawer pick-persistence plan (the 2026-07-21 audit "reference picker
// corruption" row, requirement 2: adding a 3rd/4th reference via the picker must actually
// work). A pick used to ONLY ever update the drawer's own private, in-memory bank -- nothing
// host-side ever recorded it, so it was silently discarded the next time ANY host-tracked
// field changed and the prefill effect rebuilt the drawer's bank fresh from shotPayload()
// (that is why "the Image References panel never advances past its original entries").
// Given the drawer reports a completed pick at its own bank SLOT INDEX, this decides what the
// host must durably do with it: replace whichever entity (cast asset / shot ref / open-close
// frame) ALREADY supplies that slot's current picture (never assume slot index == that
// entity's array index -- see shotImageRefs()'s own comment), or append a brand-new
// shot-level reference, tagged past every tag this shot already uses so it reliably sorts to
// the final slot, when the slot is past everything the shot currently supplies. Pure/
// testable -- master-storyboard.jsx's mg-pick-request listener is the only caller, and just
// carries out whichever plan this returns.
export const pickTarget = (entry, project, imgSrc, slot) => {
  const items = shotImageRefs(entry, project, imgSrc);
  const existing = items[slot];
  if (existing) return { type: "replace", kind: existing.kind, id: existing.id };
  const c = entry.c;
  // The appended ref is stored with the "@imageN" of the slot it actually LANDS IN. N starts
  // at items.length + 1 because REF ORDER (see shotImageRefs) puts a newly appended c.refs
  // entry last by construction, so that is the position positionTag() and the drawer's own
  // bank will both report for it the instant the pick is written -- stored tag and live
  // citation agree by arithmetic, not by luck.
  //
  // This used to be nextTag(items, "@image"): one past the highest number anything in the
  // shot happened to hold, which existed only to win the old tag-text sort and produced
  // numbers with no relation to the shot at all. An FLF shot with two untagged frames (whose
  // "@image8"/"@image9" are shotImageRefs()'s own invention for one render pass, stored
  // nowhere) plus one "@image1" cast member -- 3 real images -- stamped its 4th picked
  // reference "@image10", on a bank PixAI caps at 6. Filtering the invented 8/9 back out was
  // not enough and made it worse: the max then landed on "@image2", a number this shot really
  // does use (the Closing Frame), so the moment that ref dropped out of the live numbering
  // shotText() cited a picture that IS in the prompt but is not the one the ref means -- the
  // exact misdirection this file's header says positionTag() exists to prevent.
  //
  // The bump loop is the one thing raw position cannot give up: two entities on one card must
  // never DISPLAY the same @imageN. `claims` is every tag this shot's own entities hold,
  // including the ones shotImageRefs() cannot see -- a ref added with "+ reference" that has
  // no picture yet is absent from `items` and still shows its tag in Deep Focus, and a cast
  // member's tag is project-global. (pickVideoTarget() below has guarded exactly this for the
  // video bank since it was written; the image side never did.) The loop only ever moves N UP,
  // so the stored tag is never below the ref's real position and can never steal a slot number
  // something else is already showing.
  const claims = new Set([
    ...(project.assets || []).filter((as) => (c.cast || []).includes(as.id)).map((as) => as.tag),
    (c.openFrame || {}).tag, (c.closeFrame || {}).tag,
    ...(c.refs || []).filter((r) => r.kind === "image").map((r) => r.tag),
  ].map(imageClaim).filter(Boolean));
  let n = items.length + 1;
  while (claims.has(n)) n++;
  return { type: "append", tag: "@image" + n };
};

// ---------- r2v video-reference bank pick persistence (parallel to pickTarget() above) ---
// The Multi-Reference drawer's SEPARATE video-reference bank (the React <VideoDrawer>'s
// vidSlots, requested with bank:"vid") has the exact same "a pick only ever lands in the
// drawer's own private slots" gap pickTarget() closes for the image bank -- but it can't
// reuse shotImageRefs()/pickTarget() as-is: video refs carry their media id in c.refs' own
// .source field as a numeric STRING (see shotPayload()'s `vids` computation below), never
// .mediaId the way cast/frames/image-refs do, and there's no cast/frame equivalent to fold
// in -- a video ref only ever comes from c.refs itself. Small enough to stay its own pair of
// functions rather than bending shotImageRefs()'s shape to fit.
export const shotVideoRefs = (entry) => (entry.c.refs || []).filter((r) => r.kind === "video" && isCatalogMediaId(r.source));

export const pickVideoTarget = (entry, slot) => {
  const items = shotVideoRefs(entry);
  const existing = items[slot];
  if (existing) return { type: "replace", id: existing.id };
  // Tag uniqueness is scoped to EVERY video-kind ref on the card (matching addRef()'s own
  // nextTag(card.refs.filter(kind), pre) convention in master-storyboard.jsx), not just the
  // resolvable ones shotVideoRefs() above returns for slot alignment -- an owner-typed video
  // ref with no source yet (Deep Focus's "file name or URL" field starts empty) still holds
  // its tag, and a newly-appended ref must never collide with it.
  const allVideoRefs = (entry.c.refs || []).filter((r) => r.kind === "video");
  return { type: "append", tag: nextTag(allVideoRefs, "@video") };
};

// Names of cast members this shot lists but has no picture for AT ALL. shotText() leaves
// them OUT of the prompt (citing an @imageN with nothing behind it is worse than saying
// nothing), so this is what stops that being silent: the board card shows it, where it can
// be fixed. Deliberately NOT put in the prompt itself -- that text is sent to PixAI, and "no
// reference image attached" is noise in a generation request.
//
// "Has no picture" is asked with resolvedImage(), NOT positionTag() (which this used to
// trust): once the closing frame joined the numbering for R2V/V2V (usesCloseFrame above), a
// 6th cast member on a two-frame shot loses its slot to PixAI's 6-image cap while holding a
// perfectly good picture. positionTag() returns null for BOTH "no picture" and "capped", so
// reading it here reported the capped case as "no image" -- telling the owner to fix a
// picture that was never broken (this exact misfire is one of the findings that refuted
// round 1 of the closing-frame fix). castPastBudget() below is the capped half's honest
// report. The `kind === "image"` test keeps the old answer for a video/audio cast member --
// never image-referenceable, still reported here, exactly as before.
export const castMissingImages = (entry, p, imgSrc) => {
  const resolve = imgSrc || noImgSrc;
  return (p.assets || [])
    .filter((as) => (entry.c.cast || []).includes(as.id))
    .filter((as) => !(as.kind === "image" && resolvedImage(as, resolve)))
    .map((as) => as.name || "(unnamed)");
};

// Names of cast members that HAVE a picture and are still not sent: they lost the 6-slot
// contest (frames first, then cast, then refs -- shotImageRefs()'s own ordering). Asked via
// positionTag() ON PURPOSE: a resolvable entity positionTag() cannot number is, by
// construction, one the slice(0, 6) trimmed -- the cap's own signal, from the SAME ordering
// that actually trims. Do not re-derive the ordering a second way here; two implementations
// of one ordering is the two-numbering-systems corruption this whole file exists to end.
// The board card renders this as "past the reference limit -- not sent" (drop a reference
// or a frame to fit), a different repair from castMissingImages' "attach a picture".
export const castPastBudget = (entry, p, imgSrc) => {
  const resolve = imgSrc || noImgSrc;
  return (p.assets || [])
    .filter((as) => (entry.c.cast || []).includes(as.id))
    .filter((as) => as.kind === "image" && resolvedImage(as, resolve) && !positionTag(entry, p, resolve, as.id))
    .map((as) => as.name || "(unnamed)");
};

// The Cast & assets panel's live reference-slot arithmetic (owner decision, 2026-07-27):
// PixAI takes 6 reference images per generation, and an attached frame claims its slot only
// when it actually RESOLVES to an image (no reserved-empty entries -- see usesCloseFrame's
// comment for the refuted round-1 alternative), so the cast/ref budget is 6 minus attached
// frames: 4 with both frames, 5 with one, 6 with none. `frames` is counted off
// shotImageRefs()'s own items rather than by re-testing the frame fields, so this can never
// disagree with the list that actually ships; frames can never themselves be trimmed (they
// sort first and there are at most two). `used` counts every in-cast image asset and image
// ref that resolves to a picture, deliberately UNCAPPED -- used > budget is exactly the
// "something below is not being sent" state the panel must not hide (shotImageRefs slices
// to 6, so the overflow would otherwise vanish without a trace).
export const refBudget = (entry, p, imgSrc) => {
  const resolve = imgSrc || noImgSrc;
  const c = entry.c;
  const frames = shotImageRefs(entry, p, resolve).filter((it) => it.kind === "frame").length;
  const used =
    (p.assets || []).filter((as) => as.kind === "image" && (c.cast || []).includes(as.id) && resolvedImage(as, resolve)).length +
    (c.refs || []).filter((r) => r.kind === "image" && resolvedImage(r, resolve)).length;
  return { used, budget: 6 - frames, frames };
};

export const shotText = (entry, p, imgSrc) => {
  const { c, code, ai } = entry;
  // Hard early-return, never merged with the composition below -- a promptOverride is the
  // owner's own final word on this shot's text. Composing Camera/Lighting/cast INTO an
  // already-hand-edited override on every re-sync would duplicate that scaffolding deeper
  // into the text on each cycle (the override IS usually that same composed text with one
  // clause nudged, so it already contains its own Camera/Lighting/etc lines).
  if (c.promptOverride) return effectivePrompt(c);
  const resolve = imgSrc || noImgSrc;
  const idx = flat(p).findIndex((x) => x.c.id === c.id);
  const prev = idx > 0 ? flat(p)[idx - 1] : null;
  const L = [`[${code} — "${c.title || "untitled"}"]  (${c.mode}, ~${c.duration}s, ${connectMeta(c.connect).label})`, ""];
  if (c.connect === "extend" && prev) L.push(`Continue seamlessly from the previous clip ${prev.code} (upload it as @video1).`);
  // Gated on MODE, not connect. shotImageRefs() -- the function that actually reserves the
  // frame slots -- used to decide by `c.mode === "FLF"` too, so gating the DESCRIPTIONS on
  // `c.connect` meant the two disagreed: a shot set to FLF mode had both frames attached and
  // sent, with nothing in the prompt saying what they were, and the reverse case described
  // frames that no slot had been reserved for. The descriptions earn their place -- telling
  // the model what the opening and closing images are is what makes the motion between them
  // land.
  //
  // DELIBERATELY NARROWER than usesCloseFrame() (2026-07-27): the closing frame now joins
  // the NUMBERING for R2V/V2V as well, but these description lines stay FLF-only. Round 1
  // of that fix widened this gate to match and was refuted for it: with frames routinely
  // undescribed on R2V shots it emitted "Opening frame @image1: —" noise on every one, and
  // the `|| c.openFrame.tag` fallbacks below re-opened the raw-.tag wrong-picture citations
  // M35 deleted. How a composed R2V prompt should talk about its frames is a real question
  // deliberately left unanswered for now -- widen this only with an actual answer, not to
  // make the two gates look symmetrical.
  if (c.mode === "FLF") {
    // positionTag(), not the frame's own raw .tag -- see shotImageRefs()'s frame-reservation
    // comment. A frame's raw .tag is free text the owner can edit in FrameSlot's UI and can
    // drift from its actual, guaranteed slot (e.g. it still reads "@image2" from before the
    // shot's cast composition changed, while the frame is now really reserved @image1).
    // positionTag() is always the live, structurally-guaranteed number -- falls back to the
    // raw tag only when the frame has no resolvable image in THIS shot at all (nothing live
    // to number, matching every other fallback in this function).
    const openTag = positionTag(entry, p, resolve, "openFrame") || c.openFrame.tag;
    const closeTag = positionTag(entry, p, resolve, "closeFrame") || c.closeFrame.tag;
    if (c.openFrame.desc || openTag) L.push(`Opening frame ${openTag || "(first image)"}: ${c.openFrame.desc || "—"}`);
    if (c.closeFrame.desc || closeTag) L.push(`Closing frame ${closeTag || "(last image)"}: ${c.closeFrame.desc || "—"}`);
  }
  L.push("", c.prompt || "(prompt tbd)");
  if (c.connect === "extend" || c.connect === "flf") L.push(CONTINUITY_PHRASE);
  // Project "Look": a style paragraph applied to every shot so the whole film reads as
  // one visual world. Appended to each shot's own prompt (and its shot-list text, which
  // is the same string) -- the project-level analogue of the per-shot cast block.
  if (p.look) L.push("", `Look (consistent across the film): ${p.look}`);
  // Only cast/refs this shot actually HAS a picture for. positionTag() returns the live,
  // structurally-guaranteed @imageN a picture occupies in THIS shot; nothing means the shot
  // carries no image for them, and the old `|| as.tag` fallback then cited their project-
  // GLOBAL tag instead -- "Greg — reference @image4" when no @image4 is attached and the
  // drawer, which numbers purely by position, calls something else that. That is exactly the
  // two-numbering-systems corruption the long comment above shotImageRefs() describes, and
  // the fallback quietly re-opened it. A miscast shot is not silently swallowed: the board
  // card flags a cast member with no picture (see castMissingImages), which is where it can
  // be seen and fixed, rather than in text that gets sent to PixAI.
  const usedCast = (p.assets || []).filter((as) => c.cast.includes(as.id))
    .map((as) => ({ as, tag: positionTag(entry, p, resolve, as.id) }))
    .filter((x) => x.tag);
  if (usedCast.length) { L.push("", "Keep consistent:"); usedCast.forEach(({ as, tag }) => {
    L.push(`  ${as.name} — ${as.lock ? "maintain exact appearance from " : "reference "}${tag}`);
  }); }
  // An IMAGE ref with no live position is left out entirely -- citing an "@imageN" this shot
  // does not number is either noise the model drops or, worse, an instruction pointing at a
  // different picture (see castMissingImages above for the same rule applied to cast, and
  // shotImageRefs()'s header for why a raw .tag cannot be trusted as a fallback).
  //
  // A VIDEO ref is not the same case and must not be filtered with it. positionTag() only ever
  // numbers shotImageRefs(), which is images by definition, so it returns null for EVERY video
  // ref -- filtering on it alone silently dropped "@video1" out of every composed prompt that
  // had one. "@videoN" is its own namespace, assigned by pickVideoTarget() over the card's own
  // video refs and never renumbered by position, so the stored tag is not a fallback there: it
  // is the only name that ref has, and it is always correct.
  const usedRefs = (c.refs || [])
    .map((r) => ({ r, tag: positionTag(entry, p, resolve, r.id) || (r.kind === "image" ? null : r.tag) }))
    .filter((x) => x.tag);
  if (usedRefs.length) { L.push("", "Other references:"); usedRefs.forEach(({ r, tag }) => {
    L.push(`  ${tag} — ${r.role || "(role tbd)"}${r.source ? `  [${r.source}]` : ""}`);
  }); }
  if (c.camera) L.push("", `Camera: ${c.camera}`);
  if (c.lighting) L.push(`Lighting/Mood: ${c.lighting}`);
  if (c.audioCue) L.push(`Audio: ${c.audioCue}`);
  if (c.transIn || c.transOut) L.push(`Edit transitions: in ${c.transIn || "—"} / out ${c.transOut || "—"}`);
  if (c.notes) L.push(`Notes: ${c.notes}`);
  return L.join("\n");
};

// ---------- Generate-shot payload (drives /api/loom/generate + /api/price) ----------
// `imgSrc(thumbId, source)` is injected rather than closed-over so this stays pure:
// in master-storyboard.jsx it resolves against the component's `thumbs` state; here
// (and in tests) callers pass whatever lookup they like.
export const shotPayload = (entry, project, imgSrc) => {
  // The engine, and the mode the drawer's gating lands this shot on there (issue #90, C5):
  // the server accepts any (mode, engine) pair, so a Multi-Reference shot on V3.2 used to be
  // priced and sent as a referenceVideo job V3.2 has no road for. The entry is re-derived for
  // the gated mode, so the images and the prompt citing them agree with what goes out.
  const engine = engineOf(entry.c);
  const e = gatedEntry(entry);
  const c = e.c;
  const all = shotImageRefs(e, project, imgSrc);   // already capped at 6 -- see its own comment
  // A FIRST FRAME / FIRST & LAST JOB'S PICTURES ARE ITS FRAMES (issue #90 review). The server
  // reads images[0] as the start frame (and images[1] as the end, on First & Last), whatever
  // they are. shotImageRefs puts the frames first, so with every frame there the cast and refs
  // after them are never read; but a shot SHORT of its frames had its cast pictures step up
  // into those places -- an R2V shot of two cast portraits, moved to First & Last by a V3.2
  // pick, priced and sent a paid job from one portrait to the other while the drawer showed an
  // empty frame bank. So the frames alone go out when the frames are short, and when the mode
  // was gated onto the engine (the drawer's bank for that mode is the frames, and the card
  // prices what the drawer shows). `held.images` counts the pictures left out, for
  // shotSendProblem's refusal.
  const need = c.mode === "FLF" ? 2 : c.mode === "I2V" ? 1 : 0;
  const frames = all.filter((x) => x.kind === "frame");
  const imgs = need && (e !== entry || frames.length < need) ? frames : all;
  // PixAI's real cap: at most 3 @video refs on a reference-video generation -- the video-side
  // twin of shotImageRefs()'s own 6-image cap (see that function's comment for the precedent
  // this mirrors). Nothing currently stops a shot from accumulating more than 3 video-kind
  // c.refs entries over its editing history; capping here, at the one place that builds the
  // actual /api/loom/generate body, guarantees the real submit never exceeds it regardless of
  // which surface (batchGenerate's direct call or the drawer's own prefill) triggered it.
  // The cap is the ENGINE's (refCap: 3 by default, 0 on Tsubaki), as the drawer's buildPayload
  // has it: refs past it are HELD -- still on the card, out of the payload -- never deleted.
  // `held.videos` counts them on a Multi-Reference shot (the one road video refs go out on; the
  // drawer holds none in a frame mode), so the spend asks can name them and a shot with nothing
  // else to send is refused in those words.
  const allVids = shotVideoRefs(e).map((r) => r.source);
  const vids = allVids.slice(0, refCap(engine, "videos"));
  // Draft mode renders every shot at the cheaper "basic" quality for blocking out an
  // animatic; approve the cut, turn Draft off, and re-generate the keepers at pro. Carried
  // on the payload so BOTH the price preview and the actual submit see the same quality.
  const tpl = shotTemplate(c);
  // A template shot (DESIGN_3.24 5.5, contract C5) goes out as a Multi-reference video with ONE
  // picture of the owner's -- the shot's first -- as the drawer sends it; the server refuses
  // anything else beside a recipe, so the card never prices a body that cannot be sent.
  const sentImgs = tpl ? imgs.slice(0, 1) : imgs;
  // THE LENGTH, gated by the drawer's range function (3.24, DESIGN_3.24 4): a shot's own length
  // stays the shot's, clamped into its engine's range (whole seconds; V3.0 Lite's 5 or 10) so
  // the card prices and sends what the drawer would show. A template's clip seconds are the
  // server's to count (the card does not hold them).
  return { mode: tpl ? "R2V" : c.mode, prompt: shotText(e, project, imgSrc), images: sentImgs.map((x) => x.d),
           video_refs: tpl ? [] : vids, duration: clampDuration(engine, c.duration), quality: project.draft ? "basic" : "professional",
           generate_audio: !!c.audioGen, audio_language: c.audioLanguage || "english",
           // The Channel (Normal/Private) -- the SAME real field mg-generate-drawer's own
           // channel select has always submitted (is_private: enhanced), and the server's
           // shared build_shot_video_params has accepted on this route all along; the Loom
           // client just never sent it (2026-08-06, owner correction -- an earlier audit
           // wrongly recorded "no channel field exists in the real backend contract").
           // Absent/false = Normal, matching the drawer's own default.
           is_private: !!c.isPrivate,
           // The shot's engine, ALWAYS stated (issue #90): a blank one reached the server as
           // "use the default", so every Loom price and render went out on V4.0 Lite whatever
           // the drawer showed. engineOf never yields an id the roster does not list.
           video_model: engine,
           // The drawer's prompt-helper switch (i2vPro.usePromptsHelper on the server).
           prompt_helper: !!c.videoHelper,
           // The shot's template (DESIGN_3.24 5.5), its two ids only; absent otherwise, so every
           // other shot's payload is byte-identical to before.
           ...(tpl ? { template: { recipe_id: tpl.recipe_id, tool_id: tpl.tool_id } } : {}),
           // Client-only, like hasInput (never fingerprinted, never POSTed): what the shot holds
           // that this payload leaves out -- see the two comments above.
           held: { images: all.length - sentImgs.length,
             videos: tpl ? allVids.length : drawerModeFor(c.mode) === "r2v" ? allVids.length - vids.length : 0 },
           hasInput: (sentImgs.length + (tpl ? 0 : vids.length)) > 0 };
};

// Every thumbnail id this shot's payload and prompt can resolve a picture through (issue #90,
// G): its image cast members', its image refs', and both frames' -- a superset of what
// shotPayload()/shotText() ask the resolver for, whatever the mode. The prefill effect keys on
// which of these have landed (thumbs arrive after the board), so the shot's own thumbs landing
// re-syncs the drawer and an unrelated one does not. Unique, in that order.
export const shotThumbIds = (entry, project) => {
  const c = (entry && entry.c) || {};
  const ids = [];
  const add = (x) => { const t = x && x.thumbId; if (t && ids.indexOf(t) < 0) ids.push(t); };
  ((project && project.assets) || []).filter((as) => as && as.kind === "image" && (c.cast || []).includes(as.id)).forEach(add);
  (c.refs || []).filter((r) => r && r.kind === "image").forEach(add);
  add(c.openFrame);
  add(c.closeFrame);
  return ids;
};

// ---------- the card's render body: THE priced payload, as sent (spend review S3) ----------
// The card's Render used to re-list the payload's fields one by one and dropped is_private:
// a Private shot was priced and snapshotted as Private and sent on the Normal channel. The
// body is now the priced payload object itself -- every key but the client-only `hasInput` and
// `held` -- plus the Loom's own keys, which the server pops before anything is priced or sent. A
// field added to shotPayload later reaches the POST without anyone remembering to list it.
export const shotSendBody = (payload, ids) => {
  const { hasInput, held, ...sent } = payload || {};   // eslint-disable-line no-unused-vars
  const x = ids || {};
  return { ...sent, origin: "loom-shot",
    loom_target: { board_id: x.boardId, card_id: x.cardId }, submit_id: x.submitId,
    ...(x.expectFree ? { expect_free: true } : {}) };
};

// ---------- a shot its engine cannot take: refused before any price or POST (issue #90) ----------
// The server accepts any (mode, engine) pair -- it picks a road from the mode and the image
// count and builds it for whatever engine is named (MODEL_VMODES has no Python twin) -- so the
// one check stands here, on the payload that would be sent. The road, as the server picks it
// (build_shot_video_params): I2V with an image, or FLF with two, is i2vPro (the drawer's First
// Frame / First & Last); anything else carrying a reference is referenceVideo (Multi-Reference).
// "" = sendable. A payload with nothing to send at all is not this check's to word -- the Loom's
// own "attach a frame or cast image first" refusal says it -- UNLESS the shot holds what it can't
// send (shotPayload's client-only `held`): a First Frame / First & Last shot whose pictures are
// all cast or refs (never sent in place of its frames, so the drawer's Go would refuse it too),
// and a shot whose only input is video references its engine takes none of (Tsubaki).
const videoCapWords = (label, cap) => label
  + (cap === 0 ? " takes no video references" : " takes at most " + cap + " video reference" + (cap === 1 ? "" : "s"));
export const shotSendProblem = (payload) => {
  const p = payload || {};
  const engine = engineId(p.video_model);
  const label = engineLabel(engine);
  const mode = String(p.mode || "").toUpperCase();
  const imgs = (p.images || []).filter(Boolean).length;
  const vids = (p.video_refs || []).filter(Boolean).length;
  const auds = (p.audio_refs || []).filter(Boolean).length;
  const held = p.held || {};
  const cap = refCap(engine, "videos");
  if ((mode === "I2V" || mode === "FLF") && !imgs && held.images > 0) {
    return SHOT_LABEL[drawerModeFor(mode)] + (mode === "FLF" ? " needs a start and an end frame" : " needs a start frame")
      + "; its cast and reference pictures are never sent in place of " + (mode === "FLF" ? "them" : "it") + ". Nothing was sent.";
  }
  if (!imgs && !vids && !auds) {
    return held.videos > 0 ? videoCapWords(label, cap) + ", and this shot has " + held.videos + ". Nothing was sent." : "";
  }
  const road = mode === "I2V" && imgs ? "i2v" : mode === "FLF" && imgs >= 2 ? "flf" : "r2v";
  const allowed = MODEL_VMODES[engine] || ["i2v", "flf", "r2v"];
  if (allowed.indexOf(road) < 0) {
    // A framed shot short of its frames goes out as Multi-Reference -- say why, in its own terms.
    if (road === "r2v" && (mode === "I2V" || mode === "FLF")) {
      const own = SHOT_LABEL[drawerModeFor(mode)];
      return own + (mode === "FLF" ? " needs a start and an end frame" : " needs a start frame")
        + "; without " + (mode === "FLF" ? "both" : "one") + " this shot goes out as Multi-Reference, which "
        + label + " doesn't have. Nothing was sent.";
    }
    return label + " has no " + SHOT_LABEL[road] + ", so this shot can't be sent as it is. "
      + "Pick another engine or shot type for it. Nothing was sent.";
  }
  // Video references reach only the referenceVideo road; an engine's cap there (refCap: 0 on
  // Tsubaki) is refused rather than sent. A BACKSTOP only: shotPayload never builds such a
  // payload -- it holds refs past the cap back (on the card, out of the payload, named in the
  // spend asks: heldVideoRefsLine below), as the drawer does -- so this catches a payload built
  // some other way.
  if (road === "r2v" && vids > cap) {
    return videoCapWords(label, cap) + ", and this shot has " + vids + ". Nothing was sent.";
  }
  return "";
};

// The words for video references a shot holds back -- past its engine's cap, every one on a
// Tsubaki engine (issue #90 review). The drawer dims and names them ("takes no video references.
// Still held: N"); the card's Render and Generate all have no such panel, so their spend asks
// name them instead and a job priced and sent without them never goes out unsaid. "" for none.
export const heldVideoRefsLine = (payload) => {
  const p = payload || {};
  const n = (p.held && p.held.videos) || 0;
  if (!(n > 0)) return "";
  const engine = engineId(p.video_model);
  return videoCapWords(engineLabel(engine), refCap(engine, "videos")) + ": " + n
    + (n === 1 ? " video reference on this shot is" : " video references on this shot are") + " held back, not sent and not deleted.";
};

// The words for a prompt that names a picture the send does not carry ("@image3" with two
// attached). A picture's number is its place in payload.images, so any number past the end is a
// picture PixAI never gets: the prompt was written, or edited by hand, before a picture came off
// the shot. Multi-Reference only (R2V and V2V, the road @imageN is cited on: a frame mode's
// pictures are its frames, whatever the prompt calls them), and never beside a template, whose
// recipe brings its own pictures. "" when every mention has its picture.
export const missingPicturesLine = (payload) => {
  const p = payload || {};
  const mode = String(p.mode || "").toUpperCase();
  if ((mode !== "R2V" && mode !== "V2V") || p.template) return "";
  const n = (p.images || []).length;
  const gone = [...new Set((String(p.prompt || "").match(/@image\d+/g) || []).map((t) => +t.slice(6)))]
    .filter((k) => k < 1 || k > n).sort((a, b) => a - b).map((k) => "@image" + k);
  if (!gone.length) return "";
  const names = gone.length === 1 ? gone[0] : gone.slice(0, -1).join(", ") + " and " + gone[gone.length - 1];
  return "The prompt mentions " + names + ", but "
    + (n === 0 ? "no pictures are" : n === 1 ? "only 1 picture is" : "only " + n + " pictures are") + " attached.";
};

// ---------- cost-to-finish pricing (shared by the toolbar's standing estimate and
// batchGenerate's own price-confirm dialog) ----------

// The identity of a priced shot payload: EVERY key but a named skip list, the drawer's own
// rule (priceKey, gen/priceProbeCore.js) -- over-including costs one re-price, under-including
// lets a send ride a quote for a different job. It used to be an allowlist of seven fields, and
// the engine was not one of them: a shot switched to Tsubaki kept its V4.0 Lite fingerprint, so
// the cost-to-finish cache never re-priced it and a batch's confirmed-price guard could not see
// the change (issue #90). The prompt is skipped because it never prices and changes on every
// keystroke; hasInput and held are client-only (held counts what is NOT sent, which prices
// nothing). A field added to shotPayload later is fingerprinted without anyone remembering to
// list it (the structural test pins that).
export const PRICE_FP_SKIP = ["prompt", "hasInput", "held"];
export const priceFingerprint = (payload) => priceKey(payload, PRICE_FP_SKIP);

// ---- multi-ticket free cards (issue #15) ----
// /api/price's `free` is the server's card_covers() verdict for ONE job priced alone: a
// card matched AND the tickets held cover that job's consumeAmount. Two honesty problems
// remain on the client side, both handled here so every Loom surface reads one answer:
//  (a) SHORT: a card matched but held < needed (`card_short`, with `cards_held` /
//      `cards_needed` / `card_name` alongside). OWNER RULING: the app still spends -- the
//      site does the same -- but nothing is attached and the FULL price is charged, so the
//      confirm must say exactly that and never read as partial application.
//  (b) POOL: each shot is priced independently against the SAME ticket pool, so a batch of
//      three 15s shots (3 tickets each) against 5 held prices as three "free" shots when
//      only the first is really funded. tallyPrices below spends the pool per template in
//      submission order and reclassifies the overflow as paid at full price -- so a "will
//      spend" shot is called out BEFORE the confirm, not discovered on the invoice.

// True when the price result is the SHORT case: matched, not covered. `card_short` is the
// server's own flag; the held/needed comparison is only a fallback for a response that
// carries the counts but predates the flag, and it can never widen coverage -- `free`
// (the server's card_covers) is checked first and stays authoritative.
export const priceIsShort = (pr) => {
  if (!pr || pr.free) return false;          // the server's card_covers verdict is authoritative
  if (pr.card_short === true) return true;
  const held = cardHeld(pr);
  return held != null && held < cardNeed(pr);
};

// The one honest sentence for the SHORT case -- the client twin of moonglade_backup.py's
// card_short_note(): nothing is attached, the FULL price is charged. `subject` names the
// job in the caller's own words ("this 15s shot", "this").
export const shortSpendLine = (pr, subject = "this") => {
  const need = Math.max(1, Number(pr && pr.cards_needed) || 1);
  const heldN = cardHeld(pr);
  const name = (pr && pr.card_name) ? `${pr.card_name} ` : "";
  const tail = (pr && pr.cost != null)
    ? `It will spend the full ~${Number(pr.cost).toLocaleString()} credits.`
    : "It will spend the full credit price.";
  // UNKNOWN balance (server: balance_unknown / cards_held null) is NOT "not enough" -- that
  // asserts a fact nobody read. Say the balance couldn't be read; the outcome (no card,
  // full price) is the same, the reason is honest.
  if (heldN == null || (pr && pr.balance_unknown)) {
    return `Couldn't read how many free ${name}tickets you hold (${subject} needs ${need}), so no card will be attached. ${tail}`;
  }
  return `You hold ${heldN} of the ${need} free ${name}cards ${subject} needs — not enough, so no card is used. ${tail}`;
};

// Null-safe ticket-count parsers -- ONE definition of "tickets held/needed" for every Loom
// reader (priceIsShort, shortSpendLine, the tally). `Number(null)` is 0, which is a REAL
// balance, so a bare Number() turned "unknown" into "zero held" and booked server-FREE shots
// as paid (review 2026-08-16). null/undefined/'' -> null (unknown); junk -> null.
export const cardHeld = (pr) => {
  const v = pr && pr.cards_held;
  if (v == null || v === "") return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
};
export const cardNeed = (pr) => {
  const n = Number(pr && pr.cards_needed);
  return Number.isFinite(n) && n >= 1 ? n : 1;
};

// The sentence for a job cards DO cover, with how many it takes: a 30s V4.2 Lite video uses six,
// and "a free card covers this" read as one (owner, 2026-12-23).
export const coveredLine = (pr, subject = "this") => {
  const need = cardNeed(pr);
  return need === 1 ? `A free card covers ${subject}.` : `${need} free cards cover ${subject}.`;
};

// Template key a free result draws its tickets from: the server's card_template when it
// sends one, else the card's display name. Null = the response predates both fields (or is
// not free), so the pool cannot be tracked and the server's own verdict stands.
const cardPoolKey = (pr) => (pr && (pr.card_template || pr.card_name)) || null;

// {free,paid,credits,unknown,overflow,pools} over a list of /api/price responses IN
// SUBMISSION ORDER (nulls = failed/unknown price checks, counted honestly rather than as a
// false "0 credits"). Template-aware: a shot the server priced free is only counted free
// while its template's held tickets still fund it; once the pool runs dry the rest of that
// template's shots are `overflow` -- counted as PAID at their full price, because that is
// what the site charges when the card comes up short at submit time. `pools` is
// {key: {name, held, needed}} for the confirm dialog to explain the shortfall.
export const tallyPricesDetailed = (prices) => {
  let free = 0, paid = 0, credits = 0, unknown = 0, overflow = 0;
  const pools = {};
  const overflowIndexes = [];
  // Pool balance = the MIN cards_held seen for that template across the list, fail-closed.
  // Results are priced at different times (the standing cost-to-finish pill mixes cached
  // entries; a generate in between lowers the real balance), and the old code fixed `held`
  // from the FIRST result and ignored every later reading -- so a stale-high first read
  // let later shots count as free that the pool could no longer fund. Pre-pass so order
  // of arrival can't decide the answer.
  prices.forEach((pr) => {
    if (!(pr && pr.free)) return;
    const key = cardPoolKey(pr), held = cardHeld(pr);
    if (!key || held == null) return;
    const pool = pools[key] || (pools[key] = { name: pr.card_name || key, held, needed: 0, left: held });
    if (held < pool.held) { pool.held = held; pool.left = held; }
  });
  prices.forEach((pr, i) => {
    if (pr && pr.free) {
      const key = cardPoolKey(pr);
      const need = cardNeed(pr);
      const held = cardHeld(pr);
      // Only a KNOWN balance can be drained. An unknown one (cards_held null -- the server
      // still said free, e.g. a 1-ticket job on an unread balance) is not a zero balance:
      // Number(null) is 0 and used to book these server-FREE shots as overflow/paid.
      if (key && held != null) {
        const pool = pools[key];
        pool.needed += need;
        if (pool.left >= need) { pool.left -= need; free++; return; }
        // Pool exhausted: the site attaches nothing and charges full price for this one.
        // NOTE this drains only the template the server chose when pricing this shot ALONE;
        // if a second template also covers, the submit path (which re-runs coverage live)
        // may still cover it -- so callers word overflow as an upper bound, not a certainty.
        overflow++;
        overflowIndexes.push(i);
        if (pr.cost != null) { paid++; credits += pr.cost; } else unknown++;
        return;
      }
      free++;                       // no pool info to track against -- the server's verdict stands
    }
    else if (pr && pr.cost != null) { paid++; credits += pr.cost; }
    else unknown++;
  });
  Object.values(pools).forEach((p) => { delete p.left; });
  return { free, paid, credits, unknown, overflow, pools, overflowIndexes };
};

// {free,paid,credits,unknown} -- the four-bucket shape every existing caller consumes
// (batchGenerate's dialog, the toolbar's standing cost-to-finish pill, the per-shot
// previews). Same pool-aware math as tallyPricesDetailed, minus the explanatory fields, so
// there is exactly one place this math lives.
export const tallyPrices = (prices) => {
  const { free, paid, credits, unknown } = tallyPricesDetailed(prices);
  return { free, paid, credits, unknown };
};

// formatCostEstimate/costTooltip: pure string formatters for {free,paid,credits,unknown,pending}.
// Hard rule: a displayed "0 cr"/"free" must only ever mean a genuinely settled, zero-cost
// result -- never "not yet priced" or "failed to price". Priority order is exhaustive: every
// combination of the four settled buckets plus pending maps to exactly one branch below.
export const formatCostEstimate = ({ free = 0, paid = 0, credits = 0, unknown = 0, pending = 0 } = {}) => {
  const settledNone = free === 0 && paid === 0 && unknown === 0;
  const trail = pending > 0 ? " ⟳" : "";
  if (settledNone && pending > 0) return "…";
  if (credits > 0) return `≈${credits.toLocaleString()} cr${unknown ? ` (+${unknown} unk)` : ""}${trail}`;
  if (unknown > 0) return `${unknown} unpriced${trail}`;
  if (free > 0) return `free${trail}`;          // the ticket mark is drawn where this is rendered (CostText in master-storyboard.jsx)
  if (paid > 0) return `0 cr${trail}`;     // settled, genuinely zero-cost, not free-card-covered
  return "…" + trail;
};
export const costTooltip = ({ free = 0, paid = 0, credits = 0, unknown = 0, pending = 0 } = {}) =>
  `Cost to finish: ${free} free-card, ${paid} paid (≈${credits.toLocaleString()} credits), ` +
  `${unknown} unpriced${pending ? `, ${pending} still estimating` : ""}.`;

/* ---------- the Generate panel's balance line (desktop and phone) ----------
   Owner walk 2026-09-30: after two paid renders the panel still read "2151263 credits · 9
   cards" -- the balance from when the Loom opened, unformatted -- while the gallery header read
   2,079,763. Two causes, two helpers. */

/** The line's three pieces, grouped the way the gallery header groups its credits
 *  (SeparatorBar: Number(credits).toLocaleString()). `claim` is "" when nothing is claimable. */
export const balanceLine = (acct) => {
  const a = acct || {};
  const n = Number(a.cards) || 0;
  return {
    credits: a.credits == null ? "—" : Number(a.credits).toLocaleString(),
    cards: n.toLocaleString() + " card" + (n === 1 ? "" : "s"),
    claim: a.claim_credits ? "+" + Number(a.claim_credits).toLocaleString() + " claimable" : "",
  };
};

/** HOW OFTEN IT RE-READS (code review 2026-10-02): /api/account costs three PixAI reads, and the
 *  bind key moves on every shot click, so clicking down the board read the account once per
 *  click. A bind now waits ACCOUNT_BIND_DEBOUNCE_MS for the burst to settle and reads once; the
 *  open and a landed spend (`now`) read at once and drop a bind read still waiting. The timers
 *  are handed in (this file touches no window); `read` is the caller's fetch. Display only. */
export const ACCOUNT_BIND_DEBOUNCE_MS = 600;
export const makeAccountRefresh = ({ read, setTimer, clearTimer, delay = ACCOUNT_BIND_DEBOUNCE_MS }) => {
  let pending = null;
  const stop = () => { if (pending != null) { clearTimer(pending); pending = null; } };
  return {
    now() { stop(); read(); },
    bind() { stop(); pending = setTimer(() => { pending = null; read(); }, delay); },
    cancel: stop,
  };
};

/** WHEN THE LINE RE-READS THE ACCOUNT: a key over the board's generation states (genState,
 *  genImgState, ...) that changes exactly when a spend lands -- a render or generation is out
 *  (accepted: PixAI has charged it) or has finished (done, with its picture). A task moving
 *  between its waiting tiers (running / slow / stale / paused) and every message change leave
 *  it alone, so an hour-long render is one read when it goes out and one when it lands. */
const SPEND_OUT = { running: 1, slow: 1, stale: 1, paused: 1 };
export const spendLandedKey = (...maps) => maps.map((m, i) => Object.keys(m || {}).sort()
  .map((id) => {
    const s = m[id] || {};
    if (s.phase === "done") return i + ":" + id + ":done:" + (s.mid == null ? "" : String(s.mid));
    return SPEND_OUT[s.phase] ? i + ":" + id + ":out" : "";
  })
  .filter(Boolean).join(",")).join("|");

/* ---------- per-project spend ledger: what this project ALREADY spent ----------
   2026-11-18: THE FIGURE IS THE BOARD'S SEND RECORD, and only that (tallySends below; the
   server keeps it, see /api/loom/spend). It used to be every media id the cards pointed at,
   joined to the catalog -- which billed whatever was attached to a shot, so each clip that
   was not a render sent here (linked, imported, a split's twin, a seeded example) needed its
   own fence, and the figure kept breaking. collectSpendMids survives for two jobs only: the
   imported-clip disclosure in the hover, and as the refresh trigger (a take landing changes
   it). The notes below describe that walk.

   The historical sibling of the cost-to-finish pill above. That one is a QUOTE -- it asks
   /api/price what the unrendered shots would cost. This one is a RECORD: every finished
   shot's result media_id joined to the catalog's `paid_credit`, which is PixAI's own
   server-reported actual charge for the task that made it.

   The two marks are not interchangeable and the house already separates them: `≈` is an
   estimate (formatCostEstimate, above), `~` is a settled actual (historyCore.costText, the
   DECISIONS-locked one settled-cost formatter the Runs reel and History both render
   through). A ledger wears `~`. costText itself is not imported here -- this file is
   inlined by the Flask /loom route and may import nothing (see the header) -- so the shape
   is re-derived, the same way mediaRefIndex re-derives _loom_collect_media_ids below.

   Three things this walk gets right that a naive one does not:

   1. DEDUP BY MEDIA ID. splitCardAt (loom-mutations.js) leaves BOTH halves of a split shot
      holding the same resultMid. Counting per card would bill one clip twice for every cut
      the owner makes.
   2. DEDUP BY TASK. `paid_credit` is TASK-level on every catalog row (DECISIONS,
      2026-08-16: "PixAI's server-reported actual spend, task-level on every catalog row"),
      so two media ids from one task carry the SAME charge and summing both would double it.
      The first act to reach a task owns its charge; later ones see it already counted.
   3. IMPORTED FOOTAGE IS NOT THIS PROJECT'S SPEND. A card landed via importedFootagePatch
      carries `imported: true` precisely so "re-roll/cost/debugging logic can tell the two
      apart" (that field's own comment). Its clip was paid for somewhere else, at some other
      time; billing it to this project would inflate the number. It is excluded from the sum
      and NAMED in the tooltip -- excluded, never silently dropped.

   Deliberately NOT reusing mediaRefIndex/_loom_collect_media_ids: those walk frame slots and
   cast/asset images too, which are reused INPUTS, not spend. The ledger needs its own
   resultMid-only walk, and this is it. */

// Every media id whose charge belongs to this project, in board order, deduped, with the act
// each one was first seen in. `attempts` (loom-mutations.js's withResult) carries the shots
// a re-roll superseded -- money that was really spent and that resultMid alone forgets.
export const collectSpendMids = (project) => {
  // Object.create(null), not {} -- these are SETS keyed by ids that arrive from data, and a
  // plain object inherits Object.prototype, so an id spelled "constructor" or "toString"
  // would read back truthy and be treated as already-seen. Vanishingly unlikely against real
  // media ids, and not a bug worth risking in the one place that adds up money.
  const seen = Object.create(null);
  const byAct = [];
  let imported = 0;
  ((project || {}).acts || []).forEach((act, ai) => {
    const bucket = { name: (act || {}).name || `Act ${ai + 1}`, mids: [] };
    ((act || {}).cards || []).forEach((c) => {
      if (!c) return;
      // Session P: every take is a paid render unless it is borrowed footage, so the walk is
      // per TAKE now (spendMidsOf, loom-takes-core.js). An old board derives one take from
      // resultMid, so it counts exactly as it always did.
      const own = spendMidsOf(c);
      imported += own.imported;
      own.mids.forEach((m) => { if (!seen[m]) { seen[m] = true; bucket.mids.push(m); } });
    });
    byAct.push(bucket);
  });
  return { mids: byAct.reduce((all, b) => all.concat(b.mids), []), byAct, imported };
};

// THE ONE SUM: the renders this board SENT, from POST /api/loom/spend's `sends`
// ([{task_id, card, kind, cost}]). A cost that is a number is PixAI's charge for that send
// (0 = a free card covered it); anything else is a send whose charge is not known yet, and it
// is counted as `unpriced` -- never folded into 0: a displayed "0 cr" only ever means settled
// and free. Each send is filed under the act its shot is in now; a draft's send, or one whose
// shot has since been deleted, goes under its own heading -- the money was spent either way.
// Nothing on the board itself is summed: attach, import, link or remix a clip and this
// number does not move.
export const tallySends = (sends, project) => {
  const zeroB = () => ({ paid: 0, credits: 0, zero: 0, unpriced: 0, missing: 0, results: 0 });
  const actOf = Object.create(null);
  const byAct = ((project || {}).acts || []).map((a, ai) => {
    const b = { ...zeroB(), name: (a || {}).name || `Act ${ai + 1}` };
    ((a || {}).cards || []).forEach((c) => { if (c && c.id != null && c.id !== "") actOf[String(c.id)] = b; });
    return b;
  });
  const offBoard = { ...zeroB(), name: "Drafts and deleted shots" };
  const total = zeroB();
  (Array.isArray(sends) ? sends : []).forEach((x) => {
    if (!x || typeof x !== "object") return;
    const card = String(x.card == null ? "" : x.card);
    const b = (card && Object.prototype.hasOwnProperty.call(actOf, card)) ? actOf[card] : offBoard;
    const add = (k, n) => { b[k] += n; total[k] += n; };
    add("results", 1);
    const c = x.cost;
    if (typeof c !== "number" || !isFinite(c)) { add("unpriced", 1); return; }
    if (c <= 0) { add("zero", 1); return; }
    add("paid", 1);
    add("credits", c);
  });
  return { ...total, imported: 0, byAct: offBoard.results ? byAct.concat([offBoard]) : byAct };
};

// The pill's face. Branch-for-branch the same exhaustive ladder as formatCostEstimate, minus
// the buckets a RECORD cannot have (there is no "pending" price and no free-card pool to
// track -- a card-covered shot simply settled at paid_credit 0). "" means nothing has
// rendered yet, and the caller hides the pill rather than printing a hopeful zero.
export const formatSpend = ({ paid = 0, credits = 0, zero = 0, unpriced = 0, missing = 0 } = {}) => {
  const unknown = unpriced + missing;
  if (credits > 0) return `~${Math.round(credits).toLocaleString()} cr${unknown ? ` (+${unknown} unk)` : ""}`;
  if (unknown > 0) return `${unknown} unpriced`;
  if (paid > 0 || zero > 0) return "0 cr";   // settled, genuinely zero-cost (free cards covered it)
  return "";
};

/* WHICH SHOTS NEED A POLL RE-ATTACHED, and nothing about when to ask.

   A generation submitted before a reload leaves its card at status "wip" with a
   pendingTaskId, but its in-memory poll loop died with the page -- or with the "📱 Mobile
   view" toggle, which unmounts LoomV2 and any <mg-generate-drawer> inside it outright. An
   unmount fires no 'mg-paused' event, so the card silently freezes on "Rendering…" with
   nothing left polling.

   Deduped by TASK ID, not by card and not by why we are asking, so re-running the scan is a
   genuine no-op for every task already resumed or still actively polling: no double-poll,
   whatever fires it. `resumed` is the caller's own record and is UPDATED here, so a caller
   that scans twice in one commit cannot start two loops for one task.

   Pure and side-effect free apart from that record, so the rule can be proven with a plain
   object instead of a mounted React tree. */
export const cardsToResume = (project, resumed) => {
  const seen = resumed || Object.create(null);
  const out = [];
  ((project || {}).acts || []).forEach((a) => {
    ((a || {}).cards || []).forEach((c) => {
      if (!c || c.status !== "wip" || !c.pendingTaskId) return;
      const tid = String(c.pendingTaskId);
      if (Object.prototype.hasOwnProperty.call(seen, tid)) return;
      seen[tid] = true;
      out.push({ id: c.id, taskId: c.pendingTaskId, startedAt: c.genStartedAt });
    });
  });
  return out;
};

/* ONLY THE LATEST REQUEST WINS -- a tiny gate for a read whose answer can arrive stale.

   The spend read's staleness check used to be "is this still the same board?", keyed on the
   joined media-id list. That is IDENTICAL for every request about one board, so it could not
   tell an earlier in-flight read from a later one -- and two reads of the same board overlap
   routinely, because refreshSpend (the pill's own click) deliberately bypasses the
   short-circuit that would otherwise stop a second concurrent fetch. If the network returned
   them out of order, whichever landed second won regardless of which was issued last, and a
   paid_credit backfill landing in between would be silently rolled back on screen.

   `begin()` hands out a token and makes it the only winner; `wins(token)` answers whether
   that request is still the newest; `cancel()` retires every token in flight (the
   board-emptied path, where there is no request to wait for at all). A closure rather than a
   pure function because "newest" is state by definition -- but state a test can drive
   directly, with no DOM and no React. */
export const makeLatestOnly = () => {
  let latest = 0;
  return {
    begin() { latest += 1; return latest; },
    wins(token) { return token === latest; },
    cancel() { latest += 1; },
  };
};

/* IS THERE ANYTHING TO SHOW? The pill's own gate, here rather than inline at the toolbar,
   because it is a claim about the LEDGER and not about the layout.

   `results > 0` alone was wrong for one real, first-class board: a project assembled
   purely from the Footage tab's "Browse library" import. An imported card never
   contributes to `results` (that is the whole point of the exclusion), so such a board
   rendered no pill -- and the tooltip is the ONLY place imported clips are ever disclosed,
   so "the hover names it instead of silently dropping it" was untrue on exactly the boards
   where every clip was imported. An empty board still shows nothing. */
export const spendPillShown = (s) =>
  ((s || {}).results || 0) > 0 || ((s || {}).imported || 0) > 0;

// The pill's hover: the one sentence, then the per-act breakdown, then what the number is.
export const spendTooltip = (s = {}) => {
  const n = s.results || 0, paid = s.paid || 0, credits = s.credits || 0;
  const head = `Spent so far: ${n} render${n === 1 ? "" : "s"} sent from this board — ` +
    `${paid} paid (~${Math.round(credits).toLocaleString()} credits), ` +
    `${s.zero || 0} covered by a free card, ${s.unpriced || 0} with the charge not known yet` +
    (s.imported ? `, plus ${s.imported} imported clip(s) not counted — paid for elsewhere` : "") + ".";
  const acts = (s.byAct || []).filter((a) => a.results > 0);
  const lines = acts.length > 1 ? acts.map((a) => `  ${a.name}: ${formatSpend(a) || "0 cr"}`) : [];
  return [head].concat(lines).join("\n") +
    "\n" + "Counts only renders sent from this board. A clip linked, imported or remixed onto a shot is never counted; renders from before 29 Sep 2026 count where the board kept their task.";
};

// ---------- duration / pricing math feeding the timeline reel ----------

// reel uses the ACTUAL generated length when a shot has rendered, else the planned duration
// A recorded length of 0 or below is unknown (code review 2026-10-02): the planned one stands in.
export const durOf = (c) => { const a = Number(c.actualDur); return a > 0 ? a : (Number(c.duration) || 0); };

// The reel spans the cut (The Loom.dc.html:1009, each segment `flex: dur`): `scale` is the cut's
// own length, so the shots always fill the strip however short the cut is. It used to be
// max(total, project.target) -- a 480 s default target drew a single 6 s shot as a 1% sliver on
// an empty strip, with no control anywhere to change the target. `over` still reads the target
// for anything that wants it.
export const reelStats = (entries, target) => {
  const total = entries.reduce((s, x) => s + durOf(x.c), 0);
  const scale = total || 1;
  const over = total - target;
  return { total, scale, over };
};

// ---------- the timeline drawer's heights (The Loom.dc.html:1001, Loom Handoff P3/P9) ----------
//
// Three states, cycled by a click on the grip: hidden 0, slim 86 (the reel and its label line),
// full. The design's full view is 372 px (a 300 px preview over the slim strip); Session P adds
// the music bed zone and the continuity ribbon under the reel, and no page draws all of that
// together. The fit rule: the full drawer is min(designFull, room - boardMin), where `room` is
// the window height below the drawer's top edge, so the board always keeps boardMin px in view.
// The preview shrinks first (300 down to 150); past that the drawer's own body scrolls, never the
// page. A tiny window floors the drawer at the slim strip plus one more reel's height.
export const TL_SLIM = 86;
export const TL_PREVIEW_MAX = 300;
export const TL_PREVIEW_MIN = 150;
export const TL_BOARD_MIN = 240;
export const TL_REEL = 44;

export const timelineFit = (room, designFull) => {
  const floor = TL_SLIM + TL_REEL;
  const under = designFull - TL_PREVIEW_MAX;          // everything drawn under the preview
  const r = Number(room);
  const full = Number.isFinite(r) && r > 0
    ? Math.max(floor, Math.min(designFull, Math.floor(r - TL_BOARD_MIN)))
    : designFull;
  const preview = Math.max(TL_PREVIEW_MIN, Math.min(TL_PREVIEW_MAX, full - under));
  return { full, preview, scrolls: preview + under > full };
};

// The drawer's height for a state.
export const timelineHeight = (state, fit) =>
  state === "hidden" ? 0 : state === "full" ? fit.full : TL_SLIM;

// The grip's click: hidden -> slim -> full -> hidden (The Loom.dc.html:1002).
export const nextTimelineState = (state) =>
  state === "hidden" ? "slim" : state === "slim" ? "full" : "hidden";

// ---------- full-bundle export: naming what did NOT travel (M24) ----------
//
// /api/loom/export-bundle zips the project plus every media file it references and answers
// with two headers: X-Bundle-Missing-Count (the true total, authoritative) and
// X-Bundle-Missing (the ids themselves, comma-separated and deliberately LENGTH-CAPPED -- a
// header that grows with the project is how a bundle downloads fine on the machine that built
// it and is rejected by a proxy on the next one, so the server truncates with a trailing
// "+N more" and keeps the complete, labelled list inside the zip's project.json). The client
// used to read the count alone and say "2 referenced file(s) couldn't be found on disk", which
// is the whole of M24: a number, and no way to tell WHICH shot lost a file short of unzipping
// the bundle and reading project.json by hand.
//
// The header carries ids, not places, and it has to stay small for the reason above. So the
// act/shot labels are re-derived HERE, from the project the client just posted -- it holds the
// whole thing in memory, so nothing needs to ride in the header to name a shot. That makes
// this walk a second implementation of the server's `_loom_collect_media_ids`, and it must
// stay faithful to it (same four sources, same "A·01 Title (openFrame)" shape): the same file
// gets named in two places the owner will compare -- this report and the zip's own
// missing_media manifest -- and one file with two different names is its own bug report.

export const mediaRefIndex = (project) => {
  const ids = {};
  const note = (mid, where) => { const k = String(mid); (ids[k] = ids[k] || []).push(where); };
  ((project || {}).acts || []).forEach((act, ai) => {
    (act.cards || []).forEach((c, ci) => {
      const title = (c.title || "").trim();
      const code = `${actLetter(ai)}·${String(ci + 1).padStart(2, "0")}${title ? ` ${title}` : ""}`;
      if (c.resultMid) note(c.resultMid, `${code} (shot result)`);
      // Session P: every take's clip travels in the bundle (the server walks the same list).
      (Array.isArray(c.takes) ? c.takes : []).forEach((t) => {
        const m = t && t.mid ? String(t.mid) : "";
        if (m && m !== String(c.resultMid || "")) note(m, `${code} (take ${t.n})`);
      });
      ["openFrame", "closeFrame"].forEach((slot) => {
        const f = c[slot] || {};
        if (f.mediaId) note(f.mediaId, `${code} (${slot})`);
      });
    });
  });
  ((project || {}).assets || []).forEach((a) => {
    if (a.mediaId) note(a.mediaId, `cast/asset ${a.name || a.tag || a.id || "?"}`);
  });
  // Session P (P3): the music bed travels too (beds/<file> in the zip); the server names a
  // missing one "music bed", and so does this.
  const bed = (project || {}).bed;
  if (bed && bed.file) note(bed.file, "music bed");
  return ids;
};

// {total, rows:[{mid, where:[label,...]}], hidden} for the export-bundle response headers.
// `hidden` is derived from the COUNT header rather than from the "+N more" marker, because the
// count is the one value the server calls authoritative and the list is best-effort. That is
// also what covers the list header being absent altogether -- an older gallery, or a project
// whose every missing id was dropped by the server's ASCII sanitiser -- where rows comes back
// empty, hidden equals total, and the dialog degrades to the count-plus-a-pointer-to-the-zip
// rather than to a wrong or empty claim. A row whose id the walk above cannot place keeps an
// empty `where`; it is shown as a bare id, never guessed at.
export const bundleMissingReport = (project, countHeader, listHeader) => {
  const total = Math.max(0, parseInt(countHeader || "0", 10) || 0);
  const index = mediaRefIndex(project);
  const rows = String(listHeader || "").split(",").map((s) => s.trim())
    .filter((s) => s && !/^\+\d+ more$/.test(s))
    .map((mid) => ({ mid, where: index[mid] || [] }));
  return { total, rows, hidden: Math.max(0, total - rows.length) };
};
