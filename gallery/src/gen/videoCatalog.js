/* videoCatalog.js -- the one read of GET /api/video/catalog (3.24, DESIGN_3.24 3.1 and 5.1;
   contract C2) for the Video drawer: the engines in PixAI's config order and the video
   templates. Shared by every drawer mounted on the page (the dock, the phone's Video mode, the
   Loom's Video tab). An answer that lists templates is kept for the page. A failed read, or an
   answer with no template (PixAI's list unreadable or empty on the server), is NOT kept for the
   page: the next ask (a drawer mounting, a prefill naming a template) reads again once
   RETRY_MS has passed since that answer -- sooner, it gets the same answer back. Until a read
   lands the picker uses its built-in order (videoDrawerCore.PICKER_ENGINES) and the shelf shows
   nothing. Read-only: nothing here prices, sends or spends. */
import { apiGet } from "../api.js";

export const RETRY_MS = 30000;

let pending = null;      // the read in flight
let last = null;         // the last answer (null after a failure)
let lastAt = -Infinity;  // when it landed
let complete = false;    // it listed at least one template: kept for the page
let clock = () => Date.now();

const hasTemplates = (d) => !!(d && Array.isArray(d.templates) && d.templates.length);

export function fetchVideoCatalog() {
  if (pending) return pending;
  if (complete || clock() - lastAt < RETRY_MS) return Promise.resolve(last);
  pending = Promise.resolve()
    .then(() => apiGet("/api/video/catalog"))
    .then((d) => (!d || d.error || typeof d !== "object") ? null : d, () => null)
    .then((d) => {
      // A failure keeps the previous good answer (its engines are still right).
      if (d) last = d;
      complete = hasTemplates(d);
      lastAt = clock();
      pending = null;
      return d || last;
    });
  return pending;
}

// Test seams: forget the shared read; read the time from `fn` (Date.now when not given).
export function resetVideoCatalog(fn) {
  pending = null; last = null; lastAt = -Infinity; complete = false; clock = fn || (() => Date.now());
}
