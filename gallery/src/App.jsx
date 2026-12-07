import React, { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import Icon from "./icons/Icons.jsx";
import { createPortal, flushSync } from "react-dom";
import Banner from "./components/Banner.jsx";
import SeparatorBar from "./components/SeparatorBar.jsx";
import { LibraryBar } from "./components/FiltersPanel.jsx";
import Grid from "./components/Grid.jsx";
import GridContextMenu from "./components/GridContextMenu.jsx";
import SimilarResults from "./components/SimilarResults.jsx";
import SeriesModal from "./components/SeriesModal.jsx";
import Lightbox from "./components/Lightbox.jsx";
import DetailsView from "./components/DetailsView.jsx";
import HealthOverlay from "./components/HealthOverlay.jsx";
import MyArtOverlay from "./components/MyArtOverlay.jsx";
import PublishOverlay from "./components/PublishOverlay.jsx";
import TrainOverlay from "./components/TrainOverlay.jsx";
import { trainOwnsEscape } from "./components/train/useTraining.js";
import ContestsOverlay from "./components/ContestsOverlay.jsx";
import ImportOverlay from "./components/ImportOverlay.jsx";
import ControlPanelOverlay from "./components/ControlPanelOverlay.jsx";
import ContactSheetOverlay from "./components/ContactSheetOverlay.jsx";
import CollectionsManager from "./components/CollectionsManager.jsx";
import CollectionOrderEditor from "./components/CollectionOrderEditor.jsx";
import { planShotsSend } from "./curation/loomSend.js";
import CurationBar from "./components/CurationBar.jsx";
import CurateToast from "./components/CurateToast.jsx";
import SmartStrip from "./components/SmartStrip.jsx";
import FolioOverlay from "./components/FolioOverlay.jsx";
import AiToolsModal from "./components/AiToolsModal.jsx";
import GenerateDrawer from "./components/GenerateDrawer.jsx";
import PickerHost, { isPickerOpen } from "./components/PickerHost.jsx";
import RecipesHost from "./recipes/RecipesHost.jsx";
import { isRecipesOpen, openRecipes } from "./recipes/recipesStore.js";
import ClaimModal from "./components/ClaimModal.jsx";
import useClaimModal from "./hooks/useClaimModal.js";
import { CommandPalette, ShortcutSheet, GPendingChip } from "./components/CommandPalette.jsx";
import useCommandPalette from "./hooks/useCommandPalette.js";
import { shortId } from "./palette/paletteCore.js";
import "./styles/shell.css";
import {
  fetchAccount, fetchCollections, fetchCollectionDetail, manageCollections,
  apiGet, apiPost, downloadZipForm, rateImage, resolveVideoIds, rebuildPoster,
} from "./api.js";
import useCurate from "./hooks/useCurate.js";
import { flashRating } from "./curation/flash.js";
import {
  addedSummary, checkTag, composeSmartQuery, isTypingTarget, pickHotkeyTargets, ratingFromKey,
} from "./curation/curationCore.js";
import { isMomentUp } from "./moments/momentStore.js";
import { installStarfallTrigger } from "./moments/starfallTrigger.js";
import { OPEN_PANEL_EVENT, takeCarriedPanelTab } from "./notify/panelRequest.js";
import useLibrary, { filterQueryString, pruneSelected } from "./hooks/useLibrary.js";
import { ADV_DEFAULTS } from "./hooks/useLibrary.js";
import { storageFilterPatch } from "./curation/storageCore.js";
import useSimilar from "./hooks/useSimilar.js";
import { invalidate } from "./hooks/swrCache.js";
import { buildUrl, readPage, readImage, readSeries, readSort, readPerPage } from "./gen/urlState.js";
import { cameFromLoom, readLibraryReturn } from "./lib/loomCrossing.js";
import { isPrivacyBlurOn, setPrivacyBlurOn } from "./lib/privacyBlur.js";
import { landingAfterViewer, landInScroller, viewportOfScroller } from "./lib/viewerLanding.js";
import { pageOffset } from "./lib/phoneCore.js";
import { registerUpdateHost } from "./notify/bannerStore.js";
import { registerFolioOpener } from "./notify/ach.js";
import { isBrokenFilesModalUp, registerBrokenFilesOpener } from "./lib/brokenFilesNav.js";
import { readFolioHash, setFolioRow } from "./folio/folioFocus.js";
import GuideHost from "./help/GuideHost.jsx";
import { openHelp, OPEN_SURFACE_EVENT, isHelpUp, isAboutUp, isWhatsNewUp } from "./help/helpStore.js";
import { useGuideIndex } from "./help/helpData.js";
import { githubSlug } from "./help/helpCore.js";
import { LIBRARY, DETAIL_PREFIX } from "./apiRoutes.js";
import { detailAdvParams, detailStackOf } from "./lib/detailParams.js";

/* ============================ THE APP SHELL =================================
   Redesigned per the Frontend Gallery DC (design_handoff_moonglade_suite):

     sticky header  = Banner (hero/slim) + SeparatorBar (nav spine, toggles,
                      credits chip) — Banner.jsx / SeparatorBar.jsx / NavSpine.jsx
     main           = Grid or DetailsView (existing components, new spot)
     dock host      = GenerateDrawer wrapped in the dock-host contract: starts
                      CLOSED, Generate buttons are TRUE TOGGLES, outside-click
                      ignores [data-dock-toggle], deep links #image|#edit|#video
                      open it on that tab, close is DEFERRED 360ms (mgDockOut
                      window) — and the drawer itself is NEVER unmounted (the
                      shared video component owns poll timers for charged tasks).

   MOUNT POINTS left for the parallel workstreams:
   - LibraryBar refit: renders via Banner's `libraryBar` slot (Strip today) and
     `slimSlot` (empty today — the slim row's compact search goes there).
   - Overlays (My Art/Contests/Health/Publish/Train/Import + Folio): `overlay`
     state + openOverlay() below; render the overlay host where marked. Esc
     already closes the overlay BEFORE the dock (capture-phase handler).
   - GenerateDock refit: the .mgx-dock-host wrapper + open/closing classes are
     the motion hooks; toggleDock/openDock/closeDock are the host verbs; the
     separator bar's compact <CostBadge> is its (dormant) price chip.
   - Grid refit: receives `thumb` (SIZE slider) — also exposed as --thumb on
     <main>; shell.css maps it onto the existing .grid columns until then. */

/* The grid card for one picture, by id (Grid.jsx writes data-id on every .mgg-card).
   The one DOM half of the viewer-landing ruling; the decision it feeds is
   lib/viewerLanding.js, which has no DOM in it and is tested without one. Returns null
   for a picture with no card of its own -- filtered out, or hidden under a stack cover. */
function cardFor(mediaId) {
  if (!mediaId) return null;
  const q = typeof CSS !== "undefined" && CSS.escape
    ? CSS.escape(String(mediaId))
    : String(mediaId).replace(/["\\]/g, "\\$&");
  try { return document.querySelector('.mgg-card[data-id="' + q + '"]'); } catch { return null; }
}

/* Does this element scroll its own children? overflow-y that can scroll AND content taller
   than the box -- a pane with `auto` and nothing overflowing is not a scroller, and
   treating it as one would send the landing to a container that cannot move. The document
   scrollers (<html>/<body>) are deliberately NOT matched: those ARE the window, which is
   what cardScroller falls back to. */
function isOwnScroller(el) {
  if (!el || el === document.body || el === document.documentElement) return false;
  let oy = "";
  try { oy = window.getComputedStyle(el).overflowY; } catch { return false; }
  return (oy === "auto" || oy === "scroll" || oy === "overlay")
    && el.scrollHeight > el.clientHeight + 1;
}

/* THE CONTAINER THAT ACTUALLY SCROLLS THE CARDS (2026-09-07, correcting the same day's
   build). Masonry, grid and hero let the document scroll -- the window is the scroller,
   which is why Grid's own page flip calls window.scrollTo. TIMELINE does not: .mgg-tl-cols
   is a real scroll context (grid.css), so window.scrollTo({top:0}) moves nothing and the
   pane keeps the offset it had on the page the owner never saw.

   Walked from the card rather than read off the layout state, so it is right for any
   layout that grows a pane of its own later. With no card to walk from -- the page changed,
   and the answer is the top of it -- the timeline pane is looked up by name, because that
   is the only layout that has one today. */
function cardScroller(card) {
  for (let n = card && card.parentElement; n; n = n.parentElement) {
    if (isOwnScroller(n)) return n;
  }
  const pane = document.querySelector(".mgg-tl-cols");
  if (isOwnScroller(pane)) return pane;
  return window;
}

export default function App({ boot }) {
  // ?page=N on first load (#31, "Where the Refit Broke" #7): the classic addressed
  // pages in the URL; the refit hardcoded page 1. Read once, handed to the hook.
  const [initialPage] = useState(() => readPage(window.location.search));
  // ?sort= and ?per_page= the same way (2026-12-07): a reload or a typed ?page= keeps them.
  const [initialSort] = useState(() => readSort(window.location.search));
  const [initialPerPage] = useState(() => readPerPage(window.location.search));
  /* ---- session stacking (#34 direction B): the "Stack sessions" toggle. When
     on, /api/library folds every task into ONE cover card (a multi-task
     dial-in series, or a lone batch's siblings). Persisted like `layout`
     (mg_gallery_group), default OFF so ungrouped mode is untouched for anyone who
     never opts in. Declared BEFORE useLibrary because the hook takes it -- flipping
     it re-fetches page 1 through load's dep on group. ---- */
  const [group, setGroupState] = useState(() =>
    localStorage.getItem("mg_gallery_group") === "series" ? "series" : "");
  const setGroup = (on) => {
    const v = on ? "series" : "";
    localStorage.setItem("mg_gallery_group", v);
    setGroupState(v);
  };
  /* The library state, kept whole as `lib` AND spread for this file's own use. The whole
     object is what surfaces built ON the library take (LibraryBar); the spread is what the
     shell reads directly. One source, two views of it -- not two copies. */
  const lib = useLibrary({ initialPage, initialSort, initialPerPage, group });
  const {
    // filters
    media, shelf, perPage, query, applied, adv, setAdv,
    // data
    items, setItems, total, page, pages, loading,
    // load + filter verbs
    load, applyAdvanced,
    // selection
    selectMode, selected, setSelected, toggleSelected,
  } = lib;
  const [account, setAccount] = useState(null);
  const refreshAccount = () => fetchAccount().then(setAccount);
  const claimModal = useClaimModal(account, refreshAccount);
  const [collections, setCollections] = useState(boot.collections || []);
  /* SMART COLLECTIONS (Session N1): saved searches, listed beside the hand-picked ones.
     `collections` stays the HAND-PICKED names (the import, contest and "Add to" flows all
     mean exactly that); a smart collection is browsed, never added to. */
  const [smart, setSmart] = useState(boot.smart_collections || []);
  const isSmartShelf = !!shelf && smart.some((c) => c.name === shelf);
  const smartOpen = isSmartShelf ? smart.find((c) => c.name === shelf) : null;
  // the name of the smart collection whose query is being edited in the search field, or ""
  const [editingSmart, setEditingSmart] = useState("");
  const refreshCollections = useCallback(async () => {
    const rows = await fetchCollectionDetail();
    if (!rows) return null;
    setCollections(rows.filter((c) => c.kind === "hand").map((c) => c.name));
    setSmart(rows.filter((c) => c.kind === "smart").map((c) => ({ name: c.name, query: c.query })));
    return rows;
  }, []);
  // ui -- blur shares the classic gallery's localStorage key on purpose: one
  // setting, both surfaces, exactly the classic semantics (all thumbs 16px,
  // flagged 28px, hover reveals). The key moved into lib/privacyBlur.js on
  // 2026-09-07 so the gallery picker and the generate drawer can read the SAME
  // preference instead of the `body.privacy-blur` rules that never matched.
  const [blur, setBlurState] = useState(isPrivacyBlurOn);
  const setBlur = (v) => {
    setPrivacyBlurOn(v);
    setBlurState(v);
  };
  const [lbIndex, setLbIndex] = useState(null);

  /* ---- banner hero/slim (the slim TOGGLE lives in the separator bar; this
     replaces the old scroll-collapse mechanism). Persisted: a manual state the
     owner picked should survive a reload. ---- */
  const [slim, setSlimState] = useState(
    () => localStorage.getItem("mg_banner_slim") === "1"
  );
  const setSlim = (v) => {
    localStorage.setItem("mg_banner_slim", v ? "1" : "");
    setSlimState(v);
  };

  /* ---- SIZE slider: thumb size for the grid; max = 4-across of the grid's
     real width (DC formula), measured live. Persists under mg_gallery_density
     (drift §48 — the Custom Slider density control); reads the legacy mg_thumb
     key as a fallback so a size saved before the rename survives. ---- */
  const [thumb, setThumbState] = useState(() => {
    const raw = localStorage.getItem("mg_gallery_density") || localStorage.getItem("mg_thumb");
    const v = parseInt(raw || "", 10);
    return isFinite(v) && v >= 152 ? v : 210;
  });
  const setThumb = (v) => {
    localStorage.setItem("mg_gallery_density", String(v));
    setThumbState(v);
  };

  /* ---- gallery layout (drift §46/§47): masonry (current) · grid · hero ·
     timeline. Persists in mg_gallery_layout, default masonry. Selecting only
     re-lays the SAME cards Grid already holds — no refetch. ---- */
  const [layout, setLayoutState] = useState(() => {
    const v = localStorage.getItem("mg_gallery_layout");
    return ["masonry", "grid", "hero", "timeline"].includes(v) ? v : "masonry";
  });
  const setLayout = (v) => {
    localStorage.setItem("mg_gallery_layout", v);
    setLayoutState(v);
  };
  const [thumbMax, setThumbMax] = useState(320);
  const mainRef = useRef(null);
  useEffect(() => {
    const el = mainRef.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(() => {
      setThumbMax(Math.max(200, Math.floor((el.clientWidth - 36 - 33) / 4)));
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  // Timeline's internal-scroll pane sizes off the LIVE sticky-chrome height, not a hardcoded
  // guess: the banner swings clamp(150px,22vw,300px) <-> slim 62px, and slim is OFF by default,
  // so a fixed 150px let the window scroll and slid the sticky band headers behind the banner
  // (gallery-build-review, major). Publish the header height as --mgx-chrome-h; grid.css sizes
  // the timeline pane to calc(100vh - var(--mgx-chrome-h)) so its sticky headers clear the chrome.
  const headerRef = useRef(null);
  useEffect(() => {
    const el = headerRef.current;
    if (!el) return;
    const apply = () => document.documentElement.style.setProperty("--mgx-chrome-h", el.offsetHeight + "px");
    apply();
    if (typeof ResizeObserver === "undefined") {
      window.addEventListener("resize", apply);
      return () => window.removeEventListener("resize", apply);
    }
    const ro = new ResizeObserver(apply);
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  /* ---- live-run signal for the banner spinner + activity cluster. Counted
     from the shared drawer's mg-submit/mg-result events (the only begin/end
     pair any producer emits today). The image path (useGenerate) has no begin
     event, so its runs don't tick this — the RunsReel workstream owns the
     richer signal and can replace this counter wholesale. ---- */
  const [running, setRunning] = useState({ count: 0, pct: null });

  /* ---- overlays (drift §16): six nav destinations open floating overlays.
     State + verb live here; the surfaces are the overlays workstream's. ---- */
  const [overlay, setOverlay] = useState(null);
  // Which image a cross-page "☁ Publish" click handed to the panel (Lightbox /
  // Details). Empty when Publish is opened from the nav -- the panel then starts
  // with its own picker instead of a pre-chosen image.
  const [publishFor, setPublishFor] = useState("");
  const openPublish = useCallback((mid) => { setPublishFor(mid || ""); setOverlay("publish"); }, []);
  const overlayRef = useRef(null);
  useEffect(() => { overlayRef.current = overlay; });
  const openOverlay = useCallback((key) => {
    setOverlay(key);
  }, []);
  /* WHAT "UPDATE" MEANS ON THIS SHELL (owner ruling 2026-09-07). The standing update strip
     is portaled to document.body from the notify root and has no idea what a Control Panel
     is; this is the desktop's own answer to its button, registered once. The Panel then
     reads the intent on mount and opens its update modal (ControlPanelOverlay.jsx) -- one
     registration and one flag, rather than a prop chain from the body-level banner down
     into the overlay's own state. */
  useEffect(() => registerUpdateHost(() => setOverlay("panel")), []);
  /* The earn moment's "See it in the Folio" (notify/ach.js): this shell's door to the Folio. The feat to
     scroll to is left for the Folio itself (folio/folioFocus.js). */
  useEffect(() => registerFolioOpener(() => setOverlay("folio")), []);
  // Contact Sheet's two entry points hand it different targets: the Actions
  // menu freezes the explicit selection (ids); the Advanced flyout prints the
  // current collection view (collectionName) -- the same ids-or-collection
  // contract /api/contact-sheet already takes. Neither reads live state after
  // opening, so what prints matches what was on screen when it was opened.
  const [contactSheetTarget, setContactSheetTarget] = useState({ ids: [], collectionName: "" });
  const openContactSheet = useCallback((ids, collectionName) => {
    setContactSheetTarget({ ids: ids || [], collectionName: collectionName || "" });
    setOverlay("contactsheet");
  }, []);
  // Bridge §4->§5 hand-off lives in requestScene (below, beside requestEdit/Video/Remix):
  // picking a scene in the AI Tools nav modal closes the modal and opens the gen drawer onto
  // that scene's generator, riding the same one-shot genRequest contract the other hand-offs use.
  // Esc closes the overlay FIRST (capture beats the drawer's own Esc ladder) --
  // EXCEPT where a layer on top owns its own Escape ladder: the Control Panel
  // closes its Users/Trash sub-overlay first and deliberately refuses while the
  // power modal is up, and an open gallery picker closes itself (its listener
  // lives in the web component's connectedCallback). Capture-closing over those
  // nuked the whole layer stack and made their handlers dead code. Found by the
  // 2026-08-07 branch review.
  const paletteUpRef = useRef(false);
  useEffect(() => {
    const onKey = (e) => {
      if (e.key !== "Escape" || !overlayRef.current) return;
      if (isMomentUp()) return;                     // a clip moment ends FIRST (momentStore)
      if (overlayRef.current === "panel") return;   // panel runs its own ladder
      if (isPickerOpen()) return;                   // picker dismisses itself
      if (isRecipesOpen()) return;                  // the recipes overlay runs its own ladder
      if (isBrokenFilesModalUp()) return;           // Health's Fix all confirm closes FIRST
      if (paletteUpRef.current) return;             // the palette/cheat-sheet close FIRST
      if (overlayRef.current === "train" && trainOwnsEscape()) return;   // focus view -> grid
      e.stopPropagation();
      setOverlay(null);
    };
    window.addEventListener("keydown", onKey, true);
    return () => window.removeEventListener("keydown", onKey, true);
  }, []);

  /* ---- the Generate dock HOST (DC §6 host behavior; the drawer→dock reshell
     itself is the GenerateDock workstream). Starts CLOSED; open/close are a
     true toggle; close defers 360ms (the mgDockOut window) so exit motion has
     a mounted element to run on. The drawer under it hides, never unmounts. */
  const [dockOpen, setDockOpen] = useState(false);
  const [dockClosing, setDockClosing] = useState(false);
  const dockStateRef = useRef({ open: false, closing: false });
  useEffect(() => { dockStateRef.current = { open: dockOpen, closing: dockClosing }; });
  const dockTimer = useRef(null);
  const dockHostRef = useRef(null);
  const closeDock = useCallback(() => {
    setDockClosing(true);
    clearTimeout(dockTimer.current);
    dockTimer.current = setTimeout(() => {
      setDockOpen(false);
      setDockClosing(false);
    }, 360);
  }, []);
  const openDock = useCallback(() => {
    clearTimeout(dockTimer.current);
    setDockOpen(true);
    setDockClosing(false);
  }, []);
  /* THE FOLIO'S "→" (Session O, O1): each honor with a count points at the surface that advances
     it -- Generate, The Loom, Contests or Publish. The Folio names the target (folio/
     completionistCore.js JUMPS); this shell knows how to get there. Generate closes the overlay
     and opens the dock; the Loom is a page of its own; Contests and Publish are overlays that
     replace the Folio (there is one overlay at a time). Nothing is written by the jump. */
  const jumpFromFolio = useCallback((to) => {
    if (to === "loom") { window.location.href = "/loom"; return; }
    if (to === "contests") { setOverlay("contests"); return; }
    if (to === "publish") { setPublishFor(""); setOverlay("publish"); return; }
    setOverlay(null);
    openDock();
  }, [openDock]);
  const toggleDock = useCallback(() => {
    const st = dockStateRef.current;
    if (st.open && !st.closing) closeDock();
    else openDock();
  }, [closeDock, openDock]);

  /* Outside-click closes the dock — but never a click on a [data-dock-toggle]
     (the toggle buttons own their own open/close and must not race it), and
     never while the shared picker overlay is up (it renders OUTSIDE the dock
     host). Capture-phase mousedown, matching the DC. Today the drawer's own
     scrim (inside the host) swallows most page clicks; when the dock refit
     drops the scrim, this closer is already the contract. */
  useEffect(() => {
    const onDown = (ev) => {
      const st = dockStateRef.current;
      if (!st.open || st.closing) return;
      if (isMomentUp()) return;                     // a click on a moment ends the moment only
      // ...nor a click inside a layer that stands OVER the dock without replacing it: the
      // guide's cards, Help, About and the what's-new sheet (Session I) mark themselves
      // [data-keeps-dock], so answering the dock's own welcome card, or reading its page
      // of the guide, does not shut the dock out from under it.
      if (ev.target.closest && ev.target.closest("[data-dock-toggle], [data-keeps-dock]")) return;
      if (isPickerOpen()) return;
      if (isRecipesOpen()) return;                  // the recipe picker adds TO the dock
      const host = dockHostRef.current;
      if (host && !host.contains(ev.target)) closeDock();
    };
    window.addEventListener("mousedown", onDown, true);
    return () => window.removeEventListener("mousedown", onDown, true);
  }, [closeDock]);

  /* Deep links: #image | #edit | #video open the dock on that tab, then the
     hash is stripped (history.replaceState) so reloads don't re-trigger.
     #edit rides the drawer's one-shot request contract with an empty source
     (safe: the drawer skips the source hand-off for a falsy mid). #video rides the same
     contract -- the drawer now skips the i2v prefill for a midless request,
     so the deep link lands on the Video tab with clean slots
     in the shared video component — the GenerateDock retab owns fixing that. */
  /* ...and "#folio" / "#folio=<id>": the Loom's pinned-goal chip has no Folio of its own, so it
     crosses here with the request in the address (folio/folioFocus.js). Opened once, then the
     same single strip below takes the hash off. */
  useEffect(() => {
    const hash = (window.location.hash || "").replace("#", "");
    const fh = readFolioHash(window.location.hash);
    if (!fh && hash !== "image" && hash !== "edit" && hash !== "video") return;
    if (fh) {
      setFolioRow(fh.row);
      setOverlay("folio");
    } else {
      openDock();
      if (hash === "edit") setGenRequest({ tab: "edit", mid: "", nonce: Math.random() });
      else if (hash === "video") setGenRequest({ tab: "video", mid: "", nonce: Math.random() });
    }
    try {
      window.history.replaceState(null, "", window.location.pathname + window.location.search);
    } catch { /* hash simply stays; harmless */ }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  /* The Details view -- "the layer deeper" (owner, 2026-07-30), a real
     bookmarkable URL via the History API rather than a modal-only state
     swap, matching classic's genuinely separate /image/<mid> page. Reads
     ?image= on first load so a shared/bookmarked link opens straight there;
     back/forward (popstate) stays in sync since pushState never fires it. */
  const [detailsFor, setDetailsFor] = useState(() => readImage(window.location.search));
  /* The stack (series or batch: { kind, id }) the open record was opened FROM, or null -- the walk
     Details counts and steps in ("k of N", Prev/Next). It rides with the Details-open state and NOT
     in `adv.series` / `adv.batch`, because the stack is a modal over an untouched library (B3):
     writing adv would re-load the grid behind it and leave the CSV export scoped after Details
     closed. detailAdvParams turns it into `series` or `batch`, never both. Set only by
     openDetailsFromStack; every way Details closes (closeDetails, goLibrary, Back onto a record-less
     address) drops it, and stepping between pictures inside Details (onNavigate -> openDetails)
     keeps it. Desktop only -- the phone has no stack modal. */
  const [detailsStack, setDetailsStack] = useState(null);
  /* The ONE history writer (gen/urlState.js; #31 "Where the Refit Broke" #7).
     Every pushState/replaceState in the shell goes through here, so ?page= and
     ?image= can never overwrite each other: the builder patches only the keys it
     is handed and keeps the rest of the current query. closeDetails() used to
     push a bare "/" -- which threw the page the grid was on away the moment the
     owner closed a picture. A write that would not change the address is skipped
     (no duplicate history entries). */
  const setUrl = useCallback((patch, replace) => {
    const url = buildUrl(patch, window.location.search, window.location.pathname);
    if (url === window.location.pathname + window.location.search) return;
    try {
      if (replace) window.history.replaceState({}, "", url);
      else window.history.pushState({}, "", url);
    } catch { /* no History API (sandboxed frame): state still updates, only the address lags */ }
  }, []);
  /* The locked Direction C morph (docs/DECISIONS.md, artifact 477b4655): the
     image the owner was already looking at slides/resizes into the Details
     hero frame in place, via the native View Transitions API rather than a
     hand-rolled animation -- both ends carry the same view-transition-name
     ("vt-reveal": Lightbox.jsx's stage image, DetailsView.jsx's placard-frame).
     flushSync is required here -- without it React's own batching would defer
     the state update past the transition callback, and the browser would
     capture identical "before"/"after" snapshots. Feature-detected: browsers
     without support (pre-111 Firefox/Safari) just get the plain instant swap
     they already had. */
  /* useCallback from here down through openSeries: these are <Grid> props, and Grid is
     memoized (see its own foot-of-file note), so a fresh identity on every App render would
     defeat the memo before it did anything. Each closes over setUrl (itself useCallback'd)
     and setState functions only, so the dep lists are honest rather than pruned -- none of
     them can go stale. */
  const openDetails = useCallback((mid) => {
    const commit = () => {
      setLbIndex(null);
      setUrl({ image: mid });
      setDetailsFor(mid);
    };
    if (document.startViewTransition) document.startViewTransition(() => flushSync(commit));
    else commit();
  }, [setUrl]);
  const closeDetails = useCallback(() => {
    setUrl({ image: null });   // keeps ?page=N -- the grid underneath is still on it
    setDetailsFor(null);
    setDetailsStack(null);
  }, [setUrl]);
  /* Back/forward re-read BOTH params: the image (as before) and the page -- a
     ?page= that differs from the grid's current page loads it. Refs, because the
     listener mounts once and load's identity follows the filters. */
  const pageRef = useRef(page);
  const loadRef = useRef(load);
  /* ---- THE TWO THINGS THE COMPLETION HANDLER HAS TO READ AT FIRE TIME ----------------
     (2026-09-05, the adversarial pass over THE POLICY. Both are refs and not deps, the
     same idiom the phone's own handler uses: three global listeners must not be torn down
     and re-added every time an overlay opens or a page settles.)

     navRef -- WHAT THE OWNER ASKED FOR, written the moment he asks rather than when the
     server answers. `page` (and pageRef, which mirrors it) only becomes the page he asked
     for once the fetch resolves, so between his click and that response the shell still
     believed it was on the OLD page. A completion landing inside that window read
     `pageRef.current === 1`, passed the perch guard, and fired its own load(1, true) --
     whose newer reqSeq (useLibrary.js) then discarded the owner's page-2 answer, and whose
     settled page dragged ?page= back to 1 through the mirror effect below. THE POLICY
     broken by a race instead of by a rule, and the deeper the library the likelier it is:
     the request it has to out-run is the one the owner is waiting on.
       `want` is written synchronously by every hand that asks for a page -- goToPage (the
     pager buttons AND the grid's arrow-key page flip both come through it, Grid.jsx's
     go()), popstate's Back/Forward, and the viewer stepping across a page boundary --
     and `inFlight` counts the owner's loads still in the air, because it is HIS response
     that must be the one that renders, not an identical one that raced it. `page`
     reconciles `want` only when nothing of his is in flight AND the first load has landed
     (total != null, the same "not settled yet" test the address mirror uses), so a filter
     change resetting the grid to page 1 still hands the perch back, while a fresh
     ?page=3 visit is not treated as page 1 for the whole of its opening request.

     viewRef -- THE SURFACES THAT CARRY AN UNTOUCHED-LIBRARY CONTRACT. ◈ Similar (the grid
     is not even mounted under it, and the token's ✕ has to restore the library EXACTLY),
     the stack modal -- series or batch alike (B3 and 2026-09-07: same filters, same
     page, same scroll under both) -- and the full-screen viewer, which indexes the
     array POSITIONALLY (Lightbox.jsx: `const it = items[index]`, and the filmstrip and
     neighbour-warm read the same way). Swap `items` at page 1, which is exactly where a
     finished picture arrives at the TOP, and every index shifts by one: the picture on
     screen silently becomes its neighbour, mid-look.
     The phone already refuses under its own Similar for the first of these reasons
     (AppMobile.jsx); the desktop has all three. */
  const navRef = useRef({ want: Math.max(1, initialPage | 0), inFlight: 0 });
  const viewRef = useRef({ similar: null, stack: null, lb: null });
  /* The owner's own load. Marks the intent BEFORE the request leaves, counts it in the
     air, and hands back the same promise load() gives (the response, or undefined when a
     newer request superseded it) so every caller reads the answer exactly as before. */
  const userLoad = useCallback((p, replace) => {
    navRef.current.want = p;
    navRef.current.inFlight += 1;
    const settle = () => {
      navRef.current.inFlight = Math.max(0, navRef.current.inFlight - 1);
    };
    return load(p, replace).then((d) => { settle(); return d; }, (e) => { settle(); throw e; });
  }, [load]);
  const userLoadRef = useRef(userLoad);
  /* One mirror, after every render. similarFor/stackFor are declared further down the
     file (the ◈ section and B3's); an effect body runs after the whole render has, so both
     are initialized by the time this line reads them -- the same reach paletteUpRef's own
     mirror effect makes for `palette`. */
  useEffect(() => {
    pageRef.current = page;
    loadRef.current = load;
    userLoadRef.current = userLoad;
    if (!navRef.current.inFlight && total != null) navRef.current.want = page;
    viewRef.current = { similar: similarFor, stack: stackFor, lb: lbIndex };
  });
  useEffect(() => {
    const onPop = () => {
      const popImage = readImage(window.location.search);
      setDetailsFor(popImage);
      // Back onto an address with no record closes Details, and the stack scope goes with it;
      // Back/Forward between two records keeps it (they are the same walk).
      if (!popImage) setDetailsStack(null);
      // B3: the open SERIES stack is addressable too, so Back closes it (or reopens
      // the one the entry it landed on had up) exactly like it does for Details. A
      // BATCH stack has no address (2026-09-07), so the address answering 'no series'
      // simply closes whatever stack was up -- which is the honest read of a Back that
      // was never told a batch was open.
      const popSid = readSeries(window.location.search);
      setStackFor(popSid ? { kind: "series", id: popSid } : null);
      const p = readPage(window.location.search);
      // Back/Forward is the owner's hand as surely as the pager is, and the address
      // already says p -- so the intent is p whether or not the grid needs a load to
      // catch up to it.
      navRef.current.want = p;
      if (p !== pageRef.current) userLoadRef.current(p, true);
      // Back/Forward steps PAGES, never sorts: an entry written before a sort or page-size
      // change still names the old one, so the address is put back to what the grid is
      // actually showing rather than left claiming a sort it isn't. (Like every other
      // filter, which never rode the address at all.)
      setUrl(viewPrefsRef.current, true);
    };
    window.addEventListener("popstate", onPop);
    return () => window.removeEventListener("popstate", onPop);
  }, []);
  /* And the address follows the grid the other way round: whenever the loaded
     page settles somewhere the URL doesn't say -- a filter/search/sort change or
     a finished generation resetting to 1, the Lightbox stepping across a page
     boundary -- mirror it with replaceState (no history entry; nobody navigated).
     The URL never claims a page the grid isn't showing. Waits for the first load
     to land (total != null) so a fresh ?page=3 visit isn't clobbered by the
     page-1 default while its request is still in flight. */
  useEffect(() => {
    if (loading || total == null) return;
    setUrl({ page }, true);
  }, [page, loading, total, setUrl]);
  /* Sort and page size ride the address the same way (2026-12-07): replaceState, because
     changing them is not a navigation (Back still steps pages, as it always has), and the
     mount's own values came FROM the address, so the first run writes nothing. */
  const viewPrefsRef = useRef({ sort: adv.sort, per_page: perPage });
  viewPrefsRef.current = { sort: adv.sort, per_page: perPage };
  useEffect(() => {
    setUrl({ sort: adv.sort, per_page: perPage }, true);
  }, [adv.sort, perPage, setUrl]);
  /* A user page change is a real navigation: pushState, then load -- through userLoad, so
     the intent is on the record before the request even leaves and a completion landing
     mid-flight cannot mistake the page he is leaving for the page he is on. */
  const goToPage = useCallback((p) => {
    setUrl({ page: p });
    userLoad(p, true);
  }, [setUrl, userLoad]);
  const filterByModel = useCallback((name) => {
    closeDetails();
    setAdv((old) => ({ ...old, model: name }));
  }, [closeDetails, setAdv]);
  /* The ?batch= library drill-down. Since 2026-09-07 this is NO LONGER what a batch
     CARD click does (see openBatch below) -- it is the Details record's own "View
     batch" chip (DetailsView.jsx, ImageDetailsMobile.jsx), which is a different verb:
     from one picture, show me the whole library filtered to its siblings. */
  const filterByBatch = useCallback((batch) => {
    closeDetails();
    setAdv((old) => ({ ...old, batch, series: "" }));
  }, [closeDetails, setAdv]);
  /* Open a SERIES stack -- a MODAL over the gallery (B3, Gallery Chrome Handoff,
     2026-09-04).

     It used to be the mirror of filterByBatch: push the sid into `adv.series` and
     let the whole library re-load as that series' members (#34 direction B's
     ?series= drill-down). That was a takeover -- the grid you were reading was
     replaced, and getting back meant finding Clear -- and the handoff retires it.
     The library is untouched now: same filters, same page, same scroll. The modal
     asks for the series itself (api.js's fetchSeriesStack) and Esc closes it, which
     is the whole of the way back.

     The address follows, so a stack is a place: ?series=<sid> alongside ?image= and
     ?page=. That sid has always been deterministic precisely so a bookmarked
     ?series= URL keeps resolving (moonglade_gallery.py, compute_series); until now
     nothing on this side ever read it back.

     `adv.series` itself is deliberately left in place and still rides every listing
     request -- the CSV export writes it, and it is the parameter this modal's own
     fetch uses. What went away is the one caller that SET it from a click.

     2026-09-07 (owner) extends that ruling to the OTHER stack kind. A batch card
     still did the thing B3 retired -- filterByBatch, the whole library re-loaded as
     ?batch=<task_id> -- and it opens the same modal now, "separately tagged so you
     know what you're looking at, batch or series". So this state is the OPEN STACK,
     not the open series: { kind: "series" | "batch", id }. Only the series kind is
     addressable (?series=<sid>, the deterministic sid); a batch has no address of
     its own, so opening one writes no history and Back simply closes it. */
  const [stackFor, setStackFor] = useState(() => {
    const sid = readSeries(window.location.search);
    return sid ? { kind: "series", id: sid } : null;
  });
  const openSeries = useCallback((sid) => {
    closeDetails();
    setLbIndex(null);
    setUrl({ series: sid });
    setStackFor({ kind: "series", id: sid });
  }, [closeDetails, setUrl]);
  const openBatch = useCallback((taskId) => {
    closeDetails();
    setLbIndex(null);
    setStackFor({ kind: "batch", id: taskId });
  }, [closeDetails]);
  const closeStack = useCallback(() => {
    setUrl({ series: null });   // a no-op for a batch: setUrl skips a write that changes nothing
    setStackFor(null);
  }, [setUrl]);
  /* Opening a picture from inside the stack is ONE navigation, so it must leave ONE
     history entry. It used to be closeStack() then openDetails(): two setUrl calls,
     two pushStates, and a middle entry -- the bare library with neither the stack nor
     the record -- that the owner never saw and that Back landed on. The address is
     written ONCE here, with both keys in the same patch (buildUrl takes a multi-key
     patch and only touches the keys it is handed); the two verbs then run for their
     STATE work, and their own setUrl calls fall through setUrl's already-matches
     guard because the address is by then exactly what they would have written. So
     Back from the record goes straight to the stack that was open. */
  const openDetailsFromStack = useCallback((mid) => {
    setUrl({ series: null, image: mid });
    /* The record counts and steps inside THIS stack (detailsStack, above): its series id for a
       series stack, its task id for a batch stack. Read off stackFor before closeStack() clears it. */
    const scope = detailStackOf(stackFor);
    closeStack();
    setDetailsStack(scope);
    openDetails(mid);
  }, [setUrl, closeStack, openDetails, stackFor]);

  /* Generation completions refresh the credits chip -- and the library, but only from
     the perch where refreshing it moves nothing (see THE POLICY below).
     THREE channels, because there are three producers:
     - mg-gen-done: our own image submit path (useGenerate);
     - mg-submit:   the SHARED video drawer accepting a task;
     - mg-result:   that drawer finishing, which is when credits actually moved.
     The same submit/result pair also ticks the shell's live-run counter.
     NO Jobs.register here (2026-08-23). This listener used to be what registered a
     video with the Job Tracker, which quietly made tracking a property of WHICH SHELL
     the drawer happened to be mounted in -- and AppMobile.jsx had no such listener at
     all, so a video started from the phone never reached /api/jobs, the Activity tray or
     the orphan sweep. The drawer now submits through gen/submitTask.js, whose Jobs.track
     registers on the way past; registration belongs to the submit road, not the shell.
     (The phone grew a completion listener of its own on 2026-09-05 -- announce-only, the
     same policy, still no Jobs.register. See AppMobile.jsx.) */
  /* THE POLICY (owner, 2026-09-05): nothing moves the owner's view of the library except
     his own hands -- a finished generation announces itself, it never restacks the grid
     under a reader. */
  useEffect(() => {
    const refresh = () => {
      fetchAccount().then(setAccount);
      /* Page 1 is the default perch, and refreshing THERE moves nothing: same page, same
         address, the new picture simply arrives at the top -- the living-library behaviour
         this handler was born for. Anywhere deeper the grid, the page, the URL and the
         scroll are left exactly as they are; the completion toast (notify/jobsStore.js's
         done transition) and the Activity row -- whose thumbnail opens the new record
         through the mg-open-details bus below -- are the announcement instead.
         The perch is read off what the owner ASKED for, not off the page the shell has
         settled on: while a page of his own is still in the air it is his answer that must
         land, and the page he is leaving is not the perch. See navRef above. */
      const nav = navRef.current;
      if (nav.inFlight || nav.want !== 1) return;
      /* ...and not even at the perch while a surface with an untouched-library contract is
         up: the ◈ lookalikes, the stack modal, or the full-screen viewer -- which reads
         `items` by INDEX, so a swap at page 1 slides a different picture under the one
         being looked at. See viewRef above. */
      const view = viewRef.current;
      if (view.similar || view.stack || view.lb != null) return;
      load(1, true).then((data) => {
        // undefined = a newer request superseded this one (useLibrary's reqSeq guard).
        if (data) pruneSelected(setSelected, data.items);
      });
    };
    // mg-gen-done also nudges the Folio of Honors to check-and-celebrate any newly
    // earned achievement -- this is the only "a real action just completed" hook Ach
    // has outside a hard page load, so it belongs here alongside the grid/account
    // refresh. Guarded like window.Toast/window.Jobs elsewhere in this file.
    const onGenDone = () => { refresh(); if (window.Ach) window.Ach.check(); };
    const onSubmit = () => {
      setRunning((r) => ({ ...r, count: r.count + 1 }));
    };
    const onResult = () => {
      refresh();
      if (window.JobsCard) window.JobsCard.refresh();
      setRunning((r) => ({ ...r, count: Math.max(0, r.count - 1) }));
    };
    window.addEventListener("mg-gen-done", onGenDone);
    document.addEventListener("mg-submit", onSubmit);
    document.addEventListener("mg-result", onResult);
    return () => {
      window.removeEventListener("mg-gen-done", onGenDone);
      document.removeEventListener("mg-submit", onSubmit);
      document.removeEventListener("mg-result", onResult);
    };
    // [load], not the missing dep array it had. With no array at all this effect tore down
    // and re-added three global listeners on EVERY render of the shell -- an overlay
    // opening, a star being clicked -- purely to keep `load` fresh in the closure. `load`
    // is the only value here that ever changes identity (useLibrary's useCallback, keyed to
    // the filters); fetchAccount is a module import and setAccount/setRunning are setState
    // functions, all three permanently stable. So the listeners are now re-bound exactly
    // when the closure would otherwise go stale, which is the behaviour the missing array
    // was buying at the cost of doing it always.
  }, [load]);

  /* Two thumbnail links live outside this component's own tree (the notify system's
     ActivityTray and the shared VideoDrawer, both portaled/deeply nested with no direct
     prop path to openDetails) and used to be bare <a href="/next?image=..."> anchors --
     a REAL full-page navigation on click, the one path in the app that never got the
     preventDefault+SPA-navigate treatment every other Details link already has. Found
     live (owner, 2026-08-09): a finished job's thumbnail took him to a blank page. Fixed
     at the source in both components (they now dispatch this event instead of navigating);
     this listener is what actually opens Details for it, same bus pattern as mg-submit/
     mg-result above. */
  useEffect(() => {
    const onOpenDetails = (e) => {
      const mid = e.detail && e.detail.mid;
      if (mid) openDetails(mid);
    };
    document.addEventListener("mg-open-details", onOpenDetails);
    return () => document.removeEventListener("mg-open-details", onOpenDetails);
  }, []);

  useEffect(() => { fetchAccount().then(setAccount); }, []);

  /* The key-sequence cast, and its touch form: moments/starfallTrigger.js (the reasons live
     there). One install per shell -- this one and the phone's. */
  useEffect(() => installStarfallTrigger(), []);

  /* OPEN THE CONTROL PANEL ON A TAB (the key-turn moment's button, notify/panelRequest.js).
     This shell HAS a panel, so it claims the page-level request and opens its overlay on
     the tab asked for -- and it honours a request carried over from a shell that has none
     (the Loom), once, on boot. The panel itself holds a requested tab until its own
     achievements read has landed (ControlPanelOverlay). */
  const [panelTab, setPanelTab] = useState(null);   // {tab, n}: the tab the panel is opened on
  useEffect(() => {
    const open = (tab) => {
      if (!tab) return;
      setPanelTab({ tab, n: Date.now() });
      setOverlay("panel");
    };
    const onRequest = (e) => {
      e.preventDefault();                    // claimed: this shell opens it
      open(e.detail && e.detail.tab);
    };
    window.addEventListener(OPEN_PANEL_EVENT, onRequest);
    open(takeCarriedPanelTab());
    return () => window.removeEventListener(OPEN_PANEL_EVENT, onRequest);
  }, []);
  /* ONE TIDY PLACE (owner pick 2026-11-19, round 2 option B): duplicates, stray files and
     broken files live in the Control Panel's Tidy tab. Health's Duplicates / Reclaimable /
     Missing files tiles open it, and so does every door into the Broken files list -- Health's
     problem tiles and a fix run's Activity row (lib/brokenFilesNav.js); the list scrolls to
     its section and picks the chip it was asked for. */
  const openTidy = useCallback(() => {
    setPanelTab({ tab: "tidy", n: Date.now() });
    setOverlay("panel");
  }, []);
  useEffect(() => registerBrokenFilesOpener(openTidy), [openTidy]);

  /* ---- bulk Actions: the classic flows, confirm texts verbatim ---- */
  const selIds = [...selected];
  /* THE ONE MUTATION SEAM. Every bulk action here funnels through it, and so do the two
     overlays that change the library from outside this list (ImportOverlay's onImported,
     DuplicateReviewOverlay's onResolved). So it is also where the shared read cache
     (hooks/swrCache.js) is purged: the overlays paint from last-known data on reopen, and
     "last known" has to stop meaning "before the thing you just did". Five families, each
     because a mutation here really can change it -- My Art's totals, the per-image records,
     the achievement roster (collecting/deleting moves metrics), the Health walk, and the
     library pages themselves. A purge only DROPS cached reads; it fetches nothing. */
  const afterMutation = async () => {
    invalidate(["/api/your-art", "/api/myart/items", DETAIL_PREFIX,
                "/api/achievements", "/api/health", LIBRARY]);
    setSelected(new Set());
    load(1, true);
    const c = await fetchCollections();
    if (c) setCollections(c);
  };
  const actions = {
    addCollection: async () => {
      const name = window.prompt(
        "Add " + selIds.length + " image(s) to which collection? (a name; files are NOT moved)");
      if (name === null || !name.trim()) return;
      const d = await apiPost("/api/collection",
        { action: "add", collection: name.trim(), media_ids: selIds });
      if (d.error) { window.alert(d.error); return; }
      afterMutation();
    },
    removeCollection: async (name) => {
      if (!name) return;
      if (!window.confirm(
        "Remove " + selIds.length + " item(s) from the collection “" + name + "”?\n\n" +
        "Only the collection label is removed — no files are deleted and nothing leaves your PixAI account.")) return;
      const d = await apiPost("/api/collection",
        { action: "remove", collection: name, media_ids: selIds });
      if (d.error) { window.alert(d.error); return; }
      afterMutation();
    },
    sendCast: async () => {
      // cast is images -- videos are filtered out, unknown ids resolved like the classic
      const known = new Map(items.map((it) => [it.media_id, it.is_video]));
      const vids = await resolveVideoIds(selIds, known);
      const keep = selIds.filter((mid) => !vids.has(mid));
      if (!keep.length) return;
      setSelected(new Set()); // selection is consumed into the Loom cast
      window.location.href = "/loom?cast=" + encodeURIComponent(keep.join(","));
    },
    // Session P (P5): "as shots, in order" -- the selection in the order of the collection in
    // view (a hand-picked one's manual order; a smart one's matches, oldest first), else oldest
    // first; videos left out; past the cap, refused with the cap named. Navigation only.
    sendShots: async () => {
      const r = await planShotsSend({ ids: selIds, collection: shelf || "" });
      if (!r.ok) { if (window.Toast) window.Toast.show({ kind: "err", title: "Not sent to The Loom", msg: r.error }); else window.alert(r.error); return; }
      setSelected(new Set());
      window.location.href = r.href;
    },
    // Native React overlay + native print (window.print(), scoped by @media
    // print) -- NOT a hand-off to the classic /contact-sheet page. That route
    // stays for classic's own use only; the new front door never opens it.
    printSheet: () => openContactSheet(selIds),
    // Advanced flyout's "⎙ Contact sheet" -- prints the current collection
    // view rather than an explicit selection; falls back to /api/contact-
    // sheet's own "Recent" default when not viewing a collection.
    printCollection: () => openContactSheet(null, shelf),
    // Saved-views WRITE + filtered CSV export both serialize the view the FLYOUT shows.
    // The flyout drafts the advanced filters locally and only commits them on Apply, so
    // Save/Export must serialize the DRAFT adv (passed in), NOT App's committed `adv` --
    // otherwise setting a filter and hitting Save without Apply silently saves the old
    // state (2026-08-07 port review). q/media/shelf/perPage aren't drafted in the flyout,
    // so those come from App's applied state. `style`: "library" (round-trips via
    // parsePresetQuery) or "export" (from_year/from_month, what _filters_from_args reads).
    buildViewQuery: (draftAdv, style) =>
      filterQueryString({ applied, media, shelf, adv: draftAdv || adv, perPage }, style),
    // Both carry the page's CSRF token: the saved-views store refuses a write without it.
    saveView: (name, query) => apiPost("/api/view-presets", { name, query, csrf: boot.csrf || "" }),
    deleteView: (name) => apiPost("/api/view-presets", { delete: name, csrf: boot.csrf || "" }),
    downloadZip: () => downloadZipForm(selIds),
    replacePrompt: async () => {
      const find = window.prompt(
        "Find this text in the prompts of " + selIds.length + " selected image(s):");
      if (find === null || find === "") return;
      const repl = window.prompt('Replace "' + find + '" with: (leave blank to delete it)');
      if (repl === null) return;
      if (!window.confirm('Replace "' + find + '" with "' + repl + '" across ' +
        selIds.length + " prompt(s)? This edits catalog.db.")) return;
      const d = await apiPost("/api/replace-prompts",
        { find, replace: repl, media_ids: selIds });
      if (d.error) { window.alert(d.error); return; }
      afterMutation();
    },
    deleteLocal: async () => {
      if (!window.confirm(
        "Remove " + selIds.length + " image" + (selIds.length !== 1 ? "s" : "") +
        " from the local catalog? Files move to the _deleted/ folder (recoverable); the cloud task is untouched.")) return;
      const d = await apiPost("/api/delete-local", { media_ids: selIds });
      if (d.error) { window.alert(d.error); return; }
      afterMutation();
    },
    deleteCloud: async (ids) => {
      // The typed gate, unchanged: the preview makes the consequence visible,
      // it does not replace the guard.
      const typed = window.prompt("This permanently deletes from PixAI. Type DELETE to confirm:");
      if (typed !== "DELETE") { window.alert("Cancelled."); return; }
      const d = await apiPost("/api/delete-tasks", { media_ids: ids, confirm: "DELETE" });
      if (d.error) { window.alert(d.error); return; }
      afterMutation();
    },
  };

  // Contest "☆ Shortlist" -- re-implements the classic contest-shortlist branch
  // (2026-08-02) on the React Contests overlay: stage the gallery's current
  // selection into a collection named for the contest. Reuses the exact same
  // /collection-add plumbing addCollection uses, just with the name pre-filled
  // from the contest's title + end date. No new backend (same as the classic
  // version -- zero new surface).
  const shortlistContest = async (contest) => {
    if (!selIds.length) {
      window.alert("Select one or more images in the gallery first (check the boxes), "
        + "then open Contests and click Shortlist.");
      return;
    }
    const ends = contest.end_at ? " (ends " + String(contest.end_at).slice(0, 10) + ")" : "";
    const suggested = "Contest: " + (contest.title || "(untitled)") + ends;
    const name = window.prompt("Add " + selIds.length + " image(s) to which collection?", suggested);
    if (name === null || !name.trim()) return;
    const d = await apiPost("/api/collection",
      { action: "add", collection: name.trim(), media_ids: selIds });
    if (d.error) { window.alert(d.error); return; }
    afterMutation();
  };

  /* ======================= CURATION (Session N, wave 5) =============================
     Handoff: Curation Handoff.dc.html (moonglade-internal/design/handoff-2026-09-04), notes
     in design/notes/curation/NOTES.md. Everything here is the LOCAL catalog: smart
     collections are saved searches, the mark / tags / note never leave it, and nothing on this
     surface reaches PixAI.

     useCurate owns the server answers -- the honest count and the per-picture Undo -- and the
     toast; the verbs below are what the bulk bar, the rating keys, the palette and the
     collections manager call. ---------------------------------------------------------- */
  const curate = useCurate({ csrf: boot.csrf || "", setItems });

  const openCollectionsManager = useCallback(() => setOverlay("collections"), []);
  /* Session P (P6): the manual-order editor for one hand-picked collection -- opened from the
     manager's row slot ("Order") and from the collection view's Manual sort. It rides the
     manager's layer, drawn after it. Saving a new order reloads the view when it is showing
     that collection in its manual order. */
  const [orderFor, setOrderFor] = useState("");
  const closeOrder = useCallback(() => {
    setOrderFor("");
    invalidate([LIBRARY]);
    if (shelf && lib.adv && lib.adv.sort === "manual") load(1, true);
  }, [shelf, lib.adv, load]);
  const orderSlot = useCallback((c) => (
    <button type="button" className="mgco-slotbtn" title={"Put “" + c.name + "” in your own order"}
      onClick={() => setOrderFor(c.name)}>{"⇅ Order"}</button>
  ), []);
  /* The manager tells the shell what moved. The open collection follows its own rename, falls
     back to the target when it was merged away, and goes back to the whole library when it was
     deleted; a merge INTO the open collection reloads it so the newcomers show. */
  const onCollectionsChanged = useCallback(async (chg) => {
    await refreshCollections();
    invalidate([LIBRARY]);
    if (chg.renamed && shelf === chg.renamed.from) applyAdvanced({ shelf: chg.renamed.to });
    else if (chg.merged && chg.merged.others.indexOf(shelf) >= 0) applyAdvanced({ shelf: chg.merged.target });
    else if (chg.merged && chg.merged.target === shelf) load(1, true);
    else if (chg.deleted && shelf === chg.deleted) applyAdvanced({ shelf: "" });
  }, [refreshCollections, shelf, applyAdvanced, load]);

  /* N1: "Save as smart collection" stores the search in the field as a query and opens the
     new collection. Nothing is stored about which pictures match. */
  const say = curate.say;
  const saveSmart = useCallback(async (query) => {
    const d = await manageCollections(boot.csrf || "", { action: "smart", query });
    if (d.error) { say(d.error, null, "peach"); return; }
    await refreshCollections();
    setEditingSmart("");
    applyAdvanced({ shelf: d.name, q: "" });
    say("Saved \u201c" + d.name + "\u201d \u27f3. It updates as you make and mark pictures.");
  }, [boot.csrf, say, refreshCollections, applyAdvanced]);
  const saveSmartOver = useCallback(async (name, query) => {
    const d = await manageCollections(boot.csrf || "", { action: "smart", query, replace: name });
    if (d.error) { say(d.error, null, "peach"); return; }
    await refreshCollections();
    setEditingSmart("");
    applyAdvanced({ shelf: d.name, q: "" });
    say("Updated \u201c" + d.name + "\u201d \u27f3 with the new search.");
  }, [boot.csrf, say, refreshCollections, applyAdvanced]);
  // opening a smart collection IS running its query; this runs it again
  const refreshSmart = useCallback(() => {
    invalidate([LIBRARY]);
    userLoad(1, true);
    refreshCollections();
  }, [userLoad, refreshCollections]);
  useEffect(() => { if (shelf && editingSmart) setEditingSmart(""); }, [shelf]); // eslint-disable-line react-hooks/exhaustive-deps
  /* WHAT "SAVE" SAVES: the whole view as a search -- the field's text plus every chip and
     flyout filter that has an operator (curationCore.composeSmartQuery) -- so a smart
     collection matches what was on screen, not just what was typed. `applied` is what the grid
     is showing (the draft strip); `query` is what is typed now (the edit strip). A smart
     collection open as the shelf is its own query, so it contributes no collection: term. */
  const composeView = (text) => composeSmartQuery({
    q: text, media, shelf: isSmartShelf ? "" : shelf, adv,
  });
  const draftQuery = composeView(applied);

  /* N5/N4: rate any set of pictures. A flash confirms on each target; more than one gets the
     honest-count toast with Undo, one is quiet. */
  const rateTargets = useCallback((ids, n, openId) => {
    flashRating(ids, n, openId);
    return curate.apply(ids, { rating: n }, ids.length > 1);
  }, [curate.apply]);   // eslint-disable-line react-hooks/exhaustive-deps

  const bulk = {
    star: (n) => rateTargets(selIds, n, null),
    tag: (raw) => {
      const chk = checkTag(raw, []);
      if (!chk.ok) { say(chk.error, null, "peach"); return; }
      curate.apply(selIds, { add_tag: chk.tag }, true);
    },
    keeper: () => curate.apply(selIds, { mark: "keeper" }, true),
    reject: () => curate.apply(selIds, { mark: "reject" }, true),
    addTo: async (name) => {
      const d = await apiPost("/api/collection", { action: "add", collection: name, media_ids: selIds });
      if (d.error) { say(d.error, null, "peach"); return; }
      invalidate([LIBRARY]);
      say(addedSummary(d.count || 0, name, selIds.length));
    },
  };

  const rate = useCallback(async (mid, value) => {
    // optimistic; the server clamps 0-5 and answers the stored value
    setItems((old) => old.map((it) => (it.media_id === mid ? { ...it, rating: value } : it)));
    try {
      await rateImage(mid, value);
    } catch {
      /* a failed rate leaves the optimistic value; the next load corrects it */
    }
  }, [setItems]);

  /* Lightbox "Edit"/"To Video" -> the dock, matching classic's
     lbEdit()/lbVideo() (close the lightbox, then open the dock already on
     the right tab with the source loaded). genRequest is a one-shot
     instruction: a fresh object (nonce included) every time, so asking for
     the SAME image twice in a row still re-fires the drawer's effect. */
  const [genRequest, setGenRequest] = useState(null);
  const requestEdit = (mid) => {
    setLbIndex(null);
    openDock();
    setGenRequest({ tab: "edit", mid, nonce: Math.random() });
  };
  const requestVideo = (mid, thumb) => {
    setLbIndex(null);
    openDock();
    setGenRequest({ tab: "video", mid, thumb, nonce: Math.random() });
  };
  /* Remix (issue #4): the picture's FULL recipe -- prompt/negative/size/steps/
     cfg/seed/model, and LoRAs by exact version id -- prefilled into the Image
     tab. Prefill only; generating stays a human click. */
  const requestRemix = (mid) => {
    setLbIndex(null);
    openDock();
    setGenRequest({ tab: "remix", mid, nonce: Math.random() });
  };
  /* "Edit with Tsubaki" (Session H decision 2): the Image tab on Tsubaki.3 with this picture in
     context slot 1 and the prompt seeded "Use @image1 …". The same one-shot genRequest shape
     as Edit / Video / Remix; the picture's size rides along for the dock's Auto frame. Prefill
     only -- the owner presses Generate. */
  const requestTsubaki = (mid) => {
    const it = items.find((x) => x.media_id === mid) || {};
    setLbIndex(null);
    openDock();
    setGenRequest({ tab: "tsubaki", mid, thumb: it.thumb || "/thumbs/" + mid + ".jpg",
      w: Number(it.w) || 0, h: Number(it.h) || 0, nonce: Math.random() });
  };
  /* "↻ Again — new seed" (the palette's R / its On-this-image row). Owner ruling,
     2026-08-31: SEND TO REMIX, NO INSTANT SPEND. This is the SAME shipped Remix path
     above -- the picture's full recipe prefilled into the composer -- with one field
     changed, a freshly rolled seed, so the next Generate is a different draw of the same
     idea. It opens the dock and stops there; the human presses Generate. Nothing in the
     palette ever submits a generation. */
  const requestAgain = (mid) => {
    setLbIndex(null);
    openDock();
    setGenRequest({ tab: "remix", mid, newSeed: true, nonce: Math.random() });
  };
  /* Bridge §5: a scene picked in the "✦ AI Tools" nav modal -- close the modal, open the dock,
     and hand the drawer the picked scene so it lands on its scene generator. Same one-shot
     genRequest shape as the Edit/Video/Remix hand-offs (a fresh nonce re-fires for the same
     scene twice). */
  const requestScene = (scene) => {
    setOverlay(null);
    openDock();
    setGenRequest({ tab: "scene", scene, nonce: Math.random() });
  };
  /* Train a LoRA's "Use" (Training Handoff 5c): a trained LoRA into the dock -- close the
     overlay, open the dock on the Image tab and add the LoRA there, the same one-shot genRequest
     shape. Adding a LoRA is a pick, never a submit. */
  const requestLora = (lora) => {
    setOverlay(null);
    openDock();
    setGenRequest({ tab: "lora", lora, nonce: Math.random() });
  };

  // Grid right-click context menu (the 5 classic actions; owner picked all five).
  const [ctxMenu, setCtxMenu] = useState(null);     // {mid, thumb, x, y} | null
  const [similarFor, setSimilarFor] = useState(null); // media_id | null
  const openContextMenu = useCallback(
    (mid, thumb, x, y, isVideo) => setCtxMenu({ mid, thumb, x, y, isVideo }), []);
  const ctxActions = {
    onEdit: requestEdit,
    onVideo: requestVideo,
    onRemix: requestRemix,
    onTsubaki: requestTsubaki,
    // B2: the right-click row is a ◈ door like the other three, so it calls the SAME
    // verb rather than setting the state itself -- it used to be the one entry point
    // that skipped showSimilar's "close whatever is open first" step.
    onSimilar: (mid) => showSimilar(mid),
    onCopyId: (mid) => { try { navigator.clipboard.writeText(String(mid)); } catch { /* no-op */ } },
    onDetails: openDetails,
    // #28: rebuild a video's poster straight from the grid (the menu gates this on
    // target.isVideo). Same route + toast as Image Details' "Rebuild poster" button.
    onRebuildPoster: (mid) => rebuildPoster(mid).then((d) => {
      if (window.Toast) window.Toast.show(d && d.ok
        ? { kind: "ok", title: "Poster rebuilt" }
        : { kind: "err", title: "Couldn't rebuild the poster", msg: (d && d.error) || "" });
    }),
  };
  /* ◈ SIMILAR, ONE SYSTEM (B2, Gallery Chrome Handoff, 2026-09-04).

     FOUR DOORS, ONE VERB. The ◈ on a hovered grid tile, the ◈ Similar chip in the
     lightbox's action row, the ◈ Find similar row in the right-click menu, and the
     ◈ door on the Details record's related strip all call THIS. There is no second
     similarity code path in the app, and the mark is the same everywhere so the four
     read as one control rather than four cousins.

     ONE RESULT STATE. It is not a modal any more. The viewer and the record close,
     the ◈ token appears in the library bar carrying the source picture's own thumb,
     and the lookalikes take the grid's place underneath it. No library STATE is
     touched -- not the query, not the filters, not the page -- so ✕ on the token or
     Escape restores the previous view EXACTLY. The one thing "never disturbed it"
     does not cover is the scroll offset, which the browser clamps against the
     shorter results document; that is saved and put back below, and the two
     together are what "exactly" means. (Lightbox.dc.html:354 sends Similar to the
     gallery and Image Details.dc.html:127-140 keeps only the inline strip in the
     record; the refit had both stacking a modal on the open surface -- "Where the
     Refit Broke" #6. B2 finishes that repair by removing the modal itself.)

     The fetch lives here rather than in the results component because two surfaces
     read it: the results grid, and the library bar's match count beside the token.

     useCallback with a dependency list of one STABLE callback, because since B2 this
     is also a <Grid> prop and Grid is memoized -- a fresh identity per render would
     defeat that memo before it did anything (the same reasoning openDetails and the
     filterBy* pair carry). The old body branched on `detailsFor` before closing the
     record, which would have put a changing value in the deps; closeDetails is safe
     to call with no record open (setUrl no-ops when the address is already right,
     setDetailsFor(null) on null is a no-op), so the branch was doing nothing the
     unconditional call doesn't. */
  /* "RESTORES THE PREVIOUS VIEW EXACTLY" INCLUDES WHERE YOU WERE ON THE PAGE.
     The results take the grid's place inside the SAME <main>, and a lookalike set
     (48 tiles at most, often far fewer) is shorter than the library page it
     replaces -- so the browser clamps the scroll offset to the shorter document
     the moment the swap commits, and the number is gone before any dismiss path
     can read it. Nothing about the library moved, but the place in it did. So the
     offset is saved on the way IN and put back on the way OUT.

     It is the WINDOW's offset, not <main>'s: .mgx-main sets position/z-index only
     (shell.css) -- the document is the scroller for masonry/grid/hero, which is
     why Grid's own page-flip calls window.scrollTo. A body-overflow scroll lock
     (useScrollLock, for a Details/lightbox layer above) leaves window.scrollY
     reading the library's real offset, so entering Similar from those surfaces
     saves the right number too.

     ONLY THE FIRST ENTRY SAVES. Chaining ◈ from inside the results re-anchors the
     set on a new picture without the library having moved, so a second save would
     overwrite the library position with the (clamped) similar-view one. The null
     sentinel is the "we are not in Similar" state; 0 is a real saved offset. */
  const libScrollRef = useRef(null);
  const showSimilar = useCallback((mid) => {
    if (libScrollRef.current === null) libScrollRef.current = window.scrollY || 0;
    setLbIndex(null);
    closeDetails();
    setStackFor(null);
    setSimilarFor(mid);
  }, [closeDetails]);
  /* The other half, on EVERY dismiss path -- the token's ✕, Escape, and the empty
     state's "Back to the library" all land here, because they all clear the one
     state. Layout effect: the grid is back in the DOM and measured, but the frame
     has not painted, so the library comes back already in place rather than
     visibly jumping. */
  useLayoutEffect(() => {
    if (similarFor) return;
    const y = libScrollRef.current;
    if (y === null) return;
    libScrollRef.current = null;
    window.scrollTo(0, y);
  }, [similarFor]);

  /* WHERE THE VIEWER PUTS YOU DOWN (owner, 2026-09-07).

     "Land on the picture you were viewing; if it is off-page -- the viewer stepped onto
     another page -- the top of its page." A refinement of "the library stands still"
     (2026-09-05), not a hole in it: closing the viewer is the owner's own hands, and the
     view handed back was WRONG before this. The viewer's ← / → past either end of a page
     rolls to the next one through userLoad (Lightbox.jsx's step), which is a real,
     recorded page change -- so the grid re-rendered as page 8 under the offset he had on
     page 7 and dropped him in the middle of a page he had never seen.

     WHY THE SNAPSHOT IS TAKEN IN THE CLOSE HANDLER and not on the lbIndex -> null
     transition: five other paths clear lbIndex and go somewhere else entirely (Edit, To
     Video, Similar -- which does its own save/restore above -- Details, the deep-link
     reset). Only the viewer's own ✕/Esc means "put me back in the library".

     WHY A PASSIVE EFFECT and not the useLayoutEffect the Similar restore above uses:
     the viewer holds a body-overflow scroll lock (useScrollLock), and while it is on the
     viewport is not scrollable at all -- a scrollTo fired from the layout phase, before
     the unmounting Lightbox's passive teardown has released it, is simply swallowed. So
     this waits for the lock to lift, then measures, then moves. Once per close.

     The decision itself is lib/viewerLanding.js, with no DOM in it. */
  const lbLandRef = useRef(null);       // { openPage, page, mediaId } while the viewer is up
  const lbLandPending = useRef(null);   // the snapshot the close handler hands to the effect
  useEffect(() => {
    if (lbIndex == null) { lbLandRef.current = null; return; }
    const it = items[lbIndex];
    const prev = lbLandRef.current;
    lbLandRef.current = {
      // The page it OPENED on, kept across every step: two steps forward and one back is
      // still the page he started on, and still not a page change.
      openPage: prev ? prev.openPage : page,
      page,
      mediaId: (it && it.media_id) || null,
    };
  }, [lbIndex, page, items]);

  const closeLightbox = useCallback(() => {
    lbLandPending.current = lbLandRef.current;
    setLbIndex(null);
  }, []);

  useEffect(() => {
    if (lbIndex != null) return;
    const snap = lbLandPending.current;
    if (!snap) return;
    lbLandPending.current = null;

    // Instant, never smooth: a close is not a journey. Asked for outright (2026-09-07,
    // correcting the same day's build, which copied Grid.jsx's feature test for the word
    // `instant` in the root element's style object. That test is ALWAYS false --
    // CSSStyleDeclaration carries one member per CSS PROPERTY, and `instant` is a VALUE of
    // scroll-behavior, not a property of its own -- so it always said "auto", which only
    // happens to be non-smooth while no stylesheet sets scroll-behavior: smooth on these
    // scrollers.) Every browser this app supports takes "instant"; one that did not would
    // fall back to "auto" on its own, which is the same answer the dead guard gave.
    const behavior = "instant";
    const chromeTop = () => {
      const v = parseFloat(getComputedStyle(document.documentElement)
        .getPropertyValue("--mgx-chrome-h"));
      return Number.isFinite(v) ? v : 0;    // the sticky header App publishes (grid.css:54)
    };
    const pageChanged = snap.page !== snap.openPage;
    let raf = 0, waited = 0;
    const run = () => {
      // Two reasons to wait a frame, both bounded at 20 so a close can never hang: the
      // lock is still on, or the card has not painted yet. The card wait is skipped when
      // the page changed -- the answer there is the top of the page, which needs no card,
      // and waiting for one that will never appear would cost a third of a second of
      // visible delay on the very case this whole thing exists to fix.
      if ((document.body.style.overflow === "hidden"
           || (!pageChanged && snap.mediaId && !cardFor(snap.mediaId))) && ++waited < 20) {
        raf = requestAnimationFrame(run);
        return;
      }
      const card = snap.mediaId ? cardFor(snap.mediaId) : null;
      const box = card ? card.getBoundingClientRect() : null;
      // The pane that holds the cards, not the window -- see cardScroller. "Already on
      // screen" is asked about THAT box: in Timeline a card can be well inside the window
      // and still below the fold of the pane it lives in.
      const scroller = cardScroller(card);
      const where = landingAfterViewer({
        pageChanged,
        cardTop: box ? box.top : null,
        cardBottom: box ? box.bottom : null,
        ...viewportOfScroller(scroller, {
          viewportTop: chromeTop(),
          viewportBottom: window.innerHeight || document.documentElement.clientHeight || 0,
        }),
      });
      // "top" moves the scroller itself; "card" rides the card's own scrollIntoView, whose
      // block:"nearest" scrolls that same pane and lets scroll-margin-top on .mgg-card
      // (grid.css:54) keep it clear of the sticky header, exactly as the grid's own
      // arrow-key focus does.
      landInScroller(where, { scroller, card, behavior });
    };
    run();
    return () => cancelAnimationFrame(raf);
  }, [lbIndex]);   // eslint-disable-line react-hooks/exhaustive-deps

  /* THE SAME PROMISE, ACROSS THE CROSSING (owner call 2, 2026-09-06).

     "← Gallery" now hands back the library's own address, so the page and the open picture
     come back on their own -- ?page= and ?image= are read at boot exactly as a bookmark's
     would be. What an address cannot carry is how far down the page you were, and that is
     the same "where you were" the Similar drill-down above already saves and puts back.
     So the crossing's snapshot carries it too (lib/loomCrossing.js), and this is the half
     that spends it.

     ONLY ON THE RETURN TRIP. document.referrer being the Loom is the whole gate -- an
     ordinary reload of the library still lands at the top, because making every reload
     restore its offset would be a new library-wide behaviour nobody asked for. Read once,
     at mount, before any navigation of our own can overwrite it.

     AND ONLY UNTIL THE OWNER'S OWN HANDS ARRIVE. The grid grows as thumbnails resolve, so
     one scrollTo on the first painted page usually lands short; it is re-asked across a
     few frames until the document is tall enough. Any real input -- wheel, touch, a key --
     ends it immediately and leaves the view exactly where he put it. That is the standing
     rule (DECISIONS.md, "The library stands still", 2026-09-05): the only thing allowed to
     move his view is him, and here he is the one who asked. */
  const loomReturnY = useRef(
    cameFromLoom(document.referrer, window.location.origin)
      ? readLibraryReturn(window.sessionStorage).scrollY : 0);
  useEffect(() => {
    const y = loomReturnY.current;
    if (!y || !items.length) return;
    loomReturnY.current = 0;         // one restore per load, whatever happens below
    let stopped = false, frames = 0, raf = 0;
    const stop = () => { stopped = true; };
    const step = () => {
      if (stopped) return;
      window.scrollTo(0, y);
      if (Math.abs((window.scrollY || 0) - y) > 2 && ++frames < 30) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    window.addEventListener("wheel", stop, { passive: true });
    window.addEventListener("touchstart", stop, { passive: true });
    window.addEventListener("keydown", stop);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("wheel", stop);
      window.removeEventListener("touchstart", stop);
      window.removeEventListener("keydown", stop);
    };
  }, [items.length]);   // eslint-disable-line react-hooks/exhaustive-deps

  const similar = useSimilar(similarFor);
  const similarSource = useMemo(() => {
    if (!similarFor) return null;
    const row = items.find((it) => it.media_id === similarFor);
    return { media_id: similarFor, thumb: (row && row.thumb) || ("/thumbs/" + encodeURIComponent(similarFor) + ".jpg") };
  }, [similarFor, items]);
  const similarToken = useMemo(() => (similarFor ? {
    mid: similarFor,
    thumb: similarSource.thumb,
    loading: similar.loading,
    count: similar.images.length,
  } : null), [similarFor, similarSource, similar.loading, similar.images.length]);
  /* Escape dismisses the ◈ token, at the same rung the Details record and the
     lightbox sit on: the surface under the pointer goes away and the library is
     back. Capture phase, and only when Similar is the top thing up -- the grid
     context menu and the series modal own their own Escape, and a nav overlay or
     the palette is a layer ABOVE this one. */
  useEffect(() => {
    if (!similarFor) return undefined;
    const onKey = (e) => {
      if (e.key !== "Escape") return;
      if (overlayRef.current || paletteUpRef.current || isPickerOpen() || isRecipesOpen()) return;
      e.stopPropagation();
      setSimilarFor(null);
    };
    window.addEventListener("keydown", onKey, true);
    return () => window.removeEventListener("keydown", onKey, true);
  }, [similarFor]);

  const dockActive = dockOpen && !dockClosing;

  /* ======================= THE COMMAND PALETTE (Ctrl/⌘ K) =====================
     Locked source: ../moonglade-internal/design/command-palette/ -- BRIEF.md (taxonomy),
     Command Palette.dc.html frames A-H (pixels), NOTES.md (the 2026-08-31 rulings).

     THE ONE RULE that shapes everything below (DC frame H): a command calls the SAME app
     function the mouse UI calls. Every `run` here is a reference to a verb this file
     already owns -- openOverlay, setLayout, setGroup, openDock, applyAdvanced, the
     ctxActions table, openPublish, claimModal.claim, requestAgain. There is no second
     code path for anything, so the palette can never drift from what the buttons do.
     The corollary is the absent-never-disabled rule: a row that cannot act is simply not
     built (no focused image -> no On-this-image group and no R; nothing claimable -> no
     Claim row; no collections -> no collection rows). ------------------------------- */

  /* Which picture the contextual group acts on, in precedence order: the Details record
     that is open, the Lightbox page being viewed, else the last grid card the keyboard or
     a click put focus on. The grid's own focus is DOM focus (Grid.jsx focuses the <figure>
     itself), and it is lost the moment the palette's input takes over -- so the card
     reports its media_id up here on focus and this remembers it, which is also what keeps
     the accent ring meaningful under the scrim in frame D. Cleared when the row leaves the
     page, so a filter change can't leave the palette acting on something invisible. */
  const [gridFocus, setGridFocus] = useState(null);
  useEffect(() => {
    if (gridFocus && !items.some((it) => it.media_id === gridFocus)) setGridFocus(null);
  }, [items, gridFocus]);
  const focusItem = useMemo(() => {
    const find = (mid) => items.find((it) => it.media_id === mid) || null;
    // Details can outlive the page its row was on (a bookmarked ?image= opens straight
    // into it), so fall back to a minimal stand-in rather than losing the whole group.
    if (detailsFor) return find(detailsFor) || { media_id: detailsFor, filename: "", is_video: false, thumb: "" };
    if (lbIndex != null && items[lbIndex]) return items[lbIndex];
    if (gridFocus) return find(gridFocus);
    return null;
  }, [detailsFor, lbIndex, items, gridFocus]);

  /* "Go to → Library": back to the plain grid. Closes whatever is stacked on top of it and
     nothing else -- it is a navigation, not a Clear (the filters and the page it was on are
     exactly where the owner left them). */
  const goLibrary = useCallback(() => {
    setOverlay(null);
    setLbIndex(null);
    setSimilarFor(null);
    setStackFor(null);
    if (dockStateRef.current.open) closeDock();
    setUrl({ image: null, series: null });
    setDetailsFor(null);
    setDetailsStack(null);
  }, [closeDock, setUrl]);

  /* "Jump to Search" (/). The library bar's field lives two components down inside the
     banner's hero band -- and that band is DISPLAY:NONE in slim mode, so a bare focus()
     would silently do nothing there. Un-slim first, then focus on the commit that renders
     it: the nonce+effect pair is what guarantees the field exists by the time we reach for
     it, rather than a guessed rAF. The cross-tree query is the same reach GenerateDrawer
     already makes for .mgx-hdr / .mgx-sep -- there is no programmatic focus seam on the
     LibraryBar today, and adding a ref chain through Banner for one keystroke would be a
     wider change than the keystroke is worth. */
  const [focusSearchAt, setFocusSearchAt] = useState(0);
  useEffect(() => {
    if (!focusSearchAt) return;
    const el = document.querySelector(".mgl-search input");
    if (el) { el.focus(); el.select(); }
  }, [focusSearchAt]);
  const jumpToSearch = useCallback(() => {
    goLibrary();
    setSlim(false);
    setFocusSearchAt((n) => n + 1);
  }, [goLibrary]); // eslint-disable-line react-hooks/exhaustive-deps

  /* "Show me ›" (the what's-new sheet, Session I 3c): open a surface this shell owns, with
     the same verbs its own buttons use. The Loom is a page of its own -- not claimed here,
     so helpStore navigates there. */
  useEffect(() => {
    const onSurface = (e) => {
      const s = e.detail && e.detail.surface;
      if (s === "gallery") { e.preventDefault(); goLibrary(); }
      else if (s === "dock") { e.preventDefault(); goLibrary(); openDock(); }
      else if (s === "folio" || s === "panel") { e.preventDefault(); setOverlay(s); }
    };
    window.addEventListener(OPEN_SURFACE_EVENT, onSurface);
    return () => window.removeEventListener(OPEN_SURFACE_EVENT, onSurface);
  }, [goLibrary, openDock]);

  /* The guide's page list, for the palette's Help group (Session I: "the palette's Help
     group lists the same hits" as Help's own search -- the same titles and headings, the
     same subsequence matcher). */
  const guideIndex = useGuideIndex();

  /* "Sync now" -- the Control Panel's own ↻ Sync now button, same route, same body
     (useControlPanel.runAction's sync case). Ruling, NOTES §2.2: while a job is already
     running the row STAYS and the refusal shows as the busy toast, in the server's own
     words (POST /api/panel/run answers 409 {"error": "a job is already running"}). */
  const syncNow = useCallback(async () => {
    const d = await apiPost("/api/panel/run", { action: "sync" });
    if (!window.Toast) return;
    if (d && d.error) {
      window.Toast.show({
        kind: d.http_status === 409 ? "" : "err",
        title: d.http_status === 409 ? "Already busy" : "Couldn't start the sync",
        msg: d.error,
      });
    } else {
      window.Toast.show({ kind: "ok", title: "Sync started", msg: "Progress rides the Control Panel's job console." });
    }
  }, []);

  /* THE TAXONOMY (BRIEF §2 + the NOTES §1 adds the owner cleared for the build). Group
     order is FIXED and never re-ranks (§8.4): Go to · Layout · Do · On this image · Help,
     with Recent folded in above by the hook when there is one. Glyphs are the app's own
     (§8.2, no new icon set); shortcut chips render only where a real global key exists
     (§8.3). Every id is stable, because Recent stores ids. */
  const claimable = account && Number(account.claim_credits) > 0 ? Number(account.claim_credits) : 0;
  // The Help row opens the sheet the hook owns, and the hook takes this very list -- so the
  // row reaches it through a ref rather than a circular dependency (the same render-time
  // ref hand-off useClaimModal.js uses for refreshAccount).
  const paletteRef = useRef(null);
  const commands = useMemo(() => {
    const list = [];
    const go = (id, icon, label, run, keys, hotkey) =>
      list.push({ id, group: "Go to", icon, label, run, keys: keys || [], hotkey });

    go("goto.library", "⌂", "Library", goLibrary, ["G", "L"], "g l");
    go("goto.loom", "▮", "Storyboard (the Loom)", () => { window.location.href = "/loom"; }, ["G", "S"], "g s");
    // The Panel's two doors wear ONE mark since the 2026-09-05 Glyph Ledger: this row
    // and the phone tab bar's Control tab (TabBarMobile.jsx) both draw the laptop-cog.
    // A gear before it -- which the app also spends on ordinary settings rows, so it
    // never said "the Panel" the way this does.
    go("goto.panel", <Icon name="panel" />, "Control Panel", () => openOverlay("panel"), ["G", "C"], "g c");
    // The four nav destinations NOTES §1 flagged as missing, cleared to ship 2026-08-31 --
    // each trivially removable at branch review. Glyphs are the app's own destination
    // marks (AppMobile's MENU_ITEMS table; Folio's is the banner's).
    go("goto.contests", <Icon name="medal" />, "Contests", () => openOverlay("contests"));
    go("goto.myart", <Icon name="chart" />, "My Art", () => openOverlay("myart"));
    go("goto.health", <Icon name="pulse" />, "Health", () => openOverlay("health"));
    go("goto.folio", <Icon name="folio" />, "Folio", () => openOverlay("folio"));
    // One row per collection from the LIVE list (already A-Z, case-insensitive, from
    // /api/collections via unique_collections). "Collection:" is matchable text like any
    // other label. No count sub: no route in this app reports a per-collection image
    // count, and inventing 40 count queries for a palette row is not a trade worth making.
    //
    // The books, since the 2026-09-05 post-audit rulings. These rows had borrowed ❖ --
    // which the same Ledger had just given to the Folio's "unlocks a skin" flag, so one
    // mark was naming two unrelated things a keystroke apart. ❖ means the skin flag and
    // nothing else now; a shelf of books means a collection.
    for (const name of collections || []) {
      list.push({
        id: "collection:" + name,
        group: "Go to",
        icon: <Icon name="collection" />,
        label: "Collection: " + name,
        run: () => { goLibrary(); applyAdvanced({ shelf: name }); },
        keys: [],
      });
    }
    // Smart collections (N1) open the same way, marked as saved searches.
    for (const c of smart) {
      list.push({
        id: "collection:" + c.name,
        group: "Go to",
        icon: <Icon name="collection" />,
        label: "Collection: " + c.name,
        sub: "smart \u27f3",
        run: () => { goLibrary(); applyAdvanced({ shelf: c.name }); },
        keys: [],
      });
    }

    // The layout picker's own modes and its own exact glyphs, active one marked with the
    // emerald ✓. §8.2's ruling is "the layout picker's exact glyphs", so these follow the
    // picker wherever it lives -- and since B1 (2026-09-04) it is SeparatorBar's
    // LAYOUT_CELLS, whose marks are ▤ masonry · ▦ grid · ▣ hero · ≡ timeline. Masonry and
    // grid swapped against the old tray row's, timeline took a lighter mark, and Hero's
    // ▧ became ▣ when it got its own cell back (2026-09-05) -- the palette follows the
    // picker rather than keeping a second, private mark for the same layout.
    for (const [key, label, glyph] of [
      ["masonry", "Masonry", "▤"], ["grid", "Grid", "▦"],
      ["hero", "Hero", "▣"], ["timeline", "Timeline", "≡"],
    ]) {
      list.push({
        id: "layout." + key, group: "Layout", icon: glyph, label,
        right: layout === key ? "✓" : "", keys: [],
        run: () => { goLibrary(); setLayout(key); },
      });
    }
    list.push({
      id: "layout.stack", group: "Layout", icon: "⧉", label: "Toggle Stack sessions",
      right: group === "series" ? "On" : "", rightKind: "pill", keys: [],
      run: () => { goLibrary(); setGroup(group !== "series"); },
    });

    list.push({
      id: "do.generate", group: "Do", icon: "✦", label: "New generation",
      sub: "Generate dock", keys: ["N"], hotkey: "n", run: openDock,
    });
    // Search wears the binoculars everywhere it appears (Glyph Ledger, owner: "All
    // search surfaces"), and this row is a door to the search field, so it follows.
    list.push({
      id: "do.search", group: "Do", icon: <Icon name="search" />, label: "Jump to Search",
      keys: ["/"], hotkey: "/", run: jumpToSearch,
    });
    list.push({ id: "do.sync", group: "Do", icon: "⟳", label: "Sync now", keys: [], run: syncNow });
    // N2: the collections manager.
    list.push({
      id: "do.collections", group: "Do", icon: <Icon name="collection" />, label: "Manage collections",
      keys: [], run: () => openOverlay("collections"),
    });
    // N5: "Rate 1-5". The row is the hotkeys' own listing (the keys are global and work with
    // the palette shut); typing "rate" also offers each rating as a row, aimed at the
    // selection, else the picture in focus -- absent while there is nothing to rate.
    list.push({
      id: "do.rate", group: "Do", icon: "\u2605", label: "Rate 1\u20135", sub: "0 clears",
      keys: ["1\u20135"],
      run: () => curate.say("Press 1\u20135 to rate the selection, the open picture or the one under the pointer. 0 clears."),
    });
    const rateIds = selected.size ? Array.from(selected) : focusItem ? [focusItem.media_id] : [];
    if (rateIds.length) {
      for (let n = 0; n <= 5; n++) {
        list.push({
          id: "do.rate." + n, group: "Do", icon: "\u2605",
          label: n ? "Rate \u2605" + n : "Clear rating",
          sub: rateIds.length > 1 ? rateIds.length + " pictures" : "",
          keys: [], queryOnly: true,
          run: () => rateTargets(rateIds, n, focusItem ? focusItem.media_id : null),
        });
      }
    }
    // K decision 1: the palette's "Browse recipes" opens the recipe picker at market size.
    list.push({
      id: "do.recipes", group: "Do", icon: "⁂", label: "Browse recipes", sub: "the recipe market",
      keys: [], run: () => openRecipes({ view: "picker", size: "market" }),
    });
    // Claimable credits: present ONLY while there are some, running the exact claim the
    // header pill runs (useClaimModal.claim -- POST /api/claim, then the account refetch
    // that drops claim_credits to 0 and takes this row away again).
    if (claimable) {
      list.push({
        id: "do.claim", group: "Do", icon: "◉",
        label: "Claim +" + claimable.toLocaleString() + " credits",
        keys: [], run: claimModal.claim,
      });
    }

    /* The contextual group -- present only while a picture is focused or open, absent
       otherwise (frame A is the absent case, D the present one). The header names its
       target in mono. The actions ARE the right-click set, reached through the same
       ctxActions table the menu itself calls, plus ☁ Publish (NOTES §1) through the same
       openPublish the Lightbox and Details chips use. */
    if (focusItem) {
      const mid = focusItem.media_id;
      const extra = focusItem.filename || shortId(mid);
      const img = (id, icon, label, run, extras) =>
        list.push({ id: "img." + id, group: "On this image", groupExtra: extra, icon, label, run, keys: [], ...(extras || {}) });
      img("again", "↻", "Again — new seed", () => requestAgain(mid), { keys: ["R"], hotkey: "r" });
      img("remix", "✱", "Remix", () => ctxActions.onRemix(mid));
      img("video", "▶", "Send to Video", () => ctxActions.onVideo(mid, focusItem.thumb));
      // ◈, matching every other Similar door since B2 (2026-09-04) -- the palette
      // mirrors the buttons, so it wears the buttons' mark.
      img("similar", "◈", "Find similar", () => showSimilar(mid));
      img("edit", "✎", "Edit", () => ctxActions.onEdit(mid));
      if (!focusItem.is_video) img("tsubaki", "✦", "Edit with Tsubaki", () => requestTsubaki(mid));
      img("details", "ⓘ", "Open details", () => ctxActions.onDetails(mid));
      img("copyid", "⎘", "Copy id", () => ctxActions.onCopyId(mid), { sub: shortId(mid) });
      img("publish", <Icon name="publish" />, "Publish", () => openPublish(mid));
    }

    /* Help (Session I decision 2): the guide itself on the ? key, the cheat-sheet a row
       away, and -- only against a typed query (queryOnly) -- every page and heading of the
       guide, which is exactly the set Help's own search covers. */
    list.push({
      id: "help.guide", group: "Help", icon: "?", label: "Open the guide",
      sub: "Help", keys: ["?"], run: () => openHelp(),
    });
    list.push({
      id: "help.keys", group: "Help", icon: "⌨", label: "Show keyboard shortcuts",
      keys: [], run: () => paletteRef.current && paletteRef.current.openSheet(),
    });
    for (const p of (guideIndex && guideIndex.pages) || []) {
      list.push({
        id: "help.page:" + p.slug, group: "Help", icon: "?", label: p.title, sub: "Guide",
        keys: [], queryOnly: true, run: () => openHelp({ slug: p.slug }),
      });
      for (const h of p.headings || []) {
        const anchor = githubSlug(h.text);
        list.push({
          id: "help.h:" + p.slug + "#" + anchor, group: "Help", icon: "?", label: h.text,
          sub: p.title, keys: [], queryOnly: true,
          run: () => openHelp({ slug: p.slug, anchor }),
        });
      }
    }
    return list;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [collections, smart, selected, layout, group, claimable, focusItem, goLibrary, jumpToSearch, syncNow,
      openDock, openOverlay, applyAdvanced, openPublish, guideIndex, rateTargets, curate.say]);

  const palette = useCommandPalette(commands);
  paletteRef.current = palette;
  // The Escape ladder guard App's own overlay closer reads (see that listener above).
  useEffect(() => { paletteUpRef.current = palette.open || palette.sheetOpen; });

  /* RATING HOTKEYS (Session N5). 1-5 rate and 0 clears. The target is the selection if there
     is one, otherwise the open Lightbox picture, otherwise the open record, otherwise the
     picture under the pointer; the keys are ignored while typing in a field and while any
     layer that owns the keyboard is up (an overlay, the palette, a menu, the guide). A gold
     flash confirms on each target, static under reduced motion. Several targets share the
     undo toast, one target stays quiet. The hover is read off the DOM's own :hover rather than
     tracked in state, because the grid is memoized and takes no per-pointer props. */
  const hotRef = useRef({});
  hotRef.current = {
    selIds,
    lbId: lbIndex != null && items[lbIndex] ? items[lbIndex].media_id : null,
    detailsFor,
    blocked: !!(overlay || ctxMenu || stackFor || claimModal.open || palette.active || palette.sheetActive),
  };
  useEffect(() => {
    const onKey = (e) => {
      const n = ratingFromKey(e);
      if (n == null || e.defaultPrevented || e.repeat) return;
      if (isTypingTarget(e.target) || isTypingTarget(document.activeElement)) return;
      const st = hotRef.current;
      if (st.blocked || isPickerOpen() || isRecipesOpen() || isMomentUp()
          || isHelpUp() || isAboutUp() || isWhatsNewUp()) return;
      const hoverEl = document.querySelector(".mgg-card:hover");
      const hoverId = hoverEl && !hoverEl.classList.contains("mgg-stack") ? hoverEl.getAttribute("data-id") : null;
      const t = pickHotkeyTargets({ selected: st.selIds, lightboxId: st.lbId, detailsId: st.detailsFor, hoverId });
      if (!t.ids.length) return;
      e.preventDefault();
      rateTargets(t.ids, n, st.lbId || st.detailsFor || null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [rateTargets]);

  /* Grid arrow-key navigation (#31, Refit #7) only while the grid is the top
     layer: no lightbox, no Details, no nav overlay, no dock, no context menu, no
     Similar view, no series stack, no palette -- each of those owns (or must not
     lose) the arrow keys. Arrows drive the PALETTE while it is open and the GRID
     while it is closed (BRIEF §6); the palette's own input would already swallow
     them, this is the explicit half of the same rule. `similarFor` is in the list
     for a second reason since B2: the grid isn't even mounted then. */
  const gridKeys = lbIndex == null && !detailsFor && !overlay && !ctxMenu
    && !similarFor && !stackFor && !dockActive && !claimModal.open
    && !palette.active && !palette.sheetActive;

  /* BUG FIX 2026-08-04: this object was previously an inline literal at
     DetailsView's own JSX call site. A fresh object every render meant a
     new reference every time regardless of whether any value inside it
     actually changed -- and useImageDetails.js's fetch effect depends on
     `advParams` by reference ([mediaId, advParams]), so it re-fired on
     every single render: setState -> re-render -> new advParams object ->
     effect fires again -> setState -> ... An infinite loop, hammering
     GET /api/detail/<mid> continuously and never settling out of
     `loading`, which is what actually produced the reported stuck-
     Loading/rapid-flash bug (reproduced live: ~1000 identical requests in
     a few seconds). useMemo keyed on the real underlying values fixes it --
     the reference only changes when a value inside it actually does. */
  const detailsAdvParams = useMemo(
    () => detailAdvParams({ applied, media, shelf, adv, stack: detailsStack }),
    [applied, media, shelf, adv.sort, adv.ratingMin, adv.model, adv.lora,
      adv.dateFrom, adv.dateTo, adv.source, adv.tag, adv.publishedOnly, adv.batch, adv.series,
      detailsStack]);

  return (
    <div className="app">
      {/* Banner + separator ride together in one sticky band. The old
          collapsing-sticky mg-head is retired: hero/slim is now an explicit
          state, toggled from the separator bar. */}
      <header className="mgx-hdr" ref={headerRef}>
        <Banner
          boot={boot}
          slim={slim}
          running={running}
          dockOpen={dockActive}
          onToggleDock={toggleDock}
          onFolio={() => openOverlay("folio")}
          /* NOT memoized, deliberately (2026-09-04 perf pass). React.memo pays only where
             the props can be made referentially stable, and two of LibraryBar's cannot be
             without a wider refactor than this pass: `lib` is the whole useLibrary()
             return, a fresh object every render by construction, and `actions` is an object
             literal of closures over selIds/items/adv/applied. Wrapping it would add a
             comparison that can never pass -- strictly slower. Grid and GenerateDrawer,
             whose props ARE all stable, are the two that got the memo. */
          libraryBar={
            <LibraryBar
              lib={lib}
              boot={boot}
              actions={actions}
              curation={{
                names: collections.map((name) => ({ name, kind: "hand" }))
                  .concat(smart.map((c) => ({ name: c.name, kind: "smart", query: c.query })))
                  .sort((a, b) => a.name.toLowerCase().localeCompare(b.name.toLowerCase())),
                smartShelf: isSmartShelf,
                onManage: openCollectionsManager,
                onClear: () => setEditingSmart(""),
                // Session P (P6): the Manual sort's editor (hand-picked collections only)
                onEditOrder: (name) => setOrderFor(name),
              }}
              group={group} setGroup={setGroup}
              layout={layout} setLayout={setLayout}
              similar={similarToken} onClearSimilar={() => setSimilarFor(null)}
            />
          }
        />
        <SeparatorBar
          boot={boot} account={account}
          slim={slim} onToggleSlim={() => setSlim(!slim)}
          blur={blur} onToggleBlur={() => setBlur(!blur)}
          thumb={thumb} thumbMax={thumbMax} onThumb={setThumb}
          running={running}
          dockOpen={dockActive} onToggleDock={toggleDock}
          onOverlay={openOverlay}
          onClaim={claimModal.claim} claiming={claimModal.claiming}
        />
      </header>

      <main ref={mainRef} className="mgx-main" style={{ "--thumb": thumb + "px" }}>
        {detailsFor ? (
          /* PORTALED to document.body -- NOT rendered inline in <main>. .mgx-main is
             position:relative + z-index:1, which creates a stacking context that CAPS
             any child at layer 1 no matter its own z-index -- so .detail-wrap's fixed
             inset-0 z-40 takeover painted UNDER the sticky header's z-7 banner (the
             "details overridden by the banner" bug, owner-reported 2026-08-08; a DOM
             stacking-context walk found the trap). Same lesson/fix as
             ContactSheetOverlay's portal (docs/DECISIONS.md, 2026-08-02). */
          createPortal(
            <DetailsView
              mediaId={detailsFor} onClose={closeDetails} onNavigate={openDetails}
              onRate={rate} onCurate={(ids, op) => curate.apply(ids, op, false)}
              onEdit={requestEdit} onRemix={requestRemix} onVideo={requestVideo} onPublish={openPublish}
              /* Same policy as the completion handler: deleting the picture you were
                 reading is not a reason to be thrown back to the top of the library, so
                 the CURRENT page reloads in place. The one case that has to move is the
                 one the owner's own hand made unavoidable -- the deleted item was the
                 last on this page, so the fresh read comes back with no items at all;
                 then, and only then, step down to the page below. Read honestly off
                 useLibrary's own response shape (data.items), not inferred from a count.
                 And the selection is pruned against whichever page actually lands, exactly
                 as the completion handler prunes against its own: this reload is a third
                 items swap, and a tick left pointing at the picture just deleted -- or at
                 anything the reflow pushed off the end of the page -- would still be armed
                 for the next bulk action while being nowhere on screen. (afterMutation's
                 own bulk deletes are untouched: those clear the set outright.) */
              onDeleted={() => {
                closeDetails();
                const p = Math.max(1, pageRef.current);
                load(p, true).then((data) => {
                  if (!data) return;   // superseded by a newer request
                  if (p > 1 && !(data.items || []).length) {
                    load(p - 1, true).then((down) => {
                      if (down) pruneSelected(setSelected, down.items);
                    });
                    return;
                  }
                  pruneSelected(setSelected, data.items);
                });
              }}
              onFilterByModel={filterByModel} onFilterByBatch={filterByBatch}
              advParams={detailsAdvParams}
              onOpenLightbox={(mid) => {
                const i = items.findIndex((it) => it.media_id === mid);
                if (i >= 0) setLbIndex(i);
              }}
              onSimilar={showSimilar}
              morph={lbIndex == null}
            />, document.body)
        ) : similarFor ? (
          /* B2: the lookalikes take the GRID's place, in the same column, under the
             same bar -- which is now wearing the ◈ token. The library's own state is
             not touched while this is up, so clearing the token is the entire way
             back; nothing is re-fetched and nothing has moved. */
          <SimilarResults
            source={similarSource}
            state={similar}
            onOpenDetails={openDetails}
            onSimilar={showSimilar}
            onClear={() => setSimilarFor(null)}
          />
        ) : (
          <>
          {/* N1: a smart collection is open (or its query is being edited) */}
          {(smartOpen || editingSmart || draftQuery) ? (
            <SmartStrip
              name={smartOpen ? smartOpen.name : ""} query={smartOpen ? smartOpen.query : ""}
              editing={editingSmart} draft={draftQuery} canSave={!!composeView(query)}
              onSaveDraft={() => saveSmart(draftQuery)}
              onRefresh={refreshSmart}
              onEdit={() => { setEditingSmart(smartOpen.name); applyAdvanced({ shelf: "", q: smartOpen.query }); }}
              onSaveOver={() => saveSmartOver(editingSmart, composeView(query))}
              onSaveNew={() => saveSmart(composeView(query))}
              onCancel={() => { const back = editingSmart; setEditingSmart(""); applyAdvanced({ shelf: back, q: "" }); }} />
          ) : null}
          {/* N4: the bulk bar, while anything is ticked */}
          {selected.size > 0 ? (
            <CurationBar count={selected.size} handCollections={collections}
              onStar={bulk.star} onTag={bulk.tag} onKeeper={bulk.keeper} onReject={bulk.reject}
              onAddTo={bulk.addTo} onClear={() => setSelected(new Set())} />
          ) : null}
          <Grid
            items={items} total={total} loading={loading}
            page={page} pages={pages}
            goToPage={goToPage}
            keysEnabled={gridKeys}
            onOpenDetails={openDetails}
            blur={blur}
            thumb={thumb}
            layout={layout}
            selectMode={selectMode} selected={selected} toggleSelected={toggleSelected}
            openLightbox={setLbIndex}
            onRate={rate}
            onContextMenu={openContextMenu}
            onFocusCard={setGridFocus}
            onSimilar={showSimilar}
            onOpenSeries={openSeries}
            onOpenBatch={openBatch}
          />
          </>
        )}
      </main>

      {ctxMenu && (
        <GridContextMenu target={ctxMenu} actions={ctxActions} onClose={() => setCtxMenu(null)} />
      )}
      {/* B3: a stack -- series or batch -- over the gallery. Opening a picture from it closes
          the modal first -- the record is the deeper view, not a third layer stacked on
          a second one -- and does it as ONE history entry (openDetailsFromStack). */}
      {stackFor && (
        <SeriesModal stack={stackFor} onClose={closeStack}
          onOpenDetails={openDetailsFromStack} />
      )}

      {/* the DC's veil: keeps the column bottom legible under the (future) dock */}
      <div className="mgx-veil" aria-hidden="true" />

      {lbIndex != null && (
        <Lightbox
          items={items} index={lbIndex} setIndex={setLbIndex}
          /* closeLightbox, not a bare setLbIndex(null): this is the ONE exit that lands
             the owner back on the library, so it is the one that takes the landing
             snapshot (owner, 2026-09-07 -- see the effect above). */
          onClose={closeLightbox}
          onRate={rate}
          /* userLoad, not load: stepping past the end of a page in the viewer is the
             owner asking for the next page as surely as the pager is, so it goes on the
             record the same way (navRef). The completion handler already refuses while
             the viewer is up; this is what keeps that true in the moment AFTER he closes
             it with a page of his own still in the air. */
          page={page} pages={pages} loadPage={userLoad}
          /* #74: the bar's "k OF N" is the picture's place in the whole walk -- the pictures
             before the loaded page plus its place in it, over the library's total -- the
             phone viewer's own numbers (lib/phoneCore.js), not the page's own count. */
          offset={pageOffset(page, perPage)} total={total}
          onEdit={requestEdit} onToVideo={requestVideo}
          onOpenDetails={openDetails}
          onPublish={openPublish}
          onSimilar={showSimilar} onRemix={requestRemix}
          member={account ? account.is_member : null}
        />
      )}

      {/* OVERLAY MOUNT POINT — the six designed nav overlays land here.
          Health/My Art/Contests/Publish/Train are live (Publish and Train since
          2026-08-06, on the real createArtworkFromTaskV2 / createTrainingTask
          pipelines); Import is still `soon`-dimmed in NavSpine until its own
          backend route exists (My
          Art and Contests already had real, working routes sitting unused --
          see docs/DECISIONS.md 2026-08-02). Scrim z 410, slab 411 (the overlay
          band, drift §3; the ladder is overlays.css's); Esc-first is handled by the
          capture listener above. The
          model/tag/LoRA click-throughs close the overlay and apply the filter
          through the same applyAdvanced path every filter control uses. */}
      {overlay === "health" && (
        <HealthOverlay
          onClose={() => setOverlay(null)}
          onModelFilter={(m) => { setOverlay(null); applyAdvanced({ model: m }); }}
          onTagFilter={(t) => { setOverlay(null); applyAdvanced({ tag: t }); }}
          onLoraFilter={(l) => { setOverlay(null); applyAdvanced({ lora: l }); }}
          onOpenTidy={openTidy}
          /* N6: a Storage segment closes Health and opens the library filtered to it; the whole
             filter set starts over, because the bars measure the whole library */
          onStoragePick={(f) => { setOverlay(null); applyAdvanced({ ...ADV_DEFAULTS, ...storageFilterPatch(f) }); }}
        />
      )}
      {overlay === "myart" && (
        <MyArtOverlay
          onClose={() => setOverlay(null)}
          onOpenPost={(mid) => { setOverlay(null); openDetails(mid); }}
        />
      )}
      {overlay === "contests" && (
        <ContestsOverlay onClose={() => setOverlay(null)}
          onShortlist={shortlistContest} selectedCount={selected.size}
          /* the picker's empty state offers a way out: publishing something new is how
             you become eligible, so it hands the Publish flow over with no image picked
             (its own strip/browse chooses one). */
          onOpenPublish={() => { setPublishFor(""); setOverlay("publish"); }} />
      )}
      {overlay === "train" && (
        <TrainOverlay onClose={() => setOverlay(null)} onUseLora={requestLora} />
      )}
      {overlay === "publish" && (
        <PublishOverlay
          mediaId={publishFor}
          onClose={() => { setOverlay(null); setPublishFor(""); }}
          onPublished={afterMutation}
        />
      )}
      {overlay === "import" && (
        <ImportOverlay
          onClose={() => setOverlay(null)}
          collections={collections}
          onImported={afterMutation}
        />
      )}
      {overlay === "panel" && (
        <ControlPanelOverlay onClose={() => { setOverlay(null); setPanelTab(null); }}
          boot={boot} account={account} tabRequest={panelTab}
          /* Tidy's Duplicate Review moved or restored a file: the grid reloads (afterMutation) */
          onLibraryChanged={afterMutation}
          /* Session W: a broken row's Open details (now in Tidy) closes the Panel and opens the record */
          onOpenDetails={(mid) => { setOverlay(null); setPanelTab(null); openDetails(mid); }} />
      )}
      {overlay === "contactsheet" && (
        <ContactSheetOverlay
          ids={contactSheetTarget.ids}
          collectionName={contactSheetTarget.collectionName}
          onClose={() => setOverlay(null)}
        />
      )}
      {overlay === "folio" && (
        <FolioOverlay onClose={() => setOverlay(null)} onJump={jumpFromFolio} />
      )}
      {overlay === "collections" && (
        <CollectionsManager csrf={boot.csrf || ""} onClose={() => setOverlay(null)}
          onChanged={onCollectionsChanged} renderRowSlot={orderSlot} />
      )}
      {orderFor ? (
        <CollectionOrderEditor key={orderFor} name={orderFor} csrf={boot.csrf || ""} onClose={closeOrder} />
      ) : null}
      {overlay === "aitools" && (
        <AiToolsModal open onClose={() => setOverlay(null)} onPick={requestScene} />
      )}

      {/* the Generate dock host: the wrapper carries the outside-click anchor
          and the open/closing motion classes for the GenerateDock refit; the
          drawer inside NEVER unmounts (shared video component owns poll
          timers for charged tasks). */}
      <div
        ref={dockHostRef}
        className={"mgx-dock-host" + (dockOpen ? " open" : "") + (dockClosing ? " closing" : "")}
      >
        <GenerateDrawer open={dockActive} onClose={closeDock} account={account}
          request={genRequest} />
      </div>
      <PickerHost />
      <RecipesHost />
      {claimModal.open && (
        <ClaimModal credits={claimModal.credits} exiting={claimModal.exiting}
          claiming={claimModal.claiming} error={claimModal.error}
          onClaim={claimModal.claim} onDismiss={claimModal.dismiss} />
      )}

      {/* The palette band, above everything the app can stack under it (z 460/461, the
          cheat-sheet's own scrim 470/471, the G… chip 462 — see command-palette.css and
          the ladder comment in overlays.css). Each surface is its own deferred-exit
          mount, exactly like the dock host and the toasts. */}
      {/* The first-run guide (Session I decision 1): the library's while nothing is over it,
          the dock's while the dock is the top thing. The Folio and the Control Panel mount
          their own. A palette, a cheat-sheet or the claim modal holds either one. */}
      {!overlay && !detailsFor && lbIndex == null && !stackFor && !similarFor && !ctxMenu && !dockActive && (
        <GuideHost surface="gallery"
          paused={palette.active || palette.sheetActive || claimModal.open} />
      )}
      {dockActive && !overlay && (
        <GuideHost surface="dock"
          paused={palette.active || palette.sheetActive || claimModal.open || isPickerOpen()} />
      )}

      <CurateToast toast={curate.toast} onUndo={curate.undo} onDismiss={curate.dismiss} />
      <CommandPalette palette={palette} />
      <ShortcutSheet open={palette.sheetOpen} closing={palette.sheetClosing}
        onClose={palette.closeSheet} />
      <GPendingChip open={palette.pending} />
    </div>
  );
}
