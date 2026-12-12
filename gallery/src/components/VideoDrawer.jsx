import React, {
  forwardRef, useCallback, useEffect, useImperativeHandle, useRef, useState,
} from "react";
import { apiUpload } from "../api.js";
import { isPrivacyBlurOn, privacyBlurClass } from "../lib/privacyBlur.js";
import { createPortal } from "react-dom";
import Icon from "../icons/Icons.jsx";
import CostBadge from "./CostBadge.jsx";
import SpendButton from "./SpendButton.jsx";
import {
  MODELS, MODEL_VMODES, MODE_LBL, MODE_PH, CHANNEL_CAP, CAMERA_OPTS, AUDIO_LANGS,
  DEFAULT_MODEL, SHOT_LABEL, bankView,
  clampDuration, durationRange, rangeText, inputSeconds, modelTakes, refCap,
  catalogOrder, catalogTemplates, templateSlots, templateHasPixaiPrompt, templatePictureCount,
  audioOffered, ratiosFor, TEMPLATE_UNAVAILABLE, templateBlocked,
  VIDEO_PREFS_KEY, savedQuality, openingQuality,
  applyTemplate as applyTemplateState,
  friendlyGenErr, refItem, primaryBank, setPrimaryBank, buildPayload, hasAnyRef,
  applyMode as applyModeState,
  applyModelGating as gateModelState,
  applySetRefs as applySetRefsState,
  applyPrefill as applyPrefillState,
  flfMissingStart as flfMissingStartOf,
  VIDEO_RATIOS, ratioLabel, ratioOffered,
  linesShown,
} from "../gen/videoDrawerCore.js";
import usePriceProbe from "../gen/usePriceProbe.js";
import { requestPrice } from "../gen/priceRequest.js";
import { priceKey } from "../gen/priceProbeCore.js";
import { groupCards, modelCards, pendingPrices } from "../gen/videoModelCardsCore.js";
import { fetchVideoCatalog } from "../gen/videoCatalog.js";
import { accountPrefs } from "../hooks/useAccountPrefs.js";
import { submitTask } from "../gen/submitTask.js";
import { CEILING_MS } from "../notify/pollCadence.js";
import { chipify as refChipify, promptText as refPromptText } from "../gen/refChips.js";
import "../styles/gen-drawer.css";

/* ---- the Tsubaki Multi-Reference aspect ratio (reference 36: PixAI's "Aspect Ratio" popover on
   the prompt bar -- Auto · 1:1 · 2:3 · 3:2 · 3:4 · 4:3 · 9:16 · 16:9 · 21:9, each with its shape).
   Lane w2-small, 2026-09-28. In the dock it is a chip on the composer's top row that opens the
   popover upward, PixAI's own pattern; elsewhere (the phone's Video mode) the same grid sits in
   the SHOT MODE slab, where CAMERA stands for the other modes. The pick rides the payload as
   `ratio` only for a Tsubaki engine in Multi-Reference and never as Auto
   (videoDrawerCore.ratioForPayload). ---- */
function RatioGlyph({ r }) {
  if (!r || r === "adaptive") return <span className="mgd-rglyph auto" aria-hidden="true" />;
  const [x, y] = r.split(":").map(Number);
  const L = 12;
  const w = x >= y ? L : Math.max(4, Math.round((L * x) / y));
  const h = y >= x ? L : Math.max(4, Math.round((L * y) / x));
  return <span className="mgd-rglyph" style={{ width: w, height: h }} aria-hidden="true" />;
}
function RatioGrid({ value, onPick, big, ratios }) {
  return (
    <div className={"mgd-rgrid" + (big ? " big" : "")} role="radiogroup" aria-label="Aspect ratio">
      {(ratios || VIDEO_RATIOS).map((r) => (
        <button key={r} type="button" role="radio" aria-checked={value === r}
          className={"mgd-rchip" + (value === r ? " on" : "")}
          title={r === "adaptive" ? "Auto — PixAI works the frame out from the references" : r}
          onClick={() => onPick(r)}>
          <RatioGlyph r={r} /><span>{ratioLabel(r)}</span>
        </button>
      ))}
    </div>
  );
}
function RatioPopover({ value, onPick, ratios }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  useEffect(() => {
    if (!open) return undefined;
    const down = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false); };
    // Escape closes the popover only -- stopped here so the dock under it stays open.
    const key = (e) => { if (e.key === "Escape") { e.stopPropagation(); setOpen(false); } };
    document.addEventListener("pointerdown", down, true);
    window.addEventListener("keydown", key, true);
    return () => {
      document.removeEventListener("pointerdown", down, true);
      window.removeEventListener("keydown", key, true);
    };
  }, [open]);
  return (
    <span className="mgd-ratiowrap" ref={ref}>
      <button type="button" className={"mgd-ratiochip" + (open ? " open" : "")}
        aria-haspopup="dialog" aria-expanded={open} title="Aspect ratio"
        onClick={() => setOpen(!open)}>
        <RatioGlyph r={value} /><span>{ratioLabel(value)}</span><span className="mgd-ratiocaret">▾</span>
      </button>
      {open ? (
        <div className="mgd-ratiopop" role="dialog" aria-label="Aspect Ratio">
          <div className="mgd-ratiotitle">Aspect Ratio</div>
          <RatioGrid value={value} ratios={ratios} onPick={(r) => { onPick(r); setOpen(false); }} />
        </div>
      ) : null}
    </span>
  );
}

/* VideoDrawer -- the React port of static/mg-generate-drawer.js's <mg-generate-drawer> (no-vanilla
   campaign, component 7, the last one). The shared VIDEO generation form: 3 modes (i2v / first-
   last-frame / reference-to-video), 6 image + 3 video + 1 audio ref banks, the 9-model roster
   with capability gating (per-engine tables in videoDrawerCore.js -- modes, durations, the
   negative/camera fields, reference caps), negative prompt, Channel, live cost (embedded React
   CostBadge), and submit. Mounted by the gallery's Generate dock (Video tab), mobile's Video mode, and the Loom's
   video drawer.

   SUBMIT RIDES THE ROAD (2026-08-23). This drawer no longer POSTs /api/loom/generate itself and
   no longer owns a poll loop: doGenerate() calls gen/submitTask.js like the three image routes
   do, and completion arrives through the Jobs engine's one poller. Two things were wrong with
   the old arrangement, and neither was visible from inside this file. (1) It never registered
   its own job -- it dispatched mg-submit and trusted the HOST to call Jobs.register. The desktop
   shell did; AppMobile did not, so a video started from the phone reached neither the Activity
   tray nor the server's orphan sweep. Registration now belongs to the road (submitTask ->
   Jobs.track -> register), which every surface rides, so no host can forget it. (2) Its poller
   carried a hand-copied duplicate of the Loom's tier thresholds under a "KEEP IN SYNC" comment;
   that table is now notify/pollCadence.js and there is exactly one gallery-side poller reading
   it. Still ONE poll loop per task -- this drawer's was REPLACED by the engine's, not joined to
   it. What stayed here is what is genuinely the drawer's: the refusal gates before any spend,
   the wording of every status tier, and all sixteen DOM events.

   PORT SHAPE. The vanilla was an event-based CUSTOM ELEMENT driven imperatively (prefill()) by its
   hosts; this stays a DROP-IN for that contract, not a rewrite of it:
   - The ref resolves to the ROOT DOM NODE with prefill/setRefs/flushPromptEdit/setBusy/payload hung
     directly on it and a `mode` getter (see the useImperativeHandle below) -- so bindGenDrawer's
     el.addEventListener + el.prefill, App.jsx's document-level listeners, and every createElement
     call site keep working against a real node, exactly as they did against the custom element.
   - The 16 events stay BUBBLING, composed DOM CustomEvents dispatched off that node (emit()), NOT
     React callback props: mg-submit / mg-result / mg-error / mg-slow / mg-paused / mg-dirty /
     mg-prompt-commit / mg-mode-commit / mg-duration-commit / mg-audio-commit / mg-model-commit /
     mg-channel-commit / mg-helper-commit / mg-template-commit / mg-apply-all-request / mg-pick-request (the last
     carrying a respond() in its detail). Hosts catch them unchanged. The *-commit events and
     mg-apply-all-request leave only from a direct user action (the userSetMode pattern), never
     from prefill or gating, so a host that answers one with a prefill cannot loop (issue #90).
   - MUTABLE form state lives in ONE ref (`st`) with a forceUpdate tick, mirroring the vanilla's
     `this._*` fields exactly. This is deliberate over useState on the SPEND-critical prefill path:
     prefill()'s mode->slots->gating sequence reads state it just mutated, which React's batched
     async setState would make subtly wrong (a stale read here spends real credits on the wrong
     shot -- the exact class of bug the vanilla's comments catalogue). Refs + one render read give
     the vanilla's synchronous semantics with React doing the paint.
   - The contenteditable prompt (@image/@video/@audio chips) and the floating ref preview are
     managed IMPERATIVELY through refs; React renders their wrapper once and never touches their
     children (the classic contenteditable+React trap). The chipify/promptText logic is verbatim.
   - Concurrent result lines are React state, one per submission, patched by id -- PixAI runs
     tasks in parallel and a second submit must never overwrite the first one's live status.
     Each submission's tracking is the Jobs engine's, outside this component's lifecycle, so an
     in-flight ~210k-credit video render is not orphaned by a view closing (a host still defers
     unmount 360ms for the .mgd-closing exit; that is now animation, not spend safety).

   Props: `loomCtx` (hide the drawer's own Camera/quality -- the Loom owns equivalents -- and
   show the engine slab's "Use these settings for every shot", whose shots only the Loom has) and
   `dock` (below). All other host communication is through the ref's methods and the bubbling
   DOM events above.

   DOCK MODE (`dock` prop, Generate dock only -- 2026-08-16 fidelity pass, Frontend
   Gallery.dc.html 1541-1591). The DC draws ONE composer footer at the dock level -- prompt
   box, NEGATIVE row (while expanded), cost stack + Generate -- shared by every tab. Rather
   than a second submit path in the dock, THIS component keeps owning its prompt, negative,
   CostBadge and Generate button and simply RENDERS them into the dock's footer slots via React
   portals: `dock = { topEl, promptEl, negativeEl, goEl, balance, expanded }`, each *El a DOM
   node the dock owns (null until mounted -- nothing renders for that slot until it exists; in
   dock mode the pieces never render inline, so the contenteditable prompt mounts exactly once
   and its imperative content survives tab switches); `expanded` is the dock's ▲ state -- the
   three settings slabs hide (CSS only) while it is false, as the DC's settings grid does
   (DC 1209). The Generate button in the footer is the
   SAME button: same `canGo` (price-identity gate), same doGenerate, same "Rendering…" latch;
   the CostBadge in the footer is the SAME instance costRef drives (the price probe untouched).
   Without `dock` (the Loom, mobile Video mode) everything renders inline exactly as before. */

let lineSeq = 0;

// A template card with no art of its own: the board's drawn placeholders (2A).
const TPL_GRADS = ["#5b3d8f,#1d1a3a", "#2f5f7a,#1a1a35", "#8a4a77,#241a3f", "#4a4f9a,#1b1838",
  "#3a7a6a,#171b33", "#7a5a3a,#201a30", "#6a3d8f,#161430", "#3d6a9a,#1c1a3c"];

/* A template's cover; the tile of colour when it has none or its picture will not load. */
function TemplateArt({ src, grad }) {
  const [failed, setFailed] = useState("");
  if (src && failed !== src) return <img className="mgd-tplart" src={src} alt="" decoding="async" onError={() => setFailed(src)} />;
  return <i className="mgd-tplart" style={{ background: "linear-gradient(140deg," + grad + ")" }} />;
}

// A Loom render's submit id ([a-z0-9], well inside the server's [A-Za-z0-9_-]{1,64}): one per
// Go click, so the server's journal can tell a replay of THIS render from a new one.
const newSubmitId = () => "d" + Date.now().toString(36)
  + Math.random().toString(36).slice(2, 10) + Math.random().toString(36).slice(2, 10);
// The Loom's reading of a POST that returned no task: `unclear` when the road got no answer (a
// throw, an unreadable body) or the server said the render may have started; `answer` is the
// raw {threw, status, body} for the host's own classifier.
const answerFlags = (a) => {
  const b = a && a.body;
  const unclear = !a || !!a.threw || !b || typeof b !== "object" || !!b.unclear;
  return { unclear, answer: a || { threw: true } };
};

const VideoDrawer = forwardRef(function VideoDrawer(props, ref) {
  // `style`/`className` pass through to the root so a host can position/hide the node exactly as
  // it did the custom element (the Loom mounts it once and toggles style.display by tab).
  const { loomCtx, style, className, dock } = props;
  const inDock = !!dock;

  // ---- mutable form state (the vanilla's this._* fields), one ref + a forceUpdate ----------
  const st = useRef({
    mode: "i2v",
    slots: [null],       // i2v/flf primary bank ([0]=start, [1]=end for flf)
    imgSlots: [null],    // r2v image bank (max 6)
    vidSlots: [],        // r2v video bank (max 3)
    audSlot: null,       // {media_id, filename} | null
    model: DEFAULT_MODEL,
    duration: 5,
    camera: "unset",
    quality: openingQuality("", DEFAULT_MODEL),   // the saved choice lands once the prefs store answers
    channel: "normal",
    audioGen: false,
    audioLanguage: "english",
    videoHelper: false,  // DC 1919: 'Video prompt helper' off by default (the opposite of image gen)
    ratio: "adaptive",   // the Tsubaki Multi-Reference aspect ratio; Auto (nothing sent) by default
    // The video template on (3.24, DESIGN_3.24 5; videoDrawerCore.applyTemplate), and the
    // drawer as it was before it, which Remove puts back.
    template: null,
    preTemplate: null,
    templateMissing: "",   // the tool id of a shot's template this drawer cannot apply (blocks Go)
    negative: "",
    modeNote: "",
    rendering: false,
    hostBusy: false,
    // The Loom's target for a Go click (loomCtx only): {board_id, card_id, draft}, set by the
    // host as its selection changes (node.setLoomTarget) and CAPTURED at the click.
    loomTarget: null,
    // The price VERDICT no longer lives here: it is the shared probe's React state
    // (gen/usePriceProbe.js), which is also what repaints on every transition -- the
    // rerender() that used to sit beside each verdict write by hand.
  });
  const [, force] = useState(0);
  const rerender = useCallback(() => force((n) => n + 1), []);

  // GET /api/video/catalog (contract C2/C5): the engines in PixAI's config order and the
  // templates. Read once per page (gen/videoCatalog.js); until it lands, or when it fails, the
  // picker shows its built-in order and the shelf is not drawn.
  const catRef = useRef(null);
  // A shot that names a template the drawer could not apply (the catalog not loaded yet, failed,
  // or not listing it) is held as `templateMissing` (videoDrawerCore.applyPrefill): Go and the
  // price are blocked with TEMPLATE_UNAVAILABLE, never sent as a plain reference video. Each
  // catalog answer that lists it applies it; a prefill naming it asks the catalog again
  // (gen/videoCatalog.js re-reads a failed or template-less answer after a short backoff).
  const live = useRef(true);
  useEffect(() => { live.current = true; return () => { live.current = false; }; }, []);
  const landCatalog = (c) => {
    if (!live.current || !c) return;
    catRef.current = c;
    const want = st.current.templateMissing;
    const t = want ? catalogTemplates(c).find((x) => x.toolId === want) : null;
    if (t) {
      applyTemplateState(st.current, t);
      followQuality();
      syncPlaceholder();
      rerender(); reprice();
      return;
    }
    rerender();
  };
  const askCatalog = () => { fetchVideoCatalog().then(landCatalog); };
  useEffect(() => { askCatalog(); }, []);   // eslint-disable-line react-hooks/exhaustive-deps
  // QUALITY (DESIGN_3.24 3.3): the owner's saved choice (one, kept across engines), else the
  // engine's default (videoDrawerCore.openingQuality). The choice is kept in the account's prefs
  // store under VIDEO_PREFS_KEY -- the store the Generate dock keeps its settings in. A prefill
  // that states quality (the Loom's draft rule, a Remix's recovered mode) holds until the next
  // prefill; the Loom's drawer never reads or writes the saved choice.
  const qSaved = useRef("");
  const qPinned = useRef(false);
  const followQuality = () => {
    if (loomCtx || qPinned.current) return;
    st.current.quality = openingQuality(qSaved.current, st.current.model);
  };
  useEffect(() => {
    if (loomCtx) return undefined;
    const store = accountPrefs();
    let loaded = false;
    const take = () => {
      const snap = store.getSnapshot();
      if (loaded || snap.status !== "ready") return;
      loaded = true;
      qSaved.current = savedQuality(snap.prefs && snap.prefs[VIDEO_PREFS_KEY]);
      const was = st.current.quality;
      followQuality();
      if (st.current.quality !== was) { rerender(); reprice(); }
    };
    const off = store.subscribe(take);
    store.ensureLoaded().then(take, () => {});
    take();
    return off;
  }, []);   // eslint-disable-line react-hooks/exhaustive-deps
  // The owner's own Basic | Professional click (the segment's onClick sets and prices it): kept
  // as the saved choice. Never in the Loom, whose quality is the project's draft rule.
  const saveQuality = (v) => {
    if (loomCtx) return;
    qSaved.current = v;
    const store = accountPrefs();
    const cur = store.getSnapshot().prefs && store.getSnapshot().prefs[VIDEO_PREFS_KEY];
    store.set(VIDEO_PREFS_KEY, { ...(cur && typeof cur === "object" && !Array.isArray(cur) ? cur : {}), quality: v });
  };
  // The length slider (board 1A): the readout follows every tick, but nothing is priced until
  // it has stopped for 400 ms -- then ONE re-quote of the drawer's own payload and the cards.
  const sliding = useRef(false);
  const slideTimer = useRef(0);
  useEffect(() => () => clearTimeout(slideTimer.current), []);

  const [results, setResults] = useState([]);   // concurrent result lines
  // The ↺-from chip (SCOPE_2026-08-17 §2): "prefilled from run #NNNN", the video mirror of the
  // dock's image chip (GenerateDrawer.reuseFrom). {tag, partial} | null -- `partial` is the amber
  // "recipe from the catalog only / camera unknown / …" disclosure (§2.4). Set imperatively by the
  // host's prefillVideoFromRun via node.setReuse; cleared on the user's × click and on submit
  // (a new render's recipe is no longer "from" the old run). Plain React state -- it is not a
  // spend-critical form field, so the st.current/rerender discipline the payload needs is overkill.
  const [reuse, setReuseChip] = useState(null);
  const ceRef = useRef(null);                    // the contenteditable prompt
  const previewRef = useRef(null);
  const audFileRef = useRef(null);
  const costRef = useRef(null);
  // The badge's last verdict, for the price inside "Generate video" (SpendButton).
  const [quote, setQuote] = useState(null);
  // The model cards' answers (priceKey -> the parsed /api/price body, null = the check failed),
  // the one request out, and a repaint as each lands. Aborted when the drawer goes.
  const cardAnswers = useRef(new Map());
  const cardBusy = useRef(false);
  const cardCtrl = useRef(null);
  const [, bumpCards] = useState(0);
  const stopCardPrices = () => { if (cardCtrl.current) { try { cardCtrl.current.abort(); } catch { /* settled */ } } };
  useEffect(() => stopCardPrices, []);   // eslint-disable-line react-hooks/exhaustive-deps
  const rootRef = useRef(null);
  // liveNode retains the root node even AFTER React unmounts it (React nulls rootRef on unmount).
  // A submit that resolves after the drawer unmounts (e.g. the Loom's Mobile-view toggle flipped
  // mid-render) must still dispatch its spend-tracking mg-submit: the host bound that listener
  // with addEventListener directly on the node, and addEventListener listeners fire on a detached
  // node. That dispatch is what persists pendingTaskId so an already-charged render is recoverable
  // on reload -- the vanilla dispatched off its retained element for exactly this reason; nulling
  // on unmount turned a recoverable case into a silent ~210k-credit loss. It matters for the LATER
  // phases too now that tracking outlives the component: mg-result / mg-error / mg-slow /
  // mg-paused all leave through this same retained node.
  const liveNode = useRef(null);
  const setRoot = useCallback((n) => { rootRef.current = n; if (n) liveNode.current = n; }, []);
  // The Loom's host hooks (loomCtx only), set through node.setHost: {beforeSend}.
  const hostRef = useRef(null);

  const chipTimer = useRef(0);
  const previewTimer = useRef(0);
  const dirty = useRef(false);

  // The vanilla was event-based: it dispatched BUBBLING, composed CustomEvents from its own node,
  // and its hosts (the gallery's document-level listeners in App.jsx, the Loom's bindGenDrawer via
  // addEventListener) caught them. Preserved verbatim -- this stays a drop-in: emit() dispatches
  // the same events off the root node, so every existing listener keeps working with no rewrite.
  const emit = useCallback((name, detail) => {
    const n = liveNode.current;   // retained across unmount (see setRoot) so a post-unmount submit still fires
    if (n) n.dispatchEvent(new CustomEvent(name, { bubbles: true, composed: true, detail: detail || {} }));
  }, []);
  // Only this drawer's own PAINT timers are swept on unmount. There is deliberately nothing
  // here about tracking a submitted task any more: the poll that watches a ~210k-credit render
  // is the Jobs engine's (notify/jobs.js), a module singleton outside every React lifecycle,
  // holding no reference to this component. It keeps ticking to a terminal phase whatever this
  // node does -- which is the property this drawer used to try to fake by deferring unmount.
  useEffect(() => () => {
    clearTimeout(chipTimer.current); clearTimeout(previewTimer.current);
  }, []);

  // ---- the primary (image) slot bank ---------------------------------------------------------
  // Thin wrappers over the PURE state layer in videoDrawerCore.js (which the loom node-tests hit
  // directly). The React side owns only the paint (ce placeholder, rerender) + pricing (the price probe).
  const primary = () => primaryBank(st.current);
  const setPrimary = (arr) => setPrimaryBank(st.current, arr);
  const syncPlaceholder = () => { if (ceRef.current) ceRef.current.setAttribute("data-placeholder", MODE_PH[st.current.mode]); };

  const setMode = (m, userDriven) => {
    applyModeState(st.current, m, userDriven);
    syncPlaceholder();
    rerender();
    reprice();
  };
  // A template holds the shot mode (Multi-reference) until it is removed.
  const userSetMode = (m) => { if (st.current.template) return; setMode(m, true); emit("mg-mode-commit", { vmode: m }); };

  // The Model <select>'s own change listener: gate to the model's supported modes/duration. Pure
  // gating (which may switch mode off an unsupported one) + the React paint. prefill()'s own
  // internal gating runs inside applyPrefillState, so it doesn't route through here.
  const applyModelGating = (userDriven) => {
    gateModelState(st.current, userDriven);
    syncPlaceholder();
    rerender();
  };

  // ---- @image/@video/@audio chips in the contenteditable prompt (imperative, verbatim) -------
  const refMap = () => {
    const s = st.current, map = {};
    let n = 0;
    primary().forEach((x) => { if (x && x.media_id) { n++; map["@image" + n] = { thumb: x.thumb, mid: x.media_id, kind: "image" }; } });
    if (s.mode === "r2v") {
      let vn = 0;
      s.vidSlots.forEach((x) => { if (x && x.media_id) { vn++; map["@video" + vn] = { thumb: x.thumb, mid: x.media_id, kind: "video" }; } });
      if (s.audSlot && s.audSlot.media_id) map["@audio1"] = { mid: s.audSlot.media_id, kind: "audio" };
    }
    return map;
  };
  const esc = (s2) => (s2 == null ? "" : String(s2)).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  // The chip DOM algorithm lives in gen/refChips.js (lifted 2026-08-25 -- the QA-caught nesting
  // bug is fixed THERE, once, and unit-testable). These wrappers keep every call site unchanged;
  // the hooks wire chip hover to this component's portaled floating preview.
  const chipHooks = { enter: (mid, el) => showPreview(mid, el), leave: () => hidePreview() };
  const chipify = (final) => refChipify(ceRef.current, refMap(), final, chipHooks);
  const promptText = () => refPromptText(ceRef.current);
  const promptSet = (v) => {
    if (ceRef.current) { ceRef.current.textContent = v || ""; chipify(true); }
    reprice();
    dirty.current = false;
  };
  const emitCommitIfDirty = () => {
    if (!dirty.current) return;
    dirty.current = false;
    emit("mg-prompt-commit", { text: promptText() });
  };
  const onCeInput = useCallback(() => {
    dirty.current = true;
    emit("mg-dirty", {});
    clearTimeout(chipTimer.current);
    chipTimer.current = setTimeout(() => { chipify(false); reprice(); emitCommitIfDirty(); }, 300);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  const onCeBlur = useCallback(() => { chipify(true); emitCommitIfDirty(); },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    []);

  // ---- floating ref preview (imperative, verbatim) -------------------------------------------
  const showPreview = (mid, anchor) => {
    const p = previewRef.current, rootEl = rootRef.current;
    if (rootEl) {
      const entry = (rootEl.getAnimations ? rootEl.getAnimations() : [])
        .filter((a) => a.animationName === "mgdDockIn" && a.playState === "running")[0];
      if (entry) {
        entry.finished.then(() => { if (anchor.isConnected && anchor.matches(":hover")) showPreview(mid, anchor); }).catch(() => {});
        return;
      }
    }
    if (!p || !mid || !/^(?:\d+|local_[0-9a-f]{12})$/.test(mid)) return;
    clearTimeout(previewTimer.current);
    p.innerHTML = '<img src="/thumbs/' + esc(mid) + '.jpg" alt="">';
    p.classList.add("open"); p.setAttribute("aria-hidden", "false");
    const r = anchor.getBoundingClientRect(), w = 300, gap = 12;
    let x = r.right + gap;
    if (x + w > window.innerWidth - 8) x = Math.max(8, r.left - w - gap);
    const y = Math.max(8, Math.min(r.top - 10, window.innerHeight - 380));
    p.style.left = x + "px"; p.style.top = y + "px";
    requestAnimationFrame(() => p.classList.add("in"));
  };
  const hidePreview = () => {
    const p = previewRef.current;
    if (!p) return;
    p.classList.remove("in"); p.setAttribute("aria-hidden", "true");
    clearTimeout(previewTimer.current);
    previewTimer.current = setTimeout(() => p.classList.remove("open"), 180);
  };

  // ---- pick-request + audio upload -----------------------------------------------------------
  const requestPick = (bank, i) => {
    emit("mg-pick-request", {
      slot: i, bank, mode: st.current.mode, kind: (bank === "vid" ? "video" : "image"),
      respond: (media_id, thumb, is_nsfw) => {
        if (!media_id) return;
        const item = refItem({ media_id, thumb, is_nsfw });
        if (bank === "vid") { st.current.vidSlots[i] = item; applyModelGating(false); }
        else { const arr = primary(); arr[i] = item; setPrimary(arr); }
        rerender(); reprice();
      },
    });
  };
  const uploadAudio = (file) => {
    if (file.size > 15 * 1024 * 1024) { renderError("Audio file too large — PixAI allows up to 15MB."); return; }
    st.current.audSlot = { uploading: file.name };
    rerender();
    const fd = new FormData(); fd.append("file", file);
    apiUpload("/api/upload", fd)
      .then((d) => {
        if (d.error || !d.media_id) { renderError(d.error || "audio upload failed"); st.current.audSlot = null; rerender(); return; }
        st.current.audSlot = { media_id: String(d.media_id), filename: file.name };
        rerender(); reprice();
      });
  };

  // ---- the ENGINE chip pick (§45 drift) ----------------------------------------------------
  // The inline chip grid replaced the retired model/LoRA flyout, but the PICK transition is
  // unchanged from what the flyout's onClick ran: set the model, gate it (applyModelGating
  // adjusts the shot mode to a supported one and clamps duration to the engine's cap), then
  // re-price. userDriven=true so a dropped shot mode explains itself (DC pickVideoModel note).
  // mg-model-commit tells the host the shot's engine (issue #90) with the duration AS GATED
  // (clamped + snapped). No mode rides it: the host works the shot's mode out from its OWN card
  // (gatedShot), since this drawer's mode may be one a prefill gated silently.
  // A template holds the engine: the other cards read "set by template" and cannot be chosen.
  const pickVideoModel = (v) => {
    if (st.current.template && v !== st.current.template.engine) return;
    st.current.model = v; followQuality(); applyModelGating(true); reprice(); emit("mg-model-commit", { model: v, duration: st.current.duration });
  };
  // THE LENGTH SLIDER (3.24, board 1A; DESIGN_3.24 4). Every whole second in the engine's range
  // (durationRange; a V4.2 total counts the reference video seconds). A tick moves the length and
  // its readout at once; the quote -- the drawer's own badge and the cards -- is asked ONCE, 400 ms
  // after the slider stops, never per tick. Go stays shut meanwhile: the probe's identity gate
  // sees a payload it has not priced. mg-duration-commit leaves with that one quote.
  const SLIDE_SETTLE_MS = 400;
  const slideTo = (v) => {
    const c = st.current;
    const d = clampDuration(c.model, v, inputSeconds(c));
    if (d === c.duration) return;
    c.duration = d;
    sliding.current = true;
    rerender();
    clearTimeout(slideTimer.current);
    slideTimer.current = setTimeout(() => {
      sliding.current = false;
      // FORCED: a slide that ends on the length already priced still asks once (the badge was
      // stale while it moved), and a slide that ends elsewhere asks anyway.
      reprice({ force: true });
      emit("mg-duration-commit", { duration: st.current.duration });
      rerender();
    }, SLIDE_SETTLE_MS);
  };
  // Arrows move a second (the range input's own); Page Up / Page Down move five.
  const onSlideKey = (e) => {
    if (e.key !== "PageUp" && e.key !== "PageDown") return;
    e.preventDefault();
    slideTo(st.current.duration + (e.key === "PageUp" ? 5 : -5));
  };
  // THE TEMPLATES SHELF (3.24, board 2A; DESIGN_3.24 5.2). Picking a card applies it (the
  // engine and shot mode locked, the slider at its own length, "Your picture" and PixAI's own
  // clip and prompt shown); picking it again, or Remove, puts the drawer back as it was.
  // mg-template-commit tells a host (the Loom: a shot holds its template, DESIGN_3.24 5.5) the
  // recipe on the shot, or null -- from a user action only, like every *-commit.
  const pickTemplate = (t) => {
    const audioWas = { gen: st.current.audioGen, lang: st.current.audioLanguage };
    applyTemplateState(st.current, t);
    followQuality();
    syncPlaceholder();
    rerender(); reprice();
    const on = st.current.template;
    emit("mg-template-commit", { recipe: on ? { recipe_id: String(on.recipeId), tool_id: String(on.toolId), name: String(on.name || ""), model: on.engine } : null,
      model: st.current.model, duration: st.current.duration });
    // The recipe's audio start (C5 `defaults`), or Remove putting the owner's back, is a change
    // the host's shot must hold too, or its echo prefill would undo it.
    if (st.current.audioGen !== audioWas.gen || st.current.audioLanguage !== audioWas.lang) {
      emit("mg-audio-commit", { audioGen: st.current.audioGen, audioLanguage: st.current.audioLanguage });
    }
  };
  const removeTemplate = () => { if (st.current.template) pickTemplate(st.current.template); };
  // A shot's template the drawer cannot apply: Remove takes it off the shot (the host hears
  // recipe null), so the shot can be sent as the plain reference video it then is.
  const dropMissingTemplate = () => {
    if (!st.current.templateMissing) return;
    st.current.templateMissing = "";
    rerender(); reprice();
    emit("mg-template-commit", { recipe: null, model: st.current.model, duration: st.current.duration });
  };
  // Left / Right move between the shelf's cards, scrolling the shelf only (never the page).
  const onShelfKey = (e) => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    const shelf = e.currentTarget;
    const btns = Array.from(shelf.querySelectorAll(".mgd-tpl"));
    const i = btns.indexOf(document.activeElement);
    const next = btns[Math.min(btns.length - 1, Math.max(0, (i < 0 ? 0 : i + (e.key === "ArrowRight" ? 1 : -1))))];
    if (!next) return;
    e.preventDefault();
    next.focus({ preventScroll: true });
    const l = next.offsetLeft - shelf.offsetLeft, r = l + next.offsetWidth;
    if (l < shelf.scrollLeft) shelf.scrollLeft = l;
    else if (r > shelf.scrollLeft + shelf.clientWidth) shelf.scrollLeft = r - shelf.clientWidth;
  };
  // "Use these settings for every shot" (loomCtx only, issue #90 J): the five settings as the
  // form holds them, handed to the host, which asks first and writes them to the board's shots.
  // Mode and duration are not among them. Nothing here prices, sends or changes the form.
  const requestApplyAll = () => {
    const c = st.current;
    emit("mg-apply-all-request", { model: c.model, isPrivate: c.channel === "enhanced",
      audioGen: !!c.audioGen, audioLanguage: c.audioLanguage, videoHelper: !!c.videoHelper });
  };
  // The aspect ratio pick (Tsubaki, Multi-Reference). HELD across a mode or engine switch like
  // the other held fields; ratioForPayload sends it only where it applies. Re-prices, because
  // it rides the priced referenceVideo block.
  const pickRatio = (r) => {
    if (st.current.ratio === r || VIDEO_RATIOS.indexOf(r) < 0) return;
    st.current.ratio = r;
    rerender();
    reprice();
  };

  // ---- payload + live cost -------------------------------------------------------------------
  // payload/hasAnyRef/flfMissingStart are the PURE spend-gate predicates (videoDrawerCore.js); the
  // prompt text is the one DOM-sourced field, read from the contenteditable and passed in.
  const payload = () => buildPayload(st.current, promptText());
  const flfMissingStart = () => flfMissingStartOf(st.current);

  /* THE PRICE PROBE. Everything this drawer used to own by hand -- the 250ms debounce, the
     synchronous badge blank, the stale-answer sequence guard, the 25s abort, the settled-verdict
     identity and its short-circuit -- now lives in the shared module (gen/priceProbeCore.js +
     gen/usePriceProbe.js), where the other five cost lines ride the same gate. The long WHY
     comments this block carried moved with the mechanism; what stays here is what is genuinely
     this drawer's: which payload to price, and what "nothing to price" means for a video.

     build() is the whole host half now. The two idle cases are VERDICTS, not gaps -- "nothing to
     price" keeps Go live so doGenerate's own "Pick a source image first" error stays reachable,
     and doGenerate refuses both before any spend. */
  const build = useCallback(() => {
    const p = payload();
    // Mode-dependent idle label is delivered through clear()'s one-shot hint override (the badge
    // has no setHint -- the idle state shows note||hint, and clear(h) sets that h).
    // A shot whose template this drawer cannot apply prices nothing (Go is blocked too).
    if (templateBlocked(st.current)) return { payload: p, idle: TEMPLATE_UNAVAILABLE + "." };
    if (!hasAnyRef(p)) {
      return { payload: p, idle: st.current.template ? "Add your picture to see the cost."
        : (st.current.mode === "r2v")
        ? "Pick at least one reference to see the cost."
        : "Pick a source image to see the cost." };
    }
    if (flfMissingStart()) {
      return { payload: p, idle: "Pick a Start Frame — the End Frame alone can’t drive First & Last." };
    }
    return { payload: p };
    // Every input it reads is a ref (st.current, the contenteditable), so the first closure
    // stays correct for the life of the drawer -- no dep list can track a ref mutation anyway.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  const probe = usePriceProbe({ build, costRef });
  const reprice = probe.refresh;

  // ---- submit -> poll -> result (concurrent; each submission its own line + poll loop) --------
  // In the Loom a line belongs to a shot (linesShown, videoDrawerCore.js): the one it names
  // (`line.shot`, a render's captured target), else the shot the drawer is bound to right now.
  const boundShot = () => ((loomCtx && st.current.loomTarget && st.current.loomTarget.card_id) || "");
  const pushLine = (line) => {
    const id = ++lineSeq;
    const shot = loomCtx ? (line.shot != null ? String(line.shot) : boundShot()) : undefined;
    setResults((rs) => rs.concat([{ id, ...line, ...(loomCtx ? { shot } : {}) }]));
    return id;
  };
  const updateLine = (id, patch) => setResults((rs) => rs.map((l) => (l.id === id ? { ...l, ...patch } : l)));

  /* Elapsed, in the drawer's own words: "18m", then "1.4h". Used by the tier lines and by the
     6h paused line, which quotes the shared ceiling rather than a second copy of the number. */
  const elapsedLabel = (ms) => (ms < 3600000 ? (Math.round(ms / 60000) + "m") : ((Math.round(ms / 360000) / 10) + "h"));

  const doGenerate = async () => {
    const s = st.current, p = payload();
    if (templateBlocked(s)) {
      pushLine({ kind: "error", text: TEMPLATE_UNAVAILABLE + "." });
      return;
    }
    if (!hasAnyRef(p)) {
      pushLine({ kind: "error", text: (s.template ? "Add your picture first." : s.mode === "r2v" ? "Pick at least one reference first." : "Pick a source image first.") });
      return;
    }
    if (flfMissingStart()) {
      pushLine({ kind: "error", text: "Pick a Start Frame first — the End Frame alone can’t drive First & Last." });
      return;
    }
    // PAYLOAD IDENTITY gate (the button is already disabled on it via canGo; this is the click
    // that slips through a stale render). The quote on the badge must have been priced off THIS
    // payload -- a settled FREE for 5s must never carry a 15s submit, and a quality/camera change
    // must not ride a price it never saw. Never a silent drop: say so and re-price.
    if (!probe.canSubmit) {
      // kind:"error", not "status": this is a REFUSAL (submit blocked), and the dock renders
      // only error lines -- as "status" it was silently dropped there (#27).
      pushLine({ kind: "error", text: "Re-checking the cost… try again when the badge settles." });
      // Only kick a NEW re-price when nothing is already in flight for this payload. Calling
      // reprice() unconditionally here bumped the sequence (discarding a quote about to settle)
      // and restarted the debounce, so fast repeated clicks could keep the badge from ever
      // settling (review: refusal-path starvation). If a check is pending, just refuse and let
      // it land. A check is "in flight" when the debounce timer is pending or a fetch is out
      // (unsettled with no key). In both cases the answer for THIS payload is already
      // coming -- don't discard it. Otherwise (settled-but-stale key) re-price.
      const pr = probe.verdict || {};
      const checkInFlight = !!pr.pendingTimer || (!pr.settled && pr.pricedKey == null);
      if (!checkInFlight) reprice();
      return;
    }
    /* THE LOOM'S RENDER (loomCtx only; Session P, BUILD-w5-p §3.3, review F7/F13). The render
       belongs to the shot the host named when Go was clicked -- the target is CAPTURED HERE,
       before any await, so selecting another shot while this one is being sent cannot move
       it. Without a target there is nothing to lock, so nothing is sent. The submit id makes
       the send one the server's journal can recognise if it is ever asked about again. */
    const target = loomCtx ? st.current.loomTarget : null;
    if (loomCtx && !(target && target.board_id && target.card_id)) {
      pushLine({ kind: "error", text: "This render isn't tied to a shot, so nothing was sent." });
      return;
    }
    const submitId = loomCtx ? newSubmitId() : null;
    const loomIds = loomCtx ? { submit_id: submitId, card_id: target.card_id, board_id: target.board_id } : null;
    // The settled verdict Go was allowed on (canSubmit above): was THIS payload quoted free?
    // In the Loom the host's own ask (below) re-prices this payload and says so instead.
    const quoted = probe.response || null;
    let expectFree = !!(quoted && quoted.free);
    // The render's line is its shot's (the target captured above), whatever is bound later.
    const id = pushLine({ kind: "status", moon: true, text: "Submitting…", ...(loomCtx ? { shot: target.card_id } : {}) });
    setReuseChip(null);   // a new submission goes out -- the recipe is no longer "from" the old run
    st.current.rendering = true;
    rerender();
    const unlock = () => { st.current.rendering = false; rerender(); };
    if (loomCtx) {
      // The host's beforeSend runs the Loom's latch, ASKS before any credit spend (the same
      // fail-closed confirm as the Loom's own Render -- priced off this exact payload), and
      // saves the shot's lock BEFORE anything is sent; a refusal (or no host at all) ends the
      // click here with its message, unsent. A "no" to the ask sends nothing and leaves no line.
      const host = hostRef.current;
      let verdict = null;
      try {
        verdict = (host && host.beforeSend) ? await host.beforeSend({ ...loomIds, payload: p,
          quote: quoted ? { cost: quoted.cost == null ? null : quoted.cost, free: !!quoted.free } : null }) : null;
      } catch (e) { verdict = null; }
      if (!verdict || verdict.refused || !verdict.ok) {
        if (verdict && verdict.cancelled) setResults((rs) => rs.filter((l) => l.id !== id));
        else updateLine(id, { kind: "error", moon: false,
          text: (verdict && verdict.refused) || "The storyboard didn't take this render, so nothing was sent." });
        unlock();
        return;
      }
      // What the owner said yes to is what is sent: expect_free exactly when the host's quote
      // was free (the server then refuses rather than charge if the card is gone by then).
      if (typeof verdict.expectFree === "boolean") expectFree = verdict.expectFree;
    }
    // Every Loom event of this render names it: its submit id, its shot, its board (and its task
    // once known). The gallery's own Video tab emits exactly what it always did.
    const tag = (detail, withTask) => (loomIds ? { ...detail, ...loomIds, ...(withTask ? { task_id: taskId } : {}) } : detail);
    // What is POSTed: the gallery's own Video tab sends the form's payload, byte for byte; the
    // Loom adds its keys (a draft has no shot, so no loom_target), which the server pops before
    // anything is priced or sent.
    const sent = loomIds ? { ...p, submit_id: submitId,
      // A draft has no shot yet, so it names its board alone: the board's send record counts it.
      ...(target.draft ? { loom_board: target.board_id } : { loom_target: { board_id: target.board_id, card_id: target.card_id } }),
      ...(expectFree ? { expect_free: true } : {}) }
      // The gallery's own Video tab is held to the same rule (2026-11-18): a send its badge
      // quoted FREE says so, and the server refuses rather than charge if the card is gone.
      : (expectFree ? { ...p, expect_free: true } : p);
    let answer = null;       // loomCtx: what the POST itself answered, for the host's classification

    const startedAt = Date.now();
    let taskId = null;
    let tier = "normal";     // the tracker's last reported tier; "running" lines paint from it
    let lastErr = "";        // whatever the road last said went wrong, for the mg-error detail
    const short = () => String(taskId || "").slice(-6);

    /* The EMIT ADAPTER: submitTask paints through {text, kind, media?} patches, this drawer
       paints result LINES -- so pushLine/updateLine become the adapter. "err" is a red line and
       is remembered (a submit-time rejection never reaches onPhase, so this is where the host's
       mg-error detail comes from); "ok" is a plain line, which is the terminal wording only on
       the no-tracker page (window.Jobs absent) -- on every real page onPhase repaints it as the
       thumbnail result line a line later. */
    const emitLine = (patch) => {
      if (patch.kind === "err") { lastErr = patch.text; updateLine(id, { kind: "error", text: patch.text, moon: false }); return; }
      if (patch.kind === "ok") { updateLine(id, { kind: "plain", text: patch.text, moon: false }); return; }
      updateLine(id, { kind: "status", moon: true, text: patch.text });
    };

    /* The tier lines the drawer used to compute from its own thresholds. The TABLE is gone from
       here (notify/pollCadence.js owns it, and the tracker reports which tier it is in) but the
       WORDING is still the drawer's, and so is the rule behind it: elapsed time alone never ends
       a render in failure -- a slower tier only escalates the message. Only a real
       phase==='failed' renders an error, and the 6h ceiling renders a grey PAUSED line, not a
       red one, because the task may well still be running. */
    const tierLine = (t, elapsed) => (t === "stale"
      ? { kind: "status", moon: true, amber: true, text: "Still going after " + elapsedLabel(elapsed) + " — unusual. Check pixai.art, or keep waiting (task " + short() + ")" }
      : { kind: "status", moon: true, amber: true, text: "Taking longer than expected (" + elapsedLabel(elapsed) + ", task " + short() + ")" });

    /* The host half: the drawer's DOM events, dispatched off the RETAINED node (see liveNode),
       so a phase landing after the drawer unmounts still reaches the Loom's listeners. */
    const onPhase = (phase, d) => {
      const elapsed = Date.now() - startedAt;
      if (phase === "done") {
        updateLine(id, { kind: "result", mediaIds: d.media_ids || [], cost: d.paid_credit });
        emit("mg-result", tag({ media_ids: d.media_ids || [], is_video: !!d.is_video, duration: d.duration, paid_credit: d.paid_credit }, true));
      } else if (phase === "failed") {
        // The drawer's own friendlyGenErr, not the road's: this string is what the Loom prints on
        // the shot card, and it is pinned in parity with loom-mutations.js's copy so a PixAI
        // content-filter refusal reads identically on both surfaces (mg-generate-drawer-parity).
        const msg = friendlyGenErr(d.error || ("task " + (d.status || "failed")));
        updateLine(id, { kind: "error", text: msg, moon: false });
        emit("mg-error", tag({ error: msg }, true));
      } else if (phase === "stalled") {
        updateLine(id, {
          kind: "plain",
          text: "Paused auto-checking after " + elapsedLabel(CEILING_MS) + " with no result — check pixai.art, or reopen this shot to check again (task " + short() + ")",
        });
        emit("mg-paused", tag({ task_id: taskId }));
      } else if (phase === "slow" || phase === "stale") {
        tier = phase;
        updateLine(id, tierLine(phase, elapsed));
        emit("mg-slow", tag({ tier: phase, elapsed, task_id: taskId }));
      } else {   // running -- every poll; the tier decides whether it is amber
        updateLine(id, tier === "normal"
          ? { kind: "status", moon: true, amber: false, text: "Rendering under the eclipse… (task " + short() + ")" }
          : tierLine(tier, elapsed));
      }
    };

    const tid = await submitTask("/api/loom/generate", sent, { label: "Rendered", emit: emitLine, onPhase,
      ...(loomIds ? { onAnswer: (a) => { answer = a; } } : {}) });
    unlock();   // the server answered (accepted or rejected) -- free the button for the NEXT submission
    // A submit-time failure (server rejection, no task_id, or no answer at all) must emit
    // mg-error, exactly as the vanilla's _renderErrorInto did -- otherwise the Loom's
    // onVideoError never runs and a rejected shot shows no error badge on the board when the
    // Video tab is collapsed. The road returns null for every one of those cases and has
    // already painted the line; this is the host half of the same event. (No credits are spent
    // on a failed submit, so this is a status regression, not a spend one.) In the Loom it also
    // says whether the road got NO answer (unclear: the render may exist, so the Loom keeps the
    // shot locked and asks the server's journal) and hands over the answer it did get.
    if (!tid) { emit("mg-error", tag({ error: lastErr || "submit failed", ...(loomIds ? answerFlags(answer) : {}) })); return; }
    taskId = tid;
    emit("mg-submit", tag({ task_id: tid, payload: p }));
    // The submit just DEBITED tickets, so the settled verdict is stale even though the
    // payload is byte-identical -- identity-by-payload cannot see a balance change caused
    // by the drawer's own submit. Without this, a second click on the unchanged form passed
    // canSubmit on the same key and submitted under a FREE badge for a clip the server now
    // found SHORT and charged in full (review: post-submit stale FREE, the exact #15 shape).
    // FORCED: the payload is byte-identical to the settled key, so an unforced re-price
    // would short-circuit as "nothing changed" -- but the balance did.
    reprice({ force: true });
  };

  const renderError = (msg) => { pushLine({ kind: "error", text: msg }); emit("mg-error", { error: msg }); };

  // ---- public host API (the imperative handle) -----------------------------------------------
  // setRefs/prefill delegate their whole spend-critical state transition to the pure layer, then
  // do the React-only parts: sync the ce placeholder to the (possibly mode-switched) drawer, set
  // the prompt (a contenteditable side effect the pure layer returns rather than does), repaint,
  // reprice.
  const setRefs = (refs) => {
    applySetRefsState(st.current, refs);
    syncPlaceholder();
    rerender(); reprice();
  };
  const prefill = (o) => {
    // A prefill that names a template ({tool_id} or {toolId}, as a Loom shot records it) applies
    // the catalog's own copy. One the catalog does not list (or has not loaded) is NEVER dropped:
    // it is held as missing, which blocks Go and the price, and the catalog is asked again.
    let missing = "";
    if (o && o.template !== undefined) {
      const want = o.template && String(o.template.toolId || o.template.tool_id || "");
      const t = want ? catalogTemplates(catRef.current).find((x) => x.toolId === want) : null;
      missing = want && !t ? want : "";
      o = { ...o, template: t || null, ...(missing ? { template_missing: missing } : {}) };
    }
    const r = applyPrefillState(st.current, o);
    qPinned.current = !!(o && o.quality != null);
    followQuality();
    syncPlaceholder();
    if (r.setPrompt != null) promptSet(r.setPrompt);
    rerender(); reprice();
    if (missing) askCatalog();
  };
  const flushPromptEdit = () => {
    clearTimeout(chipTimer.current);
    chipify(true);
    if (!dirty.current) return null;
    dirty.current = false;
    return promptText();
  };
  const setBusy = (isBusy) => {
    if (st.current.rendering) return;
    st.current.hostBusy = !!isBusy;
    rerender();
  };
  // Dock ★ Snippets -> this prompt: append a snippet after the existing text (the dock's own
  // comma rule for its image prompt), through promptSet so @image chips re-chipify and the
  // usual (short-circuiting) re-price runs. Prompt text never prices, so no verdict moves.
  const insertText = (t) => {
    const cur = promptText();
    promptSet((cur ? cur.replace(/,\s*$/, "") + ", " : "") + String(t || ""));
  };
  // The video ↺-from chip's setter, exposed to the dock's prefillVideoFromRun. Null clears it.
  const setReuse = (info) => setReuseChip(info || null);
  // The Loom's target (board + shot) for the next Go click; null = none. Stored -- the click
  // captures it (doGenerate) -- and, when the SHOT changes, repainted: the result lines drawn
  // are the bound shot's own (linesShown). Never submits.
  const setLoomTarget = (t) => {
    const was = boundShot();
    st.current.loomTarget = (t && t.board_id && t.card_id)
      ? { board_id: String(t.board_id), card_id: String(t.card_id), draft: !!t.draft } : null;
    if (boundShot() !== was) rerender();
  };
  // The Loom's host hooks: {beforeSend}. Stored only. Never submits.
  const setHost = (h) => { hostRef.current = h || null; };

  // The vanilla was a CUSTOM ELEMENT: hosts held the DOM node itself and called node.prefill(),
  // node.setRefs(), read node.mode, and node.addEventListener('mg-*'). To stay a drop-in, the ref
  // resolves to the ROOT DOM NODE with the public methods hung directly on it (and a `mode`
  // getter) -- so bindGenDrawer's el.addEventListener + el.prefill, and every createElement call
  // site, keep working against a real node instead of a plain handle object. The methods close
  // over refs + stable setters only (never render-scoped state), so first-mount capture is safe.
  useImperativeHandle(ref, () => {
    const node = rootRef.current;
    if (node && !node._mgWired) {
      node._mgWired = true;
      node.prefill = prefill;
      node.setRefs = setRefs;
      node.flushPromptEdit = flushPromptEdit;
      node.setBusy = setBusy;
      node.payload = payload;
      node.insertText = insertText;
      node.promptText = promptText;
      node.setReuse = setReuse;
      // The Loom's two host hooks (Session P): which shot a Go click is for, and the beforeSend
      // that locks that shot before anything is sent. Neither submits anything.
      node.setLoomTarget = setLoomTarget;
      node.setHost = setHost;
      Object.defineProperty(node, "mode", { configurable: true, get: () => st.current.mode });
    }
    return node;
  }, []);

  // ---- render --------------------------------------------------------------------------------
  const s = st.current;
  const allowedModes = MODEL_VMODES[s.model] || ["i2v", "flf", "r2v"];
  const chosenModel = MODELS.find((m) => m.value === s.model);
  const isR2v = s.mode === "r2v";
  // Go is DISABLED (not awaited) until the probe's settled verdict is for the payload this form
  // would submit right now -- an await here would add PixAI RTTs after the click and land after
  // the rendering latch, a double-submit window.
  const canGo = !s.hostBusy && !s.rendering && probe.canSubmit && !templateBlocked(s);
  // v4.0 full is ~2.5x Lite (14k/s -> 210k for a 15s clip). The badge shows `warn` only in the
  // `paid` state -- which is only ever reached by a price settled for THIS model -- so deriving
  // it from the form is exactly as truthful as writing it at fire time was, with no second state
  // to keep in step. The red (not amber) colour is re-asserted by gen-drawer.css's own override.
  const warn = s.model === "v4.0" ? "V4.0 full — ~2.5× Lite" : "";
  // The audio switch is always the owner's (a template only sets where it starts).
  const audioOn = audioOffered(s);
  // The slider's range on the engine in use (a V4.2 total counts the reference video seconds).
  const lenRange = durationRange(s.model, inputSeconds(s));
  const lenId = "mgd-len-" + (loomCtx ? "loom" : inDock ? "dock" : "inline");
  // The shelf's templates: the catalog's usable ones (an unknown slot or engine hides one).
  const templates = catalogTemplates(catRef.current);

  // ---- the model cards' prices (look pick round 2, topic 4 C) ---------------------------------
  // Each card prices THIS drawer's payload with only the engine and the length changed
  // (videoModelCardsCore.cardPayload), through the one price transport, ONE request at a time
  // and each answer once per payload (keyed by priceKey, so a prompt keystroke asks nothing).
  // Only while the cards are on screen: in the dock, while its settings are open. Nothing here
  // touches the drawer's own probe or its Go gate -- these answers price nothing that is sent.
  const cardsOn = !inDock || dock.expanded !== false;
  let cardPrompt = "";
  try { cardPrompt = promptText(); } catch { cardPrompt = ""; }
  // The drawer's OWN payload is the probe's to price (the Go gate's quote): its card cell reads
  // that answer rather than asking PixAI the same question twice.
  const ownKey = priceKey(payload());
  const probeAnswer = (k) => (probe.verdict && probe.verdict.settled && probe.verdict.pricedKey === k
    && probe.response ? probe.response : undefined);
  const cards = modelCards(s, { prompt: cardPrompt, order: catalogOrder(catRef.current),
    price: (k) => (k === ownKey ? probeAnswer(k)
      : cardAnswers.current.has(k) ? cardAnswers.current.get(k) : undefined) });
  useEffect(() => {
    if (!cardsOn || cardBusy.current || sliding.current) return;   // the slider asks once it stops
    const next = pendingPrices(cards, s.duration, (k) => k === ownKey || cardAnswers.current.has(k))[0];
    if (!next) return;
    cardBusy.current = true;
    const c = (typeof AbortController !== "undefined") ? new AbortController() : null;
    cardCtrl.current = c;
    requestPrice(next.payload, { signal: c ? c.signal : undefined }).then(({ response, failed }) => {
      cardBusy.current = false;
      if (cardCtrl.current === c) cardCtrl.current = null;
      if (c && c.signal.aborted) return;
      if (cardAnswers.current.size > 400) cardAnswers.current.clear();
      cardAnswers.current.set(next.key, failed ? null : response);
      bumpCards((n) => n + 1);
    });
  });

  // ---- the picker's box: two card rows tall, scrolling inside itself (layout A) ---------------
  // The list box is held to the first two card rows (their headings included), measured off the
  // real layout so a longer price line or a narrower column still shows two rows; CSS applies the
  // cap (--mgd-mc-max) only where the picker sits beside Shot mode. The card in use scrolls into
  // view the first time the box has a size (on open, or when the dock's settings expand).
  const mcardsRef = useRef(null);
  const mcScrolled = useRef(false);
  const fitCards = () => {
    const box = mcardsRef.current;
    if (!box || !box.clientHeight) return;
    const top = box.getBoundingClientRect().top - box.scrollTop;
    let rowBottom = 0;
    const rows = [];
    box.querySelectorAll(".mgd-mcard").forEach((c) => {
      const b = c.getBoundingClientRect();
      const y = Math.round(b.top - top);
      let row = rows.find((q) => Math.abs(q.y - y) < 3);
      if (!row) { row = { y, bottom: 0 }; rows.push(row); }
      row.bottom = Math.max(row.bottom, b.bottom - top);
    });
    rows.sort((a, b) => a.y - b.y);
    if (rows.length) rowBottom = rows[Math.min(1, rows.length - 1)].bottom;
    const px = Math.ceil(rowBottom + 6) + "px";
    if (box.style.getPropertyValue("--mgd-mc-max") !== px) box.style.setProperty("--mgd-mc-max", px);
    // Scroll the in-use card itself into view, inside the box only (never scrollIntoView, which
    // would move the page). Once, and only when the box has a real size and the cards a real width.
    if (!mcScrolled.current && box.clientWidth > 0 && rows.length) {
      const cur = box.querySelector(".mgd-mcard.cur");
      mcScrolled.current = true;
      if (cur) {
        const bt = box.getBoundingClientRect().top;
        const cb = cur.getBoundingClientRect();
        const offTop = cb.top - bt + box.scrollTop;
        if (offTop < box.scrollTop || offTop + cb.height > box.scrollTop + box.clientHeight) {
          box.scrollTop = Math.max(0, offTop - 4);
        }
      }
    }
  };
  // Re-measure when the slab, the box or any family inside it changes size (a font load or a price
  // line reflowing the cards leaves a stale cap otherwise). The write is deferred a frame so the
  // observer never loops, and fitCards skips an unchanged value. Rebuilt only when the card set changes.
  const cardCount = cards.length;
  useEffect(() => {
    fitCards();
    const box = mcardsRef.current;
    if (!box || typeof ResizeObserver === "undefined") return undefined;
    let raf = 0;
    const ro = new ResizeObserver(() => {
      if (raf) return;
      raf = requestAnimationFrame(() => { raf = 0; fitCards(); });
    });
    ro.observe(box.parentNode);
    ro.observe(box);
    box.querySelectorAll(".mgd-fam").forEach((f) => ro.observe(f));
    return () => { ro.disconnect(); if (raf) cancelAnimationFrame(raf); };
  }, [cardCount]); // eslint-disable-line react-hooks/exhaustive-deps
  // ---- SHOT MODE + the ref/frame banks (DC 1346-1376, getters 2842-2895) ----------------
  // ALL three segments always render; one the engine lacks is dimmed (opacity .35, not-allowed,
  // title '<label> needs the V4.0 pair'), never removed -- the DC's shotModes.
  // A template holds Multi-Reference: the other two read "set by the template" until Remove.
  const tpl = s.template || null;
  const shotModes = ["i2v", "flf", "r2v"].map((v) => {
    const ok = allowedModes.indexOf(v) >= 0 && (!tpl || v === "r2v");
    return { v, ok, label: SHOT_LABEL[v], title: ok ? SHOT_LABEL[v] : tpl ? SHOT_LABEL[v] + " — set by the template" : SHOT_LABEL[v] + " needs the V4.0 pair" };
  });

  // Removing a pick is the click on the filled slot itself (DC slot.onClick filters it out; no
  // separate × control). Splices the r2v banks (re-seeding the [null] the state layer keeps),
  // nulls an i2v/flf frame in place. Every removal re-prices -- the pick was a priced input.
  const removeSlot = (bank, i) => {
    const cur = st.current;
    if (bank === "vid") { cur.vidSlots.splice(i, 1); if (!cur.vidSlots.length) cur.vidSlots = [null]; }
    else if (cur.mode === "r2v") { let arr = cur.imgSlots; arr.splice(i, 1); if (!arr.length) arr = [null]; cur.imgSlots = arr; }
    else cur.slots[i] = null;
    rerender(); reprice();
  };
  // One reference / frame slot: DC slotBox (54px, radius 9, dashed while empty, solid once
  // filled), the empty caption, and the '@imageN' / '@videoN' badge Multi-Reference alone carries.
  // `off` = the engine does not take this kind of reference (a Tsubaki engine's video bank):
  // dimmed and not-allowed like a dimmed shot mode / duration stop, the empty slot ignores the
  // click, and a HELD pick can still be clicked away (it is never removed for the user).
  const slotBox = ({ key, item, bank, index, caption, badge, title, off }) => (
    <div key={key} className={"mgd-slot" + (item ? " filled" : "") + (off ? " off" : "")} title={title}
      aria-disabled={off || undefined}
      data-nsfw={item && item.is_nsfw ? "1" : undefined}
      onClick={() => (item ? removeSlot(bank, index) : (off ? null : requestPick(bank, index)))}>
      {item ? <img src={item.thumb} alt="" /> : <div className="mgd-slotcap">{caption}</div>}
      {item && badge ? <div className="mgd-slot-tag">{badge}</div> : null}
    </div>
  );
  // The banks the current shot mode shows (DC videoBanks): Multi-Reference = Image references
  // (up to 6) + Video references (up to 3), each the filled picks plus ONE trailing empty slot
  // while under the cap; otherwise Start frame (+ End frame, optional, on First & Last).
  const banks = [];
  if (tpl) {
    // A template's own slots (board 2A; DESIGN_3.24 5.3): the picture the owner adds is a slot
    // box; PixAI's clip (and any picture it supplies) is shown, fixed, with no remove. The
    // prompt is the composer's (read-only below); the length is the slider.
    const roles = templateSlots(tpl);
    const pics = Math.max(1, templatePictureCount(tpl));
    for (let i = 0; i < pics; i++) {
      const item = s.imgSlots[i] && s.imgSlots[i].media_id ? s.imgSlots[i] : null;
      banks.push({ label: "Your picture" + (pics > 1 ? " " + (i + 1) : ""), note: "face and body clearly visible",
        slots: [slotBox({ key: "tp" + i, item, bank: "primary", index: i, caption: "+ image",
          title: item ? "Your picture (click to remove)" : "Pick from your gallery" })] });
    }
    roles.forEach((x, i) => {
      if (x.role !== "clip" && x.role !== "pixai-picture") return;
      const clip = x.role === "clip";
      banks.push({ label: clip ? "PixAI's clip" : "PixAI's picture", note: "part of the template",
        slots: [<div key={"tf" + i} className="mgd-slot fixed" title={(clip ? "PixAI's clip" : "PixAI's picture") + " — part of the template, sent as the template sets it"}>
          <div className="mgd-slotcap">{clip ? (x.duration != null ? Math.round(x.duration) + " s" : "clip") : "PixAI"}</div>
        </div>] });
    });
  } else if (isR2v) {
    const iv = bankView(s.imgSlots, 6);
    const imgs = iv.filled.map(({ item, index }, n) => slotBox({ key: "img" + index, item, bank: "primary", index,
      badge: "@image" + (n + 1), title: "Image reference " + (n + 1) }));
    if (iv.nextIndex >= 0) imgs.push(slotBox({ key: "img+", item: null, bank: "primary", index: iv.nextIndex, caption: "+ image", title: "Pick from your gallery" }));
    banks.push({ label: MODE_LBL.r2v, note: "up to 6", slots: imgs });
    // The video cap is the ENGINE's (videoDrawerCore.refCap: 3 here, 0 on a Tsubaki engine).
    // At 0 the bank still shows every held pick -- dimmed, not sent (buildPayload leaves them
    // out) -- plus a dimmed '+ video' reading "not on this engine"; nothing is deleted.
    const vCap = refCap(s.model, "videos");
    const vv = bankView(s.vidSlots, vCap > 0 ? vCap : 3);
    const vids = vv.filled.map(({ item, index }, n) => slotBox({ key: "vid" + index, item, bank: "vid", index,
      badge: "@video" + (n + 1), off: vCap === 0,
      title: vCap === 0 ? "Video reference " + (n + 1) + " — held, not sent: not on this engine (click to remove)"
        : "Video reference " + (n + 1) }));
    if (vCap === 0) vids.push(slotBox({ key: "vid+", item: null, bank: "vid", index: -1, caption: "+ video", title: "not on this engine", off: true }));
    else if (vv.nextIndex >= 0) vids.push(slotBox({ key: "vid+", item: null, bank: "vid", index: vv.nextIndex, caption: "+ video", title: "Pick from your gallery" }));
    banks.push({ label: "Video references", note: vCap === 0 ? "not on this engine" : "up to " + vCap, slots: vids });
  } else {
    banks.push({ label: MODE_LBL[s.mode], note: "", slots: [slotBox({ key: "start", item: s.slots[0], bank: "primary", index: 0,
      caption: "pick", title: s.slots[0] ? "Start frame" : "Pick from your gallery" })] });
    if (s.mode === "flf") banks.push({ label: "End frame", note: "optional", slots: [slotBox({ key: "end", item: s.slots[1], bank: "primary", index: 1,
      caption: "pick", title: s.slots[1] ? "End frame" : "Pick from your gallery" })] });
  }

  // ---- the pieces that live in the dock's footer in dock mode (inline otherwise) ----------
  // ONE definition each; only WHERE they mount differs. The prompt is the same contenteditable
  // (ceRef, chips, MODE_PH placeholder), the negative the same field, the badge the same
  // costRef instance, the button the same canGo/doGenerate. Dock-mode classes take the DC's
  // composer/footer skin (dock.css); the label is the DC's genLabel for this tab (3611).
  // The 'Rendering…' label swap is NOT drawn (the DC's generate() never relabels) -- kept
  // deliberately: it is the visible half of the submit lock (rendering latch, unlocked on the
  // server's answer), the double-submit guard on a ~210k-credit action.
  // A template whose recipe supplies the prompt shows it read-only in the box's place (board
  // 2A); the owner's own text stays in the hidden box and is back on Remove.
  const tplPrompt = !!(tpl && templateHasPixaiPrompt(tpl));
  const promptField = (
    <>
      <div ref={ceRef} className={"mgd-ce" + (inDock ? " mgdock-prompt-ce" : "")} contentEditable suppressContentEditableWarning
        data-placeholder={MODE_PH[s.mode]} onInput={onCeInput} onBlur={onCeBlur} style={tplPrompt ? { display: "none" } : undefined} />
      {tplPrompt ? (
        <div className={"mgd-ce mgd-tplprompt" + (inDock ? " mgdock-prompt-ce" : "")} aria-readonly="true">
          {tpl.prompt ? <>Template prompt, PixAI's and read-only: “{tpl.prompt}”</> : "PixAI's prompt"}
        </div>
      ) : null}
    </>
  );
  // Disabled on an engine without a negative prompt (videoDrawerCore.MODEL_FIELDS -- the Tsubaki
  // engines): the typed text stays in the box and buildPayload sends '' for it.
  const negOn = modelTakes(s.model, "negative");
  const negativeField = (
    <textarea className={inDock ? "mgdock-neg" : "mgd-neg"} rows={inDock ? 1 : undefined}
      placeholder={negOn ? "blurry, extra fingers, watermark" : "not used by this engine"} value={s.negative}
      disabled={!negOn} title={negOn ? undefined : "Negative prompt — not used by this engine (kept, not sent)"}
      onChange={(e) => { st.current.negative = e.target.value; rerender(); reprice(); }} />
  );
  const costLine = (
    <CostBadge ref={costRef} className="mgd-cost" warn={warn} cardLabel="a video card"
      hint="Pick a source image to see the cost." onButton onCost={setQuote}
      stack={inDock || undefined} balance={inDock ? dock.balance : undefined} />
  );
  // The price rides inside the button (look pick round 2, topic 1 B), and the button stays
  // dim until it knows -- before this the Video button looked lit with nothing priced.
  const goIdle = tpl ? "price shows with your picture" : isR2v ? "pick a reference first" : flfMissingStart() ? "pick a start frame first" : "pick a picture first";
  const goButton = (
    <SpendButton className={inDock ? "mgdock-gen" : "mgd-go"} offClass={inDock ? "off" : ""}
      quote={quote} idle={goIdle}
      disabled={!canGo} busy={!!s.rendering} busyLabel="Rendering…"
      title={s.rendering ? "Rendering…" : canGo ? "Submit — this spends credits or a card"
        : templateBlocked(s) ? TEMPLATE_UNAVAILABLE : "Waiting for the cost to settle for these settings"}
      label={inDock ? "✦ Generate video" : "Generate video"} onPress={doGenerate} />
  );
  // The composer's top row on the Video tab (DC 1557-1562: pip · summary): the engine as the
  // pip, shot mode · duration as the summary. Read-only here -- the ENGINE controls stay in
  // the drawer body.
  const topRow = inDock ? (
    <>
      <span className="mgdock-modelchip static" title="Video engine — set in the video settings">
        <span className="mgdock-chipph" />
        <span>{chosenModel ? chosenModel.label : s.model}</span>
      </span>
      <span className="mgdock-frames">{SHOT_LABEL[s.mode] || s.mode} · {s.duration}s</span>
      {ratioOffered(s) ? <RatioPopover value={s.ratio} ratios={ratiosFor(s.model)} onPick={pickRatio} /> : null}
      {reuse && (
        <button type="button" className={"mgdock-reusefrom" + (reuse.partial ? " warn" : "")}
          onClick={() => setReuseChip(null)}
          title={reuse.partial
            ? "PARTIAL recipe from " + reuse.tag + ": " + reuse.partial + " — click to clear"
            : "Video recipe prefilled from run " + reuse.tag + " — click to clear"}>
          ↺ from {reuse.tag}{reuse.partial ? <> <Icon name="warning" /></> : ""} <span>&times;</span>
        </button>
      )}
    </>
  ) : null;

  /* The privacy blur rides the drawer's OWN root, read at render time -- the reference
     slots' rules were keyed on `body.privacy-blur` until 2026-09-07 and nothing in the app
     has ever set a class on <body>, so a flagged reference thumbnail sat here unblurred
     while the same image was frosted in the grid behind it. */
  return (
    <div ref={setRoot} className={"gen-drawer" + (inDock ? " mgd-dock" : "") + (inDock && dock.expanded === false ? " mgd-collapsed" : "") + privacyBlurClass(isPrivacyBlurOn()) + (className ? " " + className : "")} style={style} data-loom-ctx={loomCtx ? "" : undefined}>
      {/* The DC's expanded Video settings: three slabs (DC 1209-1210 grid; slab(i) 2876),
          rebalanced by §45 -- SHOT MODE + banks + CAMERA · ENGINE chip grid (alone) ·
          MODE & CHANNEL + switches + DURATION.
          In dock mode they show only while the dock's ▲ settings are expanded (DC 1209 wraps
          the whole grid in `expanded`); `dock.expanded === false` hides the wrap with CSS --
          the drawer itself stays mounted (poll timers, portals, the prompt's imperative
          content all survive), and the result lines below keep showing. */}
      <div className="mgd-slabwrap">
      <div className="mgd-slabs">
        {/* MODE & CHANNEL (DC 1416-1441), now ONE WIDE STRIP across the top of the settings
            (video drawer layout A, owner pick 2026-11-20): Basic|Professional, Normal|Private
            with its caption, the two pill switches and (audio on) the language select, in a
            row that wraps. The DURATION stops left it -- the length lives only in the model
            picker's header switch, and there is no 6 s stop anywhere in the drawer. The second
            channel reads Private since PixAI renamed it (2026-08-18); the value behind it is
            still "enhanced" and still submits is_private -- display only. */}
        <div className="mgd-slab mgd-strip" style={{ animationDelay: "0ms" }}>
          <div className="mgd-sec">Mode &amp; channel</div>
          <div className="mgd-seg mgd-quality-wrap" role="radiogroup" aria-label="Mode">
            {[["basic", "Basic"], ["professional", "Professional"]].map(([v, l]) => (
              <button key={v} type="button" role="radio" aria-checked={s.quality === v} className={"mgd-quality" + (s.quality === v ? " on" : "")} onClick={() => { if (st.current.quality === v) return; st.current.quality = v; rerender(); reprice(); saveQuality(v); }}>{l}</button>
            ))}
          </div>
          <div className="mgd-chan">
            <div className="mgd-seg" role="radiogroup" aria-label="Channel">
              {[["normal", "Normal"], ["enhanced", "Private"]].map(([v, l]) => (
                <button key={v} type="button" role="radio" aria-checked={s.channel === v} className={"mgd-channel" + (s.channel === v ? " on" : "")} onClick={() => { if (st.current.channel === v) return; st.current.channel = v; rerender(); reprice(); emit("mg-channel-commit", { isPrivate: v === "enhanced" }); }}>{l}</button>
              ))}
            </div>
            <div className="mgd-chancap">{s.channel === "enhanced" ? <><Icon name="crown" /> </> : null}{CHANNEL_CAP[s.channel]}</div>
          </div>
          <div className="mgd-sws">
            <label className={"mgd-sw" + (audioOn ? "" : " off")} title={audioOn ? "Spoken lines in the prompt become voiceover" : "Generate audio — set by the template"}>
              <input type="checkbox" className="mgd-audio" checked={audioOn && s.audioGen} disabled={!audioOn}
                onChange={(e) => { st.current.audioGen = e.target.checked; rerender(); reprice(); emit("mg-audio-commit", { audioGen: e.target.checked, audioLanguage: st.current.audioLanguage }); }} />
              <span className="mgd-swtrack"><i /></span>
              <span className="mgd-swlab">Generate audio</span>
            </label>
            <label className="mgd-sw" title="Off by default — the opposite of image gen">
              <input type="checkbox" className="mgd-helper" checked={s.videoHelper}
                onChange={(e) => { st.current.videoHelper = e.target.checked; rerender(); reprice(); emit("mg-helper-commit", { videoHelper: e.target.checked }); }} />
              <span className="mgd-swtrack"><i /></span>
              <span className="mgd-swlab">Video prompt helper</span>
            </label>
            {audioOn && s.audioGen ? (
              <select className="mgd-sel mgd-lang" value={s.audioLanguage} aria-label="Audio language"
                onChange={(e) => { st.current.audioLanguage = e.target.value; rerender(); reprice(); emit("mg-audio-commit", { audioGen: st.current.audioGen, audioLanguage: e.target.value }); }}>
                {AUDIO_LANGS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select>
            ) : null}
          </div>
        </div>

        {/* THE TEMPLATES SHELF (3.24, board 2A, DESIGN_3.24 5.2): under Mode & channel, one row
            scrolling sideways (native scroll with snap; the arrow keys move between cards). Not
            drawn until the catalog lists a template this drawer can show. */}
        {templates.length ? (
          <div className="mgd-slab mgd-tplslab" style={{ animationDelay: "0ms" }}>
            <div className="mgd-hd">
              <div className="mgd-sec">Templates · {templates.length}</div>
              <span className="mgd-rng">scroll for more</span>
            </div>
            <div className="mgd-shelf" role="group" aria-label="Video templates" onKeyDown={onShelfKey}>
              {templates.map((t, i) => {
                const cur = !!(tpl && tpl.toolId === t.toolId);
                return (
                  <button key={t.toolId} type="button" className={"mgd-tpl" + (cur ? " cur" : "")} aria-pressed={cur}
                    title={t.name + " · " + (t.engineLabel || t.engine) + (cur ? " — applied (click to remove)" : "")}
                    onClick={() => pickTemplate(t)}>
                    <TemplateArt src={t.art} grad={TPL_GRADS[i % TPL_GRADS.length]} />
                    <b>{t.name}</b>
                    <span>{t.engineLabel || t.engine}{t.membershipTier ? " · " + t.membershipTier : ""}</span>
                  </button>
                );
              })}
            </div>
          </div>
        ) : null}
        {tpl ? (
          <div className="mgd-applied">
            Template <b>{tpl.name}</b> · {tpl.engineLabel || (chosenModel ? chosenModel.label : s.model)}
            <span className="mgd-lockline">Model set by the template</span>
            <button type="button" className="mgd-x" onClick={removeTemplate}>Remove</button>
          </div>
        ) : templateBlocked(s) ? (
          <div className="mgd-applied" role="status">{TEMPLATE_UNAVAILABLE}.
            <button type="button" className="mgd-x" onClick={dropMissingTemplate}>Remove</button>
          </div>
        ) : null}

        {/* The row under the strip: SHOT MODE (about a third, its frames side by side and wrapping)
            beside the model picker (about two thirds). */}
        <div className="mgd-lower">
        <div className="mgd-slab" style={{ animationDelay: "0ms" }}>
          <div className="mgd-sec">Shot mode</div>
          <div className="mgd-seg" role="tablist">
            {shotModes.map((sm) => (
              <button key={sm.v} type="button" role="tab" aria-selected={s.mode === sm.v} aria-disabled={!sm.ok}
                className={(s.mode === sm.v ? "on" : "") + (sm.ok ? "" : " off")} title={sm.title}
                onClick={() => { if (sm.ok) userSetMode(sm.v); }}>{sm.label}</button>
            ))}
          </div>
          {s.modeNote ? <div className="mgd-modenote">{s.modeNote}</div> : null}
          <div className="mgd-banks">
          {banks.map((b) => (
            <div key={b.label} className="mgd-bank">
              <div className="mgd-bankhd">
                <div className="mgd-banklbl">{b.label}</div>
                {b.note ? <div className="mgd-banknote">{b.note}</div> : null}
              </div>
              <div className="mgd-slots">{b.slots}</div>
            </div>
          ))}
          {/* Audio reference (Multi-Reference only). NOT in the DC's videoBanks -- kept as a real
              PixAI capability this drawer already ships end to end (owner-locked "Video Tab — Full
              Parity Mockup v1", CHANGELOG 2026-07-18: 6 image + 3 video + 1 audio ref; uploads
              direct to /api/upload since audio is not catalogued; audio_refs ride the payload and
              the Loom's shot prefill carries audio_ref). Drawn as one more DC bank/slot. Owner to
              rule; drop this block + the audSlot plumbing together if ruled out. */}
          {isR2v && !tpl ? (
            <div className="mgd-bank">
              <div className="mgd-bankhd">
                <div className="mgd-banklbl">Audio reference</div>
                <div className="mgd-banknote">WAV ≤15MB</div>
              </div>
              <div className="mgd-slots">
                {s.audSlot && s.audSlot.uploading ? (
                  <div className="mgd-slot" title={"Uploading " + s.audSlot.uploading}><div className="mgd-slotcap">uploading…</div></div>
                ) : s.audSlot ? (
                  <div className="mgd-slot filled audio" title={"Audio reference — " + s.audSlot.filename}
                    onClick={() => { st.current.audSlot = null; rerender(); reprice(); }}>
                    <div className="mgd-slotcap"><Icon name="music" title="Audio" /></div>
                    <div className="mgd-slot-tag">@audio1</div>
                  </div>
                ) : (
                  <div className="mgd-slot" title="Upload a WAV (≤15MB)" onClick={() => audFileRef.current && audFileRef.current.click()}>
                    <div className="mgd-slotcap">+ audio</div>
                  </div>
                )}
              </div>
            </div>
          ) : null}
          <input ref={audFileRef} type="file" className="mgd-audiofile" accept="audio/*" style={{ display: "none" }}
            onChange={(e) => { const f = e.target.files[0]; e.target.value = ""; if (f) uploadAudio(f); }} />
          {/* CAMERA (§45 drift): moved to the foot of the left slab, under SHOT MODE + the ref
              banks (was in the ENGINE slab) -- DC 1419-1430. In Multi-Reference the block keeps
              its space but goes invisible (cameraVis: visibility:hidden) -- the payload already
              drops camera_movement for r2v. Camera rides the priced payload (i2vPro.cameraMovement),
              so each change re-prices like every other priced field. */}
          {/* The aspect ratio outside the dock (the phone's Video mode): the same grid inline,
              44 px targets. Not in the Loom, whose shots carry no ratio of their own. */}
          {!inDock && !loomCtx && ratioOffered(s) ? (
            <div className="mgd-ratioblock">
              <div className="mgd-sec">Aspect ratio</div>
              <RatioGrid value={s.ratio} ratios={ratiosFor(s.model)} onPick={pickRatio} big />
            </div>
          ) : null}
          <div className={"mgd-cam-wrap" + (isR2v ? " hid" : "")} aria-hidden={isR2v || undefined}>
            <div className="mgd-sec">Camera</div>
            <select className="mgd-sel mgd-cam" value={s.camera} tabIndex={isR2v ? -1 : undefined} disabled={!modelTakes(s.model, "camera")} title={modelTakes(s.model, "camera") ? undefined : "Camera — not used by this engine (kept, not sent)"} onChange={(e) => { st.current.camera = e.target.value; rerender(); reprice(); }}>
              {CAMERA_OPTS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
          </div>
          </div>
        </div>

        {/* ENGINE: the middle slab. Since look pick round 2 (topic 4 C, 2026-11-19) it is the
            model cards below, which replaced §45's 2-column chip grid and its one-engine meta
            row: picking still runs pickVideoModel -> applyModelGating(true) + re-price (adjusts
            shot mode + clamps duration to the engine's caps). DURATION + CAMERA stay where the
            §45 rebalance put them: CAMERA under SHOT MODE, DURATION under MODE & CHANNEL. */}
        <div className="mgd-slab" style={{ animationDelay: "60ms" }}>
          {/* THE MODEL CARDS (3.21.x look pick round 2, topic 4 option C; the board's
              #video mock). "Models · this picture" over the length switch, then one card per
              engine: name + "in use" / "Use this", its tags, the shot modes it takes, the price
              at every length for this picture (real /api/price answers, filling in as they
              come back) and what the free card does. "Use this" is the same pickVideoModel
              the chip grid ran; the length switch is the Duration control's own handler. */}
          <div className="mgd-enghd mgd-mchd">
            <div className="mgd-sec">Models · this picture</div>
            <div className="mgd-len">
              <label className="mgd-rng" htmlFor={lenId}>Length</label>
              <input type="range" id={lenId} className="mgd-lenrange"
                min={lenRange.stops ? lenRange.stops[0] : lenRange.lo}
                max={lenRange.stops ? lenRange.stops[lenRange.stops.length - 1] : lenRange.hi}
                step={lenRange.stops ? (lenRange.stops.length === 2 ? lenRange.stops[1] - lenRange.stops[0] : 1) : lenRange.step}
                value={s.duration} aria-label="Length in seconds" aria-valuetext={s.duration + " seconds"}
                onChange={(e) => slideTo(e.target.value)} onKeyDown={onSlideKey} />
              <span className="mgd-lenread">{s.duration} s</span>
              <span className="mgd-rng">{rangeText(lenRange)} on {chosenModel ? chosenModel.label : s.model}</span>
            </div>
          </div>
          <div className="mgd-mcards" role="radiogroup" aria-label="Video model" ref={mcardsRef}>
            {groupCards(cards).map((g) => (
              <div key={g.key} className="mgd-fam">
                <div className="mgd-fh"><span>{g.label}</span><small>{g.cards.length} {g.cards.length > 1 ? "models" : "model"}</small></div>
                <div className="mgd-grid2">
                  {g.cards.map((c) => (
                    <div key={c.value} role="radio" aria-checked={c.inUse} aria-disabled={c.locked || undefined}
                      className={"mgd-mcard" + (c.inUse ? " cur" : "") + (c.locked ? " lock" : "")} data-model={c.value}>
                      <div className="mgd-mcrow">
                        <span className="mgd-mct">{c.label}</span>
                        {c.inUse ? <span className="mgd-mcuse on">in use</span>
                          : c.locked ? <span className="mgd-mcuse">set by template</span>
                          : <button type="button" className="mgd-mcuse" data-model={c.value} onClick={() => pickVideoModel(c.value)}>Use this</button>}
                      </div>
                      <div className="mgd-mccaps">
                        {c.caps.map(([t, kind]) => <span key={t} className={"mgd-cap" + (kind ? " " + kind : "")}>{t}</span>)}
                      </div>
                      <span className="mgd-mcm">{c.modes}</span>
                      <span className="mgd-mcm">{c.range}</span>
                      <span className={"mgd-mcm mgd-mcprice" + (c.lineNo ? " no" : "")}>{c.line}</span>
                      <span className={"mgd-mcm mgd-mccover" + (c.cover.ok ? " ok" : "")}>{c.cover.text}</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
          {/* The Loom only: every shot keeps its own settings, and this copies the bound shot's
              to all of them (the host asks first). The Loom panel's small text action. */}
          {loomCtx ? (
            <button type="button" className="mgd-applyall" onClick={requestApplyAll}
              title="Copy this engine, the channel, audio and its language, and the prompt helper to every shot">
              Use these settings for every shot
            </button>
          ) : null}
        </div>
        </div>
      </div>
      </div>

      {/* contenteditable prompt -- imperative content, React never touches its children.
          Dock mode: portaled into the dock composer's prompt slot (see promptField). */}
      {inDock ? (dock.promptEl ? createPortal(promptField, dock.promptEl) : null) : promptField}

      {inDock ? (dock.negativeEl ? createPortal(negativeField, dock.negativeEl) : null) : (
        <>
          <div className="mgd-lbl">Negative prompt</div>
          {negativeField}
        </>
      )}
      {inDock && dock.topEl ? createPortal(topRow, dock.topEl) : null}

      {/* cost + Generate: the dock footer's right column in dock mode (one badge, one button,
          one gate -- see the DOCK MODE note above); inline for every other host. */}
      {inDock ? (dock.goEl ? createPortal(<>{costLine}{goButton}</>, dock.goEl) : null) : (
        <>
          {costLine}
          {goButton}
        </>
      )}

      {/* Result / status lines. IN THE DOCK (the gallery's Generate dock) the redesign routes runs
          into the RUNS reel and completed videos into History -- mg-submit/mg-result feed the reel,
          the History strip and the banner -- so the drawer's own inline PROGRESS and result-media are
          redundant there and are suppressed; only its refusals / submit-time errors ('Pick a source
          image first.', a rejected submit), which never reach the reel, still show (owner 2026-08-18).
          The Loom and mobile Video mode render inline WITHOUT a reel, so they keep the full lines --
          in the Loom, the BOUND shot's lines only (linesShown; owner walk 2026-09-30).
          Every mg-* event is emitted regardless above -- this only gates the inline RENDER. */}
      {(() => {
        const shown = linesShown(results, { dock: inDock, loom: !!loomCtx, shot: boundShot() });
        return (
          <div className={"mgd-result" + (shown.length ? " has" : "")}>
            {shown.map((l) => (
              <div key={l.id} className="mgd-result-line">
                {l.kind === "result" ? (
                  <>
                    <div style={{ color: "var(--emerald,#4fc99a)", fontSize: 12, marginBottom: 6 }}>
                      ✓ Rendered — {l.cost === 0 ? "free (card used)" : (Number(l.cost || 0).toLocaleString() + " credits")}. Added to your gallery.
                    </div>
                    {(l.mediaIds || []).map((mid) => (
                      <a key={mid} href={"/?image=" + encodeURIComponent(mid)}
                        onClick={(e) => {
                          if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
                          e.preventDefault();
                          document.dispatchEvent(new CustomEvent("mg-open-details", { bubbles: true, composed: true, detail: { mid } }));
                        }}>
                        <img src={"/thumbs/" + encodeURIComponent(mid) + ".jpg"} alt="result" loading="lazy" />
                      </a>
                    ))}
                  </>
                ) : l.kind === "error" ? (
                  <span style={{ color: "var(--red,#f38ba8)", fontSize: 12 }}>{l.text}</span>
                ) : l.kind === "plain" ? (
                  <span style={{ color: "var(--subtext,#9a93ab)", fontSize: 12 }}>{l.text}</span>
                ) : (
                  <span style={{ color: l.amber ? "var(--amber,#f9d38c)" : "var(--subtext,#9a93ab)", fontSize: 12 }}>
                    {l.moon ? <span className="mgd-moon" /> : null}{l.text}
                  </span>
                )}
              </div>
            ))}
          </div>
        );
      })()}

      {/* Portaled to <body>: the drawer (and in dock mode, the dock) sits under ancestors with
          transforms/backdrop-filters, which hijack position:fixed and re-anchor it to themselves --
          the QA-caught "preview pops all over the place / off-screen". On body, fixed means the
          viewport again, in both drawer and dock modes. */}
      {createPortal(<div ref={previewRef} className="mgd-preview" aria-hidden="true" />, document.body)}
    </div>
  );
});

export default VideoDrawer;
