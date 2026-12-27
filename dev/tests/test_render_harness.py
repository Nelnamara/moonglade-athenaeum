"""THE RENDERING HARNESS: assertions that the CSS *works*, not that it *exists*.

Why this file exists
--------------------
docs/AUDIT_2026-07-21.md's **T5-CSS** row is the brief. Established by experiment, not
argument: this suite asserts that CSS *exists* (substring-in-a-blob) and never that it
*renders*, so a whole class of defect ships invisibly and reaches the owner instead of CI.
Four of them did, all in one evening:

  1. The model picker's grid was capped at a fixed 320px inside a panel sized to fill the
     viewport, leaving a large dead strip below it ("the panel is cut in half").
  2. `.lv-df-veil` renders inside `.lv-overlay`'s 400 atom, so the corner FABs (401/402)
     painted OVER Deep Focus.
  3. At <=480px the Generate drawer renders 352.5px wide with a dead gutter and
     `#model-flyout` lands at y = -332.9px, half above the viewport.
  4. `test_portrait_mobile_pass` passes anyway, because it asserts the rule's TEXT.

Every assertion below is a regression guard written the only way that can actually see
this class of defect: drive a REAL browser against a REAL server and measure the
resulting layout / stacking / computed style.

2026-08-08, the classic-UI cut: the classic pages (/classic, /image/<id>, their inline
JS) were deleted, and every guard that DROVE a classic page went with them -- the four
numbered defects above were classic-flyout/drawer layout bugs and are historical context
now, not live subjects. What remains here targets the two surviving hosts: the React
shell at "/" (which still ships the pre-paint skin script, the design tokens with every
skin, and the shared Activity tray -- since the 2026-08-08 React port that tray is
gallery/src/notify/ActivityTray.jsx + gallery/src/styles/notify.css, bundled into BOTH
hosts, not static/mg-notify.js, which is deleted) and the Loom at /loom.

Design, and why
---------------
* **A live server, not Flask's test client.** A test client never renders. The real app is
  bound to an ephemeral port (`make_server(..., 0, ...)`) in a daemon thread against a
  throwaway catalog, started once for the module so the cost is paid once.
* **Real login, no bypass.** `moonglade_gallery.py`'s `_is_authorized_request()` has no
  localhost bypass and re-validates the session against `config.json`'s `AUTH_USERS` on
  every request, so the harness drives the real React login page (GET /login serves the
  shell; its form fetches POST /api/login) with a real scrypt-hashed account made by
  `core.add_or_update_web_user` (at the suite's token scrypt cost, conftest's
  `_cheap_test_password_hashes`) -- the same endpoint `dev/tests/conftest.py`'s
  `login_client()` helpers post to for the test client. Nothing here weakens an auth path.
* **The conftest interaction that matters.** `dev/tests/conftest.py::_isolated_auth_config` is
  autouse and function-scoped: it re-points `core._config_path()` at each test's own
  `tmp_path`. Our server outlives an individual test and reads that same function on every
  authenticated request, so `logged_in_page` re-pins it back at the harness's own
  config -- and pytest guarantees an explicitly-requested fixture is set up AFTER the
  autouse fixtures of the same scope, which is exactly the ordering that makes this work.
  That ordering is asserted, and `_login()` asserts the login actually redirected, so a
  future change here fails loudly instead of silently logging nobody in.
* **Skips clean, never fails, with no browser.** `pytest.importorskip` at import, and the
  session browser fixture skips if the chromium binary is missing. `python -m pytest -q`
  on a bare machine (and in the current CI workflow, which installs no playwright) stays
  green. Marker `render` is registered in `pytest.ini` so `-m "not render"` works too.

Measurement discipline -- both halves of this were learned the hard way
----------------------------------------------------------------------
1. **Freeze motion before measuring.** An earlier probe read interpolated mid-transition
   values off `#gen-drawer` (`transition: transform .2s, width .2s`) and reported a false
   diff. `_freeze_motion()` kills `transition`/`animation` with `!important` so every
   geometry read is of a settled layout. It deliberately does NOT use Playwright's
   `reduced_motion="reduce"`: this app ships real `@media (prefers-reduced-motion)` rules,
   so flipping that flag would measure a DIFFERENT stylesheet than the default user gets.
2. **Wait for the JS, don't sleep.** A screenshot once beat the JS that writes
   `#gen-dim-note` and looked like a regression. Nothing below sleeps: every phase waits
   on the actual post-condition (`#gen-drawer.open`, a rendered `.mg-card`, `.lv-df-veil`)
   and then `_settle()` yields two animation frames so the read happens after layout.

Each test proves itself
-----------------------
"An assertion nobody has seen fail is not a guard." So each test runs two phases: assert
the shipped, fixed behaviour, then apply the pre-fix state as an in-page override (a
`<style>` tag or a class removal -- NEVER a committed revert) and assert the same metric
flips. That makes every threshold here demonstrably non-vacuous on every run, not just on
the day it was written.

The CI gap, and what covers it
------------------------------
This module SKIPS without playwright + a browser. `.github/workflows/tests.yml` installs
playwright and chromium for its render-harness job, so on CI these guards RUN on chromium (the
WebKit profile is local-only: `MG_HARNESS_BROWSER=webkit`). Before 2026-09 CI installed
neither and defect 3 above regressed on a `push` unseen. `dev/tests/csshelp.py` covers that one axis in pure
stdlib: it resolves which declaration WINS the cascade (!important, specificity,
document order) with no browser, and
`dev/tests/test_web_pick.py::test_portrait_mobile_drawer_rules_actually_win` asserts on
that. It is a strictly weaker instrument -- it proves the winner, not the pixels -- and
is not a reason to skip adding a rendering test here.
"""
import base64
import json
import re
import threading
from pathlib import Path

import os
import pytest

from tests.conftest import _SEALED_DONOR, stub_code_module

from moonglade import account_prefs as account_prefs_mod
from moonglade import backup as core
from moonglade import cards as cards_mod
from moonglade import jobs as jobs_mod
from moonglade import models as models_mod
from moonglade import paths as moonglade_paths
from moonglade import training as training_mod
from moonglade import updater as updater_mod
from moonglade.gallery import create_app
from moonglade.catalog import CATALOG_FIELDS, load_catalog, save_catalog
from moonglade.achievements import achievement_metrics, compute_achievements, save_ach_state
from moonglade.telemetry import telem_flag, telemetry_metrics, load_telemetry

# No playwright (or no browser) => this whole module skips. .github/workflows/tests.yml installs
# playwright + chromium, so on CI this module runs; a checkout without them skips it cleanly.
_pw = pytest.importorskip(
    "playwright.sync_api",
    reason="the rendering harness needs playwright + a chromium binary")
_PlaywrightTimeout = _pw.TimeoutError

pytestmark = pytest.mark.render

_USERNAME = "render-harness"
_PASSWORD = "a-real-test-password-1"
# Throwaway never-guided accounts for logged_in_page(fresh_account=True), one per call.
_FRESH_ACCOUNTS = __import__("itertools").count(1)


def _guide_surfaces():
    """guideCore.js's GUIDE_SURFACES, read from the source so this harness never keeps a
    second copy of the list."""
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    src = open(os.path.join(repo, "gallery", "src", "help", "guideCore.js"),
               encoding="utf-8").read()
    m = re.search(r"export const GUIDE_SURFACES = \[([^\]]*)\]", src)
    assert m, "guideCore.js no longer exports GUIDE_SURFACES as a literal list"
    surfaces = re.findall(r'"([a-z][a-z0-9_-]*)"', m.group(1))
    assert surfaces, "guideCore.js's GUIDE_SURFACES is empty"
    return surfaces


def _seed_guide_seen(root, username=_USERNAME):
    """Mark every surface's first-run guide (Session I decision 1) as already answered for
    `username`, through the real per-account store the app itself writes
    (account_prefs_update -> GET/POST /api/account/prefs).

    Same "already-onboarded" reasoning as each server's API key and `seen` achievements: an
    ABSENT guide.<surface> key is a first visit, so a fresh account correctly gets the
    welcome card (.mgguide-root) -- and on the phone it sits over the grid and takes the
    click an ordinary test makes on a tile. A test that is ABOUT the guide opts in to a
    never-guided account instead: logged_in_page(fresh_account=True)."""
    from moonglade import gallery as _gallery
    account_prefs_mod.account_prefs_update(
        root, username, set_={"guide." + s: "done" for s in _guide_surfaces()})

# 1280x900 desktop: what every threshold below was measured at.
DESKTOP = {"width": 1280, "height": 900}

# 390x844 phone: the width Login Mobile.dc.html proves the design at, and comfortably
# inside useIsMobile.js's own 520px breakpoint (430 until 2026-09-07), so main.jsx mounts AppMobile.jsx here.
PHONE = {"width": 390, "height": 844}
# The owner's phone, as a browser sees it (2026-09-07, from his 5059 screenshot: a Pro Max
# class iPhone in Safari with its toolbars up). 430 CSS px wide; 740 tall is the VISIBLE
# viewport with Safari's address bar and bottom toolbar on screen -- the screen's full 932 is
# what iOS hands `vh`, and the gap between the two is where a 78vh bottom sheet loses its
# head. Touch, the iOS user agent and the 3x ratio come with it, so the phone shell's own
# device gates run the way they run in his hand. The ENGINE is a separate choice: chromium by
# default (CI's only engine); `MG_HARNESS_BROWSER=webkit` runs this module on the engine iPhone
# Safari uses (`python -m playwright install webkit` once). Neither engine reproduces the two
# iOS-only behaviours the sheet fix answers, which is why that test also pins them structurally.
IPHONE_PRO_MAX = {
    "width": 430, "height": 740, "device_scale_factor": 3, "is_mobile": True, "has_touch": True,
    "user_agent": ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
                   "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"),
}

# Kill every transition/animation so a geometry read can never catch an interpolated
# mid-flight value. `*` + !important beats the app's id-selector rules; applied to the
# document under test, never to committed CSS.
_FREEZE_MOTION_CSS = (
    "*, *::before, *::after {"
    " transition: none !important; transition-duration: 0s !important;"
    " animation: none !important; animation-duration: 0s !important; }"
)


# ---------------------------------------------------------------------------
# The wall clock, and why no server fixture here reads it
# ---------------------------------------------------------------------------
# Every server fixture below pins its install to a fixed daytime weekday instant --
# `dev/tests/conftest.py`'s `pin_daytime_clock(mp)`, with the fixture's OWN MonkeyPatch, in
# place before the server can answer anything. That helper carries the survey of which
# wall-clock reads an achievement metric can reach, what the pin does at each of them, and
# why the clock object itself cannot be replaced for a fixture lifetime on these threads.
#
# What it buys this module: an install whose achievement state is the same at 03:00 as at
# 13:00. Un-pinned, `/api/achievements` writes a telemetry flag for part of the night, an
# achievement reads that flag, the answer arrives as newly earned, and the celebration
# overlay (.ach-m2) is a full-screen click-or-timeout layer over the surface being
# measured. A downstream lane lost a run to exactly that, in the small hours -- the same
# test, the same code, a different answer for no other reason.

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def render_browser():
    """One chromium for this whole module -- a launch per test would dominate runtime.

    MODULE, not session, and that is load-bearing rather than tidiness: playwright's SYNC api
    installs a running asyncio event loop in the calling thread and keeps it running until
    `stop()`. Leaving it up for the rest of the session breaks every test that calls
    `asyncio.run()` itself -- proven, not theorized: at session scope all six of
    `dev/tests/test_watch.py`'s tests failed with "asyncio.run() cannot be called from a running
    event loop" purely because this module happens to sort before them. Module scope tears the
    loop down at the last test here, and since this is the only rendering module the runtime
    cost is identical.

    Skips (never fails) when the browser binary is absent, which is the state of any machine
    that has the pip package but never ran `playwright install`. (A machine with no pip
    package at all -- including CI -- never gets here: the module-level importorskip does it.)
    """
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    try:
        # MG_HARNESS_BROWSER=webkit runs this whole module on the engine iPhone Safari uses
        # (`python -m playwright install webkit`); chromium is the default and CI's only engine.
        engine = (os.environ.get("MG_HARNESS_BROWSER") or "chromium").strip().lower()
        if engine not in ("chromium", "firefox", "webkit"):
            # A typo here must not turn the whole harness into a SKIP with a reason that
            # blames a missing chromium binary (red team, 2026-09-08).
            pw.stop()
            pytest.fail("MG_HARNESS_BROWSER=%r is not one of chromium, firefox, webkit" % engine)
        browser = getattr(pw, engine).launch()
    except Exception as exc:                                  # pragma: no cover
        pw.stop()
        # First line only: playwright's own message trails a multi-line ASCII banner that
        # would swamp the -rs summary.
        pytest.skip("no usable %s binary (run `playwright install %s`): "
                    "%s" % (engine, engine, str(exc).splitlines()[0]))
    try:
        yield browser
    finally:
        browser.close()
        pw.stop()


@pytest.fixture(scope="module")
def render_server(tmp_path_factory):
    """The real Flask app on a real ephemeral port, started once for this module.

    Module-scoped for the same reason as `render_browser`: nothing this harness starts should
    outlive it. That also means the server thread, the `MOONGLADE_DISABLE_WATCH` pin and the
    quieted werkzeug logger are all gone before any later test file runs.

    Its own `pytest.MonkeyPatch` (the function-scoped `monkeypatch` fixture cannot reach
    module scope) pins the same things conftest's autouse fixtures pin per test, so the
    server never sees this machine's real config, credentials, coded tree or pack:
    `MOONGLADE_DISABLE_WATCH=1` (no live-mirror WebSocket), `core._config_path` (so
    `get_or_create_secret_key()` and the account write land in tmp, not next to the
    checkout), an empty `core._cfg`, `gallery.branding_root` (so the coded tree
    `create_app()` builds lands under this fixture's own root) and `moonglade_paths.local_path`
    (so the machine files -- `_container_path()`'s `moonglade.mgpack` among them -- land
    there too; they no longer derive from the tree's parent). The same MonkeyPatch carries the
    clock pin -- `pin_daytime_clock`, below -- so the state this install reports is the
    state it would report at any hour.

    That last pin is load-bearing and was missing until 2026-09-10. A module-scoped fixture
    is set up BEFORE the function-scoped autouse ones, so at the moment the achievement
    block below ran, `branding_root()` was still the real resolver: `_container_path()`
    named the checkout's own `moonglade.dat`. A dev box has a full pack there and pre-seeded
    every earned id into `seen`/`earned_at`; CI has none and pre-seeded nothing. Same code,
    two different fixtures, decided by a file nobody in this module wrote. The pin plus
    `seed_sealed_container()` (conftest's, the same helper the per-test fixture uses) makes
    the container this fixture reads one it wrote itself -- from the private donor when it
    is checked out, and absent exactly as on CI when it is not.
    """
    import logging
    from types import SimpleNamespace

    from werkzeug.serving import make_server

    from moonglade import gallery as _gallery
    from tests.conftest import (clear_sealed_caches, pin_daytime_clock,
                                seed_sealed_container)

    # A browser pulls ~40 sub-resources per page; werkzeug's per-request access log buries
    # a real failure's traceback in captured output. Restored on teardown.
    wz_log = logging.getLogger("werkzeug")
    wz_level = wz_log.level
    wz_log.setLevel(logging.ERROR)

    mp = pytest.MonkeyPatch()
    root = tmp_path_factory.mktemp("render-harness")
    config_path = root / "config.json"
    mp.setenv("MOONGLADE_DISABLE_WATCH", "1")
    mp.setattr(core, "_config_path", lambda: config_path)
    mp.setattr(core, "_cfg", {})
    # BEFORE anything below reads achievement state (and before create_app() builds a
    # coded tree): this fixture's own coded tree, and its own sealed pack beside it.
    mp.setattr(branding_mod, "branding_root", lambda: root / "branding")
    mp.setattr(moonglade_paths, "local_path", lambda name: root / name)
    # ...and before the server can answer a single request: the clock this install reads,
    # pinned to a fixed daytime weekday instant (dev/tests/conftest.py::pin_daytime_clock).
    pin_daytime_clock(mp)
    seed_sealed_container(branding_mod._container_path())

    save_catalog(root / "catalog.db", [
        {f: "" for f in CATALOG_FIELDS} | {
            "media_id": str(100 + i), "filename": "harness_%d.png" % i,
            "prompt_preview": "harness row %d" % i,
            "created_at": "2025-01-%02dT00:00:00" % (i + 1)}
        # Row 0 alone carries what a swept catalog holds: the REAL size of the bitmap written
        # below, plus a model. The upscale panel derives its ratio cap from those dimensions,
        # so a fake size would make every assertion about the cap meaningless.
        | ({"width": "900", "height": "600", "model_id": "4242",
            "model_name": "Harness Model", "prompt_full": "harness prompt"} if i == 0 else {})
        # Row 1 is the half-swept state: the size is known but the model never was. That is
        # what a locally imported file looks like once it has a thumbnail, and what any row
        # predating a full meta sweep looks like. It exists so the "no model" case can be
        # tested on its OWN -- the other bare rows also have no size, which disables the
        # ratio slider for an unrelated reason and would mask what is being measured.
        | ({"width": "900", "height": "600"} if i == 1 else {})
        for i in range(6)
    ])
    # A REAL bitmap on disk for the first row, so /full/100 serves a decodable image through
    # its real route (find_image_file -> send_from_directory). It cannot be a page.route stub:
    # the app registers a service worker whose fetch handler already answers `/full/`, and a
    # service worker's own fetch bypasses Playwright's request interception. It has to be a
    # realistic SHAPE too -- every layout assertion about the filters panel is downstream of
    # the image's intrinsic aspect, which a 1x1 placeholder would not have.
    from PIL import Image
    Image.new("RGB", (900, 600), (120, 90, 180)).save(root / "harness_0.png")
    web_accounts_mod.add_or_update_web_user(_USERNAME, _PASSWORD)
    # This module's tests assume an already-onboarded install (the real gallery, not the
    # first-run Setup Wizard) -- app_page()'s boot payload now computes needs_key from
    # a fresh config.json read, and this fixture's config would otherwise have none.
    # test_setup_wizard_onboards_a_genuinely_fresh_install below gets its OWN dedicated
    # server with no key and an empty catalog, precisely so it can exercise the state this
    # one is deliberately configured out of.
    cfg = json.loads(config_path.read_text()) if config_path.exists() else {}
    cfg["PIXAI_API_KEY"] = "sk-render-harness-fake"
    config_path.write_text(json.dumps(cfg))
    # ...and every surface's first-run guide already answered (_seed_guide_seen).
    _seed_guide_seen(root)

    # Same "already-onboarded" reasoning as the API key above, extended to achievements.
    # Two pieces, both load-bearing:
    #
    # 1. The Under-the-Hood earn-state. The Branding tab is gated behind the real
    #    feat that unlocks the Branding tab (owner decision 2026-08-05, `brandingUnlocked` in
    #    useControlPanel.js) -- and conftest's autouse `_isolated_branding` fixture
    #    (correctly) points branding_root() at an empty per-test tmp dir, so the
    #    sweep_telemetry()/sweep_branding_drops() earn paths can never fire in a test:
    #    no marks, nothing to adopt, feat never earned, ✦ Branding button never
    #    renders. test_control_panel_runs_real_jobs_and_manages_a_real_account has been
    #    failing on exactly that since the gate landed (verified: identical failure on
    #    the pre-gate-session baseline; NOT an isolation leak -- the isolation is doing
    #    its job, the gate just shipped without updating this harness). The telemetry
    #    flag below is the REAL persisted earn-state (sweep_branding_drops fires this
    #    exact flag on a real adoption), scoped to this module's own out_dir --
    #    per-test-tmp-independent, no real branding folder involved.
    telem_flag("branding_custom_file", out_dir=root)
    #
    # (The clock-driven flag is NOT written here: the pin above puts this install at a
    #  daytime instant, where the route never writes it, so it is absent at every hour and
    #  the `seen` computation below covers the same set on every run.)
    #
    # 2. Everything earned is pre-marked SEEN, so no toast fires on page load. A truly
    #    fresh state file makes every already-earned achievement "newly earned" on first
    #    fetch, and the celebration overlay (.ach-m2 -- a deliberate full-screen,
    #    click-or-timeout-to-dismiss design, not a bug) blocks every click under it for
    #    4.2-6.4s per achievement. Computed the same way api_achievements itself does
    #    (catalog metrics + telemetry metrics + telemetry sets), so `seen` covers
    #    exactly what the server will report as earned.
    import datetime as _dt
    _telem = load_telemetry(root)
    _metrics = achievement_metrics(root / "catalog.db")
    _metrics.update(telemetry_metrics(root))
    _ach_result = compute_achievements(_metrics, sets=_telem.get("sets", {}))
    _today = _dt.date.today().isoformat()
    _earned_ids = [a["id"] for a in _ach_result["achievements"] if a["earned"]]
    save_ach_state(root, {"seen": _earned_ids, "earned_at": {i: _today for i in _earned_ids}})

    server = make_server("127.0.0.1", 0, create_app(root), threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True,
                              name="render-harness-server")
    thread.start()
    try:
        yield SimpleNamespace(
            base_url="http://127.0.0.1:%d" % server.server_port,
            config_path=config_path, root=root)
    finally:
        server.shutdown()
        thread.join(timeout=5)
        mp.undo()
        # The container caches are process globals: clear them on the way out too, or this
        # module's pack answers the next module's seal check (same two-sided contract
        # conftest's per-test fixture keeps).
        clear_sealed_caches()
        wz_log.setLevel(wz_level)


@pytest.fixture()
def logged_in_page(render_server, render_browser, monkeypatch, request):
    """Factory: `logged_in_page(**viewport)` -> a fresh authenticated page.

    Re-pins `core._config_path` at the harness's own config, undoing conftest's
    per-test redirect for the duration of this test (see the module docstring). A fresh
    context per page keeps cookies/localStorage isolated between tests -- the skin tests
    below write localStorage, and leaking that into the picker tests would be a real
    cross-test coupling.
    """
    monkeypatch.setattr(core, "_config_path", lambda: render_server.config_path)
    # Fail loudly rather than mysteriously if the autouse-before-requested fixture ordering
    # this depends on ever changes: an unpinned path means AUTH_USERS looks empty and every
    # login silently leaves an anonymous session behind.
    assert core._config_path() == render_server.config_path
    contexts = []

    def _open(width=DESKTOP["width"], height=DESKTOP["height"], fresh_account=False,
              **device):
        # fresh_account=True signs in as a brand-new account of its own instead of the
        # module's already-onboarded one: no guide.<surface> keys, so every surface shows
        # its first-run welcome card, exactly as a real first sign-in does.
        # base_url makes page.goto("/loom") resolve against the ephemeral port, so no test
        # has to carry the port around. `device` carries a real phone's identity when a test
        # opens one (IPHONE_PRO_MAX below): user agent, touch, mobile viewport semantics and
        # pixel ratio -- the owner's phone is not a 390-wide desktop window (2026-09-07).
        opts = {"device_scale_factor": 1}
        opts.update(device)
        ctx = render_browser.new_context(viewport={"width": width, "height": height},
                                         base_url=render_server.base_url, **opts)
        # Playwright's 30s default turns "the fix is broken" into a 30s stall per test.
        # 10s is ~6x the slowest real wait here (the Loom bundle boot, ~1.7s) and keeps a
        # genuine regression failing in seconds.
        ctx.set_default_timeout(10_000)
        contexts.append(ctx)
        page = ctx.new_page()
        if fresh_account:
            username = "render-fresh-%d" % next(_FRESH_ACCOUNTS)
            web_accounts_mod.add_or_update_web_user(username, _PASSWORD)
            _login(page, username)
        else:
            _login(page)
        return page

    try:
        yield _open
    finally:
        # #99: a failed call phase leaves its evidence behind (CI uploads the folder).
        rep = getattr(request.node, "rep_call", None)
        if rep is not None and rep.failed:
            _save_failure_evidence(request.node.name, contexts)
        for ctx in contexts:
            ctx.close()


def _save_failure_evidence(test_name, contexts):
    """Save a full-page screenshot and the HTML of each open page to dev/tests/_failures/.
    Best effort with short timeouts: it must never raise or mask the real failure (#99)."""
    try:
        out = Path(__file__).resolve().parent / "_failures"
        out.mkdir(exist_ok=True)
        stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", test_name)[:120]
        n = 0
        for ctx in contexts:
            for page in ctx.pages:
                n += 1
                name = stem if n == 1 else "%s_%d" % (stem, n)
                try:
                    page.screenshot(path=str(out / (name + ".png")), full_page=True, timeout=5_000)
                except Exception:
                    pass
                try:
                    (out / (name + ".html")).write_text(page.content(), encoding="utf-8")
                except Exception:
                    pass
    except Exception:
        pass


# The one route in this app that must never fire for real from a test. Named once so the
# guard below and the contest helpers at the bottom of the file cannot drift apart.
_CONTEST_ENTER_ROUTE = "**/api/contest/enter"

# The library listing's reads (/api/library, with or without a query) and nothing else: a
# "**/api/library*" glob would also catch the Control Panel's /api/library-path.
_LIBRARY_READ = re.compile(r"/api/library(\?|$)")


def _is_confirmed_entry(body):
    """Does this /api/contest/enter body ask the server to actually SUBMIT?

    An unreadable body counts as confirmed on purpose: a guard whose whole job is to prove
    that nothing irreversible happened must fail on anything it cannot prove is harmless.
    """
    try:
        return bool((json.loads(body or "{}") or {}).get("confirm"))
    except (TypeError, ValueError):
        return True


def _put_the_outside_world_offline(mp):
    """Put every remote service the real app reaches from a page load or a Panel open back to the
    answer an OFFLINE machine already gives it, on the MonkeyPatch `mp`, so nothing the tests
    assert changes and nothing leaves the machine (#98; dev/tests/conftest.py's network guard
    fails a test that tries):

      * /api/account and /api/stats (every page boot, for the header chip and the backed-up
        percent), and anything else that asks PixAI for the account -> a PixAI that is unreachable
        (fake_pixai.OfflinePixAI), which the fail-soft paths already answer. `core.USER_ID` is
        pinned so `resolve_user_id` never fires. Unstubbed they reached api.pixai.art and, on the
        refusal, retried with backoff.
      * /api/update/check (the Control Panel opening) -> fetch_releases raises, which
        check_for_update answers as `behind: false` with the reason attached. Unstubbed it
        reached api.github.com.
      * /api/bonjour/status -> no LAN route (bonjour.lan_ip answers None).
      * /api/similar (the viewer's More-like-this) -> a sidecar that is not built. Unstubbed it
        made pixeltable build its CLIP index and ask huggingface.co for the model. The tests that
        are about Similar stand in their own module (_fake_similar_module) after this one.
      * the three direct HTTP roads that do not ride a session: PixAI's public config, the
        public banner GET and the two DELETEs -> they raise PixAIError, as conftest's own
        per-test stubs do."""
    from types import SimpleNamespace

    from moonglade import bonjour as _bonjour
    from moonglade import gallery as _gallery
    from moonglade import inbox as _inbox
    from moonglade import recipes as _recipes
    from tests.fake_pixai import OfflinePixAI

    def _no_release_list(*a, **k):
        raise OSError("offline in tests (#98)")

    def _no_index(*a, **k):
        raise RuntimeError("the similarity index is not built in tests (#98)")

    def _blocked(*a, **k):
        raise core.PixAIError("PixAI is unreachable in tests (offline, #98)")

    mp.setattr(core, "_make_session", lambda *a, **k: OfflinePixAI())
    mp.setattr(core, "USER_ID", "0", raising=False)
    mp.setattr(core, "_config_get", _blocked)
    mp.setattr(_inbox, "_public_get", _blocked)
    mp.setattr(_inbox, "_rest_delete", _blocked, raising=False)
    mp.setattr(_recipes, "_rest_delete", _blocked, raising=False)
    mp.setattr(updater_mod, "fetch_releases", _no_release_list)
    mp.setattr(_bonjour, "lan_ip", lambda: None)
    stub_code_module(mp, "similar", SimpleNamespace(similar=_no_index, count=_no_index))


@pytest.fixture(scope="module", autouse=True)
def _harness_servers_stay_offline():
    """The offline answers above for the module's WHOLE life. The servers here are module-scoped
    and Chromium can still have a request in flight into one when a test ends, in the gap
    between one test's teardown (its function-scoped patches undone) and the next one's setup:
    that request would run the real path, and `resolve_user_id`'s retries would then fail the
    next three or four tests (#98 review, seen at -n 2 / -n 4)."""
    with pytest.MonkeyPatch.context() as mp:
        _put_the_outside_world_offline(mp)
        yield


@pytest.fixture(autouse=True)
def _harness_stays_offline(monkeypatch):
    """The same answers per test, so a test that stands in its own `_make_session`, `similar` or
    `account_info` (patching after this) is put back to the offline answer, not the real one,
    when it ends -- and so conftest's per-test stubs, which these replace, cannot undo them."""
    _put_the_outside_world_offline(monkeypatch)

@pytest.fixture(autouse=True)
def no_confirmed_contest_entry(render_browser):
    """MODULE-WIDE BACKSTOP: no test in this file may submit a CONFIRMED contest entry.

    Entering a contest is an irreversible, PUBLIC account write and PixAI publishes no
    un-enter route -- `moonglade_gallery.py::api_contest_enter` says exactly that in its own
    docstring. Until this fixture existed, the only thing standing between this harness and
    a real one was the `page.route` inside `_open_contests_on_the_phone`: a CONVENTION, not
    a rule. Any test that reached the entry screen by another door -- the lightbox's
    "Enter contest" chip, say, which is precisely what
    `test_the_phone_enters_from_a_picture_with_that_picture_pre_ticked` below now does --
    would have had no interception at all, on a screen whose confirm bar is one click from
    armed. This makes the guarantee structural.

    It hangs off the ONE thing every page in this module has in common: `new_context` on the
    module's single browser, which both page-creating sites (`logged_in_page`'s factory and
    `test_setup_wizard_onboards_a_genuinely_fresh_install`'s own context) go through. So it
    covers a test nobody has written yet, which is the point of a backstop. Each context
    gets two halves, and they do different jobs -- proven against a live chromium, not
    assumed from the docs:

      * `ctx.route()` INTERCEPTS, so a page with no interception of its own can never reach
        the real route. A test's own `page.route` still wins over it (page routes are
        matched before context routes), which is why `_open_contests_on_the_phone`'s own
        interception stays exactly as it was: this is the floor, not a replacement.
      * `ctx.on("request")` RECORDS every body regardless of who fulfils it -- the request
        event fires for intercepted requests too -- so the assertion below sees the helper's
        traffic as well as its own.

    TWO OTHER LAYERS EXIST and neither is a reason to drop this one. The entry screen POSTs
    `confirm: true` only from a press of its confirm bar; and the server short-circuits an
    unconfirmed body before any network call at all (`if not body.get("confirm"): return
    jsonify({"preview": True, ...})` -- the same route's own preview contract, which is why
    the unconfirmed previews these tests DO fire are safe). Both of those stop the
    unconfirmed form. Nothing but this stops the confirmed one.
    """
    seen = []

    def _arm(ctx):
        def _record(req):
            if req.method == "POST" and req.url.endswith("/api/contest/enter"):
                seen.append(req.post_data or "")
        ctx.on("request", _record)
        # The same shape the real route answers an unconfirmed body with, so a page that
        # falls through to here gets the server's own preview instead of an error.
        ctx.route(_CONTEST_ENTER_ROUTE, lambda route: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps({"preview": True, "spends_credits": None})))

    real_new_context = render_browser.new_context

    def _guarded(*args, **kwargs):
        ctx = real_new_context(*args, **kwargs)
        _arm(ctx)
        return ctx

    render_browser.new_context = _guarded
    try:
        yield seen
    finally:
        # Drop the instance attribute rather than re-assigning the bound method, so the
        # shared module-scoped browser is left byte-for-byte as it was found.
        del render_browser.new_context
    confirmed = [b for b in seen if _is_confirmed_entry(b)]
    assert not confirmed, (
        "a CONFIRMED /api/contest/enter left this test: {!r} -- entering a contest is an "
        "irreversible, public account write with no un-enter route".format(confirmed))


# ---------------------------------------------------------------------------
# 0. The hermeticity of this file's own fixtures
# ---------------------------------------------------------------------------
# It is asserted in dev/tests/test_fixture_hermeticity.py, NOT here, and deliberately so: this
# module self-skips without playwright and carries `pytestmark = pytest.mark.render`, which
# pytest.ini advertises as excludable with `-m "not render"`. A suite-wide invariant that
# only speaks when a browser is installed is not an invariant -- under either of those
# conditions, unpinning conftest's session-scoped `_real_coded_tree_pinned_away` would have
# produced a fully green run. That test needs neither browser nor server; it resolves two
# paths, so it belongs in a module every invocation collects.


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _dismiss_any_achievement_toast(page, rounds=4):
    """Click-dismiss EVERY real achievement celebration (.ach-m2) that is up, in turn.

    render_server's fixture pre-seeds `seen` from the harness's INITIAL catalog state
    (suppresses the page-load toast), but a test's own real actions -- a job run, an
    account add -- can organically cross a NEW achievement threshold mid-test (telemetry
    counters, day/session flags), firing a fresh one the pre-seed can't have predicted.
    `.ach-m2` is a deliberate full-screen, click-or-timeout-to-dismiss overlay (by design,
    not a bug -- see `_play()` in gallery/src/notify/ach.js, the 2026-08-08 React-port home
    of the celebration engine), so left alone it blocks every click under it for its real
    4.2-6.4s hold. A no-op when nothing is showing.

    2026-09-07: this used to dismiss ONE moment and return, which is not the same thing as
    clearing the screen -- `celebrate()` pushes onto `_q`, so two achievements earned at
    once are two moments, and the old one-shot's very next click went to the successor
    overlay instead of the control under it. It now loops until the screen is genuinely
    clear, bounded, and says so loudly rather than silently giving up.

    2026-09-07, second pass -- REFINES the loop above, whose stated model of ach.js was
    wrong. That first rewrite waited for `.ach-m2` to reach `state="detached"` and treated
    a following `state="attached"` as "another one is queued", on the belief that `_play()`
    calls `_next()` 500ms AFTER the clicked moment is removed. It does not. `_play()`'s
    `done()` (ach.js:264-268) schedules ONE callback that removes the clicked moment and
    calls `after()` -- which IS `_next` (ach.js:444) -- in the same task, and `_next`
    (ach.js:437-445) is plain synchronous code that ends in `_play()`'s
    `document.body.appendChild(m)` (ach.js:259-260). Old node out, new node in, one tick,
    same `.ach-m2` class. So when a moment really is queued there is NO observable moment
    at which `.ach-m2` matches zero elements, `state="detached"` can never resolve, and the
    helper raised a Playwright TimeoutError in exactly the queued-parade case it was
    written to fix.

    What the loop waits for now is "the moment I clicked is gone", not "the screen went
    empty": hold the clicked element's own handle, then wait until that node is off the
    document OR the front `.ach-m2` is a different node. That is satisfied by both real
    shapes -- the last moment leaving (nothing replaces it) and a queued successor being
    swapped in on the same tick -- so the loop advances to the successor instead of timing
    out on a state ach.js never enters.

    Call it before any interaction a full-screen overlay could swallow, not just once after
    boot. NOT a match for the >3 flood parade (`_floodParade`, owner ruling 2026-09-03):
    there a click RECEDES the moment into the `_trail` instead of removing it, so the node
    keeps its `.ach-m2` class and the count climbs rather than falling. Receded layers drop
    their scrim and pointer events, so they swallow nothing -- but this helper is not the
    thing that clears them.
    """
    for _ in range(rounds):
        toast = page.locator(".ach-m2")
        if not toast.count():
            return
        try:
            handle = toast.first.element_handle(timeout=1000)
        except _PlaywrightTimeout:
            continue                       # it left on its own between the count and here
        if handle is None:
            continue
        try:
            toast.first.click(timeout=1000)
            # Bounded, and deliberately NOT a `.ach-m2` count/detached check: a queued
            # successor is appended in the same task the clicked one is removed in.
            # 500ms removal + the successor's own append, with room for a loaded runner.
            page.wait_for_function(
                "el => !el.isConnected || document.querySelector('.ach-m2') !== el",
                arg=handle, timeout=3000)
        except _PlaywrightTimeout:
            break                          # the assert below reports it
        finally:
            handle.dispose()
    assert not page.locator(".ach-m2").count(), (
        "still an .ach-m2 celebration up after dismissing up to {} of them -- either the "
        "app is firing an unbounded parade or the overlay stopped closing on click".format(
            rounds))


# The desktop sign-in holds on purpose after a successful sign-in: LoginPage.jsx's BUSY_MIN_MS
# (the mascot's "Signing in..." beat) and then WELCOME_HOLD_MS (the welcome line), about 5.6 s
# together, before it moves on to the gallery. The phone page moves on at once. Every desktop
# test used to pay that hold, and every test also waited for the sign-in card's entrance
# animation to finish before Playwright would click it. Signing in is not what those tests are
# about, so _login() shortens both, on the sign-in page only and in the test only: timers of a
# second or more fire at once there, and motion is frozen. The app is untouched, and one test
# (test_the_desktop_sign_in_holds_its_welcome_before_moving_on) still signs in the real way and
# asserts the hold.
_SHORTEN_SIGN_IN_TIMERS_JS = (
    "() => { const st = window.setTimeout;"
    " window.setTimeout = (fn, ms, ...a) => st(fn, ms >= 1000 ? 0 : ms, ...a); }")


def _skip_sign_in_beats(page):
    """Shorten the sign-in page's own holds and freeze its motion (see the note above)."""
    page.evaluate(_SHORTEN_SIGN_IN_TIMERS_JS)
    _freeze_motion(page)


def _sign_in_beats_ms():
    """LoginPage.jsx's (BUSY_MIN_MS, WELCOME_HOLD_MS), read from the source so this harness
    never keeps a second copy of the design's timings."""
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    src = open(os.path.join(repo, "gallery", "src", "components", "LoginPage.jsx"),
               encoding="utf-8").read()
    busy = re.search(r"^const BUSY_MIN_MS = (\d+);", src, flags=re.M)
    hold = re.search(r"^const WELCOME_HOLD_MS = (\d+);", src, flags=re.M)
    assert busy and hold, "LoginPage.jsx no longer declares BUSY_MIN_MS / WELCOME_HOLD_MS"
    return int(busy.group(1)), int(hold.group(1))


# The sign-in page's own clock, for the one test that judges how long the page holds. Installed
# before the page loads, it stamps (performance.now(), ms) the submit click, the moment
# .lgn-welcome enters the DOM, and the moment the page starts leaving, and keeps the stamps in
# localStorage because the page that wrote them is gone when Python reads them (the gallery it
# navigates to is the same origin).
_SIGN_IN_CLOCK_KEY = "mg-sign-in-clock"
_SIGN_IN_CLOCK_JS = (
    "(() => {"
    " if (!location.pathname.startsWith('/login')) return;"
    " const rec = {};"
    " const save = () => { try { localStorage.setItem('" + _SIGN_IN_CLOCK_KEY + "',"
    " JSON.stringify(rec)); } catch (e) {} };"
    " document.addEventListener('click', (e) => {"
    "   if (!('click' in rec) && e.target.closest && e.target.closest('button[type=submit]'))"
    "     { rec.click = performance.now(); save(); } }, true);"
    " new MutationObserver(() => {"
    "   if (!('welcome' in rec) && document.querySelector('.lgn-welcome'))"
    "     { rec.welcome = performance.now(); save(); } })"
    "   .observe(document, { childList: true, subtree: true });"
    " window.addEventListener('beforeunload', () => {"
    "   rec.leaving = performance.now();"
    "   rec.welcome_still_up = !!document.querySelector('.lgn-welcome'); save(); });"
    "})();")

# How far short of a beat the page's own clock may read. The page starts a hold's timer in the
# same task that asks React to show the beat, so the beat reaches the DOM a moment AFTER its
# timer started: 1-2 ms in every one of 25 traced sign-ins (2026-10-19, quiet and with the CPU
# oversubscribed twofold). A quarter of a second is two orders of magnitude over that, and still
# far under the beats it guards.
_SIGN_IN_CLOCK_MARGIN_MS = 250


def _read_sign_in_clock(page):
    """The stamps _SIGN_IN_CLOCK_JS left behind, read once the page has left /login."""
    rec = {}
    for _ in range(50):
        try:
            raw = page.evaluate("k => localStorage.getItem(k)", _SIGN_IN_CLOCK_KEY)
        except _pw.Error:                  # the new document was still being swapped in
            raw = None
        rec = json.loads(raw) if raw else {}
        if all(k in rec for k in ("click", "welcome", "leaving", "welcome_still_up")):
            return rec
        page.wait_for_timeout(100)
    pytest.fail("the sign-in page left no complete clock reading (got {!r}) -- it never showed "
                "its welcome line, never left, or the stamps did not survive the "
                "navigation".format(rec))


def _login(page, username=_USERNAME):
    """Post the real /login form. No bypass, no fabricated session cookie.

    LoginPage.jsx's submit is async (fetch POST /api/login, then a CLIENT-SIDE
    window.location.href navigation on success) -- unlike a native HTML form
    submit, page.click() itself only waits for the click event to dispatch, not
    for that fetch-then-navigate chain. A plain wait_for_load_state right after
    the click can resolve against the CURRENT, already-settled /login page
    before the real navigation has even started (2026-08-02, caught live: the
    POST really did complete, but page.url was still /login afterward).
    expect_navigation ties the wait to the actual navigation instead, whenever
    it actually happens -- the same fix works for a synchronous native submit
    too, so this isn't React-specific plumbing leaking into a shared helper.

    The sign-in page's own holds are shortened first (_skip_sign_in_beats): the account,
    the form and the POST are all real; only the page's wait before it moves on is not."""
    page.goto("/login", wait_until="domcontentloaded")
    _skip_sign_in_beats(page)
    page.fill("input[name=username]", username)
    page.fill("input[name=password]", _PASSWORD)
    # The login's own budget, wider than the context default: on a two-core CI runner the
    # gallery's first load after sign-in (its data calls, then the quiet stretch
    # "networkidle" waits for) took longer than the ~3s left of the 10s default and failed
    # a geometry test that had not even started (2026-09-06). Signing in is not the thing
    # under test; a slow sign-in must not fail it.
    with page.expect_navigation(wait_until="networkidle", timeout=30_000):
        page.click("button[type=submit]")
    assert "/login" not in page.url, (
        "the harness failed to authenticate -- most likely core._config_path() is not "
        "pointing at the harness's own config.json, so AUTH_USERS looked empty")


def _visit(page, path):
    """Navigate and immediately freeze motion, so nothing is ever measured mid-transition."""
    page.goto(path, wait_until="domcontentloaded")
    _freeze_motion(page)


def _freeze_motion(page):
    page.add_style_tag(content=_FREEZE_MOTION_CSS)


def _settle(page):
    """Yield two animation frames: style recalc + layout have both run before we read."""
    page.evaluate("() => new Promise(r => requestAnimationFrame("
                  "() => requestAnimationFrame(r)))")


def test_the_desktop_sign_in_holds_its_welcome_before_moving_on(
        render_server, render_browser, monkeypatch):
    """The one sign-in in this file that does NOT take _login()'s shortcut, so the design beat
    the shortcut skips stays covered (issue #25 pt 2): after a successful desktop sign-in the
    page holds "Signing in..." for BUSY_MIN_MS, then shows the welcome line, and holds that for
    WELCOME_HOLD_MS before it moves on to the gallery.

    The beats are judged on the PAGE's own clock (_SIGN_IN_CLOCK_JS: the click, the welcome line
    entering the DOM, the page starting to leave), not on a stopwatch in Python. A stopwatch
    here reads every event late by however long Python takes to hear of it -- about 0.17 s on a
    quiet machine, and up to 0.9 s with the CPU oversubscribed (traced 2026-10-19: the page held
    the welcome 3.41 s on its own clock in the very runs where Python first saw the line 0.69 s
    and 0.88 s after it appeared). The old form waited a fixed 2.9 s (the hold less half a
    second) after Python saw the line and then asserted the page had not left, so that lag ate
    the half-second and a correct page failed it (once, in a full local run). Python's side of
    this test now only waits for the page to finish leaving; what it asserts is what the page
    itself recorded, to within _SIGN_IN_CLOCK_MARGIN_MS.

    Phase 2 proves both halves non-vacuous: the same sign-in with the shortcut moves on before
    the busy beat would even have ended, so this test can tell a held sign-in from one that
    was not -- and the shortcut every other test relies on really does skip the hold."""
    import time

    busy_ms, hold_ms = _sign_in_beats_ms()
    monkeypatch.setattr(core, "_config_path", lambda: render_server.config_path)

    def _open(clock=False):
        ctx = render_browser.new_context(
            viewport={"width": DESKTOP["width"], "height": DESKTOP["height"]},
            device_scale_factor=1, base_url=render_server.base_url)
        ctx.set_default_timeout(10_000)
        page = ctx.new_page()
        if clock:
            page.add_init_script(_SIGN_IN_CLOCK_JS)
        page.goto("/login", wait_until="domcontentloaded")
        page.fill("input[name=username]", _USERNAME)
        page.fill("input[name=password]", _PASSWORD)
        return ctx, page

    # Phase 1: the real sign-in, untouched -- no shortened timers, no frozen motion.
    ctx, page = _open(clock=True)
    try:
        page.click("button[type=submit]")
        try:
            page.wait_for_selector(".lgn-welcome")
        except _PlaywrightTimeout:
            pytest.fail("no welcome line within 10 s of signing in; the page is at {} -- it "
                        "moved on without its welcome hold, or never signed in".format(page.url))
        assert "/login" in page.url, "the page moved on before its welcome line showed"
        page.wait_for_url(lambda url: "/login" not in url, wait_until="commit")
        clock = _read_sign_in_clock(page)
    finally:
        ctx.close()
    busy_beat = clock["welcome"] - clock["click"]
    hold_beat = clock["leaving"] - clock["welcome"]
    assert busy_beat >= busy_ms - _SIGN_IN_CLOCK_MARGIN_MS, (
        "the welcome line came {:.0f} ms after the click on the page's own clock; the busy "
        "beat is {} ms".format(busy_beat, busy_ms))
    assert clock["welcome_still_up"], (
        "the welcome line was already gone from the page when it started leaving")
    assert hold_beat >= hold_ms - _SIGN_IN_CLOCK_MARGIN_MS, (
        "the page moved on {:.0f} ms after showing its welcome line on its own clock, before "
        "its {} ms welcome hold was over".format(hold_beat, hold_ms))

    # Phase 2: the same sign-in through the shortcut every other test takes.
    ctx, page = _open()
    try:
        _skip_sign_in_beats(page)
        started = time.monotonic()
        with page.expect_navigation(wait_until="commit"):
            page.click("button[type=submit]")
        moved_s = time.monotonic() - started
        assert moved_s < busy_ms / 1000, (
            "with the shortcut the sign-in still took {:.2f}s to move on -- _login() no longer "
            "skips the page's hold, and every desktop test pays it again".format(moved_s))
    finally:
        ctx.close()


# ---------------------------------------------------------------------------
# 4. Deep Focus's veil vs the corner FABs -- RETIRED 2026-08-09
# ---------------------------------------------------------------------------
# This test (test_deep_focus_veil_wins_over_the_corner_fabs) verified that Deep Focus's veil
# painted OVER the OLD floating #jobs-fab, a body-portaled element sitting OUTSIDE
# .lv-overlay's own DOM subtree -- exactly the shape of bug where a z-index comparison alone
# (450 > 401) reads correctly on paper while the veil still visually loses, because the FAB
# was never really competing inside .lv-overlay's stacking context at all.
#
# Claude Design handoff 2026-08-09 (drift item 39) retired that floating FAB entirely. The
# new Activity control (.lv-top-act-wrap, in loom/master-storyboard.jsx's own toolbar) is a
# normal DESCENDANT of .lv-overlay -- confirmed by reading the actual JSX nesting, not
# assumed -- so it was never a candidate for this bug class again: anything Deep Focus's veil
# already covers inside .lv-overlay (which is everything in that subtree, toolbar included)
# covers the new control too, by ordinary DOM stacking, no z-index reconciliation needed. The
# property this test measured (a floating overlay racing a full-screen veil via z-index) no
# longer describes anything real on this page, so there is nothing left to regression-guard --
# keeping the test would mean asserting on a selector (#jobs-fab) that no longer exists.
# `loom/test/loom-df-veil-stacking.test.js`'s own guard (the `.lv-overlay-df` z-index-bump
# mechanism itself, not the FAB it used to protect) is UNTOUCHED and still accurate -- that
# mechanism wasn't removed, it's just no longer load-bearing for the Activity control
# specifically; left in place since nothing here asked it to be pulled out.


# ---------------------------------------------------------------------------
# 4. Skins re-tint real components, and apply before first paint
# ---------------------------------------------------------------------------
# Four of the five skins (the fifth, "moonglade", is the tokens' own default -- no
# data-skin attribute at all).
_SKINS = ["moonglade", "nightfallen", "moonlit", "ember", "verdant"]

_READ_SKIN_JS = """(skin) => {
  if (skin === 'moonglade') document.documentElement.removeAttribute('data-skin');
  else document.documentElement.setAttribute('data-skin', skin);
  const root = getComputedStyle(document.documentElement);
  const header = document.querySelector('header');
  return {
    accentToken: root.getPropertyValue('--accent').trim(),
    headerBackground: getComputedStyle(header).backgroundColor,
    bodyBackground: getComputedStyle(document.body).backgroundColor,
  };
}"""


def test_skins_retint_real_components(logged_in_page):
    """Setting `data-skin` must re-tint an actual rendered component, not just redefine a
    custom property nothing consumes.

    Measured as shipped at 1280x900 -- `<header>`'s computed background-color, which reads
    `var(--mantle)`:
      moonglade   rgb(10, 8, 24)     nightfallen rgb(8, 6, 16)
      moonlit     rgb(8, 13, 21)     ember       rgb(18, 9, 9)
      verdant     rgb(8, 17, 13)
    Five distinct values, so the assertion is "all five differ", which is strictly stronger
    than the brief's "at least two".

    Since the classic cut this measures the React shell at "/" -- its sticky
    `<header class="mgx-hdr">` reads `var(--mantle)` exactly as classic's header did
    (gallery/src/styles/shell.css), so the measured values are unchanged.
    """
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    page.wait_for_selector("header")     # the React bundle must mount App first
    _settle(page)

    seen = {s: page.evaluate(_READ_SKIN_JS, s) for s in _SKINS}
    headers = {s: v["headerBackground"] for s, v in seen.items()}
    assert len(set(headers.values())) == len(_SKINS), (
        "skins do not re-tint <header>: {}".format(headers))
    assert len({v["accentToken"] for v in seen.values()}) == len(_SKINS), (
        "the --accent token itself does not differ per skin: {}".format(
            {s: v["accentToken"] for s, v in seen.items()}))

    # --- phase 2: prove the guard bites, with the real regression shape -- a component
    # that hardcodes its colour instead of reading the token. The token keeps varying;
    # only the rendered component stops. A test that watched only --accent would miss this.
    page.add_style_tag(content="header { background: #000 !important; }")
    _settle(page)
    after = {s: page.evaluate(_READ_SKIN_JS, s) for s in _SKINS}
    assert len({v["headerBackground"] for v in after.values()}) == 1, (
        "a hardcoded header background was injected and the header STILL re-tinted -- the "
        "assertion above is vacuous")
    assert len({v["accentToken"] for v in after.values()}) == len(_SKINS), (
        "sanity: the tokens should still vary; only the component stopped tracking them")


# Records every data-skin mutation from the earliest moment a page script can observe one.
# `document` (not `document.documentElement`, which is still null at init-script time) with
# subtree:true is what makes this observable at all.
_SKIN_TRACE_INIT_JS = """
// Seed the saved skin HERE, in the same document that will read it, rather than in the
// previous one. Setting it before the reload leaves a window in which the outgoing page's
// own scripts can write `skin` again and clobber it -- the reloaded page then applies the
// server default and this fails looking exactly like a broken pre-paint script. Waiting for
// the page's first write (below) narrows that window but cannot close it: under load a
// later write lands after the wait returns. An init script runs before ANY page script in
// the new document, so there is no window left at all.
localStorage.setItem('skin', 'ember');
window.__skinTrace = [];
new MutationObserver(function (records) {
  records.forEach(function () {
    window.__skinTrace.push({
      value: document.documentElement.getAttribute('data-skin'),
      bodyExists: !!document.body,
      readyState: document.readyState,
    });
  });
}).observe(document, { attributes: true, subtree: true, attributeFilter: ['data-skin'] });
"""


def test_saved_skin_is_applied_before_the_body_exists(logged_in_page):
    """The no-flash (FOUC) arrangement, asserted at runtime instead of by grepping for the
    script's text.

    A saved skin is applied by an inline `<script>` in `<head>` specifically so the first
    paint is already tinted. `DESIGN_TOKENS_CSS` is one of T5-CSS's standing extraction
    exclusions for exactly this reason -- externalizing it would put a network round-trip
    in front of first paint. This is the guard that makes that exclusion enforceable.

    Measured as shipped: the first `data-skin` mutation is `value='ember'` with
    `document.body === null` and `readyState === 'loading'` -- i.e. during head parsing,
    before `<body>` is even parsed, therefore before any paint.

    Since the classic cut this measures the React shell at "/" -- APP_PAGE carries the
    same pre-paint inline script in `<head>`, and (2026-08-08 port note) the post-load
    syncSkin() reconcile this test's seeding dance exists for now lives in
    gallery/src/notify/ach.js, bundled into "/" -- same behaviour, new home.
    """
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    # THE RACE THIS TEST FIRST TRIPPED ON, and a live example of why nothing here sleeps:
    # syncSkin() (gallery/src/notify/ach.js since the 2026-08-08 React port; check() runs
    # it from installNotify()) reconciles the pre-paint guess against the server
    # ("server is source of truth") after /api/achievements resolves, and writes the result
    # to localStorage. Seeding 'ember' before that lands gets it overwritten with the
    # server's default, the reloaded page then has nothing to apply, and this test fails
    # looking exactly like a broken pre-paint script. Wait for that write, THEN seed.
    page.wait_for_function("() => localStorage.getItem('skin') !== null")

    # The seed itself now lives INSIDE the init script (see _SKIN_TRACE_INIT_JS) so nothing
    # in the outgoing document can clobber it between here and the reload. The wait above is
    # kept only to prove the app really does persist a skin -- if that ever stops being true
    # this test should fail loudly rather than silently testing our own seed.
    page.add_init_script(_SKIN_TRACE_INIT_JS)      # runs before any page script
    page.reload(wait_until="domcontentloaded")
    try:
        page.wait_for_function("() => window.__skinTrace && window.__skinTrace.length > 0")
    except _PlaywrightTimeout:
        # Turn "the pre-paint script is gone entirely" into a legible failure instead of a
        # bare timeout -- that is exactly what happened when this guard was demonstrated
        # against a source revert that moved the script out of <head>.
        pytest.fail("no data-skin mutation was observed at all: a saved skin is never "
                    "applied, so every load flashes the default theme first")
    first = page.evaluate("() => window.__skinTrace[0]")

    assert first["value"] == "ember", (
        "the saved skin was not the first thing applied (got {!r})".format(first["value"]))
    assert first["bodyExists"] is False and first["readyState"] == "loading", (
        "the saved skin was applied at readyState={!r} with body {} -- it is no longer "
        "running pre-paint in <head>, so the theme will flash".format(
            first["readyState"], "present" if first["bodyExists"] else "absent"))

    # --- phase 2: prove `bodyExists is False` is a discriminating measurement and not
    # something trivially true of every data-skin mutation.
    page.evaluate("() => document.documentElement.setAttribute('data-skin', 'verdant')")
    page.wait_for_function("() => window.__skinTrace.length > 1")
    later = page.evaluate("() => window.__skinTrace[window.__skinTrace.length - 1]")
    assert later["bodyExists"] is True, (
        "a post-load skin change was recorded with body absent -- the pre-paint assertion "
        "above cannot distinguish pre- from post-paint and is vacuous")
# ---------------------------------------------------------------------------
# 6. The Activity control's QUEUED state, rendered -- and rendered IDENTICALLY on both hosts
# ---------------------------------------------------------------------------
# Owner complaint 2026-07-25: a plain generation "goes right to generated and spins until
# done. That's it." A task PixAI has accepted but never dispatched sits at a non-terminal
# status for ~60 minutes and used to draw the same spinning mascot as real work.
#
# Asserted the only way that can see it: read the mascot's COMPUTED animationName. Asserting
# the CSS text alone proves nothing about whether the class reaches the element or wins the
# cascade -- and each host CAN carry its own extra CSS (the Loom shell's own <style>), which
# is precisely the shape of edit that could break one host and not the other (the tray's
# font-family already drifted that way once, 2026-07-21).
#
# RE-PORT 2026-08-09 (Claude Design handoff, drift item 39): the floating #jobs-fab/#jobs-tray
# pair (one shared portaled component, identical ids on both hosts) is retired. Each host now
# mounts its OWN trigger inline in its own header -- gallery/src/components/SeparatorBar.jsx's
# `.mgx-act-wrap .at-chip` vs the Loom's `.lv-top-act-wrap .at-chip` in
# loom/master-storyboard.jsx -- so the TRIGGER selector is host-specific, but everything past
# it (the dropdown panel, the row, the spinner) is the SAME shared `.at-*` markup/CSS on both,
# which is what this test actually verifies stays identical.
#
# _freeze_motion is deliberately NOT used here: it nulls every animation on the page, which
# would make "animationName is none" trivially true and this whole test vacuous.
_TRAY_QUEUED_JS = """() => {
  const item = document.querySelector('.at-panel .at-row');
  const spin = item.querySelector('.at-spin');
  const nel = spin.querySelector('.at-nel');
  const ring = spin.querySelector('.at-ring');
  const pill = item.querySelector('.at-phase');
  const eta = item.querySelector('.at-eta');
  return {
    hasQueuedClass: spin.classList.contains('at-queued'),
    mascotAnimation: getComputedStyle(nel).animationName,
    ringAnimation: getComputedStyle(ring).animationName,
    pillText: pill ? pill.textContent.trim() : null,
    pillTransform: pill ? getComputedStyle(pill).textTransform : null,
    pillColor: pill ? getComputedStyle(pill).color : null,
    etaText: eta ? eta.textContent.trim() : null,
    // The row must still be a visible, laid-out row -- not collapsed to nothing by the
    // extra chips wrapping badly in the panel's ~380px.
    rowWidth: Math.round(item.getBoundingClientRect().width),
    iconVisible: getComputedStyle(nel).display !== 'none',
  };
}"""

# One queued job, stubbed at /api/jobs rather than written into the harness server's own
# jobs.jsonl: the log's collapse/ageing behaviour has thorough coverage in
# dev/tests/test_jobs.py, and what needs a browser is only how the row DRAWS this record.
_QUEUED_JOB = {"jobs": [{
    "job_id": "2037594262049550370", "type": "generate", "label": "Generated",
    "status": "running", "started": False, "eta_seconds": 27,
    "ts": 0, "started_at": 0,
}]}


# The row renders `<img class="at-nel" ...>` with an onError handler that REMOVES the element
# (ActivityRow.jsx's own self-delete, ported from the vanilla row() before it), so on a
# throwaway catalog with no branding/ directory the mascot DELETES ITSELF and there is no
# element left to read an animationName off (this test's first run died exactly there). A
# real install has the file; served here as a 1x1 transparent PNG so the measured DOM matches
# a real one.
_PIXEL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4nGP4zwAAAgIBAG4/xUwAAAAASUVORK5CYII=")


def _open_tray_with_queued_job(page, path):
    page.route("**/api/jobs", lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps(_QUEUED_JOB)))
    page.route("**/branding/nel_spinner.png", lambda route: route.fulfill(
        status=200, content_type="image/png", body=_PIXEL_PNG))
    page.goto(path, wait_until="domcontentloaded")
    # The trigger chip is ALWAYS rendered now (idle or live -- there is no more separate
    # "show" class to wait for; the old floating FAB only existed at all once the tray had
    # something to report). One trigger per page on either host.
    page.wait_for_selector(".at-chip")
    page.click(".at-chip")
    page.wait_for_selector(".at-panel .at-row")
    # The panel's own entrance animation (atSlideIn, 220ms, notify.css) carries a
    # translateY+scale transform that only resolves to `transform:none` once it finishes --
    # _settle()'s two animation frames (~32ms) are nowhere near long enough to guarantee that,
    # so a geometry read right after opening can catch it mid-transform (measured live: a
    # lingering scale(.97) shrank a 380px-wide panel to 368.6px, explained exactly by
    # 380*.97). Polled rather than a fixed sleep so this waits exactly as long as needed, no
    # more -- and freeze_motion is NOT an option here, several callers of this helper
    # (test_queued_generation_stops_the_spinner_on_both_hosts) measure the ring's OWN
    # continuous animationName, which freeze_motion would zero out and make vacuous.
    # A settled `transform: none` (the animation's own "to" keyframe, held via its `both`
    # fill-mode) serializes as the identity matrix, NOT the literal string "none" -- measured
    # live (Chromium): 'matrix(1, 0, 0, 1, 0, 0)'. Accept either serialization rather than
    # assume one.
    page.wait_for_function(
        "() => { const t = getComputedStyle(document.querySelector('.at-panel')).transform;"
        " return t === 'none' || t === 'matrix(1, 0, 0, 1, 0, 0)'; }")
    _settle(page)


def test_queued_generation_stops_the_spinner_on_both_hosts(logged_in_page):
    """The gallery and the Loom render the SAME shared Activity markup/CSS -- ActivityRow.jsx
    + gallery/src/styles/notify.css, built into TWO separate bundles (Vite's app.css for "/",
    esbuild's master-storyboard.bundle.css for /loom) -- so the queued state must be
    measurably identical on both. That is the claim, and this measures it rather than
    inferring it from the source being shared: two build pipelines is exactly how one host's
    bundle could go stale while the other moves on.

    Measured as shipped at 1280x900, on `/` and on `/loom` alike: the icon carries
    `at-queued`, the ring's computed animationName is `none` (a rendering job reads
    `gen-spin`), the phase pill reads "queued" uppercased, and the estimate chip reads
    "est. 27s wait". The mascot's own animationName is checked too but is ALWAYS `none`,
    queued or not -- since the 2026-08-09 fix (owner: "spins weirdly offset") the portrait
    never animates by design (object-position:60% 32% crops it off-center to frame the face;
    rotating that asymmetric crop as a rigid unit made the face itself tumble through every
    orientation), so the ring alone is the real discriminator now.
    """
    seen = {}
    for host, path in (("gallery", "/"), ("loom", "/loom")):
        page = logged_in_page(**DESKTOP)
        _open_tray_with_queued_job(page, path)
        m = page.evaluate(_TRAY_QUEUED_JS)
        seen[host] = m

        assert m["hasQueuedClass"], (
            "{}: the queued row's icon has no at-queued modifier".format(host))
        assert m["mascotAnimation"] == "none", (
            "{}: the mascot has an animationName again ({!r}) -- it must never spin (an "
            "asymmetric object-position crop tumbles the face when rotated as a rigid unit, "
            "the 2026-08-09 bug); this should hold true regardless of queued/running state, "
            "not just here".format(host, m["mascotAnimation"]))
        assert m["ringAnimation"] == "none", (
            "{}: the progress ring is still spinning ({!r}) on a job PixAI has not started -- "
            "motion is what reads as work in progress".format(host, m["ringAnimation"]))
        # The owner's unslop pick 1C (2026-11-03): state labels are sentence case, not uppercased by CSS.
        assert m["pillText"] == "Queued", (
            "{}: phase pill reads {!r}".format(host, m["pillText"]))
        assert m["pillTransform"] == "none", (
            "{}: the phase pill is uppercased again ({!r}); labels are sentence case".format(
                host, m["pillTransform"]))
        assert m["etaText"] == "est. 27s wait", (
            "{}: estimate chip reads {!r}".format(host, m["etaText"]))
        assert m["iconVisible"] and m["rowWidth"] > 200, (
            "{}: the queued row did not lay out ({!r})".format(host, m))

        # --- phase 2, per host: prove the RING measurement discriminates (the mascot's own
        # animationName can't -- it's always "none", queued or not, since the 2026-08-09 fix).
        # Dropping the modifier is the pre-fix state exactly (one spinner for queued and
        # rendering alike); if the ring's animation stays `none` without it, the assertion
        # above proves nothing.
        page.evaluate("() => document.querySelector('.at-panel .at-spin')"
                      ".classList.remove('at-queued')")
        _settle(page)
        reverted = page.evaluate(_TRAY_QUEUED_JS)
        assert reverted["ringAnimation"] == "gen-spin", (
            "{}: removing at-queued left the ring at {!r}".format(
                host, reverted["ringAnimation"]))

    assert seen["gallery"] == seen["loom"], (
        "the shared Activity markup renders the queued state DIFFERENTLY on the two hosts:\n"
        "  gallery: {!r}\n  loom:    {!r}".format(seen["gallery"], seen["loom"]))


_TRAY_GEOMETRY_JS = {
    "gallery": """() => {
        const chip = document.querySelector('.mgx-act-wrap').getBoundingClientRect();
        const cred = document.querySelector('.mgx-cred').getBoundingClientRect();
        const row = document.querySelector('.mgx-sepright').getBoundingClientRect();
        const panel = document.querySelector('.at-panel').getBoundingClientRect();
        return {chipLeft: chip.left, credLeft: cred.left, rowRight: row.right, panelRight: panel.right};
    }""",
    "loom": """() => {
        const chip = document.querySelector('.lv-top-act-wrap').getBoundingClientRect();
        const close = document.querySelector('a.lv-close').getBoundingClientRect();
        const row = document.querySelector('.lv-top').getBoundingClientRect();
        const panel = document.querySelector('.at-panel').getBoundingClientRect();
        return {chipLeft: chip.left, credLeft: close.left, rowRight: row.right, panelRight: panel.right};
    }""",
}


def test_activity_dropdown_reaches_the_true_edge_regardless_of_trigger_position(logged_in_page):
    """Regression guard for a real, live-found bug and its real, live-found fix (both
    2026-08-09/10, same day): the dropdown must always reach the header row's true outer
    edge, and that must hold NO MATTER where the trigger chip itself sits in the row.

    Sequence of events this pins down: the trigger originally sat FIRST in its row, and its
    dropdown (`right:0` anchored to its own small box) fell short of the row's true right
    edge by however wide the sibling chips after it were. The first fix moved the trigger
    itself to be LAST in the row -- which worked, but was never actually shown to the owner
    for approval, only "the dropdown is cut off" was (2026-08-10 correction). The real fix
    decouples the two: `.mgx-sepright` / `.lv-top` (the whole row) is now the panel's
    positioned ancestor, not the trigger's own wrapper, so the panel reaches the true edge
    regardless of where the trigger sits -- letting the trigger go back to its original,
    FIRST position without reintroducing the cutoff. Both properties are asserted below so
    neither a `position:relative` regression on the trigger wrapper NOR a reorder-without-
    approval regression can land silently again.
    """
    for host, path in (("gallery", "/"), ("loom", "/loom")):
        page = logged_in_page(**DESKTOP)
        _open_tray_with_queued_job(page, path)
        g = page.evaluate(_TRAY_GEOMETRY_JS[host])

        assert g["chipLeft"] < g["credLeft"], (
            "{}: the Activity trigger is not before the credits/close chip anymore -- "
            "{!r}".format(host, g))
        assert abs(g["panelRight"] - g["rowRight"]) <= 1, (
            "{}: the dropdown does not reach the row's true right edge (panel right={}, "
            "row right={})".format(host, g["panelRight"], g["rowRight"]))


# ---------------------------------------------------------------------------
# 7. Import overlay -- real files, through the real control, land in the real catalog
# ---------------------------------------------------------------------------
def test_import_overlay_uploads_real_files_and_updates_the_catalog(logged_in_page, render_server):
    """ImportOverlay.jsx (2026-08-02) is a straight port of classic's real, working
    ImportUI onto the React front door -- POST /api/import-local never changed; see
    dev/tests/test_import_local.py for that contract's own thorough coverage (naming,
    zip-slip, localhost-only). What has NOT been proven anywhere else is that the new
    component actually drives it: a real <input type=file>, real multipart bytes, and
    the post-import refresh that is supposed to make a brand-new collection show up in
    the SAME overlay's own picker without a page reload (afterMutation -> fetchCollections
    -> setCollections in App.jsx). A component that renders perfectly but posts the wrong
    field name, or never re-fetches collections, would pass every other test in this
    repo and still be broken -- which is exactly the class of defect this harness exists
    to catch (see the module docstring).
    """
    from PIL import Image

    page = logged_in_page(**DESKTOP)
    _visit(page, "/")

    # Two real, DIFFERENT-sized PNGs: de-dupe is by (name, size), so same-size fixtures
    # would not prove the picker keeps both rows independently.
    f1 = render_server.root / "mgim_upload_a.png"
    f2 = render_server.root / "mgim_upload_b.png"
    Image.new("RGB", (40, 40), (10, 200, 10)).save(f1)
    Image.new("RGB", (80, 80), (200, 10, 10)).save(f2)
    coll_name = "mgim-harness-import"

    page.click('nav[aria-label="Destinations"] button:has-text("Import")')
    page.wait_for_selector('[aria-label="Import into your library"]')
    _settle(page)
    assert "Drop images" in page.inner_text('[aria-label="Import into your library"]'), (
        "the empty-state drop zone did not render")

    page.set_input_files("#mgim-file-input", [str(f1), str(f2)])
    page.wait_for_function("() => document.querySelectorAll('.mgim-row').length === 2")
    names = page.eval_on_selector_all(".mgim-nm", "els => els.map(e => e.textContent)")
    assert set(names) == {"mgim_upload_a.png", "mgim_upload_b.png"}, (
        "the staged rows do not show the two real filenames: {}".format(names))

    # Pick "+ New collection..." and name it -- the inline-entry path, not the plain list.
    page.click(".mgim-collpick")
    page.wait_for_selector(".mgim-collmenu")
    page.click(".mgim-collopt.new")
    page.fill(".mgim-collinput", coll_name)

    page.click(".mgim-go")
    page.wait_for_selector(".mgim-result.ok")
    result_text = page.inner_text(".mgim-result.ok")
    assert "Imported" in result_text and "2" in result_text, (
        "the success banner does not report 2 imported files: {!r}".format(result_text))
    assert coll_name in result_text, (
        "the success banner does not name the collection: {!r}".format(result_text))

    # --- backend truth: real bytes on disk, real catalog rows, source='local' ---
    stored = sorted(p.name for p in (render_server.root / "imported").glob("mgim_upload_*"))
    assert len(stored) == 2, (
        "expected 2 real files copied into imported/, found {}".format(stored))
    rows = [r for r in load_catalog(render_server.root / "catalog.db")
            if r.get("source") == "local" and "mgim_upload" in (r.get("filename") or "")]
    assert len(rows) == 2, "expected 2 new catalog rows for the uploaded files, found {}".format(
        len(rows))
    assert all(coll_name in (r.get("collections") or "") for r in rows), (
        "the uploaded rows are not tagged with the collection entered in the picker: {}".format(
            [r.get("collections") for r in rows]))

    # --- the wiring this test exists for: close, reopen, and the NEW collection must
    # already be offered -- proving afterMutation's fetchCollections() round-trip landed
    # in React state, not just that the server persisted it. The picker (and its menu) only
    # exist once a file is staged, so a third file gets the fresh instance to that branch. ---
    page.click('[aria-label="Import into your library"] button[aria-label="Close"]')
    page.wait_for_selector('[aria-label="Import into your library"]', state="detached")
    page.click('nav[aria-label="Destinations"] button:has-text("Import")')
    page.wait_for_selector('[aria-label="Import into your library"]')
    _settle(page)
    f3 = render_server.root / "mgim_upload_c.png"
    Image.new("RGB", (20, 20), (10, 10, 200)).save(f3)
    page.set_input_files("#mgim-file-input", [str(f3)])
    page.wait_for_selector(".mgim-collpick")
    page.click(".mgim-collpick")
    page.wait_for_selector(".mgim-collmenu")
    offered = page.eval_on_selector_all(
        ".mgim-collopt", "els => els.map(e => e.textContent)")
    assert coll_name in offered, (
        "the collection created a moment ago is not offered on reopen ({!r}) -- the "
        "post-import refresh did not reach the picker without a full page reload".format(
            offered))


# ---------------------------------------------------------------------------
# 9. Control Panel -- a real safe job, a real account added and removed, real
#    branding writes, and the power modal's real ping-poll reconnect (stubbed only
#    where running it for real would kill this module's own shared server)
# ---------------------------------------------------------------------------
def test_control_panel_runs_real_jobs_and_manages_a_real_account(logged_in_page, monkeypatch):
    """ControlPanelOverlay.jsx (2026-08-02) ports classic's /panel page as a modal (owner's
    live correction: "Control panel is now ALSO modal. no separate pages anymore"). Every
    action it drives is real, pre-existing backend -- this proves the wiring end to end
    against render_server's real (if throwaway) config and catalog, EXCEPT server
    stop/restart, which are stubbed: running them for real would kill the module-scoped
    server every other test in this file still needs.

    subprocess.Popen is mocked for the job-console step, matching EVERY test in
    dev/tests/test_panel.py (none of them spawn a real subprocess either -- that is the CLI's
    own test suite's job, not this route's). The real thing this test proves is
    unique to it: that the REACT COMPONENT drives /api/panel/run + /api/panel/status
    correctly, not that a maintenance subprocess itself runs -- that part is already
    covered thoroughly elsewhere.
    """
    # Restart is disabled client-side unless the server reports itself supervised
    # (summary.supervised, from _supervised() -- os.environ["MOONGLADE_SUPERVISED"]).
    # This harness's server isn't launched via Moonglade Launcher, so without this the Restart
    # button would be a disabled no-op and this test could never reach it for real.
    monkeypatch.setenv("MOONGLADE_SUPERVISED", "1")

    import subprocess as _subprocess
    import io as _io
    import time as _time

    class _FakeProc:
        """A brief, deliberate delay before wait() -- an instant-return fake would let the
        background reader thread finish before Playwright's own wait_for_selector ever gets
        a chance to observe the transient 'running' view at all (caught live: the first
        version of this test timed out waiting on a state that had already come and gone
        in milliseconds). Still far faster than a real subprocess spin-up, just not
        literally zero."""
        def __init__(self):
            self.stdout = _io.StringIO("scanning catalog...\n✓ 6 rows checked\n")
        def wait(self):
            _time.sleep(0.6)
            return 0
    monkeypatch.setattr(_subprocess, "Popen", lambda *a, **k: _FakeProc())

    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _settle(page)

    page.click('nav[aria-label="Destinations"] button:has-text("Panel")')
    page.wait_for_selector('[aria-label="Control Panel"]')
    _settle(page)
    # The panel paints "opening the panel..." until /api/panel/summary answers; under load
    # that outlasts _settle (seen 2026-09-07 with a test workflow running beside the
    # harness), so wait for the summary's own text rather than a fixed pause.
    page.wait_for_function(
        "() => /The library/.test(document.querySelector('[aria-label=\"Control Panel\"]')?.innerText || '')",
        timeout=20_000)
    # .mgcp-sidekick renders its JSX literal as written since the quieted look (2026-11-03,
    # sentence-case labels, no text-transform) -- assert what actually renders.
    assert "The library" in page.inner_text('[aria-label="Control Panel"]')

    # --- a REAL safe job: Catalog stats, via the REAL /api/panel/run + /api/panel/status
    # this harness's own real (throwaway) catalog answers. The row's own text ("Catalog
    # stats") and its run button ("run ▸") are siblings, not nested -- select the row
    # by its text, then the button within it. ---
    page.click('.mgcp-checkrow:has-text("Catalog stats") button.mgcp-run')
    page.wait_for_selector(".mgcp-running")
    page.wait_for_selector(".mgcp-running", state="detached")
    assert not page.locator(".mgcp-runerr").count(), (
        "a real, non-destructive job (--catalog-stats) failed against the harness's own "
        "real catalog: {!r}".format(page.locator(".mgcp-runerr").all_inner_texts()))
    # Regression guard (2026-08-02 review): the finished job's own output used to be
    # discarded the instant `running` cleared, so the idle grid never showed a
    # read-only Check action's actual result -- the entire point of running one.
    page.wait_for_selector(".mgcp-runresult")
    assert "6 rows checked" in page.inner_text(".mgcp-runresult")

    # --- Trash sub-overlay: real /api/trash/list against a genuinely empty quarantine. ---
    page.click('div.mgcp-tile:has-text("Trash")')
    # wait for the SETTLED empty-state text, not just the dialog mounting -- it opens
    # showing "0 items"/"Loading..." before its own /api/trash/list fetch resolves and
    # swaps in "Nothing in the trash.", a race this assertion used to lose reliably in CI
    # (consistently slower than local) while passing every time locally (found via 13
    # straight red "Tests" runs on master, 2026-08-09 through 2026-08-10, never checked).
    page.wait_for_selector('[aria-label="Trash"] .mgcp-trashempty:has-text("Nothing in the trash")')
    assert "Nothing in the trash" in page.inner_text('[aria-label="Trash"]')
    page.click('[aria-label="Trash"] button[aria-label="Close"]')
    page.wait_for_selector('[aria-label="Trash"]', state="detached")

    # --- Users sub-overlay: a REAL account added, then REAL-removed via
    # /api/users/add|remove -- proving CSRF, the real add/remove contract, and that the
    # Panel's own account list refreshes without a page reload. ---
    page.click('div.mgcp-tile:has-text("Accounts")')
    page.wait_for_selector('[aria-label="Accounts"]')
    page.fill('[aria-label="Accounts"] input[placeholder="username"]', "harness-added-user")
    page.fill('[aria-label="Accounts"] input[placeholder="password"]', "a-real-test-password-2")
    page.fill('[aria-label="Accounts"] input[placeholder="confirm"]', "a-real-test-password-2")
    page.click('[aria-label="Accounts"] button:has-text("+ Add")')
    page.wait_for_function(
        "() => document.body.innerText.includes('harness-added-user')")
    # .mgcp-useraction is shared with the (2026-08-02) "reset password..." control added
    # to the same row for local sessions -- disambiguate by the real button text.
    page.click('.mgcp-userrow:has-text("harness-added-user") button:has-text("remove")')
    # Session V (handoff §3, 2026-11-23): remove confirms once, in the page, saying its reach.
    page.wait_for_selector('[aria-label="Accounts"] .mgcp-confirm:has-text("signs it out everywhere")')
    page.click('[aria-label="Accounts"] .mgcp-confirm button:has-text("Remove account")')
    page.wait_for_function(
        "() => !document.body.innerText.includes('harness-added-user')")
    page.click('[aria-label="Accounts"] button[aria-label="Close"]')
    page.wait_for_selector('[aria-label="Accounts"]', state="detached")

    # --- Branding tab: a REAL POST /api/branding, picking a real animation from the
    # real MARK_ANIMS list this harness's own settings.json (branding) now persists.
    # The tab is achievement-gated (brandingUnlocked = the feat carrying unlocks: "branding_tab"; the
    # harness seeds branding_custom_file to earn it). Since bundle-v2 the roster is
    # SEALED in the art pack, so that gate can only resolve when the private donor is
    # present -- donor-absent (public CI) the tab never renders. Gate just this block
    # so the rest of this test (jobs, account, trash, power modal) still renders in CI;
    # the branding path stays covered on any donor-present run. ---
    if _SEALED_DONOR.is_file():
        _dismiss_any_achievement_toast(page)
        page.click('button:has-text("✦ Branding")')
        page.wait_for_selector(".mgcp-brandgrid")
        # The 2026-08-06 rebuild: anims are Title-cased chips in the default
        # "Icons, marks & animation" section (Control Panel.dc.html:922-927's chip form
        # over the real MARK_ANIMS values -- "glow" renders as "Glow").
        page.click('.mgcp-animchip:has-text("Glow")')
        page.wait_for_function(
            "() => { const el = document.querySelector('.mgcp-animchip.on'); "
            "return el && el.textContent === 'Glow'; }")

    # --- Power modal: the client-side ping-poll reconnect logic (ported from classic's
    # real _watchServer()), proven against STUBBED /api/server/restart + /api/ping --
    # the real routes would actually kill this module's shared server. The Server section
    # lives in the sidebar, a sibling of the tab content, so it's visible on either tab. ---
    page.route("**/api/server/restart", lambda route: route.fulfill(
        status=200, content_type="application/json", body='{"ok": true, "action": "restart"}'))
    ping_calls = {"n": 0}

    def _ping(route):
        ping_calls["n"] += 1
        # First two calls: still down (the real gap _watchServer() waits to see before it
        # will ever reload). Third call onward: back up -- sawDown was already true by
        # then, so THIS is the call that triggers the real reload.
        if ping_calls["n"] <= 2:
            route.fulfill(status=503, content_type="application/json", body="{}")
        else:
            route.fulfill(status=200, content_type="application/json", body='{"ok": true}')
    page.route("**/api/ping", _ping)

    # Restart now arms on the first click ("Confirm -- Restart?") and only actually fires
    # on the second (2026-08-02 fix -- classic gates the same action behind window.confirm,
    # and the first version of this component fired immediately with zero confirmation).
    page.click('button:has-text("⟳ Restart")')
    page.wait_for_selector('button:has-text("Confirm — Restart?")')
    page.click('button:has-text("Confirm — Restart?")')
    page.wait_for_selector(".mgcp-pwr-card")
    assert "Restarting" in page.inner_text(".mgcp-pwr-title")
    # The stubbed sequence genuinely drives the component to its real
    # window.location.reload() call, on its own timer. ControlPanelOverlay is a modal
    # over the still-mounted App/NavSpine (not a page replacement like LoginPage/
    # SetupWizard), so the nav bar never disappears and is no signal of a reload at all
    # -- caught live: an earlier version of this assertion waited on the nav and passed
    # instantly, before the ping interval had even ticked once. The Panel's OWN dialog
    # detaching is the real signal: only a full reload resets the React tree that owns it.
    page.wait_for_selector('[aria-label="Control Panel"]', state="detached", timeout=15_000)
    assert ping_calls["n"] >= 3, "the reload fired before the down-then-up sequence completed"


# ---------------------------------------------------------------------------
# 7b. "Blur behind popups" -- the per-device toggle, measured as COMPUTED STYLE
# ---------------------------------------------------------------------------
# Owner ruling 2026-09-04 (docs/DECISIONS.md, "the popup blur gets a Control Panel
# toggle"): the backdrop-filter every popup's scrim carries is the largest thing an OPEN
# popup keeps paying for on a weak machine, so it becomes a preference in the browser's own
# storage -- per device, never config.json.
#
# This is exactly the defect class this whole file exists for. loom/test/overlay-open-perf
# .test.js already pins that the override rule EXISTS and is written `!important`; only a
# real engine can answer whether the declaration actually WINS -- the blur reaches these
# scrims from a keyframe, and an author !important outranking an animation is a cascade
# rule, not something a substring search can verify. So the read below is
# getComputedStyle on the live scrim, not the stylesheet text.
#
# _freeze_motion is deliberately NOT used here (same reasoning as the tray test above):
# it sets `animation: none !important`, which would kill the deferred blur keyframe and
# make "backdropFilter is none" trivially true in BOTH states -- the test would pass while
# measuring nothing. Nothing sleeps either: every phase waits on the computed value itself.
_READ_SCRIM_JS = """() => {
  const s = document.querySelector('.mgv-scrim');
  const cs = s ? getComputedStyle(s) : null;
  return {
    found: !!s,
    blur: cs ? (cs.backdropFilter || cs.webkitBackdropFilter || 'none') : null,
    background: cs ? cs.backgroundColor : null,
    opacity: cs ? cs.opacity : null,
    rootFlagged: document.documentElement.classList.contains('mg-noblur'),
    stored: (() => { try { return localStorage.getItem('mg_noblur'); } catch (e) { return 'THREW'; } })(),
  };
}"""

# WAIT FOR THE SETTLED VALUE, NOT THE FIRST FRAME THAT HAS ONE (#54, 2026-09-06).
# The blur reaches this scrim from a KEYFRAME -- `mgvScrimBlur .01s linear .3s forwards`
# (overlays.css) -- so "is it blurred yet" and "has the blur ARRIVED" are two different
# questions, and this predicate only ever asked the first: /blur\(/ matches the interpolated
# blur(0.042px) exactly as happily as the final blur(7px). Both reads below (`before` in
# phase 1, `restored` in phase 5) are taken the instant it goes true, so a read that landed
# inside those 10ms carried a half-grown radius and phase 5's restored == before comparison
# failed on a value that was merely measured too early -- twice on 2026-09-05, in two
# independent full-module runs, green in isolation every time.
# The gate is now the element's OWN animation clock: every CSS animation on the scrim
# reporting `finished`. That is the settled-value poll in its exact form -- an answer from
# the engine rather than a sample-it-twice heuristic that a fast raf could still fool -- and
# it is the same discipline _freeze_motion() enforces for the geometry reads elsewhere in
# this file, applied where freezing is not allowed (the note above: `animation: none` would
# kill the very keyframe under test).
# Strengthening it does not weaken phase 4, which requires this predicate to TIME OUT: the
# same predicate has to have gone true in phase 1 before phase 4 is reached, so it cannot
# quietly become unsatisfiable and pass that step vacuously.
# An engine without getAnimations() reads an empty list and falls back to the plain check.
_SCRIM_BLURRED = ("() => { const s = document.querySelector('.mgv-scrim'); if (!s) return false; "
                  "const a = s.getAnimations ? s.getAnimations() : []; "
                  "if (a.some((x) => x.playState !== 'finished')) return false; "
                  "return /blur\\(/.test(getComputedStyle(s).backdropFilter || ''); }")
# No settle gate on this one, and none needed: `none` here is the author !important of
# html.mg-noblur (overlays.css), which outranks the keyframe outright -- there is no
# interpolation to catch it mid-way, at any moment of the animation's life.
_SCRIM_SHARP = ("() => { const s = document.querySelector('.mgv-scrim'); return !!s && "
                "(getComputedStyle(s).backdropFilter || 'none') === 'none'; }")


def _open_panel(page):
    _dismiss_any_achievement_toast(page)
    page.click('nav[aria-label="Destinations"] button:has-text("Panel")')
    page.wait_for_selector('[aria-label="Control Panel"]')


def test_the_living_librarys_runs_itself_block_renders_and_really_toggles(logged_in_page):
    """The living library on the Panel, in a real browser (2026-09-06).

    Four things, in the order the owner meets them:
      1. the "Runs itself" block exists and leads -- it sits ABOVE the manual grid, which
         is the demotion the scope asked for ("the manual-jobs block shrinks");
      2. every shipped job has a row, each saying how often it runs, when it last ran,
         when it next will, and carrying its own Run now;
      3. a toggle is a REAL round trip to /api/panel/schedule and it sticks across a
         reopen -- not local component state that evaporates;
      4. the rows are the vocabulary that already existed (.mgcp-standing), and none of
         them is wider than the console that holds them -- an element-level assertion
         cannot see a row that has silently overflowed its container, and that is exactly
         the class of break this harness exists for.
    """
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _settle(page)
    _open_panel(page)
    page.wait_for_selector(".mgcp-living")

    # 1. it leads: the block's bottom edge is above the manual grid's top edge.
    box = page.locator(".mgcp-living").bounding_box()
    grid = page.locator(".mgcp-grid").bounding_box()
    assert box["y"] + box["height"] <= grid["y"] + 1, (
        "the Runs-itself block must sit above the manual grid -- that ordering IS the "
        "Control Panel demoting (block {}, grid {})".format(box, grid))

    # 2. a row per shipped job, each with a Run now
    text = page.inner_text(".mgcp-living")
    for label in ("Published-artwork sweep", "Sync now", "Sync i2v videos",
                  "Reconcile deleted", "Top up Similar", "Full re-walk",
                  "Rebuild ALL thumbnails"):
        assert label in text, "%r has no row in the Runs-itself block" % label
    assert "last ran" in text and "60 days" in text     # the staleness backstop, in words
    rows = page.locator(".mgcp-living .mgcp-standing")
    assert rows.count() >= 7
    assert page.locator('.mgcp-living button.mgcp-run:has-text("Run now")').count() >= 7

    # 3. a REAL toggle: flip the sweep off, and it is still off after closing and
    #    reopening the Panel (i.e. it went to the server, not to component state).
    sweep = page.locator('.mgcp-living .mgcp-standing:has-text("Published-artwork sweep")')
    assert sweep.locator("button.mgcp-standing-toggle").inner_text().strip() == "on"
    sweep.locator("button.mgcp-standing-toggle").click()
    page.wait_for_function(
        "() => { const r = [...document.querySelectorAll('.mgcp-living .mgcp-standing')]"
        ".find((e) => e.textContent.includes('Published-artwork sweep')); "
        "const b = r && r.querySelector('button.mgcp-standing-toggle'); "
        "return b && b.textContent.trim() === 'off'; }")
    page.click('[aria-label="Control Panel"] button[aria-label="Close"]')
    page.wait_for_selector('[aria-label="Control Panel"]', state="detached")
    _open_panel(page)
    page.wait_for_selector(".mgcp-living")
    assert page.locator(
        '.mgcp-living .mgcp-standing:has-text("Published-artwork sweep") '
        "button.mgcp-standing-toggle").inner_text().strip() == "off"
    # put it back, so this test leaves the harness's shared server as it found it
    page.locator('.mgcp-living .mgcp-standing:has-text("Published-artwork sweep") '
                 "button.mgcp-standing-toggle").click()
    page.wait_for_function(
        "() => { const r = [...document.querySelectorAll('.mgcp-living .mgcp-standing')]"
        ".find((e) => e.textContent.includes('Published-artwork sweep')); "
        "const b = r && r.querySelector('button.mgcp-standing-toggle'); "
        "return b && b.textContent.trim() === 'on'; }")

    # 4. no row overflows the console that holds it
    overflow = page.evaluate(
        "() => { const host = document.querySelector('.mgcp-living'); "
        "const w = host.getBoundingClientRect().width; "
        "return [...host.querySelectorAll('.mgcp-standing')]"
        ".filter((r) => r.scrollWidth > Math.ceil(w) + 1).length; }")
    assert overflow == 0, "%d Runs-itself row(s) overflow the block" % overflow


def test_blur_behind_popups_toggles_the_real_backdrop_filter(logged_in_page):
    """The Panel's own scrim is the subject AND the surface carrying the switch.

    Four things get proved, in the order a person would meet them:
      1. by default the scrim really is blurred (so step 2 is not vacuous),
      2. flipping the toggle clears the blur on a popup that is ALREADY OPEN,
      3. the dark scrim itself is untouched -- same colour, same opacity,
      4. after a reload the class is on <html> before any popup exists, and the
         scrim comes up sharp and STAYS sharp past the deferred keyframe's delay.
    """
    page = logged_in_page(**DESKTOP)
    # Not _visit(): see the freeze-motion note above.
    page.goto("/", wait_until="domcontentloaded")
    _settle(page)
    _open_panel(page)

    # 1. THE DEFAULT. An install that has never touched this looks exactly as it always
    #    has. The wait is on the blur landing, which also proves the deferred keyframe
    #    (asserted structurally in loom/test/overlay-open-perf.test.js) really fires.
    page.wait_for_function(_SCRIM_BLURRED)
    before = page.evaluate(_READ_SCRIM_JS)
    assert before["found"]
    assert "blur(" in before["blur"], before
    assert before["rootFlagged"] is False
    assert before["stored"] in (None, ""), (
        "a fresh browser context must carry no stored preference: {!r}".format(before["stored"]))

    # 2. THE FLIP, on the open popup. No reload, no reopen -- the class lands on <html>
    #    and the scrim under this very Panel goes sharp.
    page.click('.mgcp-tile:has-text("Blur behind popups") button.mgcp-bjtoggle')
    page.wait_for_function(_SCRIM_SHARP)
    after = page.evaluate(_READ_SCRIM_JS)
    assert after["blur"] == "none", after
    assert after["rootFlagged"] is True
    assert after["stored"] == "1", "the preference must persist to this browser's storage"

    # 3. ONLY THE BLUR MOVED. The owner asked for a blur toggle, not a scrim toggle: the
    #    popup still lands on the same dark layer, the gallery behind it is merely sharp.
    assert after["background"] == before["background"], (
        "the dark scrim changed colour: {!r} -> {!r}".format(before["background"], after["background"]))
    assert after["opacity"] == before["opacity"]

    # 4. THE BOOT ORDER, measured. main.jsx applies the class at module scope, above
    #    createRoot -- so on a fresh load it is already on <html> with no popup open at
    #    all, and the scrim that opens next is never blurred for a frame.
    page.goto("/", wait_until="domcontentloaded")
    _settle(page)
    assert page.evaluate("() => document.documentElement.classList.contains('mg-noblur')"), (
        "the preference was not applied at boot -- a popup opened on the first frame "
        "would paint blurred")
    assert not page.evaluate("() => !!document.querySelector('.mgv-scrim')"), (
        "no scrim should exist yet; this assertion is what makes the one above a "
        "statement about BOOT rather than about an already-open overlay")
    _open_panel(page)
    page.wait_for_function(_SCRIM_SHARP)
    # ...and it stays sharp past the moment the deferred keyframe would otherwise have
    # switched the blur on (.3s). Waiting for the OPPOSITE and requiring a timeout is what
    # makes this a real assertion about the keyframe being overridden, not just about the
    # first frame after open.
    with pytest.raises(_PlaywrightTimeout):
        page.wait_for_function(_SCRIM_BLURRED, timeout=1200)

    # 5. AND BACK. A one-way switch would pass every assertion above.
    page.click('.mgcp-tile:has-text("Blur behind popups") button.mgcp-bjtoggle')
    page.wait_for_function(_SCRIM_BLURRED)
    restored = page.evaluate(_READ_SCRIM_JS)
    assert restored["rootFlagged"] is False
    assert restored["stored"] == "", "on writes the empty string, never a stray '1'"
    assert restored["blur"] == before["blur"], (
        "turning it back on must restore the SAME blur, not a different radius")


# ---------------------------------------------------------------------------
# 8. Setup Wizard -- a genuinely fresh install, real key save, real needs_key flip,
#    live sync progress, and the honest failure path
# ---------------------------------------------------------------------------
@pytest.fixture()
def fresh_install_server(tmp_path_factory, monkeypatch):
    """A genuinely fresh install: empty catalog, no PIXAI_API_KEY -- exactly the state
    SetupWizard exists for. Its OWN server, separate from the module's shared
    `render_server` -- that fixture is deliberately configured OUT of this state (see its
    own comment) so the rest of the module can keep assuming an already-onboarded install;
    this is the one test that needs the state it was configured out of.

    It pins its own coded tree and seeds its own sealed pack, exactly as `render_server`
    above does and through the same conftest helper. It is function-scoped, so conftest's
    autouse `_isolated_branding`/`_sealed_roster_container` have already pinned a per-test
    tmp dir by the time this runs -- but that is an ordering rule (autouse first, within a
    scope), not a property of this fixture, and the 2026-09-10 bug was precisely a fixture
    whose isolation came from somewhere else. Pinning here means this server's tree and
    pack are ones this fixture wrote, whatever scope it is later given. It pins its own
    clock for the same reason -- and because "fresh" has to mean fresh at every hour: at
    the pinned daytime instant the route writes no clock-driven flag, so this install
    carries none, which is the state a real first-run install is in."""
    import logging
    from types import SimpleNamespace

    from werkzeug.serving import make_server

    from moonglade import gallery as _gallery
    from tests.conftest import (clear_sealed_caches, pin_daytime_clock,
                                seed_sealed_container)

    wz_log = logging.getLogger("werkzeug")
    wz_level = wz_log.level
    wz_log.setLevel(logging.ERROR)

    root = tmp_path_factory.mktemp("render-harness-fresh")
    config_path = root / "config.json"
    monkeypatch.setenv("MOONGLADE_DISABLE_WATCH", "1")
    monkeypatch.setattr(core, "_config_path", lambda: config_path)
    monkeypatch.setattr(core, "_cfg", {})
    # BEFORE create_app() builds a coded tree, and before anything reads achievement
    # state: this fixture's own coded tree, and its own sealed pack beside it.
    monkeypatch.setattr(branding_mod, "branding_root", lambda: root / "branding")
    monkeypatch.setattr(moonglade_paths, "local_path", lambda name: root / name)
    seed_sealed_container(branding_mod._container_path())
    # ...and the clock, before the server can answer anything. "Fresh" here means no key and
    # no catalog, which is what the Setup Wizard is measured against; it also has to mean an
    # install that reads none of its state off the wall clock (conftest::pin_daytime_clock).
    pin_daytime_clock(monkeypatch)
    # /api/setup/save-key used to derive its path from core.__file__'s directory instead of
    # core._config_path(), and MISSING a second redirect for that once caused a real test to
    # overwrite the checkout's actual config.json with a fake key, live, 2026-08-02. Since
    # Wave 4 every config.json reader and writer goes through core._config_path() (pinned
    # above), and dev/tests/test_config_path_routing.py holds that with a decoy.
    save_catalog(root / "catalog.db", [])          # genuinely empty -- no rows at all
    web_accounts_mod.add_or_update_web_user(_USERNAME, _PASSWORD)

    server = make_server("127.0.0.1", 0, create_app(root), threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True,
                              name="render-harness-fresh-server")
    thread.start()
    try:
        yield SimpleNamespace(base_url="http://127.0.0.1:%d" % server.server_port,
                              config_path=config_path)
    finally:
        server.shutdown()
        thread.join(timeout=5)
        # The container caches are process globals -- clear them on the way out, the same
        # two-sided contract `render_server` and conftest's per-test fixture both keep.
        clear_sealed_caches()
        wz_log.setLevel(wz_level)


def test_setup_wizard_onboards_a_genuinely_fresh_install(
        fresh_install_server, render_browser, monkeypatch):
    """SetupWizard.jsx (2026-08-02) is a full-fidelity port of the DC's theatrical 4-phase
    onboarding -- intro carousel, key entry, sync, ready -- driven by the SAME real
    endpoints classic's own plainer "paste a key / sync now" banner already used
    (/api/setup/save-key, /api/panel/run, /api/panel/status, /api/stats). This proves the
    whole chain against a server that starts in the exact state the wizard exists for:
    no account key, zero catalog rows.

    The key-save step is real end to end (real POST, real config.json write, mocked only
    `core.account_info` -- the same substitution dev/tests/test_setup_wizard.py already uses,
    since this harness has no real PixAI credential to validate against). The sync step
    cannot be: a real `--sync` subprocess needs a real, working PixAI account, which does
    not exist here either. Its three endpoints are stubbed with REALISTIC shapes instead
    (a genuine failure with real-looking traceback lines, then a genuine success with live
    done/total/new progress and real-shaped final counts) -- proving SetupWizard's own
    polling/error/retry/reveal logic, which is the part that is actually new here; the
    backend contract itself is already covered by dev/tests/test_setup_wizard.py and classic's
    own years of use.
    """
    ctx = render_browser.new_context(viewport={"width": DESKTOP["width"], "height": DESKTOP["height"]},
                                     device_scale_factor=1, base_url=fresh_install_server.base_url)
    ctx.set_default_timeout(10_000)
    try:
        page = ctx.new_page()
        _login(page)
        _freeze_motion(page)
        _settle(page)

        # --- stub the sync-phase endpoints FIRST, before any interaction -- SetupWizard's
        # own useEffect fires startSync() the INSTANT phase becomes 'sync' (no button click
        # gates it, matching the DC's single continuous phase machine), so registering these
        # after clicking Authenticate is too late: a real, unstubbed sync subprocess would
        # already be underway against this harness's fake key before the stub ever attaches
        # (caught live -- the first version of this test raced exactly that and timed out
        # waiting on progress numbers a real, doomed subprocess was never going to produce).
        # A real subprocess sync needs a real, working PixAI account this harness doesn't
        # have; page.route persists across the reload below, so one registration covers
        # both times 'sync' is entered. ---
        run_calls = []

        def _run(route):
            run_calls.append(route.request.post_data)
            if len(run_calls) == 1:
                # This first call is the auto-trigger fired by the natural key-save ->
                # 'sync' transition, BEFORE the reload below -- not the run this test
                # actually observes. A harmless one-shot "busy" error keeps it from ever
                # starting to poll (startSync() returns on d.error before scheduling the
                # interval), so it cannot interleave with the sequence asserted on below.
                route.fulfill(status=200, content_type="application/json",
                              body=json.dumps({"error": "a job is already running"}))
                return
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps({"ok": True, "action": "sync", "label": "Sync now"}))
        page.route("**/api/panel/run", _run)

        status_calls = {"n": 0}

        def _status(route):
            status_calls["n"] += 1
            n = status_calls["n"]
            if n == 1:
                body = {"status": "running", "rc": None, "lines": [],
                        "progress": {"done": 3, "total": 40, "new": 3, "pct": 7.5}}
            elif n == 2:
                body = {"status": "failed", "rc": 1, "progress": None,
                        "lines": ["Traceback (most recent call last):",
                                 "requests.exceptions.ConnectionError", "sync aborted"]}
            elif n == 3:
                body = {"status": "running", "rc": None, "lines": [],
                        "progress": {"done": 12, "total": 40, "new": 12, "pct": 30.0}}
            else:
                body = {"status": "done", "rc": 0, "progress": None, "lines": []}
            route.fulfill(status=200, content_type="application/json", body=json.dumps(body))
        page.route("**/api/panel/status", _status)

        page.route("**/api/stats", lambda route: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps({"images": 5029, "videos": 41, "collections": 6,
                            "local_tasks": 4100, "server_tasks": 4100, "coverage_pct": 100.0})))

        # --- intro: real clicks through the real 4-slide carousel, Back really goes back ---
        assert page.inner_text(".wz-slidehead") == "Welcome to the Athenaeum"
        for _ in range(3):
            page.click(".wz-next")
        assert page.inner_text(".wz-slidehead") == "One composer, every craft"
        assert page.inner_text(".wz-next") == "Let's set up my key →"
        page.click(".wz-back")
        assert page.inner_text(".wz-slidehead") == "Weave shots into a story"
        page.click(".wz-next")
        page.click(".wz-next")  # -> phase 'key'

        # --- key: a REAL POST /api/setup/save-key; only account_info is mocked (the same
        # substitution dev/tests/test_setup_wizard.py uses -- this harness has no real key) ---
        monkeypatch.setattr(account_api_mod, "account_info",
                            lambda session, raise_on_error=False: {"quotaAmount": 777})
        page.fill(".wz-keyinput", "sk-harness-fake-key")
        page.click(".wz-authbtn")
        page.wait_for_selector(".wz-synchead")  # phase flipped to 'sync'
        cfg = json.loads(fresh_install_server.config_path.read_text())
        assert cfg["PIXAI_API_KEY"] == "sk-harness-fake-key", (
            "the real key was not written to config.json by the real route")

        # --- reload proves the flip is real SERVER-SIDE state, not just client memory:
        # needs_key must now be false, landing directly on 'sync' (skipping intro/key). ---
        page.reload(wait_until="domcontentloaded")
        page.wait_for_selector(".wz-synchead")
        boot = page.evaluate("() => window.MG_BOOT")
        assert boot["needs_key"] is False and boot["catalog_empty"] is True, (
            "boot payload after the real key save: {!r}".format(boot))

        page.wait_for_function(
            "() => (document.querySelector('.wz-reveal-v') || {}).textContent === '3 / 40'")
        page.wait_for_selector(".wz-syncerr")
        assert "ConnectionError" in page.inner_text(".wz-syncerr"), (
            "the real subprocess's own traceback lines did not reach the error banner")
        page.click(".wz-retrybtn")
        # 3, not 2: call 1 was the harmless pre-reload auto-trigger (never observed), call
        # 2 was the reload's own natural auto-trigger (the one that just failed above),
        # call 3 is this explicit retry click.
        assert len(run_calls) == 3, "clicking Try again did not re-POST /api/panel/run"

        page.wait_for_function(
            "() => (document.querySelector('.wz-reveal-v') || {}).textContent === '12 / 40'")
        page.wait_for_selector(".wz-readyhead")
        assert page.inner_text(".wz-readyhead") == "Welcome home."
        ready_body = page.inner_text(".wz-readybody")
        assert "5,029 images" in ready_body and "41 videos" in ready_body and "6 collections" in ready_body, (
            "the ready phase does not show the real /api/stats numbers: {!r}".format(ready_body))

        with page.expect_navigation(wait_until="domcontentloaded"):
            page.click(".wz-enterbtn")
        assert page.url == fresh_install_server.base_url + "/"
        # The stubbed sync never touched the REAL catalog (still genuinely empty), so
        # landing back on the wizard -- now needs_key: false for real -- is the honest
        # outcome, not a test bug. This is the property that actually matters: the key
        # save from earlier survived the navigation as real server state.
        boot_after = page.evaluate("() => window.MG_BOOT")
        assert boot_after["needs_key"] is False
    finally:
        ctx.close()



def test_tracker_spin_ring_renders_as_a_true_circle_not_an_ellipse(logged_in_page):
    """A second, independent bug hiding behind the 2026-08-09 face-tumble fix above: owner
    caught it on a SECOND recording after that fix shipped, still "wonky". The spinner's icon
    box was a flex CHILD of a narrower parent but declared its own wider width with no shrink
    override -- a flex item's default flex-shrink:1 compresses its WIDTH to fit the narrower
    parent while its explicit HEIGHT is untouched (flexbox only resizes the main axis),
    measured live via getBoundingClientRect as genuinely non-square before the fix. The ring's
    `inset` on that non-square box made it an ELLIPSE, and animating an ellipse's rotation
    visibly bulges/narrows as it turns -- exactly the "wonky, offset" look, independent of
    which crop the portrait itself carries. Fix: flex-shrink:0 on the spin box. Asserted as
    real rendered geometry (not CSS text presence) because that is exactly the kind of
    mismatch a shrink-eligible flex child creates invisibly -- the declared width was never
    the lie, the cascade was.

    Re-port note 2026-08-09 (Claude Design handoff, drift item 39): `.jt-spin`/`.jt-ic`/
    `.gen-ring` -> `.at-spin`/`.at-ic`/`.at-ring` (the header-docked Activity control's own
    prefix). The old 34px-vs-48px mismatch is gone in the new markup (`.at-ic` and `.at-spin`
    both declare 44px now), but flex-shrink:0 stays on `.at-spin` as a guard -- this test still
    measures the real box, not just trusts the declared value.
    """
    page = logged_in_page(**DESKTOP)
    _open_tray_with_queued_job(page, "/")
    page.evaluate("() => document.querySelector('.at-panel .at-spin').classList.remove('at-queued')")
    _settle(page)
    geo = page.evaluate("""() => {
        const spin = document.querySelector('.at-panel .at-spin');
        const ring = spin.querySelector('.at-ring');
        const r = el => { const b = el.getBoundingClientRect(); return {w: b.width, h: b.height}; };
        return {spin: r(spin), ring: r(ring)};
    }""")
    assert abs(geo["spin"]["w"] - geo["spin"]["h"]) < 0.5, (
        ".at-spin is not square ({!r}) -- a flex child of a narrower parent shrinking its "
        "own declared width again".format(geo["spin"]))
    assert abs(geo["ring"]["w"] - geo["ring"]["h"]) < 0.5, (
        ".at-ring is not square ({!r}) -- it renders an ellipse, which bulges/narrows as it "
        "rotates instead of spinning cleanly".format(geo["ring"]))


# ---------------------------------------------------------------------------
# 8. The phone's ◈ Similar: viewer door -> results -> token -> the library back
# ---------------------------------------------------------------------------
def _fake_similar_module(hits):
    """A stand-in for `moonglade_similar`, the optional CLIP sidecar.

    The real module needs pixeltable + a built index, which no test machine here has, so
    the live route would answer `images: []` + an error line and only the EMPTY path
    would ever be exercised. This is patched into `sys.modules` for one test, so
    `moonglade_gallery.api_similar`'s own in-handler `import moonglade_similar` picks it
    up and EVERY OTHER PART of the route stays real -- the login gate, the media_id and
    on-disk-file lookups, the per-hit `get_row` catalog reads, the response shape the
    client renders. Only the CLIP maths is faked, because only the CLIP maths is absent.
    """
    from types import SimpleNamespace
    return SimpleNamespace(
        similar=lambda path, k=24, exclude_media_id=None: [
            (mid, score) for mid, score in hits if mid != exclude_media_id][:k],
        count=lambda: len(hits),
    )


# The one harness row with a real bitmap on disk (render_server writes harness_0.png for
# it), which find_image_file has to resolve before /api/similar will look for neighbours
# at all -- so every door pressed below is pressed on this picture.
_DOOR_TILE = '.glm-tile:has(img[src="/thumbs/100.jpg"])'


def test_phone_similar_door_opens_results_and_the_token_puts_the_library_back(
        logged_in_page, monkeypatch):
    """The phone half of B2's one-system Similar, end to end at a real 390px viewport.

    Owner, 2026-09-05: the phone's ◈ Similar was left a stub toast and the carve-out
    written into the changelog, on the claim that the phone had nowhere to put the token.
    It has a search field (GalleryMobile.jsx's `.glm-search`), so this pins the whole
    round trip the desktop already has: the full-screen viewer's ◈ Similar chip is a real
    DOOR, the lookalikes take the grid's place, the dismissible ◈ token rides in the
    search bar with the match count, and ✕ puts the library back with its own state --
    query, tiles, scroll offset -- untouched.

    Everything below is the real app against the real Flask route; only the absent CLIP
    sidecar is stubbed (see _fake_similar_module).
    """
    import sys
    stub_code_module(monkeypatch, "similar",
                     _fake_similar_module([("101", 0.91), ("102", 0.88), ("103", 0.77)]))

    # 390 wide and 700 tall, a smaller phone than PHONE's 844: since the 2026-11-19 layout (look
    # pick B) the header is ~90 px instead of 172, and on the module's six rows a 390x844 library
    # now has no scroll range at all -- this test needs a real non-zero offset to round-trip.
    page = logged_in_page(width=PHONE["width"], height=700)
    _visit(page, "/")
    page.wait_for_selector(".glm-grid .glm-tile")
    _dismiss_any_achievement_toast(page)

    # The phone really does have a search field -- the premise the carve-out denied.
    assert page.locator(".glm-search input").count() == 1
    page.fill(".glm-search input", "harness")
    tiles_before = page.locator(".glm-grid .glm-tile").count()

    # A tap opens the full-screen viewer (GalleryMobile's tapView -> LightboxMobile).
    # Clear the screen first: a full-screen .ach-m2 swallows this tap, and this test's own
    # page load can cross a threshold the module fixture's `seen` pre-seed never saw.
    _dismiss_any_achievement_toast(page)
    page.locator(_DOOR_TILE).click()
    page.wait_for_selector(".lbm-root")
    # Put the library at a known offset UNDER the viewer -- the offset is set here rather
    # than before the tap because Playwright scrolls the tile into view to click it, which
    # moves .glm-body itself. This is the number that has to come back.
    #
    # 2026-09-07, order-independence: the offset used to be a hardcoded 40, which only fits
    # because SOME EARLIER TEST grew the module-scoped catalog (the import-overlay test
    # writes real rows into the same render_server catalog). On the fixture's own six rows
    # .glm-body overscrolls by 15px, so scrollTop clamped to 15 and this assertion failed --
    # alone, and under any -k that deselected the importer. The number now comes from the
    # live scroller, capped at the same 40; what the assertion actually needs is a non-zero
    # offset that survives the round trip, and that is what it now demands.
    scroll_before = page.evaluate("""() => {
        const b = document.querySelector('.glm-body');
        b.scrollTop = Math.min(40, b.scrollHeight - b.clientHeight);
        return b.scrollTop;
    }""")
    _settle(page)
    scroll_before = page.evaluate("() => document.querySelector('.glm-body').scrollTop")
    assert scroll_before > 0, (
        "the phone's library scroller would not take a test offset ({!r}) -- the restore "
        "assertion below would be vacuous".format(scroll_before))

    # ...and the viewer's Similar is a DOOR now, wearing the app's one mark, not a toast.
    chip = page.locator(".lbm-actsrow .lbm-similar")
    assert chip.count() == 1
    assert "◈" in chip.inner_text()
    # Same guard again: the tile tap itself is a real action, so a fresh moment can be up
    # over the viewer by now and the chip click would land on the overlay instead.
    _dismiss_any_achievement_toast(page)
    chip.click()

    # The viewer closes, the lookalikes take the GRID's place, and the token is up.
    page.wait_for_selector(".lbm-root", state="detached")
    page.wait_for_selector(".simres-grid .simres-card")
    assert page.locator(".glm-grid").count() == 0, "the library grid is still rendered under Similar"
    assert page.locator(".glm-pager").count() == 0, "the library's pager rode along into Similar"
    tok = page.locator(".glm-simtok")
    assert tok.count() == 1, "no ◈ token in the phone's search bar"
    assert "◈ Similar to this" in tok.inner_text()
    # the token carries the SOURCE picture's own thumb, so "similar to what?" is answered
    assert page.locator(".glm-simtok-th").get_attribute("src") == "/thumbs/100.jpg"
    assert "3 matches" in page.locator(".glm-simcount").inner_text()
    # three neighbours + the badged source tile leading the set
    assert page.locator(".simres-card").count() == 4
    assert page.locator(".simres-card.is-source").count() == 1
    # the token sits inside the real search bar, not floating somewhere else...
    assert page.evaluate(
        "() => document.querySelector('.glm-bar')"
        ".contains(document.querySelector('.glm-simtok'))")
    # ...on its OWN line, below the field, rather than crushing it (the phone's one
    # deliberate deviation from the desktop token's placement)
    geo = page.evaluate("""() => {
        const f = document.querySelector('.glm-search input').getBoundingClientRect();
        const t = document.querySelector('.glm-simtok').getBoundingClientRect();
        return {fieldW: f.width, fieldBottom: f.bottom, tokTop: t.top};
    }""")
    assert geo["tokTop"] >= geo["fieldBottom"] - 1, "the token is beside the field, not under it"
    assert geo["fieldW"] > 200, (
        "the search field was crushed to {:.0f}px by the token".format(geo["fieldW"]))
    # a phone has no hover, so a result's own ◈ door must be visible without one
    assert page.evaluate(
        "() => getComputedStyle(document.querySelector('.simres-door')).opacity") == "1"
    # ...and the results are laid out for a phone, not in the desktop's one 210px column
    cols = page.evaluate(
        "() => getComputedStyle(document.querySelector('.simres-grid'))"
        ".gridTemplateColumns.split(' ').length")
    assert cols == 2, "the lookalikes render {} column(s) on a 390px phone".format(cols)

    # ✕ puts the library back EXACTLY: same query, same tiles, same place on the page.
    page.locator(".glm-simtok-x").click()
    page.wait_for_selector(".glm-grid .glm-tile")
    assert page.locator(".glm-simtok").count() == 0
    assert page.locator(".simres").count() == 0
    assert page.input_value(".glm-search input") == "harness"
    assert page.locator(".glm-grid .glm-tile").count() == tiles_before
    _settle(page)
    assert page.evaluate("() => document.querySelector('.glm-body').scrollTop") == scroll_before


def test_phone_similar_is_dismissed_by_the_back_gesture_too(logged_in_page, monkeypatch):
    """The phone's stand-in for the desktop's Escape.

    AppMobile.jsx pushes ONE same-address history entry when Similar opens, so the
    hardware/browser Back gesture pops it and lands back on the library instead of
    walking out of the app.
    """
    import sys
    stub_code_module(monkeypatch, "similar",
                     _fake_similar_module([("104", 0.8), ("105", 0.7)]))

    page = logged_in_page(**PHONE)
    _visit(page, "/")
    page.wait_for_selector(".glm-grid .glm-tile")
    _dismiss_any_achievement_toast(page)

    page.locator(_DOOR_TILE).click()
    page.wait_for_selector(".lbm-root")
    page.locator(".lbm-actsrow .lbm-similar").click()
    page.wait_for_selector(".simres-grid .simres-card")

    page.go_back()
    page.wait_for_selector(".glm-grid .glm-tile")
    assert page.locator(".glm-simtok").count() == 0, "Back left the token up"
    assert "/login" not in page.url, "Back walked out of the app instead of dismissing Similar"


# ---------------------------------------------------------------------------
# 9. Contests on the phone (Contest Mobile Handoff.dc.html, Session D 2026-09-04)
# ---------------------------------------------------------------------------
# 390x844 is the frame the handoff is drawn at (an iPhone-class CSS viewport) and it is
# under useIsMobile.js's 520px breakpoint (430 until 2026-09-07), so the REAL mobile build mounts -- these drive
# AppMobile.jsx, not App.jsx behind a narrow window.
MOBILE = {"width": 390, "height": 844}

# Every contest read is fulfilled from here. Two reasons, and the second is the important
# one: (a) the harness's PixAI key is a fake, so a real board read would soft-fail to an
# empty board and there would be nothing to measure; (b) ENTERING A CONTEST IS AN
# IRREVERSIBLE, PUBLIC ACCOUNT WRITE that PixAI offers no way to withdraw. Nothing here may
# reach the real route even by accident, so /api/contest/enter is intercepted and the test
# asserts that the only body it ever saw was the server's own unconfirmed preview.
_MOBILE_BOARD = {
    "contests": [
        {"id": "c-off", "slug": "autumn-grimoire", "title": "Autumn Grimoire",
         "type": "official", "status": "running", "active": True,
         "vote_type": "creator_pick", "prize_amount": 1000000,
         "prize_distribution": [{"rank": 1, "count": 1, "amount": 1000000}],
         "cover_url": "", "start_at": "2026-08-01T00:00:00.000Z",
         "end_at": "2099-01-01T00:00:00.000Z", "result_at": "2099-02-01T00:00:00.000Z",
         "url": "https://pixai.art/en/contest/autumn-grimoire",
         "description": "Show us an autumn grimoire.", "rules": [],
         "tack_name": "autumn", "desc_url": "", "result_url": ""},
        {"id": "c-com", "slug": "jojo-pose", "title": "JoJo Pose",
         "type": "community", "status": "running", "active": True,
         "vote_type": "user_vote", "prize_amount": 500000,
         "prize_distribution": [{"rank": 1, "count": 1, "amount": 200000},
                                {"rank": 2, "count": 3, "amount": 50000},
                                {"rank": 3, "count": 5, "amount": 30000}],
         "cover_url": "", "start_at": "2026-08-01T00:00:00.000Z",
         "end_at": "2099-01-01T00:00:00.000Z", "result_at": "2099-02-01T00:00:00.000Z",
         "url": "https://pixai.art/en/contest/jojo-pose",
         "description": "Your coolest JoJo pose.", "rules": [],
         "tack_name": "jojo", "desc_url": "", "result_url": ""},
    ],
    "official": 1, "community": 1,
}
_MOBILE_ART = {
    "csrf": "harness-csrf",
    "items": [
        {"media_id": "a%d" % i, "artwork_id": "art%d" % i, "title": "Piece %d" % i,
         "thumb": "/thumbs/a%d.jpg" % i, "is_video": False, "is_nsfw": False,
         "date": "2026-08-20", "created_at": "2026-08-20T00:00:00", "tags": [],
         "public": True, "sensitive": False, "likes": 0, "comments": 0}
        for i in range(6)
    ],
}
# The SAME published-art shape, but keyed to the media_ids `render_server` actually writes
# into the harness catalog (100..105). The image-side entry path needs that overlap and the
# board-side path does not: pre-selection matches the media_id the LIBRARY grid handed down
# against the eligible set read from /api/myart/items, so with `_MOBILE_ART`'s a0..a5 the
# tick could never land and the test would pass for the wrong reason (an empty selection
# looks identical to one the source picture was rightly refused from). Titles carry the
# media_id because the picker's tile puts `title` on the button -- that attribute is the
# only thing in the rendered DOM that says WHICH picture came back ticked.
_MOBILE_ART_FROM_LIBRARY = {
    "csrf": "harness-csrf",
    "items": [
        {"media_id": str(100 + i), "artwork_id": "art-lib-%d" % i,
         "title": "Harness %d" % (100 + i),
         "thumb": "/thumbs/%d.jpg" % (100 + i), "is_video": False, "is_nsfw": False,
         "date": "2026-08-20", "created_at": "2026-08-20T00:00:00", "tags": [],
         "public": True, "sensitive": False, "likes": 0, "comments": 0}
        for i in range(6)
    ],
}


def _json_route(page, pattern, payload):
    page.route(pattern, lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps(payload)))


def _open_contests_on_the_phone(page, entry_posts):
    """Menu -> Contests, with every contest read stubbed and the entry POST captured."""
    _json_route(page, "**/api/contests", _MOBILE_BOARD)
    _json_route(page, "**/api/contest/mine",
                {"contests": [], "total_entries": 0, "sync_running": False})
    _json_route(page, "**/api/contest/*/artworks", {"entries": [], "total_count": 104})
    _json_route(page, "**/api/contest/sync", {"started": False, "skipped": "recent"})
    _json_route(page, "**/api/myart/items", _MOBILE_ART)

    def _enter(route):
        entry_posts.append(route.request.post_data or "")
        route.fulfill(status=200, content_type="application/json",
                      body=json.dumps({"preview": True, "spends_credits": None}))
    page.route(_CONTEST_ENTER_ROUTE, _enter)

    # Motion frozen BEFORE the Menu is opened: the pushed screen slides in over 220ms
    # (glmScreenIn's translateX), and a screen measured mid-slide is a screen sitting
    # partly off the right edge -- the exact "measured an interpolated value" trap this
    # module's _FREEZE_MOTION_CSS exists for.
    page.goto("/", wait_until="domcontentloaded")
    page.wait_for_selector(".glm-body", timeout=10_000)
    _freeze_motion(page)
    page.click('button[title="More"]')
    page.click('.glm-menu-item:has-text("Contests")')
    page.wait_for_selector(".cmb-hero", timeout=10_000)
    _settle(page)


def test_the_phone_contest_board_is_a_hero_over_cards_with_one_door_to_my_entries(
        logged_in_page):
    """Frame D1. The mobile build really mounts at 390pt, the official contest renders as a
    16:9 hero carrying the GOLD METAL official badge, community contests are list cards
    below it, and "MY ENTRIES" is a real 44pt target rather than the 9px label the frame
    draws (the handoff's own plumbing note asks for >=44pt, which a 9px line is not).

    Measured, not read off the stylesheet: a 16/9 aspect-ratio declaration means nothing if
    an ancestor's flex rules override the box, which is exactly the class of defect this
    module exists for."""
    page = logged_in_page(**MOBILE)
    _open_contests_on_the_phone(page, [])

    assert page.locator(".glm-screen").count() == 1, (
        "the desktop shell mounted at 390pt -- this is not the mobile build")
    geo = page.evaluate("""() => {
        const r = (s) => { const el = document.querySelector(s); if (!el) return null;
                           const b = el.getBoundingClientRect();
                           return {w: b.width, h: b.height, top: b.top, bottom: b.bottom}; };
        const badge = document.querySelector('.cmb-hero .cmb-badge');
        const bcs = badge ? getComputedStyle(badge) : null;
        return {hero: r('.cmb-hero'), door: r('.cmb-door'), card: r('.cmb-card'),
                cards: document.querySelectorAll('.cmb-card').length,
                badgeClass: badge ? badge.className : '',
                badgeColor: bcs ? bcs.color : '',
                badgeFill: bcs ? bcs.backgroundImage : '',
                badgeBg: bcs ? bcs.backgroundColor : ''};
    }""")
    ratio = geo["hero"]["w"] / geo["hero"]["h"]
    assert abs(ratio - 16 / 9) < 0.05, (
        "the official hero renders {:.3f}:1, not the D1 frame's 16:9".format(ratio))
    assert "official" in geo["badgeClass"], "the hero's badge is not the OFFICIAL one"
    # The hue law, checked against the LIVE token rather than a hex written here: OFFICIAL
    # is GOLD AND METALLIC (owner ruling, 2026-09-05), and a regression to the flat lavender
    # this surface wore earlier that same day is the specific mistake worth catching.
    # Because the badge is metal, its gold is in the FACE, not in the text: the ink is dark
    # for contrast and --gold is the gradient's dominant stop. Reading backgroundImage is
    # therefore reading the badge's colour, not a detail of how it is built -- a flat gold
    # fill would fail here too, and it should: the ruling says metallic.
    # The desktop half of the same law is driven by
    # test_official_and_community_wear_one_badge_law_on_both_surfaces below.
    lav, gold = page.evaluate("""() => {
        const cs = getComputedStyle(document.documentElement);
        const probe = (v) => { const el = document.createElement('span');
            el.style.color = v; document.body.appendChild(el);
            const c = getComputedStyle(el).color; el.remove(); return c; };
        return [probe(cs.getPropertyValue('--lavender').trim()),
                probe(cs.getPropertyValue('--gold').trim())];
    }""")
    assert "gradient" in geo["badgeFill"] and gold in geo["badgeFill"], (
        "the OFFICIAL badge's face is {!r} -- the law is the house gold metal, a gradient "
        "whose dominant stop is the live --gold ({})".format(geo["badgeFill"], gold))
    assert lav not in geo["badgeFill"] and geo["badgeBg"] != lav, (
        "the OFFICIAL badge is painted lavender ({}) -- that was this surface's pre-ruling "
        "state and is the exact revert this pins: {!r}".format(lav, geo))
    assert geo["door"]["h"] >= 44, (
        "MY ENTRIES is {:.1f}px tall -- under the handoff's 44pt floor".format(
            geo["door"]["h"]))
    assert geo["cards"] == 1 and geo["card"]["h"] >= 44, (
        "community cards missing or under 44pt: {!r}".format(geo))

    # THE COMMUNITY HALF OF THE SAME HUE LAW, which nothing guarded. Only the official half
    # is asserted above, so a revert of the community half -- to the gold it wore before the
    # ruling moved gold to OFFICIAL, or to the mauve the desktop board painted before that
    # -- would have gone through green.
    #
    # Read one tap OFF the board, and that is deliberate rather than a wander: the board's
    # community CARD renders no badge at all. `.cmb-badge` is emitted in exactly two places
    # in the whole gallery -- ContestsMobile's hero (always `official`) and
    # ContestDetailMobile's banner (`official` or `community`) -- so the community hue's
    # only live pixel anywhere is the detail banner of the very contest this card opens.
    # Following the card there is the shortest honest path to the thing being guarded; a
    # `.cmb-badge.community` probe synthesised on the board would assert a rule, not a
    # rendering, which is the substring-in-a-blob habit this whole module exists to break.
    page.click(".cmb-card")
    page.wait_for_selector(".cmb-banner .cmb-badge", timeout=10_000)
    _settle(page)
    com = page.evaluate("""() => {
        const badge = document.querySelector('.cmb-banner .cmb-badge');
        const cs = getComputedStyle(document.documentElement);
        // null (not a colour) for a token that does not resolve, so a vanished --mauve
        // cannot make the "differs from mauve" assertion below quietly vacuous.
        const probe = (name) => { const v = cs.getPropertyValue(name).trim();
            if (!v) return null;
            const el = document.createElement('span');
            el.style.color = v; document.body.appendChild(el);
            const c = getComputedStyle(el).color; el.remove(); return c; };
        return {cls: badge.className, color: getComputedStyle(badge).color,
                gold: probe('--gold'), lav: probe('--lavender'), mauve: probe('--mauve')};
    }""")
    assert "community" in com["cls"], (
        "the community contest's banner badge is not the COMMUNITY one: {!r}".format(
            com["cls"]))
    assert None not in (com["gold"], com["lav"], com["mauve"]), (
        "a token this assertion compares against no longer resolves: {!r}".format(com))
    assert com["color"] == com["lav"], (
        "the COMMUNITY badge is {} -- the 2026-09-05 ruling assigns it --lavender ({})"
        .format(com["color"], com["lav"]))
    assert com["color"] != com["gold"] and com["color"] != com["mauve"], (
        "the COMMUNITY badge collapsed onto another hue (gold {}, mauve {}) -- gold is what "
        "this badge wore before the ruling handed gold to OFFICIAL, and mauve is what "
        "desktop's .mgct-badge.community painted before that; both are the reverts this "
        "guards".format(com["gold"], com["mauve"]))


def test_the_phone_contest_detail_folds_to_one_open_section_over_a_pinned_enter_bar(
        logged_in_page):
    """Frame D2. Three sections, the brief open on arrival, exactly ONE body rendered at a
    time, and the Enter bar pinned INSIDE the viewport (sticky) rather than scrolled off the
    bottom of a long brief -- which is the whole reason the handoff pins it."""
    page = logged_in_page(**MOBILE)
    _open_contests_on_the_phone(page, [])
    page.click(".cmb-hero")
    page.wait_for_selector(".cmb-acc", timeout=10_000)
    _settle(page)

    read = """() => {
        const heads = [...document.querySelectorAll('.cmb-sechead')];
        const bar = document.querySelector('.cmb-enterbar').getBoundingClientRect();
        const btn = document.querySelector('.cmb-enterbar .cmb-metal').getBoundingClientRect();
        return {
            sections: heads.length,
            open: heads.map(h => h.parentElement.querySelector('.cmb-secbody') ? 1 : 0),
            labels: heads.map(h => h.querySelector('.cmb-seclab').textContent.trim()),
            shortest: Math.min(...heads.map(h => h.getBoundingClientRect().height)),
            barBottom: bar.bottom, btnH: btn.height, vh: window.innerHeight,
        };
    }"""
    before = page.evaluate(read)
    assert before["sections"] == 3, (
        "expected brief/prizes/requirements, got {!r}".format(before["labels"]))
    assert sum(before["open"]) == 1 and before["open"][0] == 1, (
        "the accordion is not one-open-at-a-time with the brief first: {!r}".format(before))
    assert before["shortest"] >= 44, (
        "an accordion row is {:.1f}px tall -- under 44pt".format(before["shortest"]))
    assert before["barBottom"] <= before["vh"] + 0.5, (
        "the Enter bar's bottom is at {:.1f} in an {:.0f}px viewport -- it is not pinned"
        .format(before["barBottom"], before["vh"]))
    assert before["btnH"] >= 44, (
        "the Enter button is {:.1f}px tall -- under 44pt".format(before["btnH"]))

    # Opening Prizes closes the brief: one section open, never two.
    page.click(".cmb-acc .cmb-sec:nth-child(2) .cmb-sechead")
    _settle(page)
    after = page.evaluate(read)
    assert sum(after["open"]) == 1 and after["open"][1] == 1, (
        "opening a second section did not close the first: {!r}".format(after))


_RECIPE_ID = "2049376847228801627"


def _board_with_recipe_rules():
    """The harness board with the JoJo contest carrying a recipe rule beside a model rule
    (#94), plus a third contest whose rule kind the app has never seen."""
    board = json.loads(json.dumps(_MOBILE_BOARD))
    jojo = next(c for c in board["contests"] if c["slug"] == "jojo-pose")
    jojo["rules"] = [{"type": "required_recipe_ids", "recipe_ids": [_RECIPE_ID]},
                     {"type": "required_model_ids", "model_ids": ["m1", "m2"]}]
    widget = json.loads(json.dumps(jojo))
    widget.update(id="c-widget", slug="widget-run", title="Widget Run",
                  url="https://pixai.art/en/contest/widget-run",
                  rules=[{"type": "required_widget_ids", "widget_ids": ["w1"]}])
    board["contests"].append(widget)
    board["community"] = 2
    return board


# One read of a Models row: each rule line's own text and the links inside it.
_RULE_LINES = """(root) => [...document.querySelectorAll(root)].map(el => ({
    text: el.textContent.replace(/\\s+/g, ' ').trim(),
    links: [...el.querySelectorAll('a')].map(a => a.getAttribute('href')),
    rel: [...el.querySelectorAll('a')].map(a => a.getAttribute('rel'))}))"""


def _stub_contest_reads(page, board):
    _json_route(page, "**/api/contests", board)
    _json_route(page, "**/api/contest/mine",
                {"contests": [], "total_entries": 0, "sync_running": False})
    _json_route(page, "**/api/contest/*/artworks", {"entries": [], "total_count": 104})
    _json_route(page, "**/api/contest/sync", {"started": False, "skipped": "recent"})
    _json_route(page, "**/api/myart/items", _MOBILE_ART)


def test_the_desktop_contest_detail_names_a_required_recipe_with_a_link(logged_in_page):
    """#94: a required-recipes rule read as "0 required models" with no links. The Models row
    now has a recipe line linking to the recipe on pixai.art, the model line is unchanged,
    and a rule kind the app has not seen is shown by its own name with no link."""
    desk = logged_in_page(**DESKTOP)
    _stub_contest_reads(desk, _board_with_recipe_rules())
    desk.goto("/", wait_until="domcontentloaded")
    _freeze_motion(desk)
    desk.wait_for_selector(".mgx-navspine", timeout=10_000)
    desk.click('.mgx-navspine button.mgx-nav:has-text("Contests")')
    desk.wait_for_selector(".mgct-card", timeout=10_000)
    desk.click('.mgct-card:has-text("JoJo Pose")')
    desk.wait_for_selector(".mgct-reqrule", timeout=10_000)
    _settle(desk)
    lines = desk.evaluate(_RULE_LINES, ".mgct-reqrule")
    notes = desk.evaluate("() => [...document.querySelectorAll('.mgct-reqnote')].map(n => n.textContent.trim())")
    assert notes == ["1 required recipe", "2 required models"], notes
    assert lines[0]["links"] == ["https://pixai.art/recipes/" + _RECIPE_ID]
    assert lines[1]["links"] == ["https://pixai.art/model/m1", "https://pixai.art/model/m2"]
    assert all(r == "noopener noreferrer" for l in lines for r in l["rel"])
    assert "0 required" not in desk.inner_text("body")

    desk.click(".mgct-back")
    desk.wait_for_selector(".mgct-card", timeout=10_000)
    desk.click('.mgct-card:has-text("Widget Run")')
    desk.wait_for_selector(".mgct-reqrule", timeout=10_000)
    _settle(desk)
    widget = desk.evaluate(_RULE_LINES, ".mgct-reqrule")
    assert len(widget) == 1 and "1 required widget" in widget[0]["text"]
    assert "w1" in widget[0]["text"] and widget[0]["links"] == []
    colours = desk.evaluate("""() => { const q = (s) => getComputedStyle(document.querySelector(s)).color;
        const p = document.createElement('a'); p.className = 'mgct-idlink'; document.body.appendChild(p);
        const link = getComputedStyle(p).color; p.remove();
        return {plain: q('.mgct-idlink.plain'), link}; }""")
    assert colours["plain"] != colours["link"], colours
    assert "0 required" not in desk.inner_text("body")


def test_the_phone_contest_detail_names_a_required_recipe_with_a_link(logged_in_page):
    page = logged_in_page(**MOBILE)
    _open_contests_on_the_phone(page, [])
    _stub_contest_reads(page, _board_with_recipe_rules())
    page.reload(wait_until="domcontentloaded")
    page.wait_for_selector(".glm-body", timeout=10_000)
    _freeze_motion(page)
    page.click('button[title="More"]')
    page.click('.glm-menu-item:has-text("Contests")')
    page.wait_for_selector(".cmb-hero", timeout=10_000)
    page.click('.cmb-card:has-text("JoJo Pose")')
    page.wait_for_selector(".cmb-acc", timeout=10_000)
    page.click('.cmb-sechead:has-text("Requirements")')
    page.wait_for_selector(".cmb-secbody", timeout=10_000)
    _settle(page)
    body = page.inner_text(".cmb-secbody")
    assert "1 required recipe" in body and "2 required models" in body
    assert "0 required" not in body
    hrefs = page.evaluate(
        "() => [...document.querySelectorAll('.cmb-secbody a')].map(a => a.getAttribute('href'))")
    assert hrefs == ["https://pixai.art/recipes/" + _RECIPE_ID,
                     "https://pixai.art/model/m1", "https://pixai.art/model/m2"]
    # a 19-digit id must wrap inside the 390pt screen, not push the page sideways
    over = page.evaluate("""() => {
        const s = document.querySelector('.cmb-secbody');
        return {sw: s.scrollWidth, cw: s.clientWidth, dw: document.documentElement.scrollWidth,
                vw: window.innerWidth};
    }""")
    assert over["sw"] <= over["cw"] + 1 and over["dw"] <= over["vw"] + 1, over

    page.click(".cmb-back")
    page.wait_for_selector(".cmb-hero", timeout=10_000)
    page.click('.cmb-card:has-text("Widget Run")')
    page.wait_for_selector(".cmb-acc", timeout=10_000)
    page.click('.cmb-sechead:has-text("Requirements")')
    page.wait_for_selector(".cmb-secbody", timeout=10_000)
    body = page.inner_text(".cmb-secbody")
    assert "1 required widget" in body and "w1" in body and "0 required" not in body
    assert page.locator(".cmb-secbody a").count() == 0


def test_the_contest_lists_say_so_when_the_board_was_cut_at_the_ceiling(logged_in_page):
    """#94: past the app's page ceiling the oldest contests are dropped; the lists now say
    so. A board payload without `board` (or with truncated false) shows no such line."""
    cut = json.loads(json.dumps(_MOBILE_BOARD))
    cut["board"] = {"truncated": True, "limit": 1000, "total_count": 1200}
    line = "The newest 1,000 of PixAI's 1,200 contests are shown; older ones are not read."

    desk = logged_in_page(**DESKTOP)
    _stub_contest_reads(desk, cut)
    desk.goto("/", wait_until="domcontentloaded")
    _freeze_motion(desk)
    desk.wait_for_selector(".mgx-navspine", timeout=10_000)
    desk.click('.mgx-navspine button.mgx-nav:has-text("Contests")')
    desk.wait_for_selector(".mgct-card", timeout=10_000)
    assert line in desk.inner_text(".mgct-footer >> nth=-1")

    page = logged_in_page(**MOBILE)
    _open_contests_on_the_phone(page, [])
    _stub_contest_reads(page, cut)
    page.reload(wait_until="domcontentloaded")
    page.wait_for_selector(".glm-body", timeout=10_000)
    _freeze_motion(page)
    page.click('button[title="More"]')
    page.click('.glm-menu-item:has-text("Contests")')
    page.wait_for_selector(".cmb-hero", timeout=10_000)
    assert line in page.inner_text(".cmb-foot >> nth=-1")

    whole = json.loads(json.dumps(_MOBILE_BOARD))          # no "board" key at all
    _stub_contest_reads(page, whole)
    page.reload(wait_until="domcontentloaded")
    page.wait_for_selector(".glm-body", timeout=10_000)
    _freeze_motion(page)
    page.click('button[title="More"]')
    page.click('.glm-menu-item:has-text("Contests")')
    page.wait_for_selector(".cmb-hero", timeout=10_000)
    _settle(page)
    assert "contests are shown" not in page.inner_text("body")

def test_the_phone_entry_screen_never_enters_on_one_tap(logged_in_page):
    """Frame D3, and the safety half of it. The confirm bar is DISABLED with nothing picked,
    the tiles are real 44pt+ targets, picking two arms the bar with the count -- and no
    confirmed POST ever leaves this test: the only /api/contest/enter body seen is the
    server's own unconfirmed preview, which touches no account. Entering a contest is
    irreversible and public; a rendering test must never fire one."""
    posts = []
    page = logged_in_page(**MOBILE)
    _open_contests_on_the_phone(page, posts)
    page.click(".cmb-hero")
    page.wait_for_selector(".cmb-enterbar .cmb-metal", timeout=10_000)
    page.click(".cmb-enterbar .cmb-metal")
    page.wait_for_selector(".cmb-entry", timeout=10_000)
    page.wait_for_selector(".cmb-tile", timeout=10_000)
    _settle(page)

    read = """() => {
        const btn = document.querySelector('.cmb-confirmbar .cmb-metal');
        const bar = document.querySelector('.cmb-confirmbar');
        const tile = document.querySelector('.cmb-tile').getBoundingClientRect();
        return {disabled: btn.disabled, label: btn.textContent.trim(),
                tileW: tile.width, tileH: tile.height,
                barPad: getComputedStyle(bar).paddingBottom,
                screenText: document.querySelector('.cmb-entry').textContent,
                feeSlots: document.querySelectorAll('.cmb-entry .fee').length,
                count: document.querySelector('.cmb-entryhead .n').textContent.trim()};
    }"""
    idle = page.evaluate(read)
    # THERE ARE NO ENTRY FEES (owner, 2026-09-05). This screen used to end its tag line with
    # a cost slot -- "Free", "♦ N CR", or "Entry fee unverified" -- and all three told a
    # reader that entering might cost something. Asserted as RENDERED TEXT rather than as
    # the absence of a class, so re-introducing the sentence by any other markup fails too.
    assert idle["feeSlots"] == 0, "the entry screen still renders a cost slot"
    assert not re.search(r"\bfree\b|\bfees?\b|\bCR\b|♦|credit", idle["screenText"], re.I), (
        "the entry screen still says something about cost: {!r}".format(idle["screenText"]))
    assert idle["disabled"] is True, "the confirm bar is armed with nothing picked"
    assert "Pick at least one" in idle["label"], (
        "the disabled bar dropped its reason: {!r}".format(idle["label"]))
    assert idle["tileW"] >= 44 and idle["tileH"] >= 44, (
        "picker tiles are {:.1f}x{:.1f} -- under 44pt".format(idle["tileW"], idle["tileH"]))
    # >=18px of bottom padding: the handoff's own D3 value, and what
    # max(18px, env(safe-area-inset-bottom)) resolves to on a browser reporting no inset
    # (which headless chromium does) -- so this measures the max(), not the inset.
    assert float(idle["barPad"].replace("px", "")) >= 18, (
        "the confirm bar sits flush against the safe area: {}".format(idle["barPad"]))

    page.click(".cmb-grid .cmb-tile:nth-child(1)")
    page.click(".cmb-grid .cmb-tile:nth-child(2)")
    _settle(page)
    armed = page.evaluate(read)
    assert armed["disabled"] is False, "two picks did not arm the confirm bar"
    assert "2 images" in armed["label"], (
        "the confirm bar does not count the picks: {!r}".format(armed["label"]))
    assert armed["count"] == "2 selected", (
        "the header counter reads {!r} -- the board row states no entry limit, so it must "
        "not quote a '/ N max' the contest never published".format(armed["count"]))
    # Not one body, confirmed or otherwise: picking no longer probes the route (the cost
    # probe died with the cost slot), so the only thing that may POST here is the bar.
    assert posts == [], (
        "an entry POST left this test without the confirm bar being pressed: {!r}"
        .format(posts))


def test_the_phone_enters_from_a_picture_with_that_picture_pre_ticked(
        logged_in_page, no_confirmed_contest_entry):
    """THE IMAGE-SIDE DOOR, and the half of D3 the board-side tests structurally cannot see.

    The handoff keeps THREE entry points and only two of them start from a picture -- the
    lightbox's action row and Image Details' chip -- and those two are exactly the two that
    PRE-SELECT the picture they came from. Every test above drives the third (the board's
    own Enter bar), which pre-selects nothing by design, so the whole pre-selection chain
    shipped unmeasured: LightboxMobile's chip -> AppMobile's `openContestFor` -> the ENTER
    INTO A CONTEST sheet -> `openContestEntry(contest, contestFor)` -> ContestEntryMobile's
    one-shot `seeded` effect. Four hand-offs of one media_id, any of which can drop it, and
    a dropped one fails SILENTLY: the screen simply opens with nothing ticked, which is also
    what a legitimately ineligible source looks like.

    Driven as a person drives it, at 390pt: tap a real grid tile, tap the chip, pick a
    contest in the sheet, and land on the entry screen. Every one of those is an ordinary
    `page.click`, which makes this test ALSO the standing guard on the chooser sheet's
    z-index: Playwright refuses a click on a covered element, so if the sheet ever slips
    back under the viewer that opened it (the 2026-09-04 defect -- MobileSheet's shared
    30/31 behind .lbm-root's 55) the row click fails outright with the intercepting
    element named. The assertion is that the ticked tile is THAT picture and no other, and
    that the confirm bar came up armed and counting one. The bar is left unpressed -- this
    proves the screen opens ready, never that it fires -- and the module-wide guard fixture
    is asserted for the same guarantee the board-side test makes with its own `posts` list.

    ONE of the two image-side doors is driven here, not both: the lightbox's. Image
    Details' chip is gated on `row.artwork_id` (ImageDetailsMobile.jsx) and `render_server`
    seeds all six catalog rows from a blank CATALOG_FIELDS template, so artwork_id is ""
    for every one of them and that chip does not render on this fixture at all. Reaching it
    would mean stubbing /api/detail with an invented published row -- a fixture this
    module does not have and this test is not the place to invent. The z-index half is
    covered regardless, and by the HARDER of the two: .idm-root is 50 and .lbm-root is 55,
    so a chooser that clears the lightbox clears Image Details by construction. What stays
    unmeasured is Details' own chip wiring, not the layer it opens onto.
    """
    page = logged_in_page(**MOBILE)
    _json_route(page, "**/api/contests", _MOBILE_BOARD)
    _json_route(page, "**/api/contest/*/artworks", {"entries": [], "total_count": 104})
    _json_route(page, "**/api/myart/items", _MOBILE_ART_FROM_LIBRARY)

    page.goto("/", wait_until="domcontentloaded")
    page.wait_for_selector(".glm-body", timeout=10_000)
    _freeze_motion(page)                      # before the lightbox's own 280ms slide-in
    page.wait_for_selector(".glm-tile", timeout=10_000)
    # Catalog row 100 is the ONE row render_server gives a prompt_full to ("harness prompt"),
    # so its caption is unique among the six -- rows 101..105 caption "harness row n". That
    # makes this a deterministic handle on a known media_id without a data-* attribute the
    # component does not ship.
    page.click('.glm-tile:has-text("harness prompt")')
    page.wait_for_selector(".lbm-root", timeout=10_000)
    _settle(page)

    page.click('.lbm-chip:has-text("Enter contest")')
    page.wait_for_selector(".glm-sheet .mgctch-row", timeout=10_000)
    _settle(page)
    rows = page.locator(".glm-sheet .mgctch-row")
    assert rows.count() == 2, (
        "the chooser is not offering both running contests: {!r}".format(
            rows.all_inner_texts()))

    # A REAL click, and the load-bearing one. Playwright's actionability check refuses a
    # click on a covered element and names the element doing the covering, so this single
    # line is what holds the chooser above the viewer that opened it: when the sheet rode
    # MobileSheet's shared 30/31 it failed here with "<button class='lbm-chip'>Similar
    # </button> from .lbm-root subtree intercepts pointer events" -- .lbm-root is z 55 and
    # opaque. It now sits on contest-mobile.css's own rung (.cmb-choosersheet, 67/68), the
    # tap lands on the row itself, and picking the contest closes the sheet and mounts the
    # entry screen at z 70.
    page.click('.glm-sheet .mgctch-row:has-text("JoJo Pose")')
    page.wait_for_selector(".cmb-entry .cmb-tile", timeout=10_000)
    _settle(page)

    got = page.evaluate("""() => {
        const tiles = [...document.querySelectorAll('.cmb-entry .cmb-tile')];
        const on = tiles.filter(t => t.classList.contains('on'));
        const btn = document.querySelector('.cmb-confirmbar .cmb-metal');
        return {
            tiles: tiles.length,
            ticked: on.map(t => t.getAttribute('title')),
            pressed: on.map(t => t.getAttribute('aria-pressed')),
            head: document.querySelector('.cmb-entryhead .t').textContent.trim(),
            count: document.querySelector('.cmb-entryhead .n').textContent.trim(),
            label: btn.textContent.trim(), disabled: btn.disabled,
            notes: [...document.querySelectorAll('.cmb-entrynote')]
                     .map(n => n.textContent.trim()),
        };
    }""")
    assert got["head"] == "Enter JoJo Pose", (
        "the sheet's pick did not carry into the entry screen: {!r}".format(got["head"]))
    assert got["tiles"] == 6, (
        "the picker is not showing the eligible library: {!r}".format(got))
    assert got["ticked"] == ["Harness 100"], (
        "the entry screen opened with {!r} ticked -- the lightbox's own picture (Harness "
        "100) must arrive pre-selected, and nothing else may".format(got["ticked"]))
    assert got["pressed"] == ["true"], (
        "the ticked tile does not report aria-pressed -- a screen reader is told nothing "
        "was pre-selected: {!r}".format(got["pressed"]))
    assert got["notes"] == [], (
        "the entry screen is explaining itself instead of pre-selecting: {!r}".format(
            got["notes"]))
    assert got["count"] == "1 selected", (
        "the header counter reads {!r}".format(got["count"]))
    assert got["disabled"] is False, "the pre-selection did not arm the confirm bar"
    assert "1 image" in got["label"] and "1 images" not in got["label"], (
        "the confirm bar mis-counts (or mis-pluralises) one pick: {!r}".format(got["label"]))
    # Same guarantee the board-side test makes with its own `posts` list, read off the
    # module-wide guard instead -- which is the whole reason that guard exists: this test
    # reaches the armed confirm bar through a door `_open_contests_on_the_phone` never opens.
    #
    # NOTHING AT ALL is on that wire now, and that is the assertion. Until 2026-09-05 the
    # seeded pick fired an unconfirmed POST to ask the route what an entry WOULD cost, and
    # this block waited for that body; the cost slot is gone (there are no entry fees), the
    # probe went with it, and /api/contest/enter is now touched by exactly one thing: a
    # press of the confirm bar, which this test does not make.
    assert no_confirmed_contest_entry == [], (
        "the entry screen reached /api/contest/enter without the confirm bar being "
        "pressed: {!r}".format(no_confirmed_contest_entry))


def test_the_phone_my_entries_door_filters_the_same_board_and_adds_a_status_line(
        logged_in_page):
    """The handoff's one door: "MY ENTRIES · n" does not open a second layout, it filters
    THIS board to the contests this library has pieces in and adds ONE status line to the
    same card. Asserted as rendered DOM -- same .cmb-card class, one row per entered
    contest, a derived status (running / awaiting results / a verified tier / not placed), and no
    official hero, because a filtered board is not the board plus a list."""
    page = logged_in_page(**MOBILE)
    _open_contests_on_the_phone(page, [])
    # Re-answer /api/contest/mine with real rows, then reopen the screen so it re-reads.
    _json_route(page, "**/api/contest/mine", {"sync_running": False, "total_entries": 3,
        "contests": [
            {"contest_id": "c-com", "slug": "jojo-pose", "title": "JoJo Pose",
             "type": "community", "active": True, "won": False,
             "end_at": "2099-01-01T00:00:00.000Z", "result_at": "2099-02-01T00:00:00.000Z",
             "url": "", "entry_artwork_ids": ["art0", "art1"], "entries": []},
            {"contest_id": "c-old", "slug": "spring-oath", "title": "Spring Oath",
             "type": "official", "active": False, "won": True,
             # since L3 a win is VERIFIED and arrives with its tier and prize
             "wins": [{"artwork_id": "art2", "tier": 2, "prize_amount": 200000,
                       "label": "Tier 2, 200,000 credits", "how": "auto", "receipt_url": ""}],
             "end_at": "2026-08-20T00:00:00.000Z", "result_at": "2026-08-25T00:00:00.000Z",
             "url": "", "entry_artwork_ids": ["art2"], "entries": []},
        ]})
    page.click(".glm-screen-back")
    page.click('button[title="More"]')
    page.click('.glm-menu-item:has-text("Contests")')
    page.wait_for_selector(".cmb-door", timeout=10_000)
    page.click(".cmb-door")
    page.wait_for_selector(".cmb-cardstatus", timeout=10_000)
    _settle(page)

    got = page.evaluate("""() => [...document.querySelectorAll('.cmb-card')].map(c => ({
        name: c.querySelector('.cmb-cardname').textContent.trim(),
        status: (c.querySelector('.cmb-cardstatus') || {}).textContent || '',
        cls: (c.querySelector('.cmb-cardstatus') || {}).className || '',
    }))""")
    assert len(got) == 2, (
        "My entries is not the board filtered to entered contests: {!r}".format(got))
    by = {g["name"]: g for g in got}
    assert "Running" in by["JoJo Pose"]["status"], by
    assert "2 pieces" in by["JoJo Pose"]["status"], by
    # An ENDED contest is not on the running board at all, so its card is rebuilt from the
    # entries row itself -- the only way a finished contest can still be opened in-app.
    assert "TIER 2" in by["Spring Oath"]["status"] and "won" in by["Spring Oath"]["cls"], by
    assert page.locator(".cmb-hero").count() == 0, (
        "the official hero is still painted in the My-entries view")


# A brief long enough that the detail REALLY scrolls at 390x844. The harness board's own
# one-liner descriptions leave the detail shorter than the screen, and a scroll test on a
# surface with nothing to scroll proves nothing.
_LONG_BRIEF = ("Show us an autumn grimoire. " * 60).strip()


def _board_with_a_long_brief():
    board = json.loads(json.dumps(_MOBILE_BOARD))
    for row in board["contests"]:
        row["description"] = _LONG_BRIEF
    return board


def _open_contests_from_the_control_tab(page, board):
    """The Contests screen over a painted Control tab.

    Until 2026-11-19 this was the owner's own route in: stand on Control, then the menu ->
    Contests. Since the phone layout of that day (look pick B) the Menu's door is on the Gallery's
    header only -- Control wears the one-row header with no round buttons -- so the route is the
    one that still puts this screen over that tab: the menu -> Contests from the Gallery, then
    Control on the tab bar. A pushed screen is mounted in `.glm-body` above whichever tab is
    showing and stays up across a tab switch (AppMobile.jsx), so the screen ends up exactly where
    the old route put it: over the Control panel, with the panel's whole range underneath.

    "Stand on Control" means on the Control tab as the owner sees it: its panel painted. The
    tab's frame (`.glm-tab`) is on the page from the first frame, but ControlMobile.jsx draws
    it as a "Loading..." placeholder with no height of its own until /api/panel/summary
    answers, and only then the panel (its "At a glance" grid and everything below it). That
    answer is a server read, so it lands when the server gets to it: 40-55 ms on a quiet
    machine, 1.1-2.3 s with the CPU oversubscribed (traced 2026-10-19, 4 of 4 runs under 16
    busy loops had the Contests detail open over a tab still saying "Loading...", 0 px of
    scroll range under it). Waiting for the frame is waiting for something that is always
    there; this waits for the panel's own grid."""
    _json_route(page, "**/api/contests", board)
    _json_route(page, "**/api/contest/mine",
                {"contests": [], "total_entries": 0, "sync_running": False})
    _json_route(page, "**/api/contest/*/artworks", {"entries": [], "total_count": 104})
    _json_route(page, "**/api/contest/sync", {"started": False, "skipped": "recent"})
    _json_route(page, "**/api/myart/items", _MOBILE_ART)
    page.goto("/", wait_until="domcontentloaded")
    page.wait_for_selector(".glm-body", timeout=10_000)
    _freeze_motion(page)
    page.click('button[title="More"]')
    page.click('.glm-menu-item:has-text("Contests")')
    page.wait_for_selector(".cmb-hero", timeout=10_000)
    page.click('.glm-navitem:has-text("Control")')
    page.wait_for_selector(".glm-tab", timeout=10_000)
    # The panel itself, not its placeholder: `.ctm-joblist` (the Jobs section's job console)
    # exists only once the summary has landed. A wider budget than the context's, as _login's: a
    # slow server read is not what this test is about, and a summary that never lands still
    # fails here, loudly.
    page.wait_for_selector(".glm-tab .ctm-joblist", timeout=30_000)
    _settle(page)


# What the Control tab paints, and nothing the Contests screen ever paints: if one of these
# is under the thumb, the screen has been scrolled away and the tab beneath is showing.
_CONTROL_MARKS = ".mgcp-tilenote, .mgcp-skindesc, .mgcp-skinsrow, .mgcp-tilesmall, .ctm-stat"

_SCROLL_READ = """() => {
    const body = document.querySelector('.glm-body');
    const screen = document.querySelector('.glm-screen');
    const sbody = document.querySelector('.glm-screen-body');
    const detail = document.querySelector('.cmb-detailbody');
    const bar = document.querySelector('.cmb-enterbar');
    const r = screen.getBoundingClientRect();
    const b = bar.getBoundingClientRect();
    const sb = sbody.getBoundingClientRect();
    // Three probes down the screen's own height: what a thumb would actually be on.
    const at = [r.top + 30, (r.top + r.bottom) / 2, r.bottom - 30].map((y) => {
        const el = document.elementFromPoint(Math.round(r.left + r.width / 2), Math.round(y));
        if (!el) return null;
        return (el.closest(CONTROL_MARKS) ? 'CONTROL:' : '') + (el.className || el.tagName);
    });
    // VISIBLE, not merely laid out: the Control tab is always sitting under this screen,
    // so an intersection test would count it even when the opaque screen covers it. A
    // Control node counts only if it WINS the hit test at its own centre.
    const shown = [...document.querySelectorAll(CONTROL_MARKS)].filter((el) => {
        const q = el.getBoundingClientRect();
        if (q.width <= 0 || q.height <= 0) return false;
        const cx = Math.round(q.left + q.width / 2), cy = Math.round(q.top + q.height / 2);
        if (cx < 0 || cy < 0 || cx > window.innerWidth || cy > window.innerHeight) return false;
        const hit = document.elementFromPoint(cx, cy);
        return !!hit && (hit === el || el.contains(hit));
    }).length;
    return {
        bodyTop: body.scrollTop, bodyRange: body.scrollHeight - body.clientHeight,
        screenTop: r.top, screenBottom: r.bottom,
        sbodyRange: sbody.scrollHeight - sbody.clientHeight,
        detailTop: detail.scrollTop, detailRange: detail.scrollHeight - detail.clientHeight,
        barBottom: b.bottom, sbodyBottom: sb.bottom, at, controlShown: shown,
    };
}""".replace("CONTROL_MARKS", json.dumps(_CONTROL_MARKS))


def _flick(page, x=195, y=430, times=8):
    """A real wheel over the detail, well past the end of anything on this screen."""
    page.mouse.move(x, y)
    for _ in range(times):
        page.mouse.wheel(0, 600)
    _settle(page)


def test_the_phone_contest_detail_scrolls_itself_and_never_the_control_tab_under_it(
        logged_in_page):
    """THE 2026-09-05 DEFECT, as the owner described it: opening a contest, the enter button
    is a floating panel in front of the rest, scrolling behind it. Tapping back to contest
    details and scrolling again lands you in the Control panel underneath instead.

    Measured before the fix, at 390x844 with Control as the standing tab: `.glm-screen` is
    position:absolute INSIDE `.glm-body`, which is the tab's own scroller and still held the
    whole Control panel underneath -- 1579px of range against a 600px screen. The detail's
    scroll chained straight out of `.glm-screen-body` into that, and the entire Contests
    screen slid off the top (top +172 -> -1407), leaving the Control panel's tiles under the
    thumb. The same root cause opened a screen at top -824 -- invisible -- whenever the tab
    beneath happened to be scrolled when Contests was tapped.

    What this asserts, in the order it goes wrong: the DETAIL is what scrolls; the tab's
    scroller never moves; the screen never leaves the place it was drawn; the Enter bar
    stays on the bottom edge of that screen; and no Control-panel node is ever inside the
    screen's rectangle. Then it walks the owner's second half -- into the entry screen, back
    out, scroll again -- because that is where he saw it, and finally proves itself by
    putting the pre-fix CSS back in the page and watching every one of those flip.

    WHAT IT WAITS FOR BEFORE IT MEASURES (traced 2026-10-19): the Control tab's own panel, not
    its frame. The first assertion below reads the scroll range of the tab under this screen,
    and that range is zero until /api/panel/summary has answered and ControlMobile has swapped
    its "Loading..." placeholder for the panel. The old open waited only for `.glm-tab`, which
    the placeholder carries too, so the range was read before the tab had any height whenever
    the server was slow: in a full local run (both pytest halves side by side) it read 0 and
    failed "this test cannot see the defect it exists for"; under 16 busy loops it did so
    in 10 of 10 runs, with the summary landing 0.6-1.9 s after the read (0 of 10 on a quiet
    machine). The page always got there; the test measured early. The open now waits for the
    panel itself (since the 2026-11-19 layout, the Jobs section's job console, `.ctm-joblist`), so
    the precondition is read on the tab as the owner sees it, and it still fails, with its own
    message, on a tab that has no range."""
    page = logged_in_page(**MOBILE)
    _open_contests_from_the_control_tab(page, _board_with_a_long_brief())
    page.click(".cmb-hero")
    page.wait_for_selector(".cmb-acc", timeout=10_000)
    _settle(page)

    start = page.evaluate(_SCROLL_READ)
    assert start["bodyRange"] > 200, (
        "the Control tab under this screen has only {:.0f}px of scroll range -- this test "
        "cannot see the defect it exists for".format(start["bodyRange"]))
    assert start["detailRange"] > 100, (
        "the contest detail has only {:.0f}px of its own to scroll; the brief fixture is "
        "not long enough for this to mean anything".format(start["detailRange"]))
    assert start["sbodyRange"] <= 1, (
        "the Contests screen's body still scrolls ({:.0f}px) -- the detail is meant to fill "
        "it exactly and own the scrolling itself".format(start["sbodyRange"]))
    assert abs(start["barBottom"] - start["sbodyBottom"]) <= 1, (
        "the Enter bar's bottom is {:.1f} against a screen body ending at {:.1f} -- it is "
        "not the layer's footer".format(start["barBottom"], start["sbodyBottom"]))

    _flick(page)
    after = page.evaluate(_SCROLL_READ)
    assert after["detailTop"] > 100, (
        "the flick did not scroll the detail at all ({:.0f}px) -- nothing was measured"
        .format(after["detailTop"]))
    assert after["bodyTop"] == 0, (
        "the Control tab's scroller moved to {:.0f} -- the flick chained out of the contest "
        "screen".format(after["bodyTop"]))
    assert abs(after["screenTop"] - start["screenTop"]) < 1, (
        "the Contests screen moved from {:.1f} to {:.1f} -- it is being scrolled away"
        .format(start["screenTop"], after["screenTop"]))
    assert after["controlShown"] == 0 and not any(
        (p or "").startswith("CONTROL:") for p in after["at"]), (
        "the Control panel is showing through the contest screen: {!r}".format(after))
    assert abs(after["barBottom"] - after["sbodyBottom"]) <= 1, (
        "the Enter bar left the bottom edge while the detail scrolled: {!r}".format(after))

    # The owner's second half: into the entry screen, back to the detail, scroll again.
    page.click(".cmb-enterbar .cmb-metal")
    page.wait_for_selector(".cmb-entry .cmb-tile", timeout=10_000)
    _settle(page)
    page.click(".cmb-entryhead .cmb-back")
    page.wait_for_selector(".cmb-acc", timeout=10_000)
    _settle(page)
    _flick(page)
    back = page.evaluate(_SCROLL_READ)
    assert back["bodyTop"] == 0 and back["controlShown"] == 0, (
        "coming back from the entry screen and scrolling still lands in the Control "
        "panel: {!r}".format(back))
    assert abs(back["screenTop"] - start["screenTop"]) < 1, (
        "the Contests screen is no longer where it was drawn after the round trip: {!r}"
        .format(back))

    # PROVE IT. The pre-fix state, applied as an in-page override -- never a committed
    # revert: the tab's scroller unlocked and both latches off, which is exactly what
    # shipped on 2026-09-04. Every assertion above must flip.
    page.add_style_tag(content=(
        ".glm-body:has(.glm-screen) { overflow: auto !important; }"
        ".glm-screen-body, .cmb-detailbody { overscroll-behavior: auto !important; }"))
    _settle(page)
    _flick(page, times=12)
    broke = page.evaluate(_SCROLL_READ)
    assert broke["bodyTop"] > 100, (
        "with the pre-fix CSS back the tab's scroller still did not move -- this guard is "
        "not measuring what it claims to: {!r}".format(broke))
    assert broke["screenTop"] < start["screenTop"] - 100, (
        "with the pre-fix CSS back the Contests screen did not slide away: {!r}".format(
            broke))
    assert broke["controlShown"] > 0, (
        "with the pre-fix CSS back the Control panel still never showed -- the defect this "
        "guards is not reproducible from here: {!r}".format(broke))


def test_official_and_community_wear_one_badge_law_on_both_surfaces(logged_in_page):
    """ONE BADGE LAW, PINNED ON BOTH SURFACES AT ONCE (owner ruling, 2026-09-05): OFFICIAL
    is GOLD AND METALLIC, COMMUNITY is LAVENDER, on the phone AND on the desktop board.

    The ruling was given at the desktop board, whose official contest is already framed in
    gold -- "I think the official contest badge should be gold too. and metallic IMO" -- and
    it supersedes the same day's earlier alignment, which had made official lavender on both
    surfaces. Lavender, the pair's other hue, moves to COMMUNITY.

    Both halves are read in ONE test, from REAL renders in two viewports, and asserted equal
    to each other as well as to the law: a drift on either surface fails here, which is the
    only way two stylesheets stay in step. Because OFFICIAL is metal, its gold lives in the
    FACE and its text is dark ink, so the official half is read off backgroundImage -- the
    gradient must carry the live --gold as its dominant stop, and a FLAT gold fill fails
    here too, which is the "and metallic" half of the ruling.

    The desktop pair is read where each word actually renders: the board's own section
    headers (.mgct-h.official / .mgct-h.community) and the detail banner's badge, which
    means opening a contest -- the same one tap a person makes."""
    phone = logged_in_page(**MOBILE)
    _open_contests_on_the_phone(phone, [])
    phone.click(".cmb-card")                       # the community contest's own detail
    phone.wait_for_selector(".cmb-banner .cmb-badge", timeout=10_000)
    _settle(phone)
    ph = phone.evaluate("""() => {
        const cs = getComputedStyle(document.documentElement);
        const probe = (name) => { const v = cs.getPropertyValue(name).trim();
            if (!v) return null;
            const el = document.createElement('span'); el.style.color = v;
            document.body.appendChild(el);
            const c = getComputedStyle(el).color; el.remove(); return c; };
        return {community: getComputedStyle(
                    document.querySelector('.cmb-banner .cmb-badge.community')).color,
                lav: probe('--lavender'), gold: probe('--gold'), mauve: probe('--mauve')};
    }""")
    phone.click(".cmb-back")
    phone.wait_for_selector(".cmb-hero .cmb-badge.official", timeout=10_000)
    _settle(phone)
    ph["official"] = phone.evaluate("""() => {
        const cs = getComputedStyle(
            document.querySelector('.cmb-hero .cmb-badge.official'));
        return {face: cs.backgroundImage, ink: cs.color, bg: cs.backgroundColor};
    }""")

    desk = logged_in_page(**DESKTOP)
    _json_route(desk, "**/api/contests", _MOBILE_BOARD)
    _json_route(desk, "**/api/contest/mine",
                {"contests": [], "total_entries": 0, "sync_running": False})
    _json_route(desk, "**/api/contest/*/artworks", {"entries": [], "total_count": 104})
    _json_route(desk, "**/api/contest/sync", {"started": False, "skipped": "recent"})
    desk.goto("/", wait_until="domcontentloaded")
    _freeze_motion(desk)
    desk.wait_for_selector(".mgx-navspine", timeout=10_000)
    desk.click('.mgx-navspine button.mgx-nav:has-text("Contests")')
    desk.wait_for_selector(".mgct-h.official", timeout=10_000)
    _settle(desk)
    dk = desk.evaluate("""() => {
        const c = (s) => { const el = document.querySelector(s);
                           return el ? getComputedStyle(el).color : null; };
        return {hOfficial: c('.mgct-h.official'), hCommunity: c('.mgct-h.community')};
    }""")
    desk.click(".mgct-card")                       # the community contest's own detail
    desk.wait_for_selector(".mgct-badge.community", timeout=10_000)
    _settle(desk)
    dk["badgeCommunity"] = desk.evaluate(
        "() => getComputedStyle(document.querySelector('.mgct-badge.community')).color")
    # The OFFICIAL badge is read LAST so it is the one still on screen for the proof phase
    # below -- it is the half the ruling actually moved.
    desk.click(".mgct-back")
    desk.wait_for_selector(".mgct-official", timeout=10_000)
    desk.click(".mgct-official")                   # the featured official contest
    desk.wait_for_selector(".mgct-badge.official", timeout=10_000)
    _settle(desk)
    dk["badgeOfficial"] = desk.evaluate("""() => {
        const cs = getComputedStyle(document.querySelector('.mgct-badge.official'));
        return {face: cs.backgroundImage, ink: cs.color, bg: cs.backgroundColor};
    }""")

    assert None not in (ph["lav"], ph["gold"], ph["mauve"]), (
        "a token this test compares against no longer resolves: {!r}".format(ph))
    # The phone half of the law. OFFICIAL is metal, so its gold is the gradient's dominant
    # stop rather than its text colour; COMMUNITY is a plain lavender word.
    assert "gradient" in ph["official"]["face"] and ph["gold"] in ph["official"]["face"], (
        "the phone's OFFICIAL badge face is {!r} -- the law is gold metal, a gradient whose "
        "dominant stop is --gold ({})".format(ph["official"]["face"], ph["gold"]))
    assert ph["community"] == ph["lav"], (
        "the phone's COMMUNITY badge is {} -- the law is lavender ({})".format(
            ph["community"], ph["lav"]))
    # The desktop half, and the two words wherever desktop writes them.
    assert dk["hOfficial"] == ph["gold"], (
        "the desktop board's 'Official' header is {} -- the law is gold ({}), which is "
        "what the phone's official badge is made of".format(dk["hOfficial"], ph["gold"]))
    assert dk["hCommunity"] == ph["lav"], (
        "the desktop board's 'Community' header is {} -- the law is lavender ({}), which is "
        "what the phone paints".format(dk["hCommunity"], ph["lav"]))
    # ZERO DRIFT, asserted between the two REAL renders rather than between two stylesheets:
    # the same face, the same ink, on a 1280pt window and a 390pt one.
    assert dk["badgeOfficial"]["face"] == ph["official"]["face"], (
        "the OFFICIAL badge wears a different face on each surface --\n  desktop {!r}\n  "
        "phone   {!r}".format(dk["badgeOfficial"]["face"], ph["official"]["face"]))
    assert dk["badgeOfficial"]["ink"] == ph["official"]["ink"], (
        "the OFFICIAL badge's ink differs: desktop {}, phone {}".format(
            dk["badgeOfficial"]["ink"], ph["official"]["ink"]))
    assert ph["lav"] not in dk["badgeOfficial"]["face"] and (
        dk["badgeOfficial"]["bg"] != ph["lav"]), (
        "the desktop OFFICIAL badge is filled lavender ({}) -- that was the state between "
        "the two 2026-09-05 rulings and is the exact revert this pins: {!r}".format(
            ph["lav"], dk["badgeOfficial"]))
    assert dk["badgeCommunity"] == ph["lav"], (
        "the desktop COMMUNITY badge is {} -- the law is lavender ({})".format(
            dk["badgeCommunity"], ph["lav"]))
    assert ph["mauve"] not in (dk["hCommunity"], dk["badgeCommunity"]), (
        "the desktop community word fell back onto mauve: {!r}".format(dk))
    assert dk["badgeCommunity"] != ph["gold"], (
        "the desktop COMMUNITY badge is gold -- gold belongs to OFFICIAL since the ruling")

    # PROVE IT. The OFFICIAL badge exactly as it read between the two 2026-09-05 rulings --
    # a FLAT lavender fill with pale ink -- applied as an in-page override (never a
    # committed revert) to the badge on screen right now. Every official assertion above
    # has to flip: no gradient, no gold, and the fill back on lavender.
    desk.add_style_tag(content=(
        ".mgct-badge.official { background: var(--lavender) !important;"
        " color: #14102a !important; }"))
    _settle(desk)
    reverted = desk.evaluate("""() => {
        const cs = getComputedStyle(document.querySelector('.mgct-badge.official'));
        return {face: cs.backgroundImage, ink: cs.color, bg: cs.backgroundColor};
    }""")
    assert reverted["bg"] == ph["lav"] and "gradient" not in reverted["face"], (
        "the pre-ruling rule no longer changes what the OFFICIAL badge paints ({!r} vs "
        "lavender {}) -- this guard is reading something other than that badge's face"
        .format(reverted, ph["lav"]))
    assert ph["gold"] not in reverted["face"], (
        "the reverted OFFICIAL badge still carries gold ({}) in its face {!r} -- the gold "
        "this test reads is coming from somewhere the ruling does not govern".format(
            ph["gold"], reverted["face"]))


# ---------------------------------------------------------------------------
# THE LIBRARY STANDS STILL (2026-09-05)
# ---------------------------------------------------------------------------
# Count the app's OWN calls, in the page, by wrapping window.fetch before any bundle runs.
# api.js is the one request module (its own header: "nothing else under gallery/src calls
# fetch" bar three named exemptions), so this sees every /api/ call the shell makes. Read
# via page.evaluate rather than performance.getEntriesByType: a 100-card page pushes well
# past the resource-timing buffer's default 250 entries, and dropped entries would make a
# "no request was made" assertion pass for the wrong reason.
#
# The same wrapper also owns the HOLD, which is how the race below is made observable. A
# route handler cannot do this job: Playwright's sync API dispatches route handlers on the
# calling thread, so a handler that slept would also block the very page.evaluate that has to
# fire the completion event MID-flight. Held in the page instead -- the first request whose
# URL contains `__mgHold.pattern` is parked on a promise until the test releases it, and the
# real fetch then runs untouched. One request only (the pattern is cleared as it matches), so
# whatever the app does next is unimpeded and countable.
_COUNT_FETCH_JS = """
window.__mgCalls = { library: 0, account: 0 };
window.__mgHold = { pattern: null, started: 0, release: null };
const _f = window.fetch;
window.fetch = function (...args) {
  const u = String((args[0] && args[0].url) || args[0] || "");
  if (u.split("?")[0].endsWith("/api/library")) window.__mgCalls.library++;   // not /api/library-path
  else if (u.indexOf("/api/account") >= 0) window.__mgCalls.account++;
  const h = window.__mgHold;
  if (h.pattern && u.indexOf(h.pattern) >= 0) {
    h.pattern = null;
    h.started++;
    return new Promise((go) => { h.release = go; }).then(() => _f.apply(window, args));
  }
  return _f.apply(this, args);
};
"""

# The identity of what is on screen: every card's own thumbnail, in render order. Grid.jsx
# hangs no media_id on the card element, and this is the value that would change if the
# grid restacked -- which is the whole subject.
_TILES_JS = ("() => Array.from(document.querySelectorAll('.mgg-card img.mgg-art'))"
             ".map((el) => el.getAttribute('src'))")


@pytest.fixture()
def paged_library_server(tmp_path_factory, monkeypatch):
    """An already-onboarded install with enough rows to actually PAGE -- its own server.

    The module's shared `render_server` holds six rows, which is one page at every per-page
    the UI offers (50/100/200 -- FiltersPanel.jsx's PER_CYCLE, GalleryMobile's
    PER_PAGE_OPTS), and per-page is not addressable in the URL either (gen/urlState.js reads
    page/image/series and nothing else). "Page 2" cannot be reached over there at all. So
    this seeds 120 rows against a server of its own rather than reshaping the fixture the
    other eighteen tests measure against -- the same call
    `test_setup_wizard_onboards_a_genuinely_fresh_install` makes for the opposite state.

    It pins no coded tree and seeds no pack of its own, and that is deliberate rather than
    an omission. This fixture is FUNCTION-scoped, so pytest has already set up conftest's
    autouse, function-scoped `_isolated_branding` (which points `branding_root()` at this
    test's own `tmp_path/branding`) and `_sealed_roster_container` (which writes a sealed
    pack at the path `_container_path()` then resolves to, and clears the sealed
    caches afterwards) by the time it runs. `render_server` pins both itself because it is
    MODULE-scoped and is therefore set up BEFORE those -- the distinction that produced the
    2026-09-10 bug. If this fixture is ever given a wider scope it acquires that problem and
    must pin for itself, the way `render_server` and `fresh_install_server` do.

    The clock it does pin itself, because conftest pins no clock at any scope -- see
    `pin_daytime_clock`.
    """
    import datetime as _dt
    import logging
    from types import SimpleNamespace

    from werkzeug.serving import make_server

    from tests.conftest import pin_daytime_clock

    wz_log = logging.getLogger("werkzeug")
    wz_level = wz_log.level
    wz_log.setLevel(logging.ERROR)

    root = tmp_path_factory.mktemp("render-harness-paged")
    config_path = root / "config.json"
    monkeypatch.setenv("MOONGLADE_DISABLE_WATCH", "1")
    monkeypatch.setattr(core, "_config_path", lambda: config_path)
    monkeypatch.setattr(core, "_cfg", {})
    # Before the server exists, let alone answers: the clock this install reads, pinned to a
    # fixed daytime weekday instant (dev/tests/conftest.py::pin_daytime_clock).
    pin_daytime_clock(monkeypatch)
    # 120 rows at the default 100 per page = exactly two pages, so page 2 is a real place
    # with real cards on it (20 of them) rather than an empty edge case.
    save_catalog(root / "catalog.db", [
        {f: "" for f in CATALOG_FIELDS} | {
            "media_id": str(1000 + i), "filename": "paged_%03d.png" % i,
            "prompt_preview": "paged row %d" % i,
            "created_at": "2025-02-01T%02d:%02d:00" % (i // 60, i % 60)}
        for i in range(120)
    ])
    # A REAL bitmap for the NEWEST row (media_id 1119, the first card on page 1 under the
    # default newest-first sort), for the same reason render_server writes harness_0.png:
    # /api/similar refuses before it ever reaches the CLIP sidecar unless find_image_file
    # resolves an actual file ("image file not found", 200). The ◈ test below needs the
    # answering half of that route, not its refusal.
    from PIL import Image
    Image.new("RGB", (900, 600), (120, 90, 180)).save(root / "paged_119.png")
    web_accounts_mod.add_or_update_web_user(_USERNAME, _PASSWORD)
    # Already onboarded, exactly as render_server is: a key, so app_page() serves the real
    # gallery instead of the Setup Wizard...
    cfg = json.loads(config_path.read_text()) if config_path.exists() else {}
    cfg["PIXAI_API_KEY"] = "sk-render-harness-fake"
    config_path.write_text(json.dumps(cfg))
    # ...and every surface's first-run guide already answered (_seed_guide_seen).
    _seed_guide_seen(root)
    # ...and every earned achievement pre-marked seen, so no .ach-m2 celebration is up while
    # the grid is being measured. window.Ach.check() runs on mg-gen-done (App.jsx, and now
    # AppMobile.jsx too), which is precisely the event this test fires. With the clock pinned
    # above, "every earned achievement" is the same set whatever hour this run started in.
    _telem = load_telemetry(root)
    _metrics = achievement_metrics(root / "catalog.db")
    _metrics.update(telemetry_metrics(root))
    _ach = compute_achievements(_metrics, sets=_telem.get("sets", {}))
    _today = _dt.date.today().isoformat()
    _earned = [a["id"] for a in _ach["achievements"] if a["earned"]]
    save_ach_state(root, {"seen": _earned, "earned_at": {i: _today for i in _earned}})

    server = make_server("127.0.0.1", 0, create_app(root), threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True,
                              name="render-harness-paged-server")
    thread.start()
    try:
        yield SimpleNamespace(base_url="http://127.0.0.1:%d" % server.server_port,
                              config_path=config_path, root=root)
    finally:
        server.shutdown()
        thread.join(timeout=5)
        wz_log.setLevel(wz_level)


def test_a_finished_generation_never_moves_the_page_the_owner_is_reading(
        paged_library_server, render_browser, monkeypatch):
    """THE POLICY (owner, 2026-09-05): nothing moves the owner's view of the library except
    his own hands. A generation finishing announces itself; it never restacks the grid.

    App.jsx's completion handler used to be `const refresh = () => { load(1, true); ... }`
    fired by mg-gen-done and mg-result -- i.e. by EVERY edit / enhance / fix / scene /
    generate / upscale (gen/submitTask.js dispatches mg-gen-done for all six) and by the
    video drawer. Read page 7 of your own library, have a job you queued ten minutes ago
    land, and the grid you were reading was replaced by page 1 under your eyes.

    Both halves are measured here on one real page with one instrument, and they are each
    other's proof: on page 2 the dispatch must produce NO library request and no visible
    change at all, and on page 1 the SAME dispatch must produce one. A "no request" that
    could never have fired would pass the first half and fail the second.

    The event is delivered by hand (`window.dispatchEvent(new CustomEvent("mg-gen-done"))`)
    rather than by running a real generation, which would need a real PixAI account and
    real credits -- this harness has neither. Everything downstream of the dispatch is the
    real shipped shell against the real Flask app.
    """
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)
    assert core._config_path() == paged_library_server.config_path

    ctx = render_browser.new_context(
        viewport={"width": DESKTOP["width"], "height": DESKTOP["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    ctx.add_init_script(_COUNT_FETCH_JS)
    try:
        page = ctx.new_page()
        _login(page)

        # --- ON PAGE 2, where the owner put himself -----------------------------------
        _visit(page, "/?page=2")
        page.wait_for_selector(".mgg-card")
        page.wait_for_selector(".pagebar .pg-num.current")
        _dismiss_any_achievement_toast(page)
        _settle(page)

        assert page.locator(".pagebar .pg-num.current").inner_text().strip() == "2", (
            "the harness never reached page 2, so nothing below is measuring the subject")
        tiles_before = page.evaluate(_TILES_JS)
        assert tiles_before, "page 2 rendered no cards"
        before = page.evaluate("() => ({ ...window.__mgCalls })")
        scroll_before = page.evaluate("() => window.scrollY")

        page.evaluate("() => window.dispatchEvent(new CustomEvent('mg-gen-done'))")
        # The credits chip is refreshed unconditionally, on every page -- so a fresh
        # /api/account call is the proof the handler really ran, which is what stops the
        # "no library request" assertion below from passing vacuously. /api/account is
        # fetched exactly twice in this app (App.jsx's mount effect and this handler);
        # nothing polls it.
        page.wait_for_function(
            "(n) => window.__mgCalls.account > n", arg=before["account"])
        _settle(page)

        after = page.evaluate("() => ({ ...window.__mgCalls })")
        assert after["library"] == before["library"], (
            "a finished generation re-loaded the library from page 2 ({} -> {} calls) -- "
            "the grid the owner was reading was thrown away".format(
                before["library"], after["library"]))
        assert "page=2" in page.url, (
            "the address left page 2 on a completion: {}".format(page.url))
        assert page.locator(".pagebar .pg-num.current").inner_text().strip() == "2", (
            "the grid moved off page 2 on a completion")
        assert page.evaluate(_TILES_JS) == tiles_before, (
            "the visible tiles changed under the reader on a completion")
        assert page.evaluate("() => window.scrollY") == scroll_before

        # --- AND ON PAGE 1, the default perch, where a refresh moves nothing -----------
        # A user's own hand on the pager: this one IS allowed to move everything.
        page.click('.pagebar .pg-nav:has-text("Prev")')
        page.wait_for_function(
            "() => { const el = document.querySelector('.pagebar .pg-num.current');"
            " return el && el.textContent.trim() === '1'; }")
        _settle(page)
        assert "page=" not in page.url, (
            "page 1 is the address's default and omits the param (gen/urlState.js): {}"
            .format(page.url))
        one_before = page.evaluate("() => ({ ...window.__mgCalls })")

        page.evaluate("() => window.dispatchEvent(new CustomEvent('mg-gen-done'))")
        # Same instrument, opposite expectation: here the refresh IS the wanted behaviour
        # (same page, same address, the new picture simply arrives at the top), so the
        # library call must appear.
        page.wait_for_function(
            "(n) => window.__mgCalls.library > n", arg=one_before["library"])
        _settle(page)
        assert page.locator(".pagebar .pg-num.current").inner_text().strip() == "1"
        assert "page=" not in page.url
    finally:
        ctx.close()


def test_a_completion_leaves_the_similar_view_alone_even_at_page_1(
        paged_library_server, render_browser, monkeypatch):
    """The perch is not the whole rule: at page 1, ◈ Similar still refuses.

    The first pass guarded only the page number, so at page 1 -- the default perch, where a
    refresh was reasoned to move nothing -- a completion reloaded the library underneath an
    open ◈ Similar view. The grid is not even mounted there (SimilarResults takes its place)
    and the whole contract of the token is that the library beneath it is UNTOUCHED, so ✕
    puts back exactly what was there without re-running anything. Reloading it under the
    token breaks that promise invisibly: nothing on screen moves, and then the ✕ hands back
    a different library. The phone refused under its own Similar from the start
    (AppMobile.jsx's genSimilarRef); this is the desktop catching up.

    Both halves again, one instrument: with the token up the SAME dispatch must produce no
    library request at all, and with it dismissed -- same page, same everything else -- it
    must produce one. Only the CLIP maths is stubbed (see _fake_similar_module); the route,
    the door, the token and the results are the real shipped ones.
    """
    import sys
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)
    # Neighbours that really exist in this catalog, so api_similar's own get_row lookups
    # resolve and real result tiles render.
    stub_code_module(monkeypatch, "similar",
                     _fake_similar_module([("1118", 0.93), ("1117", 0.87)]))

    ctx = render_browser.new_context(
        viewport={"width": DESKTOP["width"], "height": DESKTOP["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    ctx.add_init_script(_COUNT_FETCH_JS)
    try:
        page = ctx.new_page()
        _login(page)
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        _settle(page)
        assert "page=" not in page.url, "the harness did not start on the default perch"

        # The ◈ door on the newest card -- the one row with a real bitmap on disk, so the
        # route answers with neighbours instead of "image file not found".
        page.locator(".mgg-card").first.locator(".mgg-door").click()
        page.wait_for_selector(".simres")
        page.wait_for_selector(".simres-grid .simres-card")
        assert page.locator(".mgg-card").count() == 0, (
            "the library grid is still mounted under the ◈ view -- this test is not in the "
            "state it claims to be measuring")
        assert page.locator(".mgl-simtok").count() == 1, "no ◈ token in the library bar"
        _settle(page)

        cards_before = page.evaluate(
            "() => Array.from(document.querySelectorAll('.simres-card img'))"
            ".map((el) => el.getAttribute('src'))")
        assert len(cards_before) == 3, (
            "expected the source tile plus two lookalikes, got {}".format(cards_before))
        token_before = page.locator(".mgl-simcount").inner_text().strip()
        assert "match" in token_before
        before = page.evaluate("() => ({ ...window.__mgCalls })")

        page.evaluate("() => window.dispatchEvent(new CustomEvent('mg-gen-done'))")
        # Same proof-of-life as the page-2 half above: the credits chip is refreshed on
        # every completion whatever the shell is showing, so a fresh /api/account call is
        # what stops the "no library request" assertion from passing vacuously.
        page.wait_for_function("(n) => window.__mgCalls.account > n", arg=before["account"])
        _settle(page)

        after = page.evaluate("() => ({ ...window.__mgCalls })")
        assert after["library"] == before["library"], (
            "a finished generation re-loaded the library underneath the ◈ token ({} -> {} "
            "calls) -- the ✕ no longer restores what was there".format(
                before["library"], after["library"]))
        assert page.locator(".mgl-simtok").count() == 1, "the ◈ token went away on a completion"
        assert page.locator(".mgl-simcount").inner_text().strip() == token_before
        assert page.evaluate(
            "() => Array.from(document.querySelectorAll('.simres-card img'))"
            ".map((el) => el.getAttribute('src'))") == cards_before, (
            "the lookalikes changed under the reader on a completion")
        assert page.locator(".mgg-card").count() == 0, (
            "the library grid came back over the ◈ results on a completion")

        # --- and the other half: dismiss the token, and the SAME dispatch does refresh ----
        _dismiss_any_achievement_toast(page)
        page.locator(".mgl-simtok-x").click()
        page.wait_for_selector(".mgg-card")
        _settle(page)
        cleared = page.evaluate("() => ({ ...window.__mgCalls })")
        assert cleared["library"] == before["library"], (
            "dismissing the ◈ token re-fetched the library -- it is supposed to restore "
            "the page that was never touched")

        page.evaluate("() => window.dispatchEvent(new CustomEvent('mg-gen-done'))")
        page.wait_for_function("(n) => window.__mgCalls.library > n", arg=cleared["library"])
        _settle(page)
        assert page.locator(".pagebar .pg-num.current").inner_text().strip() == "1"
    finally:
        ctx.close()


def test_a_completion_never_out_races_the_owners_own_page_change(
        paged_library_server, render_browser, monkeypatch):
    """The page the owner ASKS for is the page he gets, whenever the completion lands.

    The window this measures: goToPage writes ?page=2 and calls load(2, true), but the
    shell's own `page` only becomes 2 when the SERVER answers. A completion landing in
    between read the page he was LEAVING, decided it was at the page-1 perch, and fired its
    own load(1, true) -- whose newer reqSeq (useLibrary.js) then discarded the page-2
    response the owner was waiting on, and whose settled page dragged the address back to
    the front of the library. The rule held; the race beat it.

    Made observable by holding the page-2 request itself in the page (see _COUNT_FETCH_JS's
    __mgHold), which is exactly the mid-flight moment, and firing the completion while it
    hangs there. Everything else is the real shipped shell against the real Flask app: the
    real pager button, the real request, the real address.
    """
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)

    ctx = render_browser.new_context(
        viewport={"width": DESKTOP["width"], "height": DESKTOP["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    ctx.add_init_script(_COUNT_FETCH_JS)
    try:
        page = ctx.new_page()
        _login(page)

        # What page 2 actually looks like, read once from a plain visit, so "his response
        # rendered" is an assertion about real cards and not about a page number alone.
        _visit(page, "/?page=2")
        page.wait_for_selector(".mgg-card")
        page.wait_for_selector(".pagebar .pg-num.current")
        _dismiss_any_achievement_toast(page)
        _settle(page)
        page_two_tiles = page.evaluate(_TILES_JS)
        assert page_two_tiles, "page 2 rendered no cards"

        # Back to the perch, by a fresh load (which re-arms the counters and the hold).
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        page.wait_for_selector(".pagebar .pg-num.current")
        _dismiss_any_achievement_toast(page)
        _settle(page)
        page_one_tiles = page.evaluate(_TILES_JS)
        assert page_one_tiles != page_two_tiles, (
            "pages 1 and 2 render identical tiles -- nothing below could tell them apart")
        assert page.locator(".pagebar .pg-num.current").inner_text().strip() == "1"

        # Park the page-2 request the moment it is made. `page=2&` is unambiguous in the
        # query api.js builds (`?page=2&page_size=100`) -- per_page is 100, not 2.
        page.evaluate("() => { window.__mgHold.pattern = 'page=2&'; }")
        before = page.evaluate("() => ({ ...window.__mgCalls })")

        # The owner's own hand on the pager -- and then, mid-flight, the completion.
        page.click('.pagebar .pg-nav:has-text("Next")')
        page.wait_for_function("() => window.__mgHold.started > 0")
        assert "page=2" in page.url, (
            "goToPage's pushState is what makes this the owner's navigation; without it "
            "there is no intent for a completion to out-race: {}".format(page.url))
        page.evaluate("() => window.dispatchEvent(new CustomEvent('mg-gen-done'))")
        page.wait_for_function("(n) => window.__mgCalls.account > n", arg=before["account"])
        _settle(page)

        held = page.evaluate("() => ({ ...window.__mgCalls })")
        assert held["library"] == before["library"] + 1, (
            "the completion fired a library load of its own while the owner's page-2 "
            "request was still in the air ({} -> {} calls, only the held one is his) -- "
            "that load wins the reqSeq race and his answer is thrown away".format(
                before["library"], held["library"]))

        # Let his request land.
        page.evaluate("() => window.__mgHold.release()")
        try:
            page.wait_for_function(
                "() => { const el = document.querySelector('.pagebar .pg-num.current');"
                " return el && el.textContent.trim() === '2'; }")
        except _PlaywrightTimeout:
            raise AssertionError(
                "the owner asked for page 2 and the grid is on page {} -- a completion "
                "landing mid-flight took the navigation away from him".format(
                    page.locator(".pagebar .pg-num.current").inner_text().strip()))
        _settle(page)

        assert "page=2" in page.url, (
            "the owner is on page 2 but the address was dragged back: {}".format(page.url))
        assert page.evaluate(_TILES_JS) == page_two_tiles, (
            "page 2's own cards are not what rendered -- his response was discarded and "
            "something else answered for it")
        after = page.evaluate("() => ({ ...window.__mgCalls })")
        assert after["library"] == before["library"] + 1, (
            "a second library load arrived after the owner's own ({} -> {} calls)".format(
                before["library"], after["library"]))
    finally:
        ctx.close()


# The phone's own two reads, for the test below. The grid is a two-COLUMN masonry
# (GalleryGridMobile.jsx's .glm-col / .glm-col-off), so DOM order is not visual order --
# it is still deterministic for the same page, which is all "are these page 2's cards?"
# needs. And the page number lives in prose ("Page 2 of 2 · 120 matches",
# GalleryMobile.jsx's .glm-pager-info) because the phone has no numbered pagebar and no
# ?page= to read it off instead.
_PHONE_TILES_JS = ("() => Array.from(document.querySelectorAll('.glm-grid .glm-tile-img'))"
                   ".map((el) => el.getAttribute('src'))")
_PHONE_PAGE_JS = ("() => { const el = document.querySelector('.glm-pager-info');"
                  " if (!el) return 0;"
                  " const m = /Page\\s+(\\d+)\\s+of/.exec(el.textContent);"
                  " return m ? Number(m[1]) : 0; }")


def _phone_on_page(page, n):
    """Wait until the phone's pager says page `n` -- which it only does once the load has
    landed, because GalleryMobile renders the pager under `!loading`."""
    page.wait_for_function(
        "(n) => { const el = document.querySelector('.glm-pager-info');"
        " if (!el) return false;"
        " const m = /Page\\s+(\\d+)\\s+of/.exec(el.textContent);"
        " return !!m && Number(m[1]) === n; }", arg=n)


def test_a_completion_never_out_races_the_owners_own_page_change_on_the_phone(
        paged_library_server, render_browser, monkeypatch):
    """The same race, the same rule, at 390px -- the phone's own hand on its own pager.

    The desktop's pass closed this on App.jsx (the test above). The phone carried the
    identical shape for the identical reason and was NOT covered by it: GalleryMobile's
    pager calls `load(page + 1, true)` straight through, and AppMobile's completion guard
    read `genPageRef` -- a mirror of `lib.page`, which only becomes 2 when the SERVER
    answers. A completion landing in that window read the page he was LEAVING, found 1,
    passed the perch guard and fired its own load(1, true), whose newer reqSeq
    (useLibrary.js) discarded the page-2 answer he was waiting on. On the phone there is no
    ?page= for that to drag back -- the loaded page IS the whole of where you are -- so the
    only symptom is the one that matters: the tap simply does not happen.

    Same instrument as the desktop's: the page-2 request is HELD in the page
    (_COUNT_FETCH_JS's __mgHold), which is exactly the mid-flight moment, and the
    completion is fired while it hangs there. Everything else is the real shipped mobile
    shell against the real Flask app -- the real pager button, the real request.

    Page 2 is reached by the pager rather than by an address, because this shell keeps no
    page in the URL at all; that absence is the reason the intent ref has to carry it.
    """
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)

    ctx = render_browser.new_context(
        viewport={"width": PHONE["width"], "height": PHONE["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    ctx.add_init_script(_COUNT_FETCH_JS)
    try:
        page = ctx.new_page()
        _login(page)
        _visit(page, "/")
        page.wait_for_selector(".glm-grid .glm-tile")
        page.wait_for_selector(".glm-pager")
        _dismiss_any_achievement_toast(page)
        _settle(page)
        assert page.evaluate(_PHONE_PAGE_JS) == 1, "the phone did not open at page 1"

        # What page 2 actually looks like, read once by the only route this shell offers,
        # so "his response rendered" is an assertion about real cards, not a page number.
        page.click('.glm-pager button:has-text("Next")')
        _phone_on_page(page, 2)
        _settle(page)
        page_two_tiles = page.evaluate(_PHONE_TILES_JS)
        assert page_two_tiles, "page 2 rendered no tiles"

        # Back to the perch, by the pager's own Prev.
        page.click('.glm-pager button:has-text("Prev")')
        _phone_on_page(page, 1)
        _settle(page)
        page_one_tiles = page.evaluate(_PHONE_TILES_JS)
        assert page_one_tiles != page_two_tiles, (
            "pages 1 and 2 render identical tiles -- nothing below could tell them apart")

        # Park the page-2 request the moment it is made. `page=2&` is unambiguous in the
        # query api.js builds (`?page=2&page_size=100`) -- per_page is 100, not 2.
        page.evaluate("() => { window.__mgHold.pattern = 'page=2&'; }")
        before = page.evaluate("() => ({ ...window.__mgCalls })")

        # The owner's own hand on the pager -- and then, mid-flight, the completion.
        page.click('.glm-pager button:has-text("Next")')
        page.wait_for_function("() => window.__mgHold.started > 0")
        page.evaluate("() => window.dispatchEvent(new CustomEvent('mg-gen-done'))")
        # The credits half of the handler is unconditional, so this is how we know the
        # completion really ran and did not simply lose a race with the assertion.
        page.wait_for_function("(n) => window.__mgCalls.account > n", arg=before["account"])
        _settle(page)

        held = page.evaluate("() => ({ ...window.__mgCalls })")
        assert held["library"] == before["library"] + 1, (
            "the completion fired a library load of its own while the owner's page-2 "
            "request was still in the air ({} -> {} calls, only the held one is his) -- "
            "that load wins the reqSeq race and his answer is thrown away".format(
                before["library"], held["library"]))

        # Let his request land.
        page.evaluate("() => window.__mgHold.release()")
        try:
            _phone_on_page(page, 2)
        except _PlaywrightTimeout:
            raise AssertionError(
                "the owner tapped for page 2 and the grid is on page {} -- a completion "
                "landing mid-flight took the navigation away from him".format(
                    page.evaluate(_PHONE_PAGE_JS)))
        _settle(page)

        assert page.evaluate(_PHONE_TILES_JS) == page_two_tiles, (
            "page 2's own cards are not what rendered -- his response was discarded and "
            "something else answered for it")
        after = page.evaluate("() => ({ ...window.__mgCalls })")
        assert after["library"] == before["library"] + 1, (
            "a second library load arrived after the owner's own ({} -> {} calls)".format(
                before["library"], after["library"]))
    finally:
        ctx.close()


# ---------------------------------------------------------------------------
# The Loom as its own arena -- the crossing, measured (2026-09-06)
# ---------------------------------------------------------------------------
# SCOPE_2026-09-06_loom-arena.md's own test note: "Steps 2-3 want a new case here -- cross
# to the Loom and back, and land where you started." These are the assertions no source
# guard can make, because every one is about what a REAL browser does across a REAL
# whole-page navigation between two separately-built bundles: a snapshot written by the
# library's pagehide and read back in the Loom's own document, an address the Loom rewrites
# only after its store has answered, and a phone rule evaluated by an actual matchMedia.
#
# Deliberately catalog-independent. The library's address is SET on the page rather than
# arrived at by paging, so these measure the crossing itself and not how many pictures the
# throwaway catalog happens to hold -- assertions that move with fixture data are exactly
# what this file's own docstring warns about.

_LOOM_READY = ".lv-top, .lm-root"   # whichever skin of the Loom mounted


def _loom_board_param(page):
    return page.evaluate("() => new URLSearchParams(location.search).get('board')")


def test_the_loom_gives_a_storyboard_its_own_address(logged_in_page):
    """A bare /loom grows a ?board= for whatever it opened, and that address opens it again.

    The first half is what makes a storyboard copyable at all; the second is what makes it a
    place rather than a decoration -- and together they are what stops the address and the
    server-side pointer from becoming two different ideas of "which board is open".
    """
    page = logged_in_page(**DESKTOP)
    _visit(page, "/loom")
    page.wait_for_selector(_LOOM_READY)
    page.wait_for_function("() => new URLSearchParams(location.search).get('board')")

    board = _loom_board_param(page)
    assert board, "the Loom opened but put no storyboard in the address"

    # Go somewhere else entirely, then follow the address back: the SAME board must open.
    _visit(page, "/")
    _visit(page, "/loom?board=" + board)
    page.wait_for_selector(_LOOM_READY)
    _settle(page)
    assert _loom_board_param(page) == board, (
        "following a storyboard's own address did not open that storyboard -- the address "
        "is now {!r}".format(_loom_board_param(page)))


def test_an_unknown_storyboard_address_opens_a_real_board_and_says_so(logged_in_page):
    """No blank page and no invented screen: the board you would have got anyway, the app's
    ordinary corner note, and an address that corrects itself to what actually opened."""
    page = logged_in_page(**DESKTOP)
    _visit(page, "/loom?board=nosuchboard")
    page.wait_for_selector(_LOOM_READY)
    page.wait_for_function(
        "() => { const b = new URLSearchParams(location.search).get('board');"
        " return b && b !== 'nosuchboard'; }")
    _settle(page)

    assert _loom_board_param(page) != "nosuchboard"
    toast = page.locator(".mg-toast", has_text="No storyboard at that address")
    assert toast.count() >= 1, "an unknown board id opened silently -- no corner note"


def test_the_return_trip_lands_where_the_library_was(logged_in_page):
    """Cross to the Loom and back, and land where you started -- the whole of owner call 2.

    Measured across the real navigation both ways, because that is the only place it can
    break: the library writes the snapshot as its page goes away, and a different document
    entirely reads it back.
    """
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    page.wait_for_selector(".mgx-actrow")
    # 2026-09-07: wait for the library's FIRST load to land before faking the address.
    # `.mgx-actrow` is painted from boot-time data (Banner.jsx), so it is up long before
    # the grid's own request resolves -- and App's page-mirror effect (App.jsx:465-468,
    # "whenever the loaded page settles somewhere the URL doesn't say") fires the moment
    # `loading` goes false and `total` arrives, calling setUrl({page: 1}); buildUrl
    # deletes `page` for n <= 1 and leaves `image` alone (urlState.js:47-54), so a
    # replaceState made mid-flight came back as `/?image=demo-mid-42` and the test failed
    # on its own setup. Flaked twice in the 3.10 wave on exactly that; a real visit to
    # /?page=3 cannot hit it, because readPage() seeds React's `page` from the real
    # address at mount and the mirror writes back the same 3.
    page.wait_for_selector(".mgg-card")
    page.wait_for_load_state("networkidle")
    _settle(page)

    # The library, somewhere other than its front door.
    page.evaluate("() => history.replaceState(null, '', '/?page=3&image=demo-mid-42')")
    _settle(page)
    assert page.url.endswith("/?page=3&image=demo-mid-42"), (
        "the app rewrote the address to {!r} before the crossing even started -- the "
        "library's own first load was still in flight".format(page.url))

    # Out through the hero's own Loom button -- a plain anchor that runs no JS of its own,
    # which is exactly why the snapshot rides pagehide rather than a click handler.
    page.click("a.mgx-metal-loom")
    page.wait_for_selector(_LOOM_READY)

    back = page.get_attribute("a.lv-close[href]", "href")
    assert back == "/?page=3&image=demo-mid-42", (
        "the back link points at {!r} -- the crossing forgot the page and the open "
        "picture".format(back))

    page.click("a.lv-close[href]")
    page.wait_for_selector(".mgx-actrow")
    assert "page=3" in page.url and "image=demo-mid-42" in page.url, (
        "came back to {!r} instead of the address the library was at".format(page.url))


def test_a_phone_opens_the_phone_layout_and_a_tablet_does_not(logged_in_page):
    """Owner call 5, and the constraint attached to it: "I want to be mindful of the tablet
    still being able to use desktop."

    Both halves in one test on purpose -- the promise IS the pair, and a threshold that
    drifted would break them together while either alone still passed.
    """
    phone = logged_in_page(width=390, height=844)
    _visit(phone, "/loom")
    phone.wait_for_selector(_LOOM_READY)
    assert phone.locator(".lm-root").count() == 1, (
        "a 390px phone got the wide desktop board")

    tablet = logged_in_page(width=768, height=1024)
    _visit(tablet, "/loom")
    tablet.wait_for_selector(_LOOM_READY)
    assert tablet.locator(".lm-root").count() == 0, (
        "a 768px tablet was pulled onto the phone layout -- the auto-open is keyed on a "
        "threshold of its own instead of useIsMobile's phone rule")
    assert tablet.locator(".lv-top").count() == 1


def test_the_manual_switch_still_overrules_the_phone_auto_open(logged_in_page):
    """Never a one-way trip: a phone that asks for the wide board gets it, and keeps it."""
    phone = logged_in_page(width=390, height=844)
    _visit(phone, "/loom")
    phone.wait_for_selector(".lm-root")
    phone.click(".lm-chip:has-text('Desktop')")
    phone.wait_for_selector(".lv-top")
    assert phone.locator(".lm-root").count() == 0

    # ...and it is remembered, so the auto-open does not simply undo it on the next visit.
    _visit(phone, "/loom")
    phone.wait_for_selector(_LOOM_READY)
    _settle(phone)
    assert phone.locator(".lv-top").count() == 1, (
        "the phone auto-open overruled a choice the owner actually made")


# ---------------------------------------------------------------------------
# The desktop Loom built to its Design Handoff (2026-09-29)
# ---------------------------------------------------------------------------
# The owner's window, 1444x815, where he found the Loom "fucking broken": both glass panels
# opened over the board, the full timeline (618 px) left the board 0 px, the drawer could only
# be dragged, the top bar wrapped "← Gallery" onto a row of its own, and the rails and panels
# stayed Moonglade violet under every skin. Each test below measures the fix in a real browser
# and then puts the pre-fix state back as an in-page override to show its metric flips.
OWNER_LOOM = {"width": 1444, "height": 815}

_LOOM_BOARD_JS = """() => {
  const shell = document.querySelector('.lv-shell').getBoundingClientRect();
  const vh = window.innerHeight;
  const card = document.querySelector('.lv-card');
  let cardVisible = false, cardOnTop = false;
  if (card) {
    const r = card.getBoundingClientRect();
    cardVisible = r.height > 20 && r.top >= shell.top - 1 && r.top < vh && r.bottom > shell.top;
    const hit = document.elementFromPoint(r.left + r.width / 2, Math.min(r.top + 30, vh - 2));
    cardOnTop = !!(hit && card.contains(hit));
  }
  return {
    boardVisible: Math.min(shell.bottom, vh) - Math.max(shell.top, 0),
    panels: document.querySelectorAll('.lv-panel').length,
    backdrops: document.querySelectorAll('.lv-backdrop').length,
    cards: document.querySelectorAll('.lv-card').length,
    cardVisible, cardOnTop,
    tl: document.querySelector('.lv-tldrawer').getAttribute('data-tl'),
    tlHeight: document.querySelector('.lv-tlcontent').getBoundingClientRect().height,
    overlayOverflows: (() => { const ov = document.querySelector('.lv-overlay');
      return ov.scrollHeight > ov.clientHeight + 1; })(),
  };
}"""


def _open_owner_loom(logged_in_page):
    page = logged_in_page(**OWNER_LOOM)
    _visit(page, "/loom")
    page.wait_for_selector(".lv-top")
    page.wait_for_selector(".lv-card")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    return page


def test_the_loom_opens_on_its_rails_with_the_board_in_view(logged_in_page):
    """Call 1: both side panels start collapsed to their rails (the page's `startCollapsed`,
    default true) and the board's shot cards are on screen and uncovered."""
    page = _open_owner_loom(logged_in_page)
    m = page.evaluate(_LOOM_BOARD_JS)
    assert m["panels"] == 0 and m["backdrops"] == 0, (
        "the Loom opened with a side panel over the board: {!r}".format(m))
    assert m["cards"] >= 1 and m["cardVisible"] and m["cardOnTop"], (
        "the board's first shot card is not visible and uncovered on open: {!r}".format(m))
    assert m["tl"] == "slim"

    # Phase 2: the pre-fix open state -- a panel and its blurred backdrop over the board --
    # must read as "covered" to the same measurement.
    page.click(".lv-rail .lv-railbtn")
    page.wait_for_selector(".lv-panel.left")
    _settle(page)
    covered = page.evaluate(_LOOM_BOARD_JS)
    assert covered["panels"] == 1 and not covered["cardOnTop"], (
        "opening a panel did not register as covering the board -- the check above is "
        "vacuous: {!r}".format(covered))


def test_the_timeline_grip_cycles_on_a_click_and_never_drags(logged_in_page):
    """Call 2: a click on the grip cycles hidden -> slim -> full -> hidden (The Loom.dc.html
    :168, 1002); the heights are 0 / 86 / the fit rule's full. There is no drag: a press and
    pull on the grip changes nothing."""
    page = _open_owner_loom(logged_in_page)
    seen = [page.evaluate(_LOOM_BOARD_JS)]
    for _ in range(3):
        page.click(".lv-tlhandle")
        _settle(page)
        seen.append(page.evaluate(_LOOM_BOARD_JS))
    states = [m["tl"] for m in seen]
    heights = [round(m["tlHeight"]) for m in seen]
    assert states == ["slim", "full", "hidden", "slim"], states
    assert heights[0] == 86 and heights[2] == 0 and heights[3] == 86, heights
    assert heights[1] > 86, "the full drawer is no taller than slim: {!r}".format(heights)

    # A drag on the grip is not a gesture any more: press, pull 200 px down, let go.
    box = page.locator(".lv-tlhandle").bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x, y + 200, steps=8)
    after_drag_mid = page.evaluate(_LOOM_BOARD_JS)
    page.mouse.up()
    _settle(page)
    after_drag = page.evaluate(_LOOM_BOARD_JS)
    assert round(after_drag_mid["tlHeight"]) == 86 and after_drag["tl"] == "slim", (
        "the drawer followed a drag on its grip: {!r} / {!r}".format(after_drag_mid, after_drag))


def test_the_full_timeline_leaves_the_board_in_view(logged_in_page):
    """Call 3 (the fit rule): the full drawer never takes the board below 240 px, the page
    itself never scrolls, and the drawer's own body is what scrolls when its rows do not fit
    -- at the owner's 1444x815 with the banner up, the case that used to leave the board 0 px
    and "nothing scrollable"."""
    page = _open_owner_loom(logged_in_page)
    page.click(".lv-tlhandle")
    page.wait_for_function("() => document.querySelector('.lv-tldrawer').getAttribute('data-tl') === 'full'")
    _settle(page)
    m = page.evaluate(_LOOM_BOARD_JS)
    assert m["boardVisible"] >= 240, "the full timeline left the board {} px: {!r}".format(
        m["boardVisible"], m)
    assert not m["overlayOverflows"], "the Loom overflows the window under the full timeline: {!r}".format(m)
    body = page.evaluate("""() => { const b = document.querySelector('.lv-tlbody');
      return { oy: getComputedStyle(b).overflowY, sh: b.scrollHeight, ch: b.clientHeight,
               preview: document.querySelector('.lv-tlpreviewzone').getBoundingClientRect().height }; }""")
    assert body["oy"] == "auto", "the full drawer's body cannot scroll: {!r}".format(body)
    assert 150 <= round(body["preview"]) <= 300, "the preview box broke its 150-300 px range: {!r}".format(body)

    # Phase 2: the pre-fix full height (618 px) must leave the board under 240 px here.
    page.add_style_tag(content=".lv-tlcontent{height:618px !important}")
    _settle(page)
    old = page.evaluate(_LOOM_BOARD_JS)
    assert old["boardVisible"] < 240, (
        "the old 618 px drawer still left the board >= 240 px -- the check above proves "
        "nothing at this window: {!r}".format(old))


_TOPBAR_ROWS_JS = """() => {
  const bar = document.querySelector('.lv-top');
  const kids = [...bar.children].filter((el) => {
    const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
  const mids = kids.map((el) => { const r = el.getBoundingClientRect(); return (r.top + r.bottom) / 2; });
  const g = document.querySelector('a.lv-close').getBoundingClientRect();
  return { spread: Math.max(...mids) - Math.min(...mids), barHeight: bar.getBoundingClientRect().height,
           galleryRight: g.right, barRight: bar.getBoundingClientRect().right,
           galleryUpper: getComputedStyle(document.querySelector('a.lv-close')).textTransform,
           mobileInBar: [...bar.querySelectorAll(':scope > label')].some((l) => /Mobile view/.test(l.textContent)),
           hasName: !!bar.querySelector('.lv-sbname') };
}"""


def test_the_loom_top_bar_is_one_row_at_the_owners_width(logged_in_page):
    """Call 5: at 1444 px the whole bar -- name ▾, find and its chips, Draft, the Generate
    cluster, Activity and ← Gallery -- sits on ONE row (the page's bar, The Loom.dc.html
    :46-143). 📱 Mobile view lives in the storyboards popover now; ← Gallery wears sentence case
    (13 px / 500, the unslop pass, pick 1 -- it was the page's uppercase form) and ends the row."""
    page = _open_owner_loom(logged_in_page)
    m = page.evaluate(_TOPBAR_ROWS_JS)
    assert m["spread"] <= 6 and m["barHeight"] <= 62, (
        "the Loom's top bar wrapped at 1444 px: {!r}".format(m))
    assert abs(m["galleryRight"] - (m["barRight"] - 16)) <= 2, "← Gallery does not end the row: {!r}".format(m)
    assert m["galleryUpper"] == "none" and m["hasName"] and not m["mobileInBar"], m

    # The Mobile view switch is one click away, in the ▾ popover.
    page.click(".lv-top .lv-caret")
    page.wait_for_selector(".sb-projpop .sb-projrow input[type=checkbox]")
    page.keyboard.press("Escape")
    _settle(page)

    # Phase 2: a find pill that will not give (the old min-width) plus the old Mobile view chip
    # is the pre-fix bar -- it must read as more than one row to the same measurement.
    page.add_style_tag(content=".lv-top .lv-find{flex:0 0 236px !important;max-width:none !important}"
                               ".lv-top .lv-findchips{flex:none !important}"
                               ".lv-top .harness-oldchip{flex:none;width:300px}")
    page.evaluate("() => { const b = document.createElement('label'); b.className = 'lv-draft harness-oldchip';"
                  " b.textContent = 'Mobile view (the old chip)';"
                  " document.querySelector('.lv-top .lv-draft').after(b); }")
    _settle(page)
    wrapped = page.evaluate(_TOPBAR_ROWS_JS)
    assert wrapped["spread"] > 6, (
        "the pre-fix bar did not wrap at 1444 px -- the one-row check proves nothing: "
        "{!r}".format(wrapped))


_PANEL_SKIN_JS = """(skin) => {
  if (skin === 'moonglade') document.documentElement.removeAttribute('data-skin');
  else document.documentElement.setAttribute('data-skin', skin);
  const panel = getComputedStyle(document.querySelector('.lv-panel'));
  const rail = getComputedStyle(document.querySelector('.lv-rail'));
  return { panelBg: panel.backgroundImage, panelBorder: panel.borderTopColor,
           railBg: rail.backgroundImage, tint: document.querySelector('.lv-seg')
             ? getComputedStyle(document.querySelector('.lv-seg')).backgroundImage : '' };
}"""


def test_a_skin_reaches_the_loom_rails_panels_and_reel(logged_in_page):
    """DECISIONS "Every skin reaches every surface": under Embercourt the glass side panel,
    the rails and the reel's tints are not Moonglade's any more (they were hard-coded violet
    literals, screenshot 04 of the 2026-09-29 audit)."""
    page = _open_owner_loom(logged_in_page)
    page.click(".lv-rail .lv-railbtn")
    page.wait_for_selector(".lv-panel.left")
    _settle(page)
    moon = page.evaluate(_PANEL_SKIN_JS, "moonglade")
    ember = page.evaluate(_PANEL_SKIN_JS, "ember")
    assert moon["panelBg"] != ember["panelBg"], "the side panel ignores the skin: {!r}".format(moon)
    assert moon["panelBorder"] != ember["panelBorder"], (moon, ember)
    assert moon["railBg"] != ember["railBg"], "the rails ignore the skin: {!r}".format(moon)
    assert moon["tint"] and moon["tint"] != ember["tint"], "the reel's tints ignore the skin"

    # Phase 2: the pre-fix literal glass is the same under both skins.
    page.add_style_tag(content=".lv-panel{background:linear-gradient(120deg,rgba(24,18,54,.92) 0%,"
                               "rgba(14,11,32,.95) 100%) !important}")
    _settle(page)
    moon2 = page.evaluate(_PANEL_SKIN_JS, "moonglade")
    ember2 = page.evaluate(_PANEL_SKIN_JS, "ember")
    assert moon2["panelBg"] == ember2["panelBg"], (
        "the literal glass read differently under two skins -- the comparison above cannot "
        "tell a skinned panel from an unskinned one")
    page.evaluate(_PANEL_SKIN_JS, "moonglade")


# ---------------------------------------------------------------------------
# THE PHONE'S FOUNDATIONS (2026-09-06) -- the mobile audit's four confirmed defects
# ---------------------------------------------------------------------------
# Each of the four below was independently re-reproduced on a driven 390x844 chromium
# before it was fixed, and each fails on the pre-fix source. The source-shape guards for
# the wiring these rest on are loom/test/phone-back-layers.test.js.

# What the phone's own scroller is doing, in one read. .glm-body is the tab's scroller
# (gallery-mobile.css gives it overflow-y:auto) and the ONE element every finding here
# turns on -- the pager's landing, the sheet's containment and the per-tab memory are all
# statements about this number.
_BODY_SCROLL_JS = """() => {
    const el = document.querySelector('.glm-body');
    if (!el) return null;
    return { top: el.scrollTop, range: el.scrollHeight - el.clientHeight };
}"""


def _body_top(page):
    return page.evaluate(_BODY_SCROLL_JS)["top"]


def _wheel_over(page, x, y, times=8, dy=600):
    """A real wheel burst, well past the end of anything under the pointer."""
    page.mouse.move(x, y)
    for _ in range(times):
        page.mouse.wheel(0, dy)
    _settle(page)


# HOW DEEP THE BACK LEDGER IS, read off the browser rather than off the app. Each entry the
# layer manager pushes carries its own depth in the history state ({mgLayer: n} --
# gallery/src/hooks/useLayerHistory.js), so the current entry's number IS the number of open
# layers, and the base entry the shell opened on carries none at all.
#   Not `history.length`: that is a high-water mark. It never shrinks on a back, and a
# pushState after one overwrites the forward entry rather than adding to the count -- so a
# second layer opened after any earlier back reads as no growth at all. Measured, not
# assumed: this test's own two-deep stack read 5 against a 4 that had already been reached.
_LAYER_DEPTH_JS = ("() => (window.history.state && window.history.state.mgLayer) || 0")


def _layer_depth(page):
    return page.evaluate(_LAYER_DEPTH_JS)


def test_the_back_gesture_closes_one_layer_at_a_time_and_never_leaves_the_app(
        logged_in_page):
    """THE 2026-09-06 AUDIT'S FIRST FINDING, and an app-wide one.

    The phone half of Similar was the only surface on this shell that guarded the Back
    gesture (AppMobile pushed one same-address entry when it opened). Every OTHER layer it
    stacks over the library -- the full-screen viewer, the picture screen, all six Menu
    destinations, the Folio, the contact sheet, the contest entry screen, and the three
    local drill-ins -- consumed zero history depth, so the phone's own "go up one" walked
    past all of them and straight out of Moonglade.

    Three shapes, in the order a person meets them: one layer, a SWAP of two mutually
    exclusive ones (the viewer and the picture screen null each other, mirroring App.jsx's
    own pairing -- so "Details" trades one layer for another and the depth never moves),
    and a genuine two-deep stack (the Folio opened over a pushed Menu screen: the hero is
    still reachable above .glm-body while a screen is up). The ledger's own depth is read
    at each step, because the defect was never visible in the DOM -- the layers always
    rendered, they simply held no entry to consume.
    """
    page = logged_in_page(**PHONE)
    _visit(page, "/")
    page.wait_for_selector(".glm-grid .glm-tile")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    home = page.url
    assert _layer_depth(page) == 0, "the bare gallery is holding a layer entry"

    # --- one layer: the full-screen viewer -----------------------------------------
    page.locator(_DOOR_TILE).click()
    page.wait_for_selector(".lbm-root")
    _settle(page)
    assert _layer_depth(page) == 1, (
        "the viewer took no history entry -- Back will walk past it and out of the app")
    page.go_back()
    page.wait_for_selector(".lbm-root", state="detached")
    page.wait_for_selector(".glm-grid .glm-tile")
    assert page.url == home, "Back left the app instead of closing the viewer"
    _settle(page)
    assert _layer_depth(page) == 0, "the viewer's entry outlived the viewer"

    # --- a SWAP: viewer -> picture screen is one layer the whole way through --------
    page.locator(_DOOR_TILE).click()
    page.wait_for_selector(".lbm-root")
    page.click(".lbm-actsrow >> text=Details")
    page.wait_for_selector(".idm-root")
    _settle(page)
    assert _layer_depth(page) == 1, (
        "the viewer and the picture screen are mutually exclusive, so trading one for the "
        "other must not stack a second entry -- the depth is {}".format(_layer_depth(page)))
    page.go_back()
    page.wait_for_selector(".idm-root", state="detached")
    page.wait_for_selector(".glm-grid .glm-tile")
    assert page.url == home, "Back left the app instead of closing the picture screen"
    assert page.locator(".lbm-root").count() == 0, (
        "closing the picture screen re-opened the viewer -- the two are mutually "
        "exclusive, so the trade was one layer and Back lands on the library")

    # --- a genuine two-deep stack: the Folio over a pushed Menu screen --------------
    page.click('button[title="More"]')
    page.click('.glm-menu-item:has-text("My Art")')
    page.wait_for_selector(".glm-screen")
    _settle(page)
    assert _layer_depth(page) == 1, "the pushed Menu screen took no history entry"
    page.click('button[title="Folio of Honors"]')
    page.wait_for_selector(".fm-root")
    _settle(page)
    assert _layer_depth(page) == 2, (
        "two stacked layers did not take two entries -- one Back would close both, or "
        "neither")

    page.go_back()
    page.wait_for_selector(".fm-root", state="detached")
    assert page.locator(".glm-screen").count() == 1, (
        "Back closed the Folio AND the screen underneath it -- one press, one layer")
    assert page.url == home
    _settle(page)
    assert _layer_depth(page) == 1, "the ledger did not come down with the Folio"

    page.go_back()
    page.wait_for_selector(".glm-screen", state="detached")
    page.wait_for_selector(".glm-grid .glm-tile")
    assert page.url == home, "the second Back left the app instead of closing the screen"
    _settle(page)
    assert _layer_depth(page) == 0

    # --- and the bare gallery is exactly as it was: no trap ------------------------
    # With nothing open the manager holds no entries, so a Back here does what it always
    # did -- leaves. Proven by landing back on the login page the harness came in through,
    # which is the entry immediately before this one.
    page.go_back()
    page.wait_for_load_state("domcontentloaded")
    assert "/login" in page.url, (
        "Back on the bare gallery did not leave the app -- the manager is holding an "
        "entry for a layer that is not open, which is a trap: {}".format(page.url))


_BANNER_EXPAND_JS = """
() => {
  /* Sample the expand while it is RUNNING. Everything this measures is mid-transition, so
     nothing here may wait for it to settle: the banner's box, the mark's box, and whether
     a point inside the mark that lies BELOW the banner's own bottom edge still belongs to
     the mark. elementFromPoint is the honest test of a clip -- a clipped element keeps its
     layout rect, so a rect alone can never see one.

     ARMED BEFORE THE CLICK, and started by the expand's own commit. t=0 used to be the moment
     this script reached the page, one round trip AFTER the click -- so on a loaded machine
     (the xdist run, 2026-10-08) the expand was already ~40 ms into a smooth climb and its
     "first frame" read 81.9px, failing the no-jump check on a banner that never jumped (a
     40 ms wait between the click and this script reproduces the same numbers on a quiet
     machine). A MutationObserver's callback runs as a microtask right after React commits
     the class change that takes `slim` away, before the browser can paint a frame, so t=0 is
     the expand's first state on every machine -- whether or not `expanding` arrived in the
     same commit, which is the half of the fix frame 0 checks. The frames land in
     window.__mgExpandFrames. */
  const bnr = document.querySelector(".mgx-bnr");
  window.__mgExpandFrames = new Promise((resolve) => {
    const frames = [];
    let t0 = 0, mark = null, band = null;
    const sample = (again) => {
      const b = bnr.getBoundingClientRect();
      const m = mark.getBoundingClientRect();
      const r = band.getBoundingClientRect();
      const x = Math.round(m.left + m.width / 2);
      const y = Math.round(Math.min(m.bottom - 2, b.bottom + 2));
      const hit = document.elementFromPoint(x, y);
      frames.push({
        t: Math.round(performance.now() - t0),
        expanding: bnr.classList.contains("expanding"),
        overflow: getComputedStyle(bnr).overflowY,
        bandOverflow: getComputedStyle(band).overflowY,
        bandMaxH: getComputedStyle(band).maxHeight,
        bnrH: Math.round(b.height * 10) / 10,
        markH: Math.round(m.height * 10) / 10,
        markBelow: Math.round((m.bottom - b.bottom) * 10) / 10,
        // is the point inside the mark, but below the banner's edge, still the mark's?
        belowEdge: m.bottom > b.bottom + 2,
        hitsMark: !!(hit && (hit === mark || mark.contains(hit))),
        bandPaints: r.height > 0 && r.bottom > b.bottom + 2,
      });
      if (!again) return;
      if (performance.now() - t0 < 620) requestAnimationFrame(() => sample(true));
      else resolve(frames);
    };
    const start = new MutationObserver(() => {
      if (bnr.classList.contains("slim")) return;
      start.disconnect();
      clearTimeout(never);
      mark = document.querySelector(".mgx-mark");
      band = document.querySelector(".mgx-bottom");
      t0 = performance.now();
      sample(false);          // t=0, the commit itself, before a frame: where the expand starts
      requestAnimationFrame(() => sample(true));
    });
    start.observe(bnr, { attributes: true, attributeFilter: ["class"] });
    // An expand that never leaves `slim` resolves empty, and the test says the pin was never seen.
    const never = setTimeout(() => { start.disconnect(); resolve(frames); }, 3000);
  });
}
"""


def test_the_banner_expand_never_crops_the_mark_and_never_spills_the_band(logged_in_page):
    """RED TEAM #14 and #24, in a real engine and mid-animation.

    The expand's height pin (`.mgx-bnr.expanding { height: 62px }`) carried an
    `overflow: hidden` on the BANNER, and the mark runs its own independent .5s size
    transition -- 56px to 96px -- inside that still-pinned 62px box. So the pin cropped the
    mark, its halo and its moondust field for the whole animation, contradicting in every
    frame the invariant `.mgx-bnr { overflow: visible }` exists for and that
    loom/test/mark-anim-containment.test.js states in as many words. That suite measures
    static hero-size overhang budgets only; a transitional state is invisible to it, and no
    real-browser test measured this geometry at all.

    The clip is scoped to the returning band now, so this holds both ends at once: the mark
    may spill, and the band still may not.

    Motion is deliberately NOT frozen here -- the animation IS the subject.
    """
    page = logged_in_page(**DESKTOP)
    page.goto("/", wait_until="domcontentloaded")     # no _freeze_motion: see the docstring
    page.wait_for_selector(".mgx-bnr")
    _dismiss_any_achievement_toast(page)
    _settle(page)

    collapse = page.locator('.mgx-sqbtn[title="Collapse the banner to its slim bar"]')
    collapse.click()
    page.wait_for_selector(".mgx-bnr.slim")
    page.wait_for_timeout(700)                        # let the collapse finish entirely

    page.evaluate(_BANNER_EXPAND_JS)                  # armed: it starts at the expand's commit
    page.locator('.mgx-sqbtn[title="Expand the banner to its hero height"]').click()
    frames = page.evaluate("() => window.__mgExpandFrames")

    pinned = [f for f in frames if f["expanding"]]
    assert len(pinned) >= 5, (
        "the expand's pin was never observed -- nothing below measures anything: "
        "{}".format(frames[:6]))

    # 1. THE BANNER IS NOT A CLIP while it expands. This is the invariant the mark's own
    #    halo and moondust rely on at every other moment too.
    assert all(f["overflow"] == "visible" for f in pinned), (
        "the banner clipped itself during the expand: "
        "{}".format(sorted({f["overflow"] for f in pinned})))

    # 2. THE CLIP MOVED, it did not simply go. The band is what the pin has to hold, and
    #    the guard is only narrowed if the band is still clipped in the same frames.
    assert all(f["bandOverflow"] == "hidden" and f["bandMaxH"] == "0px" for f in pinned), (
        "the pin's clip was dropped rather than scoped to the band: {}".format(
            sorted({(f["bandOverflow"], f["bandMaxH"]) for f in pinned})))

    # 3. WHERE THE MARK DOES outgrow the pinned box, it still belongs to the mark --
    #    elementFromPoint below the banner's own edge is what a clip would take away.
    #    Not required to happen: min-height leaves 62px within a few milliseconds, so the
    #    overhang is a handful of pixels for a handful of frames and a slow runner can
    #    step over it. Assertion 1 is the deterministic half; this is the direct evidence
    #    when the timing offers it.
    cropped = [f for f in pinned if f["belowEdge"] and not f["hitsMark"]]
    assert not cropped, (
        "the mark was cropped by the banner mid-expand at {}".format(
            [(f["t"], f["markBelow"]) for f in cropped]))

    # 4. AND THE BAND STILL DOES NOT SPILL. That is what the pin's clip was for, and
    #    narrowing it must not give that up.
    spilling = [f for f in pinned if f["bandPaints"]]
    assert not spilling, (
        "the hero band painted below the pinned banner at {}".format(
            [f["t"] for f in spilling]))

    # 5. and the expand itself is still ONE motion: it starts at the slim row, not at
    #    content height, which is the fix this pin exists for. Frame 0 is the commit that took
    #    `slim` away, so this also fails a pin that arrives a commit late (Banner.jsx's note).
    assert frames[0]["expanding"] and frames[0]["bnrH"] <= 80, (
        "the expand jumped to content height in its first frame again (t, pinned, height): "
        "{}".format([(f["t"], f["expanding"], f["bnrH"]) for f in frames[:4]]))
    assert max(f["bnrH"] for f in frames) > 200, "the banner never reached its hero height"


_DONE_JOB = {"jobs": [{
    "job_id": "77", "type": "generate", "label": "Generated", "status": "done",
    "media_ids": ["100"], "ts": 0, "started_at": 0,
}]}


def test_the_phone_activity_thumbnail_really_opens_the_picture(logged_in_page):
    """RED TEAM #24. The phone's ONE route from "your image is done" to the image.

    Under the library-stands-still policy nothing restacks the grid when a generation
    lands, so the Activity row's thumbnail is the whole of the way there. ActivityRow
    cancels its own anchor for a plain tap and dispatches `mg-open-details` instead -- and
    until this branch the only listener lived in App.jsx, so on the phone the tap was
    swallowed whole: the link cancelled, nothing opened in its place.

    That fix shipped with a regex over the JSX and its own docstring saying the behaviour
    "belongs in dev/tests/test_render_harness.py if it is ever measured live". This is that.
    """
    page = logged_in_page(**PHONE)
    page.route("**/api/jobs", lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps(_DONE_JOB)))
    _visit(page, "/")
    page.wait_for_selector(".glm-grid .glm-tile")
    _dismiss_any_achievement_toast(page)
    _settle(page)

    # Activity is a card in the Menu since the 2026-11-19 layout (look pick B: the header keeps
    # three round buttons -- Folio, Loom, Menu)
    page.click('button[title="More"]')
    page.click('.glm-menu-card[title="Activity"]')
    page.wait_for_selector(".glm-sheet .at-row")
    thumb = page.locator(".glm-sheet .at-row .at-thumb")
    assert thumb.count() == 1, (
        "a finished job with a media id must offer its thumbnail -- there is no other way "
        "to the picture from here")
    before = page.url

    thumb.click()
    page.wait_for_selector(".idm-root")
    assert page.url == before, (
        "the tap followed the desktop shell's /?image= address and reloaded the app "
        "instead of opening the phone's own picture record: {}".format(page.url))
    # ...and the sheet it was tapped in got out of the way, rather than being what the
    # owner lands back on when the picture closes
    assert page.locator('.glm-sheet:has(.at-row)').count() == 0


_MASCOT_PROBE_JS = """
() => {
  /* The restart mascot's own markup, mounted against the SHIPPED stylesheet rather than by
     restarting the harness's server. What is being read is a CSS fact -- whether the rule
     the owner's ruling removed is still gone from the bundle the browser actually loaded --
     and the modal is unreachable here without a real restart. */
  const host = document.createElement("div");
  host.className = "mgcp-pwr-card";
  host.style.cssText = "position:fixed;left:-9999px;top:0;";
  host.innerHTML = '<div class="mgcp-pwr-mascotwrap">'
    + '<div class="mgcp-pwr-halo busy"></div>'
    + '<div class="mgcp-pwr-mascot"></div></div>';
  document.body.appendChild(host);
  const mascot = host.querySelector(".mgcp-pwr-mascot");
  const halo = host.querySelector(".mgcp-pwr-halo");
  const out = {
    mascotAnim: getComputedStyle(mascot).animationName,
    haloAnim: getComputedStyle(halo).animationName,
    // the greyed-out state the ruling explicitly kept
    offFilter: (() => {
      mascot.classList.add("off");
      const f = getComputedStyle(mascot).filter;
      mascot.classList.remove("off");
      return f;
    })(),
    // ...and a class nothing renders any more must not be quietly resurrected in CSS
    spinAnim: (() => {
      mascot.classList.add("spin");
      const a = getComputedStyle(mascot).animationName;
      mascot.classList.remove("spin");
      return a;
    })(),
  };
  host.remove();
  return out;
}
"""


def test_the_restart_mascot_holds_still_and_the_halo_keeps_pulsing(logged_in_page):
    """RED TEAM #24, and the owner's own words: "I don't want the mascot to spin anymore.
    it just looks wrong. I like the pulse, we can keep that."

    Both halves of that ruling, read off the stylesheet the browser really loaded: the
    mascot has no animation of its own, the halo's pulse is untouched, and the `spin` class
    the removal took out of the JSX does not quietly still exist in CSS waiting for someone
    to put the class back. Nothing measured this in a browser before -- and cpSpin itself
    is still defined and still used by the job console's spinner, so a stray selector here
    would animate again with no source change anyone would notice.

    Mounted directly rather than by opening the modal: reaching it needs a real restart of
    the harness's own server, and what is under test is a CSS fact, not the route to it.
    """
    page = logged_in_page(**DESKTOP)
    page.goto("/", wait_until="domcontentloaded")     # no motion freeze: it would zero these
    page.wait_for_selector(".mgx-bnr")
    _settle(page)
    seen = page.evaluate(_MASCOT_PROBE_JS)

    assert seen["mascotAnim"] == "none", (
        "the restart mascot is animating again: {}".format(seen["mascotAnim"]))
    assert seen["spinAnim"] == "none", (
        "a .spin rule survived in the stylesheet: {}".format(seen["spinAnim"]))
    # The pulse the owner kept, now with the ember the 2026-09-07 restart-card verdict
    # layered beside it on the same beat. Both names, in that order, on the one element.
    assert [a.strip() for a in seen["haloAnim"].split(",")] == ["cpPulse", "cpEmber"], (
        "the halo's pulse+ember pair is not what ships: {}".format(seen["haloAnim"]))
    assert "grayscale" in seen["offFilter"], (
        "the greyed stopped-server state went with it: {}".format(seen["offFilter"]))


def test_two_fast_backs_inside_a_layers_exit_animation_do_not_leave_the_app(
        logged_in_page):
    """RED TEAM #13. The ledger and the visible layer disagreed for 200-220ms every time.

    Five of the ten registered layers -- the Menu screens, Branding, the composer's Advanced
    screen, Duplicates and the Folio -- keep their `open` flag true for another fifth of a
    second after being told to close, because that is how long their exit takes to play.
    onPop dropped its entry the instant the FIRST Back arrived, so for that whole window
    `depth` read 0 while a full-screen layer still covered the display -- and a second real
    Back inside it found nothing of ours to consume and went straight to the browser. The
    app closed with the screen still on screen: the exact defect the manager exists to fix.

    Two presses, thirty milliseconds apart, driven from inside the page so they really land
    inside the window -- a wait_for_selector(state="detached") between them would step over
    the whole bug. The layer's exit is a JS timer, not a CSS transition, so the harness's
    motion freeze does not shorten it.
    """
    page = logged_in_page(**PHONE)
    _visit(page, "/")
    page.wait_for_selector(".glm-grid .glm-tile")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    home = page.url

    page.click('button[title="More"]')
    page.click('.glm-menu-item:has-text("My Art")')
    page.wait_for_selector(".glm-screen")
    _settle(page)
    assert _layer_depth(page) == 1

    page.evaluate("""() => new Promise((r) => {
        window.history.back();
        setTimeout(() => { window.history.back(); setTimeout(r, 80); }, 30);
    })""")
    assert page.url == home, (
        "a second Back inside the exit animation left the app while the screen was still "
        "on it: {}".format(page.url))

    page.wait_for_selector(".glm-screen", state="detached")
    page.wait_for_selector(".glm-grid .glm-tile")
    _settle(page)
    assert _layer_depth(page) == 0, "the ledger did not come down with the screen"
    # ...and the gallery underneath is not a trap: with nothing open, Back leaves as always
    page.go_back()
    page.wait_for_load_state("domcontentloaded")
    assert "/login" in page.url, (
        "the swallowed press was never handed back -- the manager is holding an entry for "
        "a layer that is not open: {}".format(page.url))


def test_the_pager_lands_each_page_at_its_top(
        paged_library_server, render_browser, monkeypatch):
    """THE 2026-09-06 AUDIT'S SECOND FINDING: tap Next from halfway down page 1 and page 2
    opened already halfway down -- the search field, the media pills and the whole first row
    of pictures scrolled away above a page not one word of which had been read.

    GalleryMobile's Prev/Next just calls load(page +/- 1, true); nothing ever touched
    .glm-body's offset, so the scroller kept whatever the READER had left it at while the
    tiles under it were replaced wholesale. The fix rides the owner's own load (AppMobile's
    userLoad, the intent path the library-stands-still policy already runs everything
    through), so a background refresh is untouched -- and it fires only when the page really
    changed.

    Needs a library that pages, so it takes `paged_library_server`'s 120 rows rather than
    the module fixture's six.
    """
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)

    ctx = render_browser.new_context(
        viewport={"width": PHONE["width"], "height": PHONE["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    try:
        page = ctx.new_page()
        _login(page)
        _visit(page, "/")
        page.wait_for_selector(".glm-grid .glm-tile")
        page.wait_for_selector(".glm-pager")
        _dismiss_any_achievement_toast(page)
        _settle(page)
        assert page.evaluate(_PHONE_PAGE_JS) == 1, "the phone did not open at page 1"

        start = page.evaluate(_BODY_SCROLL_JS)
        assert start["range"] > 400, (
            "the phone's library has only {:.0f}px of scroll range at 390x844 -- there is "
            "no 'halfway down' for this test to leave the reader at".format(start["range"]))
        page.evaluate("() => { document.querySelector('.glm-body').scrollTop = 400; }")
        _settle(page)
        assert _body_top(page) == 400, (
            "the library scroller would not take a test offset -- nothing below measures "
            "anything")
        # ...and from there the first rows of pictures really are scrolled away, which is the
        # complaint. (Since the 2026-11-19 layout, look pick B, the search field and the media
        # pills are sticky and never leave; what goes is the header above them, and the pictures.)
        away = page.evaluate("""() => {
            const body = document.querySelector('.glm-body').getBoundingClientRect();
            const first = document.querySelector('.glm-grid .glm-tile').getBoundingClientRect();
            return first.bottom <= body.top + 120;
        }""")
        assert away and page.locator(".glm-hero.away").count() == 1, (
            "the first row of pictures is still on screen at 400px down, so 'the page's top "
            "scrolled away' is not the state this test starts from")

        page.click('.glm-pager button:has-text("Next")')
        _phone_on_page(page, 2)
        _settle(page)

        landed = _body_top(page)
        assert landed == 0, (
            "page 2 opened {:.0f}px down -- the reader lands mid-page on a page they have "
            "not read".format(landed))
        page.wait_for_selector(".glm-hero:not(.away)")   # at the top of a page the header is back
        geo = page.evaluate("""() => {
            const body = document.querySelector('.glm-body').getBoundingClientRect();
            const bar = document.querySelector('.glm-bar').getBoundingClientRect();
            const pills = document.querySelector('.glm-bar2').getBoundingClientRect();
            return {bodyTop: body.top, barTop: bar.top, pillsTop: pills.top,
                    pillsBottom: pills.bottom};
        }""")
        assert geo["barTop"] >= geo["bodyTop"] - 1 and geo["pillsBottom"] > geo["bodyTop"], (
            "the search bar and the media pills are not on screen on the page that just "
            "landed: {!r}".format(geo))

        # Prev, the other direction, is the same hand and lands the same way.
        page.evaluate("() => { document.querySelector('.glm-body').scrollTop = 300; }")
        _settle(page)
        page.click('.glm-pager button:has-text("Prev")')
        _phone_on_page(page, 1)
        _settle(page)
        assert _body_top(page) == 0, (
            "Prev kept the offset -- the landing is the owner's page change, either way "
            "he asked for it")
    finally:
        ctx.close()


def test_an_open_sheet_holds_the_library_still_behind_it(
        paged_library_server, render_browser, monkeypatch):
    """THE 2026-09-06 AUDIT'S THIRD FINDING, and the one the measurement does not agree
    with -- recorded here rather than quietly dressed up, because a guard that claims a bite
    it does not have is worse than no guard.

    THE REPORT: a wheel or flick over an open Sort / Advanced Search / Actions sheet
    scrolled the library GRID behind the dim, because the 2026-09-05 pass latched the pushed
    SCREENS (`.glm-body:has(.glm-screen)` + `overscroll-behavior: contain`) and left the
    sheets one layer shallower.

    WHAT THIS BROWSER DOES, probed before the fix was written and again after: the library
    does not move. Wheel burst and real CDP touch drag, over the scrim and over the slab, on
    a 120-row library with 9057px of range, with the new rules in place and with them
    overridden back off -- 200px in, 200px out, every time. The reason is in the same probe:
    every sheet surface is position:fixed with no containing-block ancestor
    (`sheet.offsetParent === null`), so it scroll-chains to the document and never to
    .glm-body, DOM descendant or not. So the leak is not reproducible from here, and this
    test does not pretend otherwise -- there is no revert phase, because nothing flips.

    WHAT IT DOES PIN, all of it real and all of it new: the sheet does not move the reader
    on its way up, the tab's scroller is genuinely latched while the sheet is up (the
    `:has(.glm-sheet)` rule -- without it that read is "auto"), the sheet contains its own
    overscroll, and the latch comes off with the sheet leaving the library exactly where it
    was. gallery-mobile.css's own block states the same thing in full.

    Measured on the paged fixture because the module's six rows do not fill a 390x844 phone,
    and a containment test on a surface with nothing to scroll proves nothing.
    """
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)

    ctx = render_browser.new_context(
        viewport={"width": PHONE["width"], "height": PHONE["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    try:
        page = ctx.new_page()
        _login(page)
        _visit(page, "/")
        page.wait_for_selector(".glm-grid .glm-tile")
        _dismiss_any_achievement_toast(page)
        _settle(page)

        assert page.evaluate(_BODY_SCROLL_JS)["range"] > 400, (
            "the library does not scroll at 390x844 here -- nothing could leak")
        page.evaluate("() => { document.querySelector('.glm-body').scrollTop = 200; }")
        _settle(page)
        held = _body_top(page)
        assert held == 200

        # Advanced Search rather than Sort, and for a reason worth stating: the Sort pill
        # lives in .glm-bar2, which has scrolled away by 200px, so driving it would make
        # Playwright scroll it into view and move the very number this test is watching.
        # "Advanced" sits in .glm-bar, which is position:sticky and always on screen. All
        # three sheets are the same shared .glm-sheet chrome (MobileSheet.jsx) mounted in
        # the same place (inside .glm-tab-gallery), so the containment measured on one is
        # the containment all three have.
        page.click(".glm-search-adv")
        page.wait_for_selector(".glm-sheet")
        _settle(page)
        # The sheet must not have moved the reader on its way up, either.
        assert _body_top(page) == held, "opening the sheet moved the library by itself"

        # A burst over the dim, where the grid is showing through...
        _wheel_over(page, 195, 200)
        assert _body_top(page) == held, (
            "a flick over the scrim scrolled the library behind it")
        # ...and one over the sheet's own body, which is where a thumb actually lands.
        sheet_y = page.evaluate(
            "() => { const r = document.querySelector('.glm-sheet').getBoundingClientRect();"
            " return Math.round(r.top + Math.min(60, r.height / 2)); }")
        _wheel_over(page, 195, sheet_y)
        assert _body_top(page) == held, (
            "a flick over the sheet chained out into the library behind it")
        assert page.locator(".glm-sheet").count() == 1, "the sheet closed under the wheel"

        # THE LOCK IS REAL, and this is what CAN be proven from here: while the sheet is up
        # the tab's scroller is latched, and the moment it closes the library is both
        # scrollable again AND exactly where it was left. Without the `:has(.glm-sheet)`
        # rule the first read below is "auto" and the assertion fails.
        assert page.evaluate(
            "() => getComputedStyle(document.querySelector('.glm-body')).overflowY"
        ) == "hidden", "the tab's scroller is not latched while a sheet is up"
        assert page.evaluate(
            "() => getComputedStyle(document.querySelector('.glm-sheet')).overscrollBehaviorY"
        ) == "contain", "the sheet does not contain its own overscroll"
        page.keyboard.press("Escape")            # no-op; the scrim is the real dismiss
        page.click(".glm-scrim", position={"x": 195, "y": 60}, force=True)
        page.wait_for_selector(".glm-sheet", state="detached")
        _settle(page)
        assert page.evaluate(
            "() => getComputedStyle(document.querySelector('.glm-body')).overflowY"
        ) == "auto", "the latch outlived the sheet -- the library can no longer be scrolled"
        assert _body_top(page) == held, (
            "the library did not come back to where the reader left it: {:.0f} vs {:.0f}"
            .format(_body_top(page), held))
    finally:
        ctx.close()


def test_each_tab_keeps_its_own_scroll(
        paged_library_server, render_browser, monkeypatch):
    """THE 2026-09-06 AUDIT'S FOURTH FINDING: all three tabs share ONE scroller (.glm-body),
    so a deep read of the library opened the Create tab a thousand pixels down its own
    composer, and coming back put you somewhere neither tab had chosen.

    The shell keeps a per-tab memory now: leaving a tab records its offset, entering one
    puts it back. Driven as a person drives it -- the real bottom nav, a real round trip --
    on the paged fixture, because the module's six rows do not give the Gallery tab enough
    range for "deep" to mean anything (with 120 it has 8682px of it).

    The BLEED half is measured on the pair the report named, Gallery -> Create. The
    KEEPS-ITS-OWN half is measured on Gallery <-> Control instead, and that is a fixture
    fact rather than a scope call: measured at 390x844, the composer runs 30px past the
    frame and Control 984, so Create has no offset of its own to hold and Control does. The
    memory itself is per-tab and keyed on nothing but the tab name.
    """
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)

    ctx = render_browser.new_context(
        viewport={"width": PHONE["width"], "height": PHONE["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    try:
        page = ctx.new_page()
        _login(page)
        _visit(page, "/")
        page.wait_for_selector(".glm-grid .glm-tile")
        _dismiss_any_achievement_toast(page)
        _settle(page)

        assert page.evaluate(_BODY_SCROLL_JS)["range"] > 500, (
            "the library does not run deep enough at 390x844 for this to mean anything")
        page.evaluate("() => { document.querySelector('.glm-body').scrollTop = 500; }")
        _settle(page)
        assert _body_top(page) == 500

        # Over to Create -- the exact bleed the report named: it opens at ITS top, not
        # 500px down someone else's tab.
        page.click('.glm-navitem:has-text("Create")')
        page.wait_for_selector(".cm-pad", timeout=10_000)
        _settle(page)
        assert _body_top(page) == 0, (
            "the Create tab opened {:.0f}px down -- the Gallery's depth bled into it"
            .format(_body_top(page)))

        # Control is the tab deep enough to hold a place of its own (see the docstring).
        page.click('.glm-navitem:has-text("Control")')
        page.wait_for_selector(".ctm-sections .cm-segbtn.on", timeout=10_000)
        # the panel as painted: the job console has read the schedule. Set before that, the offset
        # is moved by the browser's scroll anchoring when the console's rows arrive above it.
        page.wait_for_selector(".ctm-joblist .ctm-jobrow", timeout=10_000)
        _settle(page)
        arrived = page.evaluate(_BODY_SCROLL_JS)
        assert arrived["top"] == 0, (
            "the Control tab opened {:.0f}px down".format(arrived["top"]))
        assert arrived["range"] > 300, (
            "the Control panel has only {:.0f}px of range here, so 'Control keeps its own "
            "place' cannot be measured".format(arrived["range"]))
        page.evaluate("() => { document.querySelector('.glm-body').scrollTop = 300; }")
        _settle(page)
        assert _body_top(page) == 300

        # Back to the library: deep stays deep.
        page.click('.glm-navitem:has-text("Gallery")')
        page.wait_for_selector(".glm-grid .glm-tile")
        _settle(page)
        assert _body_top(page) == 500, (
            "the library came back at {:.0f} instead of the 500 it was left at"
            .format(_body_top(page)))

        # ...and Control kept its own, separately.
        page.click('.glm-navitem:has-text("Control")')
        page.wait_for_selector(".ctm-sections .cm-segbtn.on")
        _settle(page)
        assert _body_top(page) == 300, (
            "Control came back at {:.0f} instead of the 300 it was left at"
            .format(_body_top(page)))

        # A PUSHED SCREEN PARKS THIS SCROLLER, and the memory stands down while it does --
        # MobileScreen.jsx has held .glm-body at 0 since the 2026-09-05 contest fix, so a
        # tab switch under an open screen must not record that 0 as the tab's place.
        page.click('.glm-navitem:has-text("Gallery")')
        page.wait_for_selector(".glm-grid .glm-tile")
        _settle(page)
        # 500 down, the Gallery's header has slid away (look pick B, 2026-11-19), and the Menu's
        # door with it: a short pull back up brings it back, as a thumb would. That pull is the
        # library's place from here on.
        page.evaluate("() => { const b = document.querySelector('.glm-body'); b.scrollTop = b.scrollTop - 40; }")
        page.wait_for_selector(".glm-hero:not(.away)")
        _settle(page)
        place = _body_top(page)
        assert place == 460, place
        page.click('button[title="More"]')
        page.click('.glm-menu-item:has-text("My Art")')
        page.wait_for_selector(".glm-screen")
        _settle(page)
        assert _body_top(page) == 0, "the screen did not park the scroller"
        page.click('.glm-navitem:has-text("Create")')
        _settle(page)
        page.click('.glm-navitem:has-text("Gallery")')
        _settle(page)
        page.click(".glm-screen-back")
        page.wait_for_selector(".glm-screen", state="detached")
        _settle(page)
        assert _body_top(page) == place, (
            "a tab round trip UNDER an open screen overwrote the library's place with the "
            "parked 0: it came back at {:.0f}".format(_body_top(page)))
    finally:
        ctx.close()


# ---------------------------------------------------------------------------
# A branding file DROPPED into a slot folder, all the way to the browser
# ---------------------------------------------------------------------------
# dev/tests/test_branding.py already covers the sweep as a FUNCTION (adopt, delete the raw
# file, register the asset, fire the feat) against Flask's test client. Nothing covered
# the trip the owner actually takes: put a picture in the folder, reload the page, and
# see the app wearing it. That is three mechanisms in a row, and a unit test can see none
# of them -- the boot fetch that runs the sweep at all (notify/index.jsx's installNotify
# -> ach.check() -> GET /api/achievements?mark=1), the serve route that translates the
# friendly /branding/<role>/... URL back to the coded on-disk rel, and the celebration.
# The feat the custom-file flag arms, found by the roster flag it carries (never an id
# literal: pack v5 moved the hidden-feat ids out of public source). None without the donor.
from tests.conftest import donor_feat as _donor_feat
from moonglade import telemetry as telemetry_mod
from moonglade import branding as branding_mod
from moonglade import web_accounts as web_accounts_mod
from moonglade import account_api as account_api_mod
_UNDER_THE_HOOD = _donor_feat(unlocks="branding_tab")
_DROP_RGB = (200, 40, 90)              # a colour nothing else in this harness paints, so a
#                                        served pixel PROVES it came from this exact drop
_DROP_SIZE = (1200, 300)               # banner_main's own 4:1, so the flat's crop is the
#                                        whole picture and the colour check stays meaningful


def _png_of(size, rgb):
    import io
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", size, rgb).save(buf, format="PNG")
    return buf.getvalue()


def _decode(raw):
    import io
    from PIL import Image
    im = Image.open(io.BytesIO(raw))
    im.load()
    return im


def test_a_branding_drop_is_adopted_and_the_browser_wears_it(
        logged_in_page, render_server, tmp_path):
    """Drop a PNG into a slot folder; reload; the app is wearing it.

    Order-independent by construction, and that is worth spelling out because this test
    writes to two trees, one of which OUTLIVES it:

      * the branding tree is `tmp_path/branding` -- conftest's autouse `_isolated_branding`
        re-points branding_root() there for the duration of THIS test, so the folder the
        drop lands in (and the adopted asset, the manifest and the rendered flat that
        follow it) evaporates with the test. Asserted below rather than assumed: a test
        that drops files into a real folder must prove first that the folder is the
        throwaway one.
      * the feat's earn-state lives in the module server's out_dir, which every later test
        in this file shares. So this one snapshots the two files it disturbs -- the
        telemetry flags and the achievement state -- and restores them in a `finally`,
        whether it passes or not.

    FOUR preconditions have to be undone for the celebration to be a real earn rather
    than a re-run of an already-recognized one, and each is a fixture decision made for an
    unrelated reason:
      1. render_server pre-seeds the `branding_custom_file` flag, to unlock the Branding
         tab for the Control Panel test -- cleared here, so the sweep is what sets it;
      2. it pre-marks every earned achievement `seen`, to stop boot toasts -- this feat is
         un-seen here, so its own toast is allowed to fire;
      3. it also stamps every earned achievement into `earned_at`, and since #37 (pin-once,
         2026-08-29) anything in `earned_at` STAYS earned whatever its live metric says.
         Clearing the flag alone therefore un-earns nothing, so the feat is un-PINNED here
         too. Without that, the login landing page's own boot fetch (logged_in_page ->
         _login -> "/" -> installNotify -> ach.check) finds it earned-and-unseen, celebrates
         it and marks it seen BEFORE the drop is even written, and the post-drop reload the
         test captures reports `newly: []`. Caught 2026-09-10 by tracing every
         /api/achievements response across login and reload: two ?mark=1 fetches, the
         FIRST carrying the feat. It went unnoticed because whether the fixture pinned it
         used to depend on the machine -- see 4 -- and CI, which has no donor, skips the
         assertion. Still required now that the fixture is hermetic: donor present, the
         roster is full and every earned id (this feat included, since the fixture arms its
         flag itself) IS pinned, so the un-pin below is what makes the earn a first earn.
      4. `first_sync_complete()` withholds `newly` (and leaves `seen` alone) until a first
         library sync has finished. Its backfill keys on a non-empty `seen`/`earned_at`,
         which the fixture computes at module setup from the roster its container yields.
         That container used to be the checkout's own moonglade.dat -- module-scoped
         fixtures are set up before conftest's per-test container is pinned -- so the
         backfill depended on a file nobody in this module wrote: none there (CI) and the
         roster is empty, nothing seen or pinned and the gate reads "still syncing"; a real
         pack there (a dev box) and the roster is full, everything earned is pinned. The
         fixture now seeds its own container from the donor (2026-09-10), so the only
         remaining fork is donor-vs-no-donor, which is the fork this file gates on
         deliberately. The flag is still set here explicitly so the gate depends on neither.
         An install with a fully swept catalog, which is exactly what this harness serves,
         has that flag set; it is set here for the same reason the API key above it is.

    The achievement half is donor-gated exactly like the Branding tab in
    test_control_panel_runs_real_jobs_and_manages_a_real_account: the roster is SEALED in
    the art pack, so donor-absent (public CI) there is no branding-tab feat to earn and no
    toast to wait for. The adoption half -- the part with no coverage at all -- runs either
    way.
    """
    from moonglade import gallery as _g
    from moonglade.branding import list_slot_assets
    from moonglade.achievements import load_ach_state

    slot = "banner_main"
    sdir = branding_mod._slot_dir(slot)          # asked of the app's own ROLE_CODE map, never retyped
    assert tmp_path in sdir.parents, (
        "branding_root() is {} -- not under this test's tmp_path. Refusing to write a "
        "drop into a real branding tree.".format(branding_mod.branding_root()))
    sdir.mkdir(parents=True, exist_ok=True)

    root = render_server.root
    before_ids = {a["id"] for a in list_slot_assets(root, slot)}
    flags_before = dict(load_telemetry(root)["flags"])
    ach_before = load_ach_state(root)

    try:
        # --- put the feat back to genuinely-unearned, and open the celebration gate ---
        telemetry_mod._telem_mutate(root, lambda d: d["flags"].pop("branding_custom_file", None))
        telem_flag("first_sync_done", out_dir=root)
        save_ach_state(root, dict(
            ach_before,
            seen=[i for i in (ach_before.get("seen") or []) if i != _UNDER_THE_HOOD],
            # precondition 3: `earned_at` is authoritative (pin-once), so an id left in it
            # is earned no matter what the flag above says
            earned_at={k: v for k, v in (ach_before.get("earned_at") or {}).items()
                       if k != _UNDER_THE_HOOD}))
        assert not load_telemetry(root)["flags"].get("branding_custom_file")
        assert _UNDER_THE_HOOD not in (load_ach_state(root).get("earned_at") or {}), (
            "the feat is still pinned in earned_at -- the login page would earn it first")

        page = logged_in_page(**DESKTOP)
        if _SEALED_DONOR.is_file():
            # The landing page must NOT have celebrated it already: that is the exact
            # failure precondition 3 exists to prevent, and this names it at the point it
            # happens rather than three assertions later as an empty `newly`.
            assert page.locator(".ach-m2").count() == 0, (
                "a celebration fired on the login landing page, before the drop -- the feat "
                "was already earned (pinned or flagged) when the page first booted")

        # --- the drop itself: a picture, by hand, into the slot folder ---
        drop = sdir / "my_own_banner.png"
        drop.write_bytes(_png_of(_DROP_SIZE, _DROP_RGB))
        assert drop.exists()

        # --- the reload the owner would do. The boot fetch is what runs the sweep, so
        # wait on THAT response, not on a wall-clock guess: when it lands, so has the
        # adoption -- and its body is the payload the celebration engine reads.
        with page.expect_response(
                lambda r: "/api/achievements" in r.url and r.request.method == "GET") as boot:
            _visit(page, "/")

        # 1. the raw drop is consumed, not left sitting beside the adopted copy
        assert not drop.exists(), (
            "the dropped file is still in the slot folder -- the sweep never adopted it")

        # 2. the slot now holds exactly one NEW asset, and the app really serves it
        after = [a for a in list_slot_assets(root, slot) if a["id"] not in before_ids]
        assert len(after) == 1, "expected one newly adopted asset, got {}".format(after)
        asset = after[0]
        assert asset["png"] == "/branding/%s/%s.png" % (slot, asset["id"])

        # Fetched through the BROWSER's own context (its session cookie, its base_url), so
        # this is the URL the page itself asks for -- coded-rel translation included.
        got = page.request.get(asset["png"])
        assert got.status == 200, "{} served {}".format(asset["png"], got.status)
        im = _decode(got.body())
        assert im.format == "PNG"
        assert im.size == _DROP_SIZE, (
            "the served asset is {}, not the dropped picture's own {}".format(
                im.size, _DROP_SIZE))
        assert im.convert("RGB").getpixel((600, 150)) == _DROP_RGB, (
            "the slot serves SOMETHING, but not the file that was dropped")

        # 3. ...and the flat the header actually paints was re-rendered from it, which is
        # the difference between "stored" and "worn" (add_slot_asset -> _write_banner_flat).
        flat = page.request.get("/branding/banner.png")
        assert flat.status == 200, "/branding/banner.png served {}".format(flat.status)
        flat_im = _decode(flat.body()).convert("RGB")
        assert flat_im.size == (1920, 480), "banner_main's flat is {}".format(flat_im.size)
        assert flat_im.getpixel((960, 240)) == _DROP_RGB, (
            "the header's flat did not re-render from the adopted drop")

        # 4. the sweep really fired the feat, and it really paid out ON SCREEN.
        # Donor-gated: no sealed roster, no achievement to earn and nothing to celebrate.
        assert load_telemetry(root)["flags"].get("branding_custom_file"), (
            "the adoption did not fire branding_custom_file")
        if _SEALED_DONOR.is_file():
            payload = boot.value.json()
            assert _UNDER_THE_HOOD in (payload.get("newly") or []), (
                "the boot fetch did not report the feat as newly earned: newly={!r}"
                .format(payload.get("newly")))
            feat = next((a for a in payload.get("achievements") or []
                         if a.get("id") == _UNDER_THE_HOOD), {})
            if feat.get("moment"):
                # A roster that gives the feat its own moment (pack v5) plays that FIRST and
                # alone; the standard toast follows it. Escape ends it -- the moment's own
                # tests (below) play it out; this one is about the drop.
                page.wait_for_selector('[data-moment="%s"]' % feat["moment"], state="attached")
                page.wait_for_function(_MOMENT_UP_JS, timeout=30_000)
                assert page.locator(".ach-m2").count() == 0, "the toast came WITH the moment"
                page.keyboard.press("Escape")
                page.wait_for_selector("[data-moment]", state="detached", timeout=3_000)
            page.wait_for_selector(".ach-m2")
            shown = page.locator(".ach-m2").first.inner_text()
            assert "Under the Hood" in shown, (
                "a celebration fired, but not the one the drop earns: {!r}".format(shown))
            # Leave the screen clear for whatever runs next -- see the helper's docstring.
            _dismiss_any_achievement_toast(page)
            assert page.locator(".ach-m2").count() == 0
    finally:
        # The module's shared out_dir goes back byte-for-byte, pass or fail: the flags this
        # test cleared and set, and the `seen`/`earned_at` the ?mark=1 above rewrote.
        telemetry_mod._telem_mutate(root, lambda d: d.__setitem__("flags", dict(flags_before)))
        save_ach_state(root, ach_before)


# ---------------------------------------------------------------------------
# The dismiss helper vs a QUEUE of celebrations (2026-09-07, second pass)
# ---------------------------------------------------------------------------
# _dismiss_any_achievement_toast's whole reason to exist is the parade: two achievements
# earned in one pass are two moments, and the helper must leave the screen clear, not
# hand the next click to the successor overlay. Its first rewrite was written against a
# model of ach.js that ach.js does not implement -- `_play()`'s done() removes the clicked
# moment and calls `_next()` in the SAME task, so `.ach-m2` never matches zero elements
# between them -- and so it timed out on exactly the case it was meant to fix. Nothing
# pinned that, because every existing call site happens to be single-moment.
#
# The queue is driven through the REAL engine (installNotify -> ach.check() -> GET
# /api/achievements?mark=1 -> toastNew -> celebrate x2 -> _q/_next), with only the boot
# payload faked -- the achievements themselves are irrelevant to what is under test and
# a real two-at-once earn would have to mutate the module server's shared out_dir. The
# unmarked /api/achievements calls the rest of the app makes are passed straight through.
#
# Two ORDINARY tiers deliberately: `_fanfare` (legendary/feat only) seats a mascot off a
# canvas alpha sample and rains 84 confetti nodes, none of which the queue handoff cares
# about.
_QUEUED_ACH = [
    {"id": "harness-queued-one", "name": "First In The Queue", "tier": "epic",
     "desc": "the moment that gets clicked first", "points": 10, "icon": "\U0001F3C6"},
    {"id": "harness-queued-two", "name": "Second In The Queue", "tier": "rare",
     "desc": "the moment appended in the same task the first one leaves in",
     "points": 5, "icon": "\U0001F3C5"},
]

# Records every .ach-m2 the engine appends, by its name line, so the test can prove the
# SECOND moment really presented rather than inferring it from an empty screen.
_WATCH_MOMENTS_JS = """
window.__achSeen = [];
document.addEventListener('DOMContentLoaded', () => {
  new MutationObserver((recs) => {
    recs.forEach((r) => Array.prototype.forEach.call(r.addedNodes, (n) => {
      if (n.nodeType === 1 && n.classList && n.classList.contains('ach-m2')) {
        const el = n.querySelector('.n');
        window.__achSeen.push(el ? el.textContent : '');
      }
    }));
  }).observe(document.body, { childList: true });
});
"""


def test_the_dismiss_helper_clears_a_queue_of_celebrations(logged_in_page):
    """Two achievements earned at once, both dismissed through the helper, no timeout.

    This is the shape the helper's own docstring promises to handle and the shape its
    2026-09-07 first rewrite could not: ach.js swaps the successor in on the same tick the
    clicked moment leaves on, so a helper that waits for `.ach-m2` to detach waits for a
    state the engine never enters.
    """
    page = logged_in_page(**DESKTOP)
    page.add_init_script(_WATCH_MOMENTS_JS)

    payload = {"achievements": list(_QUEUED_ACH), "skins": [], "skin": "moonglade",
               "newly": [a["id"] for a in _QUEUED_ACH]}

    def _boot(route):
        # ONLY the mark-and-toast boot fetch is faked; the Folio's and the Panel's own
        # unmarked reads go to the real server untouched.
        if "mark=1" in route.request.url:
            route.fulfill(status=200, content_type="application/json",
                          body=json.dumps(payload))
        else:
            route.continue_()

    _is_ach = lambda url: "/api/achievements" in url   # noqa: E731 -- unroute needs the identity
    page.route(_is_ach, _boot)
    try:
        _visit(page, "/")
        page.wait_for_selector(".ach-m2")
        assert page.locator(".ach-m2").count() == 1, (
            "the engine put {} moments on screen at once -- this test is meant to drive "
            "the QUEUE (_q/_next), not the flood parade".format(
                page.locator(".ach-m2").count()))
        assert _QUEUED_ACH[0]["name"] in page.locator(".ach-m2").first.inner_text()

        try:
            _dismiss_any_achievement_toast(page)
        except _PlaywrightTimeout as exc:
            pytest.fail(
                "the dismiss helper timed out on a two-deep celebration queue -- ach.js "
                "removes the clicked moment and appends its successor in one task, so "
                "`.ach-m2` is never absent between them: {}".format(exc))

        assert page.locator(".ach-m2").count() == 0, (
            "the helper returned with a celebration still on screen")
        seen = page.evaluate("() => window.__achSeen")
        assert seen == [a["name"] for a in _QUEUED_ACH], (
            "the queue did not present both moments in turn -- saw {!r}".format(seen))
    finally:
        page.unroute(_is_ach, _boot)


# ---------------------------------------------------------------------------
# The Bridge §1 -- the Control Panel's Mirror tile, at rest
# ---------------------------------------------------------------------------
# ROADMAP-internal.md kept one Bridge follow-on open: "a render-harness guard". The tile
# (ControlPanelOverlay.jsx's MirrorTile, control-panel.css's "The Bridge §1" block) is a
# credential gate, so the two things worth guarding are what it SAYS at rest and what it
# REFUSES to do. Its colour ladder -- emerald >7 days / peach <=7 / ruby <=0 / grey off --
# lives entirely in CSS class rules, which is exactly the shape of thing a substring test
# can confirm exists while the rendered ring paints something else.
#
# Nothing in this test may reach pixai.art. It cannot by construction: the resting state
# is `connected: false` (no mirror_session.json under the harness's own config path), and
# MirrorTile.toggle() short-circuits BEFORE any fetch when the switch is asked to arm with
# no session. That is asserted, not assumed, and a route abort backs it up.

# Read the ring's rendered stroke against the two tokens the ladder names, resolved by the
# browser from real probe elements -- comparing a computed rgb() to a raw token string
# would be the substring test this file exists to replace.
_READ_MIRROR_RING_JS = """() => {
  const probe = (tok) => {
    const d = document.createElement('div');
    d.style.color = 'var(' + tok + ')';
    document.body.appendChild(d);
    const c = getComputedStyle(d).color;
    d.remove();
    return c;
  };
  const ring = document.querySelector('.mgbr-ring');
  const fg = ring.querySelector('.mgbr-ring-fg');
  return {
    ringClass: ring.className,
    stroke: getComputedStyle(fg).stroke,
    grey: probe('--overlay0'),
    emerald: probe('--emerald'),
    dasharray: fg.getAttribute('stroke-dasharray'),
    dashoffset: fg.getAttribute('stroke-dashoffset'),
  };
}"""


def test_the_bridges_mirror_tile_rests_off_and_refuses_to_arm_itself(logged_in_page):
    """The Bridge §1's gate, rendered: grey ring, empty ring, pill off, and a toggle that
    goes nowhere.

    Four assertions, in the order the owner meets the tile:
      1. it is there and it is NOT armed -- .mgbr-tile without .armed;
      2. the JWT ring is in its OFF state, measured rather than read off a class name: the
         rendered stroke is the ladder's grey (--overlay0) and not its emerald, and the arc
         is drawn at zero length (dashoffset == the full circumference), which is what "no
         session, no days" looks like;
      3. the pill toggle exists, is off, and says so to a screen reader (aria-pressed);
      4. pressing it ARMS NOTHING. MirrorTile.toggle() refuses a want-on with no connected
         session before it fetches anything, so the tile stays off, the refusal appears in
         its own message line, and no /api/mirror write -- and no request to any host but
         this harness's own server -- ever leaves the page.

    The Connect from PixAI bookmark is deliberately never clicked: it belongs on a real
    pixai.art tab. Reading the tile's resting state is the guard the roadmap asked for;
    arming it is not.
    """
    from urllib.parse import urlparse

    page = logged_in_page(**DESKTOP)
    # Belt and braces under the assertion below: even a regression that tried could not
    # actually reach the site from this page.
    page.route("**/*pixai.art/**", lambda route: route.abort())
    seen = []
    page.on("request", lambda r: seen.append((r.method, r.url)))

    _visit(page, "/")
    page.wait_for_selector("header")
    _open_panel(page)
    page.wait_for_selector(".mgcp-bridge .mgbr-tile")
    # The pill is disabled until /api/mirror/status answers, so this is also the wait for
    # the tile to be driven by the SERVER's real state rather than its null-state placeholder.
    page.wait_for_selector(".mgbr-pill:not([disabled])")
    _settle(page)

    # 1. present, and off
    tile = page.locator(".mgcp-bridge .mgbr-tile")
    assert tile.count() == 1
    assert "armed" not in (tile.get_attribute("class") or ""), (
        "the Mirror tile is armed on a harness server that has no session at all")
    assert "Off · tier hidden" in page.locator(".mgbr-status").inner_text()
    assert "Not connected" in page.locator(".mgbr-session-sub").inner_text()

    # 2. the ring's OFF rung of the ladder, as rendered
    ring = page.evaluate(_READ_MIRROR_RING_JS)
    assert "off" in ring["ringClass"].split(), (
        "the ring is on the {!r} rung with no session".format(ring["ringClass"]))
    assert ring["stroke"] == ring["grey"], (
        "the OFF ring paints {} -- the ladder's grey (--overlay0) is {}".format(
            ring["stroke"], ring["grey"]))
    assert ring["stroke"] != ring["emerald"], "the OFF ring paints the ARMED colour"
    assert ring["dashoffset"] == ring["dasharray"], (
        "the OFF ring draws an arc ({} of {}) -- with no session there are no days to show"
        .format(ring["dashoffset"], ring["dasharray"]))
    assert page.locator(".mgbr-days").inner_text().strip() == "0"

    # --- phase 2: prove that ladder is LIVE css, not a rule nothing reaches. Flip the rung
    # in the page only (never a committed change) and the same stroke must move to emerald.
    page.evaluate("() => { const r = document.querySelector('.mgbr-ring');"
                  " r.classList.remove('off'); r.classList.add('healthy'); }")
    _settle(page)
    armed_ring = page.evaluate(_READ_MIRROR_RING_JS)
    assert armed_ring["stroke"] == armed_ring["emerald"], (
        "the healthy rung does not repaint the ring ({}) -- the OFF assertion above is "
        "vacuous".format(armed_ring["stroke"]))
    page.evaluate("() => { const r = document.querySelector('.mgbr-ring');"
                  " r.classList.remove('healthy'); r.classList.add('off'); }")

    # 3. the pill, off
    pill = page.locator(".mgbr-pill")
    assert pill.count() == 1
    assert "on" not in (pill.get_attribute("class") or "").split()
    assert pill.get_attribute("aria-pressed") == "false"

    # 4. pressing it arms nothing and calls nothing
    before = len(seen)
    pill.click()
    page.wait_for_selector(".mgbr-msg")
    assert "Connect a session first" in page.locator(".mgbr-msg").inner_text(), (
        "the toggle did something other than refuse: {!r}".format(
            page.locator(".mgbr-msg").inner_text()))
    _settle(page)
    assert "armed" not in (tile.get_attribute("class") or ""), "the tile armed itself"
    assert "on" not in (pill.get_attribute("class") or "").split(), "the pill flipped on"
    assert page.evaluate(_READ_MIRROR_RING_JS)["stroke"] == ring["grey"]

    # Only the Mirror's own requests can come from the toggle. The page keeps its own
    # start-up traffic going in the background (the inbox count poll, the header door art,
    # an account-prefs save), and under CPU load some of it lands after the click; counting
    # that as the toggle's made this assertion race the page instead of testing the tile.
    after = [(m, u) for (m, u) in seen[before:] if "/api/mirror" in u]
    assert not after, "pressing the toggle fired {} Mirror request(s): {}".format(
        len(after), after)
    # And over the WHOLE test: the tile read its status and wrote nothing, and nothing at
    # all went anywhere but this harness's own ephemeral port.
    host = urlparse(page.url).hostname
    foreign = [u for (m, u) in seen
               if urlparse(u).hostname not in (None, "", host)]
    assert not foreign, "requests left the harness server: {}".format(foreign)
    writes = [(m, u) for (m, u) in seen if "/api/mirror/" in u and m != "GET"]
    assert not writes, "a mirror WRITE left the page: {}".format(writes)
    assert any(m == "GET" and "/api/mirror/status" in u for (m, u) in seen), (
        "the tile never read /api/mirror/status -- it is rendering a placeholder, so every "
        "assertion above is about nothing")


def _mirror_ring_with_status(logged_in_page, status):
    """Open the Panel with /api/mirror/status answered by `status` (route-fulfilled in the
    page; the server's real status is never consulted) and read the rendered ring back."""
    page = logged_in_page(**DESKTOP)
    page.route("**/*pixai.art/**", lambda route: route.abort())
    page.route("**/api/mirror/status", lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps(status)))
    _visit(page, "/")
    page.wait_for_selector("header")
    _open_panel(page)
    page.wait_for_selector(".mgcp-bridge .mgbr-tile.armed")
    _settle(page)
    ring = page.evaluate(_READ_MIRROR_RING_JS)
    ring["peach"] = page.evaluate("""() => { const d = document.createElement('div');
        d.style.color = 'var(--peach)'; document.body.appendChild(d);
        const c = getComputedStyle(d).color; d.remove(); return c; }""")
    ring["sub"] = page.locator(".mgbr-session-sub").inner_text()
    return ring


def test_the_mirror_ring_reads_a_fresh_seven_day_token_as_full_and_healthy(logged_in_page):
    """#71, rendered. A token renewed a moment ago has 6.9 of its 7 days left: the ring is
    nearly full and emerald. Before #71 the same token drew 6/40 of the ring, in peach,
    "Expires soon", for its whole healthy life (PROBE 2026-10-02, task 1)."""
    ring = _mirror_ring_with_status(logged_in_page, {
        "enabled": True, "connected": True, "days_left": 6,
        "left_s": int(6.9 * 86400), "span_s": 7 * 86400,
        "renewal": {"state": "ok", "reason": "", "last_ok_at": None, "next_try_at": None}})
    assert "healthy" in ring["ringClass"].split(), ring["ringClass"]
    assert ring["stroke"] == ring["emerald"]
    full, offset = float(ring["dasharray"]), float(ring["dashoffset"])
    assert offset < full * 0.05, (
        "a fresh token must draw a nearly full ring ({} of {} left undrawn)".format(offset, full))
    assert "renews itself" in ring["sub"]


@pytest.mark.parametrize("status, says", [
    ({"connected": False, "days_left": None, "left_s": None}, "Not connected"),
    ({"connected": True, "days_left": 6, "left_s": 6 * 86400 + 600},
     "Connected — 6 days left. Turn the switch on"),
    ({"connected": True, "days_left": -1, "left_s": -600}, "Session expired"),
], ids=["no-sign-in", "connected", "expired"])
def test_the_mirror_tile_says_what_is_missing_while_it_is_off(logged_in_page, status, says):
    """The owner's NAS, 2026-12-25: signed in with 6 days left and the switch off, the tile
    said "Not connected"."""
    page = logged_in_page(**DESKTOP)
    page.route("**/*pixai.art/**", lambda route: route.abort())
    page.route("**/api/mirror/status", lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps(dict(
            {"enabled": False, "span_s": 7 * 86400, "renewal": {"state": "off"}}, **status))))
    _visit(page, "/")
    page.wait_for_selector("header")
    _open_panel(page)
    page.wait_for_selector(".mgbr-pill:not([disabled])")
    assert says in page.locator(".mgbr-session-sub").inner_text()
    assert "off" in page.locator(".mgbr-ring").get_attribute("class").split()


def test_a_device_on_the_home_network_can_press_the_mirror_switch(logged_in_page):
    """Not the server's own machine (panel_is_local False), but at home: the press is sent,
    with the session's token, and the tile shows what the server then says."""
    page = logged_in_page(**DESKTOP)
    page.route("**/*pixai.art/**", lambda route: route.abort())
    state, sent = {"enabled": False}, []

    def summary(route):
        doc = route.fetch().json()
        doc.update(panel_is_local=False, home_network=True)
        route.fulfill(status=200, content_type="application/json", body=json.dumps(doc))

    def enable(route):
        sent.append(route.request.post_data_json)
        state["enabled"] = sent[-1]["enabled"]
        route.fulfill(status=200, content_type="application/json", body=json.dumps(state))

    page.route("**/api/panel/summary*", summary)
    page.route("**/api/mirror/enable", enable)
    page.route("**/api/mirror/status", lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps(dict(
            state, connected=True, days_left=6, left_s=6 * 86400 + 600, span_s=7 * 86400,
            renewal={"state": "ok"}))))
    _visit(page, "/")
    page.wait_for_selector("header")
    _open_panel(page)
    page.wait_for_selector(".mgbr-pill:not([disabled])")
    page.locator(".mgbr-pill").click()
    page.wait_for_selector(".mgbr-tile.armed")
    assert len(sent) == 1 and sent[0]["enabled"] is True and sent[0]["csrf"]


def test_the_mirror_ring_turns_peach_only_when_a_renewal_failed(logged_in_page):
    """The peach rung moved from "7 days or fewer" to "a renewal failed or cannot run": the
    same days, with the renewal reported failed, paint peach and say so."""
    ring = _mirror_ring_with_status(logged_in_page, {
        "enabled": True, "connected": True, "days_left": 2,
        "left_s": 2 * 86400 + 600, "span_s": 7 * 86400,
        "renewal": {"state": "failed", "reason": "network", "last_ok_at": None,
                    "next_try_at": 1}})
    assert "low" in ring["ringClass"].split(), ring["ringClass"]
    assert ring["stroke"] == ring["peach"] and ring["stroke"] != ring["emerald"]
    assert "Couldn't renew" in ring["sub"] and "2 days left" in ring["sub"]


# --- The pickers page past 24 (owner, 2026-09-07, twice: "still do not scroll past a set
# selection of models and lora in all tabs and sorts", desktop and phone). Two fixes were
# claimed from code reads before this test existed; this is the browser proof, on both shells,
# with the market faked so PixAI is never called. -----------------------------------------
def _fake_market_pages(monkeypatch, per_page=24, pages=3, overlap=0):
    """Three pages of LoRA rows the way /api/model-search hands them to the picker.

    `overlap` = how many of a page's first rows REPEAT the previous page's last rows (same
    model_id, same title), the way PixAI's ranking feeds actually page (measured live 2026-09-07:
    288 trending rows, 281 distinct). A keyword search answers with five "Hands LoRA" hits."""
    def _row(n, i):
        return {"model_id": "fake-%d-%d" % (n, i), "title": "Fake LoRA %d.%02d" % (n, i),
                "preview_url": "", "liked_count": i, "lora_base_model_type": "",
                "description": "", "official": False, "should_blur": False}

    def page(n):
        rows = [_row(n, i) for i in range(per_page)]
        if overlap and n > 1:
            rows[:overlap] = [_row(n - 1, i) for i in range(per_page - overlap, per_page)]
        return {"results": rows, "has_more": n < pages, "next_cursor": ("p%d" % (n + 1)) if n < pages else ""}

    def hits(keyword):
        rows = [{"model_id": "hit-%d" % i, "title": "Hands LoRA %d" % i, "preview_url": "",
                 "liked_count": 0, "lora_base_model_type": "", "description": keyword,
                 "official": False, "should_blur": False} for i in range(1, 6)]
        return {"results": rows, "has_more": False, "next_cursor": ""}
    calls = []

    def fake_search(session, keyword="", category="", sort="", usage="MODEL", limit=24, after=None, **kw):
        calls.append(after)
        if keyword:
            return hits(keyword)
        n = int(after[1:]) if after else 1
        return page(n)
    monkeypatch.setattr(models_mod, "model_search_market_gql", fake_search)
    monkeypatch.setattr(models_mod, "model_search_rest", fake_search)
    monkeypatch.setattr(core, "_make_session", lambda *a, **k: object())
    return calls


def _scroll_pane_to_bottom(page):
    """Scroll whichever element actually scrolls the open picker: the flyout's non-head pane."""
    page.evaluate("""() => {
        const fly = document.querySelector('.mfly.open');
        const panes = [...fly.querySelectorAll(':scope > div:not(.mfly-head)')].filter(d => d.style.display !== 'none');
        const pane = panes[0];
        pane.scrollTop = pane.scrollHeight;
        const grid = pane.querySelector('.mg-grid');
        if (grid) grid.scrollTop = grid.scrollHeight;
    }""")


def _cards(page):
    return page.locator(".mfly.open .mg-card").count()


def test_desktop_lora_picker_pages_past_its_first_24(logged_in_page, monkeypatch):
    calls = _fake_market_pages(monkeypatch)
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _settle(page)
    page.click(".mgx-gen")
    page.wait_for_selector(".mgdock")
    # the LoRA row lives in the dock's settings; expand if the + LoRA control is not on screen
    if not page.locator(".mgdock-addlora").is_visible():
        page.click(".mgdock-expand")
    page.wait_for_selector(".mgdock-addlora", state="visible")
    page.click(".mgdock-addlora")
    page.wait_for_selector(".mfly.open .mg-card")
    # >= 24, not == 24: the next page is prefetched a page early, so the list may already be past
    # its first page by the time this looks
    page.wait_for_function("() => document.querySelectorAll('.mfly.open .mg-card').length >= 24")
    _scroll_pane_to_bottom(page)
    page.wait_for_function("() => document.querySelectorAll('.mfly.open .mg-card').length >= 48", timeout=8000)
    _scroll_pane_to_bottom(page)
    page.wait_for_function("() => document.querySelectorAll('.mfly.open .mg-card').length >= 72", timeout=8000)
    assert _cards(page) == 72, "three pages of 24 must all be in the list"
    assert calls[:3] == [None, "p2", "p3"], calls


def test_desktop_lora_search_replaces_the_list_with_no_leftover_cards(logged_in_page, monkeypatch):
    """The feed repeats a model across pages; a repeated model_id is a repeated React key, and the
    card behind it can never be removed again -- it stayed at the top of every later list, above
    the real results. Owner, 2026-09-07: "its always the SAME lora exactly", "Search is still
    shit". Twenty-two such leftovers sat in his tab over the 24 "Perfect Hands" hits React held.
    The list must carry each model once, and a search must leave nothing of the old list behind."""
    _fake_market_pages(monkeypatch, overlap=2)
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _settle(page)
    page.click(".mgx-gen")
    page.wait_for_selector(".mgdock")
    if not page.locator(".mgdock-addlora").is_visible():
        page.click(".mgdock-expand")
    page.wait_for_selector(".mgdock-addlora", state="visible")
    page.click(".mgdock-addlora")
    page.wait_for_selector(".mfly.open .mg-card")
    page.wait_for_function("() => document.querySelectorAll('.mfly.open .mg-card').length >= 24")
    _scroll_pane_to_bottom(page)
    # page 2 repeats page 1's last two rows: 48 rows handed over, 46 distinct models
    page.wait_for_function("() => document.querySelectorAll('.mfly.open .mg-card').length >= 46", timeout=8000)
    mids = page.evaluate("() => [...document.querySelectorAll('.mfly.open .mg-card')].map(c => c.dataset.mid)")
    assert len(mids) == len(set(mids)), "a model is in the list twice: %s" % [m for m in mids if mids.count(m) > 1]
    # now a search: the whole list must be the five hits, the first card the first hit, nothing left over
    page.locator(".mfly.open .mg-q").locator("visible=true").fill("hands")
    page.wait_for_function(
        "() => [...document.querySelectorAll('.mfly.open .mg-card')].some(c => c.textContent.includes('Hands LoRA 1'))",
        timeout=8000)
    page.wait_for_timeout(400)   # let any straggling continuation land before counting
    cards = page.evaluate("() => [...document.querySelectorAll('.mfly.open .mg-card')].map(c => c.textContent.trim().slice(0, 12))")
    assert len(cards) == 5, "leftover cards from the old list are still in the grid: %s" % cards
    assert cards[0].startswith("Hands LoRA 1"), cards
    assert not any(c.startswith("Fake LoRA") for c in cards), cards


def test_phone_lora_sheet_pages_past_its_first_24_and_confirm_closes_it(logged_in_page, monkeypatch):
    calls = _fake_market_pages(monkeypatch)
    page = logged_in_page(**PHONE)
    _visit(page, "/")
    _settle(page)
    page.click("button:has-text('Create')")
    _cm_section(page, "Model")   # the LoRA row is in the Model section (look pick B, 2026-11-19)
    page.wait_for_selector(".cm-addlora")
    page.click(".cm-addlora")
    page.wait_for_selector(".mfly.open .mg-card")
    page.wait_for_function("() => document.querySelectorAll('.mfly.open .mg-card').length >= 24")
    _scroll_pane_to_bottom(page)
    page.wait_for_function("() => document.querySelectorAll('.mfly.open .mg-card').length >= 48", timeout=8000)
    assert calls[:2] == [None, "p2"], calls
    # the way out: the sheet head's Confirm selection, visible inside the viewport, closes the sheet
    done = page.locator(".mfly.open .mfly-done")
    assert done.count() == 1, "the phone sheet head carries the Confirm selection button"
    box = done.bounding_box()
    vw, vh = PHONE["width"], PHONE["height"]
    assert box and 0 <= box["y"] and box["y"] + box["height"] <= vh and box["x"] + box["width"] <= vw, box
    assert done.inner_text().strip() == "Confirm selection"
    # a tap on a card keeps the sheet open (multi-select) and the button still reachable
    page.locator(".mfly.open .mg-card").first.click()
    assert page.locator(".mfly.open").count() == 1
    assert done.is_visible()
    done.click()
    page.wait_for_function("() => !document.querySelector('.mfly.open')", timeout=5000)


# --- The phone's LoRA sheet, on the owner's actual phone profile (2026-09-07, his 5059
# screenshot: the sheet with no head at all -- no Models/LoRAs tabs, no Confirm selection, no
# search box -- the page's hero sitting above it and the tab bar below). The 390x844 desktop-
# Chromium proof above passed while his phone showed this, so the proof was not the phone. ----
def _sheet_geometry(page):
    """Everything about where the open sheet and its head actually are, from the page's side."""
    return page.evaluate("""() => {
        const r = (el) => { if (!el) return null; const b = el.getBoundingClientRect();
            return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height)}; };
        const hit = (el) => { if (!el) return null; const b = el.getBoundingClientRect();
            const cx = b.x + b.width / 2, cy = b.y + b.height / 2;
            if (cx < 0 || cy < 0 || cx > innerWidth || cy > innerHeight) return "off-screen";
            const at = document.elementFromPoint(cx, cy);
            return at && (at === el || el.contains(at)) ? "hit" : (at ? (at.className || at.tagName).toString().slice(0, 40) : "nothing"); };
        const fly = document.querySelector('.mfly.open');
        const pane = fly && [...fly.querySelectorAll(':scope > div:not(.mfly-head)')].find(d => d.style.display !== 'none');
        const head = fly && fly.querySelector('.mfly-head');
        const done = fly && fly.querySelector('.mfly-done');
        const q = pane && pane.querySelector('.mg-q');
        const chain = []; let e = fly && fly.parentElement;
        while (e && e !== document.documentElement) { const s = getComputedStyle(e);
            if (s.transform !== 'none' || s.contain !== 'none' || s.filter !== 'none' || s.overflow !== 'visible' || s.position === 'fixed')
                chain.push({cls: (e.className || e.tagName).toString().split(' ')[0], transform: s.transform !== 'none', contain: s.contain, overflow: s.overflow, position: s.position, z: s.zIndex, rect: r(e)});
            e = e.parentElement; }
        const scrim = document.querySelector('.glm-scrim'); const hero = document.querySelector('.glm-hero');
        const chainOf = (el) => { const out = []; while (el && el !== document.body) { out.push((el.className || el.tagName).toString().split(' ')[0]); el = el.parentElement; } return out.join('<'); };
        const oy = fly ? Math.round(fly.getBoundingClientRect().y + 4) : -1;
        const overlapTopmost = oy >= 0 ? chainOf(document.elementFromPoint(215, oy)).slice(0, 120) : null;
        const body = document.querySelector('.glm-body');
        const insideScroller = !!(fly && body && body.contains(fly));
        const scrimInsideScroller = !!(scrim && body && body.contains(scrim));
        // the hero's centre: the scrim must be the topmost thing there while the sheet is open
        const hb = hero && hero.getBoundingClientRect();
        const atHero = hb ? document.elementFromPoint(hb.x + hb.width / 2, hb.y + hb.height / 2) : null;
        const scrimOverHero = !!(scrim && atHero === scrim);
        return {viewport: {w: innerWidth, h: innerHeight}, insideScroller, scrimInsideScroller, scrimOverHero, overlapProbeY: oy, overlapTopmost, scrimZ: scrim ? getComputedStyle(scrim).zIndex : null,
            heroStack: hero ? getComputedStyle(hero).position + '/' + getComputedStyle(hero).zIndex : null, sheet: r(fly), sheetOffsetParent: fly && fly.offsetParent ? (fly.offsetParent.className || 'el').toString().split(' ')[0] : null,
            head: r(head), headHit: hit(head), done: r(done), doneHit: hit(done), search: r(q), searchHit: hit(q),
            hero: r(document.querySelector('.glm-hero')), nav: r(document.querySelector('.glm-nav')), chain};
    }""")


def _open_phone_lora_sheet(page):
    page.click("button:has-text('Create')")
    _cm_section(page, "Model")   # the LoRA row is in the Model section (look pick B, 2026-11-19)
    page.wait_for_selector(".cm-addlora")
    page.click(".cm-addlora")
    page.wait_for_selector(".mfly.open .mg-card")


@pytest.mark.parametrize("profile", ["PHONE", "IPHONE_PRO_MAX"])
def test_phone_lora_sheet_head_and_search_box_are_on_screen_and_tappable(logged_in_page, monkeypatch, profile):
    """The sheet's head (Models / LoRAs / Confirm selection) and its search box must be on
    screen and the topmost thing at their own centre, on the owner's phone profile as on the
    390-wide one. His screenshot had neither: the hero sat where the head should be."""
    _fake_market_pages(monkeypatch)
    page = logged_in_page(**globals()[profile])
    _visit(page, "/")
    _settle(page)
    _open_phone_lora_sheet(page)
    g = _sheet_geometry(page)
    engine = page.context.browser.browser_type.name
    print("\nSHEET GEOMETRY", profile, "on", engine, g)
    assert g["head"] and g["headHit"] == "hit", "the sheet head is not on screen or something covers it: %r" % g
    assert g["search"] and g["searchHit"] == "hit", "the search box is not on screen or something covers it: %r" % g
    assert g["doneHit"] == "hit", "Confirm selection is not tappable: %r" % g
    assert g["sheet"]["y"] >= 0, "the sheet's top is above the screen: %r" % g["sheet"]
    # The second half of his report: hero and tab bar UNDIMMED, i.e. the scrim was confined too.
    assert g["scrimOverHero"], "the scrim is not the topmost thing over the hero while the sheet is open: %r" % g
    assert str(g["overlapTopmost"]).startswith("mfly"), "where the sheet overlaps the hero, the hero paints on top: %r" % g
    # The rule no desktop engine can prove for us, so it is pinned structurally: iPhone Safari
    # confines a fixed element inside a touch scroller to the scroller's box (his screenshot).
    # Neither the sheet nor its scrim may be a DOM descendant of the scrolling body.
    assert g["insideScroller"] is False, "the sheet lives inside the scrolling .glm-body again -- iPhone Safari clips it there"
    assert g["scrimInsideScroller"] is False, "the scrim lives inside the scrolling .glm-body again -- iPhone Safari confines it there"
    # Negative control (the module's own contract: each test proves itself). On these engines
    # every geometry number above is the same with the old code, so the structural probe is
    # the discriminating one -- prove it discriminates: put the sheet back inside the scroller
    # and the probe must say so.
    page.evaluate("() => document.querySelector('.glm-body').appendChild(document.querySelector('.cm-modelwrap'))")
    assert _sheet_geometry(page)["insideScroller"] is True, "the scroller probe cannot see a sheet that IS inside .glm-body -- it proves nothing"


# ---------------------------------------------------------------------------
# Train a LoRA, desktop (Session J, Training Handoff 2026-09-28)
# ---------------------------------------------------------------------------
# PixAI is the suite's transport fake (dev/tests/fake_pixai.py) for every one of these: the runs
# lists, the account's LoRAs and each run's detail are registered answers, /config is blocked
# by conftest (the training config falls back to its snapshot), and the base covers' CDN proxy
# is refused here, so nothing leaves the machine.
_TRAIN_T3 = "2024383379556065549"


def _fake_training(pixai, monkeypatch, quota=0):
    """A runs list with one of everything the Runs screen draws, no free trainings, no card,
    and a Basic start PixAI accepts. Returns the fake."""
    import requests as _requests

    def _no_cdn(*a, **k):
        raise core.PixAIError("the CDN is not reachable from the render harness")
    monkeypatch.setattr(_requests, "get", _no_cdn)
    monkeypatch.setattr(training_mod, "training_free_quota", lambda s: quota)
    monkeypatch.setattr(training_mod, "match_training_kaisuuken", lambda *a, **k: None)

    def task(tid, status, progress=None):
        return {"trainingTask": {
            "id": tid, "status": status, "trainingMode": "advanced", "type": "LORA",
            "parameters": {"title": "run " + tid, "mediaIds": ["1000", "1001"],
                           "category": "character", "baseModelId": _TRAIN_T3,
                           "triggerWords": "a moonlit night elf druid in the grove"},
            "extra": {"progress": progress,
                      "estimatedTotalTime": 1800000 if progress is not None else None},
            "outputs": {"message": "out of memory" if status == "failed" else ""}}}
    pixai.on("/training-task/in-progress", {"tasks": [
        {"id": "701", "status": "draft", "title": "Priestess set", "baseModelId": _TRAIN_T3,
         "mediaCount": 24, "updatedAt": "2026-09-28T02:00:00Z"},
        {"id": "702", "status": "running", "title": "Nelnamara v3", "baseModelId": _TRAIN_T3,
         "mediaCount": 38, "updatedAt": "2026-09-28T03:00:00Z"},
        {"id": "704", "status": "waiting", "title": "Moonwell style", "baseModelId": _TRAIN_T3,
         "mediaCount": 40, "updatedAt": "2026-09-28T03:30:00Z"},
        {"id": "703", "status": "failed", "title": "Old druid", "baseModelId": _TRAIN_T3,
         "mediaCount": 50, "updatedAt": "2026-09-27T01:00:00Z"}]})
    pixai.on("/training-task/completed", {"tasks": [
        {"id": "705", "title": "Tania v2", "baseModelId": _TRAIN_T3, "mediaCount": 30,
         "modelId": None, "completedAt": "2026-09-26T01:00:00Z"}]})
    pixai.on("generationModels", {"generationModels": {
        "pageInfo": {"hasPreviousPage": False, "startCursor": None}, "edges": []}})
    pixai.on("trainingTask", lambda call: task(
        call.variables["id"], "running" if call.variables["id"] == "702" else "failed",
        progress=62 if call.variables["id"] == "702" else None))
    pixai.on("createTrainingTask", {"createTrainingTask": {"id": "trn1", "refId": "m7"}})
    return pixai


def _train_page(paged_library_server, render_browser, monkeypatch):
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)
    ctx = render_browser.new_context(
        viewport={"width": DESKTOP["width"], "height": DESKTOP["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    page = ctx.new_page()
    posts = []
    page.on("request", lambda r: posts.append((r.url, r.post_data or ""))
            if r.method == "POST" and "/api/train/" in r.url else None)
    _login(page)
    _visit(page, "/")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    page.locator("button.mgx-nav", has_text="Train").first.click()
    page.wait_for_selector(".mgtr-mode")
    return ctx, page, posts


def _basic_to_review(page, n=12):
    """Chooser -> Basic -> a goal -> From history (All) -> n pictures -> step 3, named."""
    page.click(".mgtr-mode:has-text('Basic training')")
    page.click(".mgtr-goal:has-text('Character')")
    page.click(".mgtr-src:has-text('From history')")
    page.click(".mgtr-segbtn:has-text('All')")
    page.wait_for_function(
        "n => document.querySelectorAll('.mgtr-pool-tile').length >= n", arg=n)
    tiles = page.locator(".mgtr-pool-tile")
    for i in range(n):
        tiles.nth(i).click()
    page.click(".mgtr-pool-tray .mgtr-go")
    page.click("text=Continue to review")
    page.fill("#mgtr-name", "Tania v2")
    page.fill("#mgtr-trig", "a moonlit night elf druid in the grove")


def test_the_train_dataset_pool_pages_past_its_first_60(
        paged_library_server, render_browser, monkeypatch, pixai):
    """Owner, 2026-09-26, on the Tsubaki.3 boop walk: the Train a LoRA image picker "does not
    continuous scroll and is capped like old image picker bugs" -- it read ONE page of 60 from
    /api/library and never asked for another. Session J moved the pool into Basic's step 2
    ("From history"), where it pages on scroll through a sentinel observed from its own scrolling
    grid (.mgtr-pool-grid), the ModelPicker mechanism. In All on the 120-row library that is two
    pages: all 120 must arrive, each once."""
    _fake_training(pixai, monkeypatch)
    ctx, page, _ = _train_page(paged_library_server, render_browser, monkeypatch)
    try:
        page.click(".mgtr-mode:has-text('Basic training')")
        page.click(".mgtr-goal:has-text('Character')")
        page.click(".mgtr-src:has-text('From history')")
        page.click(".mgtr-segbtn:has-text('All')")
        page.wait_for_function("() => document.querySelectorAll('.mgtr-pool-tile').length >= 60")
        page.evaluate("() => { const g = document.querySelector('.mgtr-pool-grid'); "
                      "g.scrollTop = g.scrollHeight; }")
        page.wait_for_function(
            "() => document.querySelectorAll('.mgtr-pool-tile').length >= 120", timeout=8000)
        srcs = page.evaluate(
            "() => [...document.querySelectorAll('.mgtr-pool-tile img')].map(i => i.getAttribute('src'))")
        assert len(srcs) == 120 and len(set(srcs)) == 120, (
            "the pool must hold both pages, each picture once: {} tiles, {} distinct".format(
                len(srcs), len(set(srcs))))
    finally:
        ctx.close()


_TILE_SIZES = ("() => [...document.querySelectorAll('%s')].map(t => {"
               " const r = t.getBoundingClientRect(); return [r.width, r.height]; })")


def _crushed(sizes):
    """The tiles that are not squares of a usable size (width and height in CSS px)."""
    return [(round(w, 1), round(h, 1)) for w, h in sizes if w < 60 or abs(w - h) > 1.5]


def _goal_tile_facts(page, selector):
    """Per goal tile: its text, its size, the computed background of its picture layer once the
    picture has settled, and how many <img> it holds (Session T: none)."""
    page.wait_for_function(
        "sel => [...document.querySelectorAll(sel)].every(t => t.querySelector('.mgtr-goal-pic'))",
        arg=selector)
    return page.evaluate("""sel => [...document.querySelectorAll(sel)].map(t => {
        const pic = t.querySelector('.mgtr-goal-pic'), r = t.getBoundingClientRect();
        return {text: t.textContent.trim(), w: Math.round(r.width), h: Math.round(r.height),
                picture: pic ? getComputedStyle(pic).backgroundImage.slice(0, 40) : '',
                size: pic ? getComputedStyle(pic).backgroundSize : '',
                imgs: t.querySelectorAll('img').length};
    })""", selector)


def test_the_train_goal_tiles_and_history_pool_draw_pictures_not_slivers(
        paged_library_server, render_browser, monkeypatch, pixai):
    """Owner walk, 2026-09-29. (1) "From history" drew every picture as a sliver a few pixels
    tall, stacked in seven columns, in Grouped and All: the pool's grid scrolls inside a 300 px
    cap and a tile clips its picture, so its minimum height is 0 and the auto rows shared the
    cap between them (train.css .mgtr-pool-grid). Every tile must be a square at least 60 px
    across, in both views, with more than the cap's worth of rows loaded -- the counts waited
    for are past the point where the old rows crushed (five rows no longer fit 300 px). (2)
    Basic's goal tiles were flat colour squares where PixAI shows a picture: a glyph stood in
    until Session T, and now each tile paints its own picture and no glyph."""
    import sqlite3
    _fake_training(pixai, monkeypatch)
    with sqlite3.connect(str(paged_library_server.root / "catalog.db")) as con:
        con.execute("UPDATE catalog SET task_id = 'T' || media_id")
    ctx, page, _ = _train_page(paged_library_server, render_browser, monkeypatch)
    try:
        page.click(".mgtr-mode:has-text('Basic training')")
        tiles = _goal_tile_facts(page, ".mgtr-goal .mgtr-goal-tint")
        assert len(tiles) == 4, tiles
        for t in tiles:
            assert t["text"] == "", "a goal tile draws no glyph (Session T): %r" % t
            assert t["picture"].startswith("url("), "each goal tile paints its picture: %r" % t
            assert t["imgs"] == 0, "the picture is a computed background, never an <img>: %r" % t
        assert len({t["picture"] for t in tiles}) == 4, "four goals, four different pictures"
        # Frame 01 of the Goal Tile Art Handoff, as drawn: four square picture tiles in ONE row,
        # the picture edge to edge over the top 78 %, only the label in the strip beneath it.
        geo = page.evaluate("""() => [...document.querySelectorAll('.mgtr-goal')].map(b => {
            const r = b.getBoundingClientRect(), p = b.querySelector('.mgtr-goal-tint').getBoundingClientRect(),
                  n = b.querySelector('.n').getBoundingClientRect(), cs = getComputedStyle(b);
            return {x: r.x, y: r.y, w: r.width, h: r.height, px: p.x, py: p.y, pw: p.width, ph: p.height,
                    ny: n.y, text: b.innerText.trim(), title: b.title, desc: !!b.querySelector('.d'),
                    radius: cs.borderTopLeftRadius, pad: cs.paddingLeft, font: cs.fontSize + '/' + cs.fontWeight};
        })""")
        assert [g["text"] for g in geo] == ["Character", "Art style", "Outfit", "Something else"], geo
        assert len({round(g["y"]) for g in geo}) == 1, "the four tiles share one row: %r" % geo
        assert [round(b["x"] - a["x"] - a["w"]) for a, b in zip(geo, geo[1:])] == [8, 8, 8], "8 px apart"
        for g in geo:
            assert abs(g["w"] / g["h"] - .82) < .01, "the tile is .82 wide-to-tall: %r" % g
            assert (g["radius"], g["pad"], g["font"]) == ("12px", "6px", "10px/600"), g
            assert abs(g["pw"] - (g["w"] - 2)) < 1 and abs(g["px"] - (g["x"] + 1)) < 1, "edge to edge: %r" % g
            assert abs(g["ph"] - .78 * (g["h"] - 2)) < 1.5, "the picture is the top 78 %%: %r" % g
            assert 0.95 < g["pw"] / g["ph"] < 1.15, "a square-ish picture: %r" % g
            assert g["ny"] >= g["py"] + g["ph"] - 1, "the label sits in the strip under the picture: %r" % g
            assert not g["desc"], "no description text in the tile (it is the tooltip): %r" % g
        assert [g["title"] for g in geo] == [
            "One specific person or character", "One set of linework and colours",
            "One outfit, on any character", "Animals, poses, backgrounds and more"]
        page.click(".mgtr-goal:has-text('Character')")
        page.click(".mgtr-src:has-text('From history')")
        # Grouped pages 18 tasks at a time and its sentinel keeps asking while it is within
        # 600 px of the grid's foot, so two pages (six rows) always arrive; All's first page is 60.
        for view, least in (("Grouped", 36), ("All", 60)):
            page.click(".mgtr-segbtn:has-text('%s')" % view)
            page.wait_for_function(
                "n => document.querySelectorAll('.mgtr-pool-tile').length >= n", arg=least)
            sizes = page.evaluate(_TILE_SIZES % ".mgtr-pool-tile")
            assert len(sizes) >= least
            bad = _crushed(sizes)
            assert not bad, "{}: {} of {} tiles are not squares, e.g. {}".format(
                view, len(bad), len(sizes), bad[:4])
            over = page.evaluate("() => { const g = document.querySelector('.mgtr-pool-grid');"
                                 " return g.scrollHeight > g.clientHeight + 50; }")
            assert over, view + ": the tiles overflow the grid's cap and it scrolls"
    finally:
        ctx.close()


def test_the_train_overlay_opens_on_a_chooser_reads_only_and_draws_the_moon_where_pixai_counts(
        paged_library_server, render_browser, monkeypatch, pixai):
    """Session J decisions 1a and 5c, L4: the overlay opens on the chooser -- two cards, the Runs
    row, and the pinned strip for the newest running job with "+1 more" -- and Runs lists one
    row per run with one action each. The moon gauge is drawn ONLY where PixAI reports a
    percentage (18 px on the strip, 16 px on a row); the queued run has its pill and no gauge.
    Opening the chooser and Runs sends no training POST at all (nothing writes on open)."""
    _fake_training(pixai, monkeypatch)
    ctx, page, posts = _train_page(paged_library_server, render_browser, monkeypatch)
    try:
        assert page.locator(".mgtr-mode").count() == 2
        page.wait_for_selector(".mgtr-strip .mgm")
        strip = page.locator(".mgtr-strip")
        assert "Nelnamara v3" in strip.inner_text() and "+1 more" in strip.inner_text()
        g = page.locator(".mgtr-strip .mgm")
        assert g.get_attribute("aria-valuenow") == "62"
        assert "--mgm-s: 18px" in (g.get_attribute("style") or "")
        assert "1 draft" in page.locator(".mgtr-runsrow").inner_text()

        page.click(".mgtr-runsrow")
        page.wait_for_selector(".mgtr-run")
        rows = {r.locator(".mgtr-run-name").inner_text(): r
                for r in page.locator(".mgtr-run").all()}
        assert set(rows) == {"Nelnamara v3", "Moonwell style", "Priestess set", "Old druid",
                             "Tania v2"}
        running = rows["Nelnamara v3"]
        assert "--mgm-s: 16px" in (running.locator(".mgm").get_attribute("style") or "")
        assert rows["Moonwell style"].locator(".mgm").count() == 0, "a queued run has no gauge"
        assert rows["Moonwell style"].locator(".mgtr-pill").inner_text() == "Queued"
        for name, act in (("Priestess set", "Continue"), ("Old druid", "Retry"),
                          ("Tania v2", "Publish"), ("Nelnamara v3", "View")):
            assert rows[name].locator(".mgtr-run-act").inner_text() == act, name
        assert posts == [], "opening the chooser and Runs sent a training POST: %r" % posts
        assert pixai.mutations() == 0

        # The publish sheet: Publish stays off until every consequence is ticked, and switching
        # to Public clears the ticks and adds the second one.
        rows["Tania v2"].locator(".mgtr-run-act").click()
        go = page.locator(".mgtr-pub-foot .mgtr-go")
        assert go.is_disabled()
        page.click(".mgtr-pub-tick >> nth=0")
        assert go.is_enabled()
        page.click(".mgtr-pub-opt:has-text('Public')")
        assert page.locator(".mgtr-pub-tick").count() == 2 and go.is_disabled()
        page.click(".mgtr-pub-foot .mgtr-ghost")
        assert posts == [], "the publish sheet sent something before Publish"
    finally:
        ctx.close()


def test_train_basic_start_shows_the_quoted_price_and_sends_it_once(
        paged_library_server, render_browser, monkeypatch, pixai):
    """Decision 2a + BUILD 7: the price is on the footer before Start; Start asks PixAI's quote
    (a preview, no spend), and the ONE confirm names that quoted amount on its button and sends
    exactly it as accept_credit_cost -- one createTrainingTask."""
    _fake_training(pixai, monkeypatch)
    ctx, page, posts = _train_page(paged_library_server, render_browser, monkeypatch)
    try:
        _basic_to_review(page)
        assert "100,000" in page.locator(".mgtr-foot-price").inner_text()
        assert "Tsubaki.3" in page.locator(".mgtr-base.on").inner_text(), \
            "Tsubaki.3 is the pre-selected base (6a)"
        page.click(".mgtr-foot .mgtr-go")
        page.wait_for_selector(".mgtr-confirm")
        assert len(posts) == 1 and '"confirm"' not in posts[0][1]
        go = page.locator(".mgtr-confirm .mgtr-go")
        assert go.inner_text() == "Start training · 100,000"
        assert go.is_disabled(), "a paid run needs its amount ticked"
        assert pixai.mutations() == 0
        page.click(".mgtr-accept input")
        go.click()
        page.wait_for_selector(".mgtr-ok")
        assert len(posts) == 2
        sent = json.loads(posts[1][1])
        assert sent["confirm"] is True and sent["accept_credit_cost"] == 100000
        assert pixai.mutations("createTrainingTask") == 1
    finally:
        ctx.close()


def test_train_an_unclear_basic_start_says_it_may_have_started(
        paged_library_server, render_browser, monkeypatch, pixai):
    """BUILD 7.1: a timeout after the start went out may have created and charged the run, so
    the panel says it "may have started; check Runs before starting again" -- and the confirm is
    gone, so the same press cannot be made twice from here."""
    import requests as _requests
    _fake_training(pixai, monkeypatch)
    pixai.fail("createTrainingTask", _requests.exceptions.ReadTimeout("read timed out"))
    ctx, page, posts = _train_page(paged_library_server, render_browser, monkeypatch)
    try:
        _basic_to_review(page)
        page.click(".mgtr-foot .mgtr-go")
        page.wait_for_selector(".mgtr-confirm")
        page.click(".mgtr-accept input")
        page.click(".mgtr-confirm .mgtr-go")
        page.wait_for_selector(".mgtr-warnnote:has-text('may have started')")
        note = page.locator(".mgtr-warnnote:has-text('may have started')").inner_text()
        assert "check Runs before starting again" in note
        assert page.locator(".mgtr-confirm").count() == 0
        assert len(pixai.calls_for("createTrainingTask")) == 1
    finally:
        ctx.close()


def test_the_phone_train_grid_pages_by_task_past_the_first_18(
        paged_library_server, render_browser, monkeypatch, pixai):
    """Issue #56: on the phone, Train a LoRA offered only the 18 most recent generations -- it
    read /api/train/recent-tasks?limit=18 once and never asked for more. The grid now pages BY
    TASK (a tile adds all of a generation's images) through the desktop pool's sentinel,
    observed from its own scroller. Since Session J the phone opens on a chooser and the
    pictures come from "From history" in the add-images step's sources sheet, so that sheet is
    the scroller now, and the first read is made when it opens (nothing is read before). The
    120-row library is given one task per picture here, so all 120 tasks must arrive, each
    once, across seven pages.

    WHAT IT WAITS FOR (traced 2026-10-19): the grid growing, one page at a time. Each page is
    a server read (/api/train/recent-tasks) and the next is only asked for once the last has
    landed (the pool's cursor), so seven pages are six reads in a row after the first. The old
    loop gave that chain 12 scrolls 150 ms apart, a budget of about two seconds. A read takes
    6-37 ms on a quiet machine, so the whole grid is in well inside that; with the CPU
    oversubscribed it takes 0.65-4 s, the same reads are a chain of 7-16 s, and the budget is
    gone after two or three pages. In a full local run it ended at 90 tiles (five pages) and
    failed "90 tiles, 90 distinct"; under 16 busy loops it failed in 10 of 10 runs (the four
    traced ended at 18, 18, 36 and 36 tiles), and in all four the same page, scrolled the
    same way, reached all 120 tiles 7-16 s after the old loop gave up. Nothing was skipped or
    repeated; the loop stopped asking. It now holds the sheet at the bottom until the grid
    has grown, and again for each page after, and it ends when all 120 are there or a page
    fails to come for the context's 10 s -- at which point the assertion reports how far the
    grid got, as before."""
    import sqlite3
    _fake_training(pixai, monkeypatch)
    with sqlite3.connect(str(paged_library_server.root / "catalog.db")) as con:
        con.execute("UPDATE catalog SET task_id = 'T' || media_id")
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)
    ctx = render_browser.new_context(
        viewport={"width": PHONE["width"], "height": PHONE["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    try:
        page = ctx.new_page()
        _login(page)
        _visit(page, "/")
        _dismiss_any_achievement_toast(page)
        _settle(page)
        page.click('button[title="More"]')
        page.click('.glm-menu-item:has-text("Train a LoRA")')
        page.click(".trm-row:has-text('Basic training')")
        page.click(".trm-cta-btn:has-text('Continue')")
        page.click(".trm-row.goal:has-text('Character')")
        page.click(".trm-cta-btn:has-text('Continue')")
        page.click(".trm-row:has-text('From history')")
        # The first page is read off the wire, not off a tile count: the grid's sentinel has a
        # 600 px head start (TrainMobile.jsx), so on a tall enough screen page 2 is already on
        # its way as page 1's tiles land, and counting tiles at that instant raced it (36 == 18
        # on a warm run, 2026-09-29).
        with page.expect_response(lambda r: "/api/train/recent-tasks" in r.url) as first:
            page.click(".glm-sheet.trm-sheet .trm-row:has-text('From history')")
        page1 = first.value.json()
        assert "before_at" not in first.value.url, "the first read is the newest page"
        assert len(page1["tasks"]) == 18 and page1["next_before"], (
            "the first page is the 18 newest tasks, with a cursor for the next")
        page.wait_for_selector(".trm-tile")
        # Page by page, on the page's own pace: hold the sheet at its bottom (a thumb pinned
        # there) until the next page's tiles are in, then wait for the one after. Each wait is
        # for progress -- the grid growing -- not for a number of milliseconds. A page that
        # never comes ends the loop at the context's 10 s and the assertion below reports how
        # far it got; it does not hide behind a longer sleep.
        tiles = page.locator(".trm-tile").count()
        while tiles < 120:
            try:
                page.wait_for_function(
                    "n => { const b = document.querySelector('.glm-sheet.trm-sheet'); "
                    "b.scrollTop = b.scrollHeight; "
                    "return document.querySelectorAll('.trm-tile').length > n; }", arg=tiles)
            except _PlaywrightTimeout:
                break
            tiles = page.locator(".trm-tile").count()
        srcs = page.evaluate(
            "() => [...document.querySelectorAll('.trm-tile img')].map(i => i.getAttribute('src'))")
        assert len(srcs) == 120 and len(set(srcs)) == 120, (
            "the grid must page through every task, each once: {} tiles, {} distinct".format(
                len(srcs), len(set(srcs))))
        # ...and every one of them a picture, not a sliver (owner walk 2026-09-29, desktop).
        bad = _crushed(page.evaluate(_TILE_SIZES % ".trm-tile"))
        assert not bad, "phone tiles that are not squares: {}".format(bad[:4])
    finally:
        ctx.close()


def _fake_advanced(pixai, monkeypatch):
    """Two advanced drafts on top of _fake_training: 7700, the one "Next · creates a draft"
    makes (empty until images are added), and 701, the Runs list's "Priestess set" draft with
    24 images none of which is described yet. PixAI's side of each is a small state machine:
    the set a PUT media replaces, a describe round that describes every image at 150 an image
    (the per-task quote, not the config's 100), descriptions whose text is read from their
    links (faked here -- the real read is a plain HTTPS GET), the 100,000 start quote. Returns
    the task states."""
    tasks = {"7700": {"status": "draft", "ids": [], "done": set(), "user": {}},
             "701": {"status": "draft", "ids": [str(990000 + i) for i in range(24)],
                     "done": set(), "user": {}}}
    trig = "a moonlit night elf druid in the grove"

    def task(call):
        tid = call.variables["id"]
        t = tasks.get(tid)
        if t is None:
            return {"trainingTask": {
                "id": tid, "status": "running" if tid == "702" else "failed",
                "trainingMode": "advanced", "type": "LORA",
                "parameters": {"title": "run " + tid, "mediaIds": ["1000", "1001"],
                               "category": "character", "baseModelId": _TRAIN_T3,
                               "triggerWords": trig},
                "extra": {"progress": 62 if tid == "702" else None,
                          "estimatedTotalTime": 1800000 if tid == "702" else None},
                "outputs": {"message": "" if tid == "702" else "out of memory"}}}
        return {"trainingTask": {
            "id": tid, "status": t["status"], "trainingMode": "advanced", "type": "LORA",
            "parameters": {"title": "Nelnamara v3" if tid == "7700" else "Priestess set",
                           "mediaIds": list(t["ids"]), "category": "character",
                           "baseModelId": _TRAIN_T3, "triggerWords": trig},
            "extra": {"progress": None, "estimatedTotalTime": None}, "outputs": {"message": ""}}}
    pixai.on("trainingTask", task)

    def create(call):
        inp = call.variables["input"]
        if inp.get("trainingMode") == "advanced":
            return {"createTrainingTask": {"id": "7700", "refId": None}}
        return {"createTrainingTask": {"id": "trn1", "refId": "m7"}}
    pixai.on("createTrainingTask", create)

    def register(tid):
        t = tasks[tid]
        base = "/training-task/%s" % tid

        def put_media(call):
            t["ids"] = [str(m) for m in call.body["mediaIds"]]
            for m in t["ids"]:
                pixai.on("PUT %s/captions/%s" % (base, m), {"mediaId": m})
            return {"trainingTaskId": tid, "mediaIds": t["ids"]}
        pixai.on("PUT " + base + "/media", put_media)
        for m in t["ids"]:
            pixai.on("PUT %s/captions/%s" % (base, m), {"mediaId": m})

        def quote(call):
            n = len([m for m in t["ids"] if m not in t["done"]])
            return {"imageCount": n, "totalPrice": 150 * n}
        pixai.on(base + "/caption-price", quote)

        def describe(call):
            t["done"] |= set(t["ids"])
            t["status"] = "captionReady"
            return {"trainingTaskId": tid, "status": "captioning"}
        pixai.on(base + "/caption", describe)
        pixai.on(base + "/captions", lambda call: {"items": [
            {"mediaId": m, "source": "machine", "captionUrl": "https://c/%s/%s" % (tid, m)}
            for m in t["ids"] if m in t["done"]]})
        pixai.on(base + "/price", {"price": 100000})
        pixai.on(base + "/submit", {"trainingTaskId": tid, "status": "waiting"})
    for tid in tasks:
        register(tid)
    monkeypatch.setattr(training_mod, "fetch_caption_text", lambda url, limit=0:
                        "night elf, moonwell, image " + url.rsplit("/", 1)[-1])
    return tasks


def _posts_to(posts, part):
    return [json.loads(b or "{}") for u, b in posts if part in u]


def test_train_advanced_describes_once_at_pixais_quote_and_starts_at_its_price(
        paged_library_server, render_browser, monkeypatch, pixai):
    """Decision 3c with the owner's 2026-09-28 corrections (BUILD section 5), end to end on the
    desktop against a faked PixAI: "Next · creates a draft" creates ONE draft; the images are
    added on the Descriptions step; PixAI describes first -- "Describe automatically (12
    images)" names PixAI's own quote (150 an image, not the config's 100) and is the only way
    in (no "Write them myself"), and "Next: parameters" stays off until every image is
    described; the press asks once (the ask's "Describe · 1,800" sends that quote once; Back
    sends nothing -- owner walk 2026-09-30). An edit saves after a pause; Esc leaves the
    focus view for the grid without closing the overlay. The parameters are drawn locked, and
    Start names PixAI's quote and sends it once, with PixAI's own default options."""
    _fake_training(pixai, monkeypatch)
    tasks = _fake_advanced(pixai, monkeypatch)
    ctx, page, posts = _train_page(paged_library_server, render_browser, monkeypatch)
    try:
        page.click(".mgtr-mode:has-text('Advanced training')")
        page.wait_for_selector(".mgtr-adv-setup")
        nxt = page.locator(".mgtr-adv-setup .mgtr-go")
        assert nxt.inner_text() == "Next · creates a draft" and nxt.is_disabled()
        assert "Tsubaki.3 · Recommended" in page.locator(".mgtr-advbase.on").inner_text()
        page.fill("#mgtr-adv-name", "Nelnamara v3")
        page.fill("#mgtr-adv-trig", "nelna druid")
        assert "needs at least 30" in page.locator(".mgtr-hint.warn").inner_text()
        assert nxt.is_disabled()
        page.fill("#mgtr-adv-trig", "a moonlit night elf druid in the grove")
        assert posts == [], "the set-up step sent something before its button"
        nxt.click()
        page.wait_for_selector(".mgtr-adv-desc")
        assert pixai.mutations("createTrainingTask") == 1
        made = pixai.calls_for("createTrainingTask")[0].variables["input"]
        assert made["trainingMode"] == "advanced" and made["baseModelId"] == _TRAIN_T3

        # the images are added on this step
        page.click(".mgtr-src:has-text('From history')")
        page.click(".mgtr-segbtn:has-text('All')")
        page.wait_for_function("() => document.querySelectorAll('.mgtr-pool-tile').length >= 12")
        tiles = page.locator(".mgtr-pool-tile")
        for i in range(12):
            tiles.nth(i).click()
        page.click(".mgtr-pool-tray .mgtr-go")
        describe_btn = page.locator(".mgtr-adv-desc button:has-text('Describe automatically')")
        describe_btn.wait_for()
        assert len(tasks["7700"]["ids"]) == 12
        assert page.locator("text=Write them myself").count() == 0
        assert describe_btn.inner_text() == "Describe automatically (12 images) · 1,800"
        assert page.locator(".mgtr-adv-desc .mgtr-row-end .mgtr-go").is_disabled(), \
            "Next: parameters is off until every image is described"
        assert not [c for c in pixai.calls if c.op.endswith("/caption")], "nothing described yet"

        # the press ASKS (owner walk 2026-09-30: it used to spend at once); Back sends nothing
        assert page.locator(".mgtr-capask").count() == 0
        describe_btn.click()
        page.wait_for_selector(".mgtr-capask")
        assert page.locator(".mgtr-capask-head .p").inner_text() == "1,800"
        go_desc = page.locator(".mgtr-capask .mgtr-go")
        assert go_desc.inner_text() == "Describe · 1,800"
        page.click(".mgtr-capask .mgtr-ghost:has-text('Back')")
        page.wait_for_selector(".mgtr-capask", state="detached")
        assert not _posts_to(posts, "/7700/caption"), "the press and Back sent nothing"
        assert not [c for c in pixai.calls if c.op.endswith("/caption")]
        describe_btn.click()
        page.wait_for_selector(".mgtr-capask")

        go_desc.click()
        page.wait_for_function(
            "() => document.querySelectorAll('.mgtr-dtile-text:not(.none)').length === 12")
        sent = _posts_to(posts, "/7700/caption")
        confirms = [b for b in sent if b.get("confirm")]
        assert len(confirms) == 1 and confirms[0]["accept_credit_cost"] == 1800
        assert len([c for c in pixai.calls if c.op == "/training-task/7700/caption"]) == 1
        assert page.locator(".mgtr-capask").count() == 0

        # an edit in the focus view saves after a pause; Esc returns to the grid only
        page.locator(".mgtr-dtile-img").first.click()
        box = page.locator(".mgtr-focus-text")
        box.fill("my own words for this night elf")
        page.wait_for_function(
            "() => document.querySelector('.mgtr-focus-meta').textContent.includes('/ 1,000')")
        page.wait_for_timeout(1300)
        saves = [c for c in pixai.calls if c.verb == "rest_put" and "/captions/" in c.op]
        assert len(saves) == 1 and saves[0].body == {"text": "my own words for this night elf"}
        box.focus()
        page.keyboard.press("Escape")
        page.wait_for_selector(".mgtr-dgrid")
        assert page.locator(".mgtr-slab").count() == 1, "Esc in the focus view closed the overlay"
        assert page.locator(".mgtr-dtile-dot").count() == 1
        assert page.locator(".mgtr-chip:has-text('Edited')").inner_text() == "Edited 1"

        # parameters: locked at PixAI's defaults; Start names the quote and sends it once
        page.click(".mgtr-adv-desc .mgtr-row-end .mgtr-go")
        page.wait_for_selector(".mgtr-adv-params")
        assert page.locator(".mgtr-param.locked").count() == 3
        assert page.locator(".mgtr-rank.on").inner_text() == "64"
        assert "About 27–35 minutes." in page.locator(".mgtr-quote").inner_text()
        start = page.locator(".mgtr-adv-params .mgtr-go")
        assert start.inner_text() == "Start training · 100,000"
        assert not pixai.calls_for("/training-task/7700/submit"), "the quote is a read"
        start.click()
        page.wait_for_selector(".mgtr-ok")
        submits = pixai.calls_for("/training-task/7700/submit")
        assert len(submits) == 1 and submits[0].body == {"trainingOptions": {
            "trainingSteps": 325, "learningRate": 0.0006, "rank": 64, "gradAccum": 2}}
        confirms = [b for b in _posts_to(posts, "/7700/submit") if b.get("confirm")]
        assert len(confirms) == 1 and confirms[0]["accept_credit_cost"] == 100000
        assert pixai.mutations() == 1, "only the draft was a GraphQL write"
    finally:
        ctx.close()


def test_train_continue_opens_a_draft_at_its_descriptions_and_writes_nothing(
        paged_library_server, render_browser, monkeypatch, pixai):
    """Runs' Continue (5c) opens the draft at its step -- the Descriptions step, with PixAI's
    own describe quote for ITS set on the button -- and only reads."""
    _fake_training(pixai, monkeypatch)
    _fake_advanced(pixai, monkeypatch)
    ctx, page, posts = _train_page(paged_library_server, render_browser, monkeypatch)
    try:
        page.click(".mgtr-runsrow")
        page.locator(".mgtr-run", has_text="Priestess set").locator(".mgtr-run-act").click()
        describe_btn = page.locator(".mgtr-adv-desc button:has-text('Describe automatically')")
        describe_btn.wait_for()
        assert describe_btn.inner_text() == "Describe automatically (24 images) · 3,600"
        assert "24 images" in page.locator(".mgtr-adv-desc .mgtr-kick").first.inner_text()
        assert posts == [], "continuing a draft sent a training POST: %r" % posts
        assert pixai.mutations() == 0
        assert not [c for c in pixai.calls if c.verb in ("rest_post", "rest_put", "rest_patch")]
    finally:
        ctx.close()


def _phone_train(paged_library_server, render_browser, monkeypatch):
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)
    ctx = render_browser.new_context(
        viewport={"width": PHONE["width"], "height": PHONE["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    page = ctx.new_page()
    posts = []
    page.on("request", lambda r: posts.append((r.url, r.post_data or ""))
            if r.method == "POST" and "/api/train/" in r.url else None)
    _login(page)
    _visit(page, "/")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    page.click('button[title="More"]')
    page.click('.glm-menu-item:has-text("Train a LoRA")')
    page.wait_for_selector(".trm-row")
    return ctx, page, posts


def test_the_phone_goal_rows_draw_a_44_px_picture_and_no_glyph(
        paged_library_server, render_browser, monkeypatch, pixai):
    """Session T (Goal Tile Art Handoff): on the phone, Basic's four goal rows each carry a
    44 px square picture (a computed background, cover), with the label and description beside
    it as shipped and no glyph in the square."""
    _fake_training(pixai, monkeypatch)
    ctx, page, posts = _phone_train(paged_library_server, render_browser, monkeypatch)
    try:
        page.click(".trm-row:has-text('Basic training')")
        page.click(".trm-cta-btn:has-text('Continue')")
        page.wait_for_selector(".trm-row.goal")
        tiles = _goal_tile_facts(page, ".trm-row.goal .mgtr-goal-tint")
        assert len(tiles) == 4, tiles
        for t in tiles:
            assert t["text"] == "" and t["imgs"] == 0, t
            assert t["picture"].startswith("url("), t
            assert t["size"] == "cover", t
            assert (t["w"], t["h"]) == (44, 44), t
        labels = page.locator(".trm-row.goal .trm-row-text").all_inner_texts()
        assert [l.splitlines()[0] for l in labels] == ["Character", "Art style", "Outfit", "Something else"]
    finally:
        ctx.close()


def test_phone_train_opens_on_the_chooser_and_its_back_steps_one_screen(
        paged_library_server, render_browser, monkeypatch, pixai):
    """The phone's Train a LoRA (Session J, handoff F): the chooser with the strip on top, one
    step per screen with the step at the head's right, and the head's ‹ stepping back one
    screen (only the chooser's closes it). Opening it reads only."""
    _fake_training(pixai, monkeypatch)
    ctx, page, posts = _phone_train(paged_library_server, render_browser, monkeypatch)
    try:
        page.wait_for_selector(".trm-strip .mgm")
        assert "--mgm-s: 14px" in (page.locator(".trm-strip .mgm").get_attribute("style") or "")
        assert "1 draft" in page.locator(".trm-row:has-text('Runs')").inner_text()
        page.click(".trm-row:has-text('Basic training')")
        page.click(".trm-cta-btn:has-text('Continue')")
        page.click(".trm-row.goal:has-text('Outfit')")
        page.click(".trm-cta-btn:has-text('Continue')")
        assert page.locator(".glm-screen-head .trm-step").inner_text() == "2 / 3"
        cta = page.locator(".trm-cta-btn")
        assert cta.inner_text() == "Add 10 more" and cta.is_disabled()
        # the CTA is pinned inside the screen and is a 44 px target
        g = page.evaluate("""() => { const b = document.querySelector('.trm-cta-btn').getBoundingClientRect();
            const s = document.querySelector('.glm-screen-body').getBoundingClientRect();
            return {h: b.height, bottom: b.bottom, sBottom: s.bottom}; }""")
        assert g["h"] >= 44 and g["bottom"] <= g["sBottom"] + 1, g
        page.click(".glm-screen-back")
        assert page.locator(".glm-screen-head .trm-step").inner_text() == "1 / 3"
        page.click(".glm-screen-back")
        page.wait_for_selector(".trm-row:has-text('Advanced training')")
        page.click(".glm-screen-back")
        page.wait_for_selector(".glm-screen", state="detached")
        assert posts == [], "the phone's train screens sent a training POST: %r" % posts
        assert pixai.mutations() == 0
    finally:
        ctx.close()


def test_phone_train_describe_asks_once_in_a_sheet_and_sends_pixais_quote(
        paged_library_server, render_browser, monkeypatch, pixai):
    """The phone's Advanced descriptions (3c corrected, handoff F3): Runs' Continue opens the
    draft; its pinned CTA names PixAI's quote for the set ("Describe automatically (24 images)
    · 3,600"), opens ONE confirm sheet (portalled out of the scrolling body, above the screen),
    and its button sends that number once. Then image over text, the count out of 1,000."""
    _fake_training(pixai, monkeypatch)
    tasks = _fake_advanced(pixai, monkeypatch)
    ctx, page, posts = _phone_train(paged_library_server, render_browser, monkeypatch)
    try:
        page.click(".trm-row:has-text('Runs')")
        page.locator(".mgtr-run", has_text="Priestess set").locator(".mgtr-run-act").click()
        cta = page.locator(".trm-cta-btn")
        page.wait_for_function(
            "() => document.querySelector('.trm-cta-btn').textContent.includes('3,600')")
        assert cta.inner_text() == "Describe automatically (24 images) · 3,600"
        assert posts == []
        cta.click()
        sheet = page.locator(".glm-sheet.trm-sheet")
        sheet.wait_for()
        geo = page.evaluate("""() => { const s = document.querySelector('.glm-sheet.trm-sheet');
            return {inBody: !!s.closest('.glm-body'),
                    z: +getComputedStyle(s).zIndex,
                    screenZ: +getComputedStyle(document.querySelector('.glm-screen')).zIndex}; }""")
        assert geo["inBody"] is False and geo["z"] > geo["screenZ"], geo
        go = sheet.locator(".glm-primary")
        assert go.inner_text() == "Describe · 3,600"
        go.click()
        page.wait_for_function(
            "() => document.querySelectorAll('.trm-dtile-text:not(.none)').length === 24")
        confirms = [b for b in _posts_to(posts, "/701/caption") if b.get("confirm")]
        assert len(confirms) == 1 and confirms[0]["accept_credit_cost"] == 3600
        assert len([c for c in pixai.calls if c.op == "/training-task/701/caption"]) == 1
        assert tasks["701"]["status"] == "captionReady"
        page.locator(".trm-dtile").first.click()
        page.wait_for_selector(".trm-dtext")
        assert "/ 1,000" in page.locator(".trm-dmeta").inner_text()
        assert page.locator(".glm-screen-head .trm-step").inner_text() == "1 / 24"
        assert page.locator(".trm-cta-btn").inner_text() == "Next: parameters"
        assert page.locator(".trm-cta-btn").is_enabled()
    finally:
        ctx.close()


# ---------------------------------------------------------------------------
# Tsubaki.3 Unlimited Mode on the desktop dock (SCOPE_2026-09-26_unlimited-mode §5)
# ---------------------------------------------------------------------------
# The whole road is real -- the picker's pick, /api/model-version's meta, /api/price's lane
# check and the badge -- with PixAI faked at core._rest_get, so the entitlement is a stub and
# nothing leaves the machine. Only the market search is faked above that (its own reader).
_UNL_T3 = "2024383379556065549"


def _fake_unlimited_pixai(monkeypatch, days=9.5):
    """A Tsubaki.3 the market lists, its version reads, a held entitlement `days` from now, and
    a list price -- the reads the dock's pick and quote make. Every card-check params it is
    handed is recorded, so the test can prove the lane never reached one."""
    import datetime as _dt
    expires = (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=days)).isoformat()
    features = {"modelType": "MMDIT26B_MODEL", "features": [
        {"featureName": k, "status": v} for k, v in (
            ("negativePrompt", "on"), ("contextImages", "on"), ("upscale", "off"),
            ("enableADetailer", "off"), ("inferenceProfile", "on"))]}
    size_config = {"ranges": [
        {"minWidth": 512, "maxWidth": w, "minHeight": 512, "maxHeight": w}
        for w in (2496, 2200, 1800)]}
    bodies = {
        "/generation-model/unl-t3/versions": [
            {"id": _UNL_T3, "modelType": "MMDIT26B_MODEL", "extra": {}}],
        "/generation-model/%s/features" % _UNL_T3: features,
        "/generation-model/%s/size-config" % _UNL_T3: size_config,
        "/generation-model/%s/inference-profiles" % _UNL_T3: {"profiles": [
            {"profileName": "pro", "profileFlag": "default"},
            {"profileName": "ultra", "profileFlag": "membershipOnly"}]},
        "/generation-model-version/%s/infinite-mode" % _UNL_T3: {
            "owned": True, "expiresAt": expires, "claimable": False,
            "claimability": "alreadyClaimed", "visibility": "visible"},
        "/task-price": {"actualPrice": 5100},
    }

    def fake_rest_get(session, path, params=None, **k):
        if path in bodies:
            return bodies[path]
        raise core.PixAIError("unexpected GET " + path)

    def fake_search(session, keyword="", category="", sort="", usage="MODEL", limit=24,
                    after=None, **kw):
        return {"results": [{"model_id": "unl-t3", "title": "Tsubaki.3", "preview_url": "",
                             "liked_count": 0, "lora_base_model_type": "",
                             "description": "", "official": True, "should_blur": False}],
                "has_more": False, "next_cursor": ""}
    matched = []
    monkeypatch.setattr(core, "_rest_get", fake_rest_get)
    monkeypatch.setattr(models_mod, "model_search_market_gql", fake_search)
    monkeypatch.setattr(models_mod, "model_search_rest", fake_search)
    monkeypatch.setattr(core, "_make_session", lambda *a, **k: object())
    monkeypatch.setattr(cards_mod, "match_kaisuuken",
                        lambda s, params, **k: matched.append(dict(params)) or None)
    return matched


_UNL_CONTROLS_JS = """() => {
    const slabs = [...document.querySelectorAll('.mgdock-slabs:not(.mgdock-editslabs) .mgdock-slab')];
    const stops = [...slabs[1].querySelectorAll('.mgdock-stops')];
    const hp = [...document.querySelectorAll('.mgdock-sw')]
        .find(l => l.textContent.includes('High priority'));
    return {
        // Session H: a model whose /inference-profiles answered shows the Pro / Ultra rows
        // in place of the mode bars; the lane pins them on Pro the same way.
        modes: [...document.querySelectorAll('.mgdock-modebar, .mgts-profrow')].map(b => b.disabled),
        sizes: [...stops[0].querySelectorAll('button')].map(b => b.disabled),
        counts: [...stops[1].querySelectorAll('button')].map(b => b.disabled),
        highPriority: hp.querySelector('input').disabled,
    };
}"""


def test_the_dock_offers_unlimited_mode_and_locks_what_the_lane_runs_on(
        logged_in_page, monkeypatch):
    """Review sheet §6, before the owner's walk: a held Tsubaki.3 Unlimited Mode shows its
    toggle row under the model card with the days left; switching it on puts the band over the
    prompt, "Free ∞" on the cost badge (no card checked), Mode fixed on Pro, the count on 1,
    High priority off and the XL size (2048 × 2048 is over the lane's 1792 × 1792) locked.
    Turn off, on the band itself, puts every one of those back -- which is also the proof that
    each assertion above can fail."""
    matched = _fake_unlimited_pixai(monkeypatch)
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    page.click(".mgx-gen")
    page.wait_for_selector(".mgdock")
    if not page.locator(".mgdock-modelrow").is_visible():
        page.click(".mgdock-expand")
    page.wait_for_selector(".mgdock-modelrow", state="visible")
    page.click(".mgdock-modelrow")
    page.wait_for_selector(".mfly.open .mg-card")
    page.locator(".mfly.open .mg-card").first.click()

    row = page.locator(".mgunl-row")
    row.wait_for(state="visible")
    assert "Tsubaki.3 Unlimited Mode" in row.inner_text()
    assert "10 days left" in row.inner_text()
    assert not page.locator(".mgunl-strip").count(), "the band is up before the lane is on"
    badge = page.locator(".mgdock-gocol > .cost-badge")
    page.wait_for_function(
        "() => document.querySelector('.mgdock-gocol > .cost-badge').dataset.state === 'paid'")
    # the price rides inside ✦ Generate since look pick round 2 (topic 1 B); the badge keeps the balance
    go = page.locator(".mgdock-gocol > .mgdock-gen")
    assert "5,100" in go.locator(".mgspend-s").inner_text()
    off = page.evaluate(_UNL_CONTROLS_JS)
    assert off == {"modes": [False, False],
                   "sizes": [False, False, False, False],
                   "counts": [False, False, False, False], "highPriority": False}, off

    page.click(".mgunl-sw")
    page.wait_for_selector(".mgunl-strip", state="visible")
    strip = page.locator(".mgunl-strip").inner_text()
    assert "Unlimited Mode is on" in strip and "Turn off" in strip
    page.wait_for_function(
        "() => document.querySelector('.mgdock-gocol > .cost-badge').dataset.lane === 'unlimited'")
    assert badge.get_attribute("data-state") == "free"
    page.wait_for_function(
        "() => document.querySelector('.mgdock-gocol > .mgdock-gen .mgspend-inf') !== null")
    assert go.locator(".mgspend-s").inner_text().replace("\n", "").strip() == "Free∞"
    inf = page.evaluate("""() => {
        const el = document.querySelector('.mgdock-gocol > .mgdock-gen .mgspend-inf');
        const probe = document.createElement('span');
        probe.style.color = 'var(--green)';
        document.body.appendChild(probe);
        const want = getComputedStyle(probe).color;
        probe.remove();
        return {got: getComputedStyle(el).color, want};
    }""")
    assert inf["got"] == inf["want"], "the ∞ must be the fixed green token: %r" % inf
    assert not [p for p in matched if p.get("lane")], "a lane request reached the card check"
    on = page.evaluate(_UNL_CONTROLS_JS)
    assert on == {"modes": [False, True],
                  "sizes": [False, False, False, True],
                  "counts": [False, True, True, True], "highPriority": True}, on

    page.click(".mgunl-off")
    page.wait_for_selector(".mgunl-strip", state="detached")
    page.wait_for_function(
        "() => document.querySelector('.mgdock-gocol > .cost-badge').dataset.state === 'paid'")
    assert badge.get_attribute("data-lane") is None
    assert page.evaluate(_UNL_CONTROLS_JS) == {
        "modes": [False, False], "sizes": [False, False, False, False],
        "counts": [False, False, False, False], "highPriority": False}


# ---------------------------------------------------------------------------
# The clip moments (the celebration-videos build)
# ---------------------------------------------------------------------------
# Two feats celebrate with a clip and a UI ceremony over it (gallery/src/moments/). What only
# a real browser can show is the ORDER the owner sees and the doors out of it: the moment plays
# first and alone, the feat's standard toast follows it, Escape ends it without closing the
# overlay under it, and the key turn's button lands on the Control Panel's Branding tab.
#
# The earn itself is STUBBED, not earned: the achievement answer is a page.route carrying one
# harness feat with the lane contract's fields (`moment`, `moment_clip`, `moment_copy`,
# `unlocks`), so these tests need neither the sealed roster nor the pack -- and they carry no
# sealed copy, only harness strings. The clip is the public test fixture
# (dev/tests/fixtures/moment_fixture.mp4: 2 s of silent colour bars, H.264), served through a
# Range-honouring route the way the real /branding/ route serves it. The feat's beacon is
# stubbed too, so nothing here writes the module server's shared achievement state.
_MOMENT_FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures",
                               "moment_fixture.mp4")
_MOMENT_CLIP_URL = "/branding/harness-moment-clip.mp4"
# A moment is ON SCREEN (it takes Escape and clicks) once its host has faded in.
_MOMENT_UP_JS = ("() => { const h = document.querySelector('[data-moment] .mgm-host'); "
                 "return !!h && getComputedStyle(h).pointerEvents === 'auto'; }")

# Every body-level append/removal of a moment root or a celebration, timestamped, so the tests
# assert the ORDER the owner sees rather than inferring it from a later snapshot.
_WATCH_LAYERS_JS = """
window.__layers = [];
document.addEventListener('DOMContentLoaded', () => {
  const note = (kind, n) => {
    if (n.nodeType !== 1) return;
    if (n.hasAttribute && n.hasAttribute('data-moment'))
      window.__layers.push({kind: kind + ':moment', what: n.getAttribute('data-moment'), t: performance.now()});
    else if (n.classList && n.classList.contains('ach-m2')) {
      const el = n.querySelector('.n');
      window.__layers.push({kind: kind + ':toast', what: el ? el.textContent : '', t: performance.now()});
    }
  };
  new MutationObserver((recs) => recs.forEach((r) => {
    Array.prototype.forEach.call(r.addedNodes, (n) => note('add', n));
    Array.prototype.forEach.call(r.removedNodes, (n) => note('remove', n));
  })).observe(document.body, { childList: true });
});
"""


def _moment_fixture_bytes():
    assert os.path.isfile(_MOMENT_FIXTURE), (
        "dev/tests/fixtures/moment_fixture.mp4 is missing -- the public 2 s H.264 test clip the "
        "moment tests play (ffmpeg smptebars, 320x180, silent). It ships with the pack-v5 lane.")
    with open(_MOMENT_FIXTURE, "rb") as fh:
        return fh.read()


def _serve_clip_with_ranges(page, url, data):
    """Serve `data` at `url` the way a media element asks for it: 206 slices for a Range,
    the whole body with Accept-Ranges otherwise."""
    size = len(data)

    def handler(route):
        rng = route.request.headers.get("range")
        head = {"Content-Type": "video/mp4", "Accept-Ranges": "bytes"}
        m = re.match(r"bytes=(\d*)-(\d*)$", rng or "")
        if not m:
            route.fulfill(status=200, body=data, headers=dict(head, **{"Content-Length": str(size)}))
            return
        a, b = m.group(1), m.group(2)
        start, end = (size - int(b), size - 1) if a == "" else (int(a), int(b) if b else size - 1)
        end = min(end, size - 1)
        route.fulfill(status=206, body=data[start:end + 1], headers=dict(head, **{
            "Content-Range": "bytes %d-%d/%d" % (start, end, size),
            "Content-Length": str(end - start + 1)}))
    page.route("**" + url, handler)


def _harness_feat(kind):
    """One EARNED harness feat carrying `kind`'s moment -- the lane contract's shape, with
    harness strings where the sealed copy would be."""
    feat = {"id": "harness-moment-" + kind, "name": "Harness Moment Feat", "tier": "feat",
            "desc": "a harness feat with a moment of its own", "points": 10, "icon": "✨",
            "earned": True, "bucket": "feat", "hidden": True, "roast": "", "roast_nsfw": "",
            "moment": kind, "moment_clip": _MOMENT_CLIP_URL}
    if kind == "starfall":
        feat["moment_copy"] = {"line": "harness sub-line"}
    else:
        feat["unlocks"] = "branding_tab"
        feat["moment_copy"] = {"title1": "harness title one", "line1": "harness line one",
                               "title2": "harness title two", "line2": "harness line two",
                               "button": "Harness button", "caption": "harness caption"}
    return feat


def _stub_the_earn(page, feat, earned_now=True, unmarked_delay_ms=0):
    """Route every /api/achievements read to an answer holding `feat`. The FIRST marking read
    after `state["arm"]` is set lists it in `newly`; every other read lists nothing -- which is
    what the real server does once a mark has recorded it. Returns the state dict."""
    state = {"arm": earned_now, "marked": False}

    def handler(route):
        url = route.request.url
        newly = []
        if "mark=1" in url and state["arm"] and not state["marked"]:
            state["marked"] = True
            newly = [feat["id"]]
        body = json.dumps({"achievements": [feat], "skins": [], "skin": "moonglade",
                           "ladders": [], "newly": newly})
        if unmarked_delay_ms and "mark=1" not in url:
            import time
            time.sleep(unmarked_delay_ms / 1000.0)
        route.fulfill(status=200, content_type="application/json", body=body)
    page.route(lambda u: "/api/achievements" in u, handler)
    return state


def _layers(page):
    return page.evaluate("() => window.__layers")


def test_the_starfall_moment_plays_first_and_its_standard_toast_follows(logged_in_page):
    """The key sequence -> the starfall clip moment -> after it has ENDED, the feat's standard
    toast. Played out in full on the fixture clip (the stage keeps its authored length on the
    page clock once the 2 s clip has held its last frame)."""
    clip = _moment_fixture_bytes()
    page = logged_in_page(**DESKTOP)
    page.add_init_script(_WATCH_LAYERS_JS)
    feat = _harness_feat("starfall")
    state = _stub_the_earn(page, feat, earned_now=False)
    page.route("**/api/ach-event", lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps({"ok": True, "next_nonce": "harness"})))
    _serve_clip_with_ranges(page, _MOMENT_CLIP_URL, clip)
    page.goto("/", wait_until="domcontentloaded")
    page.wait_for_selector(".mgx-navspine")
    # The boot read of this navigation is a marking one; the earn is held back until the key
    # sequence has been entered, which is when the beacon would record it on a real install.
    state["arm"] = True

    page.locator("body").click(position={"x": 5, "y": 300})
    for key in ["ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowLeft", "ArrowRight",
                "ArrowLeft", "ArrowRight", "b", "a"]:
        page.keyboard.press(key)

    page.wait_for_selector('[data-moment="starfall"]', state="attached", timeout=15_000)
    page.wait_for_function("() => { const v = document.querySelector('[data-moment] video'); "
                           "return v && !v.paused; }", timeout=20_000)
    stage = page.locator("[data-moment-stage]").bounding_box()
    assert stage and stage["width"] > 0, "the moment mounted with no stage"
    title = page.locator('[data-moment] [data-part="toast-title"]').inner_text()
    assert "Elune-adore, " in title, "the greeting is the public part of the toast: %r" % title
    assert page.locator('[data-moment] [data-part="toast-line"]').inner_text() == "harness sub-line", (
        "the sub-line is the feat's delivered copy")
    assert page.locator('[data-moment] [data-part="key"]').count() == 10
    assert page.locator(".ach-m2").count() == 0, (
        "the standard toast is on screen WITH the moment -- a bespoke moment plays alone")

    page.wait_for_selector('[data-moment="starfall"]', state="detached", timeout=40_000)
    page.wait_for_selector(".ach-m2", timeout=10_000)
    assert "Harness Moment Feat" in page.locator(".ach-m2").first.inner_text()
    log = _layers(page)
    kinds = [e["kind"] for e in log]
    assert kinds.index("add:moment") < kinds.index("remove:moment") < kinds.index("add:toast"), (
        "the order the owner sees must be: moment, moment gone, THEN its toast -- %r" % log)
    assert page.locator(".ach-m2 .ee-star").count() == 0, (
        "no generic fanfare after a moment: the moment was the fanfare")
    _dismiss_any_achievement_toast(page)


def test_escape_ends_a_moment_and_closes_nothing_under_it(logged_in_page):
    """Escape is the moment's key while one is on screen: it ends the moment with its short
    fade and never also closes the overlay underneath (review amendment 8). The feat's toast
    then plays as usual."""
    clip = _moment_fixture_bytes()
    page = logged_in_page(**DESKTOP)
    page.add_init_script(_WATCH_LAYERS_JS)
    feat = _harness_feat("keyturn")
    state = _stub_the_earn(page, feat, earned_now=False)
    _serve_clip_with_ranges(page, _MOMENT_CLIP_URL, clip)
    page.goto("/", wait_until="domcontentloaded")
    page.wait_for_selector(".mgx-navspine")
    _dismiss_any_achievement_toast(page)

    page.click('nav[aria-label="Destinations"] button:has-text("Health")')
    page.wait_for_selector('[aria-label="Collection Health"]')
    state["arm"] = True
    page.evaluate("() => window.Ach.check()")
    page.wait_for_selector('[data-moment="keyturn"]', state="attached", timeout=15_000)
    page.wait_for_function("() => { const v = document.querySelector('[data-moment] video'); "
                           "return v && !v.paused; }", timeout=20_000)

    page.keyboard.press("Escape")
    page.wait_for_selector('[data-moment="keyturn"]', state="detached", timeout=3_000)
    assert page.locator('[aria-label="Collection Health"]').count() == 1, (
        "Escape closed the overlay UNDER the moment as well -- it must end the moment only")
    page.wait_for_selector(".ach-m2", timeout=10_000)
    assert "Harness Moment Feat" in page.locator(".ach-m2").first.inner_text()
    kinds = [e["kind"] for e in _layers(page)]
    assert kinds.index("remove:moment") < kinds.index("add:toast")


def test_the_key_turn_button_lands_on_the_branding_tab(logged_in_page):
    """A branding earn -> the key-turn moment -> its button -> the Control Panel, open on the
    Branding tab, and the feat's standard toast after the moment. The panel's own roster read
    is DELAYED here, so the panel opens on a cold cache: without the hold, the requested tab
    would snap back to Maintenance before that read could report the tab unlocked."""
    clip = _moment_fixture_bytes()
    page = logged_in_page(**DESKTOP)
    page.add_init_script(_WATCH_LAYERS_JS)
    feat = _harness_feat("keyturn")
    _stub_the_earn(page, feat, unmarked_delay_ms=800)
    _serve_clip_with_ranges(page, _MOMENT_CLIP_URL, clip)
    page.goto("/", wait_until="domcontentloaded")

    page.wait_for_selector('[data-moment="keyturn"]', state="attached", timeout=15_000)
    rail = page.locator('[data-moment] [data-part="rail"]').inner_text()
    assert "Maintenance" in rail and "Branding" in rail, (
        "the rail draws the Control Panel's REAL tabs: %r" % rail)
    button = page.locator('[data-moment] [data-part="button"]')
    # The button pops in the library, at Inside + .9 on the moment's own clock.
    page.wait_for_function("() => { const b = document.querySelector('[data-moment] [data-part=\"button\"]'); "
                           "return b && b.getBoundingClientRect().height > 30; }", timeout=30_000)
    assert "Harness button" in button.inner_text()
    assert page.locator(".ach-m2").count() == 0, "the toast waits for the moment"
    button.click()

    page.wait_for_selector('[data-moment="keyturn"]', state="detached", timeout=3_000)
    page.wait_for_selector('[aria-label="Control Panel"]', timeout=5_000)
    page.wait_for_selector('h3.mgcp-brandh:has-text("Icons, marks")', timeout=10_000)
    assert page.locator('[aria-label="Control Panel"] button:has-text("✦ Branding")').count() == 1
    page.wait_for_selector(".ach-m2", timeout=10_000)
    assert "Harness Moment Feat" in page.locator(".ach-m2").first.inner_text()
    kinds = [e["kind"] for e in _layers(page)]
    assert kinds.index("remove:moment") < kinds.index("add:toast")
    _dismiss_any_achievement_toast(page)
    assert page.locator('h3.mgcp-brandh:has-text("Icons, marks")').count() == 1, (
        "the panel stayed on Branding once its own read landed")


def test_the_loom_plays_the_moment_and_its_button_crosses_to_the_gallerys_branding_tab(
        logged_in_page):
    """The Loom has no Control Panel. It still plays the moment (every shell registers the
    host), and the button carries the request across: a one-shot, then the gallery, which
    opens its panel on the Branding tab on boot (review amendment 2)."""
    clip = _moment_fixture_bytes()
    page = logged_in_page(**DESKTOP)
    feat = _harness_feat("keyturn")
    _stub_the_earn(page, feat)
    _serve_clip_with_ranges(page, _MOMENT_CLIP_URL, clip)
    page.goto("/loom", wait_until="domcontentloaded")
    page.wait_for_selector('[data-moment="keyturn"]', state="attached", timeout=20_000)
    page.wait_for_function("() => { const b = document.querySelector('[data-moment] [data-part=\"button\"]'); "
                           "return b && b.getBoundingClientRect().height > 30; }", timeout=30_000)
    with page.expect_navigation(wait_until="domcontentloaded", timeout=10_000):
        page.locator('[data-moment] [data-part="button"]').click()
    from urllib.parse import urlparse
    assert urlparse(page.url).path == "/", "the button must cross to the gallery: %s" % page.url
    page.wait_for_selector('[aria-label="Control Panel"]', timeout=10_000)
    page.wait_for_selector('h3.mgcp-brandh:has-text("Icons, marks")', timeout=10_000)
    assert page.evaluate("() => sessionStorage.getItem('mg_panel_tab_request')") is None, (
        "the one-shot is consumed by the gallery that honoured it")


# ---------------------------------------------------------------------------
# The Branding tab's named roles (Session X, Branding Roles Handoff; hidden with the tab)
# ---------------------------------------------------------------------------
# The Roles section in a real browser, end to end through the real routes: four rows in meeting
# order, Change expanding a row, a file checked on the device before anything is sent (a refusal
# names the rule and the measured value and sends NOTHING), Use this writing the install's
# override, default -> yours, the one-time ask, and the fail-soft note. The Branding tab is
# unlock-gated by the sealed roster, so these carry the donor gate like the tab's other tests.

_ROLE_NAMES = ["Login companion", "Job tracker mascots", "Reward icons", "Power poses"]


def _role_png(path, size, clear=True, mode="RGBA", fmt="PNG"):
    """A small picture for the editor: a filled disc on a clear ground (or opaque, or a JPEG)."""
    from PIL import Image, ImageDraw
    im = Image.new(mode, size, (0, 0, 0, 0) if mode == "RGBA" else (90, 60, 160))
    if mode == "RGBA":
        ImageDraw.Draw(im).ellipse((size[0] * .15, size[1] * .15, size[0] * .85, size[1] * .85),
                                   fill=(190, 140, 255, 255))
        if not clear:
            im.putalpha(255)
    im.save(path, format=fmt)
    return str(path)


def _dress_role_pack():
    """The harness container, rewritten to carry the nine role images as PACK defaults next to
    the roster the Branding tab's gate reads (conftest's seed_sealed_container is the roster half).
    Written at the PER-TEST container path: conftest's autouse fixture has re-pointed it."""
    import io as _io
    import json as _json
    from moonglade import container as _mc
    from moonglade import gallery as _g
    from PIL import Image
    from tests.conftest import _seed_assets, clear_sealed_caches

    def _pic(rgb):
        buf = _io.BytesIO()
        Image.new("RGBA", (96, 96), rgb + (255,)).save(buf, "PNG")
        return buf.getvalue()
    assets = dict(_seed_assets())
    for slot, role in branding_mod.ROLE_SLOTS.items():
        for key, img in role["images"].items():
            assets[branding_mod._public_rel_to_coded(img["public"])] = _pic((60, 120, 90))
    defs = _json.loads(_SEALED_DONOR.read_text(encoding="utf-8"))
    _mc.write_container(branding_mod._container_path(), assets,
                        {"achievements": _json.dumps(defs, separators=(",", ":")).encode("utf-8")})
    clear_sealed_caches()


def _open_roles_section(page):
    _dismiss_any_achievement_toast(page)
    page.click('nav[aria-label="Destinations"] button:has-text("Panel")')
    page.wait_for_selector('[aria-label="Control Panel"]')
    page.click('button:has-text("✦ Branding")')
    page.wait_for_selector(".mgcp-brandgrid")
    page.click('.mgcp-brandnav:has-text("Roles")')
    page.wait_for_selector(".mgcp-rl")


def test_the_branding_roles_section_checks_a_file_before_it_sends_and_keeps_the_pack_untouched(
        logged_in_page, tmp_path, sealed_donor_present):
    from moonglade import gallery as _g
    _dress_role_pack()
    pack_before = branding_mod._container_path().read_bytes()
    page = logged_in_page(**DESKTOP)
    sent = []
    page.on("request", lambda r: sent.append((r.method, r.url)) if "/api/branding/role" in r.url else None)
    _visit(page, "/")
    _settle(page)
    _open_roles_section(page)

    # four rows, in the order you meet them, 52 px each, with their images at 34 px
    assert page.locator(".mgcp-rl-name > div:first-child").all_inner_texts() == _ROLE_NAMES
    geo = page.evaluate("""() => [...document.querySelectorAll('.mgcp-rl-row')].map(r => ({
        h: Math.round(r.getBoundingClientRect().height),
        art: [...r.querySelectorAll('.mgcp-rl-art')].map(a => Math.round(a.getBoundingClientRect().width))}))""")
    assert [len(r["art"]) for r in geo] == [1, 4, 2, 2]
    assert all(r["h"] == 52 for r in geo), geo
    assert all(w == 34 for r in geo for w in r["art"]), geo

    login = page.locator('.mgcp-rl[data-role="login_companion"]')
    login.locator(".mgcp-rl-ghost:has-text('Change')").click()
    page.wait_for_selector(".mgcp-rl-editor")
    assert page.locator(".mgcp-rl-spec").inner_text() == "WEBP/PNG · transparent · about square · ≥ 360 px tall · animated WebP ok"
    use = page.locator(".mgcp-rl-primary:has-text('Use this')")
    assert use.is_disabled()

    # a portrait for a companion whose pack art is about square: ticked live, refused loudly, nothing sent,
    # nothing written
    page.locator(".mgcp-rl-editor input[type=file]").set_input_files(_role_png(tmp_path / "sq.png", (600, 800)))
    page.wait_for_selector(".mgcp-rl-loud")
    ticks = page.locator(".mgcp-rl-ticks span").all_inner_texts()
    assert ticks == ["\u2713 PNG", "\u2713 transparent", "\u2715 about square (got 3:4)", "\u2713 \u2265 360 px"], ticks
    assert page.locator(".mgcp-rl-loud").inner_text() == (
        "Refused: the Login companion must be about square. This one is 3:4. Your current art is unchanged.")
    assert use.is_disabled()
    assert not [s for s in sent if s[0] == "POST"], "a refused file sends nothing: %r" % sent
    assert not branding_mod._role_override_path("login_companion", "companion").exists()

    # a JPEG for a PNG role: two rules at once, in pairs
    page.locator('.mgcp-rl[data-role="power_poses"] .mgcp-rl-ghost:has-text("Change")').click()
    page.wait_for_selector('.mgcp-rl[data-role="power_poses"] .mgcp-rl-editor')
    assert page.locator(".mgcp-rl-editor").count() == 1, "one row open at a time"
    page.locator(".mgcp-rl-editor input[type=file]").set_input_files(
        _role_png(tmp_path / "flat.jpg", (300, 300), mode="RGB", fmt="JPEG"))
    page.wait_for_selector(".mgcp-rl-loud")
    assert "must be PNG (this one is JPEG) and have a transparent background (this one is opaque)" in \
        page.locator(".mgcp-rl-loud").inner_text()

    # a good one: ticks all pass, Use this opens, one POST goes, the row now wears it
    page.locator(".mgcp-rl-editor input[type=file]").set_input_files(_role_png(tmp_path / "pose.png", (300, 300)))
    page.wait_for_function("() => !document.querySelector('.mgcp-rl-primary').disabled")
    assert not page.locator(".mgcp-rl-loud").count()
    page.click(".mgcp-rl-primary:has-text('Use this')")
    page.wait_for_selector('.mgcp-rl[data-role="power_poses"] .mgcp-rl-art.yours')
    page.wait_for_selector(".mgcp-rl-editor", state="detached")
    assert [s[0] for s in sent if s[0] == "POST"] == ["POST"], sent
    poses = page.locator('.mgcp-rl[data-role="power_poses"]')
    assert "1 of 2 yours" in poses.inner_text()
    assert branding_mod._role_override_path("power_poses", "restart").is_file()
    served = page.request.get("/branding/mascots/nel_restart.png")
    assert served.status == 200 and served.body() == branding_mod._role_override_path("power_poses", "restart").read_bytes()

    # default -> yours on a single-image row, and the one-time ask
    login.locator(".mgcp-rl-ghost:has-text('Change')").click()
    page.wait_for_selector('.mgcp-rl[data-role="login_companion"] .mgcp-rl-editor')
    page.locator(".mgcp-rl-editor input[type=file]").set_input_files(_role_png(tmp_path / "me.png", (500, 490)))
    page.wait_for_function("() => !document.querySelector('.mgcp-rl-primary').disabled")
    page.click(".mgcp-rl-primary:has-text('Use this')")
    page.wait_for_selector('.mgcp-rl[data-role="login_companion"] .mgcp-rl-art.def')
    # The ask opens DURING this row's own fold (its .35 s exit, BrandRoles.jsx's fold()): the
    # default picture is there the moment the save lands, and the fold's end used to drop every
    # ask on the row, even one opened after the fold began -- after the next click on a quiet
    # machine, between the two clicks below on a loaded one (the xdist run). A page-side timer
    # queued now fires after the fold's own, so this looks once the fold is over, on any machine.
    login.locator("button.mgcp-rl-art.def").click()
    page.evaluate("() => new Promise((done) => setTimeout(done, 500))")
    ask = page.locator(".mgcp-rl-ask")
    assert ask.count() == 1, "the login companion's fold dropped the ask opened during it"
    sizes = page.evaluate("""() => [...document.querySelectorAll('.mgcp-rl[data-role="login_companion"] .mgcp-rl-row .mgcp-rl-art')]
        .map(a => ({w: Math.round(a.getBoundingClientRect().width), cls: a.className}))""")
    assert [s["w"] for s in sizes] == [28, 34]
    assert "def" in sizes[0]["cls"] and "yours" in sizes[1]["cls"]
    page.mouse.move(0, 0)   # off the default picture just clicked: its :hover reads .8, not its resting .45
    assert page.evaluate("() => getComputedStyle(document.querySelector('.mgcp-rl-art.def')).opacity") == "0.45"
    assert ask.inner_text().startswith("Go back to the default Login companion?\nYour image is removed from this install.")
    ask.locator("button:has-text('Keep mine')").click()
    assert branding_mod._role_override_path("login_companion", "companion").is_file(), "Keep mine changes nothing"
    login.locator("button.mgcp-rl-art.def").click()
    page.locator(".mgcp-rl-ask button:has-text('Use default')").click()
    page.wait_for_selector('.mgcp-rl[data-role="login_companion"] .mgcp-rl-art.yours', state="detached")
    assert not branding_mod._role_override_path("login_companion", "companion").exists()
    assert branding_mod._container_path().read_bytes() == pack_before, "the pack is never touched"

    # fail-soft: a stored override that will not decode -> the default is shown and the row says so
    branding_mod._role_override_path("power_poses", "restart").write_bytes(b"not a picture")
    page.reload()
    _settle(page)
    _open_roles_section(page)
    assert page.locator(".mgcp-rl-note").all_inner_texts() == ["Your file couldn't be read; showing the default."]
    served = page.request.get("/branding/mascots/nel_restart.png")
    assert served.status == 200 and served.body() != b"not a picture"


def test_the_login_companion_editor_accepts_an_animated_webp_and_refuses_a_moving_png_elsewhere(
        logged_in_page, tmp_path, sealed_donor_present):
    """The pack's own login companion is an animated WebP, so the editor must tick one as acceptable
    ("animated" shown, Use this open) and upload it kept animated; an animated file for a role that
    allows only stills is refused on the device, in the same words as the server's."""
    from moonglade import gallery as _g
    from PIL import Image, ImageDraw

    def disc(size, tint):
        im = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((size[0] * .1, size[1] * .1, size[0] * .9, size[1] * .9), fill=tint + (255,))
        return im

    def anim(path, size, fmt):
        frames = [disc(size, (60 * i + 40, 80, 200)) for i in range(3)]
        extra = {"lossless": True} if fmt == "WEBP" else {}
        frames[0].save(path, format=fmt, save_all=True, append_images=frames[1:], duration=80, loop=0, **extra)
        return str(path)

    _dress_role_pack()
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _settle(page)
    _open_roles_section(page)
    login = page.locator('.mgcp-rl[data-role="login_companion"]')
    login.locator(".mgcp-rl-ghost:has-text('Change')").click()
    page.wait_for_selector('.mgcp-rl[data-role="login_companion"] .mgcp-rl-editor')
    page.locator(".mgcp-rl-editor input[type=file]").set_input_files(anim(tmp_path / "me.webp", (500, 490), "WEBP"))
    page.wait_for_function("() => !document.querySelector('.mgcp-rl-primary').disabled")
    assert page.locator(".mgcp-rl-ticks span").all_inner_texts() == [
        "\u2713 WEBP", "\u2713 transparent", "\u2713 animated", "\u2713 about square", "\u2713 \u2265 360 px"]
    page.click(".mgcp-rl-primary:has-text('Use this')")
    page.wait_for_selector('.mgcp-rl[data-role="login_companion"] .mgcp-rl-art.yours')
    with Image.open(branding_mod._role_override_path("login_companion", "companion")) as im:
        assert im.format == "WEBP" and im.is_animated, "the companion stayed animated"

    page.locator('.mgcp-rl[data-role="power_poses"] .mgcp-rl-ghost:has-text("Change")').click()
    page.wait_for_selector('.mgcp-rl[data-role="power_poses"] .mgcp-rl-editor')
    # The login companion's row is still folding (its .35 s exit, BrandRoles.jsx's fold()) when
    # this one opens, and its close at the end of that exit used to close WHICHEVER row was open:
    # this editor, the moment the fold ended -- after the checks below on a quiet machine, in
    # the middle of them on a loaded one (the xdist run). A page-side timer queued now fires
    # after the fold's own, so this looks once the fold is over, on any machine.
    page.evaluate("() => new Promise((done) => setTimeout(done, 500))")
    assert page.locator('.mgcp-rl[data-role="power_poses"] .mgcp-rl-editor').count() == 1, (
        "the login companion's fold closed the power poses editor opened during it")
    page.locator(".mgcp-rl-editor input[type=file]").set_input_files(anim(tmp_path / "moving.png", (300, 300), "PNG"))
    page.wait_for_selector(".mgcp-rl-loud")
    assert page.locator(".mgcp-rl-loud").inner_text() == (
        "Refused: the Power poses must be a still picture. This one is animated. Your current art is unchanged.")
    assert page.locator(".mgcp-rl-primary:has-text('Use this')").is_disabled()
    assert not branding_mod._role_override_path("power_poses", "restart").exists()


def test_the_phones_use_default_is_off_when_the_pack_has_no_default_to_go_back_to(
        logged_in_page, tmp_path, sealed_donor_present):
    """No pack art beside this install (the container carries only the roster): an overridden role's
    file is the only copy, so the phone's Use default stays disabled, as the desktop shows no
    dimmed default to tap."""
    page = logged_in_page(width=390, height=844, device_scale_factor=1, is_mobile=True, has_touch=True)
    _visit(page, "/")
    _settle(page)
    _dismiss_any_achievement_toast(page)
    page.click('button:has-text("Control")')
    _ctm_section(page, "This phone")   # the Branding tile lives in This phone (look pick B, 2026-11-19)
    page.wait_for_selector(".mgcp-tile.click")
    page.locator('.mgcp-tile.click:has-text("Branding")').click()
    page.wait_for_selector(".mgcp-brandgrid")
    page.click('.mgcp-brandnav:has-text("Roles")')
    page.wait_for_selector(".mgcp-rlm-row")
    page.locator(".mgcp-rlm-row", has_text="Reward icons").click()
    page.wait_for_selector(".mgcp-rlm-screen")
    page.locator(".mgcp-rlm-screen input[type=file]").set_input_files(_role_png(tmp_path / "ok.png", (128, 128)))
    page.wait_for_function("() => document.querySelector('.mgcp-rlm-pair .mgcp-rl-art.yours')")
    use_default = page.locator(".mgcp-rlm-btns button:has-text('Use default')")
    assert use_default.is_disabled(), "an overridden image with no pack default cannot be restored"
    assert page.locator(".mgcp-rlm-pair .mgcp-rl-art.def").count() == 0, "and shows no default beside yours"


def test_the_phone_branding_roles_push_a_role_screen_with_44_px_controls(
        logged_in_page, tmp_path, sealed_donor_present):
    _dress_role_pack()
    page = logged_in_page(width=390, height=844, device_scale_factor=1, is_mobile=True, has_touch=True)
    sent = []
    page.on("request", lambda r: sent.append(r.url) if r.method == "POST" and "/api/branding/role" in r.url else None)
    _visit(page, "/")
    _settle(page)
    _dismiss_any_achievement_toast(page)
    page.click('button:has-text("Control")')
    _ctm_section(page, "This phone")   # the Branding tile lives in This phone (look pick B, 2026-11-19)
    page.wait_for_selector(".mgcp-tile.click")
    page.locator('.mgcp-tile.click:has-text("Branding")').click()
    page.wait_for_selector(".mgcp-brandgrid")
    page.click('.mgcp-brandnav:has-text("Roles")')
    page.wait_for_selector(".mgcp-rlm-row")
    rows =page.evaluate("""() => [...document.querySelectorAll('.mgcp-rlm-row')].map(r => ({
        name: r.querySelector('.mgcp-rl-name > div').textContent,
        state: r.querySelectorAll('.mgcp-rl-name > div')[1].textContent,
        h: Math.round(r.getBoundingClientRect().height),
        art: Math.round(r.querySelector('.mgcp-rl-art').getBoundingClientRect().width)}))""")
    assert [r["name"] for r in rows] == _ROLE_NAMES
    assert all(r["state"] == "default" and r["art"] == 28 and r["h"] >= 52 for r in rows), rows

    page.locator(".mgcp-rlm-row", has_text="Reward icons").click()
    page.wait_for_selector(".mgcp-rlm-screen")
    # a multi-image role gets a segment control, one segment per image
    assert page.locator(".mgcp-rlm-seg .mgcp-rl-tab").all_inner_texts() == ["Claim", "Gift"]
    assert page.locator(".mgcp-rl-spec").inner_text() == "PNG · transparent · about square · ≥ 64 px"
    heights = page.evaluate("() => [...document.querySelectorAll('.mgcp-rlm-btns button')].map(b => Math.round(b.getBoundingClientRect().height))")
    assert heights == [44, 44], heights
    assert page.locator(".mgcp-rlm-btns button:has-text('Use default')").is_disabled()

    page.locator(".mgcp-rlm-screen input[type=file]").set_input_files(_role_png(tmp_path / "wide.png", (200, 100)))
    page.wait_for_selector(".mgcp-rl-loud")
    assert page.locator(".mgcp-rl-loud").inner_text() == (
        "Refused: the Reward icons must be about square. This one is 2:1. Your current art is unchanged.")
    # a pick that fails shows the live ticks and the refusal and uploads nothing
    assert page.locator(".mgcp-rl-ticks .bad").count() == 1 and page.locator(".mgcp-rl-ticks .ok").count() == 3
    assert sent == [], "a refused pick sends nothing: %r" % sent

    # the screen draws exactly two buttons, Choose photo and Use default: no Use this on the phone
    page.locator(".mgcp-rlm-screen input[type=file]").set_input_files(_role_png(tmp_path / "ok.png", (128, 128)))
    # a pick that passes every check uploads at once: default -> yours, with nothing to press
    page.wait_for_function("() => document.querySelector('.mgcp-rlm-pair .mgcp-rl-art.yours')")
    assert len(sent) == 1, "one upload, sent by the pick itself: %r" % sent
    assert not page.locator(".mgcp-rlm-use").count()
    assert page.locator(".mgcp-rlm-screen button", has_text="Use this").count() == 0
    assert page.locator(".mgcp-rlm-btns button").all_inner_texts() == ["Choose photo", "Use default"]
    pair = page.evaluate("() => [...document.querySelectorAll('.mgcp-rlm-pair .mgcp-rl-art')].map(a => Math.round(a.getBoundingClientRect().width))")
    assert pair == [44, 64], pair
    assert page.evaluate("() => document.documentElement.scrollWidth <= innerWidth")
    page.locator(".glm-screen-back").last.click()      # the role screen's own, over Branding's
    page.wait_for_function("() => [...document.querySelectorAll('.mgcp-rlm-row')].some(r => /1 of 2 yours/.test(r.innerText))")


# ---------------------------------------------------------------------------
# Session M: THE ONE multi-send confirm (Generate Power Tools Handoff, "$" + frame A)
# ---------------------------------------------------------------------------
# The whole road is real -- the dock's pick, the template's tint and mode row, /api/generate/plan
# pricing through core._rest_get's fake /task-price -- with PixAI faked at the seam, so nothing
# leaves the machine and no mutation can happen (gql_mutate raises). Cancel is the only way out
# taken: no POST /api/generate/run may leave the page.

def _run_harness_guards(page, monkeypatch):
    posts = []
    page.on("request", lambda req: posts.append(req.url) if (
        req.method == "POST" and "/api/generate" in req.url) else None)

    def _no_mutation(*a, **k):
        raise AssertionError("the confirm harness must never reach a mutation")
    monkeypatch.setattr(core, "gql_mutate", _no_mutation)
    return posts


def _confirm_geometry(page, root):
    return page.evaluate("""(root) => {
        const c = document.querySelector(root + ' .mgrun-confirm');
        if (!c) return null;
        const b = c.getBoundingClientRect();
        const go = c.querySelector('.mgrun-cgo');
        const g = go.getBoundingClientRect();
        const at = document.elementFromPoint(g.x + g.width / 2, g.y + g.height / 2);
        return {top: b.top, bottom: b.bottom, left: b.left, right: b.right,
                vw: innerWidth, vh: innerHeight, goHit: !!(at && (at === go || go.contains(at))),
                title: c.querySelector('.mgrun-ctitle').textContent,
                credits: c.querySelector('.mgrun-ccredits').textContent,
                cards: c.querySelector('.mgrun-ccards').textContent,
                go: go.textContent,
                cancel: c.querySelector('.mgrun-ccancel').textContent,
                creditsColor: getComputedStyle(c.querySelector('.mgrun-ccredits')).color};
    }""", root)


def test_the_dock_opens_one_confirm_for_a_run_and_cancel_sends_nothing(logged_in_page, monkeypatch):
    """Desktop 1280x900: a template prompt tints its variables and shows the Random | Matrix row;
    Generate on a Random x2 opens THE confirm with the server's own quote (5,100 each, no card),
    inside the viewport, its Go button the topmost thing at its centre; Cancel closes it and
    no /api/generate/run leaves the page."""
    _fake_unlimited_pixai(monkeypatch)
    page = logged_in_page(**DESKTOP)
    posts = _run_harness_guards(page, monkeypatch)
    _visit(page, "/")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    page.click(".mgx-gen")
    page.wait_for_selector(".mgdock")
    if not page.locator(".mgdock-modelrow").is_visible():
        page.click(".mgdock-expand")
    page.wait_for_selector(".mgdock-modelrow", state="visible")
    page.click(".mgdock-modelrow")
    page.wait_for_selector(".mfly.open .mg-card")
    page.locator(".mfly.open .mg-card").first.click()
    page.wait_for_function(
        "() => document.querySelector('.mgdock-gocol > .cost-badge').dataset.state === 'paid'")
    page.click(".mgdock-expand")                      # settings closed: the composer alone
    page.fill(".mgdock-prompt", "1girl, {silver|cobalt} hair, moonlit glade")
    page.wait_for_selector(".mgrun-toks .mgrun-tok.var")
    assert page.locator(".mgrun-tok.var").first.inner_text() == "{silver|cobalt} ·2"
    assert page.locator(".mgrun-seg button.on").first.inner_text() == "Random"
    page.locator(".mgrun-seg button:has-text('×2')").click()
    assert page.locator(".mgrun-prevrow").count() == 2
    page.wait_for_function("() => !document.querySelector('.mgdock-gocol > .mgdock-gen').disabled")
    assert "Generate 2" in page.locator(".mgdock-gocol > .mgdock-gen").inner_text()
    page.click(".mgdock-gocol > .mgdock-gen")
    page.wait_for_selector(".mgrun-confirm .mgrun-ctitle")
    _settle(page)
    geo = _confirm_geometry(page, ".mgdock")
    assert geo["title"] == "Send 2 generations?"
    assert geo["credits"] == "≈ 10,200 credits in total · 5,100 each × 2"
    assert geo["cards"] == "No free card covers this."
    assert geo["go"] == "Send 2" and geo["cancel"] == "Cancel · nothing is sent"
    assert 0 <= geo["top"] and geo["bottom"] <= geo["vh"] and geo["right"] <= geo["vw"], geo
    assert geo["goHit"], "the Go button must be the topmost thing at its own centre"
    gold = page.evaluate("""() => { const p = document.createElement('span');
        p.style.color = 'var(--gold)'; document.body.appendChild(p);
        const c = getComputedStyle(p).color; p.remove(); return c; }""")
    assert geo["creditsColor"] == gold, "the confirm's credits line is the gold spend colour"
    page.click(".mgrun-ccancel")
    page.wait_for_selector(".mgrun-confirm", state="detached")
    assert [u for u in posts if u.endswith("/api/generate/run")] == [], posts
    assert [u for u in posts if u.endswith("/api/generate/plan")], "the confirm is the server's quote"


def _dismiss_corner_toasts(page):
    """Put away every corner notice (#mg-toasts) with its own x, as a thumb would. On the phone the
    stack sits just under the top chrome (2026-11-19), so a notice the run itself raised (the update
    receipt, which stays until dismissed, or an earn) can lie over the first row of a section."""
    for _ in range(6):
        x = page.locator("#mg-toasts .mg-toast:not(.out) .mt-x")
        if not x.count():
            return
        x.first.click()
        page.wait_for_timeout(400)


def _cm_section(page, name):
    """Show one of the phone Create tab's sections (Prompt, Model, Frame, Recipes, More -- look
    pick B, 2026-11-19) by its chip, the way a thumb does."""
    page.wait_for_selector(".cm-secchips")
    page.click(".cm-secchip:has-text('%s')" % name)
    page.wait_for_selector(".cm-secchip.on:has-text('%s')" % name)
    _settle(page)


def _ctm_section(page, label):
    """Show one of the phone Control tab's sections (Jobs, Health, This phone -- look pick B,
    2026-11-19) by its segment, the way a thumb does."""
    page.wait_for_selector(".ctm-sections")
    page.click(".ctm-sections .cm-segbtn:has-text('%s')" % label)
    page.wait_for_selector(".ctm-sections .cm-segbtn.on:has-text('%s')" % label)
    _settle(page)


def test_the_phone_create_tab_confirms_a_batch_before_it_sends(logged_in_page, monkeypatch):
    """Phone 390x844: a plain batch x2 on the Create tab opens the same confirm (one task of 2
    images at the server's price), on screen and tappable; Cancel sends nothing."""
    _fake_unlimited_pixai(monkeypatch)
    page = logged_in_page(**PHONE)
    posts = _run_harness_guards(page, monkeypatch)
    _visit(page, "/")
    _settle(page)
    page.click("button:has-text('Create')")
    # Create is in sections since the 2026-11-19 layout (look pick B): the model row is in Model,
    # the prompt in Prompt and the Advanced door in More; Generate is in the pinned bar on all three
    _cm_section(page, "Model")
    page.click(".cm-modelrow")
    page.wait_for_selector(".mfly.open .mg-card")
    page.locator(".mfly.open .mg-card").first.click()
    page.wait_for_function("() => !document.querySelector('.mfly.open')", timeout=5000)
    _cm_section(page, "Prompt")
    page.fill("textarea.cm-ta", "1girl, moonlit glade")
    _cm_section(page, "More")
    page.click(".cm-advrow")
    page.wait_for_selector(".glm-screen .cm-chip")
    page.locator(".glm-screen .cm-chiprow").filter(has_text="4").locator("button:has-text('2')").last.click()
    page.click(".glm-screen-back")
    page.wait_for_selector(".glm-screen", state="detached")
    page.wait_for_function("() => { const b = document.querySelector('.cm-generate'); return b && !b.disabled; }")
    assert "Generate 2" in page.locator(".cm-generate").inner_text()
    page.click(".cm-generate")
    page.wait_for_selector(".mgrun-confirm .mgrun-ctitle")
    page.locator(".mgrun-confirm").scroll_into_view_if_needed()
    _settle(page)
    geo = _confirm_geometry(page, "body")
    assert geo["title"] == "Send 2 generations?"
    assert geo["credits"] == "≈ 5,100 credits in total · one task of 2 images"
    assert 0 <= geo["left"] and geo["right"] <= geo["vw"], geo
    assert 0 <= geo["top"] and geo["bottom"] <= geo["vh"], geo
    assert geo["goHit"], "the Go button must be tappable on the phone"
    page.click(".mgrun-ccancel")
    page.wait_for_selector(".mgrun-confirm", state="detached")
    assert [u for u in posts if u.endswith("/api/generate/run")] == [], posts

# ---------------------------------------------------------------------------
# Session M, Stage B: the account-side power tools -- the default negative per family, ↺ Last,
# Presets, the quick-pick chips (desktop) and their phone copies (Generate Power Tools Handoff,
# rules M2-M4 and the Phone paragraph). Everything is seeded through the account store's own
# writer and cleaned up after (the server is shared by the module), PixAI is the fake, and
# nothing here may POST a generation or write one of the four keys by itself.
# ---------------------------------------------------------------------------

_POWER_KEYS = ("gen.quick", "gen.negatives", "gen.presets", "gen.last")
_POWER_MODEL = {"model_id": "unl-t3", "title": "Tsubaki.3", "thumb": "", "version_id": _UNL_T3,
                "model_type": "MMDIT26B_MODEL", "base_hint": ""}


def _seed_power_account(root, extra_models=0):
    from moonglade import gallery as _gallery
    models = [{"id": "unl-t3", "title": "Tsubaki.3", "thumb": "", "type": "MMDIT26B_MODEL", "hint": ""}]
    favs = [{"id": "fav-%d" % i, "title": "Fav model %d" % i, "thumb": "", "type": "SDXL_MODEL", "hint": ""}
            for i in range(extra_models)]
    account_prefs_mod.account_prefs_update(root, _USERNAME, set_={
        "gen.quick": {
            "models": {"recent": models, "fav": favs},
            "loras": {"recent": [{"id": "l-glade", "title": "Glade light", "thumb": "", "base": "SDXL_MODEL"},
                                 {"id": "l-moon", "title": "Moonstalker", "thumb": "", "base": "MMDIT26B_MODEL"}],
                      "fav": []},
            "weights": {"l-glade": 0.6, "l-moon": 0.7}},
        "gen.negatives": {"DiT": "lowres, bad hands, watermark"},
        "gen.presets": [{"name": "Portraits", "model": _POWER_MODEL, "loras": [],
                         "prompt": "1girl, {silver|cobalt} hair, portrait", "negative": "lowres",
                         "count": 2, "varMode": "random", "steps": "", "cfg": ""},
                        # a preset whose model PixAI no longer lists: it fills the rest and says so
                        {"name": "Ghost", "model": dict(_POWER_MODEL, model_id="gone-model", title="Gone Mix"),
                         "loras": [], "prompt": "ghost prompt", "negative": "", "count": 1,
                         "varMode": "random", "steps": "", "cfg": ""}],
        "gen.last": {"model": _POWER_MODEL, "loras": [], "prompt": "the last successful prompt",
                     "negative": "lowres, text", "count": 1, "seed": "4242", "steps": "", "cfg": ""},
    })


def _clear_power_account(root):
    from moonglade import gallery as _gallery
    account_prefs_mod.account_prefs_update(root, _USERNAME, unset=list(_POWER_KEYS))


def _power_writes(seen):
    """Every account-store write in `seen` (POST bodies to /api/account/prefs) that names one of
    the four power keys."""
    return [b for b in seen if any('"' + k + '"' in b for k in _POWER_KEYS)]


def test_the_dock_keeps_a_default_negative_last_presets_and_quick_picks_on_the_account(
        logged_in_page, render_server, monkeypatch):
    """Desktop 1280x900. Opening the dock writes none of the four keys. The MODELS row shows the
    seeded recent model and the LORAS row a LoRA for another family, dimmed with its reason. A
    model chip switches the model and, the negative being empty, fills the family's default
    ("★ Default · DiT"); a negative typed by hand survives another switch. ↺ Last fills the prompt
    and the seed; a preset fills its template and leaves the seed; the Presets popover is on
    screen. Nothing writes an account key and nothing is POSTed to /api/generate*."""
    _fake_unlimited_pixai(monkeypatch)
    _seed_power_account(render_server.root)
    try:
        page = logged_in_page(**DESKTOP)
        posts, prefs_posts = _run_harness_guards(page, monkeypatch), []
        page.on("request", lambda req: prefs_posts.append(req.post_data or "") if (
            req.method == "POST" and req.url.endswith("/api/account/prefs")) else None)
        _visit(page, "/")
        _dismiss_any_achievement_toast(page)
        _settle(page)
        page.click(".mgx-gen")
        page.wait_for_selector(".mgdock")
        page.wait_for_selector(".mgpow-rows .mgpow-chip")
        _settle(page)
        assert _power_writes(prefs_posts) == [], "opening the dock must write nothing"
        assert page.locator(".mgpow-btn.last").is_enabled(), "a stored last send enables ↺ Last"
        models = page.locator(".mgpow-row:has(.mgpow-rowlbl:has-text('MODELS')) .mgpow-chip").all_inner_texts()
        assert models == ["Tsubaki.3", "+ more"], models
        glade = page.locator(".mgpow-row:has(.mgpow-rowlbl:has-text('LORAS')) .mgpow-chip:has-text('Glade light')")
        assert glade.inner_text() == "Glade light 0.6"

        page.click(".mgpow-row:has(.mgpow-rowlbl:has-text('MODELS')) .mgpow-chip:has-text('Tsubaki.3')")
        page.wait_for_function(
            "() => document.querySelector('.mgdock-modelchip').innerText.includes('Tsubaki.3')")
        page.click(".mgdock-expand")
        page.wait_for_selector(".mgdock-neg")
        neg = page.locator(".mgdock-neg").first
        assert neg.input_value() == "lowres, bad hands, watermark", "the empty field takes the family default"
        assert page.inner_text(".mgpow-default") == "★ Default · DiT"
        assert "Started with your DiT default negative" in page.inner_text(".mgpow-note")
        assert glade.get_attribute("aria-disabled") == "true", "a LoRA for another family is dimmed"
        assert "dim" in glade.get_attribute("class")
        assert glade.get_attribute("title") == "For SDXL models; Tsubaki.3 is DiT.3"
        neg.fill("my own negative")
        assert page.inner_text(".mgpow-default") == "☆ Set as default"
        page.click(".mgdock-expand")

        page.click(".mgpow-btn:has-text('Presets')")
        page.wait_for_selector(".mgpow-pop")
        _settle(page)
        geo = page.evaluate("""() => { const r = document.querySelector('.mgpow-pop').getBoundingClientRect();
            const d = document.querySelector('.mgdock').getBoundingClientRect();
            return {l: r.left, t: r.top, r: r.right, b: r.bottom, vw: innerWidth, vh: innerHeight,
                    dl: d.left, dt: d.top, dr: d.right, db: d.bottom}; }""")
        assert 0 <= geo["l"] and geo["r"] <= geo["vw"] and 0 <= geo["t"] and geo["b"] <= geo["vh"], geo
        assert geo["t"] >= geo["dt"] and geo["b"] <= geo["db"], "the popover is inside the dock, not clipped by it"
        page.click(".mgpow-name:has-text('Portraits')")
        page.wait_for_function("() => document.querySelector('.mgdock-prompt').value.includes('{silver|cobalt}')")
        assert "Filled from preset “Portraits”" in page.inner_text(".mgpow-note")
        assert page.locator(".mgrun-seg button.on").nth(1).inner_text() == "×2"
        page.click(".mgpow-btn:has-text('Presets')")
        page.click(".mgpow-name:has-text('Ghost')")
        page.wait_for_function("() => document.querySelector('.mgdock-prompt').value === 'ghost prompt'")
        assert "no longer available" in page.inner_text(".mgpow-note"), "a preset's missing model is said, not hidden"
        assert "Tsubaki.3" in page.inner_text(".mgdock-modelchip"), "the model that was there stays"
        page.click(".mgpow-btn.last")
        page.wait_for_function("() => document.querySelector('.mgdock-prompt').value === 'the last successful prompt'")
        page.click(".mgdock-expand")
        page.wait_for_selector(".mgdock-seed")
        assert page.input_value(".mgdock-seed") == "4242", "↺ Last brings the seed back; a preset never does"
        assert "Filled from your last send" in page.inner_text(".mgpow-note")
        assert [u for u in posts if "/api/generate" in u and not u.endswith("/plan")] == [], posts
        assert _power_writes(prefs_posts) == [], "no click here saves anything"
    finally:
        _clear_power_account(render_server.root)


def test_the_phone_create_tab_has_last_presets_quick_picks_and_no_matrix_setup(
        logged_in_page, render_server, monkeypatch):
    """Phone 390x844. ↺ Last and Presets are two chips in one row with { } and Lists under the
    prompt (the Prompt section, look pick B, 2026-11-19); the quick picks are ONE scrolling row of
    36 px chips (the Model section); Presets opens a sheet on screen; the { } key inserts a variable
    and Lists opens the lists sheet; a template prompt shows the tint and Random's row WITHOUT a
    Matrix switch; Create -> More -> Advanced carries the default negative row."""
    _fake_unlimited_pixai(monkeypatch)
    _seed_power_account(render_server.root, extra_models=5)
    try:
        page = logged_in_page(**PHONE)
        posts, prefs_posts = _run_harness_guards(page, monkeypatch), []
        page.on("request", lambda req: prefs_posts.append(req.post_data or "") if (
            req.method == "POST" and req.url.endswith("/api/account/prefs")) else None)
        _visit(page, "/")
        _settle(page)
        page.click("button:has-text('Create')")
        page.wait_for_selector(".pm-chips")
        _settle(page)
        assert _power_writes(prefs_posts) == []
        tools = page.evaluate("""() => {
            const row = document.querySelector('.cm-prompttools');
            const ta = document.querySelector('textarea.cm-ta').getBoundingClientRect().bottom;
            const tops = [...row.querySelectorAll('.pm-chip, .pm-key')].map(x => Math.round(x.getBoundingClientRect().top));
            return {under: row.getBoundingClientRect().top >= ta, oneRow: new Set(tops).size === 1,
                    labels: [...row.querySelectorAll('.pm-chip, .pm-key')].map(x => x.innerText)};
        }""")
        assert tools["under"] and tools["oneRow"], tools
        assert [x.replace("↺ ", "") for x in tools["labels"]] == ["Last", "Presets", "{ }", "Lists"], tools
        _cm_section(page, "Model")
        page.wait_for_selector(".pm-quick .pm-chip")
        chips = page.evaluate("""() => {
            const q = document.querySelector('.pm-quick');
            const c = [...q.querySelectorAll('.pm-chip')];
            return {h: c.map(x => Math.round(x.getBoundingClientRect().height)),
                    ox: getComputedStyle(q).overflowX, sw: q.scrollWidth, cw: q.clientWidth, n: c.length};
        }""")
        assert set(chips["h"]) == {36}, chips
        assert chips["ox"] == "auto" and chips["sw"] > chips["cw"], "one row that scrolls sideways: %r" % chips
        _cm_section(page, "Prompt")
        page.click(".pm-chip:has-text('Presets')")
        page.wait_for_selector(".glm-sheet .mgpow-panel")
        _settle(page)
        sheet = page.evaluate("""() => { const r = document.querySelector('.glm-sheet').getBoundingClientRect();
            const b = document.querySelector('.glm-sheet .mgpow-savebtn').getBoundingClientRect();
            const at = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
            return {l: r.left, r: r.right, t: r.top, b: r.bottom, vw: innerWidth, vh: innerHeight,
                    hit: !!(at && at.closest('.mgpow-savebtn')), names: [...document.querySelectorAll('.mgpow-name')].map(x => x.innerText)}; }""")
        assert sheet["names"] == ["Portraits", "Ghost"] and sheet["l"] >= 0 and sheet["r"] <= sheet["vw"] and sheet["b"] <= sheet["vh"], sheet
        page.click(".glm-scrim")
        page.wait_for_selector(".glm-sheet", state="detached")

        _cm_section(page, "Model")
        page.click(".pm-quick .pm-chip:has-text('Tsubaki.3')")
        page.wait_for_function("() => document.querySelector('.cm-modelname') && document.querySelector('.cm-modelname').innerText.includes('Tsubaki.3')")
        _cm_section(page, "Prompt")
        page.fill("textarea.cm-ta", "1girl")
        page.click(".pm-key")
        assert page.input_value("textarea.cm-ta") == "1girl{a|b}", "the { } key inserts a variable at the caret"
        # The key then selects "a|b" from a setTimeout(0) (PowerMobile.jsx PromptTools.insert), so
        # the next keystrokes replace it. A fill that lands before that timer runs has its
        # select-all undone by it and replaces only "a|b" (the CI failure artifact read
        # "1girl{1girl, {silver|cobalt} hair}", a nested brace). Wait for the selection.
        page.wait_for_function("() => { const t = document.querySelector('textarea.cm-ta');"
                               " return t.selectionStart === 6 && t.selectionEnd === 9; }")
        page.fill("textarea.cm-ta", "1girl, {silver|cobalt} hair")
        page.wait_for_selector(".mgrun-toks .mgrun-tok.var")
        row = page.locator(".mgrun-moderow.phone")
        assert row.count() == 1
        assert "Matrix" not in row.inner_text(), "setting up a Matrix is desktop-only"
        assert page.locator(".mgrun-tok.var").first.inner_text() == "{silver|cobalt} ·2"
        page.click(".pm-tools .pm-chip:has-text('Lists')")
        page.wait_for_selector(".glm-sheet .mgrun-sheet")
        page.click(".glm-scrim")
        page.wait_for_selector(".glm-sheet", state="detached")

        _cm_section(page, "More")
        _dismiss_corner_toasts(page)   # the Advanced row is the More section's first row
        page.click(".cm-advrow")
        page.wait_for_selector(".glm-screen .cm-subhead")
        default = page.locator(".glm-screen .pm-tools .mgpow-default")
        default.scroll_into_view_if_needed()
        assert default.inner_text() == "★ Default · DiT"
        assert page.locator(".glm-screen textarea.cm-ta").last.input_value() == "lowres, bad hands, watermark"
        assert [u for u in posts if "/api/generate" in u and not u.endswith("/plan")] == [], posts
        assert _power_writes(prefs_posts) == []
    finally:
        _clear_power_account(render_server.root)


class _MatrixFixture:
    """A stored 2 x 3 matrix run in the module's shared install: its Runs-store rows, its job
    events (every finished cell shows catalog row 100's picture), and -- so a picture's record
    knows the run -- task id 9100000000000001 on catalog row 100. `undo()` puts every file back."""

    def __init__(self, root):
        import sqlite3
        import time
        from moonglade import runs
        self.root = root
        self.db = root / "catalog.db"
        self.run_id = "b" * 32
        self.tid = "9100000000000001"
        self.jobs_path = moonglade_paths.records_path(root, "jobs.jsonl")
        self.jobs_before = self.jobs_path.read_bytes() if self.jobs_path.exists() else None
        con = sqlite3.connect(str(self.db))
        try:
            con.execute("UPDATE catalog SET task_id=? WHERE media_id='100'", (self.tid,))
            con.commit()
        finally:
            con.close()
        store = runs.RunsStore(root)
        self.axes = [{"token": "{silver|cobalt}", "values": ["silver", "cobalt"]},
                     {"token": "{kneeling|looking back|turning}", "values": ["kneeling", "looking back", "turning"]}]
        store.reserve(self.run_id, _USERNAME, mode="matrix",
                      template="1girl, {silver|cobalt} hair, {kneeling|looking back|turning}",
                      var_mode="matrix", run_seed=1, dock_seed="", count=6, jobs_n=6, axes=self.axes, payload={},
                      each_cost=1600, covered=0, ack_total=9600, status="sent")
        self.cells = []
        for i in range(6):
            h, p = self.axes[0]["values"][i // 3], self.axes[1]["values"][i % 3]
            refused = i == 4
            cid = self.tid if i == 0 else str(9100000000000010 + i)
            self.cells.append(dict(
                cell=i, task_id=None if refused else cid, prompt="1girl, %s hair, %s" % (h, p),
                vars=[{"token": self.axes[0]["token"], "value": h}, {"token": self.axes[1]["token"], "value": p}],
                seed=None, batch=1, no_card=1, card=0, expected=1600,
                state="refused" if refused else "sent", error="PixAI refused this one" if refused else None,
                request=None if refused else {"modelId": _UNL_T3, "prompts": "1girl, %s hair, %s" % (h, p),
                                              "batchSize": 1}))
        store.put_jobs(self.run_id, self.cells)
        for c in self.cells:
            if c["task_id"]:
                jobs_mod.append_job_event(root, c["task_id"], status="done", type="generate", label="Matrix",
                                      media_ids=["100"], count=1, run=self.run_id, cell=c["cell"],
                                      run_mode="matrix", source="web", started_at=time.time() - 30)

    def undo(self):
        import sqlite3
        con = sqlite3.connect(str(self.db))
        try:
            con.execute("UPDATE catalog SET task_id='' WHERE media_id='100'")
            con.commit()
        finally:
            con.close()
        c2 = sqlite3.connect(str(moonglade_paths.records_path(self.root, "runs.db")))
        try:
            c2.execute("DELETE FROM run_jobs WHERE run_id=?", (self.run_id,))
            c2.execute("DELETE FROM runs WHERE run_id=?", (self.run_id,))
            c2.commit()
        finally:
            c2.close()
        if self.jobs_before is None:
            if self.jobs_path.exists():
                self.jobs_path.unlink()
        else:
            self.jobs_path.write_bytes(self.jobs_before)


def test_the_phone_opens_a_matrix_as_a_grid_and_inspects_the_request_from_the_details_menu(
        logged_in_page, render_server, monkeypatch):
    """Phone 390x844, Image Details of a picture that is a cell of a stored matrix run: the ⋯ chip
    opens a sheet with Inspect the request (Copy JSON only, no CLI tab, no secrets) and View this
    matrix as a grid -- the last axis across, the rest down, a cell that was refused drawn as a
    peach held tile, every cell on screen or reachable by scrolling. Nothing is written."""
    fx = _MatrixFixture(render_server.root)
    posts = []
    try:
        page = logged_in_page(**PHONE)
        page.on("request", lambda req: posts.append(req.url) if req.method == "POST" else None)
        _visit(page, "/")
        page.wait_for_selector(".glm-tile", timeout=10_000)
        _freeze_motion(page)
        page.click('.glm-tile:has-text("harness prompt")')
        page.wait_for_selector(".lbm-root", timeout=10_000)
        page.click('.lbm-root button:has-text("Details"), .lbm-root a:has-text("Details")')
        page.wait_for_selector(".idm-root .idm-chiprow", timeout=10_000)
        page.wait_for_selector(".idm-chip[aria-label='More']")
        page.click(".idm-chip[aria-label='More']")
        page.wait_for_selector(".glm-sheet button:has-text('Inspect the request')")
        page.click(".glm-sheet button:has-text('Inspect the request')")
        page.wait_for_selector(".mgrun-insp .mgrun-inspbody")
        # A run's image job rides the create door since 3.22 S3-image, so the Inspector names
        # PixAI's REST operation (gen_road.request_record).
        page.wait_for_function("() => document.querySelector('.mgrun-inspbody').innerText.includes('task.createTask')")
        assert page.locator(".mgrun-inspbtn").count() == 0, "the phone's Inspect is Copy JSON only: no CLI tab"
        assert page.inner_text(".mgrun-copy") == "Copy JSON"
        body = page.inner_text(".mgrun-inspbody")
        assert "sk-render-harness-fake" not in body and "csrf" not in body.lower()
        page.click(".glm-scrim")
        page.wait_for_selector(".glm-sheet", state="detached")
        page.click(".idm-chip[aria-label='More']")
        page.click(".glm-sheet button:has-text('View this matrix as a grid')")
        page.wait_for_selector(".pm-grid .pm-cell")
        _settle(page)
        grid = page.evaluate("""() => {
            const g = document.querySelector('.pm-grid');
            const cells = [...g.querySelectorAll('.pm-cell')];
            const cols = getComputedStyle(g).gridTemplateColumns.split(' ').length - 1;
            return {n: cells.length, cols, across: [...g.querySelectorAll('.pm-axis')].map(x => x.innerText),
                    rows: [...g.querySelectorAll('.pm-rowlbl')].map(x => x.innerText),
                    held: cells.filter(c => c.classList.contains('held')).length,
                    done: cells.filter(c => c.classList.contains('done')).length,
                    right: Math.max(...cells.map(c => c.getBoundingClientRect().right)), vw: innerWidth,
                    sw: g.scrollWidth, cw: g.clientWidth};
        }""")
        assert grid["n"] == 6 and grid["cols"] == 3, grid
        assert grid["across"] == ["kneeling", "looking back", "turning"], "the last axis runs across"
        assert grid["rows"] == ["silver", "cobalt"], "the rest run down"
        assert grid["done"] == 5 and grid["held"] == 1, "a refused cell is a held tile, a finished one opens"
        assert grid["right"] <= grid["vw"] + 1 or grid["sw"] > grid["cw"], "every cell is on screen or scrolls into reach: %r" % grid
        assert [u for u in posts if "/api/generate" in u] == [], posts
    finally:
        fx.undo()


def test_the_dock_reel_draws_a_matrix_run_as_readable_aspect_true_tiles(
        logged_in_page, render_server, monkeypatch):
    """Desktop 1280x900, the reel of a stored 2 x 3 matrix run (Generate Power Tools Handoff M6, NOTES
    8): the last axis across and the rest down, every tile at least 72 px tall and the picture's own
    shape, the axis labels wrapped and whole (never clipped), the refused cell a peach held tile, the
    { } on a tile only while it is hovered, and the whole grid inside the dock."""
    _fake_unlimited_pixai(monkeypatch)
    fx = _MatrixFixture(render_server.root)
    try:
        page = logged_in_page(**DESKTOP)
        _run_harness_guards(page, monkeypatch)
        _visit(page, "/")
        _dismiss_any_achievement_toast(page)
        page.click(".mgx-gen")
        page.wait_for_selector(".mgdock .mgrun-grid .mgrun-cell")
        _settle(page)
        geo = page.evaluate("""() => {
            const g = document.querySelector('.mgdock .mgrun-grid');
            const d = document.querySelector('.mgdock').getBoundingClientRect();
            const cells = [...g.querySelectorAll('.mgrun-cell')].map(c => c.getBoundingClientRect());
            const axes = [...g.querySelectorAll('.mgrun-axis')].filter(a => a.innerText !== '…');
            const insp = g.querySelector('.mgrun-cell .mgrun-cellinsp');
            return {n: cells.length, minH: Math.min(...cells.map(c => c.height)),
                    ratio: cells[0].width / cells[0].height,
                    across: axes.map(a => a.innerText), rows: [...g.querySelectorAll('.mgrun-rowlbl')].map(x => x.innerText),
                    clipped: axes.filter(a => a.scrollHeight > a.clientHeight + 1).length,
                    held: g.querySelectorAll('.mgrun-cell.held').length, done: g.querySelectorAll('.mgrun-cell.done').length,
                    inDock: cells.every(c => c.left >= d.left && c.right <= d.right && c.top >= d.top),
                    inspOpacity: insp ? getComputedStyle(insp).opacity : null};
        }""")
        assert geo["n"] == 6 and geo["minH"] >= 72, geo
        assert abs(geo["ratio"] - 832 / 1216) < 0.03, "tiles keep the picture's shape: %r" % geo
        assert geo["across"] == ["kneeling", "looking back", "turning"] and geo["rows"] == ["silver", "cobalt"], geo
        assert geo["clipped"] == 0, "axis labels wrap to two lines instead of clipping: %r" % geo
        assert geo["held"] == 1 and geo["done"] == 5 and geo["inDock"], geo
        assert geo["inspOpacity"] == "0", "a tile's { } shows on hover, not on every tile"
        page.hover(".mgdock .mgrun-cell.done")
        _settle(page)
        assert page.evaluate("() => getComputedStyle(document.querySelector('.mgrun-cell.done .mgrun-cellinsp')).opacity") == "1"
    finally:
        fx.undo()


# ---------------------------------------------------------------------------
# Session Q, "The phone" (Phone Handoff.dc.html, Q1 / Q2 / Q3 / Q5 / Q6 / Q7): the placard, Remix and
# Send to Video, the reading feed, "new since", pull to refresh and Data saver, on a real phone-sized
# page against the real app. PixAI is never reached: every route that could go near it (the model and
# task reads a remix makes, the price quote a prefill triggers, the Sync now job a pull starts) is
# answered in the page, and each test that could spend asserts the generation POSTs stayed empty.
# ---------------------------------------------------------------------------

@pytest.fixture()
def phone_q_server(tmp_path_factory, monkeypatch):
    """An already-onboarded install with a library the phone's Session Q pieces can be measured on:
    30 pictures with real thumbnails and files, rows 0-3 one batch of four (task 9001), row 4 alone,
    row 6 a clip, newest first at 37-minute gaps. Its own server, like paged_library_server (function
    scope, so conftest's per-test branding isolation is already in force)."""
    import datetime as _dt
    import logging
    from types import SimpleNamespace

    from PIL import Image
    from werkzeug.serving import make_server

    from tests.conftest import pin_daytime_clock

    wz_log = logging.getLogger("werkzeug")
    wz_level = wz_log.level
    wz_log.setLevel(logging.ERROR)

    root = tmp_path_factory.mktemp("render-harness-phone-q")
    config_path = root / "config.json"
    monkeypatch.setenv("MOONGLADE_DISABLE_WATCH", "1")
    monkeypatch.setattr(core, "_config_path", lambda: config_path)
    monkeypatch.setattr(core, "_cfg", {})
    pin_daytime_clock(monkeypatch)
    (root / "gallery" / "thumbs").mkdir(parents=True, exist_ok=True)
    shapes = [(832, 1216), (1216, 832), (1024, 1024)]
    base = _dt.datetime(2026, 9, 28, 20, 0, 0)
    rows = []
    for i in range(30):
        w, h = shapes[i % 3]
        mid = str(500 + i)
        video = i == 6
        img = Image.new("RGB", (w, h), (60 + i * 5, 60, 140))
        img.save(root / ("q_%d.png" % i))
        th = img.copy()
        th.thumbnail((768, 768))
        th.save(root / "gallery" / "thumbs" / (mid + ".jpg"), "JPEG")
        task = "9001" if i < 4 else "9002" if i == 4 else str(9100 + i)
        rows.append({f: "" for f in CATALOG_FIELDS} | {
            "media_id": mid, "filename": ("q_%d.mp4" if video else "q_%d.png") % i,
            "is_video": "1" if video else "", "task_id": task,
            "prompt_preview": "moonwell, night market %d" % i,
            "prompt_full": "moonwell, night market %d, soft rim light, {moonlit}" % i,
            "negative_prompt": "lowres", "rating": str(3 + (i % 3)),
            "width": str(w), "height": str(h), "model_id": "4242", "model_name": "Probe Model",
            "seed": str(1000 + i), "steps": "28", "cfg_scale": "6",
            "created_at": (base - _dt.timedelta(minutes=37 * i)).strftime("%Y-%m-%dT%H:%M:%S.000Z")})
    save_catalog(root / "catalog.db", rows)
    web_accounts_mod.add_or_update_web_user(_USERNAME, _PASSWORD)
    cfg = json.loads(config_path.read_text()) if config_path.exists() else {}
    cfg["PIXAI_API_KEY"] = "sk-render-harness-fake"
    config_path.write_text(json.dumps(cfg))
    _seed_guide_seen(root)
    _telem = load_telemetry(root)
    _metrics = achievement_metrics(root / "catalog.db")
    _metrics.update(telemetry_metrics(root))
    _ach = compute_achievements(_metrics, sets=_telem.get("sets", {}))
    _today = _dt.date.today().isoformat()
    _earned = [a["id"] for a in _ach["achievements"] if a["earned"]]
    save_ach_state(root, {"seen": _earned, "earned_at": {i: _today for i in _earned}})

    server = make_server("127.0.0.1", 0, create_app(root), threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True, name="render-harness-phone-q")
    thread.start()
    try:
        yield SimpleNamespace(base_url="http://127.0.0.1:%d" % server.server_port,
                              config_path=config_path, root=root, newest_mid="500")
    finally:
        server.shutdown()
        thread.join(timeout=5)
        wz_log.setLevel(wz_level)


# A recorder for localStorage writes, installed BEFORE the app boots so "nothing writes on open" is
# measured from the first script on. Reads are not recorded (they cannot write).
_Q_WRITES_JS = """
window.__qWrites = [];
const _setItem = Storage.prototype.setItem;
Storage.prototype.setItem = function (k, v) { try { window.__qWrites.push(String(k)); } catch (e) {} return _setItem.call(this, k, v); };
"""


def _q_json(route, payload, status=200):
    route.fulfill(status=status, content_type="application/json", body=json.dumps(payload))


def _q_page(render_browser, server, monkeypatch, init=None, connection=None, touch=True, viewport=None,
            screen=None):
    """A logged-in 390x844 phone page on the Session Q server. Returns (ctx, page, seen) where `seen`
    collects [(method, url)] for every request the page makes. Nothing that could reach PixAI is left
    unanswered: the Panel's Sync now job, the model / task reads a remix makes, the price quote."""
    monkeypatch.setattr(core, "_config_path", lambda: server.config_path)
    opts = {"has_touch": True, "is_mobile": True} if touch else {}
    vp = viewport or PHONE
    if screen:                            # the physical screen window.screen reports (default: the viewport)
        opts["screen"] = {"width": screen["width"], "height": screen["height"]}
    ctx = render_browser.new_context(
        viewport={"width": vp["width"], "height": vp["height"]}, device_scale_factor=1,
        base_url=server.base_url, timezone_id="UTC", **opts)
    ctx.set_default_timeout(10_000)
    ctx.add_init_script(_Q_WRITES_JS)
    if connection:                        # a dict: this browser reports a connection of that kind
        ctx.add_init_script("Object.defineProperty(navigator, 'connection', {configurable: true, value: %s});"
                            % json.dumps(connection))
    elif connection is False:             # this browser has no Network Information API (iPhone)
        ctx.add_init_script("Object.defineProperty(navigator, 'connection', {configurable: true, value: undefined});")
    if init:
        ctx.add_init_script(init)
    page = ctx.new_page()
    seen = []
    page.on("request", lambda rq: seen.append((rq.method, rq.url)))
    _login(page)
    page.route("**/api/model-version*", lambda r: _q_json(r, {"error": "the harness has no PixAI"}))
    page.route("**/api/task-params/*", lambda r: _q_json(r, {"error": "the harness has no PixAI"}))
    page.route("**/api/video-task-params/*", lambda r: _q_json(r, {"error": "the harness has no PixAI"}))
    page.route("**/api/price*", lambda r: _q_json(r, {"error": "the harness has no PixAI"}))
    return ctx, page, seen


def _q_open(page):
    _visit(page, "/")
    page.wait_for_selector(".glm-tile")
    _dismiss_any_achievement_toast(page)
    _settle(page)


def _q_generation_posts(seen):
    return [u for (m, u) in seen if m == "POST" and (
        "/api/generate" in u or "/api/task-status" in u or "/api/jobs" in u or "/api/panel/run" in u)]


def _q_touch_drag(page, x, y0, y1, steps=10):
    """A real touch drag through the browser's own input pipeline (CDP), so the phone's touch listeners
    -- not a synthetic event -- are what run. Returns (cdp, release)."""
    cdp = page.context.new_cdp_session(page)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y0}]})
    for k in range(1, steps + 1):
        cdp.send("Input.dispatchTouchEvent", {
            "type": "touchMove", "touchPoints": [{"x": x, "y": y0 + (y1 - y0) * k / steps}]})
    return lambda: cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


_Q_PULL_STATE_JS = """() => {
  // the pushed screen's own pull when one is up (the gallery's stays mounted underneath it)
  const root = document.querySelector('.glm-screen .ptr') || document.querySelector('.ptr');
  const body = root.querySelector('.ptr-body');
  const m = new DOMMatrix(getComputedStyle(body).transform);
  const g = root.querySelector('.ptr-ind [role=progressbar]');
  return {px: m.m42, now: g ? Number(g.getAttribute('aria-valuenow')) : null,
          label: (root.querySelector('.ptr-txt') || {textContent: ''}).textContent,
          syncing: root.classList.contains('syncing')};
}"""


def test_the_phone_lightbox_wears_the_placard_and_a_sibling_tap_swaps_in_place(
        phone_q_server, render_browser, monkeypatch):
    """Q1. Between the picture and the action row: the accession stamp and the batch's sibling strip,
    the current one ringed; a sibling tap moves the viewer in place; a lone picture says 'single
    image'. The siblings are ONE batched read, never per picture."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        assert [u for (m, u) in seen if u.endswith("/api/siblings")] == [], "the grid asks for no siblings"
        page.click(".glm-tile >> nth=0")
        page.wait_for_selector(".lbm-placard")
        page.wait_for_selector(".lbm-sib")
        _settle(page)
        geo = page.evaluate("""() => {
            const q = (s) => document.querySelector(s);
            const after = (a, b) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
            const box = q('.lbm-placard').getBoundingClientRect();
            return {order: after(q('.lbm-stage'), q('.lbm-placard')) && after(q('.lbm-placard'), q('.lbm-foot')),
                    stamp: q('.lbm-placard-stamp').textContent, line: q('.lbm-placard-line').textContent,
                    sibs: document.querySelectorAll('.lbm-sib').length, on: document.querySelectorAll('.lbm-sib.on').length,
                    onAt: [...document.querySelectorAll('.lbm-sib')].findIndex((e) => e.classList.contains('on')),
                    index: q('.lbm-index').textContent, inView: box.left >= 0 && box.right <= innerWidth};
        }""")
        assert geo["order"], "the placard sits between the picture and the action row: %r" % geo
        assert re.fullmatch(r"ACC\. 2026·0928·\w{4} · 28 SEP", geo["stamp"]), geo["stamp"]
        assert geo["line"] == "siblings · batch of 4"
        assert (geo["sibs"], geo["on"], geo["onAt"], geo["index"]) == (4, 1, 0, "1"), geo
        assert geo["inView"], geo
        page.locator(".lbm-sib").nth(2).click()
        page.wait_for_function("() => document.querySelector('.lbm-index').textContent === '3'")
        assert page.evaluate("() => [...document.querySelectorAll('.lbm-sib')].findIndex((e) => e.classList.contains('on'))") == 2
        assert page.locator(".lbm-root").count() == 1, "the viewer stayed open: the swap is in place"
        # a picture alone in its task
        page.locator(".lbm-thumb").nth(4).click()
        page.wait_for_function("() => document.querySelector('.lbm-index').textContent === '5'")
        assert page.locator(".lbm-placard-line").inner_text() == "single image"
        assert page.locator(".lbm-sib").count() == 0
        assert len([u for (m, u) in seen if m == "POST" and u.endswith("/api/siblings")]) == 1, \
            "one batched read for the page, not one per picture"
    finally:
        ctx.close()


def test_the_phone_feed_is_one_edge_to_edge_picture_per_row_and_is_remembered(
        phone_q_server, render_browser, monkeypatch):
    """Q3. Grid | Feed in the gallery header; the feed is one picture per row at its true aspect,
    edge to edge, with the prompt and stars over the foot; tapping opens the Lightbox; the choice is
    saved per device -- and opening the phone writes none of the phone's saved values."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        assert [k for k in page.evaluate("window.__qWrites") if k.startswith("mg_phone_")] == [], \
            "nothing writes on open"
        assert page.locator(".glm-layout button.on").inner_text().endswith("Grid")
        page.click(".glm-layout button:has-text('Feed')")
        page.wait_for_selector(".glm-feed .glm-tile-feed")
        _settle(page)
        geo = page.evaluate("""() => {
            const body = document.querySelector('.glm-body');
            const tiles = [...document.querySelectorAll('.glm-feed .glm-tile')].slice(0, 3);
            const cap = tiles[0].querySelector('.glm-tile-cap');
            return {bodyW: body.clientWidth, tiles: tiles.map((t) => { const r = t.getBoundingClientRect();
                      return {l: r.left, w: r.width, h: r.height}; }),
                    radius: getComputedStyle(tiles[0]).borderTopLeftRadius,
                    cap: cap.textContent, capBottom: cap.getBoundingClientRect().bottom - tiles[0].getBoundingClientRect().bottom,
                    stars: cap.querySelector('.glm-tile-stars') && cap.querySelector('.glm-tile-stars').textContent};
        }""")
        for t in geo["tiles"]:
            assert abs(t["l"]) < 1 and abs(t["w"] - geo["bodyW"]) < 1.5, "edge to edge: %r" % geo
        shapes = [(832, 1216), (1216, 832), (1024, 1024)]
        for t, (w, h) in zip(geo["tiles"], shapes):
            assert abs(t["w"] / t["h"] - w / h) < 0.02, "the picture's own aspect: %r" % geo
        assert geo["radius"] == "0px"
        assert "moonwell, night market 0" in geo["cap"] and geo["stars"] == "★★★", geo
        assert abs(geo["capBottom"]) <= 1, "the prompt and stars ride the bottom edge"
        # a tap opens the Lightbox, as the grid's does
        page.locator(".glm-feed .glm-tile").nth(1).click()
        page.wait_for_selector(".lbm-root")
        assert page.locator(".lbm-index").inner_text() == "2"
        page.click(".lbm-close")
        page.wait_for_selector(".lbm-root", state="detached")
        # remembered per device
        assert page.evaluate("localStorage.getItem('mg_phone_layout')") == "feed"
        page.reload(wait_until="domcontentloaded")
        page.wait_for_selector(".glm-feed .glm-tile-feed")
        assert page.locator(".glm-layout button.on").inner_text().endswith("Feed")
        page.click(".glm-layout button:has-text('Grid')")
        page.wait_for_selector(".glm-feed", state="detached")
        assert page.evaluate("localStorage.getItem('mg_phone_layout')") == "grid"
    finally:
        ctx.close()


_Q_MARKER_JS = """
if (sessionStorage.getItem('__qSeedNext') === '1') {
  sessionStorage.removeItem('__qSeedNext');
  localStorage.setItem('mg_phone_seen', JSON.stringify({id: '504', ts: %d, at: %d}));
}
"""


def _q_marker_init():
    import datetime as _dt
    at = int(_dt.datetime(2026, 9, 28, 21, 40, tzinfo=_dt.timezone.utc).timestamp() * 1000)
    ts = int(_dt.datetime(2026, 9, 28, 17, 32, tzinfo=_dt.timezone.utc).timestamp() * 1000)
    return _Q_MARKER_JS % (ts, at)


def _q_seed_marker(page):
    """Arm the marker for the NEXT document. The login already landed on the gallery, and leaving that
    document (this test's own navigation) rightly writes a fresh marker, so the seed has to be applied
    at the start of the document the test then measures, after that write."""
    page.evaluate("sessionStorage.setItem('__qSeedNext', '1')")


def test_new_since_draws_a_rule_where_the_new_ones_end_and_newest_jumps_to_the_top(
        phone_q_server, render_browser, monkeypatch):
    """Q5. The saved 'last seen' marker names a picture four places down: 'N new since HH:MM' sits after
    the fourth tile in both layouts, there is no rule with nothing new, '↑ Newest' appears after one
    screen of scrolling and returns to the top, and the marker is written when the gallery is LEFT
    (never on open)."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch, init=_q_marker_init())
    try:
        _q_seed_marker(page)
        _q_open(page)
        page.evaluate("window.__qWrites.length = 0")
        rule = page.locator(".glm-newrule")
        assert rule.count() == 1
        assert rule.inner_text().strip() == "4 new since 21:40"
        assert page.evaluate("""() => [...document.querySelectorAll('.glm-tile, .glm-newrule')]
            .findIndex((e) => e.classList.contains('glm-newrule'))""") == 4, "the rule follows the fourth tile"
        lav = page.evaluate("() => getComputedStyle(document.querySelector('.glm-newrule span')).color")
        acc = page.evaluate("() => { const s = document.createElement('i'); s.style.color = 'var(--lavender)'; "
                            "document.body.appendChild(s); const c = getComputedStyle(s).color; s.remove(); return c; }")
        assert lav == acc, "the rule wears the lavender token"
        # both layouts
        page.click(".glm-layout button:has-text('Feed')")
        page.wait_for_selector(".glm-feed")
        assert page.evaluate("""() => [...document.querySelectorAll('.glm-feed .glm-tile, .glm-feed .glm-newrule')]
            .findIndex((e) => e.classList.contains('glm-newrule'))""") == 4
        page.click(".glm-layout button:has-text('Grid')")
        # ↑ Newest: not at the top, not within one screen, then after one
        assert page.locator(".glm-newest").count() == 0
        vh = page.evaluate("document.querySelector('.glm-body').clientHeight")
        page.evaluate("(y) => { document.querySelector('.glm-body').scrollTop = y; }", vh - 20)
        _settle(page)
        assert page.locator(".glm-newest").count() == 0, "less than one screen down: no jump"
        page.evaluate("(y) => { document.querySelector('.glm-body').scrollTop = y; }", vh + 200)
        page.wait_for_selector(".glm-newest")
        assert page.locator(".glm-newest").inner_text() == "↑ Newest · 4 new"
        box = page.evaluate("""() => { const b = document.querySelector('.glm-newest').getBoundingClientRect();
            const n = document.querySelector('.glm-nav').getBoundingClientRect();
            return {h: b.height, bottom: b.bottom, navTop: n.top, cx: b.left + b.width / 2, vw: innerWidth}; }""")
        assert box["h"] >= 44 and box["bottom"] <= box["navTop"], box
        assert abs(box["cx"] - box["vw"] / 2) < 3, "centred"
        page.click(".glm-newest")
        page.wait_for_function("() => document.querySelector('.glm-body').scrollTop === 0")
        # nothing was written by any of that; leaving the gallery writes the marker, once
        assert [k for k in page.evaluate("window.__qWrites") if k == "mg_phone_seen"] == [], \
            "looking, scrolling and jumping write no marker"
        page.click(".glm-navitem >> nth=1")
        page.wait_for_function("() => window.__qWrites.indexOf('mg_phone_seen') >= 0")
        m = json.loads(page.evaluate("localStorage.getItem('mg_phone_seen')"))
        assert m["id"] == phone_q_server.newest_mid and m["at"] > 0, m
        page.click(".glm-navitem >> nth=0")
        page.wait_for_selector(".glm-tile")
        assert page.locator(".glm-newrule").count() == 0, "with nothing new since you left, there is no rule"
    finally:
        ctx.close()


def test_a_first_visit_has_no_rule_and_a_filtered_look_never_moves_the_marker(
        phone_q_server, render_browser, monkeypatch):
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        assert page.locator(".glm-newrule").count() == 0
        # a filtered view (Videos) is not the front page: leaving it writes nothing
        page.click(".glm-bar2 .glm-metal:has-text('Videos')")
        page.wait_for_function("() => document.querySelectorAll('.glm-tile').length === 1")
        page.evaluate("window.__qWrites.length = 0")
        page.click(".glm-navitem >> nth=1")
        _settle(page)
        assert "mg_phone_seen" not in page.evaluate("window.__qWrites")
    finally:
        ctx.close()


def test_pull_to_refresh_fills_a_true_fraction_syncs_past_72_and_never_starts_off_the_top(
        phone_q_server, render_browser, monkeypatch):
    """Q6, by a real touch drag. At scroll top only; the moon's phase is the pull over the 72 px line
    (a true fraction); letting go short of the line does nothing; past it the SAME Sync now job starts
    once, the moon spins, and the page is re-read; it works under Data saver; no pull writes the
    marker. The Sync job itself is answered in the page -- PixAI is never reached."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch, init=_q_marker_init())
    runs, libs = [], []
    try:
        _q_seed_marker(page)
        _q_open(page)
        page.route("**/api/panel/run", lambda r: (runs.append(r.request.post_data), _q_json(r, {"ok": True, "action": "sync"}))[1])
        page.route("**/api/panel/status", lambda r: _q_json(r, {"status": "done", "lines": []}))
        page.route(_LIBRARY_READ, lambda r: (libs.append(r.request.url), r.continue_())[1])
        page.evaluate("window.__qWrites.length = 0")

        # short of the line: the moon follows the finger as a true fraction, release does nothing
        release = _q_touch_drag(page, 195, 300, 400)                 # 100 px of finger -> 60 px of page
        _settle(page)
        st = page.evaluate(_Q_PULL_STATE_JS)
        assert abs(st["px"] - 60) < 1, st
        assert st["now"] == round(st["px"] / 72 * 100), "the moon is a true fraction of the pull: %r" % st
        assert st["label"] == "pull to refresh" and not st["syncing"], st
        release()
        _settle(page)
        assert page.evaluate(_Q_PULL_STATE_JS)["px"] == 0
        assert runs == [] and libs == [], "letting go short of 72 px starts nothing"

        # past the line: armed, then a sync
        release = _q_touch_drag(page, 195, 300, 450)                 # 150 px of finger -> 90 px (the cap)
        _settle(page)
        st = page.evaluate(_Q_PULL_STATE_JS)
        assert st["label"] == "release to sync" and st["now"] == 100, st
        release()
        page.wait_for_function("() => !!document.querySelector('.ptr.syncing')")
        assert page.evaluate(_Q_PULL_STATE_JS)["now"] == 100, "the moon is full while it spins"
        page.wait_for_function("() => !document.querySelector('.ptr.syncing')", timeout=15_000)
        _settle(page)
        assert runs == ['{"action":"sync"}'], runs
        assert len(libs) == 1 and "page=1" in libs[0], "the page in view is re-read once: %r" % libs
        assert "mg_phone_seen" not in page.evaluate("window.__qWrites"), "a pull leaves the marker where it was"
        assert page.locator(".glm-newrule").inner_text().strip() == "4 new since 21:40"
        assert [u for (m, u) in seen if m == "POST" and "/api/generate" in u] == []

        # a drag inside a bottom sheet (it sits in the tab's scroller in the DOM) pulls nothing
        page.click(".glm-bar2 .glm-metal:has-text('Sort')")
        page.wait_for_selector(".glm-sheet")
        _settle(page)
        release = _q_touch_drag(page, 195, 640, 780)
        _settle(page)
        assert page.evaluate(_Q_PULL_STATE_JS)["px"] == 0, "the sheet is not the thing being refreshed"
        release()
        _settle(page)
        assert len(runs) == 1, runs
        page.click(".glm-scrim")
        page.wait_for_selector(".glm-sheet", state="detached")

        # a pull is an explicit request: it works under Data saver too
        page.evaluate("localStorage.setItem('mg_phone_saver', 'always'); window.dispatchEvent(new CustomEvent('mg-phone-prefs'))")
        page.wait_for_selector(".glm-saverchip")
        release = _q_touch_drag(page, 195, 300, 450)
        _settle(page)
        release()
        page.wait_for_function("() => !document.querySelector('.ptr.syncing')", timeout=15_000)
        assert len(runs) == 2, "a pull still syncs with the saver on: %r" % runs

        # not at the top: the pull does not start. Last, so that no drag at the top follows it: this
        # drag really scrolls .glm-body under the finger, and on a busy machine Chromium is still
        # settling that touch scroll when the next gesture begins -- the scroller lands 1 px off the
        # top just as it starts, and the pull rightly refuses (it never starts off the top).
        page.evaluate("document.querySelector('.glm-body').scrollTop = 400")
        _settle(page)
        release = _q_touch_drag(page, 195, 300, 450)
        _settle(page)
        st = page.evaluate(_Q_PULL_STATE_JS)
        assert st["px"] == 0 and not st["syncing"], st
        release()
    finally:
        ctx.close()


def test_a_finished_generation_waits_for_a_pull_while_the_saver_acts(
        phone_q_server, render_browser, monkeypatch):
    """Q7, 'background sync on Wi-Fi only': the phone's own page-1 refresh after a completion is a
    background read; it happens as it always did with the saver off and is held while it acts."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    libs = []
    try:
        _q_open(page)
        page.route(_LIBRARY_READ, lambda r: (libs.append(1), r.continue_())[1])
        page.evaluate("() => window.dispatchEvent(new CustomEvent('mg-gen-done'))")
        _settle(page)
        for _ in range(20):
            if libs:
                break
            page.wait_for_timeout(100)
        assert len(libs) == 1, "saver off: the completion refreshes page 1 as before"
        page.evaluate("localStorage.setItem('mg_phone_saver', 'always'); window.dispatchEvent(new CustomEvent('mg-phone-prefs'))")
        page.wait_for_selector(".glm-saverchip")
        page.evaluate("() => window.dispatchEvent(new CustomEvent('mg-gen-done'))")
        page.wait_for_timeout(800)
        assert len(libs) == 1, "saver on: the background refresh is held"
    finally:
        ctx.close()


def test_data_saver_draws_256px_thumbs_holds_full_size_for_a_tap_and_stops_autoplay(
        phone_q_server, render_browser, monkeypatch):
    """Q7. With the saver on: the header chip, 256 px thumbnails (really 256 on the wire) and the tile
    tag; a picture opens as its thumbnail behind 'Tap to load full size · size' and the full file is not
    fetched until the tap; a clip neither autoplays nor preloads. With the saver off none of it."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch,
                              init="localStorage.setItem('mg_phone_saver', 'always');")
    try:
        _q_open(page)
        page.wait_for_selector(".glm-saverchip")
        assert page.locator(".glm-saverchip").inner_text() == "◐ Saver"
        page.wait_for_function("""() => [...document.querySelectorAll('.glm-tile-img')].slice(0, 6)
            .every((i) => i.complete && i.naturalWidth > 0)""")
        thumbs = page.evaluate("""() => [...document.querySelectorAll('.glm-tile-img')].slice(0, 6).map((i) =>
            ({src: i.getAttribute('src'), w: i.naturalWidth, h: i.naturalHeight}))""")
        for t in thumbs:
            assert t["src"].endswith("?s=256") and max(t["w"], t["h"]) <= 256, t
        assert page.locator(".glm-tile-tag").first.inner_text() == "256 px"
        assert page.locator(".glm-tile-tag:has-text('paused')").count() == 1, "the clip's tile says it is paused"
        page.click(".glm-tile >> nth=0")
        page.wait_for_selector(".lbm-tapfull")
        page.wait_for_function("() => /KB|MB|\\bB\\b/.test(document.querySelector('.lbm-tapfull').textContent)")
        assert re.fullmatch(r"◐ Tap to load full size · \d+(\.\d)? (B|KB|MB)", page.locator(".lbm-tapfull").inner_text())
        assert [u for (m, u) in seen if m == "GET" and "/full/" in u] == [], "no full-size GET before the tap"
        assert any(m == "HEAD" and "/full/500" in u for (m, u) in seen), "the size came from a HEAD"
        page.click(".lbm-tapfull")
        page.wait_for_selector(".lbm-tapfull", state="detached")
        page.wait_for_function("() => document.querySelector('.lbm-hero img').getAttribute('src').indexOf('/full/500') === 0")
        # a clip
        page.locator(".lbm-thumb").nth(6).click()
        page.wait_for_selector(".lbm-hero video")
        vid = page.evaluate("""() => { const v = document.querySelector('.lbm-hero video');
            return {autoplay: v.autoplay, preload: v.getAttribute('preload'), poster: v.getAttribute('poster')}; }""")
        assert vid["autoplay"] is False and vid["preload"] == "none" and vid["poster"].endswith("?s=256"), vid
        assert page.locator(".lbm-tapfull").count() == 0, "a clip has no full-size gate"
    finally:
        ctx.close()
    # the same phone with the saver OFF: byte-identical to the phone as built
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch,
                              init="localStorage.setItem('mg_phone_saver', 'off');")
    try:
        _q_open(page)
        assert page.locator(".glm-saverchip").count() == 0 and page.locator(".glm-tile-tag").count() == 0
        assert not any("s=256" in u for (m, u) in seen if "/thumbs/" in u)
        page.click(".glm-tile >> nth=0")
        page.wait_for_selector(".lbm-hero img")
        assert page.locator(".lbm-tapfull").count() == 0
        assert page.evaluate("document.querySelector('.lbm-hero img').getAttribute('src')").startswith("/full/500")
        page.locator(".lbm-thumb").nth(6).click()
        page.wait_for_selector(".lbm-hero video")
        assert page.evaluate("document.querySelector('.lbm-hero video').autoplay") is True
    finally:
        ctx.close()


@pytest.mark.parametrize("connection,expect_on,sub", [
    ({"type": "cellular", "saveData": False}, True, "metered connection"),
    ({"saveData": True}, True, "asking to save data"),
    (None, False, "can’t tell"),
])
def test_data_saver_auto_follows_the_connection_and_says_so_where_it_cannot_tell(
        phone_q_server, render_browser, monkeypatch, connection, expect_on, sub):
    """Q7's Auto (the default). Where the Network Information API reports the type (Chrome on Android)
    Auto follows it; where it does not exist (iPhone browsers) Auto stays off and the Control row says
    so and points at Always."""
    conn = connection if connection is not None else False
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch, connection=conn)
    try:
        _q_open(page)
        assert (page.locator(".glm-saverchip").count() == 1) is expect_on
        assert [k for k in page.evaluate("window.__qWrites") if k == "mg_phone_saver"] == []
        page.click(".glm-navitem >> nth=2")
        _ctm_section(page, "This phone")   # Data saver is in This phone (look pick B, 2026-11-19)
        page.wait_for_selector(".ctm-saver")
        assert sub in page.locator(".ctm-saver-title span").inner_text()
        assert page.locator(".ctm-saver-modes button.on").inner_text() == "Auto on metered"
        if connection is None:
            assert "Always" in page.locator(".ctm-saver-title span").inner_text()
    finally:
        ctx.close()


def test_the_control_row_sets_the_saver_mode_and_a_tap_is_the_only_write(
        phone_q_server, render_browser, monkeypatch):
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        page.click(".glm-navitem >> nth=2")
        _ctm_section(page, "This phone")   # Data saver is in This phone (look pick B, 2026-11-19)
        page.wait_for_selector(".ctm-saver")
        page.locator(".ctm-saver").scroll_into_view_if_needed()
        # (tapping the tab bar LEAVES the gallery, which is when the marker is written; Control itself
        # writes neither of the two values it shows)
        assert [k for k in page.evaluate("window.__qWrites") if k in ("mg_phone_saver", "mg_phone_layout")] == [], \
            "opening Control writes nothing"
        labels = page.locator(".ctm-saver-modes button").all_inner_texts()
        assert labels == ["Off", "Auto on metered", "Always"]
        page.click(".ctm-saver-modes button:has-text('Always')")
        assert page.evaluate("localStorage.getItem('mg_phone_saver')") == "always"
        assert page.locator(".glm-saverchip").inner_text() == "◐ Saver", "the header chip follows at once"
        assert page.locator(".ctm-saver-switch").get_attribute("aria-checked") == "true"
        page.click(".ctm-saver-switch")
        assert page.evaluate("localStorage.getItem('mg_phone_saver')") == "off"
        assert page.locator(".glm-saverchip").count() == 0
        page.click(".ctm-saver-modes button:has-text('Auto on metered')")
        assert page.evaluate("localStorage.getItem('mg_phone_saver')") == "auto"
        assert set(k for k in page.evaluate("window.__qWrites") if k in ("mg_phone_saver", "mg_phone_layout")) == {"mg_phone_saver"}
        box = page.locator(".ctm-saver").bounding_box()
        assert 0 <= box["x"] and box["x"] + box["width"] <= PHONE["width"], box
    finally:
        ctx.close()


def _q_tile(page, i):
    """The grid tile of the i-th newest picture. The grid is two columns (odd / even by index), so DOM
    order is not data order; the tile is found by its own thumbnail."""
    return page.locator('.glm-tile:has(img[src*="/thumbs/%d.jpg"])' % (500 + i))


def _q_open_details(page, nth):
    _q_tile(page, nth).click()
    page.wait_for_selector(".lbm-root")
    page.click(".lbm-chip:has-text('Details')")
    page.wait_for_selector(".idm-remixrow")
    _settle(page)


def test_the_records_foot_is_reachable_and_send_to_video_opens_the_video_form_without_sending(
        phone_q_server, render_browser, monkeypatch):
    """Q2 + drift 122. Remix and Send to Video are two 44 px+ buttons in the pinned foot, inside the
    visible viewport and hit-testable; Send to Video lands on Create -> Video with this picture as the
    start frame and the 'nothing is generated' line; nothing was submitted."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        _q_open_details(page, 1)
        geo = page.evaluate("""() => {
            const out = {};
            for (const k of ['remix', 'video']) {
                const b = document.querySelector('.idm-remixbtn.' + k); const r = b.getBoundingClientRect();
                const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                out[k] = {h: r.height, bottom: r.bottom, hit: !!(at && (at === b || b.contains(at)))};
            }
            out.vh = innerHeight;
            return out;
        }""")
        for k in ("remix", "video"):
            assert geo[k]["h"] >= 44 and geo[k]["bottom"] <= geo["vh"] and geo[k]["hit"], geo
        assert page.locator(".idm-remixbtn.remix").inner_text().endswith("Remix")
        assert page.locator(".idm-remixbtn.video").inner_text().endswith("Send to Video")
        page.click(".idm-remixbtn.video")
        page.wait_for_selector(".idm-root", state="detached")
        page.wait_for_selector(".cm-handoffnote")
        assert "Nothing is generated until you press Generate" in page.locator(".cm-handoffnote").inner_text()
        assert page.locator(".cm-seg3 .cm-segbtn.on").first.inner_text() == "Video"
        page.wait_for_function("""() => { const f = document.querySelector('.cm-videohost img[src*="/thumbs/501.jpg"]');
            return !!f; }""")
        assert _q_generation_posts(seen) == [], "Send to Video only opens the form: %r" % _q_generation_posts(seen)
        # the Lightbox's To Video takes the same route
        page.click(".glm-navitem >> nth=0")
        _q_tile(page, 2).click()
        page.wait_for_selector(".lbm-root")
        page.click(".lbm-chip:has-text('To Video')")
        page.wait_for_selector(".lbm-root", state="detached")
        page.wait_for_function("() => !!document.querySelector('.cm-videohost img[src*=\"/thumbs/502.jpg\"]')")
        assert _q_generation_posts(seen) == []
    finally:
        ctx.close()


def test_remix_fills_the_image_form_with_the_recorded_prompt_or_a_runs_template_and_sends_nothing(
        phone_q_server, render_browser, monkeypatch):
    """Q2. A remix of an ordinary picture puts its RECORDED prompt in the Create tab's Image form (only what
    the S1 template rule would act on is escaped, so an ordinary {emphasis} brace stays exactly as recorded
    and the prompt re-sends byte for byte); a picture that came from a Generate power tools run restores that
    run's TEMPLATE instead. Either way the form says nothing is sent and no generation was submitted."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        _q_open_details(page, 1)
        page.click(".idm-remixbtn.remix")
        page.wait_for_selector(".idm-root", state="detached")
        page.wait_for_selector("textarea.cm-ta")
        page.wait_for_function("() => document.querySelector('textarea.cm-ta').value.indexOf('night market 1') >= 0")
        assert page.input_value("textarea.cm-ta") == "moonwell, night market 1, soft rim light, {moonlit}"
        assert "Nothing is sent" in page.locator(".mgpow-note").first.inner_text()
        assert _q_generation_posts(seen) == []
        # a picture from a power-tools run: its details route carries a run block
        def _with_run(route):
            resp = route.fetch()
            body = resp.json()
            body["run"] = {"template": "a {red|blue} door", "var_mode": "random", "count": 3,
                           "run_seed": 42, "dock_seed": "", "cell": 0, "vars": []}
            route.fulfill(response=resp, json=body)
        page.route("**/api/detail/502", _with_run)
        page.click(".glm-navitem >> nth=0")
        _q_open_details(page, 2)
        page.click(".idm-remixbtn.remix")
        page.wait_for_selector(".idm-root", state="detached")
        page.wait_for_function("() => document.querySelector('textarea.cm-ta').value === 'a {red|blue} door'")
        assert _q_generation_posts(seen) == []
    finally:
        ctx.close()


def test_pull_to_refresh_on_my_art_re_reads_the_list_and_calls_no_sync(
        phone_q_server, render_browser, monkeypatch):
    """Q6, 'also on My Art': a pull at the top of the My Art screen re-reads the list (and the totals);
    it starts no Panel job -- the published-art sync reads a view of every work and is the Control tab's."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    items, runs = [], []
    try:
        _q_open(page)
        page.route("**/api/myart/items", lambda r: (items.append(1), r.continue_())[1])
        page.route("**/api/panel/run", lambda r: (runs.append(1), _q_json(r, {"ok": True}))[1])
        page.click("button[title=More]")
        page.click(".glm-menu-item:has-text('My Art')")
        page.wait_for_selector(".myam-tabrow")
        for _ in range(30):
            if items:
                break
            page.wait_for_timeout(100)
        first = len(items)
        assert first >= 1
        _settle(page)
        # The pull starts where it always has on the screen itself -- 78 px into the My Art body,
        # which was y 300 under the 172 px banner -- and runs the same 150 px. Since the 2026-11-19
        # layout (look pick B) the header is ~90 px, so the same spot is higher on the glass; a
        # fixed y 300 now lands ~157 px into the body, on a different part of the screen, and that
        # pull did not arm. The gesture under test is the same one, started where it was.
        y0 = round(page.evaluate("() => document.querySelector('.glm-screen-body').getBoundingClientRect().top")) + 78
        release = _q_touch_drag(page, 195, y0, y0 + 150)
        _settle(page)
        assert page.evaluate(_Q_PULL_STATE_JS)["label"] == "release to refresh"
        release()
        for _ in range(40):
            if len(items) > first:
                break
            page.wait_for_timeout(100)
        assert len(items) == first + 1, "the list was re-read once"
        page.wait_for_function("() => !document.querySelector('.ptr.syncing')")
        assert runs == [], "My Art's pull calls no sync"
    finally:
        ctx.close()


# ---------------------------------------------------------------------------
# Session Q, Q4: the phone turned sideways (Phone Handoff.dc.html, "Q4 · LANDSCAPE · 740 x 360"). The
# same phone shell in both orientations -- a turn is CSS and one hook, never a remount -- with the tab
# bar a 56 px left rail, 4 columns (3 under 700 px wide), the Lightbox picture fitting the height with
# its actions in a right rail, and every sheet a side panel up to 380 px wide. Safe areas resolve to 0
# here unless a test sets them: Chromium's CDP Emulation.setSafeAreaInsetsOverride DOES work headless
# (#73's audit; test_landscape_counts_the_side_safe_areas_once uses it), the other engines have no such
# override. The stylesheet side of it is also held by the stylesheet test in loom/test.
# Real-device behaviour (iOS Safari, Android, touch, notches) is NOT measured here.
# ---------------------------------------------------------------------------

LAND = {"width": 844, "height": 390}
LAND_SMALL = {"width": 640, "height": 360}


def _q_land(render_browser, server, monkeypatch, vp=None, **kw):
    ctx, page, seen = _q_page(render_browser, server, monkeypatch, viewport=vp or LAND, **kw)
    return ctx, page, seen


def _q_box(page, sel):
    return page.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
        const b = e.getBoundingClientRect(); return {l: b.left, t: b.top, r: b.right, b: b.bottom, w: b.width, h: b.height}; }""", sel)


def _q_boxes(page, *sels):
    """Several boxes from ONE layout: a single round trip, so the page cannot move between one
    read and the next. Three _q_box calls are three round trips, and each is as slow as Python
    gets to it; a layout that changes between two of them hands back rects that never existed
    together. Use this whenever the assertion compares one box to another."""
    return page.evaluate("""(ss) => ss.map((s) => { const e = document.querySelector(s); if (!e) return null;
        const b = e.getBoundingClientRect(); return {l: b.left, t: b.top, r: b.right, b: b.bottom, w: b.width, h: b.height}; })""", list(sels))


def _q_lanes(page):
    """The sideways gallery's stacked columns, left to right: each lane's left edge and its tiles' tops and
    bottoms, top to bottom (#73)."""
    return page.evaluate("""() => [...document.querySelectorAll('.glm-grid-rows > .glm-col')].map((c) => ({
        left: Math.round(c.getBoundingClientRect().left),
        tiles: [...c.querySelectorAll('.glm-tile')].map((t) => { const b = t.getBoundingClientRect();
            return {t: b.top, b: b.bottom, mid: t.getAttribute('data-mid')}; })}))""")


def _q_assert_lanes_stack(lanes):
    """Within every lane each tile starts within 7 px of the one above it (the page's 6 px gap): no holes."""
    for ln in lanes:
        assert len(ln["tiles"]) >= 2, ln
        for above, below in zip(ln["tiles"], ln["tiles"][1:]):
            gap = below["t"] - above["b"]
            assert -0.5 <= gap <= 7, "a stacked column has no holes (gap %.1f): %r" % (gap, ln)


def test_landscape_phone_keeps_the_phone_shell_with_a_56px_rail_and_four_columns(
        phone_q_server, render_browser, monkeypatch):
    """Q4. A phone turned sideways is 844 px wide -- past the 520 line that used to hand it to the desktop
    build. It stays the phone shell: the tab bar is a 56 px rail on the left (44 px icon tiles, no labels),
    the hero folds to one bar, and the gallery shows 4 stacked columns (each its own stack, no holes -- the owner's pick of 2026-10-28, #73), 3 on a 640 px phone."""
    ctx, page, seen = _q_land(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        assert page.locator(".glm-stage").count() == 1, "the phone shell, not the desktop build"
        nav = _q_box(page, ".glm-nav")
        assert (nav["l"], nav["t"], nav["w"]) == (0, 0, 56) and abs(nav["h"] - LAND["height"]) < 1, nav
        tab = _q_box(page, ".glm-navitem")
        assert (round(tab["w"]), round(tab["h"])) == (44, 44), tab
        assert page.evaluate("getComputedStyle(document.querySelector('.glm-navlabel')).display") == "none"
        assert [b.get_attribute("aria-label") for b in page.locator(".glm-navitem").all()] == ["Gallery", "Create", "Control"]
        hero = _q_box(page, ".glm-hero")
        assert hero["l"] == 56 and hero["h"] < 60, "the hero is one bar, right of the rail: %r" % hero
        # the shell is a grid: nothing but the hero, the body and the rail takes a row
        assert page.evaluate("""() => [...document.querySelector('.glm-stage').children]
            .filter((c) => getComputedStyle(c).position === 'static' || getComputedStyle(c).position === 'relative')
            .map((c) => c.className.split(' ')[0])""") == ["glm-hero", "glm-body", "glm-nav"]
        lanes = _q_lanes(page)
        lefts = [ln["left"] for ln in lanes]
        assert len(lanes) == 4 and len(set(lefts)) == 4 and lefts == sorted(lefts), lefts
        assert len({round(ln["tiles"][0]["t"]) for ln in lanes}) == 1, "the first tile of every lane shares one top: %r" % lanes
        _q_assert_lanes_stack(lanes)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "no sideways page scroll"
        # phase two: drop the landscape rules in-page and the rail is a bottom bar spanning the width again
        page.evaluate("""() => { for (const sh of [...document.styleSheets]) { try { for (let i = sh.cssRules.length - 1; i >= 0; i--) {
            const r = sh.cssRules[i]; if (r.type === CSSRule.MEDIA_RULE && r.conditionText.includes('max-height: 520px')) sh.deleteRule(i); } } catch (e) {} } }""")
        _settle(page)
        assert _q_box(page, ".glm-nav")["w"] > 700, "without the landscape rules the tab bar spans the width again"
    finally:
        ctx.close()
    ctx, page, seen = _q_land(render_browser, phone_q_server, monkeypatch, vp=LAND_SMALL)
    try:
        _q_open(page)
        lanes = _q_lanes(page)
        lefts = [ln["left"] for ln in lanes]
        assert len(lanes) == 3 and len(set(lefts)) == 3 and lefts == sorted(lefts), "3 columns under 700 px wide: %r" % lefts
        _q_assert_lanes_stack(lanes)
    finally:
        ctx.close()


def test_the_landscape_lightbox_fits_the_height_and_its_actions_are_a_right_rail(
        phone_q_server, render_browser, monkeypatch):
    """Q4. The picture takes everything left of the rail and fits the height; the rail holds the action
    list first (every button on screen and tappable), then the placard; the Upscale slab is a side panel
    up to 380 px wide; opening the prompt slab cannot push the actions off; and the To Video pill takes
    the same route as before (it only OPENS the Create tab)."""
    ctx, page, seen = _q_land(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        _q_tile(page, 0).click()
        page.wait_for_selector(".lbm-placard .lbm-sib")
        _settle(page)
        stage, hero, rail = _q_box(page, ".lbm-stage"), _q_box(page, ".lbm-hero"), _q_box(page, ".lbm-bottom")
        assert rail["l"] >= LAND["width"] - 200 and rail["r"] == LAND["width"], rail
        assert stage["r"] <= rail["l"] + 1, "the picture is left of the rail"
        assert hero["h"] >= stage["h"] - 16 - 1 and hero["t"] >= stage["t"], "the picture fits the height: %r %r" % (hero, stage)
        acts = page.evaluate("""() => [...document.querySelectorAll('.lbm-actsrow > *')].map((c) => {
            const b = c.getBoundingClientRect(); const e = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2);
            return {t: c.textContent.trim(), l: b.left, r: b.right, top: b.top, bottom: b.bottom, hit: !!(e && c.contains(e))}; })""")
        assert len(acts) >= 6
        for a in acts:
            assert a["l"] >= rail["l"] and a["r"] <= rail["r"] and a["top"] >= 0 and a["bottom"] <= LAND["height"] and a["hit"], a
        assert [a["top"] for a in acts] == sorted(a["top"] for a in acts), "one column, top to bottom"
        plac = _q_box(page, ".lbm-placard")
        assert plac["t"] >= acts[-1]["bottom"] - 1, "the placard follows the action list in the rail"
        # the prompt slab opens below the actions and cannot move them
        # (position within the rail's own content: the click itself scrolls the rail to reach the box)
        at = "() => document.querySelector('.lbm-actsrow').getBoundingClientRect().top + document.querySelector('.lbm-bottom').scrollTop"
        before = page.evaluate(at)
        page.click(".lbm-promptbox")
        _settle(page)
        assert page.evaluate(at) == before
        page.click(".lbm-promptbox")
        page.evaluate("document.querySelector('.lbm-bottom').scrollTop = 0")
        # a sibling tap swaps in place and leaves the rail where it was (no scrollIntoView on the rail)
        page.locator(".lbm-sib").nth(1).scroll_into_view_if_needed()
        rail_top = page.evaluate("document.querySelector('.lbm-bottom').scrollTop")
        page.locator(".lbm-sib").nth(1).click()
        page.wait_for_function("() => document.querySelector('.lbm-index').textContent === '2'")
        assert page.evaluate("document.querySelector('.lbm-bottom').scrollTop") == rail_top
        # Upscale is a side panel
        page.click(".lbm-chip:has-text('Upscale')")
        page.wait_for_timeout(350)
        slab = _q_box(page, ".lbm-sheet-slab")
        assert slab["r"] == LAND["width"] and slab["w"] <= 380 and slab["h"] >= LAND["height"] - 1, slab
        page.click(".lbm-sheet-x")
        # To Video opens the Create tab's Video form and sends nothing
        page.click(".lbm-chip:has-text('To Video')")
        page.wait_for_selector(".lbm-root", state="detached")
        assert _q_generation_posts(seen) == [], "opening the video form spends nothing"
    finally:
        ctx.close()


def test_landscape_sheets_are_side_panels_up_to_380px_with_their_actions_reachable(
        phone_q_server, render_browser, monkeypatch):
    """Q4. Sort, Advanced and Actions (and the Loom sheet) open from the right edge as a panel no wider
    than 380 px and as tall as the screen; the sticky Apply / Clear row stays on screen and tappable; the
    Loom sheet no longer asks the owner to turn the phone."""
    ctx, page, seen = _q_land(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)

        def panel():
            page.wait_for_selector(".glm-sheet")
            page.wait_for_timeout(350)
            return _q_box(page, ".glm-sheet")

        def close():
            page.click(".glm-scrim", position={"x": 10, "y": 10})
            page.wait_for_selector(".glm-sheet", state="detached")

        page.click(".glm-bar2 .glm-metal:has-text('Sort')")
        p = panel()
        assert p["r"] == LAND["width"] and 300 <= p["w"] <= 380 and p["t"] == 0 and p["h"] == LAND["height"], p
        close()
        page.click(".glm-search-adv")
        p = panel()
        assert p["r"] == LAND["width"] and p["w"] <= 380, p
        hit = page.evaluate("""() => { const b = document.querySelector('.glm-sheet .glm-primary').getBoundingClientRect();
            const e = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2);
            return {ok: !!(e && e.closest('.glm-primary')), bottom: b.bottom}; }""")
        assert hit["ok"] and hit["bottom"] <= LAND["height"], "Apply is pinned on screen: %r" % hit
        close()
        page.click(".glm-bar .glm-metal:has-text('Select')")
        _q_tile(page, 0).click()
        page.click(".glm-bar2 .glm-pill-accent")
        p = panel()
        assert p["r"] == LAND["width"] and p["w"] <= 380, p
        close()
        page.click(".glm-bar .glm-metal:has-text('Cancel')")
        page.click(".glm-iconbtn-teal")
        panel()
        note = page.locator(".glm-loom-note").inner_text()
        assert "turn the phone" not in note.lower() and "rotate" not in note.lower(), note
        assert "board and reel view" in note
    finally:
        ctx.close()


def test_landscape_record_is_a_picture_beside_a_380px_panel_that_scrolls_as_one(
        phone_q_server, render_browser, monkeypatch):
    """Q4, amended by the owner's walk of 2026-10-03. Image Details sideways: the picture on the left fits
    the height and the record is a side panel no wider than 380 px. The panel scrolls AS ONE: its action
    group (Remix / Send to Video, then Edit prompt, Filter by model, View batch, Suggest prompt) sits in
    its own place in the flow and scrolls with the fields -- it used to be pinned to the panel's foot,
    which on a short sideways screen took about half the height and let the fields slide up under it.
    Scrolled to it, its buttons are on screen and tappable. Upright nothing changed: the record's wrapper
    has no box and the foot is pinned as before."""
    ctx, page, seen = _q_land(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        _q_open_details(page, 0)
        frame, rec = _q_box(page, ".idm-frame"), _q_box(page, ".idm-rec")
        assert rec["w"] <= 380 and rec["r"] == LAND["width"], rec
        assert frame["r"] <= rec["l"], "the picture is beside the record, not under it"
        assert page.evaluate("getComputedStyle(document.querySelector('.idm-rec')).overflowY") == "auto"
        assert page.evaluate("getComputedStyle(document.querySelector('.idm-recrow')).position") == "static"
        # the panel scrolls as one: the action group moves with the fields, nothing stays put over them
        moved = page.evaluate("""() => { const rec = document.querySelector('.idm-rec');
            const foot = document.querySelector('.idm-recrow'); rec.scrollTop = 0;
            const a = foot.getBoundingClientRect().top; rec.scrollTop = 120;
            const b = foot.getBoundingClientRect().top; return {a, b, max: rec.scrollHeight - rec.clientHeight}; }""")
        assert moved["max"] > 0 and moved["a"] - moved["b"] > 60, moved
        page.evaluate("document.querySelector('.idm-recrow').scrollIntoView({block: 'nearest'})")
        _settle(page)
        for sel in (".idm-remixbtn.remix", ".idm-remixbtn.video"):
            b = _q_box(page, sel)
            assert b["h"] >= 44 and b["t"] >= 0 and b["b"] <= LAND["height"], (sel, b)
            assert page.evaluate("""(s) => { const b = document.querySelector(s).getBoundingClientRect();
                const e = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2); return !!(e && e.closest(s)); }""", sel)
        page.click(".idm-remixbtn.video")
        page.wait_for_selector(".idm-root", state="detached")
        assert _q_generation_posts(seen) == []
    finally:
        ctx.close()
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        _q_open_details(page, 0)
        assert page.evaluate("getComputedStyle(document.querySelector('.idm-rec')).display") == "contents"
        assert page.evaluate("getComputedStyle(document.querySelector('.idm-recrow')).position") == "sticky"
        assert _q_box(page, ".idm-recrow")["b"] <= PHONE["height"] + 0.5
    finally:
        ctx.close()


_Q_TOP_MID_JS = """() => { const host = document.querySelector('.glm-body'); const bar = document.querySelector('.glm-bar');
    const vt = Math.max(host.getBoundingClientRect().top, bar.getBoundingClientRect().bottom);
    let best = null; for (const el of document.querySelectorAll('[data-mid]')) { const b = el.getBoundingClientRect();
      if (b.bottom > vt + 1 && (!best || b.top < best.top)) best = {mid: el.getAttribute('data-mid'), off: b.top - vt}; }
    return best; }"""


def test_a_turn_keeps_the_scroll_place_and_the_open_picture_and_never_remounts_the_shell(
        phone_q_server, render_browser, monkeypatch):
    """Q4. Portrait -> landscape -> portrait mid-scroll: the picture at the top of the view is still at
    the top afterwards (the columns re-flowed, so a pixel offset alone would land somewhere else -- shown
    in the second phase), and a picture open in the Lightbox is still the one open. The shell is the same
    DOM node throughout: a turn is not a remount."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        page.evaluate("() => { window.__stage = document.querySelector('.glm-stage'); }")
        page.evaluate("document.querySelector('.glm-body').scrollTop = 1500")
        page.wait_for_timeout(300)
        _settle(page)
        before = page.evaluate(_Q_TOP_MID_JS)
        assert before and int(before["mid"]) >= 505, before
        page.set_viewport_size(LAND)
        page.wait_for_function("() => document.querySelectorAll('.glm-grid-rows').length > 0")
        page.wait_for_timeout(300)
        _settle(page)
        after = page.evaluate(_Q_TOP_MID_JS)
        assert after["mid"] == before["mid"], "the same picture is at the top: %r -> %r" % (before, after)
        assert abs(after["off"] - before["off"]) < 30, (before, after)
        assert page.evaluate("document.querySelector('.glm-stage') === window.__stage"), "no remount"
        # phase two: had the pixel offset simply been kept, a different picture would be showing
        landed = page.evaluate("document.querySelector('.glm-body').scrollTop")
        page.evaluate("document.querySelector('.glm-body').scrollTop = 1500")
        _settle(page)
        assert page.evaluate(_Q_TOP_MID_JS)["mid"] != before["mid"], "the naive offset lands elsewhere (%d)" % landed
        page.evaluate("(t) => { document.querySelector('.glm-body').scrollTop = t; }", landed)
        # the anchor notes the top picture one frame after a scroll: let that frame pass before the turn,
        # as it always does for a hand that scrolls and then rotates, or the turn reads the note from 1500
        _settle(page)
        page.set_viewport_size(PHONE)
        page.wait_for_function("() => document.querySelectorAll('.glm-grid-rows').length === 0")
        page.wait_for_timeout(300)
        _settle(page)
        back = page.evaluate(_Q_TOP_MID_JS)
        assert back["mid"] == before["mid"], (before, back)
        # a picture open in the Lightbox survives a turn
        page.evaluate("document.querySelector('.glm-body').scrollTop = 0")
        _settle(page)
        _q_tile(page, 2).click()
        page.wait_for_selector(".lbm-placard .lbm-sib")
        assert page.locator(".lbm-index").inner_text() == "3"
        src = page.evaluate("document.querySelector('.lbm-hero img').getAttribute('src')")
        page.set_viewport_size(LAND)
        page.wait_for_function("() => getComputedStyle(document.querySelector('.lbm-root')).display === 'grid'")
        assert page.locator(".lbm-root").count() == 1 and page.locator(".lbm-index").inner_text() == "3"
        assert page.evaluate("document.querySelector('.lbm-hero img').getAttribute('src')") == src
        page.set_viewport_size(PHONE)
        page.wait_for_function("() => getComputedStyle(document.querySelector('.lbm-root')).display === 'flex'")
        assert page.locator(".lbm-index").inner_text() == "3"
    finally:
        ctx.close()


def test_landscape_pull_moon_and_the_newest_button_follow_the_rail(
        phone_q_server, render_browser, monkeypatch):
    """Q4. Pull to refresh works at the top of the sideways gallery with the same numbers (a true
    fraction, release line at 72), and the Newest jump rides the bottom of the scroller -- which is now
    beside the rail and above the home bar -- inside the visible area, not under the rail."""
    ctx, page, seen = _q_land(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        release = _q_touch_drag(page, 400, 120, 200)          # 80 px of finger = 48 px of page
        _settle(page)
        st = page.evaluate(_Q_PULL_STATE_JS)
        assert abs(st["px"] - 48) < 2 and 66 <= st["now"] <= 67, st
        assert st["label"] == "pull to refresh"
        release()
        page.wait_for_function("() => new DOMMatrix(getComputedStyle(document.querySelector('.ptr-body')).transform).m42 === 0")
        assert _q_generation_posts(seen) == [], "a short pull starts nothing"
        page.evaluate("document.querySelector('.glm-body').scrollTop = 1400")
        page.wait_for_selector(".glm-newest")
        _settle(page)
        n, body = _q_box(page, ".glm-newest"), _q_box(page, ".glm-body")
        assert n["l"] >= body["l"] and n["r"] <= body["r"] and n["t"] >= body["t"] and n["b"] <= body["b"], (n, body)
        assert body["l"] == 56, "beside the rail"
        assert n["h"] >= 44
        page.click(".glm-newest")
        page.wait_for_function("() => document.querySelector('.glm-body').scrollTop < 5")
    finally:
        ctx.close()


def test_landscape_feed_new_since_rule_and_saver_chip_are_all_there(
        phone_q_server, render_browser, monkeypatch):
    """Q4 with Stage A's pieces: the feed is one picture per row (never taller than the screen it is read
    on), the 'N new since' rule runs the width of the list, and the header's Saver chip is in the one-row
    hero. Uses the harness's own marker seed."""
    ctx, page, seen = _q_land(render_browser, phone_q_server, monkeypatch, init=_q_marker_init())
    try:
        _q_seed_marker(page)
        _q_open(page)
        page.click(".glm-layout button[aria-label=Feed]")
        page.wait_for_selector(".glm-feed .glm-tile-feed")
        _settle(page)
        tiles = page.evaluate("""() => [...document.querySelectorAll('.glm-feed .glm-tile')].slice(0, 4).map((t) => {
            const b = t.getBoundingClientRect(); return {w: b.width, h: b.height}; })""")
        for t in tiles:
            assert t["h"] <= LAND["height"] - 70, "never taller than the screen: %r" % tiles
        shapes = [(832, 1216), (1216, 832), (1024, 1024), (832, 1216)]
        for t, (w, h) in zip(tiles, shapes):
            assert abs(t["w"] / t["h"] - w / h) < 0.02, tiles
        rule = _q_box(page, ".glm-newrule")
        body = _q_box(page, ".glm-body")
        assert rule["w"] >= body["w"] - 30 and page.locator(".glm-newrule").inner_text().strip() == "4 new since 21:40"
        page.click(".glm-layout button[aria-label=Grid]")
        page.evaluate("localStorage.setItem('mg_phone_saver', 'always')")
        page.reload(wait_until="domcontentloaded")
        page.wait_for_selector(".glm-saverchip")
        chip, hero = _q_box(page, ".glm-saverchip"), _q_box(page, ".glm-hero")
        assert chip["t"] >= hero["t"] and chip["b"] <= hero["b"] and chip["r"] <= hero["r"], (chip, hero)
        assert page.locator(".glm-tile-tag").first.inner_text() in ("256 px", "▶ paused")
    finally:
        ctx.close()


_Q_PICTURE_FIT_JS = """() => { const f = document.querySelector('.idm-frame'), i = f.querySelector('img');
    const fb = f.getBoundingClientRect(), ib = i.getBoundingClientRect();
    // (the frame wears a 1 px border each side, so a snug frame is the picture + 2)
    // object-fit: contain -- the picture itself is the largest box of its own shape inside the img's box
    const shown = Math.min(ib.width, ib.height * i.naturalWidth / i.naturalHeight);
    return {frame: fb.width, img: ib.width, shown: shown}; }"""


def test_landscape_counts_the_side_safe_areas_once(phone_q_server, render_browser, monkeypatch):
    """#73 (the #75 lead). A phone turned sideways keeps the island's room clear on both sides; where the
    browser has ALREADY kept that room itself (Chrome on iPhone: a window narrower than the screen by about
    what the insets ask for) the page must not add it again. Chromium's CDP safe-area override stands in for
    the phone. Context A is Safari's shape (the window is the whole 852 px screen, 59 + 59 reported): the
    rail is 56 + 59 wide, the stage pads 59 on the right, nothing is marked kept. Context B is Chrome's (a
    734 px window in the same screen, the same insets): the page marks the sides kept, the rail is its plain
    56 px, the stage pads nothing, the gallery is the whole 678 px left of the rail, and a side panel pads
    13 px, not 72. Second phase proves the marker is what does it: take it off in-page and B's page is
    A's again. The record's picture (D4) is its own shape, centred, with no grey bars beside it -- and with
    the old stretched frame injected the bars come back."""
    if (os.environ.get("MG_HARNESS_BROWSER") or "chromium").strip().lower() != "chromium":
        pytest.skip("the safe-area override is Chromium's CDP (Emulation.setSafeAreaInsetsOverride)")
    screen = {"width": 393, "height": 852}              # what iOS reports, upright numbers, whichever way up

    def insets(page):
        cdp = page.context.new_cdp_session(page)
        cdp.send("Emulation.setSafeAreaInsetsOverride", {"insets": {
            "top": 0, "left": 59, "bottom": 21, "right": 59}})

    def read(page):
        return page.evaluate("""() => { const s = document.querySelector('.glm-stage');
            const cs = getComputedStyle(s); const g = document.querySelector('.glm-body').getBoundingClientRect();
            return {kept: document.documentElement.hasAttribute('data-mg-sides-kept'),
                    track: parseFloat(cs.gridTemplateColumns.split(' ')[0]), padR: cs.paddingRight, body: g.width,
                    inner: innerWidth}; }""")

    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch,
                              viewport={"width": 852, "height": 393}, screen=screen)
    try:
        insets(page)
        _q_open(page)
        a = read(page)
        assert a["inner"] == 852 and a["kept"] is False, a
        assert a["track"] == 115 and a["padR"] == "59px", "Safari's shape keeps both insets: %r" % a
        # D4 here, where both insets are in force: a portrait and a landscape picture are each their own frame
        _q_open_details(page, 0)
        page.wait_for_function("() => { const i = document.querySelector('.idm-frame img'); return i && i.complete && i.naturalWidth > 0; }")
        _settle(page)
        fit = page.evaluate(_Q_PICTURE_FIT_JS)
        assert abs(fit["frame"] - fit["shown"]) <= 3, "the frame is the picture's own shape: %r" % fit
        page.add_style_tag(content=".idm-body > .idm-frame { flex: 1 1 0 !important; min-width: 0 !important; width: auto !important;"
                                   " aspect-ratio: auto !important; margin: 0 14px 0 0 !important }"
                                   " .idm-frame img, .idm-frame video { position: static !important; inset: auto !important;"
                                   " width: 100% !important; height: auto !important; object-fit: contain !important;"
                                   " max-height: calc(100dvh - 91px) !important }")
        _settle(page)
        old = page.evaluate(_Q_PICTURE_FIT_JS)
        assert old["frame"] - old["shown"] > 100, "with the old stretched frame the grey bars are back: %r" % old
        _q_open(page)
        _q_open_details(page, 1)
        page.wait_for_function("() => { const i = document.querySelector('.idm-frame img'); return i && i.complete && i.naturalWidth > 0; }")
        _settle(page)
        fit = page.evaluate(_Q_PICTURE_FIT_JS)
        assert abs(fit["frame"] - fit["shown"]) <= 3, "a wide picture fills its frame too: %r" % fit
        frame, rec = _q_boxes(page, ".idm-frame", ".idm-rec")
        assert rec["l"] - frame["r"] >= 12, "a wide picture keeps its gutter beside the panel: %r %r" % (frame, rec)
    finally:
        ctx.close()
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch,
                              viewport={"width": 734, "height": 393}, screen=screen)
    try:
        insets(page)
        _q_open(page)
        b = read(page)
        assert b["inner"] == 734 and b["kept"] is True, b
        assert not page.evaluate("document.documentElement.hasAttribute('data-mg-slide')"), \
            "the turn itself does not slide, only a late correction does"
        assert b["track"] == 56 and b["padR"] == "0px" and round(b["body"]) == 678, \
            "the browser already kept the room: counted once, not twice: %r" % b
        page.click(".glm-bar2 .glm-metal:has-text('Sort')")
        page.wait_for_selector(".glm-sheet")
        _settle(page)
        assert page.evaluate("getComputedStyle(document.querySelector('.glm-sheet')).paddingRight") == "13px"
        page.click(".glm-scrim", position={"x": 10, "y": 10})
        page.wait_for_selector(".glm-sheet", state="detached")
        # The sheet's open and close make usePhoneLandscape re-read at TURN_SETTLE_MS (120/400/1000 ms);
        # a re-read landing after the removal below puts the marker straight back. Let the last one pass.
        page.wait_for_timeout(1100)
        # phase two: the marker is what does it
        page.evaluate("document.documentElement.removeAttribute('data-mg-sides-kept')")
        _settle(page)
        again = read(page)
        assert again["kept"] is False and again["track"] == 115 and again["padR"] == "59px", again
        # a late re-read that finds the room kept while the phone is already sideways is a correction: it slides
        page.evaluate("window.dispatchEvent(new Event('resize'))")
        page.wait_for_function("() => document.documentElement.hasAttribute('data-mg-sides-kept')")
        assert page.evaluate("document.documentElement.hasAttribute('data-mg-slide')"), "the correction slides"
        page.wait_for_function("() => !document.documentElement.hasAttribute('data-mg-slide')", timeout=3000)
    finally:
        ctx.close()


def test_landscape_record_fills_the_same_frame_with_a_data_saver_thumbnail(
        phone_q_server, render_browser, monkeypatch):
    """#73 review. Under Data saver the record shows the 256 px thumbnail behind 'Tap to load full size'.
    Sideways the frame is the picture's own shape, as big as the room allows, and the thumbnail fills it
    -- the same box the full picture will -- instead of sitting at its natural size (about a third of the
    room) with the pill clipped. A long size label wraps inside the frame rather than being cut. Runs on
    every engine (no CDP)."""
    ctx, page, seen = _q_land(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        page.evaluate("localStorage.setItem('mg_phone_saver', 'always')")
        page.reload(wait_until="domcontentloaded")
        page.wait_for_selector(".glm-tile")
        _settle(page)
        sizes = {}
        for idx in (0, 1):                                 # a portrait and a wide picture
            _q_tile(page, idx).click()
            page.wait_for_selector(".lbm-root")
            page.click(".lbm-chip:has-text('Details')")
            page.wait_for_selector(".idm-remixrow")
            page.wait_for_function("() => { const i = document.querySelector('.idm-frame img');"
                                   " return i && i.complete && i.naturalWidth > 0; }")
            page.wait_for_selector(".idm-frame .lbm-tapfull")
            _settle(page)
            got = page.evaluate("""() => { const f = document.querySelector('.idm-frame'), i = f.querySelector('img'),
                b = f.querySelector('.lbm-tapfull'); b.textContent = '\\u25D0 Tap to load full size \\u00b7 12.3 MB (a long label)';
                const fb = f.getBoundingClientRect(), ib = i.getBoundingClientRect(), bb = b.getBoundingClientRect();
                return {frame: [fb.width, fb.height], img: [ib.width, ib.height], natural: i.naturalWidth,
                        shown: Math.min(ib.width, ib.height * i.naturalWidth / i.naturalHeight),
                        pillInside: bb.left >= fb.left - 0.5 && bb.right <= fb.right + 0.5 && bb.top >= fb.top - 0.5 && bb.bottom <= fb.bottom + 0.5}; }""")
            assert got["natural"] <= 300, "it is the small saver thumbnail: %r" % got
            assert abs(got["frame"][0] - got["shown"]) <= 3, "the thumbnail fills the frame, no bars: %r" % got
            assert got["frame"][1] >= 280 or got["frame"][0] >= 280, "and the frame is as big as the room allows: %r" % got
            assert got["pillInside"], "the pill is inside the frame, not clipped: %r" % got
            sizes[idx] = got["frame"]
            page.evaluate("document.querySelector('.idm-topbar button, .idm-topbar a').click()")
            page.wait_for_selector(".idm-root", state="detached")
            if page.locator(".lbm-root").count():
                page.keyboard.press("Escape")
                page.wait_for_selector(".lbm-root", state="detached")
        assert sizes[0][1] > 250 and sizes[1][0] > 250, sizes
    finally:
        ctx.close()


# ---------------------------------------------------------------------------------------------
# The owner's walk of 2026-10-03 (lane wave1/walk-fixes)
# ---------------------------------------------------------------------------------------------

def test_the_search_fields_dropdown_carries_the_operators_and_the_tray_does_not(logged_in_page):
    """Walk item 2: the Filters tray's row of operator chips moved into the search field's own
    suggestion list. Clicking into the field opens it -- an "Operators" caption over the eight
    operators, on screen and on top of the grid -- and picking one puts it in the search and runs
    it, as the chip did. The tray has no Operators row any more. Second phase: blur the field and
    the list is gone, so the first phase saw the field's own list and not something always drawn."""
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    page.wait_for_selector(".mgg-card")
    page.click(".mgl-search input")
    page.wait_for_selector(".mgcu-ac .mgcu-ac-row")
    _settle(page)
    got = page.evaluate("""() => {
        const ac = document.querySelector('.mgcu-ac');
        const rows = [...ac.querySelectorAll('.mgcu-ac-row')];
        const r = rows[4].getBoundingClientRect();
        const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return {cap: (ac.querySelector('.mgcu-ac-cap') || {}).textContent,
                tokens: rows.map((x) => x.querySelector('code').textContent),
                bottom: ac.getBoundingClientRect().bottom, vh: innerHeight,
                onTop: !!(hit && hit.closest('.mgcu-ac-row') === rows[4])}; }""")
    assert got["cap"] == "Operators", got
    assert got["tokens"] == ["ar:tall", "ar:wide", "ar:square", "★4+", "keeper", "-reject",
                             "type:video", "type:loom"], got
    assert got["bottom"] <= got["vh"] and got["onTop"], got
    # picking one runs the search, as the chip did
    with page.expect_request(lambda r: _LIBRARY_READ.search(r.url) and "q=keeper" in r.url):
        page.click(".mgcu-ac-row:has(code:text-is('keeper'))")
    page.wait_for_function("() => document.querySelector('.mgl-search input').value === 'keeper '")
    _settle(page)
    # the list stays open for the next one, and says keeper is in the search now
    row = page.locator(".mgcu-ac-row:has(code:text-is('keeper')) span")
    assert row.inner_text() == "in your search · pick to take it out"
    # phase two: away from the field the list is gone
    page.evaluate("document.activeElement.blur()")
    page.wait_for_selector(".mgcu-ac", state="detached")
    # the Filters tray has no Operators row
    page.click(".mgl-filters")
    page.wait_for_selector(".mgl-tray")
    assert page.locator(".mgl-tray .mgcu-opchips, .mgl-tray :text-is('Operators')").count() == 0


def test_the_lightbox_edit_bar_opens_below_the_picture_from_edit(
        phone_q_server, render_browser, monkeypatch):
    """Walk item 4 (desktop): the Tsubaki edit bar is hidden until the Lightbox's own ✎ Edit opens it,
    then sits BELOW the picture -- the stage gives up the room, the bar never covers the image -- with
    the field focused. Esc from the field closes the bar and only the bar; ✎ toggles it; its "More
    options in the Edit drawer ↗" does what ✎ Edit used to do (the dock's Edit tab). A clip's ✎ Edit
    still goes straight to the drawer. Nothing is sent at any point."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch, touch=False, viewport=DESKTOP)
    try:
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        page.locator('.mgg-card:has(img[src*="/thumbs/500.jpg"])').first.click()
        page.wait_for_selector(".lbx .lbx-hero img")
        _settle(page)
        assert page.locator(".mgteb").count() == 0, "hidden until ✎ Edit asks for it"
        stage0 = _q_box(page, ".lbx-stage")
        page.click(".lbx-chip:has-text('✎ Edit')")
        page.wait_for_selector(".mgteb.below .mgteb-input")
        _settle(page)
        hero, bar, stage = _q_box(page, ".lbx-hero"), _q_box(page, ".mgteb"), _q_box(page, ".lbx-stage")
        assert bar["t"] >= stage["b"] - 0.5 and bar["t"] >= hero["b"], (hero, bar, stage)
        assert stage["h"] < stage0["h"], "the stage gave up the room: %r -> %r" % (stage0, stage)
        assert bar["b"] <= DESKTOP["height"], bar
        assert page.evaluate("document.activeElement.classList.contains('mgteb-input')")
        assert page.locator(".mgteb-more").inner_text() == "More options in the Edit drawer ↗"
        page.keyboard.press("Escape")
        page.wait_for_selector(".mgteb", state="detached")
        assert page.locator(".lbx").count() == 1, "Esc closed the bar, not the Lightbox"
        page.click(".lbx-chip:has-text('✎ Edit')")
        page.wait_for_selector(".mgteb")
        page.click(".lbx-chip:has-text('✎ Edit')")
        page.wait_for_selector(".mgteb", state="detached")
        page.click(".lbx-chip:has-text('✎ Edit')")
        page.click(".mgteb-more")
        page.wait_for_selector(".lbx", state="detached")
        page.wait_for_selector(".mgdock")
        # a clip: ✎ Edit is the drawer, as it always was
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        page.locator('.mgg-card:has(img[src*="/thumbs/506.jpg"])').first.click()
        page.wait_for_selector(".lbx .lbx-hero video")
        page.click(".lbx-chip:has-text('✎ Edit')")
        page.wait_for_selector(".lbx", state="detached")
        assert page.locator(".mgteb").count() == 0
        assert _q_generation_posts(seen) == []
    finally:
        ctx.close()


def test_the_phone_lightbox_edit_pill_opens_under_the_picture_from_edit(
        phone_q_server, render_browser, monkeypatch):
    """Walk item 4 (phone): the same trigger. ✎ Edit opens the pill first in the lower panel, right
    under the picture, and ✎ again closes it; a clip's ✎ Edit keeps its note and opens nothing.
    The phone has no Edit drawer, so its pill has no More options link. Nothing is sent.

    WHAT IT WAITS FOR, AND HOW IT MEASURES (traced 2026-10-19): the lower panel has stopped
    growing, and the three rects come from one layout. The panel under the picture holds a
    placard whose sibling strip (`.lbm-placard-strip`, 49 px) arrives with the page's one
    batched POST /api/siblings, a server read the Lightbox does not wait for. The stage is
    whatever room that panel leaves, so when the strip lands the stage shrinks by its height
    and the picture with it. On a quiet machine the answer is in before the picture is up;
    with the CPU oversubscribed it landed 1.0-2.6 s after the pill opened (12 of 13 runs under
    24 busy loops, once later than 3 s), long after the old test measured, 0.1-0.4 s after
    the click. That alone is harmless -- the pill sits under the picture before and after --
    but the old test read the picture, the pill and the stage in three separate round trips,
    and in a full local run the strip landed between the first and the second: the rects it
    reported are the picture of the layout without the strip (bottom 425.5) beside the pill
    and the stage of the layout with it (pill top 400.5, stage bottom 384.5), to the half
    pixel, and holding the strip back until between those reads reproduces them on demand.
    "The pill's top is above the picture's bottom" was an answer about two layouts at once.
    The page was never wrong. The test now waits for the strip before it measures anything, so
    the room the stage gives up is the pill's alone, and takes the picture, pill and stage
    rects in one evaluate."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        _q_tile(page, 0).click()
        page.wait_for_selector(".lbm-root .lbm-hero img")
        page.wait_for_selector(".lbm-placard-strip")
        _settle(page)
        assert page.locator(".mgteb").count() == 0, "hidden until ✎ Edit asks for it"
        stage0 = _q_box(page, ".lbm-stage")
        page.click(".lbm-chip:has-text('✎ Edit')")
        page.wait_for_selector(".mgteb.phone .mgteb-input")
        _settle(page)
        hero, bar, stage = _q_boxes(page, ".lbm-hero", ".mgteb", ".lbm-stage")
        assert bar["t"] >= stage["b"] - 0.5 and bar["t"] >= hero["b"], (hero, bar, stage)
        assert stage["h"] < stage0["h"], "the stage gave up the room: %r -> %r" % (stage0, stage)
        assert bar["b"] <= PHONE["height"] and bar["h"] >= 44, bar
        assert page.locator(".mgteb-more").count() == 0
        page.click(".lbm-chip:has-text('✎ Edit')")
        page.wait_for_selector(".mgteb", state="detached")
        page.locator(".lbm-thumb").nth(6).click()
        page.wait_for_selector(".lbm-hero video")
        page.click(".lbm-chip:has-text('✎ Edit')")
        _settle(page)
        assert page.locator(".mgteb").count() == 0
        assert _q_generation_posts(seen) == []
    finally:
        ctx.close()


def test_the_desktop_lightbox_counts_the_whole_walk_once(paged_library_server, render_browser, monkeypatch):
    """Walk item 5 (#74): the desktop Lightbox's bar read "1 / 20" and "OF 20" on page 2 of a
    120-picture library -- counted inside the loaded page, the total twice. It reads the picture's
    true place and the walk's length once: "101" OF "120", and the next picture is "102"."""
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)
    ctx = render_browser.new_context(
        viewport={"width": DESKTOP["width"], "height": DESKTOP["height"]},
        device_scale_factor=1, base_url=paged_library_server.base_url)
    ctx.set_default_timeout(10_000)
    try:
        page = ctx.new_page()
        _login(page)
        page.route("**/api/model-version*", lambda r: _q_json(r, {"error": "the harness has no PixAI"}))
        _visit(page, "/?page=2")
        page.wait_for_selector(".pagebar .pg-num.current")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        assert page.locator(".pagebar .pg-num.current").inner_text().strip() == "2"
        page.locator(".mgg-card").first.click()
        page.wait_for_selector(".lbx .lbx-index b")
        read = "() => [document.querySelector('.lbx-index b').textContent, document.querySelector('.lbx-index span').textContent]"
        assert page.evaluate(read) == ["101", "of 120"]
        page.keyboard.press("ArrowRight")
        page.wait_for_function("() => document.querySelector('.lbx-index b').textContent === '102'")
        assert page.evaluate(read) == ["102", "of 120"]
    finally:
        ctx.close()


def test_the_phone_newest_jump_never_covers_the_pager(paged_library_server, render_browser, monkeypatch):
    """Walk item 6: at the bottom of the phone gallery the floating "↑ Newest" sat on the pager row and
    hid its middle ("Page 1 of 2 · 120 matches"), upright and sideways. Mid-list the jump is there;
    once the pager row is on screen it steps aside, and a tap on the pager's middle reaches the pager."""
    monkeypatch.setattr(core, "_config_path", lambda: paged_library_server.config_path)
    for vp in (PHONE, LAND):
        ctx = render_browser.new_context(viewport=vp, device_scale_factor=1, has_touch=True, is_mobile=True,
                                         base_url=paged_library_server.base_url)
        ctx.set_default_timeout(10_000)
        try:
            page = ctx.new_page()
            _login(page)
            _visit(page, "/")
            page.wait_for_selector(".glm-grid .glm-tile")
            page.wait_for_selector(".glm-pager")
            _dismiss_any_achievement_toast(page)
            page.evaluate("document.querySelector('.glm-body').scrollTop = 2000")
            page.wait_for_selector(".glm-newest")
            page.evaluate("(() => { const b = document.querySelector('.glm-body'); b.scrollTop = b.scrollHeight; })()")
            page.wait_for_function("""() => { const p = document.querySelector('.glm-pager').getBoundingClientRect();
                const b = document.querySelector('.glm-body').getBoundingClientRect(); return p.bottom <= b.bottom + 1; }""")
            page.wait_for_timeout(150)
            _settle(page)
            got = page.evaluate("""() => {
                const p = document.querySelector('.glm-pager').getBoundingClientRect();
                const n = document.querySelector('.glm-newest');
                const nb = n ? n.getBoundingClientRect() : null;
                const i = document.querySelector('.glm-pager-info').getBoundingClientRect();
                const hit = document.elementFromPoint(i.left + i.width / 2, i.top + i.height / 2);
                return {jump: !!n, overlap: !!(nb && nb.left < p.right && nb.right > p.left && nb.top < p.bottom && nb.bottom > p.top),
                        pagerHit: !!(hit && hit.closest('.glm-pager'))}; }""")
            assert got == {"jump": False, "overlap": False, "pagerHit": True}, (vp, got)
        finally:
            ctx.close()


_Q_COLS_JS = """() => {
    const rows = document.querySelector('.glm-grid-rows');
    const cols = rows ? getComputedStyle(rows).gridTemplateColumns.split(' ').length
                      : document.querySelectorAll('.glm-grid .glm-col').length;
    const body = document.querySelector('.glm-body');
    let right = 0;
    for (const t of document.querySelectorAll('.glm-grid .glm-tile')) right = Math.max(right, t.getBoundingClientRect().right);
    return {cols, rows: !!rows, docW: document.documentElement.scrollWidth, vw: innerWidth,
            bodyW: body.scrollWidth, bodyCW: body.clientWidth, right: Math.round(right)}; }"""


# A turn the way a real phone delivers it. Chromium re-evaluates a media query the moment its viewport is
# resized and fires the query's change event; a phone's browser does not always: the resize and
# orientation events of a turn can arrive while the orientation query still answers for the old
# orientation, and nothing fires once it settles. This stand-in answers the landscape query with the
# OLD orientation for the first 150 ms after the real one changes, and never fires its change event.
# Only that query is touched; everything else is the browser's own.
_Q_LAGGING_TURN_JS = """(() => {
  const real = window.matchMedia.bind(window);
  const seen = {};
  window.matchMedia = (q) => {
    const m = real(q);
    if (String(q).indexOf('orientation: landscape') < 0) return m;
    const now = performance.now();
    const r = seen[q] || (seen[q] = {truth: m.matches, at: -1e9});
    if (r.truth !== m.matches) { r.truth = m.matches; r.at = now; }
    const matches = now - r.at < 150 ? !r.truth : r.truth;
    return {matches, media: q, onchange: null, addEventListener() {}, removeEventListener() {},
            addListener() {}, removeListener() {}, dispatchEvent() { return true; }};
  };
})();"""


def test_a_turn_back_upright_puts_the_phone_grid_back_to_two_columns(phone_q_server, render_browser, monkeypatch):
    """Walk item 7: after the phone was held sideways, the upright grid kept the sideways column count,
    a column hung off the right edge and the page scrolled sideways. Upright -> sideways -> upright, at
    each width the phone comes in, with the turn delivered the way a phone delivers it (the orientation
    query answers late and fires nothing; _Q_LAGGING_TURN_JS): the columns follow the turn both ways,
    upright is two columns again, every tile is inside the screen, and neither the page nor the
    gallery's own scroller scrolls sideways."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch, init=_Q_LAGGING_TURN_JS)
    try:
        _q_open(page)
        for w in (390, 320, 430):
            upright = {"width": w, "height": 844}
            page.set_viewport_size(upright)
            page.wait_for_function("() => document.querySelectorAll('.glm-grid-rows').length === 0")
            page.set_viewport_size({"width": 844, "height": w})
            page.wait_for_function("() => document.querySelectorAll('.glm-grid-rows').length > 0")
            _settle(page)
            page.set_viewport_size(upright)
            # Wait for the condition, not a fixed time. The lagging query answers the old way up for
            # 150 ms after the turn; the hook re-reads at TURN_SETTLE_MS (120/400/1000 ms). A fixed
            # 400 ms wait raced the hook's own 400 ms re-read and lost on GitHub's slower runner
            # (2026-10-03, v3.16.0 merge). The deadline still fails the test if the hook never
            # catches up after its last re-read.
            page.wait_for_function("() => document.querySelectorAll('.glm-grid-rows').length === 0",
                                   timeout=2500)
            _settle(page)
            got = page.evaluate(_Q_COLS_JS)
            assert got["cols"] == 2 and not got["rows"], (w, got)
            assert got["docW"] <= got["vw"] and got["bodyW"] <= got["bodyCW"], (w, got)
            assert got["right"] <= w, (w, got)
    finally:
        ctx.close()


_Q_ACTS_JS = """() => {
    const row = document.querySelector('.lbm-actsrow');
    const vw = innerWidth;
    // the group rules (.lbm-vsep) are not buttons: only the chips are measured for room to tap
    const chips = [...row.children].filter((c) => !c.classList.contains('lbm-vsep')).map((c) => { const b = c.getBoundingClientRect();
        const e = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2);
        return {t: c.textContent.trim(), l: b.left, r: b.right, top: Math.round(b.top), h: b.height, hit: !!(e && c.contains(e))}; });
    const rb = row.getBoundingClientRect();
    return {chips, scrollW: row.scrollWidth, clientW: row.clientWidth, vw, rowL: rb.left, rowR: rb.right,
            lines: new Set(chips.map((c) => c.top)).size, overflowX: getComputedStyle(row).overflowX}; }"""


def test_the_phone_lightbox_buttons_wrap_onto_lines_with_room_to_tap(phone_q_server, render_browser, monkeypatch):
    """Walk item 8: the phone Lightbox's row of buttons scrolled sideways with its scrollbar drawn across
    them, and looked cramped. Upright at 320, 390 and 430 px the row wraps onto lines instead: every
    button on screen and tappable, none past the row's edges, no sideways scroll, each at least 44 px
    tall. Sideways the actions stay the rail's single column (Q4)."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        _q_tile(page, 0).click()
        page.wait_for_selector(".lbm-actsrow .lbm-similar")
        for w in (320, 390, 430):
            page.set_viewport_size({"width": w, "height": 844})
            page.evaluate("document.querySelector('.lbm-bottom').scrollTop = 1e6")
            _settle(page)
            got = page.evaluate(_Q_ACTS_JS)
            assert len(got["chips"]) >= 6, got
            assert got["scrollW"] <= got["clientW"], (w, got)
            assert got["lines"] >= 2, (w, got)
            for c in got["chips"]:
                assert c["l"] >= got["rowL"] - 0.5 and c["r"] <= got["rowR"] + 0.5 and c["r"] <= w, (w, c)
                assert c["h"] >= 44 and c["hit"], (w, c)
        page.set_viewport_size(LAND)
        page.wait_for_function("() => getComputedStyle(document.querySelector('.lbm-root')).display === 'grid'")
        _settle(page)
        got = page.evaluate(_Q_ACTS_JS)
        lefts = {round(c["l"]) for c in got["chips"]}
        assert len(lefts) == 1 and got["lines"] == len(got["chips"]), "sideways: one column in the rail %r" % got
    finally:
        ctx.close()


# ---------------------------------------------------------------------------
# Session U, phone paging and the Home Screen nudge (Phone Paging and Nudge Handoff.dc.html, U1b-U7b).
# A library deep enough to stack pages: 620 pictures, newest first, so Continuous at 100 a page has seven
# pages to load and the mounted window (five) has pages to drop. Its own server, like phone_q_server.
# PixAI is never reached; the pull's Sync now job is answered in the page.
# ---------------------------------------------------------------------------

_U_ROWS = 620
_U_BASE_MID = 20000


def _u_mid(i):
    """The media id of the i-th newest picture."""
    return str(_U_BASE_MID + _U_ROWS - 1 - i)


def _u_row(i, created):
    w, h = [(832, 1216), (1216, 832), (1024, 1024)][i % 3]
    return {f: "" for f in CATALOG_FIELDS} | {
        "media_id": str(_U_BASE_MID + i), "filename": "u_%04d.png" % i, "task_id": str(70000 + i),
        "prompt_preview": "stacked page %d" % i, "rating": str(1 + (i % 5)),
        "width": str(w), "height": str(h), "model_name": "Probe Model",
        "created_at": created.strftime("%Y-%m-%dT%H:%M:%S.000Z")}


@pytest.fixture()
def phone_u_server(tmp_path_factory, monkeypatch):
    import datetime as _dt
    import logging
    from types import SimpleNamespace

    from PIL import Image
    from werkzeug.serving import make_server

    from tests.conftest import pin_daytime_clock

    wz_log = logging.getLogger("werkzeug")
    wz_level = wz_log.level
    wz_log.setLevel(logging.ERROR)

    root = tmp_path_factory.mktemp("render-harness-phone-u")
    config_path = root / "config.json"
    monkeypatch.setenv("MOONGLADE_DISABLE_WATCH", "1")
    monkeypatch.setattr(core, "_config_path", lambda: config_path)
    monkeypatch.setattr(core, "_cfg", {})
    pin_daytime_clock(monkeypatch)
    (root / "gallery" / "thumbs").mkdir(parents=True, exist_ok=True)
    base = _dt.datetime(2026, 9, 28, 20, 0, 0)
    rows = []
    for i in range(_U_ROWS):
        # row i is the (ROWS-1-i)-th newest: the highest id is the newest picture
        rows.append(_u_row(i, base - _dt.timedelta(minutes=11 * (_U_ROWS - 1 - i))))
        w, h = [(832, 1216), (1216, 832), (1024, 1024)][i % 3]
        th = Image.new("RGB", (w // 16, h // 16), (40 + (i * 7) % 90, 44 + (i * 3) % 70, 90 + (i * 5) % 80))
        th.save(root / "gallery" / "thumbs" / ("%d.jpg" % (_U_BASE_MID + i)), "JPEG")
    save_catalog(root / "catalog.db", rows)
    web_accounts_mod.add_or_update_web_user(_USERNAME, _PASSWORD)
    cfg = json.loads(config_path.read_text()) if config_path.exists() else {}
    cfg["PIXAI_API_KEY"] = "sk-render-harness-fake"
    config_path.write_text(json.dumps(cfg))
    _seed_guide_seen(root)
    _telem = load_telemetry(root)
    _metrics = achievement_metrics(root / "catalog.db")
    _metrics.update(telemetry_metrics(root))
    _ach = compute_achievements(_metrics, sets=_telem.get("sets", {}))
    _today = _dt.date.today().isoformat()
    _earned = [a["id"] for a in _ach["achievements"] if a["earned"]]
    save_ach_state(root, {"seen": _earned, "earned_at": {i: _today for i in _earned}})

    def add_newest(n):
        """n pictures newer than everything, as a sync would bring in. Returns their ids, newest first."""
        extra = [_u_row(_U_ROWS + k, base + _dt.timedelta(minutes=5 * (k + 1))) for k in range(n)]
        save_catalog(root / "catalog.db", extra)
        return [r["media_id"] for r in reversed(extra)]

    server = make_server("127.0.0.1", 0, create_app(root), threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True, name="render-harness-phone-u")
    thread.start()
    try:
        yield SimpleNamespace(base_url="http://127.0.0.1:%d" % server.server_port,
                              config_path=config_path, root=root, add_newest=add_newest)
    finally:
        server.shutdown()
        thread.join(timeout=5)
        wz_log.setLevel(wz_level)


def _u_long_press(page, selector, ms=650):
    """Hold the pointer on an element past the 500 ms long-press, then let go."""
    box = page.locator(selector).first.bounding_box()
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.mouse.down()
    page.wait_for_timeout(ms)
    page.mouse.up()


def _u_store(page, key):
    return page.evaluate("(k) => localStorage.getItem(k)", key)


def test_the_phone_layout_keys_long_press_opens_layout_and_paging_and_a_tap_still_switches(
        phone_u_server, render_browser, monkeypatch):
    """U1b. A tap on ▦ / ▭ still only switches the layout. A 500 ms long-press on either opens one bottom
    sheet with two 44 px segmented rows, Layout (Grid · Feed) and Paging (Pages · Continuous); Pages is
    the default; a choice applies at once and is kept per device; the sheet closes on a tap outside. A
    hairline dot sits under the keys until the first long-press. Control's Library paging row mirrors the
    same value. Opening the phone writes none of it."""
    ctx, page, seen = _q_page(render_browser, phone_u_server, monkeypatch)
    try:
        _q_open(page)
        writes = page.evaluate("window.__qWrites")
        assert not [k for k in writes if k.startswith("mg_phone_paging")], writes
        assert page.locator(".glm-layout .glm-layout-dot").count() == 1, "the one-time dot under the keys"

        # a tap switches the layout and opens nothing
        page.click(".glm-layout button[aria-label=Feed]")
        page.wait_for_selector(".glm-feed")
        _settle(page)
        assert page.locator(".glm-pgsheet").count() == 0
        assert _u_store(page, "mg_phone_layout") == "feed"

        # a long-press opens the sheet and does not switch
        _u_long_press(page, ".glm-layout button[aria-label=Grid]")
        page.wait_for_selector(".glm-pgsheet")
        _settle(page)
        assert _u_store(page, "mg_phone_layout") == "feed", "the long-press is not a tap"
        assert page.locator(".glm-layout-dot").count() == 0, "the dot goes after the first long-press"
        assert _u_store(page, "mg_phone_paging_hint") == "1"
        geo = page.evaluate("""() => [...document.querySelectorAll('.glm-pgrow')].map((r) => ({
            label: r.getAttribute('aria-label'), h: r.getBoundingClientRect().height,
            opts: [...r.querySelectorAll('button')].map((b) => ({t: b.textContent.trim(),
              on: b.getAttribute('aria-checked') === 'true', h: b.getBoundingClientRect().height}))}))""")
        assert [g["label"] for g in geo] == ["Layout", "Paging"], geo
        assert all(abs(g["h"] - 44) < 1 for g in geo), geo
        assert [o["t"] for o in geo[0]["opts"]] == ["▦ Grid", "▭ Feed"], geo
        assert [o["t"] for o in geo[1]["opts"]] == ["Pages", "Continuous"], geo
        assert [o["on"] for o in geo[0]["opts"]] == [False, True], geo
        assert [o["on"] for o in geo[1]["opts"]] == [True, False], geo
        assert all(abs(o["h"] - 32) < 1 for g in geo for o in g["opts"]), geo

        # a choice applies at once, and the sheet stays until a tap outside
        page.click(".glm-pgrow[aria-label=Paging] button:has-text('Continuous')")
        page.wait_for_function("() => localStorage.getItem('mg_phone_paging') === 'continuous'")
        assert page.locator(".glm-pgsheet").count() == 1
        page.click(".glm-pgrow[aria-label=Layout] button:has-text('Grid')")
        page.wait_for_function("() => localStorage.getItem('mg_phone_layout') === 'grid'")
        page.mouse.click(195, 60)
        page.wait_for_selector(".glm-pgsheet", state="detached")

        # Control's row mirrors the same value, and sets it
        page.click(".glm-navitem:has-text('Control')")
        _ctm_section(page, "This phone")   # Library paging is in This phone (look pick B, 2026-11-19)
        page.wait_for_selector(".ctm-paging")
        assert page.locator(".ctm-paging button[aria-checked=true]").inner_text() == "Continuous"
        page.click(".ctm-paging button:has-text('Pages')")
        page.wait_for_function("() => localStorage.getItem('mg_phone_paging') === 'pages'")
        assert page.locator(".ctm-paging button[aria-checked=true]").inner_text() == "Pages"
    finally:
        ctx.close()


_U_CONTINUOUS_JS = "try { localStorage.setItem('mg_phone_paging', 'continuous'); } catch (e) {}"


def _u_libs(seen):
    """The library reads the page made, as (page, page_size) pairs in order."""
    out = []
    for (m, u) in seen:
        if m == "GET" and _LIBRARY_READ.search(u):
            pg = re.search(r"[?&]page=(\d+)", u)
            sz = re.search(r"[?&]page_size=(\d+)", u)
            out.append((int(pg.group(1)) if pg else None, int(sz.group(1)) if sz else None))
    return out


def _u_count(page):
    return page.evaluate("() => (document.querySelector('.glm-pgcount') || {textContent: ''}).textContent")


def _u_to_end(page):
    page.evaluate("(() => { const b = document.querySelector('.glm-body'); b.scrollTop = b.scrollHeight; })()")


def test_continuous_loads_the_next_page_near_the_end_counts_in_the_header_and_ends_quietly(
        phone_u_server, render_browser, monkeypatch):
    """U2a. Continuous at 390 px: "N of M" (mono 9.5 px) before the layout keys and no pager. The next 100
    are asked for as the end comes within 1.5 screens, one request at a time, with the spinner line while
    one is in flight. A failed page leaves the peach "Couldn't load more. Retry" and nothing retries by
    itself; Retry is one request. At the end: "That's all 620." and no more requests."""
    ctx, page, seen = _q_page(render_browser, phone_u_server, monkeypatch, init=_U_CONTINUOUS_JS)
    try:
        del seen[:]                       # the sign-in's own landing is not this document's
        _q_open(page)
        page.wait_for_function("() => (document.querySelector('.glm-pgcount') || {}).textContent === '100 of 620'")
        assert page.locator(".glm-pager").count() == 0, "Continuous has no pager"
        assert _u_libs(seen) == [(1, 100)], _u_libs(seen)
        geo = page.evaluate("""() => { const c = document.querySelector('.glm-pgcount'), k = document.querySelector('.glm-layout');
            const cs = getComputedStyle(c);
            return {before: c.getBoundingClientRect().right <= k.getBoundingClientRect().left, size: cs.fontSize,
                    mono: /mono/i.test(cs.fontFamily)}; }""")
        assert geo == {"before": True, "size": "9.5px", "mono": True}, geo

        # in flight: the spinner line, and one request however much the list is scrolled
        held = []
        page.route(_LIBRARY_READ, lambda r: held.append(r))
        _u_to_end(page)
        page.wait_for_selector(".glm-cfoot .glm-cfoot-spin")
        assert page.locator(".glm-cfoot").inner_text().strip() == "loading…"
        for _ in range(3):
            page.evaluate("document.querySelector('.glm-body').scrollTop -= 40")
            _u_to_end(page)
            page.wait_for_timeout(120)
        assert len(held) == 1, "one request at a time: %d" % len(held)
        page.unroute(_LIBRARY_READ)
        held[0].continue_()
        page.wait_for_function("() => document.querySelector('.glm-pgcount').textContent === '200 of 620'")
        assert _u_libs(seen)[-1] == (2, 100), _u_libs(seen)
        assert page.locator(".glm-tile").count() >= 200, "the second page is stacked under the first"

        # a failure: the peach line, and no automatic retry
        fails = []
        page.route(_LIBRARY_READ, lambda r: (fails.append(r.request.url),
                                             _q_json(r, {"error": "the harness says no"}, status=500))[1])
        _u_to_end(page)
        page.wait_for_selector(".glm-cfoot-retry")
        line = page.evaluate("""() => { const b = document.querySelector('.glm-cfoot-retry');
            return {t: b.textContent.trim(), c: getComputedStyle(b).color, h: b.getBoundingClientRect().height,
                    peach: getComputedStyle(document.documentElement).getPropertyValue('--peach').trim()}; }""")
        assert line["t"] == "Couldn't load more. Retry", line
        assert line["h"] >= 44, line
        for _ in range(3):
            page.evaluate("document.querySelector('.glm-body').scrollTop -= 60")
            _u_to_end(page)
            page.wait_for_timeout(150)
        page.wait_for_timeout(1200)
        assert len(fails) == 1, "no automatic retry: %r" % fails
        page.unroute(_LIBRARY_READ)
        before = len(_u_libs(seen))
        page.click(".glm-cfoot-retry")
        page.wait_for_function("() => document.querySelector('.glm-pgcount').textContent === '300 of 620'")
        assert len(_u_libs(seen)) == before + 1 and _u_libs(seen)[-1] == (3, 100), _u_libs(seen)

        # to the end
        for _ in range(12):
            if _u_count(page) == "620 of 620":
                break
            _u_to_end(page)
            page.wait_for_timeout(300)
        page.wait_for_function("() => document.querySelector('.glm-pgcount').textContent === '620 of 620'")
        page.wait_for_selector(".glm-cfoot-dim:has-text(\"That's all 620.\")")
        n = len(_u_libs(seen))
        _u_to_end(page)
        page.wait_for_timeout(600)
        assert len(_u_libs(seen)) == n, "nothing is asked for after the end"
    finally:
        ctx.close()


def test_continuous_pages_are_50_under_data_saver_on_a_metered_connection_and_a_switch_starts_at_the_top(
        phone_u_server, render_browser, monkeypatch):
    """U2a's Data saver line: on a metered connection (Auto, cellular) Continuous asks for 50 a page. And a
    switch from Pages (on page 2) to Continuous starts the stacked list over from page 1 at the top."""
    ctx, page, seen = _q_page(render_browser, phone_u_server, monkeypatch, connection={"type": "cellular"})
    try:
        _q_open(page)
        page.wait_for_selector(".glm-pager")
        page.click(".glm-pager .glm-metal:has-text('Next')")
        page.wait_for_function("() => /Page 2 of/.test((document.querySelector('.glm-pager-info') || {}).textContent || '')")
        _u_long_press(page, ".glm-layout button[aria-label=Grid]")
        page.wait_for_selector(".glm-pgsheet")
        page.click(".glm-pgrow[aria-label=Paging] button:has-text('Continuous')")
        page.mouse.click(195, 60)
        page.wait_for_function("() => (document.querySelector('.glm-pgcount') || {}).textContent === '50 of 620'")
        assert _u_libs(seen)[-1] == (1, 50), _u_libs(seen)
        since = len(_u_libs(seen)) - 1
        assert page.evaluate("document.querySelector('.glm-body').scrollTop") == 0
        top = page.evaluate("document.querySelector('.glm-tile').getAttribute('data-mid')")
        assert top == _u_mid(0), "the stacked list starts at the newest picture"
        _u_to_end(page)
        page.wait_for_function("() => document.querySelector('.glm-pgcount').textContent === '100 of 620'")
        page.wait_for_timeout(700)
        # one page, not a run of them: the 50 new pictures grow the window page the view is in at its foot,
        # which must not drag the view down after them (and so ask again)
        assert _u_libs(seen)[since:] == [(1, 50), (2, 50)], _u_libs(seen)[since:]
        assert _u_count(page) == "100 of 620"
    finally:
        ctx.close()


def _u_marker_init(mid):
    """Seed the 'last seen' marker on the NEXT document (see _q_seed_marker) at a picture of this library,
    left at 21:40 UTC."""
    import datetime as _dt
    at = int(_dt.datetime(2026, 9, 28, 21, 40, tzinfo=_dt.timezone.utc).timestamp() * 1000)
    return ("if (sessionStorage.getItem('__qSeedNext') === '1') {"
            " sessionStorage.removeItem('__qSeedNext');"
            " localStorage.setItem('mg_phone_seen', JSON.stringify({id: '%s', ts: 0, at: %d})); }" % (mid, at))


def test_a_pull_over_continuous_prepends_above_the_rule_and_keeps_every_loaded_page(
        phone_u_server, render_browser, monkeypatch):
    """U3a. Over a stacked list: ↑ Newest scrolls to the top and unloads nothing; a pull (at the top) runs
    Sync now once, then puts the new pictures ABOVE the rule -- which stays with the marker picture --
    and keeps every page already loaded; N grows by the new count and M refreshes. It reads the top of
    the walk once (the new run meets the loaded list on page 1), and leaves the marker where it was."""
    ctx, page, seen = _q_page(render_browser, phone_u_server, monkeypatch,
                              init=_U_CONTINUOUS_JS + "\n" + _u_marker_init(_u_mid(0)))
    runs = []
    try:
        _q_seed_marker(page)
        _q_open(page)
        page.route("**/api/panel/run", lambda r: (runs.append(1), _q_json(r, {"ok": True, "action": "sync"}))[1])
        page.route("**/api/panel/status", lambda r: _q_json(r, {"status": "done", "lines": []}))
        page.wait_for_function("() => (document.querySelector('.glm-pgcount') || {}).textContent === '100 of 620'")
        assert page.locator(".glm-newrule").count() == 0, "nothing is new since the marker yet"
        _u_to_end(page)
        page.wait_for_function("() => document.querySelector('.glm-pgcount').textContent === '200 of 620'")

        # ↑ Newest: back to the top, nothing unloaded
        page.evaluate("document.querySelector('.glm-body').scrollTop = 3000")
        page.wait_for_selector(".glm-newest")
        page.click(".glm-newest")
        page.wait_for_function("() => document.querySelector('.glm-body').scrollTop === 0", timeout=5000)
        assert _u_count(page) == "200 of 620"
        assert page.evaluate("document.querySelectorAll('.glm-tile').length") >= 200

        # three arrive; the pull prepends them above the rule and keeps both pages
        fresh = phone_u_server.add_newest(3)
        page.evaluate("window.__qWrites.length = 0")
        reads = len(_u_libs(seen))
        _settle(page)
        release = _q_touch_drag(page, 195, 300, 450)
        _settle(page)
        release()
        page.wait_for_function("() => !!document.querySelector('.ptr.syncing')")
        page.wait_for_function("() => !document.querySelector('.ptr.syncing')", timeout=15_000)
        page.wait_for_function("() => document.querySelector('.glm-pgcount').textContent === '203 of 623'")
        assert runs == [1], runs
        assert _u_libs(seen)[reads:] == [(1, 100)], "one read of the top: %r" % _u_libs(seen)[reads:]
        got = page.evaluate("""() => { const rule = document.querySelector('.glm-newrule');
            const above = rule.previousElementSibling;
            return {rule: rule.textContent.trim(),
                    above: [...above.querySelectorAll('.glm-tile')].map((t) => t.getAttribute('data-mid')).sort(),
                    tiles: document.querySelectorAll('.glm-tile').length}; }""")
        assert got["rule"] == "3 new since 21:40", got
        assert got["above"] == sorted(fresh), got
        assert got["tiles"] >= 203, "every page already loaded is kept: %r" % got
        assert "mg_phone_seen" not in page.evaluate("window.__qWrites"), "a pull leaves the marker where it was"
    finally:
        ctx.close()


_U_WINDOW_JS = """() => { const b = document.querySelector('.glm-body');
    return {pages: [...document.querySelectorAll('.glm-cpage')].map((e) => Number(e.dataset.page)),
            spacers: [...document.querySelectorAll('.glm-cpage-spacer')].map((e) => [Number(e.dataset.page), e.offsetHeight]),
            tiles: document.querySelectorAll('.glm-tile').length, sh: b.scrollHeight, st: b.scrollTop}; }"""

_U_TILE_Y_JS = """(m) => { const b = document.querySelector('.glm-body');
    const t = document.querySelector('.glm-tile[data-mid="' + m + '"]');
    if (!t) return null;
    const r = t.getBoundingClientRect(), hb = b.getBoundingClientRect();
    return {y: r.top - hb.top + b.scrollTop, inView: r.top >= hb.top - 1 && r.bottom <= hb.bottom + 1}; }"""


def _u_load_all(page, total=620):
    want = "%d of %d" % (total, total)
    for _ in range(24):
        if _u_count(page) == want:
            break
        _u_to_end(page)
        page.wait_for_timeout(250)
    page.wait_for_function("(w) => document.querySelector('.glm-pgcount').textContent === w", arg=want)
    _settle(page)


def test_continuous_mounts_at_most_five_pages_with_exact_spacers_and_the_viewer_crosses_page_edges(
        phone_u_server, render_browser, monkeypatch):
    """U4a. The viewer's › past the last loaded picture asks for the next page and lands on the picture
    after it, by id, counting its place in the whole walk; ‹ steps back across the edge. With everything
    loaded, at most five pages of 100 are in the DOM and the rest are spacers of exactly the height the
    page had: the list's height does not change as pages drop and mount, and a picture comes back to
    the very same place. Closing the viewer on a picture in a dropped page mounts that page and brings
    the picture into view."""
    ctx, page, seen = _q_page(render_browser, phone_u_server, monkeypatch, init=_U_CONTINUOUS_JS)
    try:
        _q_open(page)
        page.wait_for_function("() => (document.querySelector('.glm-pgcount') || {}).textContent === '100 of 620'")

        # the viewer crosses the first page edge by id. It walks there from the top picture (the grid stays
        # at the top, so its own footer is far out of reach and only the viewer can ask for page 2)
        page.locator('.glm-tile[data-mid="%s"]' % _u_mid(0)).click()
        page.wait_for_function("() => (document.querySelector('.lbm-index') || {}).textContent === '1'")
        for _ in range(99):
            page.keyboard.press("ArrowRight")
        page.wait_for_function("() => document.querySelector('.lbm-index').textContent === '100'")
        assert page.locator(".lbm-total").inner_text() == "of 620"
        reads = len(_u_libs(seen))
        page.click(".lbm-next")
        page.wait_for_function("() => document.querySelector('.lbm-index').textContent === '101'")
        assert _u_libs(seen)[reads:] == [(2, 100)], _u_libs(seen)[reads:]
        assert page.locator(".lbm-hero img").get_attribute("src").endswith("/full/" + _u_mid(100))
        assert page.locator(".lbm-thumb").count() == 100, "the film strip is the window page the picture is on"
        page.click(".lbm-prev")
        page.wait_for_function("() => document.querySelector('.lbm-index').textContent === '100'")
        assert page.locator(".lbm-hero img").get_attribute("src").endswith("/full/" + _u_mid(99))
        page.click(".lbm-close")
        page.wait_for_selector(".lbm-root", state="detached")

        # everything loaded: at most five pages mounted, spacers for the rest
        _u_load_all(page)
        w = page.evaluate(_U_WINDOW_JS)
        assert len(w["pages"]) <= 5 and w["tiles"] <= 500, w
        assert len(w["spacers"]) == 7 - len(w["pages"]) and all(h > 0 for _, h in w["spacers"]), w

        # exact spacers: the height of the list holds, and a picture comes back to the same place
        at = page.evaluate(_U_TILE_Y_JS, _u_mid(600))
        assert at, "the last page is mounted at the bottom"
        page.evaluate("document.querySelector('.glm-body').scrollTop = 0")
        page.wait_for_function("() => !document.querySelector('.glm-cpage[data-page=\"6\"]')")
        _settle(page)
        top = page.evaluate(_U_WINDOW_JS)
        assert 0 in top["pages"] and len(top["pages"]) <= 5, top
        assert abs(top["sh"] - w["sh"]) <= 1, "the list's height holds as pages drop and mount: %r" % ((w["sh"], top["sh"]),)
        page.evaluate("(y) => { document.querySelector('.glm-body').scrollTop = y; }", w["st"])
        page.wait_for_selector('.glm-cpage[data-page="6"]')
        _settle(page)
        back = page.evaluate(_U_TILE_Y_JS, _u_mid(600))
        assert abs(back["y"] - at["y"]) <= 1, "the picture comes back to the same place: %r" % ((at, back),)

        # the viewer, opened on a picture in a dropped page, closes back onto it
        assert page.locator('.glm-tile[data-mid="%s"]' % _u_mid(5)).count() == 0, "page 0 is dropped at the bottom"
        page.evaluate("(m) => document.dispatchEvent(new CustomEvent('mg-open-details', {detail: {mid: m}}))", _u_mid(5))
        page.wait_for_selector(".idm-root .idm-lb")
        page.click(".idm-lb")
        page.wait_for_function("() => (document.querySelector('.lbm-index') || {}).textContent === '6'")
        page.click(".lbm-close")
        page.wait_for_selector(".lbm-root", state="detached")
        page.wait_for_selector('.glm-tile[data-mid="%s"]' % _u_mid(5))
        _settle(page)
        assert page.evaluate(_U_TILE_Y_JS, _u_mid(5))["inView"], "the picture is back in view"
        assert len(page.evaluate(_U_WINDOW_JS)["pages"]) <= 5
    finally:
        ctx.close()


def test_continuous_holds_its_window_through_a_turn_and_back(phone_u_server, render_browser, monkeypatch):
    """U4a with Q4: deep in a stacked list, a turn to landscape and back keeps at most five pages mounted,
    upright is two columns again, and nothing scrolls sideways (the #75 symptom, measured here, not fixed)."""
    ctx, page, seen = _q_page(render_browser, phone_u_server, monkeypatch, init=_U_CONTINUOUS_JS)
    try:
        _q_open(page)
        _u_load_all(page)
        page.evaluate("document.querySelector('.glm-body').scrollTop = document.querySelector('.glm-body').scrollHeight / 2")
        _settle(page)
        page.set_viewport_size(LAND)
        page.wait_for_function("() => document.querySelectorAll('.glm-grid-rows').length > 0")
        _settle(page)
        assert len(page.evaluate(_U_WINDOW_JS)["pages"]) <= 5
        page.set_viewport_size(PHONE)
        page.wait_for_function("() => document.querySelectorAll('.glm-grid-rows').length === 0", timeout=2500)
        _settle(page)
        got = page.evaluate(_Q_COLS_JS)
        cols = page.evaluate("() => document.querySelector('.glm-cpage .glm-grid').querySelectorAll(':scope > .glm-col').length")
        assert cols == 2 and not got["rows"], (cols, got)
        assert got["docW"] <= got["vw"] and got["bodyW"] <= got["bodyCW"] and got["right"] <= PHONE["width"], got
        assert len(page.evaluate(_U_WINDOW_JS)["pages"]) <= 5
    finally:
        ctx.close()


def _u_press_tile(page, i):
    """Long-press the tile of the i-th newest picture (scrolled to the middle of the view first)."""
    sel = '.glm-tile[data-mid="%s"]' % _u_mid(i)
    page.evaluate("(s) => document.querySelector(s).scrollIntoView({block: 'center'})", sel)
    _settle(page)
    _u_long_press(page, sel)


def _u_selected(page):
    return page.evaluate("() => { const c = document.querySelector('.glm-selcount b'); return c ? Number(c.textContent) : null; }")


def test_continuous_selection_survives_loading_ranges_by_long_press_and_a_filter_change_can_be_undone(
        phone_u_server, render_browser, monkeypatch):
    """U5a + U5c in Continuous. A long-press arms select mode; in select mode a second long-press selects
    everything between the last ticked tile and it. "All loaded (L)" ticks every loaded picture, and the
    ticks are kept by id while the next page loads. A filter change clears the selection with a 10 s Undo
    that hands it back."""
    ctx, page, seen = _q_page(render_browser, phone_u_server, monkeypatch, init=_U_CONTINUOUS_JS)
    try:
        _q_open(page)
        page.wait_for_function("() => (document.querySelector('.glm-pgcount') || {}).textContent === '100 of 620'")
        _u_press_tile(page, 2)
        page.wait_for_selector(".glm-selcount")
        assert _u_selected(page) == 1
        assert page.locator(".glm-allloaded").inner_text() == "All loaded (100)"
        _u_press_tile(page, 9)
        page.wait_for_function("() => Number(document.querySelector('.glm-selcount b').textContent) === 8")
        ticked = page.evaluate("() => [...document.querySelectorAll('.glm-tile.sel')].map((t) => t.getAttribute('data-mid')).sort()")
        assert ticked == sorted(_u_mid(i) for i in range(2, 10)), ticked
        assert page.locator(".glm-rangecard").count() == 0, "a range that is all loaded needs no card"

        page.click(".glm-allloaded")
        page.wait_for_function("() => Number(document.querySelector('.glm-selcount b').textContent) === 100")
        _u_to_end(page)
        page.wait_for_function("() => document.querySelector('.glm-allloaded').textContent === 'All loaded (200)'")
        assert _u_selected(page) == 100, "ticks are kept by id while the next page loads"

        page.click(".glm-bar2 .glm-metal:has-text('Images')")
        page.wait_for_function("() => Number(document.querySelector('.glm-selcount b').textContent) === 0")
        toast = page.locator(".mgcu-toast")
        assert "The filter changed, so the selection was cleared." in toast.inner_text()
        page.click(".mgcu-toast-undo")
        page.wait_for_function("() => Number(document.querySelector('.glm-selcount b').textContent) === 100")
    finally:
        ctx.close()


def test_pages_range_select_reaches_pictures_not_loaded_and_the_confirm_counts_them_all(
        phone_u_server, render_browser, monkeypatch):
    """U5c across pages. Tick place 11 on page 1, turn to page 3, long-press place 251: places 11-251 are
    selected -- 51 of them on screen, 190 not loaded. A card says so for 4 s; their ids are read (one read
    at the route's largest page) before Actions opens, and the Actions sheet counts all 241."""
    ctx, page, seen = _q_page(render_browser, phone_u_server, monkeypatch)
    try:
        _q_open(page)
        _u_press_tile(page, 10)
        page.wait_for_selector(".glm-selcount")
        for want in (2, 3):
            page.evaluate("document.querySelector('.glm-pager').scrollIntoView({block: 'center'})")
            page.click(".glm-pager .glm-metal:has-text('Next')")
            page.wait_for_function("(n) => new RegExp('Page ' + n + ' of').test((document.querySelector('.glm-pager-info') || {}).textContent || '')", arg=want)
        reads = len(_u_libs(seen))
        held = []
        page.route(_LIBRARY_READ, lambda r: held.append(r))
        _u_press_tile(page, 250)
        page.wait_for_selector(".glm-rangecard")
        assert page.locator(".glm-rangecard").inner_text() == "Selected 241, including 190 not loaded yet."
        assert page.locator(".glm-pill-accent:has-text('Actions')").is_disabled(), "Actions waits for the read"
        assert _u_selected(page) == 52, "the place first ticked and the 51 on screen are selected at once"
        page.wait_for_function("(n) => n > 0", arg=len(held))
        page.unroute(_LIBRARY_READ)
        for r in held:
            r.continue_()
        page.wait_for_function("() => Number(document.querySelector('.glm-selcount b').textContent) === 241")
        assert _u_libs(seen)[reads:] == [(1, 200)], _u_libs(seen)[reads:]
        assert not page.locator(".glm-pill-accent:has-text('Actions')").is_disabled()
        page.click(".glm-pill-accent:has-text('Actions')")
        page.wait_for_selector(".glm-sheet")
        assert page.locator(".glm-sheet-title").first.inner_text().startswith("241 selected")
        page.wait_for_selector(".glm-rangecard", state="detached", timeout=6000)
    finally:
        ctx.close()


_U_IOS_SAFARI = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
                 "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")
_U_IOS_CHROME = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
                 "(KHTML, like Gecko) CriOS/126.0.6478.54 Mobile/15E148 Safari/604.1")

# A browser offering its own install prompt, as Android Chrome does: the event the gallery holds back for
# the strip. Its prompt() only counts; nothing is installed.
_U_OFFER_INSTALL_JS = """() => {
    const e = new Event('beforeinstallprompt', {cancelable: true});
    e.prompt = () => { window.__prompted = (window.__prompted || 0) + 1; return Promise.resolve(); };
    e.userChoice = Promise.resolve({outcome: 'dismissed'});
    window.__offer = e;
    window.dispatchEvent(e);
    return e.defaultPrevented; }"""


def _u_phone(render_browser, server, monkeypatch, ua=None, viewport=None):
    monkeypatch.setattr(core, "_config_path", lambda: server.config_path)
    opts = {"user_agent": ua} if ua else {}
    ctx = render_browser.new_context(viewport=viewport or PHONE, device_scale_factor=1, has_touch=True,
                                     is_mobile=True, base_url=server.base_url, timezone_id="UTC", **opts)
    ctx.set_default_timeout(10_000)
    ctx.add_init_script(_Q_WRITES_JS)
    return ctx, ctx.new_page()


def _u_landed(page):
    """The gallery a sign-in lands on, settled."""
    page.wait_for_selector(".glm-tile")
    _freeze_motion(page)
    _dismiss_any_achievement_toast(page)
    _settle(page)


def test_the_home_screen_nudge_shows_once_after_sign_in_on_ios_safari_with_a_bubble_at_share(
        phone_u_server, render_browser, monkeypatch):
    """U6c + U7b on iOS Safari. Right after a sign-in: a 36 px strip under the pill row, pushing the grid
    down, "Add to Home Screen for full screen ›" and ✕. Its tap shows the bubble 12 px above Safari's
    toolbar with ▼ (▲ under the top, held sideways); any tap closes it, and so do 8 s. A reload does not
    show the strip again; the next sign-in does, until ✕ -- which is kept on this phone, and is the only
    write. iOS Chrome sees nothing."""
    ctx, page = _u_phone(render_browser, phone_u_server, monkeypatch, ua=_U_IOS_SAFARI)
    try:
        _login(page)
        _u_landed(page)
        page.wait_for_selector(".glm-nudge")
        geo = page.evaluate("""() => { const s = document.querySelector('.glm-nudge').getBoundingClientRect();
            const bar = document.querySelector('.glm-bar2').getBoundingClientRect();
            const grid = document.querySelector('.glm-grid').getBoundingClientRect();
            const x = document.querySelector('.glm-nudge-x').getBoundingClientRect();
            const go = document.querySelector('.glm-nudge-go');
            return {h: s.height, w: s.width, under: s.top >= bar.bottom - 0.5, pushes: grid.top >= s.bottom,
                    text: go.textContent, color: getComputedStyle(go).color, xw: x.width, vw: innerWidth}; }""")
        assert abs(geo["h"] - 36) < 1 and geo["under"] and geo["pushes"], geo
        assert geo["text"] == "Add to Home Screen for full screen ›", geo
        assert geo["xw"] >= 44 and geo["w"] >= geo["vw"] - 24, geo
        assert [k for k in page.evaluate("window.__qWrites") if k.startswith("mg_phone_")] == [], "nothing writes on open"

        page.click(".glm-nudge-go")
        page.wait_for_selector(".mgnudge-bubble.bottom")
        b = page.evaluate("""() => { const r = document.querySelector('.mgnudge-bubble').getBoundingClientRect();
            const card = document.querySelector('.mgnudge-card').getBoundingClientRect();
            const arrow = document.querySelector('.mgnudge-arrow').getBoundingClientRect();
            return {gap: innerHeight - r.bottom, text: document.querySelector('.mgnudge-card').textContent,
                    arrow: document.querySelector('.mgnudge-arrow').textContent, below: arrow.top >= card.bottom - 0.5,
                    centred: Math.abs((arrow.left + arrow.right) / 2 - innerWidth / 2) < 2}; }""")
        assert abs(b["gap"] - 12) < 1 and b["arrow"] == "▼" and b["below"] and b["centred"], b
        assert b["text"] == 'Tap Share below, then "Add to Home Screen".', b
        page.mouse.click(195, 420)
        page.wait_for_selector(".mgnudge-bubble", state="detached")

        # held sideways: under the top, pointing up; and it goes by itself after 8 s
        page.set_viewport_size(LAND)
        page.wait_for_selector(".glm-nudge-go")
        page.evaluate("document.querySelector('.glm-nudge-go').click()")
        page.wait_for_selector(".mgnudge-bubble.top")
        t = page.evaluate("""() => { const r = document.querySelector('.mgnudge-bubble').getBoundingClientRect();
            const card = document.querySelector('.mgnudge-card').getBoundingClientRect();
            const arrow = document.querySelector('.mgnudge-arrow').getBoundingClientRect();
            return {top: r.top, arrow: document.querySelector('.mgnudge-arrow').textContent, above: arrow.bottom <= card.top + 0.5,
                    text: document.querySelector('.mgnudge-card').textContent}; }""")
        assert abs(t["top"] - 12) < 1 and t["arrow"] == "▲" and t["above"], t
        assert t["text"] == 'Tap Share above, then "Add to Home Screen".', t
        page.wait_for_selector(".mgnudge-bubble", state="detached", timeout=9500)
        page.set_viewport_size(PHONE)

        # once: a reload does not show it again
        _visit(page, "/")
        _u_landed(page)
        page.wait_for_timeout(300)
        assert page.locator(".glm-nudge").count() == 0, "a reload is not a sign-in"

        # the next sign-in does, until ✕ -- kept on this phone
        _login(page)
        _u_landed(page)
        page.wait_for_selector(".glm-nudge")
        page.click(".glm-nudge-x")
        page.wait_for_selector(".glm-nudge", state="detached")
        assert _u_store(page, "mg_phone_nudge_off") == "1"
        _login(page)
        _u_landed(page)
        page.wait_for_timeout(300)
        assert page.locator(".glm-nudge").count() == 0, "waved off on this phone"
    finally:
        ctx.close()

    # iOS Chrome cannot add the app the same way: nothing
    ctx, page = _u_phone(render_browser, phone_u_server, monkeypatch, ua=_U_IOS_CHROME)
    try:
        _login(page)
        _u_landed(page)
        page.wait_for_timeout(300)
        assert page.locator(".glm-nudge").count() == 0
    finally:
        ctx.close()


def test_the_home_screen_nudge_fires_the_browsers_own_install_prompt_where_one_is_offered(
        phone_u_server, render_browser, monkeypatch):
    """U7b on Android: no strip until the browser offers its install prompt; then the strip holds the
    offer back, and its tap fires that prompt -- once. Afterwards the browser no longer offers it here,
    so the strip goes. No bubble."""
    ctx, page = _u_phone(render_browser, phone_u_server, monkeypatch)
    try:
        _login(page)
        _u_landed(page)
        page.wait_for_timeout(300)
        assert page.locator(".glm-nudge").count() == 0, "no offer, no strip"
        assert page.evaluate(_U_OFFER_INSTALL_JS) is True, "the offer is held back for the strip"
        page.wait_for_selector(".glm-nudge")
        page.click(".glm-nudge-go")
        page.wait_for_function("() => window.__prompted === 1")
        page.wait_for_selector(".glm-nudge", state="detached")
        assert page.locator(".mgnudge-bubble").count() == 0
        assert page.evaluate("window.__prompted") == 1
    finally:
        ctx.close()


# ---------------------------------------------------------------------------
# The owner's walk of the R-Y build (2026-10-04): two doors in the header. The gift box is for
# rewards only; the inbox has its own ✉ button beside it. Each opens its own panel, and opening
# one closes the other. On the phone the Inbox sheet loses its Gifts tab. PixAI is never reached:
# the account read and every /api/inbox read are answered in the page.
# ---------------------------------------------------------------------------

def _rf_iso(days):
    import datetime as _dt
    return (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _rf_account(expiring=True, social=False):
    """A linked account: 13 free cards, 5 of them lapsing in two days unless `expiring` is off.
    `social` adds what makes the header's right cluster its full width: the followers and following
    chip and a daily claim waiting (#72)."""
    acct = {"credits": 46200, "cards": 13, "cards_by": [
        {"name": "Tsubaki.3", "count": 5, "category": "image", "expires": "",
         "expiry_counts": [{"expires_at": _rf_iso(2), "count": 5}] if expiring else []},
        {"name": "Daily recipe", "count": 8, "category": "image", "expires": "", "expiry_counts": []}]}
    if social:
        acct.update({"followers": 1234, "following": 567, "claim_credits": 2000, "claim_ids": ["daily-credit"]})
    return acct


def _rf_items():
    art = {"id": "17886", "title": "Moonwell Vigil", "thumb": "", "media_id": "100"}
    return [
        {"id": "n1", "type": "COMMENT", "cat": "comment", "unread": True, "created_at": _rf_iso(-0.1),
         "users": [{"id": "u1", "name": "kurone"}], "artwork": art, "content": "the hair light is unreal"},
        {"id": "n2", "type": "LIKE", "cat": "like", "unread": True, "created_at": _rf_iso(-0.2),
         "users": [{"id": "u2", "name": "Aster"}], "artwork": art, "content": ""},
        {"id": "n3", "type": "FOLLOW", "cat": "follow", "unread": True, "created_at": _rf_iso(-1),
         "users": [{"id": "u3", "name": "Ilya"}], "artwork": None, "content": ""},
        {"id": "n4", "type": "NEWS", "cat": "news", "unread": False, "created_at": _rf_iso(-2),
         "users": [], "artwork": None, "content": "Tsubaki.3 now supports 4K"},
    ]


_RF_GIFTS = {"gifts": [{"id": "g1", "what": "3 Tsubaki.3 cards", "status": "PENDING", "expires_at": ""}],
             "bonuses": [], "has_thread": True, "my_name": "Harness", "read_only": False}
_RF_EVENTS = [
    {"label": "zeta", "title": "Zeta", "link": "https://pixai.art/en/event/zeta",
     "image": "https://banners.test/zeta.png", "end": ""},
    {"label": "anniversary", "title": "4th anniversary", "link": "https://pixai.art/en/event/4th-anniversary",
     "image": "https://banners.test/missing.png", "end": ""},
]
_RF_BANNER_SIZE = (1200, 300)          # a 4:1 banner, so "its own aspect" is not the 3:1 fallback


def _rf_routes(page, count=None, events=None, gifts=None, account=None):
    """Answer the account read and every inbox read in the page. Returns the inbox POSTs seen."""
    from io import BytesIO

    from PIL import Image
    count = count if count is not None else {"total": 7, "unread": 5, "gifts": 2}
    buf = BytesIO()
    Image.new("RGB", _RF_BANNER_SIZE, (90, 60, 150)).save(buf, "PNG")
    png = buf.getvalue()
    page.route(re.compile(r"/api/account(\?|$)"), lambda r: _q_json(r, account or _rf_account()))
    page.route(re.compile(r"/api/inbox/count(\?|$)"), lambda r: _q_json(r, dict(count, csrf="harness")))
    page.route(re.compile(r"/api/inbox(\?|$)"), lambda r: _q_json(r, {
        "items": _rf_items(), "cursor": None, "has_more": False, "csrf": "harness", "read_only": False}))
    page.route(re.compile(r"/api/inbox/gifts(\?|$)"), lambda r: _q_json(r, dict(gifts or _RF_GIFTS, csrf="harness")))
    page.route(re.compile(r"/api/inbox/events(\?|$)"), lambda r: _q_json(
        r, {"events": _RF_EVENTS if events is None else events}))
    page.route("https://banners.test/zeta.png", lambda r: r.fulfill(status=200, content_type="image/png", body=png))
    page.route("https://banners.test/missing.png", lambda r: r.fulfill(status=404, body=b""))
    posts = []
    page.on("request", lambda rq: posts.append(rq.url) if rq.method == "POST" and "/api/inbox" in rq.url else None)
    return posts


def _rf_desktop(logged_in_page, init=None, **routes):
    page = logged_in_page(width=1400, height=1000)
    posts = _rf_routes(page, **routes)
    if init:
        page.add_init_script(init)
    _visit(page, "/")
    page.wait_for_selector(".ib-door.inbox")
    page.wait_for_selector(".ib-door.gift")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    return page, posts


_RF_DOORS_JS = """() => {
  const r = (el) => { const b = el.getBoundingClientRect(); return {l: b.left, r: b.right, t: b.top, w: b.width, h: b.height}; };
  const inbox = document.querySelector('.ib-door.inbox'), gift = document.querySelector('.ib-door.gift');
  const chip = document.querySelector('.mgx-sepright button.mgx-cred');
  const badge = (el) => { const b = el.querySelector('.ib-badge'); return b ? b.textContent : null; };
  return {inbox: r(inbox), gift: r(gift), chip: r(chip), inboxBadge: badge(inbox), giftBadge: badge(gift),
          inboxTitle: inbox.title, giftTitle: gift.title, inboxLabel: inbox.getAttribute('aria-label'),
          icon: (() => { const i = inbox.querySelector('.ib-inboxic'); if (!i) return null;
            const b = i.getBoundingClientRect(); return {w: b.width, h: b.height, bg: getComputedStyle(i).backgroundImage}; })(),
          glyph: (inbox.querySelector('.ib-inboxglyph') || {}).textContent || '',
          glyphIcon: !!inbox.querySelector('.ib-inboxglyph svg'),
          inboxBadgeBg: inbox.querySelector('.ib-badge') && getComputedStyle(inbox.querySelector('.ib-badge')).backgroundColor,
          giftBadgeBg: gift.querySelector('.ib-badge') && getComputedStyle(gift.querySelector('.ib-badge')).backgroundColor,
          giftArt: getComputedStyle(gift).backgroundImage, inboxArt: getComputedStyle(inbox).backgroundImage};
}"""


def test_the_header_has_an_inbox_door_then_the_gift_box_then_the_credits_chip(logged_in_page):
    """Owner's walk, ruling 1. Left of the credits chip: ✉ Inbox, then 🎁 Gift box, twins at 30 x 30
    with an 8 px gap between each. ✉ carries the unread notifications, 🎁 only the pending gifts, each
    with the lavender badge and nothing at 0; ✉ caps at 99+. ✉ draws the owner's mailbox at the gift
    box's 22 px -- here the app's own module copy, since this install's pack has none."""
    page, _ = _rf_desktop(logged_in_page)
    page.wait_for_selector(".ib-door.inbox .ib-inboxic[style*='background-image']")
    g = page.evaluate(_RF_DOORS_JS)
    for k in ("inbox", "gift"):
        assert abs(g[k]["w"] - 30) < 0.5 and abs(g[k]["h"] - 30) < 0.5, g
    assert abs(g["gift"]["l"] - g["inbox"]["r"] - 8) < 1, ("8 px from ✉ to 🎁", g)
    assert abs(g["chip"]["l"] - g["gift"]["r"] - 8) < 1, ("8 px from 🎁 to the credits chip", g)
    assert (g["inboxBadge"], g["giftBadge"]) == ("5", "2"), g
    assert g["inboxBadgeBg"] == g["giftBadgeBg"], g
    assert (g["inboxTitle"], g["giftTitle"]) == ("PixAI inbox", "Gift box"), g
    assert g["inboxLabel"] == "Inbox, 5 new", g
    assert g["icon"] and abs(g["icon"]["w"] - 22) < 0.5 and abs(g["icon"]["h"] - 22) < 0.5, g
    assert g["icon"]["bg"].startswith('url("data:image/webp;base64,'), ("the module's mailbox", g)
    assert g["glyph"] == "", ("no ✉ glyph while the picture loads", g)
    assert "gift.png" in g["giftArt"] and "gift.png" not in g["inboxArt"], g

    page.unroute(re.compile(r"/api/inbox/count(\?|$)"))
    page.route(re.compile(r"/api/inbox/count(\?|$)"), lambda r: _q_json(
        r, {"total": 0, "unread": 0, "gifts": 0, "csrf": "harness"}))
    _visit(page, "/")
    page.wait_for_selector(".ib-door.gift")
    _settle(page)
    g = page.evaluate(_RF_DOORS_JS)
    assert (g["inboxBadge"], g["giftBadge"]) == (None, None), ("no badge at 0", g)

    page.unroute(re.compile(r"/api/inbox/count(\?|$)"))
    page.route(re.compile(r"/api/inbox/count(\?|$)"), lambda r: _q_json(
        r, {"total": 120, "unread": 120, "gifts": 0, "csrf": "harness"}))
    _visit(page, "/")
    page.wait_for_selector(".ib-door.inbox .ib-badge")
    g = page.evaluate(_RF_DOORS_JS)
    assert (g["inboxBadge"], g["giftBadge"]) == ("99+", None), g


_RF_PANEL_JS = """() => {
  const p = document.querySelector('.ib-panel');
  if (!p) return null;
  const b = p.getBoundingClientRect();
  return {label: p.getAttribute('aria-label'), title: (p.querySelector('.ib-title') || {}).textContent || '',
          w: b.width, z: getComputedStyle(p).zIndex,
          tabs: [...p.querySelectorAll('.ib-chip')].map((c) => c.textContent),
          labs: [...p.querySelectorAll('.ib-lab')].map((c) => c.textContent),
          rows: p.querySelectorAll('.ib-row').length, events: p.querySelectorAll('.ib-event').length,
          gifts: [...p.querySelectorAll('.ib-gift-t')].map((c) => c.textContent),
          claim: [...p.querySelectorAll('.ib-gift .ib-btn')].map((c) => c.textContent),
          expiry: [...p.querySelectorAll('.ib-expiry-line')].map((c) => ({t: c.textContent, color: getComputedStyle(c).color})),
          dim: [...p.querySelectorAll('.ib-dim')].map((c) => c.textContent),
          more: p.querySelectorAll('.ib-more').length,
          count: document.querySelectorAll('.ib-panel').length};
}"""

_RF_PEACH_JS = ("() => { const s = document.createElement('span'); s.style.color = 'var(--peach)'; document.body.appendChild(s);"
                " const c = getComputedStyle(s).color; s.remove(); return c; }")


def test_the_inbox_and_the_gift_box_open_their_own_panels_and_one_closes_the_other(logged_in_page):
    """Owner's walk, ruling 1. ✉ opens the inbox without anything gift- or event-related: "Inbox" and its
    new count, the tabs All · Comments · Likes · Follows · PixAI, the work cards then everything else, ⋯.
    🎁 opens "Gift box": ON PIXAI NOW, the cards about to expire in peach (the chip hover's own lines),
    then the gifts with Claim ▸. Same 380 px, z 300 panel; opening one closes the other, by click or by
    keyboard; Esc closes. Opening either writes nothing."""
    page, posts = _rf_desktop(logged_in_page)

    page.click(".ib-door.inbox")
    page.wait_for_selector(".ib-panel[aria-label='PixAI inbox'] .ib-row")
    _settle(page)
    p = page.evaluate(_RF_PANEL_JS)
    assert p["title"] == "Inbox" and abs(p["w"] - 380) < 1 and p["z"] == "300", p
    assert p["tabs"] == ["All", "Comments", "Likes", "Follows", "PixAI"], p
    assert "On PixAI now" not in p["labs"] and p["events"] == 0, ("no events in the inbox", p)
    assert p["gifts"] == [] and p["expiry"] == [], ("no gifts and no expiring cards in the inbox", p)
    assert p["rows"] >= 3 and p["more"] == 1, p
    assert page.locator(".ib-panel .ib-new").inner_text() == "5 new"

    # the gift box, by a click: the inbox closes
    page.click(".ib-door.gift")
    page.wait_for_selector(".ib-panel[aria-label='Gift box'] .ib-gift")
    page.wait_for_selector(".ib-panel[aria-label='PixAI inbox']", state="detached")
    page.wait_for_selector(".ib-panel[aria-label='Gift box'] .ib-event")
    _settle(page)
    p = page.evaluate(_RF_PANEL_JS)
    assert p["count"] == 1 and p["title"] == "Gift box", p
    assert abs(p["w"] - 380) < 1 and p["z"] == "300", p
    assert p["tabs"] == [] and p["rows"] == 0 and p["more"] == 0, ("no tabs, no inbox rows, no ⋯", p)
    assert p["labs"][:1] == ["On PixAI now"] and p["events"] == 2, p
    peach = page.evaluate(_RF_PEACH_JS)
    assert len(p["expiry"]) == 1, p
    assert re.match(r"^5 Tsubaki\.3 expire [A-Z][a-z]{2} \d{1,2} · (today|tomorrow|in \d days)$",
                    p["expiry"][0]["t"]), p
    assert p["expiry"][0]["color"] == peach, p
    assert p["gifts"] == ["Gift from PixAI · 3 Tsubaki.3 cards"] and p["claim"] == ["Claim ▸"], p
    order = page.evaluate("""() => { const p = document.querySelector('.ib-panel');
      const y = (s) => p.querySelector(s).getBoundingClientRect().top;
      return [y('.ib-event'), y('.ib-expiry-line'), y('.ib-gift')]; }""")
    assert order == sorted(order), ("events, then the expiring cards, then the gifts", order)

    # the inbox again, by the keyboard: no mousedown reaches the document, the gift box still closes
    page.focus(".ib-door.inbox")
    page.keyboard.press("Enter")
    page.wait_for_selector(".ib-panel[aria-label='PixAI inbox']")
    page.wait_for_selector(".ib-panel[aria-label='Gift box']", state="detached")
    assert page.locator(".ib-door.inbox.lift").count() == 1 and page.locator(".ib-door.gift.lift").count() == 0

    page.keyboard.press("Escape")
    page.wait_for_selector(".ib-panel", state="detached")
    assert posts == [], ("opening, switching and closing the panels writes nothing", posts)


def test_an_empty_gift_box_says_so_in_one_quiet_line(logged_in_page):
    """Owner's walk, ruling 1. No event live, no card about to expire and no gift: one line, and none of
    the three sections."""
    page, posts = _rf_desktop(logged_in_page, events=[], account=_rf_account(expiring=False),
                              gifts={"gifts": [], "bonuses": [], "has_thread": False, "my_name": "", "read_only": False},
                              count={"total": 0, "unread": 0, "gifts": 0})
    page.click(".ib-door.gift")
    # The loaded state, not the first .ib-dim: "Reading your gifts…" is an .ib-dim too, and on a
    # slow runner it is the one there before the gifts arrive (CI run 37763153579).
    page.wait_for_selector(".ib-panel[aria-label='Gift box'] .ib-dim:has-text('Nothing waiting')")
    _settle(page)
    p = page.evaluate(_RF_PANEL_JS)
    assert p["dim"] == ["Nothing waiting. Gifts from PixAI and cards about to expire show here."], p
    assert p["labs"] == [] and p["events"] == 0 and p["expiry"] == [] and p["gifts"] == [], p
    assert posts == []


def _rf_phone(logged_in_page, init=None, **routes):
    page = logged_in_page(width=390, height=844, is_mobile=True, has_touch=True)
    posts = _rf_routes(page, **routes)
    if init:
        page.add_init_script(init)
    _visit(page, "/")
    page.wait_for_selector(".glm-iconbtn[title=More] .ib-menubadge")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    return page, posts


# The Menu's Inbox and Gift box entries, found by their names: since the 2026-11-19 layout (look
# pick B) they are two cards of the Menu's grid, in the board's order, no longer its first two rows.
_RF_ROW_ICON_JS = """() => {
  const all = [...document.querySelectorAll('.glm-menu-list .glm-menu-item')];
  const named = (n) => all.find((b) => (b.querySelector('.glm-menu-card-h') || b).textContent.trim().endsWith(n));
  const rows = [named('Inbox'), named('Gift box')];
  const box = (el) => { if (!el) return null; const b = el.getBoundingClientRect();
    return {w: Math.round(b.width), h: Math.round(b.height), bg: getComputedStyle(el).backgroundImage}; };
  return {inbox: box(rows[0].querySelector('.ib-inboxic')), gift: box(rows[1].querySelector('.ib-giftic')),
          glyph: (rows[0].querySelector('.ib-inboxglyph') || {}).textContent || '',
          glyphIcon: !!rows[0].querySelector('.ib-inboxglyph svg')};
}"""


def test_the_phone_inbox_sheet_has_no_gifts_and_the_gift_box_sheet_holds_them(logged_in_page):
    """Owner's walk, ruling 1, on the phone. The Menu keeps its Inbox and Gift box entries (two cards of
    its grid since the 2026-11-19 layout, look pick B) and the ☰ badge stays unread plus pending gifts;
    the Inbox card counts the unread. The Inbox sheet has no Gifts
    tab and no gift rows; gifts live only in the Gift box sheet, beside the events and the expiring
    cards."""
    page, posts = _rf_phone(logged_in_page)
    assert page.locator(".glm-iconbtn[title=More] .ib-menubadge").inner_text() == "7"
    page.click(".glm-iconbtn[title=More]")
    page.wait_for_selector(".glm-menu-list .glm-menu-item")
    _settle(page)
    page.wait_for_selector(".glm-menu-item .ib-inboxic.small[style*='background-image']")
    rows = page.evaluate("() => ['Inbox', 'Gift box'].map((n) => [...document.querySelectorAll('.glm-menu-list .glm-menu-card')]"
                         ".find((b) => b.querySelector('.glm-menu-card-h').textContent.trim().endsWith(n))).map((b) => b.textContent)")
    assert rows[0].startswith("Inbox") and rows[0].endswith("5 new ›"), rows
    assert rows[1].startswith("Gift box"), rows
    ic = page.evaluate(_RF_ROW_ICON_JS)
    assert ic["inbox"]["w"] == ic["gift"]["w"] == 18 and ic["inbox"]["h"] == 18, ("the Gift box row's 18 px", ic)
    assert ic["inbox"]["bg"].startswith('url("data:image/webp;base64,'), ic

    page.click(".glm-menu-item:has-text('Inbox')")
    page.wait_for_selector(".ib-sheet .ib-row")
    _settle(page)
    tabs = page.evaluate("() => [...document.querySelectorAll('.ib-sheet .ib-chip')].map((c) => c.textContent)")
    assert tabs == ["All", "Comments", "Likes", "Follows", "PixAI"], tabs
    assert page.locator(".ib-sheet .ib-gift").count() == 0 and page.locator(".ib-sheet .ib-event").count() == 0
    assert page.locator(".ib-sheet .ib-new").inner_text() == "5 new"

    page.mouse.click(195, 12)                 # the scrim above the full-height sheet
    page.wait_for_selector(".glm-sheet.ib-sheet", state="detached")
    page.click(".glm-iconbtn[title=More]")
    page.click(".glm-menu-item:has-text('Gift box')")
    page.wait_for_selector(".ib-sheet .ib-gift")
    page.wait_for_selector(".ib-sheet .ib-event")
    _settle(page)
    assert page.locator(".ib-sheet .ib-chip").count() == 0
    assert page.locator(".ib-sheet .ib-expiry-line").count() == 1
    assert page.locator(".ib-sheet .ib-gift .ib-btn").inner_text() == "Claim ▸"
    assert posts == []


# Owner's walk, ruling 2: "Badges look cramped but also too small" -- the ON PIXAI NOW banner cards.

_RF_BANNERS_JS = """(host) => {
  const box = document.querySelector(host);
  const scroll = box.querySelector('.ib-scroll');
  const sw = scroll.getBoundingClientRect();
  return [...box.querySelectorAll('.ib-event')].map((e) => {
    const b = e.getBoundingClientRect();
    const art = e.querySelector('.ib-event-art').getBoundingClientRect();
    const t = e.querySelector('.ib-event-t');
    const tb = t.getBoundingClientRect();
    return {w: b.width, l: b.left, top: b.top, bottom: b.bottom, scrollW: scroll.clientWidth, scrollL: sw.left,
            artW: art.width, artH: art.height, artBottom: art.bottom, labelTop: tb.top,
            font: parseFloat(getComputedStyle(t).fontSize), text: t.innerText};
  });
}"""


def _rf_assert_banners(cards):
    assert len(cards) == 2, cards
    zeta, missing = cards
    for c in cards:
        assert abs(c["w"] - c["scrollW"]) < 1 and abs(c["l"] - c["scrollL"]) < 1, ("full width", c)
        assert c["labelTop"] >= c["artBottom"] - 0.5, ("the label sits below the art, not on it", c)
        assert c["font"] >= 13, ("readable at 13 px or more", c)
    assert missing["top"] >= zeta["bottom"], ("one per row", cards)
    w, h = _RF_BANNER_SIZE
    assert abs(zeta["artH"] - zeta["artW"] * h / w) < 1, ("the banner's own aspect", zeta)
    assert abs(missing["artH"] - missing["artW"] / 3) < 1, ("a failed image falls back to 3:1", missing)
    assert zeta["text"].split("\n") == ["Zeta", "event ↗"], zeta


def test_the_event_banners_are_one_per_row_at_their_own_aspect_with_room_for_the_label(logged_in_page):
    """Owner's walk, ruling 2. In the gift box the ON PIXAI NOW banners are one per row at the panel's full
    width, at the banner image's own aspect (a wide 3:1 box while it loads or when it fails); the title
    and "event ↗" are 13 px or more, in a strip of their own under the art so they never sit on it. The
    phone's Gift box sheet draws the same card."""
    page, posts = _rf_desktop(logged_in_page)
    page.click(".ib-door.gift")
    page.wait_for_selector(".ib-panel[aria-label='Gift box'] .ib-event")
    w, h = _RF_BANNER_SIZE
    page.wait_for_function("(r) => { const a = document.querySelector('.ib-panel .ib-event-art');"
                           " return a && Math.abs(a.getBoundingClientRect().height * r - a.getBoundingClientRect().width) < 1; }",
                           arg=w / h)
    _settle(page)
    _rf_assert_banners(page.evaluate(_RF_BANNERS_JS, ".ib-panel"))

    page = _rf_phone(logged_in_page)[0]
    page.click(".glm-iconbtn[title=More]")
    page.click(".glm-menu-item:has-text('Gift box')")
    page.wait_for_selector(".ib-sheet .ib-event")
    page.wait_for_function("(r) => { const a = document.querySelector('.ib-sheet .ib-event-art');"
                           " return a && Math.abs(a.getBoundingClientRect().height * r - a.getBoundingClientRect().width) < 1; }",
                           arg=w / h)
    _settle(page)
    _rf_assert_banners(page.evaluate(_RF_BANNERS_JS, ".glm-sheet.ib-sheet"))
    assert posts == []


# Owner's walk, ruling 3: he could not find Continuous paging -- he did not know to long-press ▦ / ▭ and
# did not find Control's row at the bottom of the screen.

_RF_CONTROL_ORDER_JS = """() => {
  const secs = [...document.querySelectorAll('.cm-pad > .ctm-sec')];
  const idx = (sel) => secs.findIndex((s) => s.querySelector(sel));
  const paging = document.querySelector('.ctm-paging').getBoundingClientRect();
  const saver = document.querySelector('.ctm-saver').getBoundingClientRect();
  const nav = document.querySelector('.glm-nav').getBoundingClientRect();
  return {about: idx('.mghelp-aboutrow'), paging: idx('.ctm-paging'),
          saver: idx('.ctm-saver'), skins: idx('.mgcp-skinsrow'), n: secs.length,
          pagingBottom: paging.bottom, saverTop: saver.top, vh: window.innerHeight, navTop: nav.top};
}"""


def test_the_phone_control_screen_leads_its_settings_with_library_paging_and_data_saver(
        phone_u_server, render_browser, monkeypatch):
    """Owner's walk, ruling 3, in the 2026-11-19 layout (look pick B: "This phone holds Library paging,
    Data saver and About"). On the phone's Control screen, Library paging is the first row of the This
    phone section, with Data saver beside it and About after them: the two per-device phone choices
    together, on the first screen without scrolling. The long-press hint dot under ▦ / ▭ now goes once
    the paging choice is found by either road -- a tap on Control's row counts as much as the long-press
    sheet -- and opening Control writes nothing."""
    ctx, page, seen = _q_page(render_browser, phone_u_server, monkeypatch)
    try:
        _q_open(page)
        assert page.locator(".glm-layout .glm-layout-dot").count() == 1, "the dot shows until found"
        page.click(".glm-navitem:has-text('Control')")
        _ctm_section(page, "This phone")
        page.wait_for_selector(".ctm-paging")
        _settle(page)
        o = page.evaluate(_RF_CONTROL_ORDER_JS)
        assert o["paging"] == 0, ("Library paging is This phone's first row", o)
        assert o["saver"] == o["paging"] + 1, ("Data saver sits beside it", o)
        assert o["about"] == o["saver"] + 1, ("About after them", o)
        assert o["skins"] < 0 or o["paging"] < o["skins"], o
        assert o["pagingBottom"] <= o["navTop"], ("on the first screen, no scrolling", o)
        writes = page.evaluate("window.__qWrites")
        assert not [k for k in writes if k.startswith("mg_phone_paging")], ("opening Control writes nothing", writes)

        # a tap on Control's row is finding it: the dot under the gallery's keys goes
        page.click(".ctm-paging button:has-text('Pages')")
        page.wait_for_function("() => localStorage.getItem('mg_phone_paging_hint') === '1'")
        assert _u_store(page, "mg_phone_paging") == "pages"
        page.click(".glm-navitem:has-text('Gallery')")
        page.wait_for_selector(".glm-layout")
        _settle(page)
        assert page.locator(".glm-layout .glm-layout-dot").count() == 0, "found from Control: no dot"
    finally:
        ctx.close()


# The ✉ Inbox button's picture (owner's art, 2026-10-04): pack › the app's module › the ✉ glyph.

# Every WebP data URI the page sets on an <img> is swapped for a broken one, so the module's mailbox
# cannot decode: what the button does when its picture fails.
_RF_BREAK_WEBP_JS = """(() => {
  const d = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  Object.defineProperty(HTMLImageElement.prototype, 'src', { configurable: true,
    get() { return d.get.call(this); },
    set(v) { d.set.call(this, String(v).indexOf('data:image/webp') === 0 ? 'data:image/webp;base64,AAAA' : v); } });
})();"""


# Counts the app's own lookups of the pack's inbox picture: InboxIcon.jsx loads it through an Image().
_RF_COUNT_INBOX_LOOKUPS_JS = """(() => {
  window.__inboxLookups = 0;
  const d = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  Object.defineProperty(HTMLImageElement.prototype, 'src', {configurable: true, enumerable: true,
    get() { return d.get.call(this); },
    set(v) { if (String(v).indexOf('/branding/rewards/inbox.png') >= 0) window.__inboxLookups++;
             d.set.call(this, v); } });
})();"""


def test_the_inbox_picture_falls_back_to_the_envelope_and_the_pack_copy_wins_when_present(logged_in_page):
    """With no pack copy and a module copy that will not decode, the header button and the phone's Menu
    row draw today's ✉ glyph. With the pack's rewards/inbox.png present, the pack's copy is drawn instead
    of the module's, and the app looks it up once a page however often the icon is drawn.

    The lookups are counted in the page, not as requests: the browser asks again by itself when it
    paints the CSS background (page.route turns its HTTP cache off), one to three requests for the
    same single lookup, which failed this test on master too on an M-series Mac."""
    page, _ = _rf_desktop(logged_in_page, init=_RF_BREAK_WEBP_JS)
    page.wait_for_selector(".ib-door.inbox .ib-inboxglyph")
    g = page.evaluate(_RF_DOORS_JS)
    # the fallback is the line-set mail icon since the owner's unslop pick 2B (2026-11-03), not the ✉ glyph
    assert g["glyphIcon"] and g["glyph"] == "" and g["icon"] is None, g
    page.context.close()

    page, _ = _rf_phone(logged_in_page, init=_RF_BREAK_WEBP_JS)
    page.click(".glm-iconbtn[title=More]")
    page.wait_for_selector(".glm-menu-item .ib-inboxglyph")
    ic = page.evaluate(_RF_ROW_ICON_JS)
    assert ic["glyphIcon"] and ic["glyph"] == "" and ic["inbox"] is None, ic
    page.context.close()

    # the pack has it: the pack's copy, looked up once
    from io import BytesIO

    from PIL import Image
    buf = BytesIO()
    Image.new("RGBA", (64, 64), (200, 120, 60, 255)).save(buf, "PNG")
    page = logged_in_page(width=390, height=844, is_mobile=True, has_touch=True)
    page.add_init_script(_RF_COUNT_INBOX_LOOKUPS_JS)
    _rf_routes(page)
    page.route("**/branding/rewards/inbox.png", lambda r: r.fulfill(
        status=200, content_type="image/png", body=buf.getvalue()))
    _visit(page, "/")
    page.wait_for_selector(".glm-iconbtn[title=More] .ib-menubadge")
    _dismiss_any_achievement_toast(page)
    for _ in range(3):                         # the Menu opened three times: still the one lookup
        page.click(".glm-iconbtn[title=More]")
        page.wait_for_selector(".glm-menu-item .ib-inboxic.small[style*='background-image']")
        ic = page.evaluate(_RF_ROW_ICON_JS)
        assert "/branding/rewards/inbox.png" in ic["inbox"]["bg"], ic
        page.mouse.click(195, 12)
        page.wait_for_selector(".glm-sheet", state="detached")
        assert page.evaluate("window.__inboxLookups") == 1, "resolved once a page"


# Each panel's emblem (owner, 2026-10-04: "a larger version of the icon in the top right of each of
# their respective frames"): the door's own picture at 48 px in the panel's title row, 40 px in the
# phone sheet's title row; decorative, and simply absent when its picture fails.

_RF_HEAD_JS = """([sel, row]) => {
  const p = document.querySelector(sel);
  const head = p.querySelector(row);
  const r = (el) => { if (!el) return null; const b = el.getBoundingClientRect();
    return {l: b.left, r: b.right, t: b.top, b: b.bottom, w: b.width, h: b.height, cy: b.top + b.height / 2}; };
  const em = head.querySelector('.ib-emblem');
  const pb = p.getBoundingClientRect();
  return {head: r(head), emblem: r(em), more: r(head.querySelector('.ib-more')), title: r(head.querySelector('.ib-title')),
          panelR: pb.right, padR: parseFloat(getComputedStyle(p).paddingRight),
          alt: em ? em.getAttribute('alt') : null, hidden: em ? em.getAttribute('aria-hidden') : null,
          src: em ? em.getAttribute('src') : '', fit: em ? getComputedStyle(em).objectFit : '',
          natural: em ? em.naturalWidth : 0, glyph: head.querySelectorAll('.ib-inboxglyph').length};
}"""


def _rf_gift_png():
    from io import BytesIO

    from PIL import Image
    buf = BytesIO()
    Image.new("RGBA", (128, 119), (200, 60, 90, 255)).save(buf, "PNG")
    return buf.getvalue()


def test_each_panel_wears_its_doors_picture_large_in_its_title_row(logged_in_page):
    """The inbox panel's title row ends in the mailbox and the gift box's in the gift, each 48 px,
    contained, right-aligned, decorative (alt "", aria-hidden), with the title centred against it. The
    inbox's ⋯ sits 8 px left of the mailbox, centred on it, wholly inside the panel, and still opens
    Mark all read. A picture that fails leaves no emblem and no stand-in."""
    page, posts = _rf_desktop(logged_in_page)
    gift = _rf_gift_png()
    page.route("**/branding/rewards/gift.png", lambda r: r.fulfill(status=200, content_type="image/png", body=gift))
    _visit(page, "/")
    page.wait_for_selector(".ib-door.inbox")
    _dismiss_any_achievement_toast(page)

    page.click(".ib-door.inbox")
    page.wait_for_selector(".ib-panel .ib-head .ib-emblem")
    page.wait_for_function("() => document.querySelector('.ib-panel .ib-emblem').naturalWidth > 0")
    _settle(page)
    h = page.evaluate(_RF_HEAD_JS, [".ib-panel", ".ib-head"])
    em, more, head = h["emblem"], h["more"], h["head"]
    assert abs(em["w"] - 48) < 0.5 and abs(em["h"] - 48) < 0.5 and h["fit"] == "contain", h
    assert (h["alt"], h["hidden"]) == ("", "true"), h
    assert h["src"].startswith("data:image/webp;base64,"), ("the mailbox, through the door's own lookup", h)
    assert abs(em["r"] - head["r"]) < 1, ("right-aligned in the title row", h)
    assert head["h"] >= 48 - 0.5, ("the row grows to fit it", h)
    assert abs(h["title"]["cy"] - em["cy"]) < 1.5, ("the title stays centred against it", h)
    assert abs(em["l"] - more["r"] - 8) < 1, ("⋯ sits 8 px left of the mailbox", h)
    assert abs(more["cy"] - em["cy"]) < 1, ("⋯ is centred on it", h)
    assert more["w"] >= 28 and more["r"] <= h["panelR"] - h["padR"] + 0.5, ("⋯ has room and is not clipped", h)
    page.click(".ib-panel .ib-more")
    page.wait_for_selector(".ib-panel .ib-menuitem")
    item = page.locator(".ib-panel .ib-menuitem")
    assert item.inner_text() == "Mark all read"
    box = item.bounding_box()
    assert box["x"] >= 0 and box["x"] + box["width"] <= h["panelR"], ("the menu is not clipped", box, h)

    page.click(".ib-door.gift")
    page.wait_for_selector(".ib-panel[aria-label='PixAI inbox']", state="detached")
    page.wait_for_selector(".ib-panel[aria-label='Gift box'] .ib-head .ib-emblem")
    page.wait_for_function("() => document.querySelector('.ib-panel .ib-emblem').naturalWidth > 0")
    _settle(page)
    h = page.evaluate(_RF_HEAD_JS, [".ib-panel", ".ib-head"])
    assert h["src"] == "/branding/rewards/gift.png" and h["natural"] == 128, h
    assert abs(h["emblem"]["w"] - 48) < 0.5 and abs(h["emblem"]["r"] - h["head"]["r"]) < 1, h
    assert abs(h["title"]["cy"] - h["emblem"]["cy"]) < 1.5, h
    assert posts == []
    page.context.close()

    # the pictures fail: no emblem, no stand-in
    page, _ = _rf_desktop(logged_in_page, init=_RF_BREAK_WEBP_JS)      # no pack gift.png here either
    page.click(".ib-door.inbox")
    page.wait_for_selector(".ib-panel .ib-head .ib-title")
    page.wait_for_selector(".ib-door.inbox .ib-inboxglyph")          # the lookup has settled on nothing
    _settle(page)
    h = page.evaluate(_RF_HEAD_JS, [".ib-panel", ".ib-head"])
    assert h["emblem"] is None and h["glyph"] == 0, h
    assert h["more"] is not None, "⋯ stays"
    page.click(".ib-door.gift")
    page.wait_for_selector(".ib-panel[aria-label='PixAI inbox']", state="detached")
    page.wait_for_selector(".ib-panel[aria-label='Gift box'] .ib-head")
    page.wait_for_function("() => !document.querySelector('.ib-panel .ib-emblem')")
    assert page.evaluate(_RF_HEAD_JS, [".ib-panel", ".ib-head"])["emblem"] is None


def test_each_phone_sheet_wears_its_doors_picture_in_its_title_row(logged_in_page):
    """The phone's Inbox and Gift box sheets end their title rows in the same pictures at 40 px."""
    page, _ = _rf_phone(logged_in_page)
    gift = _rf_gift_png()
    page.route("**/branding/rewards/gift.png", lambda r: r.fulfill(status=200, content_type="image/png", body=gift))
    page.click(".glm-iconbtn[title=More]")
    page.click(".glm-menu-item:has-text('Inbox')")
    page.wait_for_selector(".glm-sheet.ib-sheet .glm-sheet-title .ib-emblem")
    page.wait_for_function("() => document.querySelector('.glm-sheet-title .ib-emblem').naturalWidth > 0")
    _settle(page)
    h = page.evaluate(_RF_HEAD_JS, [".glm-sheet.ib-sheet", ".glm-sheet-title"])
    assert abs(h["emblem"]["w"] - 40) < 0.5 and abs(h["emblem"]["r"] - h["head"]["r"]) < 1, h
    assert h["src"].startswith("data:image/webp;base64,") and h["alt"] == "", h
    assert page.locator(".glm-sheet.ib-sheet").get_attribute("aria-label") == "Inbox"
    page.mouse.click(195, 12)
    page.wait_for_selector(".glm-sheet.ib-sheet", state="detached")
    page.click(".glm-iconbtn[title=More]")
    page.click(".glm-menu-item:has-text('Gift box')")
    page.wait_for_selector(".glm-sheet.ib-sheet .glm-sheet-title .ib-emblem")
    page.wait_for_function("() => document.querySelector('.glm-sheet-title .ib-emblem').naturalWidth > 0")
    _settle(page)
    h = page.evaluate(_RF_HEAD_JS, [".glm-sheet.ib-sheet", ".glm-sheet-title"])
    assert h["src"] == "/branding/rewards/gift.png" and abs(h["emblem"]["w"] - 40) < 0.5, h
    assert page.locator(".glm-sheet.ib-sheet").get_attribute("aria-label") == "Gift box"


# ---------------------------------------------------------------------------
# #72 -- the desktop build on an iPad. Four pieces of CSS, each proven in this file's two-phase
# style: the shipped state first, then the pre-fix rule put back as an in-page <style> and the
# same measurement flipped, so a test that cannot fail cannot pass either. The account read and
# the inbox reads are answered in the page (_rf_routes); nothing reaches PixAI.
# ---------------------------------------------------------------------------

_IPAD_UA = ("Mozilla/5.0 (iPad; CPU OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
            "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")


def _ipad(logged_in_page, width, height):
    """A signed-in iPad: touch, the iPad Safari user agent, mobile viewport semantics, and a screen
    the size of the window (so an overflowing page cannot hide behind a wider layout viewport)."""
    page = logged_in_page(width=width, height=height, screen={"width": width, "height": height},
                          is_mobile=True, has_touch=True, user_agent=_IPAD_UA)
    for pat in ("**/api/model-version*", "**/api/task-params/*", "**/api/video-task-params/*", "**/api/price*"):
        page.route(pat, lambda r: _q_json(r, {"error": "the harness has no PixAI"}))
    return page


# The pinned goal is the one chip of the header's right cluster that comes out of the sealed
# roster, so the test stands in a static node of the same classes (as wide as a real pin) before
# the credits chip rather than reading sealed content.
_IPAD_PIN_JS = """() => {
  const right = document.querySelector('.mgx-sepright');
  const cred = right.querySelector('button.mgx-cred');
  // before the end of the row (followers, the account group: .mgx-sepend since pick B's review), where
  // GoalChips draws the real chips; a bundle without the wrapper takes the followers chip or the group
  const at = right.querySelector(':scope > .mgx-sepend') || right.querySelector(':scope > .mgx-social')
    || cred.closest('.mgx-acct') || cred;
  const wrap = document.createElement('div'); wrap.className = 'mgg-chips';
  wrap.innerHTML = '<span class="mgg-pin" role="button" tabindex="0"><span class="mgg-pin-t">Moonwell Regular - 3 to go</span>'
    + '<button type="button" class="mgg-x">x</button></span><span class="mgg-vigil">Vigil - day 12</span>';
  at.parentNode.insertBefore(wrap, at);
}"""

_IPAD_HEADER_JS = """() => {
  const row = document.querySelector('.mgx-sepright');
  const r = (e) => { const b = e.getBoundingClientRect(); return {l: b.left, t: b.top, r: b.right, b: b.bottom, w: b.width, h: b.height}; };
  const kids = [...row.children].map((e) => ({cls: String(e.className).slice(0, 24), ...r(e)})).filter((k) => k.w > 0 && k.h > 0);
  const hit = (a, b) => Math.min(a.r, b.r) - Math.max(a.l, b.l) > 1 && Math.min(a.b, b.b) - Math.max(a.t, b.t) > 1;
  const overlaps = [];
  for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++)
    if (hit(kids[i], kids[j])) overlaps.push([kids[i].cls, kids[j].cls]);
  const pick = (s) => { const e = document.querySelector(s); return e ? r(e) : null; };
  return {right: row.getBoundingClientRect().right, docW: document.documentElement.scrollWidth, innerW: innerWidth,
          kids: kids.map((k) => [k.cls, Math.round(k.l), Math.round(k.r), Math.round(k.t)]), overlaps, cred: pick('.mgx-sepright button.mgx-cred'),
          claim: pick('.mgx-sepright .mgx-claim'), help: pick('.mgx-sepright .mgx-sephelp')};
}"""

_IPAD_SIZES = [(744, 1133), (820, 1180), (1024, 1366), (1180, 820), (1194, 834)]

# the account end of the row (#72): where the inbox door, the gift door, the credits chip, the claim
# button and the ? sit, and where the row's first status chip starts and its account group ends
_DOORS_JS = """() => {
  const box = (e) => { const b = e.getBoundingClientRect(); return {l: b.left, r: b.right, t: b.top, b: b.bottom}; };
  const r = (s) => { const e = document.querySelector(s); return e ? box(e) : null; };
  const g = document.querySelector('.mgx-acct');
  const first = [...document.querySelector('.mgx-sepright').children]
    .find((e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; });
  return {inbox: r('.mgx-sepright .ib-door.inbox'), gift: r('.mgx-sepright .ib-door.gift'),
          cred: r('.mgx-sepright button.mgx-cred'), claim: r('.mgx-sepright .mgx-claim'),
          help: r('.mgx-sepright .mgx-sephelp'), row: r('.mgx-sepright'), acct: r('.mgx-acct'),
          sepL: (() => { const e = document.querySelector('.mgx-sep');
                         return e.getBoundingClientRect().left + parseFloat(getComputedStyle(e).paddingLeft); })(),
          first: first ? Object.assign(box(first), {cls: String(first.className).slice(0, 24)}) : null,
          grouped: !!g && ['.ib-door.inbox', '.ib-door.gift', 'button.mgx-cred', '.mgx-claim', '.mgx-sephelp']
                            .every((s) => !!g.querySelector(s))};
}"""


def _doors_on_one_line(d):
    """The doors, the credits chip, the claim button and the ? share one line."""
    mid = lambda k: (d[k]["t"] + d[k]["b"]) / 2
    return all(abs(mid("inbox") - mid(k)) < 8 for k in ("gift", "cred", "claim", "help"))


def _reads_as_two_halves(d):
    """Below 1200 px: the status chips start at the row's left edge and the account group holds its
    right end, as the handoff's bar holds its two halves, instead of everything piling up at the right.
    The left edge is the bar's own (its content edge), so a pile that happens to fill its line nearly
    whole still reads as a pile."""
    return (d["first"] is not None and not d["first"]["cls"].startswith("mgx-acct")
            and abs(d["first"]["l"] - d["sepL"]) < 1.5 and abs(d["acct"]["r"] - d["row"]["r"]) < 1.5)


def test_the_header_row_holds_a_linked_account_at_every_ipad_width(logged_in_page):
    """#72 A. With an account linked, the separator bar's right cluster (Activity, the pinned goal,
    followers and following, the inbox and the gift box, credits and cards, the claim button, the ?)
    is 1,175 px of unbreakable row. It was flex:none and never wrapped, so on an iPad the credits
    chip, the claim button and the ? ran off the right edge, and Safari either panned sideways or
    shrank the page to fit. Now the row wraps onto a second line. Judged against the device width
    (not innerWidth, which grows with an overflowing page on a mobile viewport).

    The account end of the row -- the inbox door, the gift door, the credits chip, the claim button
    and the ? -- wraps as ONE group (`.mgx-acct`): the Inbox handoff draws the door one 8 px gap
    before the credits chip, and a wrapping row would otherwise split them (the inbox ends one line,
    the gift box starts the next; the credits chip drops alone; sideways, the ? alone on a third
    line). Below 1200 px the row reads as the bar's two halves (owner's iPad walk 2026-10-29: "All
    bunched together ... but still on right side"): SIZE leads it (owner's pick B, 2026-11-01, the
    pill moved out of the nav half), the status chips follow from the left, the account group holds
    the right end. Checked at every iPad size and on 900 and 1000 px desktop windows, where the row
    wraps as well.

    Phase 2 puts the old rule back (no wrap, flex:none, no cap) and the right edge leaves the screen;
    apart from it, flattens the group so the pieces are loose items again, which splits them at some
    width; and puts the right-aligned pile back, which takes the status chips off the left edge."""
    split_when_loose = []
    for width, height, ipad in [(w, h, True) for w, h in _IPAD_SIZES] + [(900, 800, False), (1000, 800, False)]:
        page = _ipad(logged_in_page, width, height) if ipad else logged_in_page(width=width, height=height)
        _rf_routes(page, account=_rf_account(social=True))
        _visit(page, "/")
        page.wait_for_selector(".mgx-sepright .mgx-claim")
        page.wait_for_selector(".ib-door.inbox")
        _dismiss_any_achievement_toast(page)
        page.evaluate(_IPAD_PIN_JS)
        _settle(page)
        g = page.evaluate(_IPAD_HEADER_JS)
        where = "%dx%d: %r" % (width, height, g)
        assert g["innerW"] == width and g["docW"] <= width, ("the page is as wide as the screen", where)
        assert g["right"] <= width, ("the right cluster ends inside the screen", where)
        assert g["overlaps"] == [], ("no two chips overlap", where)
        for k in ("cred", "claim", "help"):
            assert g[k] and g[k]["l"] >= 0 and g[k]["r"] <= width, ("%s is on screen" % k, where)

        d = page.evaluate(_DOORS_JS)
        assert d["grouped"], ("the doors, credits, claim and ? are one group", where)
        assert _doors_on_one_line(d), ("the doors, credits, claim and ? share a line", json.dumps(d))
        assert abs((d["gift"]["l"] - d["inbox"]["r"]) - 8) < 1.5, ("the twins are 8 px apart", json.dumps(d))
        assert abs((d["cred"]["l"] - d["gift"]["r"]) - 8) < 1.5, ("8 px from the gift box to the credits", json.dumps(d))
        assert _reads_as_two_halves(d), ("status chips from the left, the account group at the right end", json.dumps(d))
        assert d["first"]["cls"].startswith("mgx-size"), ("SIZE leads the row below 1200 px", json.dumps(d))

        # Phase 2a: the pieces as loose items of the row, as they were.
        flat = page.add_style_tag(content=".mgx-acct, .mgx-sepend { display: contents !important; }")
        _settle(page)
        if not _doors_on_one_line(page.evaluate(_DOORS_JS)):
            split_when_loose.append((width, ipad))
        flat.evaluate("e => e.remove()")

        # Phase 2c: the right-aligned pile of 3.20.5 -- everything ends up at the right edge.
        pile = page.add_style_tag(content=".mgx-sepright { flex: 0 1 auto !important; justify-content: flex-end !important; }"
                                          " .mgx-acct { margin-left: 0 !important; }")
        _settle(page)
        assert not _reads_as_two_halves(page.evaluate(_DOORS_JS)), ("the pile does not read as two halves at %d" % width)
        pile.evaluate("e => e.remove()")

        # Phase 2b: the rule as it shipped before, with the activity chip's full sentence back (pick B
        # shortened it below 1200 px, which alone lets a no-wrap row squeeze onto a sideways iPad).
        page.add_style_tag(content=".mgx-sepright { flex-wrap: nowrap !important; flex: none !important;"
                                   " justify-content: normal !important; max-width: none !important; gap: 12px !important; }"
                                   " .mgx-sep .at-chip .at-chiptail { position: static !important; width: auto !important;"
                                   " height: auto !important; margin: 0 !important; clip: auto !important; clip-path: none !important; }")
        _settle(page)
        old = page.evaluate(_IPAD_HEADER_JS)
        if width <= 1180:
            assert old["right"] > width and old["docW"] > width, (
                "the pre-fix row runs past the screen at %d: %s" % (width, json.dumps(old)))
    # Which widths split without the group depends on the platform's fonts (Windows splits at 820,
    # 1024 and 900; CI's Linux at 1024, 900 and 1000), so the counterfactual only asks that the
    # group is what holds them together somewhere: without it, at least one width splits.
    assert split_when_loose, ("loose, the doors and the credits chip are split by the wrap", split_when_loose)


# The header bar's lines (owner's pick B, 2026-11-01): every visible piece of .mgx-sep grouped into lines
# by vertical overlap, plus where the SIZE pill lives, the account group's right edge against the bar's
# right content edge and the row's, the activity chip's visible tail and the CREDITS label.
_SEP_LINES_JS = """() => {
  const sep = document.querySelector('.mgx-sep');
  const sels = ['.mgx-navspine > *', '.mgx-sqbtn', '.mgx-size', '.at-chip', '.mgx-costslot.has', '.mgg-pin', '.mgg-vigil',
                '.mgx-social', '.ib-door', 'button.mgx-cred', 'button.mgx-claim', '.mgx-sephelp', '.mgx-launcher'];
  const vis = (e) => { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return false;
                       const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
  const items = [], seen = new Set();
  for (const s of sels) for (const e of sep.querySelectorAll(s)) {
    if (seen.has(e) || !vis(e)) continue; seen.add(e);
    const b = e.getBoundingClientRect(); items.push({s, l: b.left, r: b.right, t: b.top, b: b.bottom});
  }
  const lines = [];
  // a line after the first that holds only account-group pieces, or only the slim launcher
  const ACCT = ['.ib-door', 'button.mgx-cred', 'button.mgx-claim', '.mgx-sephelp'];
  for (const it of [...items].sort((a, c) => a.t - c.t)) {
    const ln = lines.find((L) => it.t < L.b - 2 && it.b > L.t + 2);
    if (ln) { ln.t = Math.min(ln.t, it.t); ln.b = Math.max(ln.b, it.b); ln.items.push(it.s + '@' + Math.round(it.l) + '-' + Math.round(it.r)); ln.sels.push(it.s); }
    else lines.push({t: it.t, b: it.b, items: [it.s + '@' + Math.round(it.l) + '-' + Math.round(it.r)], sels: [it.s]});
  }
  const overlaps = [];
  for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
    const a = items[i], c = items[j];
    if (Math.min(a.r, c.r) - Math.max(a.l, c.l) > 1 && Math.min(a.b, c.b) - Math.max(a.t, c.t) > 1) overlaps.push([a.s, c.s]);
  }
  const right = document.querySelector('.mgx-sepright'), size = document.querySelector('.mgx-size');
  const firstKid = [...right.children].find((e) => vis(e));
  const sb = sep.getBoundingClientRect(), scs = getComputedStyle(sep);
  const acct = document.querySelector('.mgx-acct').getBoundingClientRect();
  const tail = document.querySelector('.mgx-sep .at-chiptail');
  const credlab = document.querySelector('.mgx-acct .mgx-cred > .mgx-credlab:not(.cards)');
  const cardslab = document.querySelector('.mgx-acct .mgx-credlab.cards');
  lines.sort((a, c) => a.t - c.t);
  // The row's natural width: its items side by side at their own widths, plus the gaps between them.
  // The end-of-row wrapper (.mgx-sepend) stretches to fill its line, so it counts as its pieces.
  const own = (e) => e.getBoundingClientRect().width;
  const natural = (e, kids) => { const g = parseFloat(getComputedStyle(e).columnGap) || 0;
    return kids.reduce((w, k) => w + (k.classList.contains('mgx-sepend') ? natural(k, [...k.children].filter(vis)) : own(k)), 0)
      + g * Math.max(0, kids.length - 1); };
  const rcs = getComputedStyle(right);
  const rowNatural = natural(right, [...right.children].filter(vis));
  const rowW = right.clientWidth - parseFloat(rcs.paddingLeft) - parseFloat(rcs.paddingRight);
  const chipEl = document.querySelector('.mgx-sep .at-chip');
  const sizeChipLine = !!chipEl && Math.abs(size.getBoundingClientRect().top + size.getBoundingClientRect().height / 2
    - chipEl.getBoundingClientRect().top - chipEl.getBoundingClientRect().height / 2) < 8;
  const lone = lines.slice(1).filter((L) => L.sels.every((x) => ACCT.includes(x)) || L.sels.every((x) => x === '.mgx-launcher')).length;
  return {lines: lines.length, lone, lineTops: lines.map((L) => Math.round(L.t)), lineItems: lines.map((L) => L.items.join(' ')), overlaps,
          sizeIn: size.parentElement.className, sizeFirst: firstKid === size, sizeChipLine,
          rowNatural, rowW, rowFits: rowNatural <= rowW + 0.5,
          acctR: acct.right, acctT: acct.top, sepContentR: sb.right - parseFloat(scs.paddingRight),
          rowR: right.getBoundingClientRect().right, lastLineT: lines.length ? lines[lines.length - 1].t : null,
          pastRight: items.filter((i) => i.r > document.documentElement.clientWidth + 0.5).map((i) => i.s),
          scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
          tailW: tail ? tail.getBoundingClientRect().width : null,
          chipText: document.querySelector('.mgx-sep .at-chiptext').textContent,
          credlab: !!credlab && vis(credlab), cardslab: !!cardslab && vis(cardslab)};
}"""

# The Vigil on and no goal pinned: a stand-in .mgg-chips of the real classes where GoalChips draws it
# (after the cost slot), so no sealed roster is read.
_IPAD_VIGIL_JS = """() => {
  const right = document.querySelector('.mgx-sepright');
  const wrap = document.createElement('div'); wrap.className = 'mgg-chips';
  wrap.innerHTML = '<span class="mgg-vigil">Vigil - day 1</span>';
  const cost = right.querySelector('.mgx-costslot');
  right.insertBefore(wrap, cost.nextSibling);
}"""

_RUNNING_JOB = {"jobs": [{"job_id": "hdr-1", "type": "generate", "label": "Generated", "status": "running",
                          "started": True, "ts": 0, "started_at": 0}]}


def test_the_ipad_header_is_the_tabs_then_one_row_led_by_size(logged_in_page):
    """Owner's pick B (2026-11-01), from his iPad walk: on an upright iPad (820 x 1180) with an
    account linked, the Vigil on, no goal pinned, no claim waiting and an idle queue, the header bar
    is the tabs, then one row: SIZE, the activity chip, the Vigil, followers and following, and the
    account group (inbox, gift box, credits, ?) ending it at the right. It was four lines (the nav,
    SIZE alone, the status chips, the account group pushed right). The activity chip reads "idle"
    (its tail is out of sight, still in its text for a screen reader) and the credits chip drops the
    word CREDITS below 1000 px; CARDS stays.

    Whether that row is ONE line depends on the platform's fonts (one line on Windows and macOS, two
    under GitHub's Linux fonts), so the line count is judged against the row's own natural width,
    measured in the page: two lines in all when it fits the bar, three when it does not -- then the
    end of the row (followers and the account group) goes down together, the account group still
    ending the last line at the right, never alone.

    Phase 2 puts the SIZE pill back at the end of the nav half, where it sat before, and it no longer
    shares a line with the activity chip."""
    page = _ipad(logged_in_page, 820, 1180)
    acct = dict(_rf_account(), followers=31, following=5)     # his row: a few followers, no claim waiting
    _rf_routes(page, account=acct)
    _visit(page, "/")
    page.wait_for_selector(".mgx-sepright .ib-door.inbox")
    page.wait_for_selector(".mgx-social")
    _dismiss_any_achievement_toast(page)
    assert page.locator(".mgx-claim").count() == 0 and page.locator(".mgg-pin").count() == 0
    page.evaluate(_IPAD_VIGIL_JS)
    _settle(page)
    m = page.evaluate(_SEP_LINES_JS)
    where = json.dumps(m)
    assert m["sizeIn"] == "mgx-sepright" and m["sizeFirst"] and m["sizeChipLine"], ("SIZE is the first item of the row", where)
    assert m["lines"] == (2 if m["rowFits"] else 3), ("the tabs, then the row: one line when it fits, else two", where)
    assert m["lone"] == 0, ("no line holds only the account group", where)
    assert m["sepContentR"] - 24 <= m["acctR"] <= m["sepContentR"] + 0.5, ("the account group ends the row at the right", where)
    assert abs(m["acctT"] - m["lastLineT"]) < 8, ("on the last line", where)
    assert m["scrollW"] == m["innerW"] == 820 and m["pastRight"] == [] and m["overlaps"] == [], where
    assert m["tailW"] is not None and m["tailW"] <= 1, ("the chip reads its state word only", where)
    assert m["chipText"] == "idle · nothing in the queue", ("the full sentence stays in its text", where)
    assert not m["credlab"] and m["cardslab"], ("CREDITS drops below 1000 px, CARDS stays", where)

    # Phase 2: the pill back in the nav half.
    page.evaluate("() => document.querySelector('.mgx-sepleft').appendChild(document.querySelector('.mgx-size'))")
    _settle(page)
    old = page.evaluate(_SEP_LINES_JS)
    assert not old["sizeChipLine"], ("with SIZE in the nav half it no longer leads the row", json.dumps(old))


def test_the_desktop_header_keeps_size_in_the_nav_and_the_full_activity_text(logged_in_page):
    """At 1200 px and up nothing of pick B applies: at 1280 x 900 the SIZE pill ends the nav half and
    the activity chip shows its whole sentence. The pill's home follows the window live: narrowed
    to 1100 px it moves to lead the row, widened again it goes back.

    Phase 2 puts the narrow rule for the chip's tail in force at 1280 and the tail goes out of sight,
    so the width read above can tell the two apart."""
    page = logged_in_page(**DESKTOP)
    _rf_routes(page, account=_rf_account(social=True))
    _visit(page, "/")
    page.wait_for_selector(".mgx-sepright .ib-door.inbox")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    m = page.evaluate(_SEP_LINES_JS)
    where = json.dumps(m)
    assert m["sizeIn"] == "mgx-sepleft", ("SIZE ends the nav half at 1280", where)
    assert m["tailW"] is not None and m["tailW"] > 20, ("the chip shows its full text", where)
    assert m["chipText"] == "idle · nothing in the queue", where
    assert m["credlab"], ("CREDITS shows at 1280", where)

    page.set_viewport_size({"width": 1100, "height": 900})
    page.wait_for_function("() => document.querySelector('.mgx-size').parentElement.classList.contains('mgx-sepright')")
    page.set_viewport_size(DESKTOP)
    page.wait_for_function("() => document.querySelector('.mgx-size').parentElement.classList.contains('mgx-sepleft')")
    _settle(page)
    assert page.evaluate(_SEP_LINES_JS)["tailW"] > 20

    # Phase 2: the narrow rule for the tail, in force at 1280.
    page.add_style_tag(content=".mgx-sep .at-chip .at-chiptail { position: absolute; width: 1px; height: 1px;"
                               " overflow: hidden; clip-path: inset(50%); }")
    _settle(page)
    assert page.evaluate(_SEP_LINES_JS)["tailW"] <= 1


@pytest.mark.parametrize("state", ["all", "run", "claim"])
def test_the_crowded_ipad_header_wraps_with_the_account_group_last(logged_in_page, state):
    """A busy row on an upright iPad: everything at once (a goal pinned -- a stand-in of the real
    classes -- a claim waiting and a job running), or just one of the everyday ones (a job running,
    the daily claim waiting) on his row (the Vigil, a few followers). Where the row cannot hold it all
    it wraps: SIZE still leads it, nothing overlaps or runs past the right edge, the activity chip
    reads "1 running", and the account group ends the last line at the row's right edge -- and never
    sits alone on a line of its own: the followers chip goes down with it (.mgx-sepend, review of
    pick B, 2026-11-01; a single running job or claim used to leave it alone, pushed right).

    The line count is judged against the row's natural width (fonts differ by platform), and the
    "never alone" rule over a sweep of widths from 744 to 1199. Phase 2 flattens the end-of-row
    wrapper and at some width the group is alone on its line again. Then it takes the group's spring
    away and it no longer reaches the right edge."""
    page = _ipad(logged_in_page, 820, 1180)
    if state == "all":
        acct = _rf_account(social=True)
    else:
        acct = dict(_rf_account(), followers=31, following=5)
        if state == "claim":
            acct.update(claim_credits=2000, claim_ids=["daily-credit"])
    _rf_routes(page, account=acct)
    if state != "claim":
        page.route("**/api/jobs", lambda r: _q_json(r, _RUNNING_JOB))
    _visit(page, "/")
    page.wait_for_selector(".mgx-sepright .ib-door.inbox")
    page.wait_for_selector(".mgx-social")
    if state != "run":
        page.wait_for_selector(".mgx-sepright .mgx-claim")
    if state != "claim":
        page.wait_for_selector(".mgx-sep .at-chip.live")
    _dismiss_any_achievement_toast(page)
    page.evaluate(_IPAD_PIN_JS if state == "all" else _IPAD_VIGIL_JS)
    _settle(page)
    m = page.evaluate(_SEP_LINES_JS)
    where = "%s: %s" % (state, json.dumps(m))
    assert m["sizeIn"] == "mgx-sepright" and m["sizeFirst"], ("SIZE leads the row", where)
    assert (m["lines"] == 2) if m["rowFits"] else (m["lines"] >= 3), ("it wraps only when it must", where)
    assert m["overlaps"] == [] and m["pastRight"] == [], ("cleanly", where)
    assert m["scrollW"] == m["innerW"] == 820, where
    assert m["lone"] == 0, ("no line holds only the account group", where)
    assert abs(m["acctR"] - m["rowR"]) < 1.5 and abs(m["acctT"] - m["lastLineT"]) < 8, (
        "the account group ends the last line at the right", where)
    if state != "claim":
        assert m["tailW"] is not None and m["tailW"] <= 1, ("it reads 1 running", where)
        assert m["chipText"] == "1 job running", ("the full sentence stays in its text", where)

    # Across the widths below 1200 the group is never alone on a line; Phase 2a: as loose items (before
    # the review), at some width it is. Which widths depends on the platform's fonts, hence the sweep.
    def lone_widths():
        out = []
        for w in range(744, 1200, 9):
            page.set_viewport_size({"width": w, "height": 1180})
            if page.evaluate(_SEP_LINES_JS)["lone"]:
                out.append(w)
        page.set_viewport_size({"width": 820, "height": 1180})
        return out
    assert lone_widths() == [], ("no width below 1200 leaves the account group alone", state)
    flat = page.add_style_tag(content=".mgx-sepend { display: contents !important; }")
    _settle(page)
    assert lone_widths(), ("loose, the account group is alone on its line at some width", state)
    flat.evaluate("e => e.remove()")
    _settle(page)

    # Phase 2b: the account group without its spring.
    page.add_style_tag(content=".mgx-acct { margin-left: 0 !important; }")
    _settle(page)
    old = page.evaluate(_SEP_LINES_JS)
    assert abs(old["acctR"] - old["rowR"]) >= 1.5, ("without its spring the group stops short", json.dumps(old))


def test_the_generate_composer_row_wraps_instead_of_squeezing(logged_in_page):
    """#72 B. The dock's top row (model chip, "pick a model . 1024x1024 . Auto", the run pieces, the
    { } toggle) needs about 640 px and the composer is 373 to 515 px wide on an upright iPad. The row
    did not wrap, so the shrinkable pieces took all of the squeeze: the model chip to a sliver, the
    hint to three lines, the { } toggle to two. Now the row drops to a second line and each keeps its
    size.

    Phase 2a puts the row back to nowrap, with the toggle's own `white-space: nowrap` still in place:
    the chip and the hint crush and the toggle holds one line, which is that declaration's whole job
    (it pins the toggle even when the row is squeezed). Phase 2b takes it away too and the toggle
    breaks onto two lines."""
    for width, height in ((744, 1133), (820, 1180)):
        page = _ipad(logged_in_page, width, height)
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        page.click(".mgx-gen")
        page.wait_for_selector(".mgdock-composer-top .mgrun-inspect-toggle")
        _settle(page)
        probe = """() => ({
            chipClipped: (() => { const s = document.querySelector('.mgdock-modelchip > span:not(.mgdock-chipph)');
                                  return s.scrollWidth - s.clientWidth; })(),
            toggleH: document.querySelector('.mgrun-inspect-toggle').getBoundingClientRect().height,
            framesH: document.querySelector('.mgdock-frames').getBoundingClientRect().height})"""
        m = page.evaluate(probe)
        assert m["chipClipped"] <= 0 and m["toggleH"] < 30 and m["framesH"] < 24, ("%dpx" % width, m)

        squeeze = page.add_style_tag(content=".mgdock-composer-top { flex-wrap: nowrap !important; }")
        _settle(page)
        old = page.evaluate(probe)
        assert old["chipClipped"] > 0 and old["framesH"] >= 24, ("the pre-fix row is crushed at %d" % width, old)
        assert old["toggleH"] < 30, ("the toggle's nowrap holds it to one line even squeezed", old)

        page.add_style_tag(content=".mgrun-inspect-toggle { white-space: normal !important; }")
        _settle(page)
        old2 = page.evaluate(probe)
        assert old2["toggleH"] >= 30, ("without its nowrap the squeezed toggle breaks in two at %d" % width, old2)
        squeeze.evaluate("e => e.remove()")


def test_the_lightbox_arrows_stay_off_a_wide_picture_held_upright(logged_in_page):
    """#72 C. The Lightbox capped the picture at 94vw while the < > buttons reach 64 px in from each
    edge, so a landscape picture on an upright iPad (24 px of margin at 820) ran under both. The cap is
    now the smaller of 94vw and the width less the arrows' 144 px (--lbx-capw). The harness library's
    first picture is a true 900 x 600. Held sideways (1180) the picture was never near the arrows, and
    the box is the one it always was.

    Phase 2 puts the 94vw cap back and the arrows land on the picture."""
    rects = """() => { const r = (s) => { const b = document.querySelector(s).getBoundingClientRect();
                return {l: b.left, t: b.top, r: b.right, b: b.bottom}; };
              return {hero: r('.lbx-hero'), prev: r('.lbx-prev'), next: r('.lbx-next')}; }"""

    def hits(a, b):
        return min(a["r"], b["r"]) - max(a["l"], b["l"]) > 0 and min(a["b"], b["b"]) - max(a["t"], b["t"]) > 0

    for width, height, crowded in ((820, 1180, True), (1180, 820, False)):
        page = _ipad(logged_in_page, width, height)
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        # row 0 is the oldest, so the last card; it is the one with a file behind it
        page.locator(".mgg-card").last.click()
        page.wait_for_selector(".lbx .lbx-hero img")
        _settle(page)
        g = page.evaluate(rects)
        assert not hits(g["hero"], g["prev"]) and not hits(g["hero"], g["next"]), ("%dpx" % width, g)
        if crowded:
            assert g["hero"]["r"] - g["hero"]["l"] <= width - 144 + 1, ("the cap is the width less the arrows", g)
        else:
            assert abs((g["hero"]["r"] - g["hero"]["l"]) - 900) <= 1, ("sideways the picture is its own 900 px", g)

        page.add_style_tag(content=".lbx-hero { width: 94vw !important; max-width: 94vw !important; }")
        _settle(page)
        old = page.evaluate(rects)
        if crowded:
            assert hits(old["hero"], old["prev"]) and hits(old["hero"], old["next"]), (
                "the pre-fix cap puts the arrows on the picture", old)


def test_details_kicker_series_stays_on_one_line(logged_in_page):
    """#72 D. Beside the picture the record column is narrow, and the kicker ("MODEL . v1" and the
    find-more button) is a flex row whose pieces all shrink; the series span was squeezed to 15 to 22 px
    and broke "." and "v1" onto two lines. The span and the button now keep their size, and the model
    name is what gives; a name with no spaces in it breaks anywhere (`overflow-wrap: anywhere`) instead
    of pushing the button out of the row.

    The shared library has no dial-in series, so the span is given the text a real one carries, and the
    kicker a width that cannot hold everything. Each declaration is proven on its own: take the series
    rule away and the span breaks in two; take the button rule away (a short name, so the button is the
    piece left to give) and the button breaks in two; take the wrap rule away and a 49-character name
    pushes the button past the kicker."""
    series = """() => document.querySelector('.p-kicker-series').getBoundingClientRect().height"""
    mini = """() => { const b = document.querySelector('.p-kicker .gd-mini').getBoundingClientRect();
                     return {h: b.height, w: b.width}; }"""
    inside = """() => { const k = document.querySelector('.p-kicker').getBoundingClientRect();
                        const b = document.querySelector('.p-kicker .gd-mini').getBoundingClientRect();
                        return {over: b.right - k.right, kw: k.width}; }"""
    setup = """(o) => { const k = document.querySelector('.p-kicker'); k.style.width = o.width + 'px';
                       document.querySelector('.p-kicker-series').textContent = o.series;
                       k.firstChild.nodeValue = o.name; }"""
    for width, height in ((1024, 1366), (1180, 820)):
        page = _ipad(logged_in_page, width, height)
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        # row 0 (the oldest, so the last card) carries the model name; DETAILS is the card's own ghost chip
        page.evaluate("() => { const c = [...document.querySelectorAll('.mgg-card')].pop();"
                      " c.querySelector('button.mgg-chip.ghost').click(); }")
        page.wait_for_selector(".p-kicker .p-kicker-series", state="attached")
        page.wait_for_selector(".p-kicker .gd-mini", state="attached")
        _settle(page)

        # the series span, with the model name giving
        page.evaluate(setup, {"width": 150, "series": " \u00b7 v1", "name": "HARNESS MODEL"})
        _settle(page)
        assert page.evaluate(series) < 20, "%dpx: the series stays on one line" % width
        undo = page.add_style_tag(content=".p-kicker-series { flex: 0 1 auto !important; white-space: normal !important; }")
        _settle(page)
        assert page.evaluate(series) >= 20, "%dpx: without its rule the series span breaks in two" % width
        undo.evaluate("e => e.remove()")

        # the find-more button, with a name too short to give anything up
        page.evaluate(setup, {"width": 70, "series": " \u00b7 v1", "name": "AB"})
        _settle(page)
        m = page.evaluate(mini)
        assert m["h"] < 30 and m["w"] > 60, ("%dpx: the button keeps its size and its one line" % width, m)
        undo = page.add_style_tag(content=".p-kicker .gd-mini { flex: 0 1 auto !important; white-space: normal !important; }")
        _settle(page)
        m = page.evaluate(mini)
        assert m["h"] >= 30 or m["w"] <= 60, ("%dpx: without its rule the squeezed button breaks in two" % width, m)
        undo.evaluate("e => e.remove()")

        # a long name with no spaces: the button stays in the kicker
        page.evaluate(setup, {"width": 260, "series": " \u00b7 v3 \u00b7 2/4",
                              "name": "ANEXTREMELYLONGMODELNAMEWITHNOSPACESATALLINIT0123456789"})
        _settle(page)
        i = page.evaluate(inside)
        assert i["over"] <= 1, ("%dpx: the button stays inside the kicker" % width, i)
        page.add_style_tag(content=".p-kicker { overflow-wrap: normal !important; }")
        _settle(page)
        i = page.evaluate(inside)
        assert i["over"] > 1, ("%dpx: without overflow-wrap the long name pushes the button out" % width, i)


_INBOX_ITEMS = 40


def test_the_inbox_panel_fits_under_the_header_and_its_list_scrolls(logged_in_page):
    """#97. The inbox (and gift box) panel was sized as if it opened about 86 px from the top of the
    screen (`max-height: calc(100dvh - 96px)`), but it opens under the sticky header, 350 to 400 px
    down, so on a short window its last rows sat below the screen where no scroll could reach them.
    Its room is now the screen less the header (`--mgx-chrome-h`), and the list inside scrolls.
    Measured at the 1280x800 desktop window the owner's report names, a sideways iPad and an upright
    one, with 40 items.

    Phase 2 puts the old `calc(100dvh - 96px)` back and the panel's bottom leaves the screen."""
    items = []
    base = _rf_items()
    for i in range(_INBOX_ITEMS):
        it = dict(base[i % len(base)])
        it["id"] = "n%d" % i
        items.append(it)
    probe = """() => { const p = document.querySelector('.ib-panel'); const b = p.getBoundingClientRect();
        const sc = [...p.querySelectorAll('*')].find((e) => /(auto|scroll)/.test(getComputedStyle(e).overflowY)
                                                          && e.scrollHeight > e.clientHeight + 2);
        const s2 = p.querySelector('.ib-scroll');
        return {top: b.top, bottom: b.bottom, vh: innerHeight, scrolls: !!sc, rows: p.querySelectorAll('.ib-row').length,
                scroll: s2 ? [s2.clientHeight, s2.scrollHeight, getComputedStyle(s2).overflowY] : null,
                chrome: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--mgx-chrome-h'))}; }"""
    for width, height, ipad, short in ((1280, 800, False, True), (1180, 820, True, True), (744, 1133, True, False)):
        page = _ipad(logged_in_page, width, height) if ipad else logged_in_page(width=width, height=height)
        _rf_routes(page, account=_rf_account(social=True))
        page.route(re.compile(r"/api/inbox(\?|$)"), lambda r: _q_json(r, {
            "items": items, "cursor": None, "has_more": False, "csrf": "harness", "read_only": False}))
        _visit(page, "/")
        page.wait_for_selector(".mgx-sepright .ib-door.inbox")
        _dismiss_any_achievement_toast(page)
        page.keyboard.press("Escape")             # the daily-claim prompt a waiting claim raises
        _settle(page)
        page.click(".mgx-sepright .ib-door.inbox")
        page.wait_for_selector(".ib-panel")
        page.wait_for_selector(".ib-panel .ib-row", state="attached")
        _settle(page)
        m = page.evaluate(probe)
        where = "%dx%d: %s" % (width, height, json.dumps(m))
        assert m["chrome"] > 0 and m["top"] >= m["chrome"] - 1, ("it opens under the header", where)
        assert m["bottom"] <= m["vh"] + 0.5, ("the whole panel is on the screen", where)
        assert m["scroll"][2] == "auto" and (m["scrolls"] or not short), ("its own list scrolls when it must", where)

        page.add_style_tag(content=".ib-panel { max-height: calc(100dvh - 96px) !important; }")
        _settle(page)
        old = page.evaluate(probe)
        if short:            # upright, the 12 rows are shorter than either cap, so only the short windows flip
            assert old["bottom"] > old["vh"] + 1, ("the old size runs off the screen at %dx%d" % (width, height), json.dumps(old))


# ---------------------------------------------------------------------------
# The owner's iPad walk of 3.20.5 (2026-10-29, Safari). Two of its three fails were things this file
# could not see as written: the model palette is only wrong AFTER its entry animation has run (and
# _visit freezes every animation), and the inbox only moves when an older page lands while you read.
# ---------------------------------------------------------------------------

_PALETTE_JS = """async () => {
  const m = document.querySelector('.mgx-dock-host .mfly');
  await Promise.all(m.getAnimations().map((a) => a.finished.catch(() => null)));
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  const b = m.getBoundingClientRect();
  // the width a fixed box lays out in: the window less a desktop scrollbar
  return {l: b.left, r: b.right, w: b.width, vw: document.documentElement.clientWidth, anim: getComputedStyle(m).animationName,
          transform: getComputedStyle(m).transform};
}"""


def test_the_generate_model_palette_stays_on_screen_once_its_entry_has_run(logged_in_page):
    """Walk i-03 / i-05 ("Model browser cut off", "Model picker is cut off on right side"). The dock's
    model palette was centred by left:50% + transform:translateX(-50%), and its entry animation
    (mgSlab, fill-mode both) ends on `transform: none`. An animation outranks the rule, so once the
    .42 s entry had run the -50% was gone and the palette's LEFT edge sat at the middle of the screen:
    half of it past the right edge on an iPad, upright or sideways, and on a 1280 px window. Every
    other test here freezes motion before measuring, which drops that last frame, so this one runs
    the animation for real and waits for it to finish. Now the palette is centred by its insets.

    Phase 2 puts the transform centring back: once the entry has run the right edge leaves the
    screen. With the animation off too, the same old rule is centred: the animation's fill was it."""
    for width, height, ipad in ((820, 1180, True), (1180, 820, True), (1280, 800, False)):
        page = _ipad(logged_in_page, width, height) if ipad else logged_in_page(width=width, height=height)
        page.route(re.compile(r"/api/model-search(\?|$)"), lambda r: _q_json(r, {"results": [
            {"model_id": "fake-%d" % i, "title": "Fake model %d" % i, "preview_url": "", "liked_count": i,
             "description": "", "official": False, "should_blur": False} for i in range(12)],
            "has_more": False, "next_cursor": ""}))
        page.goto("/", wait_until="domcontentloaded")          # NOT _visit: the motion is the point
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        page.click(".mgx-gen")
        page.wait_for_selector(".mgdock-modelchip")
        page.wait_for_timeout(600)                              # the dock's own entry
        page.click(".mgdock-modelchip")
        page.wait_for_selector(".mgx-dock-host .mfly")
        g = page.evaluate(_PALETTE_JS)
        where = "%dx%d: %s" % (width, height, json.dumps(g))
        assert g["anim"] != "none", ("the entry animation really ran", where)
        assert g["l"] >= 0 and g["r"] <= g["vw"], ("the palette is on the screen", where)
        if ipad:
            assert abs((g["l"] + g["r"]) / 2 - g["vw"] / 2) <= 1, ("the palette is centred", where)

        page.add_style_tag(content=".mgx-dock-host .mfly { left: 50% !important; right: auto !important;"
                                   " margin-inline: 0 !important; transform: translateX(-50%); }")
        old = page.evaluate(_PALETTE_JS)
        assert old["r"] > old["vw"], ("the old centring runs off the right once the entry has run at %d" % width, old)
        page.add_style_tag(content=".mgx-dock-host .mfly { animation: none !important; }")
        still = page.evaluate(_PALETTE_JS)
        # where the old rule meant it to be (it is the animation's fill that defeated it), and where it is now
        assert still["r"] <= still["vw"], ("without the animation the old rule was on screen", still)
        assert abs(still["l"] - g["l"]) <= 1 and abs(still["r"] - g["r"]) <= 1, ("now it sits where it was drawn to", where, still)


def _older_pages_items(k, per=20):
    """Page k of an inbox the way PixAI pages it (newest first, 20 a time). Each page opens with
    likes and comments on two works only that page has, then PixAI news: the panel cards works
    FIRST, so an older page's works land above the EVERYTHING ELSE rows at the end."""
    out = []
    for j in range(per):
        i = k * per + j
        at = _rf_iso(-(i + 1) / 24.0)
        if j < 4:
            art = {"id": str(5000 + k * 10 + j // 2), "title": "Work %d-%d" % (k, j // 2), "thumb": "", "media_id": ""}
            out.append({"id": "o%d" % i, "type": "COMMENT" if j % 2 else "LIKE", "cat": "comment" if j % 2 else "like",
                        "unread": False, "created_at": at, "users": [{"id": "u%d" % i, "name": "kurone%d" % i}],
                        "artwork": art, "content": "comment %d" % i})
        else:
            out.append({"id": "o%d" % i, "type": "NEWS", "cat": "news", "unread": False, "created_at": at,
                        "users": [], "artwork": None, "content": "PixAI news number %d" % i})
    return out


_INBOX_ROW_IN_VIEW_JS = """(text) => {
  const s = document.querySelector('.ib-panel .ib-scroll'); const sb = s.getBoundingClientRect();
  const rows = [...s.querySelectorAll('.ib-row')];
  const norm = (e) => e.innerText.replace(/\\s+/g, ' ').trim().slice(0, 40);
  let row = null;
  if (text) row = rows.find((e) => norm(e) === text);
  else for (const e of rows) { const b = e.getBoundingClientRect(); if (b.top >= sb.top && b.top < sb.bottom) row = e; }
  return row ? {text: norm(row), y: row.getBoundingClientRect().top - sb.top, rows: rows.length,
                scrollTop: s.scrollTop, scrollH: s.scrollHeight} : null;
}"""


def test_an_older_inbox_page_lands_without_moving_the_row_you_are_reading(logged_in_page):
    """Walk i-04 ("Gets to bottom but bounces back up 3 lines", upright and sideways). Reaching the end
    of the inbox list reads the next, older page, and the panel draws work cards first and EVERYTHING
    ELSE after, so a like or comment in that page on a work not carded yet lands ABOVE the rows the
    reader is on. Safari keeps the scroll offset, so those rows slid down by the new cards' height; a
    browser with scroll anchoring keeps the TOP row in view instead, which on a tall upright panel is
    above the new cards and moves the same rows anyway. Now the list keeps the row being read in
    place itself, and the browser's anchoring is off on the list so it is the one rule everywhere.

    The older page is held until the row in view has been measured, then let through. The pre-fix
    bundle moves that row by the inserted cards at 820 x 1180 (both engines) and at 1180 x 820 in an
    engine without anchoring; this asserts it does not move at all."""
    for width, height in ((820, 1180), (1180, 820)):
        page = _ipad(logged_in_page, width, height)
        _rf_routes(page, account=_rf_account(social=True))
        held = []

        def inbox(route):
            m = re.search(r"before=c(\d+)", route.request.url)
            k = int(m.group(1)) if m else 0
            if k and not held_open[0]:
                held.append(route)
                return
            # 30 a page, not PixAI's 20: this is the reader who SCROLLED to the end, so the first page has
            # to be longer than the panel, and since the header is two lines on an upright iPad (owner's
            # pick B, 2026-11-01) the panel holds 20 of these short rows whole at 820 x 1180. A page that
            # fits is read on by the list itself, at its top (the next test).
            _q_json(route, {"items": _older_pages_items(k, per=30), "cursor": "c%d" % (k + 1) if k < 2 else None,
                            "has_more": k < 2, "csrf": "harness", "read_only": False})
        held_open = [False]
        page.route(re.compile(r"/api/inbox(\?|$)"), inbox)
        _visit(page, "/")
        page.wait_for_selector(".mgx-sepright .ib-door.inbox")
        _dismiss_any_achievement_toast(page)
        page.keyboard.press("Escape")             # the daily-claim prompt a waiting claim raises
        _settle(page)
        page.locator(".mgx-sepright .ib-door.inbox").tap()
        page.wait_for_selector(".ib-panel .ib-row")
        _settle(page)
        page.evaluate("() => { const s = document.querySelector('.ib-panel .ib-scroll'); s.scrollTop = s.scrollHeight; }")
        page.wait_for_function("() => document.querySelectorAll('.ib-panel .ib-row').length > 0")
        for _ in range(40):                       # the end of the list asks for the older page
            if held:
                break
            page.wait_for_timeout(50)
        assert held, "reaching the end asked for the older page"
        _settle(page)
        before = page.evaluate(_INBOX_ROW_IN_VIEW_JS, None)
        held_open[0] = True
        for r in held:
            inbox(r)
        page.wait_for_function("(n) => document.querySelectorAll('.ib-panel .ib-row').length > n", arg=before["rows"])
        _settle(page)
        after = page.evaluate(_INBOX_ROW_IN_VIEW_JS, before["text"])
        where = "%dx%d: %s -> %s" % (width, height, json.dumps(before), json.dumps(after))
        assert after and after["rows"] > before["rows"], ("the older page landed", where)
        assert abs(after["y"] - before["y"]) < 1, ("the row being read did not move", where)


def test_a_first_inbox_page_that_fits_still_reads_the_older_ones(logged_in_page):
    """Review of pick B (2026-11-01). The end of the inbox list is reached by scrolling it, and a list
    that does not overflow never scrolls: on an upright iPad (820 x 1180), under the two-line header,
    the panel holds PixAI's whole 20-row page, so the older notifications were out of reach (master
    had the same; the 4-line header of a62 hid it). Now, once a page lands, while there are more and
    the list still fits its box, the next page is read without any scrolling, page by page until the
    list scrolls or there are no more.

    The older page is held until the first page has been measured, so the test knows that page fit.
    Phase 2 opens the same inbox in a list too short for it (it overflows, as a real reader's would
    once there is more than fits): nothing is read until the reader scrolls, so the read above came
    from the fill, not from anything else on the page."""
    for phase in ("fits", "overflows"):
        page = _ipad(logged_in_page, 820, 1180)
        _rf_routes(page, account=_rf_account(social=True))
        asked, held = [], []

        def inbox(route, hold=True):
            m = re.search(r"before=c(\d+)", route.request.url)
            k = int(m.group(1)) if m else 0
            if k:
                asked.append(k)
                if hold and len(asked) == 1:
                    held.append(route)
                    return
            # 12 a page: well inside the panel whatever the platform's fonts make a row's height
            _q_json(route, {"items": _older_pages_items(k, per=12), "cursor": "c%d" % (k + 1) if k < 2 else None,
                            "has_more": k < 2, "csrf": "harness", "read_only": False})
        page.route(re.compile(r"/api/inbox(\?|$)"), inbox)
        _visit(page, "/")
        page.wait_for_selector(".mgx-sepright .ib-door.inbox")
        _dismiss_any_achievement_toast(page)
        page.keyboard.press("Escape")             # the daily-claim prompt a waiting claim raises
        if phase == "overflows":
            page.add_style_tag(content=".ib-panel .ib-scroll { max-height: 240px !important; }")
        _settle(page)
        page.locator(".mgx-sepright .ib-door.inbox").tap()
        page.wait_for_selector(".ib-panel .ib-row")
        _settle(page)
        for _ in range(30):
            if asked:
                break
            page.wait_for_timeout(50)
        box = page.evaluate("() => { const s = document.querySelector('.ib-panel .ib-scroll');"
                            " return {sh: s.scrollHeight, ch: s.clientHeight, top: s.scrollTop,"
                            " rows: document.querySelectorAll('.ib-panel .ib-row').length}; }")
        where = "%s: asked %r, %s" % (phase, asked, json.dumps(box))
        if phase == "fits":
            assert box["sh"] <= box["ch"] + 40 and box["top"] == 0, ("the first page fits and nobody scrolled", where)
            assert asked == [1], ("the older page is read without scrolling", where)
            for r in held:
                inbox(r, hold=False)
            page.wait_for_function("(n) => document.querySelectorAll('.ib-panel .ib-row').length > n", arg=box["rows"])
        else:
            assert box["sh"] > box["ch"] + 40 and box["top"] == 0, ("the list overflows, unscrolled", where)
            assert asked == [], ("an overflowing list waits for the reader to scroll", where)


def test_the_desktop_contests_card_grid_fits_the_window(logged_in_page):
    """The community card grid must never be wider than the Contests window. A bare `1fr`
    track has an automatic minimum of its content's min-content width, and the card title is
    `white-space: nowrap`, so one long contest title used to push both tracks past the
    window and the slab scrolled sideways (owner, 1568x724, 2026-11-18). Measured on the
    scroller itself, not read off the stylesheet."""
    long_title = "The Very Long Contest Title " * 5          # well past 120 characters
    board = {"contests": [
        {"id": "c%d" % i, "slug": "long-%d" % i,
         "title": long_title if i < 2 else "Short %d" % i,
         "type": "community", "status": "running", "active": True,
         "vote_type": "user_vote", "prize_amount": 500000, "prize_distribution": [],
         "cover_url": "https://harness.invalid/wide-%d.svg" % i,
         "start_at": "2026-08-01T00:00:00.000Z", "end_at": "2099-01-01T00:00:00.000Z",
         "result_at": "2099-02-01T00:00:00.000Z",
         "url": "https://pixai.art/en/contest/long-%d" % i,
         "description": "x", "rules": [], "tack_name": "t", "desc_url": "", "result_url": ""}
        for i in range(4)], "official": 0, "community": 4}
    page = logged_in_page(width=1568, height=724)
    _json_route(page, "**/api/contests", board)
    _json_route(page, "**/api/contest/mine",
                {"contests": [], "total_entries": 0, "sync_running": False})
    _json_route(page, "**/api/contest/*/artworks", {"entries": [], "total_count": 0})
    _json_route(page, "**/api/contest/sync", {"started": False, "skipped": "recent"})
    page.route("https://harness.invalid/**", lambda route: route.fulfill(
        status=200, content_type="image/svg+xml",
        body='<svg xmlns="http://www.w3.org/2000/svg" width="2400" height="300"/>'))
    page.goto("/", wait_until="domcontentloaded")
    _freeze_motion(page)
    page.wait_for_selector(".mgx-navspine", timeout=10_000)
    page.click('.mgx-navspine button.mgx-nav:has-text("Contests")')
    page.wait_for_selector(".mgct-cardwrap", timeout=10_000)
    _settle(page)
    geo = page.evaluate("""() => {
        const slab = document.querySelector('.mgct-slab');
        const s = slab.getBoundingClientRect();
        return {sw: slab.scrollWidth, cw: slab.clientWidth, right: s.right,
                cards: [...document.querySelectorAll('.mgct-cardwrap')]
                         .map(c => c.getBoundingClientRect().right)};
    }""")
    assert len(geo["cards"]) == 4, geo
    assert geo["sw"] <= geo["cw"] + 1, (
        "the Contests window scrolls sideways: scrollWidth {} > clientWidth {}".format(
            geo["sw"], geo["cw"]))
    for right in geo["cards"]:
        assert right <= geo["right"] + 1, (
            "a contest card's right edge {} is past the window's {}".format(right, geo["right"]))


# ---------------------------------------------------------------------------
# The app's own pages under their Content-Security-Policy (app security review 2026-11-19,
# finding 4), and the front door's origin check (finding 2) seen from a real browser.
# ---------------------------------------------------------------------------

# Every policy violation the page reports, collected before any page script runs.
_CSP_WATCH_JS = """
window.__mgCsp = [];
document.addEventListener('securitypolicyviolation', function (e) {
  window.__mgCsp.push(e.violatedDirective + ' ' + (e.blockedURI || 'inline'));
});
"""


def _csp_clean(page, console):
    seen = page.evaluate("() => window.__mgCsp || []")
    refused = [m for m in console if "Content Security Policy" in m or "Refused to" in m]
    assert not seen and not refused, (seen, refused)


def _watch(page):
    console = []
    page.on("console", lambda m: console.append(m.text) if m.type == "error" else None)
    page.add_init_script(_CSP_WATCH_JS)
    return console


def test_the_sign_in_page_runs_under_its_policy(render_server, render_browser):
    ctx = render_browser.new_context(viewport=DESKTOP, base_url=render_server.base_url)
    try:
        page = ctx.new_page()
        console = _watch(page)
        r = page.goto("/login", wait_until="networkidle")
        assert "nonce-" in r.headers["content-security-policy"]
        page.wait_for_selector("input[name=username]")      # the bundle mounted
        _csp_clean(page, console)
    finally:
        ctx.close()


@pytest.mark.parametrize("viewport", [DESKTOP, PHONE])
def test_the_app_and_the_loom_run_under_their_policy_and_their_writes_pass(
        logged_in_page, viewport):
    page = logged_in_page(**viewport)
    console = _watch(page)
    page.goto("/", wait_until="networkidle")
    assert page.evaluate("() => document.getElementById('root').children.length") > 0
    assert page.evaluate("() => typeof window.MG_UPSCALE") == "object"   # nonced boot data ran
    # A real same-origin write from the app's page passes the front door (Origin and
    # Sec-Fetch-Site are the browser's own).
    status = page.evaluate("""() => fetch('/api/view-presets', {method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({csrf: window.MG_BOOT.csrf, name: 'csp-probe', query: '?q=1'})})
        .then(r => r.status)""")
    assert status == 200
    _csp_clean(page, console)
    page.goto("/loom", wait_until="networkidle")
    page.wait_for_selector(".lv-overlay, #root > *")
    saved = page.evaluate("""() => window.storage.set('csp-probe', '{}').then(r => !!r.ok)""")
    assert saved is True
    _csp_clean(page, console)


def test_the_connect_page_runs_under_its_policy_and_reaches_its_route(logged_in_page):
    page = logged_in_page()
    console = _watch(page)
    page.goto("/mirror/connect", wait_until="networkidle")
    # its inline script ran: with no opener it says so
    assert page.inner_text("#mc-status") == "Not connected."
    d = page.evaluate("""() => fetch('/api/mirror/connect-token', {method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({csrf: window.MG_MIRROR_CONNECT.csrf, token: 'not.a.token'})})
        .then(r => r.json().then(j => [r.status, j]))""")
    assert d[0] == 200 and d[1]["ok"] is False and "a PixAI sign-in" in d[1]["error"]
    _csp_clean(page, console)


def test_a_page_on_another_port_is_refused_by_the_front_door(logged_in_page, render_server):
    """The review's scenario in a real browser: a page served from ANOTHER port of this PC
    (here a second tiny server) posts to this one with the signed-in cookie riding along --
    same-site, so the Lax cookie is sent. The front door refuses it."""
    import http.server
    page = logged_in_page()
    target = render_server.base_url.rstrip("/")
    html = ("<!doctype html><script>window.__r = fetch('%s/api/server/stop', {method: 'POST',"
            " credentials: 'include', mode: 'no-cors'}).then(() => 'sent');</script>" % target)

    class _H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = html.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass
    other = http.server.HTTPServer(("127.0.0.1", 0), _H)
    threading.Thread(target=other.serve_forever, daemon=True).start()
    seen = []
    page.on("response", lambda r: seen.append(r.status) if "/api/server/stop" in r.url else None)
    try:
        page.goto("http://127.0.0.1:%d/" % other.server_address[1], wait_until="networkidle")
        page.evaluate("() => window.__r")
        page.wait_for_timeout(200)
    finally:
        other.shutdown()
        other.server_close()
    assert seen == [403], seen
    # ...and this server is still up and still has the session
    assert page.goto(target + "/api/ping").status == 200


# ---------------------------------------------------------------------------
# 3.21.x look picks, round 2 (owner, 2026-11-19; look board LOOK_BOARD_2026-11-19_round2.html):
#   topic 2 option B -- Download and Remix on the viewer's bar, in two groups: make | keep
#   topic 6 option A -- My Art's All time / 30 days switch
# ---------------------------------------------------------------------------

_BAR_LABELS_JS = """(sel) => [...document.querySelector(sel).children].flatMap((c) => {
    if (/(^|\\s)(lbx|lbm)-vsep(\\s|$)/.test(c.className)) return ['|'];
    if (/(^|\\s)lbx-group(\\s|$)/.test(c.className)) return [...c.children].map((k) => k.textContent.trim());
    return [c.textContent.trim()]; })"""


def test_the_desktop_viewer_bar_is_make_then_keep_with_download_and_remix(
        phone_q_server, render_browser, monkeypatch):
    """Look board round 2, topic 2 B: the bar is two groups with a thin rule between -- make (Edit, To
    Video, Remix, Upscale), keep (Download, Publish, Make a recipe, Similar, Details) -- then Slideshow
    and Close. Download takes the metal, Publish is a plain chip, Download is the same /full/<id>?dl=1
    link Details has, D downloads, and Remix does what Details' Remix does: closes the viewer, opens the
    Generate dock, spends nothing. Delete locally left Details' first row for the end of its second."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch, touch=False, viewport=DESKTOP)
    try:
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        page.locator('.mgg-card:has(img[src*="/thumbs/500.jpg"])').first.click()
        page.wait_for_selector(".lbx .lbx-hero img")
        _settle(page)
        labels = page.evaluate(_BAR_LABELS_JS, ".lbx-acts")
        assert labels.count("|") == 2, labels
        bars = [i for i, x in enumerate(labels) if x == "|"]

        def at(word):
            return next(i for i, x in enumerate(labels) if word in x)
        order = [at("Edit"), at("To Video"), at("Remix"), at("Upscale"), bars[0], at("Download"), at("Publish"),
                 at("Similar"), at("Details"), bars[1], at("Slideshow"), at("Close")]
        assert order == sorted(order) and len(set(order)) == len(order), labels
        dl = page.locator(".lbx-acts a.lbx-download")
        assert dl.get_attribute("href") == "/full/500?dl=1"
        assert "lbx-chip-metal" in dl.get_attribute("class")
        assert "lbx-chip-metal" not in page.locator(".lbx-chip:has-text('Publish')").get_attribute("class")
        assert "lbx-chip-metal" in page.locator(".lbx-chip:has-text('Slideshow')").get_attribute("class")
        assert "D download" in page.locator(".lbx-hint").inner_text()
        # the whole bar is on screen at a normal desktop width
        r = _q_box(page, ".lbx-acts")
        assert r["l"] >= 0 and r["r"] <= DESKTOP["width"], r
        # D downloads through the same link
        with page.expect_download() as dlinfo:
            page.keyboard.press("d")
        assert "dl=1" in dlinfo.value.url
        # Remix: the viewer closes, the dock opens, nothing is sent
        page.click(".lbx-chip:has-text('Remix')")
        page.wait_for_selector(".lbx", state="detached")
        page.wait_for_selector(".mgdock")
        assert _q_generation_posts(seen) == []
        # Details: Delete locally is on the second row, off the Download row
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        page.locator('.mgg-card:has(img[src*="/thumbs/500.jpg"])').first.click()
        page.wait_for_selector(".lbx .lbx-hero img")
        page.click(".lbx-acts a:has-text('Details')")
        page.wait_for_selector(".p-actions-more")
        assert page.locator(".p-actions-primary .btn-danger").count() == 0
        assert page.locator(".p-actions-primary:has-text('Download')").count() == 1
        last = page.evaluate("""() => [...document.querySelectorAll('.p-actions-more > *')].map((e) => e.textContent.trim())""")
        assert "Delete locally" in last, last
        assert last.index("Delete locally") >= len(last) - 2, last
    finally:
        ctx.close()


def test_the_phone_viewer_row_has_remix_and_download_in_make_then_keep(
        phone_q_server, render_browser, monkeypatch):
    """Look board round 2, topic 2 B on the phone: the same two groups in the viewer's action row,
    Remix after To Video, Download (the record's link) opening the keep group. A tap on Remix leaves
    the viewer and sends nothing."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        _q_tile(page, 0).click()
        page.wait_for_selector(".lbm-actsrow .lbm-similar")
        labels = page.evaluate(_BAR_LABELS_JS, ".lbm-actsrow")
        assert labels.count("|") == 2, labels
        i1, i2 = labels.index("|"), len(labels) - 1 - labels[::-1].index("|")
        make, keep = labels[:i1], labels[i1 + 1:i2]
        assert [m for m in make if "Remix" in m] and [m for m in make if "To Video" in m] \
            and [m for m in make if "Upscale" in m], labels
        assert make.index(next(m for m in make if "To Video" in m)) < make.index(next(m for m in make if "Remix" in m)), labels
        assert "Download" in keep[0] and any("Similar" in k for k in keep) and any("Details" in k for k in keep), labels
        assert "Slideshow" in labels[-1], labels
        assert page.locator(".lbm-actsrow a.lbm-download").get_attribute("href") == "/full/500?dl=1"
        _dismiss_any_achievement_toast(page)
        page.click(".lbm-actsrow .lbm-remix")
        page.wait_for_selector(".lbm-root", state="detached")
        assert _q_generation_posts(seen) == []
    finally:
        ctx.close()


_MYART_STUB = {
    "items": [
        {"media_id": "m%d" % i, "artwork_id": "a%d" % i, "title": "Work %d" % i, "thumb": "/thumbs/500.jpg",
         "is_video": False, "is_nsfw": False, "date": "2026-10-0%d" % i, "created_at": "2026-10-0%dT00:00:00Z" % i,
         "tags": [], "public": True, "sensitive": False, "likes": likes, "comments": 0, "views": views,
         "views_30": v30, "likes_30": l30}
        for i, (views, likes, v30, l30) in enumerate(
            [(5000, 40, 100, 1), (900, 10, 700, 3), (300, 5, 200, 7)], start=1)],
    "csrf": "x", "coverage": {"media": 3, "artworks": 3},
    "window": {"days": 30, "since": "2026-11-19", "full": False, "seen": True},
}
_YOURART_STUB = {"items": [], "totals": {"count": 3, "views": 6200, "likes": 55, "comments": 0, "views_rows": 3},
                 "views_synced": True, "views_at": "", "spikes": []}


def _myart_stats(page, sel):
    return page.evaluate("""(s) => [...document.querySelectorAll(s)].map((e) => [...e.children].map((c) => c.textContent.trim()).join(' '))""", sel)


def test_the_desktop_my_art_switch_flips_totals_bars_and_sorts_and_says_since(
        phone_q_server, render_browser, monkeypatch):
    """Look board round 2, topic 6 A: an All time / 30 days switch beside Sort. All time is today's
    panel unchanged; 30 days swaps Views and Likes in the stat row for the window's totals (labelled
    'since <date>' while fewer than 30 days of readings exist), each card's views and bar to the
    window's number, and Most viewed to the window's order."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch, touch=False, viewport=DESKTOP)
    try:
        page.route("**/api/myart/items", lambda r: _q_json(r, _MYART_STUB))
        page.route("**/api/your-art", lambda r: _q_json(r, _YOURART_STUB))
        _visit(page, "/")
        page.wait_for_selector(".mgg-card")
        _dismiss_any_achievement_toast(page)
        page.click("button:has-text('My Art')")
        page.wait_for_selector(".mgma2-seg")
        page.wait_for_selector(".mgma2-fviews")
        assert [b.strip() for b in page.locator(".mgma2-seg button").all_inner_texts()] == ["All time", "30 days"]
        assert page.locator(".mgma2-seg button.on").inner_text() == "All time"
        stats = _myart_stats(page, ".mgma2-stat")
        assert "6,200" in stats[1] and "Total views" in stats[1], stats
        page.click(".mgma2-seg button:has-text('30 days')")
        _settle(page)
        stats = _myart_stats(page, ".mgma2-stat")
        assert stats[1] == "1,000 Views, since Nov 19", stats
        assert stats[2] == "11 Likes, since Nov 19", stats
        assert stats[0].startswith("3") and "Published" in stats[0], stats
        views = [v.strip() for v in page.locator(".mgma2-fviews .n").all_inner_texts()]
        assert sorted(views) == ["100 views", "200 views", "700 views"], views
        # the best card's bar is full, the others a share of it
        widths = page.evaluate("""() => [...document.querySelectorAll('.mgma2-fviews')].map((f) => [f.querySelector('.n').textContent,
            f.querySelector('.mgma-bar').style.width])""")
        assert dict(widths)["700 views"] == "100%", widths
        # a full 30 days says "30 days"
        full = dict(_MYART_STUB, window={"days": 30, "since": "2026-10-01", "full": True, "seen": True})
        page.unroute("**/api/myart/items")
        page.route("**/api/myart/items", lambda r: _q_json(r, full))
        page.click("button:has-text('Close')") if page.locator("button.mgv-x").count() == 0 else page.click("button.mgv-x")
        page.click("button:has-text('My Art')")
        page.wait_for_selector(".mgma2-seg")
        page.click(".mgma2-seg button:has-text('30 days')")
        _settle(page)
        assert _myart_stats(page, ".mgma2-stat")[1] == "1,000 Views, 30 days"
        assert _q_generation_posts(seen) == []
    finally:
        ctx.close()


def test_the_phone_my_art_switch_flips_the_totals_and_the_card_numbers(
        phone_q_server, render_browser, monkeypatch):
    """Look board round 2, topic 6 A on the phone: the same switch in the toolbar, the same numbers."""
    ctx, page, seen = _q_page(render_browser, phone_q_server, monkeypatch)
    try:
        _q_open(page)
        page.route("**/api/myart/items", lambda r: _q_json(r, _MYART_STUB))
        page.route("**/api/your-art", lambda r: _q_json(r, _YOURART_STUB))
        page.click("button[title=More]")
        page.click(".glm-menu-item:has-text('My Art')")
        page.wait_for_selector(".myam-spanseg")
        page.wait_for_selector(".mgma2-fviews")
        assert [b.strip() for b in page.locator(".myam-spanseg button").all_inner_texts()] == ["All time", "30 days"]
        r = _q_box(page, ".myam-spanseg")
        assert r["l"] >= 0 and r["r"] <= PHONE["width"], r
        assert "6,200" in _myart_stats(page, ".myam-statcell")[1]
        page.click(".myam-spanseg button:has-text('30 days')")
        _settle(page)
        stats = _myart_stats(page, ".myam-statcell")
        assert stats[1] == "1,000 Views, since Nov 19", stats
        assert stats[2] == "11 Likes, since Nov 19", stats
        views = [v.strip() for v in page.locator(".mgma2-fviews .n").all_inner_texts()]
        assert sorted(views) == ["100 views", "200 views", "700 views"], views
    finally:
        ctx.close()
# 3.21.x look picks, round 2 (moonglade-internal DECISIONS "3.21.x look picks, round 2"; the
# pixel source is design/board/LOOK_BOARD_2026-11-19_round2.html): topic 1 option B, the price
# as a second line INSIDE the button that spends, dim until priced; and topic 4 option C, a
# card per video model with its price for this picture at each length. Measured at the owner's
# desktop dock size (1568x724) and the phone (390x844).
# ---------------------------------------------------------------------------
LOOK_DESKTOP = {"width": 1568, "height": 724}


def _spend_button(page, selector):
    """The button's two lines and its box, as the browser draws them."""
    return page.evaluate("""(sel) => {
        const b = document.querySelector(sel);
        if (!b) return null;
        const a = b.querySelector('.mgspend-a'), s = b.querySelector('.mgspend-s');
        const r = (el) => { const x = el.getBoundingClientRect();
            return {top: x.top, bottom: x.bottom, left: x.left, right: x.right}; };
        return {disabled: b.disabled, cls: b.className, priced: b.dataset.priced || '',
                action: a ? a.textContent : null, sub: s ? s.textContent : null,
                box: r(b), a: a ? r(a) : null, s: s ? r(s) : null,
                outline: getComputedStyle(b).outlineColor, outlineStyle: getComputedStyle(b).outlineStyle,
                vw: innerWidth, vh: innerHeight};
    }""", selector)


def _token_color(page, token):
    return page.evaluate("""(t) => { const p = document.createElement('span');
        p.style.color = 'var(' + t + ')'; document.body.appendChild(p);
        const c = getComputedStyle(p).color; p.remove(); return c; }""", token)


def _two_lines_inside(g):
    """The action over the price, both inside the button, the button inside the viewport."""
    assert g["a"] and g["s"], g
    assert g["s"]["top"] >= g["a"]["bottom"] - 1, "the price is the SECOND line, under the action: %r" % g
    for k in ("a", "s"):
        assert g["box"]["left"] - 1 <= g[k]["left"] and g[k]["right"] <= g["box"]["right"] + 1, g
        assert g["box"]["top"] - 1 <= g[k]["top"] and g[k]["bottom"] <= g["box"]["bottom"] + 1, g
    assert 0 <= g["box"]["left"] and g["box"]["right"] <= g["vw"], g
    assert 0 <= g["box"]["top"] and g["box"]["bottom"] <= g["vh"], g


_UNPRICED = "Couldn't check the price"


def test_the_dock_says_the_price_inside_generate_and_stays_dim_until_priced(logged_in_page, monkeypatch):
    """Desktop 1568x724, look pick round 2 topic 1 B: before a model the Generate button is dim
    and says "pick a model first"; priced, it is live with "≈ 5,100 credits" under the word (the
    badge beside it no longer carries a price line); a free card reads "Free · uses 1 card" with
    the emerald ring; a price check that fails leaves it dim saying "Couldn't check the price"."""
    _fake_unlimited_pixai(monkeypatch)
    page = logged_in_page(**LOOK_DESKTOP)
    _run_harness_guards(page, monkeypatch)
    answer = {"v": None}
    page.route("**/api/price", lambda r: r.continue_() if answer["v"] is None else _q_json(r, answer["v"]))
    _visit(page, "/")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    page.click(".mgx-gen")
    page.wait_for_selector(".mgdock")
    go = ".mgdock-gocol > .mgdock-gen"
    page.wait_for_selector(go + " .mgspend-s")
    # the probe's first pass says "checking the price…", then lands on "nothing to price"
    page.wait_for_function("(s) => document.querySelector(s + ' .mgspend-s').textContent === 'pick a model first'",
                           arg=go)
    g = _spend_button(page, go)
    assert g["disabled"] and g["priced"] == "" and " off" in " " + g["cls"], g
    assert (g["action"], g["sub"]) == ("✦ Generate", "pick a model first"), g
    assert page.locator(".mgdock-gocol > .cost-badge .mgc-main").count() == 0, \
        "the line above the button goes: the price is the button's"

    if not page.locator(".mgdock-modelrow").is_visible():
        page.click(".mgdock-expand")
    page.wait_for_selector(".mgdock-modelrow", state="visible")
    page.click(".mgdock-modelrow")
    page.wait_for_selector(".mfly.open .mg-card")
    page.locator(".mfly.open .mg-card").first.click()
    page.wait_for_function("(s) => document.querySelector(s).dataset.priced === '1'", arg=go)
    g = _spend_button(page, go)
    assert g["disabled"] and g["sub"] == "≈ 5,100 credits", "priced, but the host's own gate (no prompt) holds: %r" % g
    page.fill(".mgdock-prompt", "1girl, moonlit glade")
    page.wait_for_function("(s) => !document.querySelector(s).disabled", arg=go)
    _settle(page)
    # Entering a mode or a field re-prices at once: usePriceProbe.refresh blanks the button's
    # sub line and settles it only after PRICE_DEBOUNCE_MS (250ms); _settle is two frames.
    page.wait_for_function("([s, t]) => { const e = document.querySelector(s + ' .mgspend-s');"
                           " return e && e.textContent === t; }", arg=[go, "≈ 5,100 credits"])
    g = _spend_button(page, go)
    assert not g["disabled"] and g["sub"] == "≈ 5,100 credits" and " free" not in " " + g["cls"], g
    _two_lines_inside(g)
    assert page.locator(".mgdock-gocol > .cost-badge .mgc-main").count() == 0

    def reprice(payload, _size_index):
        """Answer the next price check with `payload`, and move a priced field (the size) to
        a stop it is not on, so the probe asks again."""
        answer["v"] = payload
        if not page.locator(".mgdock-slabs:not(.mgdock-editslabs)").first.is_visible():
            page.click(".mgdock-expand")
        page.wait_for_selector(".mgdock-slabs:not(.mgdock-editslabs) .mgdock-stops", state="visible")
        moved = page.evaluate("""() => {
            const slabs = [...document.querySelectorAll('.mgdock-slabs:not(.mgdock-editslabs) .mgdock-slab')];
            const b = [...slabs[1].querySelectorAll('.mgdock-stops')[0].querySelectorAll('button')]
                .find((x) => !x.disabled && !x.classList.contains('on'));
            if (b) b.click();
            return !!b; }""")
        assert moved, "a size stop to move to"

    def sub_is(text):
        try:
            page.wait_for_function("([s, t]) => document.querySelector(s + ' .mgspend-s').textContent === t",
                                   arg=[go, text])
        except _PlaywrightTimeout:
            raise AssertionError("the button never said %r: %r" % (text, _spend_button(page, go))) from None

    reprice({"cost": 5100, "free": True, "card_name": "Daily card", "cards": 3}, 1)
    sub_is("Free · uses 1 card")
    _settle(page)
    g = _spend_button(page, go)
    assert not g["disabled"] and " free" in " " + g["cls"], g
    assert g["outlineStyle"] == "solid" and g["outline"] == _token_color(page, "--emerald"), \
        "a free answer wears the emerald ring: %r" % g
    _two_lines_inside(g)

    reprice({"error": "the harness says no"}, 2)
    sub_is(_UNPRICED)
    g = _spend_button(page, go)
    assert g["disabled"] and g["priced"] == "", "a failed check leaves the button dim: %r" % g

    # The proof the dim state is the button's own rule, not a host gate: with a price back, the
    # same button is live again.
    reprice({"cost": 2400, "free": False}, 0)
    sub_is("≈ 2,400 credits")
    assert not _spend_button(page, go)["disabled"]


def test_the_phone_create_tab_says_the_price_inside_generate(logged_in_page, monkeypatch):
    """Phone 390x844, look pick round 2 topic 1 B: the Create tab's Generate is dim and says
    "pick a model first" with no model; with one it is live with the price as its second line,
    both lines inside the full-width button, on screen."""
    _fake_unlimited_pixai(monkeypatch)
    page = logged_in_page(**PHONE)
    _run_harness_guards(page, monkeypatch)
    _visit(page, "/")
    _settle(page)
    page.click("button:has-text('Create')")
    _cm_section(page, "Model")   # the phone layout (round 2, pick B) keeps the model row in Model
    page.wait_for_selector(".cm-modelrow")
    page.wait_for_function("() => { const s = document.querySelector('.cm-generate .mgspend-s');"
                           " return !!s && s.textContent === 'pick a model first'; }")
    g = _spend_button(page, ".cm-generate")
    assert g["disabled"] and (g["action"], g["sub"]) == ("✦ Generate", "pick a model first"), g
    page.click(".cm-modelrow")
    page.wait_for_selector(".mfly.open .mg-card")
    page.locator(".mfly.open .mg-card").first.click()
    page.wait_for_function("() => !document.querySelector('.mfly.open')", timeout=5000)
    page.wait_for_function("() => document.querySelector('.cm-generate').dataset.priced === '1'")
    _cm_section(page, "Prompt")   # the prompt box lives in the Prompt section
    page.fill("textarea.cm-ta", "1girl, moonlit glade")
    page.wait_for_function("() => !document.querySelector('.cm-generate').disabled")
    page.locator(".cm-generate").scroll_into_view_if_needed()
    _settle(page)
    # Entering a mode or a field re-prices at once: usePriceProbe.refresh blanks the button's
    # sub line and settles it only after PRICE_DEBOUNCE_MS (250ms); _settle is two frames.
    page.wait_for_function("([s, t]) => { const e = document.querySelector(s + ' .mgspend-s');"
                           " return e && e.textContent === t; }", arg=[".cm-generate", "≈ 5,100 credits"])
    g = _spend_button(page, ".cm-generate")
    assert not g["disabled"] and g["sub"] == "≈ 5,100 credits", g
    _two_lines_inside(g)
    assert page.locator(".cm-cost .cost-badge .mgc-main").count() == 0, "no price line above the button"


def _video_price(body):
    """A price per engine and length, as /api/price would answer -- V4.0 Lite covered by a card."""
    rate = {"v4.0.1": 5500, "v4.0": 14000, "tbkv1.0.1": 4200, "tbkv1.0": 2380, "v3.2": 3000,
            "v3.0.2": 1800, "v3.0": 2000, "v3.0.1": 4480, "v2.7": 5600}
    cost = rate.get(body.get("video_model"), 1000) * int(body.get("duration") or 5)
    if body.get("video_model") == "v4.0.1":
        return {"cost": cost, "free": True, "card_name": "V4.0 card", "cards": 9, "cards_needed": 1}
    return {"cost": cost, "free": False}


def _video_cards(page, root):
    return page.evaluate("""(root) => [...document.querySelectorAll(root + ' .mgd-mcard')].map((c) => {
        const r = c.getBoundingClientRect();
        return {model: c.dataset.model, title: c.querySelector('.mgd-mct').textContent,
                use: c.querySelector('.mgd-mcuse').textContent,
                caps: [...c.querySelectorAll('.mgd-cap')].map((x) => x.textContent),
                lines: [...c.querySelectorAll('.mgd-mcm')].map((x) => x.textContent),
                cover: c.querySelector('.mgd-mccover').className.includes(' ok'),
                coverColor: getComputedStyle(c.querySelector('.mgd-mccover')).color,
                left: r.left, right: r.right, vw: innerWidth};
    })""", root)


def test_the_video_tab_shows_a_card_per_model_with_its_price_for_this_picture(logged_in_page, monkeypatch):
    """Desktop 1568x724, look pick round 2 topic 4 C: the Video tab's engine slab is a card per
    model -- name and "in use" / "Use this", its tags, the shot modes it takes, the price at each
    length for THIS picture and what the free card does. With no picture every price reads "pick
    a picture" and Generate video is dim; with one, each card fills in from the price check
    (V4.0 Lite covered by the card, emerald), and "Use this" moves the engine."""
    page = logged_in_page(**LOOK_DESKTOP)
    _run_harness_guards(page, monkeypatch)
    asked = []

    def _price(route):
        body = json.loads(route.request.post_data or "{}")
        asked.append(body)
        _q_json(route, _video_price(body))
    page.route("**/api/price", _price)
    _visit(page, "/")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    page.click(".mgx-gen")
    page.wait_for_selector(".mgdock")
    page.click(".mgdock-tab:has-text('Video')")
    if not page.locator(".mgd-mcards").is_visible():
        page.click(".mgdock-expand")
    page.wait_for_selector(".mgd-mcards", state="visible")
    _settle(page)
    cards = _video_cards(page, ".mgdock")
    assert len(cards) == 7, cards        # 3.24: the engines PixAI still offers (VIDEO_PICKER_ENGINES)
    cur = [c for c in cards if c["use"] == "in use"]
    assert [c["title"] for c in cur] == ["V4.0 Lite Preview"], cards
    assert cur[0]["caps"] == ["multi-ref", "audio", "15s", "end-frame", "default"]
    assert cur[0]["lines"][0] == "First Frame · First & Last · Multi-Reference"
    # 3.24 (board 1A): modes, the engine's length range, one price at the slider's length, the card line.
    assert all(c["lines"][2] == "pick a picture" for c in cards), [c["lines"] for c in cards]
    assert asked == [], "nothing is priced without a picture"
    go = ".mgdock-gocol .mgdock-gen"   # the video drawer portals its Go into the column's slot
    # Entering a mode or a field re-prices at once: usePriceProbe.refresh blanks the button's
    # sub line and settles it only after PRICE_DEBOUNCE_MS (250ms); _settle is two frames.
    page.wait_for_function("([s, t]) => { const e = document.querySelector(s + ' .mgspend-s');"
                           " return e && e.textContent === t; }", arg=[go, "pick a picture first"])
    g = _spend_button(page, go)
    assert g["disabled"] and g["sub"] == "pick a picture first", g

    page.evaluate("() => document.querySelector('.gen-drawer.mgd-dock')"
                  ".setRefs([{media_id: '424242', thumb: '/thumbs/424242.jpg'}])")
    try:
        page.wait_for_function("""() => { const c = document.querySelector('.mgd-mcard.cur .mgd-mcprice');
            return c && c.textContent === '≈ 27,500 credits'; }""")
    except _PlaywrightTimeout:
        raise AssertionError("the card in use never priced: %r / asked %r"
                             % (_video_cards(page, ".mgdock")[:2], asked[:3])) from None
    page.wait_for_function("""() => [...document.querySelectorAll('.mgd-mcprice')]
        .every((x) => !x.textContent.includes('…'))""", timeout=15000)
    _settle(page)
    cards = {c["title"]: c for c in _video_cards(page, ".mgdock")}
    lite = cards["V4.0 Lite Preview"]
    assert lite["lines"][1] == "5–15 s" and lite["lines"][3] == "Your free card covers this" \
        and lite["cover"], lite
    assert lite["coverColor"] == _token_color(page, "--emerald")
    flash = cards["Tsubaki Video Flash"]
    assert flash["lines"] == ["First Frame · First & Last · Multi-Reference · no negative, no camera",
                              "5–15 s", "≈ 11,900 credits", "No free card covers this"], flash
    assert "cheap" in flash["caps"]
    assert "V2.7 (High Dynamics)" not in cards, "3.24 offers only the engines PixAI still lists"
    lite30 = cards["V3.0 Lite"]
    assert lite30["lines"][1] == "5 or 10 s" and lite30["lines"][2] == "≈ 9,000 credits", lite30
    for c in cards.values():
        assert c["right"] <= c["vw"] and c["left"] >= 0, c
    assert len({json.dumps(b, sort_keys=True) for b in asked}) == len(asked), "each payload is asked once"
    g = _spend_button(page, go)
    assert not g["disabled"] and g["sub"] == "Free · uses 1 card", g

    page.click(".mgd-mcard[data-model='tbkv1.0'] .mgd-mcuse")
    page.wait_for_function("() => document.querySelector('.mgd-mcard.cur').dataset.model === 'tbkv1.0'")
    page.wait_for_function("(s) => document.querySelector(s + ' .mgspend-s').textContent === '≈ 11,900 credits'", arg=go)
    assert page.locator(".mgd-mcard.cur .mgd-mcuse").inner_text() == "in use"


def test_the_phone_video_mode_shows_the_model_cards_inside_the_screen(logged_in_page, monkeypatch):
    """Phone 390x844: the same cards in the Create tab's Video mode, every card inside the
    screen's width, and Generate video dim with "pick a picture first" until a picture is
    chosen and priced."""
    page = logged_in_page(**PHONE)
    _run_harness_guards(page, monkeypatch)
    page.route("**/api/price", lambda r: _q_json(r, _video_price(json.loads(r.request.post_data or "{}"))))
    _visit(page, "/")
    _settle(page)
    page.click("button:has-text('Create')")
    page.click(".cm-seg3 .cm-segbtn:has-text('Video')")
    page.wait_for_selector(".cm-videohost .mgd-mcards")
    page.locator(".cm-videohost .mgd-mcards").scroll_into_view_if_needed()
    _settle(page)
    cards = _video_cards(page, ".cm-videohost")
    assert len(cards) == 7 and all(c["left"] >= 0 and c["right"] <= c["vw"] for c in cards), cards
    assert all(c["lines"][2] == "pick a picture" for c in cards)
    # Entering Video mode re-prices at once: usePriceProbe.refresh blanks the button to
    # "checking the price…" synchronously and settles on the idle words only after
    # PRICE_DEBOUNCE_MS (250ms); _settle is two frames. Wait for the settled state.
    page.wait_for_function("() => { const s = document.querySelector('.cm-videohost .mgd-go .mgspend-s');"
                           " return s && s.textContent === 'pick a picture first'; }")
    g = _spend_button(page, ".cm-videohost .mgd-go")
    assert g["disabled"] and g["sub"] == "pick a picture first", g
    page.evaluate("() => document.querySelector('.cm-videohost .gen-drawer')"
                  ".setRefs([{media_id: '424242', thumb: '/thumbs/424242.jpg'}])")
    page.wait_for_function("() => document.querySelector('.cm-videohost .mgd-go').dataset.priced === '1'")
    page.locator(".cm-videohost .mgd-go").scroll_into_view_if_needed()
    _settle(page)
    g = _spend_button(page, ".cm-videohost .mgd-go")
    assert not g["disabled"] and g["sub"] == "Free · uses 1 card", g
    _two_lines_inside(g)
    page.locator(".cm-videohost .mgd-mcards").scroll_into_view_if_needed()
# One Tidy place (owner pick 2026-11-19, round 2 option B)
# ---------------------------------------------------------------------------
# Duplicates, stray files and broken files used to live in three places (Health's Duplicate
# Review and Broken files list, the Panel's five-step Dedup chain beside Organize, and
# "Verify library integrity" under Check). They are one Control Panel tab now, one column per
# job, as the look board's topic 5 option B draws them. These drive the real tab: its layout,
# the one duplicates flow with its gates intact, Duplicate Review stacked ON the Panel, and
# every door from Health landing on it.

# One recoverable zero-byte row: enough for Health's tile to turn into a door and for Tidy's
# Broken column and list to have something to show. The shape is broken_list()'s own.
_TIDY_BROKEN_DOC = {
    "verified_at": "2026-11-19T08:00:00", "deep": True,
    "rows": [{"media_id": "100", "problem": "zero-byte", "kind": "zero",
              "path": "harness_0.png", "size": 0, "state": "recoverable",
              "action": "redownload", "archive_only": False, "mark": "", "thumb": False,
              "is_video": False, "created_at": "2025-01-01T00:00:00", "gone_as_of": None}],
    "counts": {"all": 1, "zero": 1, "thumb": 0, "suspect": 0, "missing": 0, "lost": 0},
    "broken": 1, "lost": 0,
    "fix": {"redownload": ["100"], "rebuild": [], "lost": 0, "redownload_bytes": 4096},
    "read_only": False,
    "run": {"running": False},
}

_TIDY_AUDIT_OUT = ("Auditing harness (content hashing: on)...\n\n"
                   "Copies that could be removed:\n  2025-01/harness_dup.png\n\n"
                   "Result: Found 1 duplicate file (1.0 KB you could free). Nothing changed.\n")
_TIDY_PREVIEW_OUT = ("\nDedup plan: 1 redundant files to quarantine to _duplicates/ (1.0 KB)\n"
                     "  2025-01/harness_dup.png\n\n"
                     "Dry run -- nothing changed. Re-run with --apply to perform it.\n\n"
                     "Result: 1 duplicate file would move to _duplicates/ (1.0 KB). Nothing moved yet.\n")


def _fake_cli_jobs(monkeypatch, verify_out="ok\n"):
    """subprocess.Popen stubbed the way the Panel test above stubs it: no maintenance job really
    runs against the module's shared library. Returns the argv list of every start."""
    import io as _io
    import subprocess as _subprocess
    import time as _time
    started = []

    class _FakeProc:
        def __init__(self, argv):
            started.append([str(a) for a in argv])
            if "--audit" in argv:
                text = _TIDY_AUDIT_OUT
            elif "--verify-dupes" in argv:
                text = verify_out
            elif "--dedup" in argv and "--apply" not in argv:
                text = _TIDY_PREVIEW_OUT
            else:
                text = "ok\n"
            self.stdout = _io.StringIO(text)

        def wait(self):
            _time.sleep(0.3)
            return 0
    monkeypatch.setattr(_subprocess, "Popen", lambda argv, *a, **k: _FakeProc(argv))
    return started


def _open_tidy(page):
    _open_panel(page)
    page.wait_for_function(
        "() => /The library/.test(document.querySelector('[aria-label=\"Control Panel\"]')?.innerText || '')",
        timeout=20_000)
    page.click('.mgcp-tabs button:has-text("Tidy")')
    page.wait_for_selector(".mgcp-tidycols")
    _settle(page)


def _chip_state(page, text):
    return page.evaluate("""(t) => {
      const b = [...document.querySelectorAll('.mgcp-tidy button.mgcp-chip')]
        .find((x) => x.textContent.trim().replace(/\\s+/g, ' ').startsWith(t));
      return b ? (b.disabled ? 'disabled' : 'enabled') : 'absent';
    }""", text)


def test_the_tidy_tab_lays_out_its_three_columns_and_maintenance_points_to_it(logged_in_page):
    """The board's option B: a Tidy tab between Maintenance and ✦ Branding, three columns side
    by side, top-aligned -- Duplicates, Stray files, Broken. Maintenance keeps no Organize row
    and no Dedup chain, only a line pointing at Tidy."""
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _settle(page)
    _open_tidy(page)

    tabs = page.locator(".mgcp-tabs button").all_inner_texts()
    assert [t.strip() for t in tabs][:2] == ["Maintenance", "Tidy"], tabs

    read_cols = """() => [...document.querySelectorAll('.mgcp-tidycol')].map((c) => {
      const r = c.getBoundingClientRect();
      return {label: c.querySelector('.mgcp-mkick').textContent, top: Math.round(r.top),
              left: Math.round(r.left), width: Math.round(r.width)};
    })"""
    cols = page.evaluate(read_cols)
    assert [c["label"] for c in cols] == ["Duplicates", "Stray files", "Broken"], cols
    assert len({c["top"] for c in cols}) == 1, "the three columns are one top-aligned row: %r" % cols
    assert cols[0]["left"] < cols[1]["left"] < cols[2]["left"], cols
    assert all(c["width"] > 150 for c in cols), cols
    # Proves itself: with the grid gone the columns stack, and the three tops differ.
    page.add_style_tag(content=".mgcp-tidycols { display: block !important; }")
    _settle(page)
    assert len({c["top"] for c in page.evaluate(read_cols)}) == 3
    page.evaluate("() => document.head.lastElementChild.remove()")

    for text in ("Find", "Review", "Preview", "Undo", "Check"):
        assert _chip_state(page, text) != "absent", text

    page.click('.mgcp-tabs button:has-text("Maintenance")')
    page.wait_for_selector("button.mgcp-tidylink")
    maint = page.inner_text(".mgcp-grid")
    assert "Organize into month folders" not in maint and "Quarantine" not in maint, maint
    assert "Verify library integrity" not in maint and "Verify _duplicates/" not in maint, maint
    page.click("button.mgcp-tidylink")
    page.wait_for_selector(".mgcp-tidycols")


def test_tidy_runs_one_duplicates_flow_and_keeps_every_gate(logged_in_page, monkeypatch):
    """Find is Audit then Preview (two read-only jobs, the second only after the first finished
    clean). Until it has run, Move all / Check / Delete stay greyed; after it, Move all opens but
    still arms first and starts nothing on the first click, and Check and Delete stay greyed --
    the chain's own order. The result box leads with Preview's sentence and folds its files."""
    started = _fake_cli_jobs(monkeypatch)
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _settle(page)
    _open_tidy(page)

    assert _chip_state(page, "Move all to _duplicates/") == "disabled"
    assert _chip_state(page, "Check _duplicates/") == "enabled"
    assert _chip_state(page, "Delete library copies outright") == "disabled"

    page.click('.mgcp-tidy button.mgcp-chip:has-text("Find")')
    page.wait_for_function(
        "() => /would move to _duplicates\\//.test("
        "document.querySelector('.mgcp-tidy .mgcp-runresult')?.innerText || '')",
        timeout=20_000)
    finds = [a for a in started if "--audit" in a or "--dedup" in a]
    assert len(finds) == 2, started
    assert "--audit" in finds[0] and "--dedup" in finds[1] and "--apply" not in finds[1], finds
    box = page.inner_text(".mgcp-tidy .mgcp-runresult")
    assert "1 duplicate file would move to _duplicates/ (1.0 KB). Nothing moved yet." in box, box
    page.click(".mgcp-tidy .mgcp-runfold")
    page.wait_for_selector(".mgcp-tidy .mgcp-runfiles")
    assert "2025-01/harness_dup.png" in page.inner_text(".mgcp-tidy .mgcp-runfiles")

    assert _chip_state(page, "Move all to _duplicates/") == "enabled"
    assert _chip_state(page, "Check _duplicates/") == "enabled"
    assert _chip_state(page, "Delete library copies outright") == "disabled"
    n = len(started)
    page.click('.mgcp-tidy button.mgcp-chip:has-text("Move all to _duplicates/")')
    page.wait_for_selector('.mgcp-tidy button.mgcp-chip:has-text("Confirm — Move all to _duplicates/")')
    assert len(started) == n, "the first click on a step that moves files must only arm it"


_TIDY_VERIFY_SAFE = ("Verifying quarantine ...\n\nQuarantined files checked : 2\n"
                     "Result: All 2 files in _duplicates/ (1.0 KB) have a copy kept in the library. Safe to delete.\n")
_TIDY_VERIFY_UNSAFE = ("Verifying quarantine ...\n\nResult: Not safe to delete yet: 1 of 2 files in "
                       "_duplicates/ need a look. Review the flagged items above.\n")


@pytest.mark.parametrize("safe", [True, False])
def test_tidy_empty_duplicates_opens_only_after_an_all_clear_check(logged_in_page, monkeypatch, safe):
    """Empty _duplicates/ is greyed until a Check _duplicates/ finishes saying every file is safe.
    Then its first click only arms it, naming the count and the size; the second starts the job
    with --empty-duplicates --apply; and the job's start closes it again. A Check that found a
    problem leaves it greyed (the mutation half: the same flow, one sentence different)."""
    started = _fake_cli_jobs(monkeypatch, _TIDY_VERIFY_SAFE if safe else _TIDY_VERIFY_UNSAFE)
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _settle(page)
    _open_tidy(page)
    assert _chip_state(page, "Empty _duplicates/") == "disabled"

    page.click('.mgcp-tidy button.mgcp-chip:has-text("Check _duplicates/")')
    page.wait_for_function(
        "() => /_duplicates\\//.test(document.querySelector('.mgcp-tidy .mgcp-runresult')?.innerText || '')",
        timeout=20_000)
    assert any("--verify-dupes" in a for a in started), started
    if not safe:
        assert _chip_state(page, "Empty _duplicates/") == "disabled"
        assert _chip_state(page, "Delete library copies outright") == "disabled", (
            "a Check run out of order must not unlock the chain's later step")
        return
    assert _chip_state(page, "Empty _duplicates/") == "enabled"
    assert _chip_state(page, "Delete library copies outright") == "disabled", (
        "a Check run out of order must not unlock the chain's later step")
    n = len(started)
    page.click('.mgcp-tidy button.mgcp-chip:has-text("Empty _duplicates/")')
    armed = '.mgcp-tidy button.mgcp-chip:has-text("Confirm — send 2 files (1.0 KB) to the Recycle Bin")'
    page.wait_for_selector(armed)
    assert len(started) == n, "the first click must only arm it"
    page.click(armed)
    # the stand-in job prints "ok" and no Result line, so its box reads "✓ Finished"
    page.wait_for_selector('.mgcp-tidy .mgcp-runresult:has-text("Finished")', timeout=20_000)
    empties = [a for a in started if "--empty-duplicates" in a]
    assert len(empties) == 1 and "--apply" in empties[0], started
    assert _chip_state(page, "Empty _duplicates/") == "disabled", "a job ran since the Check"


def test_tidy_review_opens_duplicate_review_on_top_of_the_panel(logged_in_page):
    """Review is the one Duplicate Review, stacked ON the Panel (the .mgv-over rung): the slab's
    own centre is the topmost element, its back link says Tidy, and Escape closes it first while
    the Panel stays."""
    page = logged_in_page(**DESKTOP)
    _visit(page, "/")
    _settle(page)
    _open_tidy(page)
    page.click('.mgcp-tidy button.mgcp-chip:has-text("Review")')
    page.wait_for_selector('[aria-label="Duplicate Review"]')
    _settle(page)
    assert "← Tidy" in page.inner_text('[aria-label="Duplicate Review"] .mgdr-back')
    top = page.evaluate("""() => {
      const s = document.querySelector('[aria-label="Duplicate Review"]');
      const r = s.getBoundingClientRect();
      const hit = document.elementFromPoint(r.left + r.width / 2, r.top + 30);
      return !!(hit && s.contains(hit));
    }""")
    assert top, "Duplicate Review painted under the Control Panel"
    page.keyboard.press("Escape")
    page.wait_for_selector('[aria-label="Duplicate Review"]', state="detached")
    assert page.locator('[aria-label="Control Panel"]').count() == 1, "Escape closed the Panel too"
    assert page.locator(".mgcp-tidycols").count() == 1


def test_health_tiles_open_tidy_and_the_broken_files_list_lives_there(logged_in_page):
    """Health keeps its numbers. Its Duplicates tile opens the Panel on Tidy; a problem tile with
    rows on the Broken files list opens Tidy's list at its chip. Health draws no second copy of
    the list. Tidy's Fix all opens the list's one confirm, and Escape closes that confirm only."""
    page = logged_in_page(**DESKTOP)
    page.route("**/api/integrity/broken", lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps(_TIDY_BROKEN_DOC)))
    _visit(page, "/")
    _settle(page)
    _dismiss_any_achievement_toast(page)

    page.click('nav[aria-label="Destinations"] button:has-text("Health")')
    page.wait_for_selector('[aria-label="Collection Health"] .mgh-stats')
    assert page.locator('[aria-label="Collection Health"] .mgbf').count() == 0, (
        "Health still draws the Broken files list")
    page.click('.mgh-stat:has(.mgh-stat-label:text-is("Duplicates")) button')
    page.wait_for_selector(".mgcp-tidycols")
    assert page.locator('[aria-label="Collection Health"]').count() == 0

    page.keyboard.press("Escape")
    page.wait_for_selector('[aria-label="Control Panel"]', state="detached")
    page.click('nav[aria-label="Destinations"] button:has-text("Health")')
    flag = '.mgh-stat:has(.mgh-stat-label:text-is("Zero-byte files")) button.flag'
    page.wait_for_selector(flag)
    page.click(flag)
    page.wait_for_selector(".mgcp-tidy .mgbf")
    page.wait_for_selector('.mgcp-tidy .mgbf-chip[aria-selected="true"]:has-text("Zero-byte")')
    broken = page.locator('.mgcp-tidycol[aria-label="Broken files"]').inner_text()
    assert "1 recoverable" in broken, broken

    page.click('.mgcp-tidycol[aria-label="Broken files"] button.mgcp-chip:has-text("Fix all")')
    page.wait_for_selector(".mgbf-confirm")
    page.keyboard.press("Escape")
    page.wait_for_selector(".mgbf-confirm", state="detached")
    assert page.locator('[aria-label="Control Panel"]').count() == 1, (
        "Escape on the Fix all confirm closed the Panel under it")
# ---------------------------------------------------------------------------------------------
# THE PHONE LAYOUT, LOOK PICK B (owner, 2026-11-19: "The phone layout is utter shit and I hate it.
# Fix it"). Pixel source: moonglade-internal design/board/LOOK_BOARD_2026-11-19_round2.html, topic
# 3, option B -- today's header made smaller, each tab split into sections, the Menu a grid of cards.
# Four guards, one per screen the board draws, each measured at 390x844 as a person drives it.
# MG_PHONE_SHOTS=<folder> also saves each screen there as a PNG for a by-eye comparison with the
# board (nothing is saved without it).

def _pb_shot(page, name):
    folder = os.environ.get("MG_PHONE_SHOTS")
    if folder:
        os.makedirs(folder, exist_ok=True)
        page.screenshot(path=os.path.join(folder, name + ".png"))


_PB_GEO_JS = """(sel) => { const el = document.querySelector(sel); if (!el) return null;
    const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return {t: r.top, b: r.bottom, l: r.left, r: r.right, h: r.height, w: r.width,
            shown: cs.display !== 'none' && cs.visibility !== 'hidden' && r.height > 0}; }"""


def _pb_geo(page, sel):
    return page.evaluate(_PB_GEO_JS, sel)


def _pb_phone(server, render_browser, monkeypatch):
    monkeypatch.setattr(core, "_config_path", lambda: server.config_path)
    ctx = render_browser.new_context(
        viewport={"width": PHONE["width"], "height": PHONE["height"]},
        device_scale_factor=1, base_url=server.base_url)
    ctx.set_default_timeout(10_000)
    page = ctx.new_page()
    _rf_routes(page, account=_rf_account(social=True))
    _login(page)
    _visit(page, "/")
    page.wait_for_selector(".glm-grid .glm-tile")
    _dismiss_any_achievement_toast(page)
    # the account has a claim waiting (the board draws its pill), so the claim card opens itself
    # once; "Not now" puts it away and leaves the pill
    try:
        page.click(".mgclaim-x", timeout=3000)
        page.wait_for_selector(".mgclaim-card", state="detached")
    except _PlaywrightTimeout:
        pass
    _settle(page)
    return ctx, page


def test_the_phone_header_is_two_short_rows_with_three_buttons_and_slides_away_on_the_gallery(
        paged_library_server, render_browser, monkeypatch):
    """Look pick B, the Gallery. The header keeps the mark, the title, the counts, the claim and the
    credits on two short rows with three round buttons (Folio, Loom, Menu); scrolled down, it slides
    away and the search bar and the media chips stay at the top of the list; a pull back up brings
    it back. Create and Control wear the one-row header: mark, name, credits, no round buttons."""
    ctx, page = _pb_phone(paged_library_server, render_browser, monkeypatch)
    try:
        page.wait_for_selector(".glm-hero-claim")
        _settle(page)
        _pb_shot(page, "phone_gallery_home")
        hero = _pb_geo(page, ".glm-hero")
        assert hero["t"] == 0 and hero["h"] < 110, ("today's header, made smaller", hero)
        assert page.evaluate("() => [...document.querySelectorAll('.glm-hero .glm-iconbtn')]"
                             ".map((b) => b.title)") == [
            "Folio of Honors", "The Loom — video storyboard", "More"], "three round buttons"
        rows = page.evaluate("""() => [...document.querySelectorAll('.glm-hero > .glm-hero-row')].map((r) => ({
            t: Math.round(r.getBoundingClientRect().top), text: r.innerText}))""")
        assert len(rows) == 2 and rows[0]["t"] < rows[1]["t"], rows
        assert "Moonglade Athenaeum" in rows[0]["text"], rows
        assert " img" in rows[1]["text"] and "claim" in rows[1]["text"] and "46,200" in rows[1]["text"], rows
        mark = _pb_geo(page, ".glm-hero-mark")
        assert round(mark["w"]) == 40 and round(mark["h"]) == 40, mark

        # scrolled down: the header has slid off, the search bar and the chips are at the top
        page.evaluate("() => { document.querySelector('.glm-body').scrollTop = 600; }")
        _settle(page)
        page.wait_for_selector(".glm-hero.away")
        _settle(page)
        hero, body = _pb_geo(page, ".glm-hero"), _pb_geo(page, ".glm-body")
        bars, pills = _pb_geo(page, ".glm-bars"), _pb_geo(page, ".glm-bar2")
        assert hero["b"] <= 0.5 and body["t"] <= 0.5, ("the header slid away", hero, body)
        assert abs(bars["t"] - body["t"]) < 1 and pills["t"] >= body["t"] and pills["b"] < 140, (
            "the search bar and the media chips stay", bars, pills)
        assert _body_top(page) >= 500, "the slide did not move the reader back up"
        _pb_shot(page, "phone_gallery_scrolled")
        # a pull back up brings it back
        page.evaluate("() => { const b = document.querySelector('.glm-body'); b.scrollTop = b.scrollTop - 80; }")
        page.wait_for_selector(".glm-hero:not(.away)")
        _settle(page)
        assert _pb_geo(page, ".glm-hero")["t"] == 0

        # Create and Control: the one-row header
        for tab, ready in (("Create", ".cm-secchips"), ("Control", ".ctm-sections")):
            page.click(".glm-navitem:has-text('%s')" % tab)
            page.wait_for_selector(ready)
            _settle(page)
            hero = _pb_geo(page, ".glm-hero.glm-hero-compact")
            assert hero and hero["h"] < 56, (tab, hero)
            assert page.locator(".glm-hero .glm-iconbtn").count() == 0, tab
            assert page.locator(".glm-hero .glm-hero-credits").inner_text().strip() == "✦ 46,200", tab
            assert round(_pb_geo(page, ".glm-hero-mark")["w"]) == 28, tab
        # back on the Gallery, scrolled where it was left, the header comes back slid away
        page.click(".glm-navitem:has-text('Gallery')")
        page.wait_for_selector(".glm-hero.glm-hero-full")
        _settle(page)
        assert _body_top(page) > 400 and page.locator(".glm-hero.away").count() == 1
    finally:
        ctx.close()


def test_the_phone_create_tab_is_five_sections_with_the_price_and_generate_on_the_first_screen(
        paged_library_server, render_browser, monkeypatch):
    """Look pick B, Create. Under Image | Edit | Video a row of section chips (Prompt, Model, Frame,
    Recipes, More) shows one section at a time; the Prompt section is the prompt, its tools and one
    line about the rest; the price and Generate are one bar above the tab bar on every section, on
    the first screen; the section survives a trip to another tab."""
    ctx, page = _pb_phone(paged_library_server, render_browser, monkeypatch)
    try:
        page.click(".glm-navitem:has-text('Create')")
        page.wait_for_selector(".cm-secchips")
        _settle(page)
        _pb_shot(page, "phone_create")
        assert page.locator(".cm-secchip").all_inner_texts() == ["Prompt", "Model", "Frame", "Recipes", "More"]
        assert page.locator(".cm-secchip.on").inner_text() == "Prompt"
        nav = _pb_geo(page, ".glm-nav")
        ta = _pb_geo(page, "textarea.cm-ta")
        assert ta["shown"] and ta["h"] >= 140, ("the prompt box is the Prompt section", ta)
        assert not _pb_geo(page, ".cm-modelrow")["shown"], "the model row waits in Model"
        summary = page.locator(".cm-secsummary").inner_text()
        assert summary.startswith("Model · ") and "×" in summary, summary

        def spend_on_screen(where):
            bar, btn = _pb_geo(page, ".cm-spend"), _pb_geo(page, ".cm-spend .cm-generate")
            assert bar["shown"] and bar["b"] <= nav["t"] + 0.5 and bar["t"] > 300, (where, bar, nav)
            assert btn["r"] <= PHONE["width"] and btn["h"] >= 36, (where, btn)
            assert page.locator(".cm-spend .cost-badge").count() == 1, where
        spend_on_screen("Prompt")

        for name, sel in (("Model", ".cm-modelrow"), ("Frame", ".cm-sizeline"), ("Recipes", ".cm-section[data-section=recipes]"),
                          ("More", ".cm-advrow")):
            page.click(".cm-secchip:has-text('%s')" % name)
            _settle(page)
            assert _pb_geo(page, sel)["shown"], name
            assert not _pb_geo(page, "textarea.cm-ta")["shown"], name
            spend_on_screen(name)
            if name == "Model":
                _pb_shot(page, "phone_create_model")

        # the section is held across a tab switch
        page.click(".cm-secchip:has-text('Model')")
        page.click(".glm-navitem:has-text('Gallery')")
        page.wait_for_selector(".glm-grid .glm-tile")
        page.click(".glm-navitem:has-text('Create')")
        page.wait_for_selector(".cm-secchips")
        assert page.locator(".cm-secchip.on").inner_text() == "Model"
        # Edit carries its price and its button in the same bar. The corner toasts (#mg-toasts, top
        # 64 px, right) sit over the top of a sectioned tab now that its header is one short row;
        # this run raises some (the update receipt among them, which stays until dismissed), so
        # each is put away with its own ×, as a thumb would, before the tap.
        _dismiss_any_achievement_toast(page)
        _dismiss_corner_toasts(page)
        page.click(".cm-tab .cm-segbtn:has-text('Edit')")
        _settle(page)
        # The two-line spend button (look pick round 2, topic 1 B): the action, then the price line.
        assert page.locator(".cm-spend .cm-generate .mgspend-a").inner_text().strip() == "✦ Edit"
        assert page.locator(".cm-secchips").count() == 0
    finally:
        ctx.close()


def test_the_phone_control_tab_is_jobs_health_and_this_phone_with_sync_now_on_the_first_screen(
        paged_library_server, render_browser, monkeypatch):
    """Look pick B, Control. Jobs | Health | This phone; Jobs opens first with Sync now and Tidy
    side by side on the first screen, the last run under them and the job console as a list;
    Health holds the counts and Collection Health; This phone holds Library paging, Data saver and
    About, in that order. Tidy opens the duplicates and the Back gesture closes it."""
    ctx, page = _pb_phone(paged_library_server, render_browser, monkeypatch)
    try:
        page.click(".glm-navitem:has-text('Control')")
        page.wait_for_selector(".ctm-sections")
        _settle(page)
        _pb_shot(page, "phone_control")
        assert page.locator(".ctm-sections .cm-segbtn").all_inner_texts() == ["Jobs", "Health", "This phone"]
        assert page.locator(".ctm-sections .cm-segbtn.on").inner_text() == "Jobs"
        nav = _pb_geo(page, ".glm-nav")
        sync, tidy = _pb_geo(page, ".ctm-syncnow"), _pb_geo(page, ".ctm-tidy")
        assert sync["b"] <= nav["t"] and sync["t"] < 220, ("Sync now on the first screen", sync)
        assert abs(sync["t"] - tidy["t"]) < 12 and tidy["l"] > sync["r"], ("Tidy beside it", sync, tidy)
        assert page.locator(".ctm-syncnow").inner_text().strip() == "↻ Sync now"
        assert page.locator(".ctm-lastrun").count() == 1
        assert page.locator(".mgcp-sidehead:has-text('The job console')").count() == 1
        # Sync is ONE row in the job console, read the way the scheduler decides who runs it
        # (lib/livingRow.js autoSync, the desktop Panel's own one-truth fix); the standing order's
        # own row is the Ledger's, as on the desktop
        page.wait_for_selector(".ctm-jobrow")
        names = page.locator(".ctm-joblist .ctm-jobrow .ctm-jobname").all_inner_texts()
        assert len([n for n in names if "Sync" in n and "i2v" not in n]) == 1, names
        assert page.locator(".ctm-joblist .ctm-jobrow[data-action=sync]").count() == 1, names
        assert page.locator(".ctm-joblist:has-text('workers')").count() == 0, "the standing order is the Ledger's"
        page.click(".ctm-jobseg .cm-segbtn:has-text('Ledger')")
        page.wait_for_selector(".ctm-ledger .ctm-standing:has-text('Standing order')")
        page.click(".ctm-jobseg .cm-segbtn:has-text('Pipelines')")
        assert page.locator(".ctm-paging").count() == 0 and page.locator(".ctm-statgrid").count() == 0

        page.click(".ctm-tidy")
        page.wait_for_selector(".glm-screen[aria-label='Duplicates']")
        page.go_back()
        page.wait_for_selector(".glm-screen", state="detached")
        assert page.locator(".ctm-sections").count() == 1, "Back closed Tidy and stayed in the app"

        page.click(".ctm-sections .cm-segbtn:has-text('Health')")
        page.wait_for_selector(".ctm-health .mgh-rows")
        _settle(page)
        _pb_shot(page, "phone_control_health")
        assert page.locator(".mgcp-sidehead:has-text('At a glance')").count() == 1
        assert page.locator(".ctm-syncnow").count() == 0

        page.click(".ctm-sections .cm-segbtn:has-text('This phone')")
        page.wait_for_selector(".ctm-paging")
        _settle(page)
        _pb_shot(page, "phone_control_this_phone")
        order = page.evaluate("""() => { const secs = [...document.querySelectorAll('.cm-pad > .ctm-sec')];
            const at = (sel) => secs.findIndex((s) => s.querySelector(sel));
            return {paging: at('.ctm-paging'), saver: at('.ctm-saver'), about: at('.mghelp-aboutrow')}; }""")
        assert 0 <= order["paging"] and order["saver"] == order["paging"] + 1 and order["about"] == order["saver"] + 1, order
        assert _pb_geo(page, ".ctm-paging")["b"] <= nav["t"], "paging on the first screen"
    finally:
        ctx.close()


def test_the_phone_menu_is_a_grid_of_cards_in_the_boards_order(logged_in_page):
    """Look pick B, the Menu: a grid of cards two to a row, each a name and one line, in the board's
    order, with Activity (the old header's round button) and the guide among them; Health is not a
    card (it is Control's Health section); Log Out is the plain row under the grid. Activity opens
    its sheet. The Gift box card draws the pack's rewards/gift.png at 18 px, as its row did; the
    harness's branding root holds no pack, so the pack's file (MOONGLADE_PACK_ART) or a stand-in
    PNG answers that address here."""
    from io import BytesIO

    from PIL import Image
    page = logged_in_page(width=390, height=844, is_mobile=True, has_touch=True)
    _rf_routes(page)
    pack = os.environ.get("MOONGLADE_PACK_ART", "").strip()
    pngs = {}
    for name in ("gift", "claim"):
        path = os.path.join(pack, "rewards", name + ".png") if pack else ""
        if path and os.path.isfile(path):
            with open(path, "rb") as fh:
                pngs[name] = fh.read()
        else:
            buf = BytesIO()
            Image.new("RGBA", (64, 64), (230, 170, 80, 255)).save(buf, "PNG")
            pngs[name] = buf.getvalue()
    asked = []

    def _answer(name):
        def handler(route):
            asked.append(name)
            route.fulfill(status=200, content_type="image/png", body=pngs[name])
        return handler
    for name in ("gift", "claim"):
        page.route("**/branding/rewards/%s.png" % name, _answer(name))
    _visit(page, "/")
    page.wait_for_selector(".glm-grid .glm-tile")
    page.wait_for_selector(".glm-iconbtn[title=More] .ib-menubadge")
    _dismiss_any_achievement_toast(page)
    _settle(page)
    page.click(".glm-iconbtn[title=More]")
    page.wait_for_selector(".glm-menu-grid .glm-menu-card")
    page.wait_for_function("() => performance.getEntriesByType('resource').some((e) => e.name.includes('/branding/rewards/gift.png'))")
    page.wait_for_selector(".glm-menu-item .ib-inboxic.small[style*='background-image']")
    _settle(page)
    gift = page.evaluate("""() => { const c = [...document.querySelectorAll('.glm-menu-card')].find((b) =>
        b.querySelector('.glm-menu-card-h').textContent.trim().endsWith('Gift box'));
        const ic = c.querySelector('.ib-giftic.small'); const r = ic.getBoundingClientRect();
        return {w: Math.round(r.width), h: Math.round(r.height), bg: getComputedStyle(ic).backgroundImage}; }""")
    assert gift["w"] == 18 and gift["h"] == 18 and "/branding/rewards/gift.png" in gift["bg"], gift
    assert "gift" in asked, "the card asked the branding route for the Gift box picture"
    _pb_shot(page, "phone_menu")
    cards = page.evaluate("""() => [...document.querySelectorAll('.glm-menu-grid > .glm-menu-card')].map((c) => {
        const r = c.getBoundingClientRect();
        return {h: c.querySelector('.glm-menu-card-h').innerText.trim(), s: c.querySelector('.glm-menu-card-s').innerText.trim(),
                l: Math.round(r.left), t: Math.round(r.top), w: Math.round(r.width)}; })""")
    assert [c["h"] for c in cards] == [
        "My Art", "Collections", "Publish", "Contests", "Train a LoRA", "Inbox", "Gift box",
        "Import", "Activity", "Guide"], cards
    assert all(c["s"] for c in cards), ("every card has its line", cards)
    assert len({c["l"] for c in cards}) == 2 and cards[0]["t"] == cards[1]["t"], ("two to a row", cards)
    assert all(c["l"] >= 0 and c["l"] + c["w"] <= PHONE["width"] for c in cards), cards
    assert next(c for c in cards if c["h"] == "Inbox")["s"] == "5 new ›"
    assert page.locator(".glm-menu-item:has-text('Health')").count() == 0
    logout = _pb_geo(page, ".glm-menu-logout")
    assert logout["t"] > max(c["t"] for c in cards), "Log Out under the grid"

    page.click(".glm-menu-card:has-text('Activity')")
    page.wait_for_selector(".glm-sheet .at-empty, .glm-sheet .glm-activity-list")


_PB_TOAST_JS = """() => {
  const toasts = [...document.querySelectorAll('#mg-toasts .mg-toast')];
  const half = innerHeight / 2;
  const chrome = [...document.querySelectorAll('.glm-stage [data-phone-top]')].map((el) => el.getBoundingClientRect())
    .filter((r) => r.height > 0 && r.bottom > 0 && r.top < half);
  const floor = Math.max(0, ...chrome.map((r) => r.bottom));
  // every control in the top chrome is still the topmost thing at its own centre
  const covered = [...document.querySelectorAll('.glm-stage [data-phone-top] button, .glm-stage [data-phone-top] input')]
    .filter((b) => { const r = b.getBoundingClientRect(); return r.width > 0 && r.bottom > 0 && r.top < half && r.left < innerWidth && r.right > 0; })
    .filter((b) => { const r = b.getBoundingClientRect(); const x = Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2));
      const at = document.elementFromPoint(x, r.top + r.height / 2); return !(at && (at === b || b.contains(at))); })
    .map((b) => (b.textContent || b.title || b.placeholder || b.className).trim().slice(0, 30));
  return {floor, tops: toasts.map((t) => t.getBoundingClientRect().top), n: toasts.length, covered};
}"""


def test_the_phone_toasts_sit_under_the_top_chrome_and_cover_none_of_its_controls(
        paged_library_server, render_browser, monkeypatch):
    """The corner toasts on the phone (2026-11-19, with look pick B). The stack used to sit at a fixed
    64 px, made for the desktop's banner; under the phone's new short header that line ran through
    Create's Image · Edit · Video and section chips and Control's sections, and a sticky toast held
    them covered. On every tab -- and on the Gallery with its header slid away -- a sticky toast now
    sits under the lowest top control on screen, and every one of those controls is still the thing
    a tap lands on. The desktop keeps its 64 px (the variable is the phone shell's alone)."""
    ctx, page = _pb_phone(paged_library_server, render_browser, monkeypatch)
    try:
        page.evaluate("() => window.Toast.show({title: 'Harness note', msg: 'stays until dismissed', sticky: true})")
        page.wait_for_selector("#mg-toasts .mg-toast")
        for tab, ready in (("Gallery", ".glm-bars"), ("Create", ".cm-secchips"), ("Control", ".ctm-sections")):
            page.click(".glm-navitem:has-text('%s')" % tab)
            page.wait_for_selector(ready)
            if tab == "Control":
                # the console as it is once read, with Sync now and Tidy (top controls too) above it
                page.wait_for_selector(".ctm-jobrow")
                assert page.locator(".ctm-syncrow[data-phone-top]").count() == 1
            _settle(page)
            t = page.evaluate(_PB_TOAST_JS)
            assert t["n"] >= 1 and t["floor"] > 60, (tab, t)
            assert all(top >= t["floor"] for top in t["tops"]), (tab, "a toast sits on the top chrome", t)
            assert t["covered"] == [], (tab, "a top control is under a toast", t)
            if tab == "Create":
                _pb_shot(page, "phone_create_toast")
            if tab == "Control":
                _pb_shot(page, "phone_control_toast")
        # the Gallery, scrolled: the header has gone, the toast follows the sticky search and chips up
        page.click(".glm-navitem:has-text('Gallery')")
        page.wait_for_selector(".glm-bars")
        page.evaluate("() => { document.querySelector('.glm-body').scrollTop = 600; }")
        page.wait_for_selector(".glm-hero.away")
        _settle(page)
        page.wait_for_function("""() => { const t = document.querySelector('#mg-toasts .mg-toast');
            const b = document.querySelector('.glm-bars').getBoundingClientRect();
            return t && Math.abs(t.getBoundingClientRect().top - (b.bottom + 8)) < 2; }""")
        t = page.evaluate(_PB_TOAST_JS)
        assert t["covered"] == [] and all(top >= t["floor"] for top in t["tops"]), t
    finally:
        ctx.close()


def test_hovering_the_loom_button_shows_its_tip_at_once(logged_in_page):
    """The Loom's one-line explanation is an instant tip (`data-tip`), not a native `title=`:
    a title waits on a mouse and never shows on a phone. Hovering must show the SAME text
    within a fraction of a second (the tip's own .18s fade, not a browser delay), and it must
    sit under the button without running off the screen."""
    page = logged_in_page(**DESKTOP)
    page.goto("/", wait_until="domcontentloaded")
    _settle(page)
    btn = page.locator("a.mgx-metal-loom").first
    want = ("The Loom — plan a video as a storyboard, shot by shot, and render the "
            "clips into one reel")
    assert btn.get_attribute("data-tip") == want
    assert btn.get_attribute("title") is None
    probe = ("() => { const el = document.querySelector('a.mgx-metal-loom'); "
             "const s = getComputedStyle(el, '::after'); "
             "return {text: s.content, opacity: parseFloat(s.opacity)}; }")
    assert page.evaluate(probe)["opacity"] == 0
    btn.hover()
    page.wait_for_function("() => parseFloat(getComputedStyle("
                           "document.querySelector('a.mgx-metal-loom'), '::after').opacity) > 0.95",
                           timeout=700)
    got = page.evaluate(probe)
    assert want in got["text"], got
