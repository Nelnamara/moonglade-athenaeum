/* The gallery's URL state (#31, "Where the Refit Broke" #7): ?page=N and ?image=<mid>
   on the SPA's own address. ONE builder for every history write in the shell, so no
   caller can throw another caller's param away -- closeDetails() used to push a bare
   "/" and lose the page the grid was on the moment the owner closed a picture, and
   nothing read ?page= at all (the refit dropped the classic's page addressing).

   Pure functions over query strings: the tests drive them without a DOM. App.jsx
   owns the window.location / history calls. */

/* ?page= as an integer >= 1; anything else (absent, junk, 0, negative) is page 1. */
export function readPage(search) {
  const raw = new URLSearchParams(search || "").get("page");
  const n = parseInt(raw || "", 10);
  return Number.isFinite(n) && n >= 1 ? n : 1;
}

/* ?image= (a media_id) or null. */
export function readImage(search) {
  return new URLSearchParams(search || "").get("image") || null;
}

/* ?series= (a series id) or null -- B3's open series stack.

   The sid is the FIRST member task's id and is deterministic across recomputes,
   which is what makes it addressable: moonglade_gallery.py's compute_series picks
   it precisely so "a bookmarked ?series=<sid> URL keeps resolving" (its own words,
   review item 1). Until B3 nothing on the client read it back -- opening a stack
   pushed the sid into the library's filters and left the address alone -- so the
   promise was only ever half kept. The stack is a modal now, and a modal is a
   place, so it takes its own param alongside ?image= and ?page=. An unknown or
   dissolved sid is not an error: fetchSeriesStack answers null and the modal says
   the series is no longer in the catalog. */
export function readSeries(search) {
  return new URLSearchParams(search || "").get("series") || null;
}

/* ?sort= and ?per_page= (2026-12-07): the view's sort and page size ride the address too,
   so a reload, a page number typed into the address bar, a bookmark or the Loom's back
   link lands on the SAME pictures -- before, ?page=3 came back as page 3 of Newest/100.
   The defaults are omitted, like page 1. "manual" never rides: it is a hand-picked
   collection's own order, and the collection itself is not in the address, so a reload
   could only have shown it as something else. Anything malformed reads as the default
   (the server falls back to its default for a key it does not know). */
export const DEFAULT_SORT = "newest";
export const DEFAULT_PER_PAGE = 100;
export const PER_PAGE_CHOICES = [50, 100, 200];

function cleanSort(v) {
  const s = String(v || "");
  return /^[a-z_]{1,24}$/.test(s) && s !== "manual" ? s : DEFAULT_SORT;
}
function cleanPerPage(v) {
  const n = parseInt(v, 10);
  return PER_PAGE_CHOICES.includes(n) ? n : DEFAULT_PER_PAGE;
}

export function readSort(search) {
  return cleanSort(new URLSearchParams(search || "").get("sort"));
}

export function readPerPage(search) {
  return cleanPerPage(new URLSearchParams(search || "").get("per_page"));
}

/* buildUrl(patch, search, pathname) -> "path?query"

   Starts from the CURRENT query string and applies ONLY the keys the patch names:
     { page: N }      -> ?page=N; page 1 is the address's default and is OMITTED
     { image: mid }   -> ?image=mid; null/"" drops the param
     { series: sid }  -> ?series=sid; null/"" drops the param (B3's stack modal)
     { sort: key }    -> ?sort=key; "newest" (and "manual") are OMITTED
     { per_page: n }  -> ?per_page=n; 100 is OMITTED
   A key the patch doesn't mention is left exactly as it was -- that is the whole
   point: opening/closing Details keeps ?page=, flipping pages keeps ?image=.
   Built from URLSearchParams, never string-concatenated, so encoding and any
   other param present survive untouched. */
export function buildUrl(patch, search, pathname) {
  const p = new URLSearchParams(search || "");
  const patchObj = patch || {};
  if ("page" in patchObj) {
    const n = parseInt(patchObj.page, 10);
    if (Number.isFinite(n) && n > 1) p.set("page", String(n));
    else p.delete("page");
  }
  if ("image" in patchObj) {
    if (patchObj.image) p.set("image", String(patchObj.image));
    else p.delete("image");
  }
  if ("series" in patchObj) {
    if (patchObj.series) p.set("series", String(patchObj.series));
    else p.delete("series");
  }
  if ("sort" in patchObj) {
    const s = cleanSort(patchObj.sort);
    if (s !== DEFAULT_SORT) p.set("sort", s);
    else p.delete("sort");
  }
  if ("per_page" in patchObj) {
    const n = cleanPerPage(patchObj.per_page);
    if (n !== DEFAULT_PER_PAGE) p.set("per_page", String(n));
    else p.delete("per_page");
  }
  const qs = p.toString();
  return (pathname || "/") + (qs ? "?" + qs : "");
}
