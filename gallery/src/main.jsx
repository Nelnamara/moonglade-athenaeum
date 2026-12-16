import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import AppMobile from "./components/AppMobile.jsx";
import LoginPage from "./components/LoginPage.jsx";
import LoginPageMobile from "./components/LoginPageMobile.jsx";
import SetupWizard from "./components/SetupWizard.jsx";
import SetupWizardMobile from "./components/SetupWizardMobile.jsx";
import useIsMobile from "./hooks/useIsMobile.js";
import { installNotify, NotifyRoot } from "./notify/index.jsx";
import HelpRoot from "./help/HelpRoot.jsx";
import { markWhatsNewSeen } from "./help/whatsNew.js";
import { syncBlurClass } from "./lib/blurPref.js";
import { syncPairing } from "./lib/fonts.js";
import { rememberLibrary, libraryPlace } from "./lib/loomCrossing.js";
import { installTips } from "./lib/tips.js";
import "./styles.css";

/* THE BLUR SWITCH, applied before anything can render (owner ruling 2026-09-04; see
   lib/blurPref.js and styles/overlays.css "THE BLUR SWITCH"). This runs at MODULE scope,
   above createRoot -- and that ordering is the guarantee, not a hope: #root is served
   empty by both shells (moonglade_gallery.py's APP_PAGE and gallery/index.html), so no
   scrim exists in the document until React's first render, which cannot begin before this
   statement has run. A popup opened on the very first frame therefore already honours the
   preference; there is no flash to guard against and no second copy of the key in the
   Python shell (unlike the skin, which paints the page itself and so needs its own inline
   pre-paint script in APP_PAGE). */
syncBlurClass(document.documentElement);

/* THE TYPE PAIRING (2026-09-04, Identity Chrome handoff C1). Unlike the blur switch above,
   this is a RECONCILE, not the first application: fonts paint the page, so both served
   shells and the dev shell already applied the stored stacks in <head>
   (moonglade_gallery.py's _PREPAINT_BOOT_JS, alongside data-skin). This pass exists for
   the one thing that script deliberately cannot do -- judge the stored id against the
   CURRENT pairing table, so a browser holding a pick this build has changed (or dropped;
   the five-pairing set is explicitly provisional) lands on the table's stacks rather than
   its own stale copy. See lib/fonts.js. */
syncPairing(document.documentElement);

/* Instant tips: the long-press half of every [data-tip] (lib/tips.js), installed once. */
installTips(document);

const boot = window.MG_BOOT || {};
// boot.authenticated is only ever false on /login's non-bootstrap render (see
// moonglade_gallery.py's login() route) -- App never mounts in that case, so
// none of its authenticated-only effects (fetchLibrary, fetchAccount, ...)
// can fire against a session that doesn't exist yet.
//
// needs_key/catalog_empty (app_page()'s boot, same computation classic's index() has
// always made) are the first-run state: no PIXAI_API_KEY yet, or a key but zero synced
// media. SetupWizard owns that state instead of App -- an empty/keyless gallery has
// nothing for App's fetchLibrary/fetchAccount to usefully show anyway, and the DC's own
// wizard is a dedicated screen, not a banner bolted onto the real gallery.
//
// needs_assets (2026-08-10, docs/DECISIONS.md "The asset container, re-scoped from
// scratch") joins this condition for exactly the case the owner's own placement ruling
// named: an install PAST the wizard (real key, real synced catalog) that is still
// missing the container -- moved to a new machine, or an old checkout that predates the
// downloader entirely. Without this, such an install would silently render App with an
// undressed header/marks forever, since needs_key/catalog_empty are both already false
// by then and nothing else would ever route it back to the wizard. Found live 2026-08-10
// checking this exact scenario -- the wizard never mounted at all until this joined.
// A brand-new install still sees the SAME wizard either way (needs_key is already true),
// so this changes nothing for the common case, only closes the gap for the standalone one.
//
// Root is a real component (not a plain `view` variable, unlike before
// 2026-08-02) because useIsMobile() needs a component to subscribe its
// matchMedia listener from -- it live-switches every surface between its
// desktop and mobile presentations on resize/orientation change, not just at
// first paint (a live cross-breakpoint resize genuinely remounts whichever
// side wasn't showing, on every surface this file mounts -- nothing new here).
// AppMobile.jsx (2026-08-02 initial cut was Gallery-tab-only; Create tab landed
// 2026-08-03, Control tab landed 2026-08-03 too) now mounts real, fully wired
// Gallery/Create/Control tabs -- see its own header comment for the full
// "what's real" account (the only remaining sub-placeholders are inside
// Create: Edit's Fixer sub-tab). Adding it here does not change App.jsx's own
// behavior at all: App only ever mounts when isMobile is false, exactly as
// before this change.
// The notify system (toasts · Activity tray · achievement celebrations · the spend-critical
// Jobs poller) -- installed for every AUTHENTICATED render, matching the old shell rule that
// LOGIN_PAGE never loaded mg-notify.js. installNotify() publishes the window.Toast/Jobs/
// JobsCard/Ach compat surface and starts the background singletons; <NotifyRoot/> portals the
// visible UI to document.body. The engines live outside the React tree on purpose (a paid
// generation's poll loop must survive any view unmounting) -- see gallery/src/notify/.
// resumeJobs: a reload picks up the generations still running (notify/resumeJobs.js).
if (boot.authenticated !== false) installNotify({ resumeJobs: true });

/* THE CROSSING'S MEMORY, library side (owner call 2, 2026-09-06 -- see lib/loomCrossing.js
   for why this is a stored snapshot and not a `?from=` parameter).

   ONE listener, at module scope, for the whole library: on the way out it records where the
   library was, and the Loom's "← Gallery" link reads it back. `pagehide` is what makes this
   one line instead of four -- every door into the Loom is a whole-page navigation (the
   hero's ▰ The Loom anchor, the palette's `g s`, "Send to Loom cast", the phone sheet's
   "Open The Loom"), and one of them is a plain <a> that runs no JavaScript of its own. The
   page leaving is the single event they all share, so none of them has to be touched, and a
   typed /loom in the same tab is remembered too.

   Guarded to the REAL library: /login renders through this same file with
   authenticated === false, and the first-run wizard renders instead of App -- neither is
   somewhere "← Gallery" should ever land, so neither records. */
if (boot.authenticated !== false
    && !(boot.needs_key || boot.catalog_empty || boot.needs_assets)) {
  window.addEventListener("pagehide", () => {
    // The window's own answer is the DEFAULT, not the only one. It is right for the
    // desktop shell, which syncs ?page=/?image= into the address and scrolls the document
    // -- and wrong for the phone shell, which has no URL sync at all and scrolls an
    // element. AppMobile registers its own answer (setLibraryPlace); with nothing
    // registered, or a source that throws, this is what stands.
    const place = libraryPlace({
      url: window.location.pathname + window.location.search,
      scrollY: window.scrollY || 0,
    });
    rememberLibrary(place.url, place.scrollY, window.sessionStorage);
  });
}

function Root() {
  const isMobile = useIsMobile();
  if (boot.authenticated === false) {
    return isMobile ? <LoginPageMobile boot={boot} /> : <LoginPage boot={boot} />;
  }
  if (boot.needs_key || boot.catalog_empty || boot.needs_assets) {
    return (
      <>
        {isMobile ? <SetupWizardMobile boot={boot} /> : <SetupWizard boot={boot} />}
        <NotifyRoot />
        {boot.needs_key || boot.catalog_empty ? <WizardNotesVersion /> : null}
      </>
    );
  }
  /* <HelpRoot/> -- the guide's page-level layers (Help, About, what's new; Session I),
     mounted beside the notify root on the real gallery only. `whatsNew`: this is where the
     first sign-in after an update lands, so this is where its toast is raised. */
  return (
    <>
      {isMobile ? <AppMobile boot={boot} /> : <App boot={boot} />}
      <NotifyRoot />
      <HelpRoot boot={boot} whatsNew />
    </>
  );
}

/* An install ONBOARDED through the setup wizard (no key yet, or an empty catalog) is on this
   version from the start: it was never "updated" to it, so the post-update toast must not
   greet its first gallery load. Not for a wizard shown only to fetch the art pack -- that is
   an existing install, very often one that has just been updated to a release with a new
   pack, and its toast is still owed. Draws nothing; notes the version once
   (help/whatsNew.js). */
function WizardNotesVersion() {
  React.useEffect(() => { markWhatsNewSeen(); }, []);
  return null;
}
createRoot(document.getElementById("root")).render(<Root />);
