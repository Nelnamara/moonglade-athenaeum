import { useCallback, useEffect, useRef, useState } from "react";
import { fetchLibrary } from "../api.js";
import {
  PREPEND_MAX_PAGES, RANGE_READ_SIZE, appendUnique, newestAbove, prependUnique, readPagesFor,
} from "../lib/phoneCore.js";

/* All of App.jsx's library browse/search/filter/sort/pagination state and logic,
   mechanically lifted out (2026-08-02) into its own hook -- media/shelf/perPage/
   query/applied/adv/flyOpen, items/total/page/pages/loading, load()/applyAdvanced/
   advCount/submitQuery/resetAll, and the selected Set + toggleSelected/selectMode.
   A byte-for-byte copy of that same logic, not a rewrite of it.

   UNLIKE useLogin.js/useSetupWizard.js -- which deliberately left their desktop
   originals (LoginPage.jsx/SetupWizard.jsx) as untouched standalone copies, because
   a sibling MOBILE surface needed the same logic without a second, drifting copy --
   App.jsx is different: this is the ONE place this state has ever lived, there is no
   sibling desktop-only copy to preserve. So App.jsx itself was refactored to CONSUME
   this hook rather than left holding its own second copy of the same state. */

export const ADV_DEFAULTS = {
  sort: "newest", ratingMin: 0, model: "", lora: "",
  dateFrom: "", dateTo: "", source: "", tag: "", publishedOnly: false,
  // Not a flyout field -- set only via the Details view's "View batch" link.
  batch: "",
  // #34 direction B: the "open a stack" drill-down. Not a flyout field either --
  // set only when a SERIES stack is opened (filterBySeries), the mirror of batch.
  // Resolves server-side to the series' member task_ids (?series=<sid>).
  series: "",
};

/* Serialize the CURRENT applied view (q + media + shelf + adv) into a query string.
   Two callers need it, and they disagree on ONE thing -- the date format:

   - dateStyle "library" (default): `from`/`to` as "YYYY-MM". This is what
     /api/library reads AND what Flyout's parsePresetQuery() reads back, so a
     saved-view preset round-trips through it losslessly.
   - dateStyle "export": `from_year`/`from_month` (+ `to_*`). The CSV route parses its
     filters through _filters_from_args(), whose date helper keys off `<prefix>_year`/
     `<prefix>_month` -- NOT `from`/`to`. Appending a library-format string to /export-csv
     would silently DROP the date filter. This split is the whole reason this is a shared
     helper and not an inline join. */
export function filterQueryString({ applied, media, shelf, adv, perPage }, dateStyle = "library") {
  const a = adv || {};
  const p = new URLSearchParams();
  const add = (k, v) => { if (v) p.set(k, String(v)); };
  add("q", (applied || "").trim());
  add("media", media);
  add("collection", shelf);
  if (a.sort && a.sort !== "newest") add("sort", a.sort);
  if (a.ratingMin) add("rating_min", a.ratingMin);
  add("model", a.model);
  add("lora", a.lora);
  add("source", a.source);
  add("tag", a.tag);
  if (a.publishedOnly) add("published", "1");
  // batch rides the EXPORT only, never a saved view: it's a transient Details "View batch"
  // drill-down, and parsePresetQuery neither restores nor clears it -- a saved view pinned
  // to a stale batch id would load the wrong/empty set, or leave a stale batch active. It
  // IS a real current filter worth exporting, though. (Found by the 2026-08-07 port review.)
  if (a.batch && dateStyle === "export") add("batch", a.batch);
  // series mirrors batch: a transient "open a stack" drill-down, worth exporting
  // (the CSV should match what the grid shows) but never persisted to a saved view.
  if (a.series && dateStyle === "export") add("series", a.series);
  // per_page is a VIEW setting, not a filter: parsePresetQuery restores it, but the CSV
  // export ignores it (it dumps every matching row), so it only rides the library style.
  if (perPage && dateStyle !== "export") add("per_page", perPage);
  const ym = (val, prefix) => {
    if (!val) return;
    if (dateStyle === "export") {
      const [y, m] = String(val).split("-");
      if (y) { p.set(prefix + "_year", y); if (m) p.set(prefix + "_month", m); }
    } else {
      p.set(prefix, val);   // "YYYY-MM", read verbatim by parsePresetQuery / next_library
    }
  };
  ym(a.dateFrom, "from");
  ym(a.dateTo, "to");
  return p.toString();
}

/* Prune a selection down to what a freshly loaded page actually holds.

   For a BACKGROUND-caused items swap ONLY -- the page-1 in-place refresh a finished
   generation triggers (App.jsx / AppMobile.jsx). The owner did not ask for that load, so
   an id it pushed off the end of the page must not stay armed for a later bulk action; a
   selection is a promise about pictures you can still see. Every USER-initiated swap keeps
   the behaviour it already had: afterMutation clears the set outright, and a page flip or
   filter change deliberately keeps it (Gallery.md: "selection persists across pages, which
   is the point of them").

   Returns the SAME Set when nothing was dropped, so an untouched selection costs no
   re-render -- <Grid> is memoized and `selected` is one of its props. Same updater idiom as
   toggleSelected below: the previous Set is read through setSelected, never captured. */
export function pruneSelected(setSelected, items) {
  const live = new Set((items || []).map((it) => it.media_id));
  setSelected((old) => {
    let dropped = false;
    old.forEach((mid) => { if (!live.has(mid)) dropped = true; });
    if (!dropped) return old;
    const kept = new Set();
    old.forEach((mid) => { if (live.has(mid)) kept.add(mid); });
    return kept;
  });
}

/* initialPage: the page the FIRST load lands on (App reads it from ?page=, via
   gen/urlState.js -- #31 "Where the Refit Broke" #7). Every later filter change
   still restarts from page 1, exactly as before.

   setPageSize(n) (Session U, the phone's Continuous paging): the size every load asks
   for unless the call names its own, in place of the Per page setting; 0 hands it back
   to Per page. It is a ref, so setting it never changes load's identity and never
   refetches on its own -- the phone decides when a page is asked for. The desktop never
   calls it. load(p, replace, size): `size` names this one request's page size. An
   append (replace false) keeps only the pictures not already loaded, so a page that
   overlaps the end of the list adds just its new tail. */
export default function useLibrary({ initialPage = 1, initialSort = "", initialPerPage = 0, group = "" } = {}) {
  // filters. initialSort / initialPerPage: what the address carried at boot (?sort=,
  // ?per_page=, gen/urlState.js), so a reload lands on the same pictures; absent, the defaults.
  const [media, setMedia] = useState("");
  const [shelf, setShelf] = useState("");
  const [perPage, setPerPage] = useState(() => initialPerPage || 100);
  const [query, setQuery] = useState("");
  const [applied, setApplied] = useState("");
  const [adv, setAdv] = useState(() => (initialSort ? { ...ADV_DEFAULTS, sort: initialSort } : ADV_DEFAULTS));
  const [flyOpen, setFlyOpen] = useState(false);
  // data
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(null);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [loading, setLoading] = useState(false);
  const [selectMode, setSelectMode] = useState(false);
  const [selected, setSelected] = useState(() => new Set());
  const reqSeq = useRef(0);
  const sizeRef = useRef(0);
  const setPageSize = useCallback((n) => { sizeRef.current = Math.max(0, Math.floor(Number(n)) || 0); }, []);

  /* The one parameter list every read of the walk sends: load's, and the phone's prepend below. Built
     from this render's filters -- the values load's dependency list names. */
  const pageQuery = (p, pageSize) => ({
    q: applied, media, collection: shelf,
    page: p, page_size: pageSize,
    sort: adv.sort !== "newest" ? adv.sort : "",
    rating_min: adv.ratingMin || "",
    model: adv.model, lora: adv.lora,
    from: adv.dateFrom, to: adv.dateTo,
    source: adv.source, tag: adv.tag,
    published: adv.publishedOnly ? "1" : "",
    batch: adv.batch,
    // #34 direction B: the series drill-down (?series=<sid>) always rides;
    // grouping (?group=series) rides ONLY when the toggle is on AND no
    // drill-down is active -- opening a stack (series OR batch) is exactly
    // the ungrouped members view, so a live drill-down suppresses the fold
    // (the backend ignores ?series while grouping anyway) and the "Stack
    // sessions" toggle can stay lit, ready to snap back when the filter clears.
    series: adv.series,
    group: (group === "series" && !adv.series && !adv.batch) ? "series" : "",
  });

  const load = useCallback(
    async (p, replace, size) => {
      const seq = ++reqSeq.current;
      setLoading(true);
      try {
        const data = await fetchLibrary(pageQuery(p, size || sizeRef.current || perPage));
        if (seq !== reqSeq.current) return; // a newer request superseded this one
        setItems((old) => (replace ? data.items : appendUnique(old, data.items)));
        setTotal(data.total);
        setPage(data.page);
        setPages(data.pages);
        return data; // the lightbox's page-boundary step needs the fresh page synchronously
      } finally {
        if (seq === reqSeq.current) setLoading(false);
      }
    },
    // group joins the filter deps: flipping "Stack sessions" changes load's
    // identity, and the mount effect below re-fires on that -> a page-1 refetch,
    // exactly like changing media/sort/rating (the toggle re-groups from the top).
    [applied, media, shelf, perPage, adv, group]
  );

  /* Session U, U3a: a pull over the phone's stacked (Continuous) list. It reads the top of the same
     walk a page at a time, at the size of the moment, and puts the run of new pictures ABOVE everything
     loaded -- every loaded page is kept -- reading on only while a whole page is new. The total (M)
     refreshes. A run longer than PREPEND_MAX_PAGES pages is too much to splice in, and the list starts
     over from page 1 instead; so does an empty list. It does not dim the grid: the pull's own moon is
     what spins. Resolves {added, reset}, or undefined when a newer read superseded it. */
  const itemsRef = useRef(items);
  itemsRef.current = items;
  const prependNewest = useCallback(async () => {
    const have = new Set(itemsRef.current.map((it) => it.media_id));
    if (!have.size) {
      const d = await load(1, true);
      return d ? { added: (d.items || []).length, reset: true } : undefined;
    }
    const seq = ++reqSeq.current;
    const size = sizeRef.current || perPage;
    const fresh = [];
    let data = null;
    let met = false;
    for (let p = 1; p <= PREPEND_MAX_PAGES && !met; p += 1) {
      data = await fetchLibrary(pageQuery(p, size));
      if (seq !== reqSeq.current) return undefined;
      const run = newestAbove(data.items, have);
      fresh.push(...run.fresh);
      met = run.met || p >= (Number(data.pages) || 1);
    }
    if (!met) {
      const d = await load(1, true);
      return d ? { added: fresh.length, reset: true } : undefined;
    }
    setItems((old) => prependUnique(fresh, old));
    setTotal(data.total);
    setPages(data.pages);
    return { added: fresh.length, reset: false };
  }, [applied, media, shelf, perPage, adv, group, load]);   // eslint-disable-line react-hooks/exhaustive-deps

  /* Session U, U5c: the ids at absolute places lo..hi (inclusive) of the current walk -- what a range
     selection needs for the places that are not loaded. Read a page at a time at the route's largest
     size. A read and nothing more: the list, its count and its pages are untouched. Resolves the ids in
     order (fewer when the walk is shorter), or null when a read failed. */
  const idsAt = useCallback(async (lo, hi) => {
    const out = [];
    try {
      for (const p of readPagesFor(lo, hi, RANGE_READ_SIZE)) {
        const d = await fetchLibrary(pageQuery(p, RANGE_READ_SIZE));
        const got = d.items || [];
        const base = (p - 1) * RANGE_READ_SIZE;
        got.forEach((it, j) => { if (base + j >= lo && base + j <= hi) out.push(it.media_id); });
        if (got.length < RANGE_READ_SIZE) break;
      }
    } catch {
      return null;
    }
    return out;
  }, [applied, media, shelf, perPage, adv, group]);   // eslint-disable-line react-hooks/exhaustive-deps

  // The flyout commits a patch: advanced fields always; q/media/shelf/perPage
  // only when a saved view carries them.
  const applyAdvanced = (patch) => {
    const next = {};
    for (const k of Object.keys(ADV_DEFAULTS)) if (k in patch) next[k] = patch[k];
    setAdv((old) => ({ ...old, ...next }));
    if ("q" in patch) { setQuery(patch.q); setApplied(patch.q); }
    if ("media" in patch) setMedia(patch.media);
    if ("shelf" in patch) setShelf(patch.shelf);
    if (patch.perPage) setPerPage(patch.perPage);
    setFlyOpen(false);
  };
  const advCount = Object.keys(ADV_DEFAULTS).filter(
    (k) => JSON.stringify(adv[k]) !== JSON.stringify(ADV_DEFAULTS[k])
  ).length;

  // any filter change restarts from page 1 -- except the mount's own load, which
  // honors the page the URL asked for. "Mount" is judged by load's identity, not a
  // consumed flag: StrictMode's dev double-invoke re-runs this effect with the SAME
  // load, and a flag would have sent the second run to page 1.
  const mountLoad = useRef(null);
  useEffect(() => {
    const first = mountLoad.current === null || mountLoad.current === load;
    mountLoad.current = load;
    load(first ? Math.max(1, initialPage | 0) : 1, true);
  }, [load]); // eslint-disable-line react-hooks/exhaustive-deps

  const submitQuery = (forced) => {
    setApplied(forced !== undefined ? forced : query);
  };

  // Reset must clear the ADVANCED filters too, or a min-rating/sort/date range
  // set from the flyout silently survives a Reset click (owner QA 2026-07-30).
  const resetAll = () => {
    setQuery(""); setMedia(""); setShelf(""); setAdv(ADV_DEFAULTS);
    setApplied("");
  };

  // useCallback with NO deps, and that is not decoration: this is a prop on the memoized
  // <Grid> (App.jsx), so a fresh identity every render would defeat the memo on its own. It
  // closes over nothing but setSelected -- a setState, permanently stable -- and reads the
  // previous Set through the updater, so the empty dep list is the honest one.
  const toggleSelected = useCallback((mid) =>
    setSelected((old) => {
      const s = new Set(old);
      s.has(mid) ? s.delete(mid) : s.add(mid);
      return s;
    }), []);

  return {
    media, setMedia, shelf, setShelf, perPage, setPerPage,
    query, setQuery, applied, setApplied, adv, setAdv, flyOpen, setFlyOpen,
    items, setItems, total, page, pages, loading,
    load, applyAdvanced, advCount, submitQuery, resetAll, setPageSize, prependNewest, idsAt,
    selectMode, setSelectMode, selected, setSelected, toggleSelected,
  };
}
