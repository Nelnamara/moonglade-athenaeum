/* videoCatalog.js -- the one read of GET /api/video/catalog (3.24, DESIGN_3.24 3.1 and 5.1;
   contract C2) for the Video drawer: the engines in PixAI's config order and the video
   templates. Read once per page and shared by every drawer mounted on it (the dock, the phone's
   Video mode, the Loom's Video tab). A failed read is not cached, so the next drawer to mount
   asks again; until then the picker uses its built-in order (videoDrawerCore.PICKER_ENGINES)
   and the shelf shows nothing. Read-only: nothing here prices, sends or spends. */
import { apiGet } from "../api.js";

let pending = null;

export function fetchVideoCatalog() {
  if (!pending) {
    pending = Promise.resolve()
      .then(() => apiGet("/api/video/catalog"))
      .then((d) => {
        if (!d || d.error || typeof d !== "object") { pending = null; return null; }
        return d;
      }, () => { pending = null; return null; });
  }
  return pending;
}

// Test seam: forget the shared read.
export function resetVideoCatalog() { pending = null; }
