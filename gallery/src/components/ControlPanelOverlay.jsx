import React, { useEffect, useRef, useState } from "react";
import "../styles/overlays.css";
import "../styles/control-panel.css";
import useControlPanel from "../hooks/useControlPanel.js";
import { apiGet, apiPost, apiUpload } from "../api.js";
import GalleryPicker from "./GalleryPicker.jsx";
import RolesSection from "./BrandRoles.jsx";
import RolesPhone from "./BrandRolesPhone.jsx";
import MarkAnimated from "./MarkAnimated.jsx";
import useScrollLock from "../hooks/useScrollLock.js";
import useIsMobile from "../hooks/useIsMobile.js";
import AccountSubOverlay from "./AccountSubOverlay.jsx";
import BonjourCard from "./BonjourCard.jsx";
import { isBlurOff, setBlurOff, applyBlurClass } from "../lib/blurPref.js";
import { autoSync, lastRanAt } from "../lib/livingRow.js";
import { PAIRINGS, DEFAULT_PAIRING_ID, pairingById, readPairing, setPairing } from "../lib/fonts.js";
import JobResultBox from "./JobResultBox.jsx";
import { ActionChip, JobRunning } from "./JobConsole.jsx";
import TidyTab from "./TidyTab.jsx";
import DuplicateReviewOverlay from "./DuplicateReviewOverlay.jsx";
import Icon from "../icons/Icons.jsx";
import UpdatePhases, { UpdateRefusal, UPDATE_WHAT } from "./UpdatePhases.jsx";
import { takeOpenIntent, subscribeOpenIntent } from "../notify/bannerStore.js";
import { panelTabLabel } from "../lib/panelTabs.js";
import useBrandingBeat from "../hooks/useBrandingBeat.js";
import HelpButton from "../help/HelpButton.jsx";
import GuideHost from "../help/GuideHost.jsx";
import { openAbout } from "../help/helpStore.js";
import { isBrokenFilesModalUp } from "../lib/brokenFilesNav.js";
import { versionFromStamp } from "../notify/updateStore.js";
import { trashOnlyCopyNote } from "../lib/onlyCopy.js";
import { mirrorBookmarklet } from "../lib/mirrorBookmarklet.js";

/* A status line that is an error carries a flag, not a glyph: errLine(text) makes one, and
   <MsgLine> draws the warning icon where it renders. Plain strings stay plain lines. */
const errLine = (text) => ({ err: true, text: String(text) });
const lineIsErr = (m) => !!(m && typeof m === "object" && m.err);
function MsgLine({ m }) {
  return lineIsErr(m) ? <><Icon name="warning" /> {m.text}</> : <>{m}</>;
}

/* Control Panel -- design spec: Control Panel.dc.html. Ported as a MODAL, per the owner's
   live 2026-08-02 correction ("Control panel is now ALSO modal. no separate pages anymore")
   -- the DC file itself still says "the Panel is a page in the suite, not a floating
   window," which that correction supersedes. Content below is the DC's real spec (tabs,
   tiles, Users/Trash sub-overlays, power modal); only the container changed.

   Every action here is real, proven backend classic's own /panel page has driven for a
   long time -- confirmed by reading the actual route code before writing this component,
   not assumed: GET /api/panel/summary (new -- a JSON twin of /panel's own aggregation,
   nothing computed that route didn't already compute), POST /api/panel/run + polling
   /api/panel/status (the ~20 whitelisted PANEL_ACTIONS -- the same mechanism
   SetupWizard.jsx's sync phase already uses), /api/trash/*, /api/users/*, /api/branding(
   /shortcut), /api/achievements + /api/skin, /api/server/stop|restart, /api/import-task.

   TWO disclosed departures from the DC:
   - The job console's "ledger" (run history) and "checks" last-run timestamps are the
     DC's own in-memory demo state (`this.state.ledger`/`checks`) -- nothing in this app
     persists per-action run history. Dropped rather than fabricated; the idle console
     shows the real action list with no invented "last run" column.
   - The power modal's RESTART_STAGES (5 fake timed stages, "Draining running jobs...") are
     replaced with classic's own REAL mechanism (_watchServer() in moonglade_gallery.py):
     poll /api/ping until the server goes down then comes back (restart) or stops
     answering (stop), then reload -- the actual observable signal, not a fabricated
     progress bar with invented durations.
   The DC's Branding tab also specifies 5 image-upload slots (banners/mascots/rewards with
   crop + a "rotating source collection"); only "Icons & marks" is backed by a real route
   (/api/branding only stores mark + anim). The other four slots have no backend at all --
   not built, not stubbed, left out entirely rather than shipping dead UI.

   DATA LAYER (fetch/poll/action/power) lives in ../hooks/useControlPanel.js as of
   2026-08-03, extracted so the mobile Control tab (ControlMobile.jsx) can consume the
   IDENTICAL logic instead of a second, drifting copy -- see that hook's own header
   comment for the full "what moved, what didn't, and why" account, including the
   explicit outer-tab-switch job-polling safety check docs/DECISIONS.md's 2026-08-03
   entry asks every future Control/hamburger surface to make. ActionChip, SkinsRow,
   BrandingTab, UsersSubOverlay, TrashSubOverlay and PowerModal are exported (not just
   default-exported ControlPanelOverlay itself) for the exact same reason -- ControlMobile
   reuses these components verbatim rather than rebuilding equivalents. */

// Verbatim copy of ControlMobile.jsx's own helper (same tiny function, kept
// per-file rather than a new shared-utils module for one four-line helper --
// matches how small formatters already live alongside their own component
// elsewhere in this codebase).
function timeAgo(ts) {
  const s = Math.max(0, Math.floor(Date.now() / 1000 - ts));
  if (s < 60) return s + "s ago";
  if (s < 3600) return Math.floor(s / 60) + "m ago";
  return Math.floor(s / 3600) + "h ago";
}

// 3.22: the task feed (the REST stream) has its own record in /api/watch/status. One short
// phrase for the tile's existing line: a wording change, the tile's layout is untouched.
function taskFeedNote(ts) {
  if (!ts) return null;
  switch (ts.state) {
    case "open": return "task feed live";
    case "idle": return "task feed idle (wakes when you send one)";
    case "capped": return "task feed waiting (too many streams open)";
    case "stopped": return ts.stopped_reason || "task feed stopped";
    case "connecting": case "backoff": case "reconnecting": return "task feed reconnecting";
    default: return null;
  }
}

// Ledger timestamps -- Control Panel.dc.html:517's own "today 14:02" shape, extended
// with yesterday/date for real multi-day history the DC's demo data never had.
function fmtWhen(ts) {
  if (!ts) return "—";
  const d = new Date(ts * 1000);
  const now = new Date();
  const hm = d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  if (d.toDateString() === now.toDateString()) return "today " + hm;
  const yd = new Date(now); yd.setDate(now.getDate() - 1);
  if (d.toDateString() === yd.toDateString()) return "yesterday " + hm;
  return d.toLocaleDateString([], { month: "short", day: "numeric" }) + " " + hm;
}

/* ---- The living library's row vocabulary (2026-09-06) --------------------------------
   Cadences here run from fifteen MINUTES (the published-artwork sweep) to sixty DAYS (the
   staleness backstop), which is why these exist at all: the standing order's own
   hours-only "{n} hours" cannot say either end of that. Deliberately the same terse,
   monospaced shape the ledger's "next in 3h 20m" already uses -- no new visual language,
   just a wider range of units. */
export function fmtEvery(s) {
  if (!s) return "—";
  if (s < 3600) return Math.round(s / 60) + " min";
  if (s < 86400) return Math.round(s / 3600) + "h";
  return Math.round(s / 86400) + " days";
}
function fmtNextRun(row) {
  if (!row || !row.enabled) return "";
  if (!row.last_run) return "next: on schedule";
  const left = row.last_run + row.interval_s - Date.now() / 1000;
  if (left <= 0) return "due now";
  if (left < 3600) return "next in " + Math.max(1, Math.floor(left / 60)) + "m";
  if (left < 86400) return "next in " + Math.floor(left / 3600) + "h";
  return "next in " + Math.floor(left / 86400) + "d";
}
/* What the cadence selector offers, per job. The staleness backstop gets NO selector: sixty
   days is the owner's floor under a job that has no incremental form, not a dial. */
const SWEEP_CADENCES = [[300, "5 min"], [900, "15 min"], [1800, "30 min"], [3600, "1 hour"],
                        [3 * 3600, "3 hours"], [6 * 3600, "6 hours"], [12 * 3600, "12 hours"],
                        [86400, "1 day"]];
const JOB_CADENCES = [[3600, "1 hour"], [3 * 3600, "3 hours"], [6 * 3600, "6 hours"],
                      [12 * 3600, "12 hours"], [86400, "1 day"], [7 * 86400, "1 week"]];

// One ledger row's result column, from the job's REAL terminal event fields
// (status/rc/error -- rc only exists on events written 2026-08-06+; older rows
// render without it rather than faking one).
function ledgerResult(j) {
  if (j.status === "failed") return { text: j.error || "failed", good: false };
  if (j.status === "done_with_errors")
    return { text: (j.error || "finished with warnings") + (j.rc != null ? " · rc " + j.rc : ""), good: false };
  if (j.status === "done") return { text: "done" + (j.rc != null ? " · rc " + j.rc : ""), good: true };
  return { text: j.status || "…", good: false };
}

/* "Mirror to PixAI website" — the credential-switch toggle. Self-contained: loads its
   own status (offline days-left, never the token) and flips MIRROR_TO_PIXAI. Connecting is
   the "Connect from PixAI" bookmark (2026-11-18, lib/mirrorBookmarklet.js): PixAI no longer
   keeps its sign-in where the server could read it from this machine's browser, so the user
   drags the link to the bookmarks bar and clicks it on a signed-in pixai.art tab, which hands
   that tab's sign-in to this Moonglade's /mirror/connect page. The link is the old Connect
   button's own chip (.mgbr-connect), in its place. See moonglade/mirror.py's helpers + the
   submit-path invariants.
   Disconnect (2026-11-19, app security review finding 7): a text control in the session block,
   on the home network (the route is LOGIN plus a home-network check, the reach of Connect from PixAI), shown while a sign-in is stored.
   It deletes the stored sign-in, stops its renewal and turns the switch off. */
const HOME_ONLY_SWITCH = "Turn the mirror on or off from your home network.";

function MirrorTile({ csrf, homeNet }) {
  const [st, setSt] = useState(null);      // {enabled, connected, days_left} — null until loaded
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const bookmarkRef = useRef(null);
  const refresh = async () => {
    // Always drive the tile from the SERVER's real state, never a fabricated object -- a
    // fabricated {connected:true} with no `enabled` key drove the toggle from `undefined`.
    const j = await apiGet("/api/mirror/status");
    if (j.error) return;                    // keep st
    setSt(j);
    // The always-mounted destinations nav reveals "✦ AI Tools" only while armed, but it
    // can't see this overlay's state. Announce every status read on a window event so
    // NavSpine refetches and the entry appears/vanishes the instant the mirror flips.
    window.dispatchEvent(new CustomEvent("mg-mirror-changed", { detail: j }));
  };
  useEffect(() => { refresh(); }, []);
  // The bookmark's href is set on the element, not through JSX: React warns on (and later
  // versions block) a javascript: URL in href. Built from THIS page's origin, so the bookmark
  // comes back to whichever address this Moonglade was reached at.
  useEffect(() => {
    if (bookmarkRef.current) bookmarkRef.current.setAttribute("href", mirrorBookmarklet(window.location.origin));
  }, []);
  // A connect finishes in the window the bookmark opened; re-read the status when the user
  // comes back to this tab so the tile shows it without a reload.
  useEffect(() => {
    const onFocus = () => { refresh(); };
    window.addEventListener("focus", onFocus);
    return () => window.removeEventListener("focus", onFocus);
  }, []);
  const toggle = async () => {
    if (!st || busy) return;
    // The server takes the switch from the home network only, the reach of Connect from PixAI
    // and Disconnect (2026-12-25; it was the server's own machine only, which a NAS has no
    // browser on). Say so here instead of sending a press that is refused.
    if (!homeNet) { setMsg(HOME_ONLY_SWITCH); return; }
    const want = !st.enabled;
    if (want && !st.connected) {            // never enable the credential switch with no session
      setMsg("Connect a session first (the Connect from PixAI bookmark below), then turn this on.");
      return;
    }
    setBusy(true); setMsg("");
    const d = await apiPost("/api/mirror/enable", { csrf: csrf || "", enabled: want });
    setBusy(false);
    if (d && d.error) { setMsg(errLine(d.error)); return; }
    await refresh();                        // reflect the real persisted flag
  };
  const disconnect = async () => {
    if (!st || busy) return;
    setBusy(true); setMsg("");
    const d = await apiPost("/api/mirror/disconnect", { csrf: csrf || "" });
    setBusy(false);
    if (d && d.error) { setMsg(errLine(d.error)); if (!d.ok) return; }
    else setMsg("Disconnected. Moonglade no longer keeps or renews that PixAI sign-in; to end it on PixAI too, sign it out on pixai.art's sessions page.");
    await refresh();
  };
  // One-click Connect: the server reads this PC's Chrome/Edge/Brave pixai.art sign-in and stores
  // it only when it is the API key's own account.
  const connect = async () => {
    if (busy) return;
    setBusy(true); setMsg("Reading this machine's browser session…");
    const d = await apiPost("/api/mirror/connect", { csrf: csrf || "" });
    setBusy(false);
    if (!d || !d.ok) { setMsg(errLine((d && d.error) || "couldn't connect")); return; }
    setMsg("Connected.");
    await refresh();                        // re-read real status (enabled + connected + days)
  };
  // Clicked here rather than dragged: it would run on this page, not on pixai.art.
  const bookmarkClick = (e) => {
    e.preventDefault();
    setMsg("Don't click it here: drag the Connect from PixAI button up to your browser's bookmarks bar, then click that bookmark on a pixai.art tab.");
  };
  // §1 "The gate" (The Bridge.dc.html 65-135, renderVals 386-432): armed drives the chrome and
  // the same four rungs colour the ring -- emerald healthy / peach low / ruby expired / grey off.
  // #71 (PROBE 2026-10-02: every renewal mints a 7-day token) changed what draws and picks them:
  //   - the arc is the token's seconds left out of its OWN life (the server's left_s / span_s;
  //     never iat to exp, which grows with every renewal), not out of a fixed 40 days;
  //   - peach means a renewal FAILED or cannot run (READ_ONLY), not "7 days or fewer" -- a
  //     7-day token sits under 7 days for its whole healthy life and renews itself at 6;
  //   - ruby is decided by the real seconds left, not the floored days (10 h left is 0 days).
  const armed = !!(st && st.enabled);
  const days = st && st.days_left != null ? Math.max(0, st.days_left) : 0;
  const leftS = st && st.left_s != null ? st.left_s : null;
  const spanS = st && st.span_s != null ? st.span_s : null;
  const expired = leftS != null ? leftS <= 0 : days <= 0;
  const frac = leftS != null && spanS > 0 ? Math.max(0, Math.min(1, leftS / spanS)) : (expired ? 0 : 1);
  const renewal = (st && st.renewal && st.renewal.state) || "ok";
  const daysLeft = days >= 1 ? days + " day" + (days === 1 ? "" : "s") + " left" : "less than a day left";
  const C = 163.4;  // 2*pi*26
  let ringMod, sessionSub;
  if (!st) { ringMod = "off"; sessionSub = "…"; }
  else if (!armed) {
    // Off says which of the two is missing: a sign-in, or only the switch.
    ringMod = "off";
    sessionSub = !st.connected ? "Not connected — Connect to arm the tier."
      : expired ? "Session expired — reconnect, then turn the switch on."
      : "Connected — " + daysLeft + ". Turn the switch on to arm the tier.";
  }
  else if (expired) { ringMod = "expired"; sessionSub = "Session expired — reconnect to keep tools live."; }
  else if (renewal === "failed") { ringMod = "low"; sessionSub = "Couldn't renew — " + daysLeft + ". Retrying."; }
  else if (renewal === "paused") { ringMod = "low"; sessionSub = "Renewal is paused while READ_ONLY is on — " + daysLeft + "."; }
  else { ringMod = "healthy"; sessionSub = "Healthy — renews itself while the app runs."; }
  const MIRROR_TIP = "Signs in to pixai.art as you, so what you make here also lands in your PixAI web library and PixAI's one-click AI Tools work";
  const statusTip = armed ? "Armed: the mirror is on, so AI Tools and the one-click presets are available" : "Off: AI Tools and the one-click presets stay hidden until you turn the mirror on";
  const ringOffset = armed ? (C * (1 - frac)).toFixed(1) : C;

  return (
    <div className="mgcp-bridge">
      <div className={"mgbr-tile" + (armed ? " armed" : "")}>
        <span className="mgbr-halo" aria-hidden="true" />
        <div className="mgbr-head">
          <div className="mgbr-glyph"><span>M</span><i className="mgbr-dot" /></div>
          <div className="mgbr-titlewrap">
            <div className="mgbr-title"
              data-tip={MIRROR_TIP} role="note" aria-label={"Mirror to PixAI. " + MIRROR_TIP}>Mirror to PixAI</div>
            <div className="mgbr-status"
              data-tip={statusTip} role="note" aria-label={(armed ? "Armed · tier live. " : "Off · tier hidden. ") + statusTip}>{armed ? "Armed · tier live" : "Off · tier hidden"}</div>
          </div>
          <button type="button" className={"mgbr-pill" + (armed ? " on" : "")} onClick={toggle}
            disabled={busy || !st} title={homeNet ? "Arm or disarm the mirror" : HOME_ONLY_SWITCH} aria-pressed={armed}><i /></button>
        </div>

        <div className="mgbr-ringrow">
          <div className={"mgbr-ring " + ringMod}>
            <svg viewBox="0 0 62 62" aria-hidden="true">
              <circle cx="31" cy="31" r="26" className="mgbr-ring-bg" />
              <circle cx="31" cy="31" r="26" className="mgbr-ring-fg"
                strokeDasharray="163.4" strokeDashoffset={ringOffset} />
            </svg>
            <div className="mgbr-ring-c"><div className="mgbr-days">{days}</div><div className="mgbr-dayslbl">Days</div></div>
          </div>
          <div className="mgbr-session">
            <div className="mgbr-session-lbl">Web session</div>
            <div className={"mgbr-session-sub " + ringMod}>{sessionSub}</div>
            {homeNet && st && st.connected && (
              <button type="button" className="mgcp-smallchip mgbr-disconnect" onClick={disconnect} disabled={busy}
                title="Forget the stored PixAI sign-in and stop renewing it">Disconnect</button>
            )}
          </div>
        </div>

        <div className="mgbr-connectrow">
          <a ref={bookmarkRef} className={"mgbr-connect" + (armed ? " armed" : "")} draggable="true"
            onClick={bookmarkClick} title="Drag to your bookmarks bar">Connect from PixAI</a>
          <button type="button" className={"mgbr-connect" + (armed ? " armed" : "")}
            onClick={connect} disabled={busy}
            title="Read the pixai.art sign-in from this PC's Chrome, Edge or Brave">↻ Connect</button>
          <p className="mgbr-jwtnote">Drag <b>Connect from PixAI</b> to your bookmarks bar, then click that bookmark on pixai.art while signed in. <b>↻ Connect</b> reads the sign-in from this PC's browser instead.</p>
        </div>
        {msg && <div className={"mgbr-msg" + (lineIsErr(msg) ? " err" : "")}><MsgLine m={msg} /></div>}
      </div>

      <div className="mgbr-unlocks">
        <div className={"mgbr-unlock" + (armed ? " armed" : "")}>
          <div className="mgbr-unum">6</div>
          <div className="mgbr-utext">Enhance presets return to the <b>generate drawer</b></div>
        </div>
        <div className={"mgbr-unlock" + (armed ? " armed" : "")}>
          <div className="mgbr-unum">28</div>
          <div className="mgbr-utext">AI-Tools scenes open in a <b>new catalog modal</b></div>
        </div>
        <div className="mgbr-verdict">{armed
          ? "Live now — 34 surfaces reachable through one engine."
          : "All hidden. The toggle is the only way anyone finds this — which is exactly what the discovery achievement will reward."}</div>
      </div>
    </div>
  );
}

/* THIS DEVICE -- the one preference in this Panel that is NOT saved on the server.

   "Blur behind popups" turns off the backdrop-filter every popup's dark scrim carries.
   The dark layer itself stays; only the blur goes. It is the largest thing an open popup
   keeps paying for on a weak machine, so turning it off is what makes the app usable
   there (owner ruling, DECISIONS.md 2026-09-04, "the popup blur gets a Control Panel
   toggle").

   PER DEVICE BY DESIGN, which is why there is no apiPost here and no key in config.json:
   the same account wants this off on a phone and on at the home desktop, and one
   server-side value cannot be both. It is written to this browser's own storage and read
   back at boot -- lib/blurPref.js is the only module that touches either half.

   The flip is instant on a popup already on screen: the class lands on <html> and the
   seven scrim rules answer it live (styles/overlays.css, "THE BLUR SWITCH"). Shared with
   ControlMobile.jsx through this file's named exports, like ActionChip and SkinsRow -- one
   toggle, one behaviour, both surfaces.

   The pill is the Panel's own On/Off control (.mgcp-bjtoggle, from the Bonjour card).
   Labelled by what it DOES, not by the class it sets: "on" here means the blur is on. */
export function BlurToggleTile({ className = "mgcp-tile mgcp-tile4" }) {
  const [blurOn, setBlurOn] = useState(() => !isBlurOff());
  const flip = () => {
    const nextOn = !blurOn;
    setBlurOff(!nextOn);
    applyBlurClass(document.documentElement, !nextOn);
    setBlurOn(nextOn);
  };
  return (
    <div className={className}>
      <div className="mgcp-mkick">This device</div>
      <div className="mgcp-devrow">
        <span>Blur behind popups</span>
        <button type="button" className={"mgcp-bjtoggle" + (blurOn ? " on" : "")}
          aria-pressed={blurOn} onClick={flip}>{blurOn ? "On" : "Off"}</button>
      </div>
      <div className="mgcp-tilenote">
        Turn it off if the gallery feels slow — popups keep their dark backdrop, the
        pictures behind just stay sharp. Saved in this browser only, not for the account.
      </div>
    </div>
  );
}

/* `onLibraryChanged` (App's afterMutation) runs when Duplicate Review, opened from the Tidy tab,
   moves or restores a file; `onOpenDetails` is Tidy's Broken files "Open details". */
export default function ControlPanelOverlay({ onClose, boot, account, tabRequest, onLibraryChanged, onOpenDetails }) {
  useScrollLock();   // page never scrolls behind a full-screen panel (2026-08-06)
  // Opened ON a tab when the shell asks for one (App.jsx's `mg-open-control-panel` claim --
  // the key-turn moment's button asks for Branding); otherwise Maintenance, as always.
  // `tabState` is the tab the panel was asked for or the person picked; `tab` (below, once the
  // Branding beat is known) is the one it DRAWS -- the two differ only while the beat holds a
  // panel opened on Branding on Maintenance.
  const [tabState, setTab] = useState(() => (tabRequest && tabRequest.tab) || "maint");
  // A requested tab is HELD until the panel's own achievements read answers (see the gate
  // below): the roster it paints from first can be a cache from before the earn.
  const [tabHeld, setTabHeld] = useState(() => !!(tabRequest && tabRequest.tab));
  const [subOverlay, setSubOverlay] = useState(null); // 'users' | 'trash' | 'account' | 'duprev'
  // Tidy re-reads its counts when Duplicate Review, opened over it, moved or restored a file.
  const [reviewChanged, setReviewChanged] = useState(0);

  // Control Panel.dc.html:240-243 -- the library-folder picker. The design's own
  // <input type="file" webkitdirectory> can't actually supply what /api/library-path
  // needs: browsers never expose a real absolute host path through a file input, for
  // security reasons (only file.webkitRelativePath, a relative in-picker structure) --
  // so this is a real text-path input instead of a fake native picker that couldn't
  // work anyway. GET is safe/read-only; POST is localhost-only (same trust class as
  // /api/setup/save-key) and never moves anything -- it only changes what folder the
  // NEXT server start loads.
  const [libOpen, setLibOpen] = useState(false);
  const [libInfo, setLibInfo] = useState(null); // {path, stored, configured, default}
  const [libInput, setLibInput] = useState("");
  const [libBusy, setLibBusy] = useState(false);
  const [libMsg, setLibMsg] = useState("");
  const [libNeedsCreate, setLibNeedsCreate] = useState(null); // path pending a create confirm
  const openLibPicker = async () => {
    setLibOpen(true);
    setLibMsg(""); setLibNeedsCreate(null);
    const d = await apiGet("/api/library-path");
    if (!d.error) { setLibInfo(d); setLibInput(d.stored || d.path || ""); }
  };
  const saveLibPath = async (createIfMissing) => {
    if (!libInput.trim()) return;
    setLibBusy(true); setLibMsg("");
    const d = await apiPost("/api/library-path", { path: libInput.trim(), create: !!createIfMissing });
    setLibBusy(false);
    if (d.needs_create) { setLibNeedsCreate(d.path); return; }
    setLibNeedsCreate(null);
    if (d.error) { setLibMsg(errLine(d.error)); return; }
    setLibMsg("✓ Saved — takes effect on the next server restart.");
    setLibInfo((prev) => ({ ...prev, stored: libInput.trim() }));
  };

  // Live Mirror -- ControlMobile.jsx already ships this against the real,
  // read-only /api/watch/status route (its own header comment explains why
  // it stays a local fetch-on-mount rather than folding into
  // useControlPanel.js: no interval needed, the tab's own mount/unmount
  // cadence is the natural refresh trigger). Same pattern here, desktop side
  // -- was simply never ported when this file was first built.
  const [watch, setWatch] = useState(null);
  useEffect(() => {
    apiGet("/api/watch/status").then((d) => { if (!d.error) setWatch(d); });
  }, []);

  const aboutVer = versionFromStamp((boot && boot.build_stamp) || "");

  const {
    summary, summaryErr, skins, activeSkin, pickSkin, brandingUnlocked, achievementsFresh, achievements,
    panelHistory, schedule, saveSchedule, saveLivingJob, runLiving,
    fetchSummary, fetchAchievements, actionSpec,
    running, progress, log, jobError, jobResult, setJobResult, confirmArm, runAction, stopJob,
    dedupDone, organizeRes, runFind, emptyReady, clearEmptyReady,
    testPullN, setTestPullN,
    taskId, setTaskId, taskState, importTask,
    power, powerConfirm, powerPhase, powerErr, clickPower, closePower,
    update, updTarget, updOpen, setUpdOpen, updPhase, updRefusal, updSteps,
    applyUpdate, closeUpdate,
  } = useControlPanel();
  // THE BRANDING BEAT (Session L, decision 5): the first open after the unlock cross-fades the
  // Maintenance tile and slides the ✦ Branding tab in. Opened ON Branding (the celebration's button),
  // the panel waits on Maintenance for the 1.2 s and then goes. It starts once the tile and the
  // tabs are DRAWN -- the summary has answered (the two early returns below draw neither) -- not
  // while the panel still reads "opening the panel…" (owner walk 2026-09-30).
  const beat = useBrandingBeat(brandingUnlocked, !!summary && !summaryErr);
  const tab = beat.holds && tabState === "brand" ? "maint" : tabState;
  // Console heart: pipelines (the run buttons) vs ledger (the run history) --
  // Control Panel.dc.html's own consoleHeart enum, surfaced as the same segmented
  // control ControlMobile.jsx already ships for the identical choice.
  const [heart, setHeart] = useState("pipelines");
  const [schedMsg, setSchedMsg] = useState("");
  // Newest event per machine action key -- /api/jobs is newest-first, so the first
  // hit per action IS its latest run. Older events predate the `action` field
  // (2026-08-06) and simply don't index; their rows still render in the ledger.
  const lastByAction = {};
  for (const j of panelHistory) {
    if (j.action && !lastByAction[j.action]) lastByAction[j.action] = j;
  }
  // "Verify library integrity" and the Broken files list live in the Tidy tab (TidyTab.jsx).

  // The tab never READS "brand" while locked -- and since the panel can now be opened ON
  // it (a requested tab, above), "locked" has to mean what the panel's OWN achievements read
  // says, not the cached roster it paints from first. A cache from before the earn would
  // snap a just-unlocked Branding tab straight back to Maintenance; so a requested tab is
  // held, with nothing in its body, until that read has answered, and only a roster that
  // still says locked then sends it back. (On a fresh mount the read is the hook's own --
  // fetchAchievements joins the one in flight; on a request to an already-open panel it is
  // a new one.)
  useEffect(() => {
    if (!tabRequest || !tabRequest.tab) return undefined;
    let live = true;
    setTab(tabRequest.tab);
    setTabHeld(true);
    fetchAchievements().then(() => { if (live) setTabHeld(false); });
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tabRequest]);
  useEffect(() => {
    if (tab === "brand" && !brandingUnlocked && !tabHeld && achievementsFresh) setTab("maint");
  }, [tab, brandingUnlocked, tabHeld, achievementsFresh]);

  // Escape closes whatever the TOP layer is -- a sub-overlay first, then the whole Panel --
  // component-local (not part of the shared hook) because it reads THIS component's own
  // subOverlay/onClose, not anything the data layer owns. See useControlPanel.js's header
  // comment for why this stayed behind rather than moving with everything else.
  useEffect(() => {
    const onKey = (e) => {
      if (e.key !== "Escape") return;
      if (power) return; // let the power modal's own logic decide
      // Tidy's Fix all confirm closes itself first (its own capture listener), not the Panel.
      if (isBrokenFilesModalUp()) return;
      // The update modal is a TOP layer too. Escape closes it and stops there -- falling
      // through would have shut the whole Panel out from under it. Mid-apply it is inert:
      // the update is running whatever this key does, and closing the one surface that
      // reports it would leave the user watching nothing.
      if (updOpen) {
        // Inert from the moment the apply starts until the page reloads out from under it
        // ("done" is the third ✓ still on screen): the update is running whatever this key
        // does, and closing the one surface that reports it would leave the user watching
        // nothing.
        if (updPhase !== "applying" && updPhase !== "done") closeUpdate();
        return;
      }
      if (subOverlay) setSubOverlay(null);
      else onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [power, subOverlay, updOpen, updPhase]);

  /* OPENED BY THE BANNER (owner ruling 2026-09-07). The standing update strip lives at
     body level and cannot reach this component's state, so it leaves an intent behind and
     asks the shell to bring the Panel up (App.jsx registers that). Two readings, because
     the Panel is usually NOT mounted when the button is pressed and occasionally is: the
     one-shot flag on mount, and the subscription for a Panel already open. Both open the
     modal the sidebar's version stamp opens -- nothing new, and still nothing that can
     apply anything on its own. */
  useEffect(() => {
    if (takeOpenIntent()) setUpdOpen(true);
    return subscribeOpenIntent(() => { takeOpenIntent(); setUpdOpen(true); });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (summaryErr) {
    return (
      <>
        <div className="mgv-scrim" onClick={onClose} />
        <div className="mgv-host">
          <div className="mgv-slab" role="dialog" aria-label="Control Panel">
            <div className="mgv-titlerow">
              <div className="mgv-title">Control Panel</div>
              <button type="button" className="mgv-x" onClick={onClose} aria-label="Close">×</button>
            </div>
            <div className="mgcp-runerr">{summaryErr}</div>
          </div>
        </div>
      </>
    );
  }
  // Until the summary answers, show the SHELL rather than nothing. `return null` meant a
  // click on Panel produced no visible response at all until the fetch landed -- on a
  // modest machine that reads as a dead button, and the owner reported exactly that
  // (2026-09-03). Same scrim + slab the error state above already renders, with the house
  // loading line (Folio's "opening the record…"). A loading state, not a redesign.
  if (!summary) {
    return (
      <>
        <div className="mgv-scrim" onClick={onClose} />
        <div className="mgv-host">
          <div className="mgv-slab" role="dialog" aria-label="Control Panel">
            <div className="mgv-titlerow">
              <div className="mgv-title">Control Panel</div>
              <button type="button" className="mgv-x" onClick={onClose} aria-label="Close">×</button>
            </div>
            <div className="mgh-loading">opening the panel…</div>
          </div>
        </div>
      </>
    );
  }

  const isLocal = summary.panel_is_local;
  const credits = account && account.credits != null ? Number(account.credits).toLocaleString() : "—";
  const cards = account && account.cards != null ? Number(account.cards) : null;

  // Design's own {{ mirrorLead }}/{{ mirrorRest }} split (bold lead-in +
  // plain rest, Control Panel.dc.html:64) -- built from the same real
  // /api/watch/status fields ControlMobile.jsx already renders, just split
  // into the two pieces the desktop design's markup expects instead of one
  // run-on string.
  const mirrorLead = !watch ? "Checking." : watch.connected ? "Listening." : "Reconnecting.";
  const feedNote = watch ? taskFeedNote(watch.task_stream) : null;
  const mirrorRest = !watch
    ? ""
    : watch.connected
      ? [
          (watch.mirrored || 0) + " mirrored this session",
          watch.last_event_at ? "last event " + timeAgo(watch.last_event_at) : null,
          feedNote,
        ].filter(Boolean).join(" · ")
      : [(watch.last_error || "waiting to reconnect…"), feedNote].filter(Boolean).join(" · ");

  return (
    <>
      <div className="mgv-scrim" onClick={onClose} />
      <div className="mgv-host">
        <div className="mgv-slab mgcp-slab" role="dialog" aria-label="Control Panel">
          <div className="mgcp-head">
            {/* 56px: the slim size from the 2026-08-31 marks ruling (was 34) -- this
                chip is the panel's own slim mark, so it moves with the header's. */}
            {boot?.mark_url ? <img src={boot.mark_url} alt="" style={{ width: 56, height: 56, borderRadius: 14 }} /> : null}
            <div>
              <div className="mgcp-title">Moonglade Athenaeum</div>
              <div className="mgcp-titlesub">Control Panel</div>
            </div>
            <div className="mgcp-headright">
              {/* Control Panel.dc.html:42 -- the header's own right slot is credits,
                  not a build/version stamp (that belongs in the sidebar footer,
                  design line ~77 -- a separate, still-open gap; see
                  docs/DECISIONS.md's punch list). boot?.build_stamp was occupying
                  this slot before; credits is what the design actually puts here. */}
              <div className="mgcp-credits">
                <b>{credits}</b> credits
                {cards != null ? <><br />{cards} free card{cards !== 1 ? "s" : ""}</> : null}
              </div>
              <HelpButton surface={tab === "brand" ? "branding" : "panel"} className="mgv-help" />
              <button type="button" className="mgv-x" onClick={onClose} aria-label="Close">×</button>
            </div>
          </div>
          {/* The Panel's first-run guide, and Branding's own while its tab is showing (Session I
              decision 1: Branding's guide exists only where its tab does). Held while one of
              the Panel's own layers covers it. */}
          <GuideHost key={tab === "brand" ? "branding" : "panel"}
            surface={tab === "brand" ? "branding" : "panel"}
            paused={!!subOverlay || !!power || updOpen || tabHeld} />

          <div className="mgcp-body">
            <div className="mgcp-side">
              <div>
                <div className="mgcp-sidekick">The library</div>
                <div className="mgcp-sidehead">At a glance</div>
                {[
                  ["Images", summary.stats.images], ["Videos", summary.stats.videos],
                  ["Collections", summary.stats.collections],
                ].map(([label, num]) => (
                  <div className="mgcp-vital" key={label}>
                    <b>{typeof num === "number" ? num.toLocaleString() : num}</b><span>{label}</span>
                  </div>
                ))}
                {/* Credits vital gains the paid/free split sub-line (Account-detail design,
                    drift §37); null split -> an honest "unknown", never a fake zero. And
                    free cards is its own vital (owner priority: cards first). */}
                <div className="mgcp-vital">
                  <b>{credits}</b><span>Credits</span>
                  <div className="mgcp-vitalsub">
                    {account && account.credits_paid != null && account.credits_free != null
                      ? Number(account.credits_paid).toLocaleString() + " paid · " + Number(account.credits_free).toLocaleString() + " free"
                      : "paid / free split — unknown"}
                  </div>
                </div>
                <div className="mgcp-vital">
                  <b>{cards != null ? cards.toLocaleString() : "—"}</b><span>Free cards</span>
                </div>
              </div>

              <div>
                {/* Control Panel.dc.html:60-66 -- Live Mirror, its own section
                    (distinct from Server below, unlike ControlMobile's merged
                    card -- the desktop design keeps them separate). Ported from
                    ControlMobile.jsx's own real /api/watch/status wiring. */}
                <div className="mgcp-sidekick">Live Mirror</div>
                <div className="mgcp-mirror">
                  <span className={"mgcp-mirrordot" + (watch?.connected ? "" : " off")} />
                  <div><b className={watch?.connected ? "on" : ""}>{mirrorLead}</b> {mirrorRest}</div>
                </div>
              </div>

              <div>
                <div className="mgcp-sidekick">Server</div>
                <div className="mgcp-srvrow">
                  <span className={"mgcp-svtag" + (summary.supervised ? "" : " off")}>
                    {summary.supervised ? "Supervised" : "Unsupervised"}
                  </span>
                  <button type="button" className="mgcp-chip" onClick={() => clickPower("restart")}
                    disabled={!summary.supervised} title={summary.supervised ? "" : "Restart needs the managed launcher"}>
                    {powerConfirm === "restart" ? "Confirm — Restart?" : "⟳ Restart"}
                  </button>
                  <button type="button" className="mgcp-chip dgr" onClick={() => clickPower("stop")}>
                    {powerConfirm === "stop" ? "Confirm — Stop?" : "■ Stop"}
                  </button>
                </div>
                {!summary.supervised && (
                  <div className="mgcp-tilenote">Restart needs the managed launcher (Moonglade Launcher). Stop still works.</div>
                )}
              </div>

              <BonjourCard isLocal={isLocal} />

              {/* The foot of the left column is About's door: the phone's own About row (owner pick,
                  2026-11-18, option A). Up to date it opens the About card; with a release out
                  the row carries the gold dot and "<latest> available" and About LEADS with the
                  update card; mid-apply it goes straight to the modal reporting the apply.
                  out_dir (local-only) stays beneath it. */}
              <div className="mgcp-ver">
                {update?.behind ? (
                  <button type="button" className="mghelp-aboutrow"
                    title={"You are on " + (update.current || "?") + "; " + update.latest + " is out"}
                    onClick={() => (updPhase === "applying" || updPhase === "done"
                      ? setUpdOpen(true) : openAbout("update"))}>
                    <span>About Moonglade · <span className="v mgcp-verup">
                      <span className="dot" aria-hidden="true">●</span>{" "}
                      {updPhase === "applying" || updPhase === "done" ? "updating…" : update.latest + " available"}
                    </span></span>
                    <span className="c" aria-hidden="true">›</span>
                  </button>
                ) : (
                  <button type="button" className="mghelp-aboutrow" title="About Moonglade Athenaeum"
                    onClick={() => openAbout("")}>
                    <span>About Moonglade{aboutVer ? " · " : ""}<span className="v">{aboutVer}</span></span>
                    <span className="c" aria-hidden="true">›</span>
                  </button>
                )}
                {isLocal && summary.out_dir ? <div className="mgcp-verdir" title={summary.out_dir}>{summary.out_dir}</div> : null}
              </div>
            </div>

            <div className="mgcp-main">
              <div className="mgcp-tabs">
                <button type="button" className={"mgv-x-off"} style={tabStyle(tab === "maint")}
                  onClick={() => setTab("maint")}>{panelTabLabel("maint")}</button>
                {/* One Tidy place (owner pick 2026-11-19, round 2 option B): Maintenance,
                    Tidy, ✦ Branding. */}
                <button type="button" style={tabStyle(tab === "tidy")}
                  onClick={() => setTab("tidy")}>{panelTabLabel("tidy")}</button>
                {brandingUnlocked && (
                  <button type="button" className={beat.tabArriving ? "mgcp-tab-arrive" : undefined}
                    style={beat.tabVisible ? tabStyle(tab === "brand") : { ...tabStyle(false), visibility: "hidden" }}
                    tabIndex={beat.tabVisible ? undefined : -1}
                    onClick={() => setTab("brand")}>{panelTabLabel("brand")}</button>
                )}
              </div>

              {tab === "maint" && (
                <>
                  <div className="mgcp-console">
                    {!running ? (
                      <>
                        <div className="mgcp-consolehead">
                          <h3>The job console</h3>
                          {/* consoleHeart: 'pipelines' | 'ledger' -- the DC models both views
                              behind a preview enum; the real control is the same segmented
                              toggle ControlMobile.jsx already ships for this exact choice. */}
                          <div className="mgcp-seg">
                            <button type="button" className={"mgcp-segbtn" + (heart === "pipelines" ? " on" : "")}
                              onClick={() => setHeart("pipelines")}>Pipelines</button>
                            <button type="button" className={"mgcp-segbtn" + (heart === "ledger" ? " on" : "")}
                              onClick={() => setHeart("ledger")}>Ledger</button>
                          </div>
                          <span className="mgcp-consolehint">one job at a time</span>
                        </div>
                        {jobResult && <JobResultBox jobResult={jobResult} onDismiss={() => setJobResult(null)} />}
                        {heart === "pipelines" && (
                        <>
                        {/* ---- RUNS ITSELF: the living library (2026-09-06) ------------
                            "It's not just a backup dump. It's a living library that should
                            update itself and its data without my need to clicky click."
                            The scope's item 4 in one block: every automated job shows what
                            it is, how often it runs, when it last ran and when it next
                            will, with a Run now beside it -- the button stops being the
                            only way. It leads, and the manual grid below it demotes.

                            Nothing new was drawn for this. Each row is the ledger's own
                            Standing-order row (mgcp-standing + its label/body/next/toggle/
                            select vocabulary), which has always been this app's way of
                            saying "this happens by itself"; the run link is the same
                            mgcp-run the Check rows use. The one addition is a margin.

                            THE LIBRARY STANDS STILL: nothing here reloads the grid. Run now
                            starts a job and the Activity tray reports it; the page, the
                            search, the address and the selection are the owner's alone. */}
                        {schedule && (schedule.catalog || []).length > 0 && (
                          <div className="mgcp-living">
                            <div className="mgcp-grp">Runs itself — the living library</div>
                            {(schedule.catalog || []).map((c) => {
                              const row = (schedule.jobs || []).find((j) => j.action === c.action) || {};
                              const last = lastByAction[c.action];
                              const cadences = c.action === "artworks-sweep" ? SWEEP_CADENCES : JOB_CADENCES;
                              return (
                                /* The server's own plain-words sentence for this job, on
                                   the row itself. Carried as a title rather than a fourth
                                   line of text because the row's layout is the ledger's
                                   Standing-order row and changing that shape is a design
                                   step, not a copy fix. */
                                <div className="mgcp-standing" key={c.action} title={c.note}>
                                  <b className="mgcp-standing-lab">{c.label}</b>
                                  <span className="mgcp-standing-body">
                                    {c.stale ? (
                                      /* No dial: sixty days is a floor under a job with no
                                         incremental form, not a cadence to tune. */
                                      <>only if it hasn't run in <b>{fmtEvery(row.interval_s)}</b></>
                                    ) : (
                                      <>every{" "}
                                        {isLocal ? (
                                          <select className="mgcp-standing-sel" value={row.interval_s || c.default_interval_s}
                                            onChange={async (e) => {
                                              const d = await saveLivingJob(c.action, { interval_s: Number(e.target.value) });
                                              setSchedMsg(d.error ? errLine(d.error) : "");
                                            }}>
                                            {cadences.map(([v, lbl]) => <option key={v} value={v}>{lbl}</option>)}
                                          </select>
                                        ) : (
                                          <b>{fmtEvery(row.interval_s)}</b>
                                        )}
                                      </>
                                    )}
                                    {" — "}
                                    {isLocal ? (
                                      <button type="button" className={"mgcp-standing-toggle" + (row.enabled ? " on" : "")}
                                        onClick={async () => {
                                          const d = await saveLivingJob(c.action, { enabled: !row.enabled });
                                          setSchedMsg(d.error ? errLine(d.error) : "");
                                        }}>{row.enabled ? "on" : "off"}</button>
                                    ) : (
                                      <b className={row.enabled ? "ok" : ""}>{row.enabled ? "on" : "off"}</b>
                                    )}
                                    {!c.available && (
                                      /* Honest about a job that cannot run here rather than
                                         showing a toggle that silently does nothing --
                                         "Top up Similar" needs the ML stack installed. */
                                      <>{" · "}<span>needs the ML stack (torch) installed</span></>
                                    )}
                                    {c.deferred && (
                                      /* Same honesty, the other collision: the standing
                                         order below owns this action, so the scheduler
                                         skips this row rather than have two paths take
                                         turns losing the one job slot. Without this the
                                         row went on showing a cadence and a "next in 3h"
                                         it was not running. */
                                      <>{" · "}<span>the standing order below runs this one — this row waits</span></>
                                    )}
                                    {" · last ran "}
                                    {/* THE LEDGER IS NOT THE ONLY RECORD (red team #18).
                                        The sweep writes an Activity entry only when it
                                        CHANGED something -- a fifteen-minute heartbeat
                                        logging every quiet pass would bury the events that
                                        matter -- so a healthy sweep that found nothing new
                                        showed "last ran —" beside a live "next in 12m" off
                                        schedule.json's own stamp. lastRanAt prefers the
                                        ledger and falls back to that stamp, so the two
                                        halves of one row can no longer disagree. */}
                                    <b className={last && ledgerResult(last).good ? "ok" : ""}>
                                      {fmtWhen(lastRanAt(last, row))}</b>
                                  </span>
                                  {/* No "next in 3h" on a deferred row: this scheduler is
                                      not the one running it, so it has no next. */}
                                  <span className="mgcp-standing-next">
                                    {c.deferred ? "" : fmtNextRun(row)}</span>
                                  {!running && (
                                    <button type="button" className="mgcp-run"
                                      onClick={() => runLiving(c.action)}>Run now ▸</button>
                                  )}
                                </div>
                              );
                            })}
                            <div className="mgcp-footnote">
                              <span>Nothing destructive is ever automatic — organize and dedup stay in Tidy, by hand.</span>
                            </div>
                          </div>
                        )}
                        <div className="mgcp-grid">
                          <div>
                            <div className="mgcp-grp">Sync — the daily pull</div>
                            <button type="button" className="mgcp-syncbtn" onClick={() => runAction("sync")}>
                              <b>↻ Sync now</b>
                              <span>pull new + fill metadata</span>
                            </button>
                            {/* Control Panel.dc.html:106-107 -- the sync meta line. Real
                                fields only: the latest sync run off the jobs paper trail
                                (rc included once the event carries one), and the real
                                standing-order state off schedule.json. */}
                            <div className="mgcp-syncmeta">
                              {lastByAction.sync ? (
                                <>last run <b>{fmtWhen(lastByAction.sync.ts)}</b>{" · "}
                                  <b className={ledgerResult(lastByAction.sync).good ? "ok" : ""}>
                                    {ledgerResult(lastByAction.sync).text}</b><br /></>
                              ) : (
                                <>last run <b>—</b><br /></>
                              )}
                              {/* ONE TRUTH (2026-11-18): this line used to read the legacy
                                  standing order alone ("auto off · every 6 hours") while the
                                  Runs-itself row above said Sync was on. autoSync() asks the
                                  same question the scheduler does: who runs Sync, how often. */}
                              {schedule && (() => {
                                const a = autoSync(schedule);
                                return a.on
                                  ? <>auto <b className="ok">on</b>{" — every "}<b>{a.every}</b>{a.by ? " · " + a.by : ""}</>
                                  : <>auto <b>off</b>{" — Sync runs only when you press it"}</>;
                              })()}
                            </div>
                          </div>

                          <div>
                            <div className="mgcp-grp">Tend — care for the files</div>
                            {/* One Tidy place (owner pick 2026-11-19, option B): Organize, the
                                Dedup chain and the two file checks moved to the Tidy tab. One
                                line here says where they went. */}
                            <div className="mgcp-tendrow">
                              <button type="button" className="mgcp-tidylink" onClick={() => setTab("tidy")}>
                                Organize and Dedup moved to Tidy <span aria-hidden="true">›</span>
                              </button>
                            </div>
                            <div className="mgcp-tendrow">
                              <div className="mgcp-tendlbl">Thumbnails &amp; Similar index</div>
                              <div className="mgcp-chips">
                                <ActionChip spec={actionSpec("rebuild-thumbs")} label="Rebuild ALL thumbnails" armed={confirmArm === "rebuild-thumbs"} onRun={() => runAction("rebuild-thumbs")} />
                                <ActionChip spec={actionSpec("sync-similar")} label="Top up Similar" title="Heavy: don't run it beside GPU- or RAM-heavy programs." onRun={() => runAction("sync-similar")} />
                                <ActionChip spec={actionSpec("rebuild-similar")} label="Rebuild Similar (slow)" title="Heavy: don't run it beside GPU- or RAM-heavy programs." onRun={() => runAction("rebuild-similar")} />
                                <ActionChip spec={actionSpec("backfill-phash")} label="Backfill perceptual hashes" onRun={() => runAction("backfill-phash")} />
                              </div>
                            </div>
                          </div>

                          <div>
                            <div className="mgcp-grp">Check — read-only</div>
                            {/* "Verify _duplicates/" and "Verify library integrity" live in
                                the Tidy tab now, beside the files they check. */}
                            {[["stats", "Catalog stats"], ["inventory", "Inventory count"],
                              ["sync-artworks", "Sync published-artwork metadata"],
                              ["sync-videos", "Sync i2v videos"]].map(([key, label]) => (
                              actionSpec(key) ? (
                                <div className="mgcp-checkrow" key={key}>
                                  <b>{label}</b>
                                  {/* Control Panel.dc.html:149 -- the row remembers its last
                                      answer. Real per-action stamp off the jobs paper trail;
                                      "—" until an action's first run under the (2026-08-06)
                                      action-keyed events. */}
                                  <span className={"mgcp-checklast" + (lastByAction[key] && ledgerResult(lastByAction[key]).good ? " ok" : "")}>
                                    {lastByAction[key] ? fmtWhen(lastByAction[key].ts) : "—"}
                                  </span>
                                  <button type="button" className="mgcp-run" onClick={() => runAction(key)}>run ▸</button>
                                </div>
                              ) : null
                            ))}
                            <div className="mgcp-tendrow" style={{ marginTop: 10 }}>
                              <div className="mgcp-tendlbl">Test pull</div>
                              <div className="mgcp-chips">
                                <input type="number" min={1} max={200} value={testPullN}
                                  onChange={(e) => setTestPullN(Math.max(1, Math.min(200, Number(e.target.value) || 1)))}
                                  className="mgcp-taskinput" style={{ width: 60 }} />
                                <ActionChip spec={actionSpec("test-pull")} label="Fetch N recent"
                                  onRun={() => runAction("test-pull", testPullN)} />
                              </div>
                            </div>
                          </div>
                        </div>
                        </>
                        )}

                        {/* ---- The ledger: run history + the standing order ----
                            Control Panel.dc.html:157-181 (heartLedger). Rows are the REAL
                            jobs.jsonl paper trail (type:"panel"), the standing-order line
                            is the real schedule.json, and "Never run here:" lists the safe
                            actions with no recorded run yet -- each a live run chip, per
                            the DC's own onRun handlers on those chips. */}
                        {heart === "ledger" && (
                          <div className="mgcp-ledger">
                            {schedule && (
                              <div className="mgcp-standing">
                                <b className="mgcp-standing-lab"><Icon name="timer" /> Standing order</b>
                                <span className="mgcp-standing-body">
                                  run <b>{(summary.all_actions || summary.actions || []).find((a) => a.action === schedule.action)?.label || schedule.action}</b>
                                  {" every "}
                                  {isLocal ? (
                                    <select className="mgcp-standing-sel" value={schedule.interval_hours || 6}
                                      onChange={async (e) => {
                                        const d = await saveSchedule({ interval_hours: Number(e.target.value) });
                                        setSchedMsg(d.error ? errLine(d.error) : "");
                                      }}>
                                      {[1, 3, 6, 12, 24].map((h) => <option key={h} value={h}>{h} hour{h > 1 ? "s" : ""}</option>)}
                                    </select>
                                  ) : (
                                    <b>{schedule.interval_hours || 6} hours</b>
                                  )}
                                  {" — "}
                                  {isLocal ? (
                                    <button type="button" className={"mgcp-standing-toggle" + (schedule.enabled ? " on" : "")}
                                      onClick={async () => {
                                        const d = await saveSchedule({ enabled: !schedule.enabled });
                                        setSchedMsg(d.error ? errLine(d.error) : "");
                                      }}>{schedule.enabled ? "on" : "off"}</button>
                                  ) : (
                                    <b className={schedule.enabled ? "ok" : ""}>{schedule.enabled ? "on" : "off"}</b>
                                  )}
                                  {" · "}{schedule.workers || 4} workers
                                </span>
                                <span className="mgcp-standing-next">
                                  {schedule.enabled && schedule.last_run
                                    ? (() => {
                                        const left = (schedule.last_run + (schedule.interval_hours || 6) * 3600) - Date.now() / 1000;
                                        if (left <= 0) return "due now";
                                        return "next in " + Math.floor(left / 3600) + "h " + Math.floor((left % 3600) / 60) + "m";
                                      })()
                                    : schedule.enabled ? "next: on schedule" : ""}
                                </span>
                              </div>
                            )}
                            {schedMsg && <div className="mgcp-tilenote"><MsgLine m={schedMsg} /></div>}
                            {panelHistory.length === 0 && (
                              <div className="mgcp-ledger-empty">
                                No maintenance runs recorded yet — jobs land here as they finish.
                              </div>
                            )}
                            {panelHistory.slice(0, 20).map((j) => {
                              const res = ledgerResult(j);
                              return (
                                <div className="mgcp-ledgerrow" key={j.job_id}>
                                  <span className="mgcp-ledger-when">{fmtWhen(j.ts)}</span>
                                  <b className="mgcp-ledger-name">{j.label || j.action || j.job_id}</b>
                                  <span className={"mgcp-ledger-result" + (res.good ? " ok" : "")}>{res.text}</span>
                                  <span className="mgcp-ledger-spacer" />
                                  {/* Safe actions only: a destructive re-run belongs to the
                                      pipelines chips, whose arm-then-confirm UI is the real
                                      guard -- a bare link here would invisibly half-arm it. */}
                                  {j.action && actionSpec(j.action) && !actionSpec(j.action).destructive && !running && (
                                    <button type="button" className="mgcp-run"
                                      onClick={() => runAction(j.action)}>↻ run again</button>
                                  )}
                                </div>
                              );
                            })}
                            {(() => {
                              const never = (summary.actions || []).filter(
                                (a) => !a.destructive && !lastByAction[a.action]);
                              return never.length > 0 && (
                                <div className="mgcp-neverrun">
                                  Never run here:
                                  {never.map((a) => (
                                    <button type="button" className="mgcp-neverchip" key={a.action}
                                      onClick={() => runAction(a.action)}>{a.label}</button>
                                  ))}
                                </div>
                              );
                            })()}
                          </div>
                        )}
                        {!isLocal && (
                          <div className="mgcp-footnote">
                            <span><Icon name="lock" /> destructive stages: serving machine only</span>
                          </div>
                        )}
                      </>
                    ) : (
                      <JobRunning running={running} progress={progress} log={log}
                        actions={summary.actions} onStop={stopJob} />
                    )}
                    {jobError && <div className="mgcp-runerr">{jobError}</div>}
                  </div>

                  <div className="mgcp-tiles">
                    <div className="mgcp-tile mgcp-tile4">
                      <div className="mgcp-mkick">Recover a task by ID</div>
                      <div className="mgcp-taskrow">
                        <input className="mgcp-taskinput" value={taskId} placeholder="task or media id…"
                          onChange={(e) => setTaskId(e.target.value)}
                          onKeyDown={(e) => { if (e.key === "Enter") importTask(); }} />
                        <button type="button" className="mgcp-chip" onClick={importTask}><Icon name="download" /> Import</button>
                      </div>
                      <div className={"mgcp-tilenote" + (taskState === "running" ? " busy" : taskState?.done ? " ok" : "")}>
                        {taskState === "running" ? "⟳ resolving the task on PixAI…"
                          : taskState?.done ? (taskState.already
                            ? "✓ already in your library — nothing new to fetch"
                            : "✓ imported — " + taskState.saved + " added to the catalog")
                          : taskState?.error ? <><Icon name="warning" /> {taskState.error}</>
                          : "spends nothing — edits and Favorites strays Sync misses"}
                      </div>
                    </div>

                    <div className="mgcp-tile mgcp-tile2 click" onClick={() => setSubOverlay("trash")}>
                      <div className="mgcp-mkick">Trash</div>
                      <div className="mgcp-tilebig">{summary.trash_count.toLocaleString()}</div>
                      <button type="button" className="mgcp-smallchip">Open…</button>
                    </div>

                    <div className="mgcp-tile mgcp-tile3 click" onClick={() => setSubOverlay("users")}>
                      <div className="mgcp-mkick">Accounts</div>
                      <div className="mgcp-tilesmall">
                        {(summary.web_users || []).map((u) => u.username).join(" · ") || "none yet"}
                      </div>
                      <button type="button" className="mgcp-smallchip">Manage…</button>
                    </div>

                    {/* PixAI account (cards · coupons · credit ledger) -- named "PixAI
                        account" to avoid colliding with the local-users "Accounts" tile
                        above. Read-only launcher (Account-detail design, drift §37). */}
                    <div className="mgcp-tile mgcp-tile3 click" onClick={() => setSubOverlay("account")}>
                      <div className="mgcp-mkick">PixAI account</div>
                      <div className="mgcp-tilesmall">
                        {credits} credits{cards != null ? " · " + cards + " free cards on hand" : ""}
                      </div>
                      <button type="button" className="mgcp-smallchip">Open…</button>
                    </div>

                    <MirrorTile csrf={summary.csrf} homeNet={!!summary.home_network} />

                    <div className="mgcp-tile mgcp-tile3">
                      <div className="mgcp-mkick">Catalog &amp; files</div>
                      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginTop: 8 }}>
                        <a className="mgcp-smallchip" href="/export-csv" style={{ textDecoration: "none" }}><Icon name="download" /> Download catalog (CSV)</a>
                        <a className="mgcp-smallchip" href="/export-curation" style={{ textDecoration: "none" }}
                          title="Ratings, collections and their order, smart collections, tags, marks and notes, as one file. It goes back in with --import-curation."><Icon name="download" /> Download curation (JSON)</a>
                        {isLocal && (
                          <button type="button" className="mgcp-smallchip" onClick={openLibPicker}>library folder…</button>
                        )}
                      </div>
                      {libOpen ? (
                        <div style={{ marginTop: 8, display: "flex", flexDirection: "column", gap: 6 }}>
                          <input value={libInput} onChange={(e) => { setLibInput(e.target.value); setLibNeedsCreate(null); setLibMsg(""); }}
                            placeholder={libInfo?.default || "absolute path"} disabled={libBusy}
                            style={{ fontFamily: "ui-monospace, Menlo, monospace", fontSize: 11, background: "var(--base)",
                              border: "1px solid var(--surface1)", borderRadius: "var(--radius-control)", color: "var(--text)", padding: "5px 8px" }} />
                          <div style={{ display: "flex", gap: 6 }}>
                            <button type="button" className="mgcp-smallchip" disabled={libBusy}
                              onClick={() => saveLibPath(!!libNeedsCreate)}>
                              {libNeedsCreate ? "Create + Save" : "Save"}
                            </button>
                            <button type="button" className="mgcp-smallchip" onClick={() => setLibOpen(false)}>Cancel</button>
                          </div>
                          {libNeedsCreate && <div style={{ fontSize: 10.5, color: "var(--peach)" }}>Doesn't exist yet — Create + Save makes it.</div>}
                          {libMsg && <div style={{ fontSize: 10.5, color: lineIsErr(libMsg) ? "var(--red)" : "var(--emerald)" }}><MsgLine m={libMsg} /></div>}
                        </div>
                      ) : (
                        isLocal && <div className="mgcp-ver" style={{ marginTop: "auto" }}>{summary.out_dir}</div>
                      )}
                    </div>

                    {/* Display preferences for THIS browser (2026-09-04). Placed here, at
                        the foot of the tile grid beside Catalog & files, because it is a
                        machine-local setting rather than a library one -- and span 4
                        completes that row exactly (3 + 4 + 5 with Branding unlocked). */}
                    <BlurToggleTile />

                    {/* Control Panel.dc.html:250-286 -- once Branding is unlocked, the
                        mark/skins pickers LEAVE Maintenance: one pointer tile replaces
                        them ("moved out on unlock"). Pre-unlock, the inline pickers are
                        the only home those controls have. */}
                    {brandingUnlocked ? (
                      <BrandingPointerTile state={beat.tile} onOpen={() => setTab("brand")} />
                    ) : (
                      <div className="mgcp-tile mgcp-tile7" style={{ gridColumn: "span 12" }}>
                        <IdentityStrip summary={summary} onSaved={fetchSummary}
                          skins={skins} activeSkin={activeSkin} onPickSkin={pickSkin}
                          achievements={achievements} />
                      </div>
                    )}
                  </div>
                </>
              )}

              {tab === "tidy" && (
                <TidyTab isLocal={isLocal} actionSpec={actionSpec} runAction={runAction}
                  runFind={runFind} confirmArm={confirmArm} dedupDone={dedupDone}
                  organizeRes={organizeRes} running={running} progress={progress} log={log}
                  jobResult={jobResult} setJobResult={setJobResult} jobError={jobError}
                  stopJob={stopJob} actions={summary.actions} changed={reviewChanged}
                  emptyReady={emptyReady} clearEmptyReady={clearEmptyReady}
                  onOpenReview={() => setSubOverlay("duprev")} onOpenDetails={onOpenDetails} />
              )}

              {tab === "brand" && brandingUnlocked && (
                <BrandingTab summary={summary} onSaved={fetchSummary} isLocal={isLocal}
                  skins={skins} activeSkin={activeSkin} onPickSkin={pickSkin} achievements={achievements} />
              )}
            </div>
          </div>
        </div>
      </div>

      {subOverlay === "users" && (
        <UsersSubOverlay summary={summary} isLocal={isLocal} onClose={() => setSubOverlay(null)} onChanged={fetchSummary} />
      )}
      {subOverlay === "trash" && (
        <TrashSubOverlay isLocal={isLocal} onClose={() => setSubOverlay(null)} />
      )}
      {subOverlay === "account" && (
        <AccountSubOverlay onClose={() => setSubOverlay(null)} />
      )}
      {/* Tidy's Review: the one Duplicate Review, on the Panel's sub-layer rung. Its keep /
          move-to-_duplicates/ / Undo rules are its own, unchanged (useDuplicateReview.js). */}
      {subOverlay === "duprev" && (
        <DuplicateReviewOverlay stacked backLabel="Tidy" boot={boot}
          onClose={() => setSubOverlay(null)}
          onResolved={() => { setReviewChanged((n) => n + 1); if (onLibraryChanged) onLibraryChanged(); }} />
      )}
      {power && (
        <PowerModal mode={power} phase={powerPhase} error={powerErr} onClose={closePower} />
      )}
      {updOpen && update && (
        <UpdateModal update={update} target={updTarget} phase={updPhase} refusal={updRefusal}
          steps={updSteps} onApply={applyUpdate} onClose={closeUpdate} />
      )}
    </>
  );
}

/* Maintenance's post-unlock pointer tile (Control Panel.dc.html:284) and the Branding beat's
   first half: while the beat plays, the old tile's contents ("ghost", drawn as the handoff
   draws them) cross-fade out over this one fading in, 0.4 s. `state`: "hold" (drawn, invisible,
   until the account has answered), "in" (the cross-fade), "rest" (as it ships). */
function BrandingPointerTile({ state, onOpen }) {
  return (
    <div className={"mgcp-tile mgcp-tile5" + (state === "hold" ? " mgcp-tile-hold" : state === "in" ? " mgcp-tile-in" : "")}>
      <div className="mgcp-mkick">Branding &amp; skins</div>
      <div className="mgcp-tilesmall">
        Marks, animation, launcher icon, skins and banners now live in
        their own <b style={{ color: "var(--text)" }}>✦ Branding</b> tab.
      </div>
      <button type="button" className="mgcp-openbrandbtn" onClick={onOpen}>
        Open Branding ▸
      </button>
      {state === "in" ? (
        <div className="mgcp-tileghost" aria-hidden="true">
          <div className="mgcp-mkick">Branding</div>
          <div className="mgcp-tilesmall">mark · animation ▾ · launcher icon</div>
        </div>
      ) : null}
    </div>
  );
}

function tabStyle(on) {
  return {
    fontSize: 13.5, padding: "8px 18px", borderRadius: "var(--radius-control)", cursor: "pointer",
    color: on ? "var(--text)" : "var(--subtext)",
    border: "1px solid " + (on ? "var(--surface1)" : "transparent"),
    background: on ? "var(--surface0)" : "transparent",
    fontWeight: on ? 600 : 400, fontFamily: "inherit",
  };
}

/* ActionChip and the running job's view live in JobConsole.jsx, shared with the Tidy tab;
   ActionChip stays exported from here for ControlMobile.jsx. */
export { ActionChip };

const SKIN_SW = {
  moonglade: ["#0c0a1c", "#b692e6", "#4fc99a", "#d4af37"],
  nightfallen: ["#0a0713", "#a678f0", "#7f6fe0", "#d9b3ff"],
  moonlit: ["#0b1018", "#8fb8e8", "#68d5e0", "#cfe1f5"],
  ember: ["#160c0c", "#e8935f", "#e0a94b", "#ffcf7a"],
  verdant: ["#0a1410", "#5fd39a", "#4fc99a", "#c8e6a8"],
};

/* THE FIVE SKIN SWATCHES, one entry each, exactly as the Identity Chrome handoff draws
   them (Identity Chrome Handoff.dc.html C3, the SKIN row -- and the live sample beside it,
   which is moonglade's own pair).

   Every stop is a real skin colour: the left one is that skin's --accent, and the right one
   is the highlight THAT skin ends on -- which is not one field across the five. Moonlit,
   ember and verdant end on their --gold; moonglade ends on its --emerald; nightfallen ends
   on the deep plum the whole palette was sampled from. No single derivation produces all
   five, which is exactly why the old one-rule version (accent -> gold) painted moonglade
   and nightfallen differently from the design on screen.

   The plum is NOT a new colour and NOT off-palette: it is --purple-deep (#33236d), on
   :root in design-tokens.css since the palette was sampled from the violet armour
   reference, and no skin overrides it -- so var() resolves to the same plum on every
   swatch whatever skin is applied, which is what a fixed swatch needs. The other four
   pairs stay literal for the same reason SKIN_VARS below is literal: each swatch must
   paint in ITS OWN skin's colours, and those vars only exist under that skin's own
   html[data-skin] block, so the cascade cannot hand them over. */
const SKIN_SWATCH = {
  moonglade:   ["#b692e6", "#4fc99a"],              // accent -> emerald
  nightfallen: ["#a678f0", "var(--purple-deep)"],   // accent -> the :root plum, #33236d
  moonlit:     ["#8fb8e8", "#cfe1f5"],              // accent -> gold
  ember:       ["#e8935f", "#ffcf7a"],              // accent -> gold
  verdant:     ["#5fd39a", "#c8e6a8"],              // accent -> gold
};
const skinSwatchGrad = (id) => {
  const g = SKIN_SWATCH[id] || SKIN_SWATCH.moonglade;
  return "linear-gradient(135deg, " + g[0] + ", " + g[1] + ")";
};

/* A MARK, DRAWN AS ITSELF (owner's G2 ruling, Glyph Ledger 2026-09-05: "Why is the actual
   mark not the mark button?").

   Every mark-pick button in the app -- both rows in the Identity strip, the big row in the
   Branding tab, and the phone's Branding card (ControlMobile.jsx imports this) -- renders
   THIS, so a button always shows the thing it picks.

   WHAT WAS WRONG. Two different failures wore the same look. The phone's row never looked
   at the art at all: it drew a moon for the mark whose id is "logo" and a diamond for
   every other one, so five different marks were five identical tiles. Desktop rendered the
   image, but
   its error handler was `e.currentTarget.remove()` -- so a mark whose file 404s left an
   EMPTY button, because the fallback glyph sits in the branch the ternary already didn't
   take. (list_marks() in moonglade_gallery.py only lists a mark whose art exists on this
   machine, so `png` is normally there; a stale catalog or a half-written container is how
   you reach the other case.)

   WHAT IT DOES NOW. The art, or an honest empty tile -- the dashed placeholder this panel
   already uses for "nothing here yet" (.mgcp-markbig.locked, the upload tile). Never a
   stand-in glyph that looks like some other mark's art. `broken` is state rather than a DOM
   removal so React owns the swap and a later re-render can't resurrect a dead <img>. */
export function MarkArt({ mark }) {
  const [broken, setBroken] = useState(false);
  const url = mark && mark.png;
  useEffect(() => { setBroken(false); }, [url]);
  if (!url || broken) return <span className="mgcp-marknoart" aria-hidden="true" />;
  return <img src={url} alt="" onError={() => setBroken(true)} />;
}

/* THE IDENTITY STRIP -- what a locked install gets instead of nothing (Identity Chrome
   handoff C3, and the 2026-07-27 three-layers design behind it, #50).

   Before "Under the Hood" is earned there is no Branding tab, and what stood here was a
   lone Skins row: the mark -- the single most visible piece of the app's identity, and one
   /api/branding has always let any logged-in session change -- was simply not offered
   until an achievement landed. One strip now ships by default with BOTH, plus a sample
   that paints them together, because a mark and a skin are judged as a pair and were being
   chosen apart.

   Nothing here is a new capability: the mark row POSTs the same /api/branding the Branding
   tab's own picker does, and the skins come from the same roster with the same earned
   flags. What is gated stays gated, in the SAME masking idiom the skin cards already use
   -- a gold lock icon, named on hover, not clickable, never hidden. Post-unlock this strip is
   replaced (not supplemented) by the "Branding & skins" pointer tile above, so the full
   tab is the one home for all of it. */
function IdentityStrip({ summary, onSaved, skins, activeSkin, onPickSkin, achievements }) {
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const marks = (summary.branding && summary.branding.marks) || [];
  const curId = summary.branding && summary.branding.mark;
  const cur = marks.find((m) => m.id === curId) || marks[0] || null;
  // The one real gated mark this app has: the custom upload, behind The Great Library.
  // Everything in `marks` is free (list_marks has no other gate) -- so the strip masks
  // exactly what is masked, rather than inventing locked tiles to fill the row.
  const greatLibrary = (achievements?.achievements || []).some(
    (a) => a.id === "the-great-library" && a.earned
  );
  const customMark = marks.find((m) => m.kind === "upload") || null;
  /* Swatch gradient: SKIN_SWATCH above, the handoff's own five pairs, one entry per skin.
     (This used to derive all five from one accent->gold rule and disclose that two of them
     -- moonglade and nightfallen -- therefore came out different from the design on screen,
     on the grounds that the plum nightfallen ends on "appears in no token table at all".
     It does: --purple-deep, on :root. There was no colour to invent and no rule worth
     keeping; all five now paint what the design draws.) */
  const skinGrad = skinSwatchGrad(activeSkin);

  const pickMark = async (id) => {
    if (busy) return;
    setBusy(true); setErr("");
    const d = await apiPost("/api/branding", { mark: id });
    setBusy(false);
    if (d.error) { setErr(errLine(d.error)); return; }
    onSaved();
  };
  const pickSkinHere = async (sk) => {
    if (!sk.earned || busy) return;
    setErr("");
    const d = await onPickSkin(sk.id);
    if (d && d.error) setErr(errLine(sk.name + ": " + d.error));
  };

  return (
    <>
      <div className="mgcp-mkick">Identity</div>
      <div className="mgcp-idstrip">
        <div className="mgcp-idrows">
          <div className="mgcp-idrow">
            <span className="mgcp-idlab">Mark</span>
            {marks.map((m) => (
              <button type="button" key={m.id} disabled={busy || m.earned === false}
                className={"mgcp-idmark" + (m.id === curId ? " on" : "")
                  + (m.earned === false ? " gatedmark" : "")}
                onClick={() => m.earned !== false && pickMark(m.id)}
                title={m.earned === false
                  ? (m.label || m.id) + " — unlocks with " + (m.unlock_name || "an achievement")
                  : (m.label || m.id)}>
                <MarkArt mark={m} />
              </button>
            ))}
            {!greatLibrary && !customMark && (
              <span className="mgcp-idmark locked"
                title="A mark of your own — unlocks with The Great Library"><Icon name="lock" /></span>
            )}
          </div>
          <div className="mgcp-idrow">
            <span className="mgcp-idlab">Skin</span>
            {skins.map((sk) => {
              return (
                <button type="button" key={sk.id}
                  className={"mgcp-idskin" + (sk.id === activeSkin ? " on" : "") + (sk.earned ? "" : " locked")}
                  style={{ background: skinSwatchGrad(sk.id) }}
                  onClick={() => pickSkinHere(sk)}
                  title={sk.earned ? sk.name : sk.name + " — locked: " + (sk.unlock || "locked")}>
                  {!sk.earned && <span className="mgcp-idlock" aria-hidden="true"><Icon name="lock" /></span>}
                </button>
              );
            })}
          </div>
          <div className="mgcp-idnote"><Icon name="lock" /> more of both unlock with achievements — masked here, named on hover</div>
          {err && <div className="mgcp-usererr"><MsgLine m={err} /></div>}
        </div>
        {/* The pairing, judged together: this repaints on either row's click. */}
        <div className="mgcp-idsample">
          <span className="mgcp-idsample-chip" style={{ background: skinGrad }}>
            <MarkArt mark={cur} />
          </span>
          <span className="mgcp-idsample-cap">Live sample</span>
        </div>
      </div>
    </>
  );
}

export function SkinsRow({ skins, active, onPick }) {
  // Local, not lifted: the achievements fetch is a mount-time snapshot (see the "picking
  // a skin never refreshes achievements" gap noted in docs/DECISIONS.md), so a card this
  // client still believes is unlocked can get a real 403 "skin locked" back from the
  // server -- that refusal must be visible right on the card that was clicked, not
  // silently dropped.
  const [err, setErr] = useState("");
  const pick = async (sk) => {
    if (!sk.earned) return;
    setErr("");
    const d = await onPick(sk.id);
    if (d && d.error) setErr(sk.id + ": " + d.error);
  };
  return (
    <div className="mgcp-skinsrow-wrap">
      <div className="mgcp-skinsrow">
        {skins.map((sk) => {
          const sw = SKIN_SW[sk.id] || SKIN_SW.moonglade;
          const on = sk.id === active;
          return (
            <div key={sk.id}
              className={"mgcp-skincard" + (on ? " on" : "") + (!sk.earned ? " locked" : "")}
              onClick={() => pick(sk)}>
              <div className="mgcp-swrow">{sw.map((c, i) => <i key={i} style={{ background: c }} />)}</div>
              <div className="mgcp-skinname">{sk.name}{on ? " ✓" : ""}</div>
              <div className="mgcp-skindesc">{sk.desc}</div>
              {!sk.earned && <div className="mgcp-skinlock"><Icon name="lock" /> locked</div>}
              {!sk.earned && sk.unlock && <div className="mgcp-skinunlock">{sk.unlock}</div>}
            </div>
          );
        })}
      </div>
      {err && <div className="mgcp-usererr" style={{ marginTop: 6 }}><Icon name="warning" /> {err}</div>}
    </div>
  );
}

// One Banner slot (banner_main / banner_login) -- Control Panel.dc.html's slot editor
// (lines 291-315), scoped to just these 2 real slots (mascots/rewards are permanently
// excluded from Branding, 2026-08-05 owner correction; Icons & marks already has its own
// working picker above and isn't refit into this pattern). Reuses the Phase 1 backend
// routes shipped 2026-08-05 (add_slot_asset/set_slot_crop/set_slot_active) verbatim --
// no backend change in this pass. "From the gallery…" and the rotating-source chip are
// deliberately not built here (the former needs wiring into PickerHost, the latter is an
// owner-deferred feature pending the SQLite-bundle work) -- disclosed below, not silently
// dropped.
/* The three banner slots, in the DC's own pill order (Control Panel.dc.html:566-573,
   BANNER_IDX = [1, 2, 5]). spec strings verbatim from the SLOTS array. */
const BANNER_SLOTS = [
  { slot: "banner_main", icon: "image", name: "Banner — main", title: "Banner — main",
    spec: "1920 × 480 · 4:1 · subject-left", ratio: "4 / 1",
    ph: "your banner art — cropped live, subject-left honored" },
  { slot: "banner_login", icon: "key", name: "Banner — login", title: "Banner — login",
    spec: "1920 × 480 · 4:1", ratio: "4 / 1",
    ph: "the login banner — same canvas, quieter mood" },
  { slot: "banner_loom", icon: "film", name: "Banner — Loom", title: "Banner — Loom",
    spec: "1920 × 160 · 12:1 · workspace strip", ratio: "12 / 1",
    ph: "the Loom workspace banner — wide and low" },
];

/* Per-skin var subset for the live sample frame (Control Panel.dc.html:354-370): the
   sample repaints under the SELECTED card's palette, which may not be the applied skin,
   so the html[data-skin] cascade can't paint it -- these are the same literal values as
   static/design-tokens.css's html[data-skin=...] blocks (source of truth:
   moonglade_gallery.DESIGN_TOKENS_CSS; sync-pinned there, spot-check here on drift). */
const SKIN_VARS = {
  moonglade:   { mantle: "#0a0818", surface0: "#211f3a", surface1: "#3a3460", text: "#d6d2e2", subtext: "#9a93ab", overlay0: "#6a6088", accent: "#b692e6", mauve: "#c4a6f0", emerald: "#4fc99a" },
  nightfallen: { mantle: "#080610", surface0: "#241a3f", surface1: "#3c2b63", text: "#e7ddff", subtext: "#a493c9", overlay0: "#7a6aa6", accent: "#a678f0", mauve: "#d3b6ff", emerald: "#7f6fe0" },
  moonlit:     { mantle: "#080d15", surface0: "#1c2735", surface1: "#334358", text: "#e6eefb", subtext: "#93a6bd", overlay0: "#6f8298", accent: "#8fb8e8", mauve: "#c6dbf7", emerald: "#68d5e0" },
  ember:       { mantle: "#120909", surface0: "#33201c", surface1: "#5a352c", text: "#fbe6df", subtext: "#c79b8d", overlay0: "#a5786a", accent: "#e8935f", mauve: "#f3c3a5", emerald: "#e0a94b" },
  verdant:     { mantle: "#08110d", surface0: "#173026", surface1: "#2a5140", text: "#e2f5ea", subtext: "#93bda6", overlay0: "#6f9d84", accent: "#5fd39a", mauve: "#a5f3cf", emerald: "#4fc99a" },
};

function MarksSection({
  summary, busy, msg, pickMark, pickAnim, setShortcut, isLocal,
  greatLibrary, uploadCustomMark, removeCustomMark, saveTuning,
}) {
  const marks = summary.branding.marks || [];
  const anims = summary.branding.anims || [];
  const cur = marks.find((m) => m.id === summary.branding.mark) || null;
  // The Desktop shortcut is a Windows one; the server says whether it can make it.
  const canShortcut = summary.branding.launcher_shortcut !== false;
  const anim = summary.branding.anim || "classic";
  // The four animation settings (the workshop's "there should be a speed and size
  // slider" ask, plus glow's own colour/direction pair). `local` mirrors the server
  // ONLY while a control is being dragged -- the same read-through the banner-crop
  // sliders use, for the same reason: the preview has to track the thumb with no
  // network in the loop, and the commit happens on release.
  const [local, setLocal] = useState(null);
  const saved = {
    anim_speed: Number(summary.branding.anim_speed ?? 1),
    anim_scale: Number(summary.branding.anim_scale ?? 1),
    glow_color: summary.branding.glow_color || "#94e2d5",
    glow_angle: Number(summary.branding.glow_angle ?? 0),
  };
  const tune = local || saved;
  useEffect(() => { setLocal(null); }, [
    summary.branding.anim_speed, summary.branding.anim_scale,
    summary.branding.glow_color, summary.branding.glow_angle]);
  const commit = (patch) => { setLocal(null); saveTuning(patch); };
  const tuneSlider = (label, key, min, max, step, fmt) => (
    <div className="mgcp-sliderrow">
      <div className="mgcp-sliderhead">
        <span>{label}</span>
        <span className="mgcp-sliderval">{fmt(tune[key])}</span>
      </div>
      <input type="range" min={min} max={max} step={step} value={tune[key]} disabled={busy}
        onChange={(e) => setLocal({ ...tune, [key]: +e.target.value })}
        onPointerUp={() => local && commit({ [key]: tune[key] })}
        onKeyUp={(e) => {
          if (local && (e.key.startsWith("Arrow") || e.key === "Home" || e.key === "End")) {
            commit({ [key]: tune[key] });
          }
        }} />
    </div>
  );
  // handoff-2026-08-09-branding-integration.md's 6th tile: locked pre-unlock,
  // an upload tile once earned, then the uploaded mark itself (already present
  // in `marks` -- list_marks() has no separate "custom" concept, it's just
  // another kind:"upload" entry, so it renders via the normal map() below like
  // any other mark; this only covers the two states before that exists).
  const customMark = marks.find((m) => m.kind === "upload") || null;
  return (
    <div className="mgcp-brandsec">
      <h3 className="mgcp-brandh">Icons, marks &amp; animation</h3>
      <div className="mgcp-markprevrow">
        {/* DC:396 -- the 168px live preview, now rendering the REAL header component
            (MarkAnimated) rather than a second copy of the mark's markup. It used to
            claim it was "Strip.jsx:74's exact markup"; Strip has been gone for a
            while and the header had moved on, so the preview was quietly showing a
            different thing from the header it previewed. One component, one truth --
            and it is what lets moondust (a canvas) preview at all.
            It renders the LIVE panel values, so dragging a slider below animates
            here immediately, before anything is saved. */}
        <div className="mgcp-markprevbox">
          <MarkAnimated size={96} anim={anim}
            url={(cur && cur.png) || "/branding/logo.png"}
            speed={tune.anim_speed} scale={tune.anim_scale}
            glowColor={tune.glow_color} glowAngle={tune.glow_angle} />
        </div>
        <div className="mgcp-markprevside">
          <div className="mgcp-markprevcap">Shown at 44px · animated live</div>
          <div className="mgcp-marksbig">
            {marks.map((m) => {
              const on = m.id === summary.branding.mark;
              const locked = m.earned === false;
              return (
                <button type="button" key={m.id}
                  className={"mgcp-markbig" + (on ? " on" : "") + (locked ? " gatedmark" : "")}
                  onClick={() => !locked && pickMark(m.id)} disabled={busy || locked}
                  title={locked
                    ? (m.label || m.id) + " — unlocks with " + (m.unlock_name || "an achievement")
                    : (m.label || m.id)}>
                  <MarkArt mark={m} />
                  {on && <span className="mgcp-markbig-check">✓</span>}
                  {locked && <span className="mgcp-markbig-lock"><Icon name="lock" /></span>}
                </button>
              );
            })}
            {/* handoff-2026-08-09-branding-integration.md: 6th tile, gated to
                the-great-library. Locked placeholder pre-unlock; an upload
                tile once earned (only while no custom mark exists yet -- once
                uploaded it's just another entry in `marks` above). */}
            {!greatLibrary && !customMark && (
              <button type="button" className="mgcp-markbig locked" disabled
                title="The Great Library — unlocks a custom mark of your own">
                <Icon name="lock" />
              </button>
            )}
            {greatLibrary && !customMark && (
              <label className="mgcp-markbig upload" title="Upload a custom mark">
                <Icon name="upload" />
                <input type="file" accept="image/*" disabled={busy} style={{ display: "none" }}
                  onChange={(e) => { uploadCustomMark(e.target.files[0]); e.target.value = ""; }} />
              </label>
            )}
          </div>
          {greatLibrary && (
            <div className="mgcp-tilesmall" style={{ marginTop: 2 }}>
              PNG · square (1:1) · 256px or larger — shown at 44px
            </div>
          )}
          {customMark && (
            <div className="mgcp-markreplace">
              <label className="mgcp-chip mgcp-slotcard-uploadchip">
                ↻ Replace…
                <input type="file" accept="image/*" disabled={busy} style={{ display: "none" }}
                  onChange={(e) => { uploadCustomMark(e.target.files[0]); e.target.value = ""; }} />
              </label>
              <button type="button" className="mgcp-chip" disabled={busy}
                onClick={() => removeCustomMark(customMark.id)}>
                ✕ Remove
              </button>
            </div>
          )}
        </div>
      </div>
      {/* Identity Chrome handoff C1: the type pairing sits UNDER THE MARKS ROW, inside the
          Branding tab, behind the same unlock -- one tap sets both faces. */}
      <FontsRow />
      <div className="mgcp-mkick">Animation</div>
      <div className="mgcp-animchips">
        {anims.map((a) => (
          <button type="button" key={a}
            className={"mgcp-animchip" + (a === summary.branding.anim ? " on" : "")}
            onClick={() => pickAnim(a)} disabled={busy}>
            {a.charAt(0).toUpperCase() + a.slice(1)}
          </button>
        ))}
      </div>
      {/* The workshop's structural ask, made real: one speed multiplier and one size
          multiplier over the whole roster (every treatment's durations and offsets are
          written against them), plus glow's own colour and direction. Same grammar as
          the banner-crop sliders below -- live while dragging, saved on release. */}
      <div className="mgcp-sliderbox">
        {tuneSlider("Animation speed", "anim_speed", 0.25, 3, 0.05,
          (v) => Number(v).toFixed(2) + "×")}
        {tuneSlider("Animation size", "anim_scale", 0.5, 2, 0.05,
          (v) => Number(v).toFixed(2) + "×")}
      </div>
      {/* Colour + direction belong to GLOW alone (the owner's round-2 note on it), so
          they appear only while glow is the pick rather than sitting inert beside every
          other treatment. Direction 0 is a centred bloom; any angle pushes its origin
          out along that bearing. */}
      {anim === "glow" && (
        <div className="mgcp-sliderbox">
          <div className="mgcp-sliderrow">
            <div className="mgcp-sliderhead">
              <span>Glow colour</span>
              <span className="mgcp-sliderval">{tune.glow_color}</span>
            </div>
            <input type="color" className="mgcp-glowcolor" value={tune.glow_color}
              disabled={busy}
              onChange={(e) => setLocal({ ...tune, glow_color: e.target.value })}
              onBlur={() => local && commit({ glow_color: tune.glow_color })} />
          </div>
          {tuneSlider("Glow direction", "glow_angle", 0, 360, 5,
            (v) => (Number(v) ? Number(v) + "°" : "centred"))}
        </div>
      )}
      {isLocal && (
        <>
          <div className="mgcp-tilesmall" style={{ marginTop: 4 }}>
            {canShortcut ? "The selected mark doubles as this machine's app launcher and browser-tab icon."
              : "The selected mark doubles as the browser-tab icon."}
          </div>
          {canShortcut ? (
            <button type="button" className="mgcp-launcherbtn" onClick={setShortcut} disabled={busy}>
              Set {cur ? (cur.label || cur.id) : "mark"} as launcher
            </button>
          ) : null}
        </>
      )}
      {msg && <div className="mgcp-tilenote"><MsgLine m={msg} /></div>}
    </div>
  );
}

/* THE TYPE PAIRING (Identity Chrome handoff C1) -- five curated System+Hero pairs, one tap
   sets both faces. Every stack is made of faces already on the machine: nothing downloads,
   nothing is served, and each pairing IS its own fallback list. See lib/fonts.js for the
   set (deliberately provisional -- the owner picked 1a as "a start") and for the storage /
   pre-paint mechanics (which are not).

   Local state, no fetch, no save button: this is a per-DEVICE preference in localStorage,
   exactly like the blur switch below, so a click is the whole transaction. The preview
   underneath renders in the CHOSEN pair rather than describing it -- and because the pick
   also applies app-wide immediately, the panel around it re-dresses at the same moment. */
function FontsRow() {
  const [pairId, setPairId] = useState(() => (readPairing() || pairingById(DEFAULT_PAIRING_ID)).id);
  const cur = pairingById(pairId) || pairingById(DEFAULT_PAIRING_ID);
  const pick = (id) => setPairId(setPairing(id).id);
  return (
    <>
      <div className="mgcp-mkick">Type</div>
      <div className="mgcp-fontrow">
        {PAIRINGS.map((p) => (
          <button type="button" key={p.id}
            className={"mgcp-fontcard" + (p.id === pairId ? " on" : "")}
            onClick={() => pick(p.id)} title={p.name + " — " + p.sub}>
            <span className="mgcp-fontag" style={{ fontFamily: p.hero }}>Ag</span>
            <span className="mgcp-fontnm">{p.name}</span>
            <span className="mgcp-fontsub">{p.sub}</span>
          </button>
        ))}
      </div>
      <div className="mgcp-fontprev">
        <div className="mgcp-fontprev-hero">The Athenaeum keeps the receipts</div>
        <div className="mgcp-fontprev-body">
          Body and controls render in the System face.{" "}
          1,024 images · 4 runs · the mirror does the waiting.{" "}
          <b>Bold weights</b> and <span className="mgcp-fontprev-mono">mono kickers</span> are unaffected.
        </div>
      </div>
      <div className="mgcp-tilesmall">
        Both faces come from your own machine — nothing is downloaded, and a face this
        computer doesn't have falls back inside the same pair. Remembered per device, like
        the skin.
      </div>
    </>
  );
}

function SkinsSection({ skins, activeSkin, onPickSkin }) {
  // The sample previews the SELECTED card (hover-free: last clicked), which is also the
  // applied skin -- picking a card both applies it and repaints the sample, exactly the
  // coupling the DC's own onPick uses.
  const v = SKIN_VARS[activeSkin] || SKIN_VARS.moonglade;
  const name = (skins.find((s) => s.id === activeSkin) || {}).name || activeSkin;
  return (
    <div className="mgcp-brandsec">
      <h3 className="mgcp-brandh">Skins</h3>
      {/* DC:354-370 -- the core-element sample frame, repainted under the selected
          skin's own vars. Every color below comes from SKIN_VARS, not the page. */}
      <div className="mgcp-skinsample" style={{ background: v.mantle, borderColor: v.surface1 }}>
        <div className="mgcp-skinsample-kick" style={{ color: v.overlay0 }}>Preview · {name}</div>
        <div className="mgcp-skinsample-row">
          <div className="mgcp-skinsample-mark" style={{ background: v.surface0, color: v.accent }}>✦</div>
          <div style={{ flex: "1 1 auto", minWidth: 0 }}>
            <div style={{ fontSize: 13, fontWeight: 600, color: v.text }}>Nelnamara turns to camera</div>
            <div style={{ fontSize: 11, color: v.subtext }}>R2V · 5s · queued</div>
          </div>
        </div>
        <div className="mgcp-skinsample-row">
          {/* DC:939 samplePrimaryBtn -- the skin-aware metallic recipe, gradient built
              from the skin's accent+mauve, scrolled by the shared mgMetal keyframes. */}
          <span className="mgcp-skinsample-primary" style={{
            color: "color-mix(in oklab, " + v.accent + " 26%, #08040f)",
            /* backgroundImage, NOT the background shorthand -- the shorthand resets
               background-size and kills the class's 220% mgMetal scroll (caught live). */
            backgroundImage: "linear-gradient(100deg, color-mix(in oklab, " + v.accent + " 50%, #06030d) 0%, "
              + v.accent + " 18%, color-mix(in oklab, " + v.accent + " 22%, #ffffff) 34%, "
              + v.accent + " 50%, color-mix(in oklab, " + v.accent + " 74%, #06030d) 68%, "
              + v.mauve + " 84%, color-mix(in oklab, " + v.accent + " 50%, #06030d) 100%)",
          }}>✦ Generate</span>
          <span className="mgcp-skinsample-ghost" style={{ color: v.subtext, background: v.surface0, borderColor: v.surface1 }}>Preview</span>
          <span className="mgcp-skinsample-chip" style={{ color: v.mantle, background: v.emerald }}>emerald magic</span>
        </div>
        <div className="mgcp-skinsample-track" style={{ background: v.surface0 }}>
          <div className="mgcp-skinsample-fill" style={{ background: "linear-gradient(90deg, " + v.accent + ", " + v.emerald + ")" }} />
        </div>
      </div>
      {skins.length > 0 && <SkinsRow skins={skins} active={activeSkin} onPick={onPickSkin} />}
    </div>
  );
}

function BannerEditor({ summary, onSaved, achievements }) {
  const [slotIdx, setSlotIdx] = useState(0);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [picking, setPicking] = useState(false);
  // Live slider state: local while dragging (the preview must track the thumb with no
  // network in the loop), committed to /api/branding/slot/crop on release.
  const [t, setT] = useState(null);       // {zoom, cropX, cropY} or null = mirror server
  // Earned-banner picks (SCOPE_bundle-v2-contract.md §6). Roster + per-banner earned
  // bools come from the server -- the same _mark_earned check that 403s the POST
  // below -- so a tile can never promise what a click would then be refused.
  // `achievements` is only the refetch trigger (its reference changes when earned
  // state could have); the lock here is cosmetic, the server gate is authoritative.
  const [earnedBanners, setEarnedBanners] = useState([]);

  const cfg = BANNER_SLOTS[slotIdx];
  const data = (summary.branding.slots || {})[cfg.slot] || { assets: [], active: null };
  const assets = data.assets || [];
  const active = assets.find((a) => a.id === data.active) || assets[0] || null;
  const shown = t || active || { zoom: 100, cropX: 50, cropY: 50 };

  useEffect(() => { setT(null); setMsg(""); }, [slotIdx, data.active]);
  useEffect(() => {
    apiGet("/api/branding/banners/earned").then((d) => setEarnedBanners(d.banners || []));
  }, [achievements]);

  const refresh = async (d) => { if (d && d.error) { setMsg(errLine(d.error)); } else { setMsg(""); onSaved(); } };
  const upload = async (file) => {
    if (!file) return;
    setBusy(true); setMsg("");
    const fd = new FormData(); fd.append("slot", cfg.slot); fd.append("file", file);
    const d = await apiUpload("/api/branding/slot", fd);
    setBusy(false); refresh(d);
  };
  const fromGallery = async (mediaId) => {
    setBusy(true); setMsg("");
    const fd = new FormData(); fd.append("slot", cfg.slot); fd.append("media_id", mediaId);
    const d = await apiUpload("/api/branding/slot", fd);
    setBusy(false); refresh(d);
  };
  const commit = async (next) => {
    if (!active) return;
    setBusy(true);
    const d = await apiPost("/api/branding/slot/crop",
      { slot: cfg.slot, id: active.id, zoom: next.zoom, cropX: next.cropX, cropY: next.cropY });
    setBusy(false); refresh(d);
  };
  const resetCrop = () => { const n = { zoom: 100, cropX: 50, cropY: 50 }; setT(n); commit(n); };
  const pickActive = async (id) => {
    setBusy(true); setMsg("");
    refresh(await apiPost("/api/branding/slot/active", { slot: cfg.slot, id }));
  };
  const pickEarned = async (id) => {
    setBusy(true); setMsg("");
    refresh(await apiPost("/api/branding/banner/earned", { id }));
  };

  const slider = (label, key, min, max) => (
    <div className="mgcp-sliderrow">
      <div className="mgcp-sliderhead">
        <span>{label}</span>
        <span className="mgcp-sliderval">{shown[key]}%</span>
      </div>
      <input type="range" min={min} max={max} value={shown[key]} disabled={!active || busy}
        onChange={(e) => setT({ ...shown, [key]: +e.target.value })}
        onPointerUp={() => t && commit(t)}
        onKeyUp={(e) => { if (t && (e.key.startsWith("Arrow") || e.key === "Home" || e.key === "End")) commit(t); }} />
    </div>
  );

  return (
    <div className="mgcp-brandsec">
      <div className="mgcp-bannerpills">
        {BANNER_SLOTS.map((b, i) => (
          <button type="button" key={b.slot}
            className={"mgcp-bannerpill" + (i === slotIdx ? " on" : "")}
            onClick={() => setSlotIdx(i)}>
            <span className="ic"><Icon name={b.icon} /></span>{b.name}
          </button>
        ))}
      </div>
      <div className="mgcp-bannerhead">
        <h3 className="mgcp-brandh">{cfg.title}</h3>
        <span className="mgcp-bannerspec">{cfg.spec}</span>
      </div>
      <div className="mgcp-bannerprev" style={{ aspectRatio: cfg.ratio }}>
        {active
          ? <img src={active.png} alt="" style={{
              /* DC:953 verbatim -- the same expression _banner_window() replicates
                 server-side, so this preview IS what the saved flat will show. */
              objectPosition: shown.cropX + "% " + shown.cropY + "%",
              transform: "scale(" + (shown.zoom / 100) + ")",
              transformOrigin: shown.cropX + "% " + shown.cropY + "%",
            }} />
          : <span className="mgcp-bannerph">{cfg.ph}</span>}
        {active && (
          <div className="mgcp-bannerguide">
            <i className="tl" /><i className="tr" /><i className="bl" /><i className="br" />
          </div>
        )}
      </div>
      <div className="mgcp-sliderbox">
        {slider("Zoom", "zoom", 100, 250)}
        {slider("Horizontal", "cropX", 0, 100)}
        {slider("Vertical", "cropY", 0, 100)}
      </div>
      <div className="mgcp-bannerchips">
        <label className="mgcp-chip mgcp-slotcard-uploadchip">
          <Icon name="upload" /> From disk
          <input type="file" accept="image/*" disabled={busy} style={{ display: "none" }}
            onChange={(e) => { upload(e.target.files[0]); e.target.value = ""; }} />
        </label>
        {/* Rendering IS opening for <GalleryPicker> (2026-08-08 React port of the
            <mg-gallery-picker> web component -- same conditional-render pattern). */}
        <button type="button" className="mgcp-chip" disabled={busy} onClick={() => setPicking(true)}>
          <Icon name="image" /> From the gallery…
        </button>
        <button type="button" className="mgcp-chip" disabled={!active || busy} onClick={resetCrop}>
          <Icon name="undo" /> Reset crop
        </button>
      </div>
      {assets.length > 1 && (
        <div className="mgcp-slotcard-thumbs">
          {assets.map((a) => {
            const on = a.id === data.active;
            return (
              <button type="button" key={a.id}
                className={"mgcp-slotcard-thumb" + (on ? " on" : "")}
                onClick={() => pickActive(a.id)} disabled={busy}
                title={on ? "active" : "Set active"}>
                <img src={a.png} alt="" />
                {on && <span className="mgcp-slotcard-thumb-check">✓</span>}
              </button>
            );
          })}
        </div>
      )}
      {/* Earned row (banner_main only): shipped reward banners, gated per-banner.
          Locked wears the same mystery mask the Folio puts on hidden feats -- and,
          deliberately, NO reward name in the tooltip (the art is sealed until
          earned; a title would spoil what the mask exists to hide). Earned is a
          live preview tile: click stamps it onto the banner flat server-side
          (same ratio pipeline as an upload), then the normal onSaved refresh
          repaints. */}
      {cfg.slot === "banner_main" && earnedBanners.length > 0 && (
        <>
          <div className="mgcp-mkick">Earned</div>
          <div className="mgcp-slotcard-thumbs">
            {earnedBanners.map((b) =>
              b.earned ? (
                <button type="button" key={b.id} className="mgcp-slotcard-thumb"
                  /* 120px puts the 30px-tall thumb at the banner's own 4:1, not the row's near-square crop */
                  style={{ width: 120 }}
                  onClick={() => pickEarned(b.id)} disabled={busy} title={b.label}>
                  <img src={b.png} alt="" />
                </button>
              ) : (
                <button type="button" key={b.id} className="mgcp-markbig locked" disabled
                  title="Hidden until earned">
                  <img src="/branding/mystery/secret_feat.png" alt=""
                    onError={(e) => e.currentTarget.remove()} />
                </button>
              )
            )}
          </div>
        </>
      )}
      {msg && <div className="mgcp-tilenote"><MsgLine m={msg} /></div>}
      {picking && <GalleryPicker defaultType="image"
        onPick={(m) => { setPicking(false); fromGallery(m.media_id); }}
        onClose={() => setPicking(false)} />}
    </div>
  );
}

export function BrandingTab({ summary, onSaved, isLocal, skins, activeSkin, onPickSkin, achievements, phone = false }) {
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  // DC:895-909 -- brandSections sub-nav; marks is the default section.
  const [section, setSection] = useState("marks");
  // The-Great-Library gate for the Custom Mark tile -- real earned state, the
  // exact same array/shape brandingUnlocked already reads off useControlPanel's
  // achievements for the whole tab, just checked for a different id. (The
  // banner row's earned art is REAL now too -- BannerEditor's Earned row -- but
  // it reads per-banner earned bools off /api/branding/banners/earned rather
  // than this check; `achievements` is threaded there only as a refetch trigger.)
  const greatLibrary = (achievements?.achievements || []).some(
    (a) => a.id === "the-great-library" && a.earned
  );

  const pickMark = async (id) => {
    setBusy(true); setMsg("");
    const d = await apiPost("/api/branding", { mark: id });
    setBusy(false);
    if (d.error) { setMsg(errLine(d.error)); return; }
    onSaved();
  };
  const pickAnim = async (anim) => {
    setBusy(true); setMsg("");
    const d = await apiPost("/api/branding", { anim });
    setBusy(false);
    if (d.error) { setMsg(errLine(d.error)); return; }
    onSaved();
  };
  // The animation tuning (speed/size/glow colour/glow direction). Same partial-patch
  // POST every other branding control uses -- one key or two, never the whole record --
  // and the same read-after-write: the server clamps, and the refetch is what tells the
  // sliders where they actually landed.
  const saveTuning = async (patch) => {
    setBusy(true); setMsg("");
    const d = await apiPost("/api/branding", patch);
    setBusy(false);
    if (d.error) { setMsg(errLine(d.error)); return; }
    onSaved();
  };
  const setShortcut = async () => {
    setBusy(true); setMsg("");
    const d = await apiPost("/api/branding/shortcut", {});
    setBusy(false);
    setMsg(d.error ? errLine(d.error) : "✓ Desktop shortcut updated");
  };
  const uploadCustomMark = async (file) => {
    if (!file) return;
    setBusy(true); setMsg("");
    const fd = new FormData(); fd.append("file", file);
    const d = await apiUpload("/api/branding/mark/custom", fd);
    setBusy(false);
    if (d.error) { setMsg(errLine(d.error)); return; }
    onSaved();
  };
  const removeCustomMark = async (id) => {
    setBusy(true); setMsg("");
    const d = await apiPost("/api/branding/mark/custom/remove", { id });
    setBusy(false);
    if (d.error) { setMsg(errLine(d.error)); return; }
    onSaved();
  };

  const SECTIONS = [
    { key: "marks", label: "Icons, marks & animation" },
    { key: "skins", label: "Skins" },
    { key: "banners", label: "Banner slots" },
    // The named roles (Session X). Lives inside this tab, so it is exactly as hidden as the tab.
    { key: "roles", label: "Roles" },
  ];

  return (
    <div className="mgcp-brandgrid">
      <div className="mgcp-brandside">
        <div className="mgcp-mkick">Make it yours</div>
        {SECTIONS.map((sec) => (
          <button type="button" key={sec.key}
            className={"mgcp-brandnav" + (section === sec.key ? " on" : "")}
            onClick={() => setSection(sec.key)}>{sec.label}</button>
        ))}
        {/* DC:299 -- the sealed note, verbatim. */}
        <div className="mgcp-sealed"><b>Sealed:</b> badges, tier frames, achievement data.</div>
      </div>
      <div className="mgcp-brandmain">
        {section === "marks" && (
          <MarksSection summary={summary} busy={busy} msg={msg} isLocal={isLocal}
            saveTuning={saveTuning}
            pickMark={pickMark} pickAnim={pickAnim} setShortcut={setShortcut}
            greatLibrary={greatLibrary} uploadCustomMark={uploadCustomMark} removeCustomMark={removeCustomMark} />
        )}
        {section === "skins" && (
          <SkinsSection skins={skins} activeSkin={activeSkin} onPickSkin={onPickSkin} />
        )}
        {section === "banners" && (
          <BannerEditor summary={summary} onSaved={onSaved} achievements={achievements} />
        )}
        {section === "roles" && (phone
          ? <RolesPhone summary={summary} onSaved={onSaved} />
          : <RolesSection summary={summary} onSaved={onSaved} />)}
      </div>
    </div>
  );
}

/* Remember this device (Remember Device Handoff, sections 2-4). Times arrive as epoch seconds. */
function devDate(t) {
  return new Date(t * 1000).toLocaleDateString("en-US", { month: "short", day: "numeric" });
}
// Coarse "seen": never an exact time, never an IP.
function devSeen(t) {
  const s = Math.max(0, Date.now() / 1000 - t);
  if (s < 90) return "just now";
  if (s < 3600) return Math.round(s / 60) + " min ago";
  if (s < 86400) { const h = Math.round(s / 3600); return h + (h === 1 ? " hour ago" : " hours ago"); }
  const days = Math.floor(s / 86400);
  return days === 1 ? "yesterday" : days + " days ago";
}

/* One in-page confirm (R13) -- never window.confirm. Ruby action, Cancel beside it. */
function ConfirmBox({ text, action, busy, phone, onCancel, onGo }) {
  return (
    <div className={"mgcp-confirm" + (phone ? " phone" : "")} role="alertdialog">
      <div>{text}</div>
      <div className="mgcp-confirm-btns">
        <button type="button" onClick={onCancel} disabled={busy}>Cancel</button>
        <button type="button" className="ruby" onClick={onGo} disabled={busy}>{busy ? "Working…" : action}</button>
      </div>
    </div>
  );
}

/* The user's remembered devices (V3a): label, "signed in · seen · until", Revoke or "this device". */
function DeviceRows({ user, devices, phone, busyId, onRevoke }) {
  if (!devices || !devices.length) return null;
  return (
    <>
      <div className="mgcp-devhead">{user.toUpperCase()} · {devices.length} REMEMBERED</div>
      {devices.map((dv) => (
        <div key={dv.id} className={"mgcp-rdevrow" + (phone ? " phone" : "")}>
          <div className="mgcp-devmain">
            {dv.kind === "tv"
              ? ((dv.label || "Apple TV") + (/apple tv/i.test(dv.label || "") ? "" : " · Apple TV"))
              : (dv.label || "Browser")}
            <span className="mgcp-devmeta">
              {(dv.kind === "tv" ? "paired " : "signed in ") + devDate(dv.created) + " · seen " + devSeen(dv.last_seen) + " · until " + devDate(dv.expires)}
            </span>
          </div>
          {dv.this_device ? (
            <span className="mgcp-devme">this device</span>
          ) : (
            <button type="button" className="mgcp-devrevoke" disabled={busyId === dv.id}
              onClick={() => onRevoke(dv.id)}>Revoke</button>
          )}
        </div>
      ))}
    </>
  );
}

/* Pair a TV (look board 2026-11-23, choice B): ONE real input holds the code; the six cells are
   drawn from its value (typing, paste, backspace and screen readers all stay native). */
const PAIR_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
const cleanPairCode = (s) =>
  String(s || "").toUpperCase().split("").filter((c) => PAIR_ALPHABET.includes(c)).join("").slice(0, 6);

function PairSheet({ phone, csrf, onClose, onPaired }) {
  const [code, setCode] = useState("");
  const [label, setLabel] = useState("Apple TV");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [done, setDone] = useState("");
  const [focused, setFocused] = useState(true);
  const codeRef = useRef(null);
  useEffect(() => { if (codeRef.current) codeRef.current.focus(); }, []);
  useEffect(() => {
    const k = (e) => { if (e.key === "Escape") { e.stopPropagation(); onClose(); } };
    document.addEventListener("keydown", k, true);
    return () => document.removeEventListener("keydown", k, true);
  }, [onClose]);
  const ready = code.length === 6 && !busy && !done;
  const pair = async () => {
    if (!ready) return;
    setBusy(true); setErr("");
    let d;
    try {
      d = await apiPost("/api/pair/approve", { code, label: label.trim() || "Apple TV", csrf: csrf || "" });
    } catch { d = { error: "Couldn't reach the server. Try again." }; }
    setBusy(false);
    if (!d || d.error || !d.ok) { setErr((d && d.error) || "Couldn't pair. Try again."); return; }
    setDone(d.label || label);
    onPaired();
  };
  const cur = Math.min(code.length, 5);
  const cell = (i) => (
    <i key={i} className={(code[i] ? "" : "e") + (focused && !done && i === cur ? " cur" : "")}>{code[i] || "·"}</i>
  );
  return (
    <>
      <div className="mgcp-pair-scrim" onClick={onClose} />
      <div className={"mgcp-pair-host" + (phone ? " phone" : "")}>
        <div className={"mgcp-pair-sheet" + (phone ? " phone" : "")} role="dialog" aria-label="Pair a TV">
          <div className="mgcp-pair-tt">Pair a TV</div>
          <div className="mgcp-pair-dim">Type the code the TV shows. It continues on its own.</div>
          <div className="mgcp-pair-cells">
            {[0, 1, 2].map(cell)}<b>{"–"}</b>{[3, 4, 5].map(cell)}
            <input ref={codeRef} className="mgcp-pair-code" value={code} aria-label="Code from the TV"
              autoCapitalize="characters" autoComplete="off" autoCorrect="off" spellCheck={false}
              inputMode="text" maxLength={14} disabled={!!done}
              onFocus={() => setFocused(true)} onBlur={() => setFocused(false)}
              onChange={(e) => setCode(cleanPairCode(e.target.value))}
              onKeyDown={(e) => { if (e.key === "Enter") pair(); }} />
          </div>
          <input className="mgcp-pair-name" value={label} maxLength={40} aria-label="Name for the TV"
            disabled={!!done} onChange={(e) => setLabel(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter") pair(); }} />
          {err && <div className="mgcp-pair-err" role="alert">{err}</div>}
          {done && (
            <div className="mgcp-pair-ok" role="status">
              {"✓ Paired “" + done + "”. The TV continues on its own."}
            </div>
          )}
          {done && (
            <div className="mgcp-pair-note">
              The TV can show pictures and take your star ratings. It can't spend, delete or open
              your messages. Revoke ends it, and the TV asks to pair again.
            </div>
          )}
          <div className="mgcp-pair-btns">
            {done ? (
              <button type="button" className="mgcp-pair-go" onClick={onClose}>Done</button>
            ) : (
              <>
                <button type="button" className="mgcp-pair-cancel" onClick={onClose} disabled={busy}>Cancel</button>
                <button type="button" className="mgcp-pair-go" onClick={pair} disabled={!ready}>
                  {busy ? "Pairing…" : "Pair"}
                </button>
              </>
            )}
          </div>
        </div>
      </div>
    </>
  );
}

export function UsersSubOverlay({ summary, isLocal, onClose, onChanged }) {
  const phone = useIsMobile();
  const [pairOpen, setPairOpen] = useState(false);
  const [users, setUsers] = useState(summary.web_users || []);
  // Remembered devices by user. Fail-soft: a server without the route (or a failed read) shows none.
  const [devices, setDevices] = useState({});
  const [devBusy, setDevBusy] = useState(null);
  // A refusal from a row's own action (Revoke, another account's Sign out everywhere), shown on
  // that user's row: {user, msg}. The password line below is for the password form only.
  const [rowErr, setRowErr] = useState(null);
  // The one pending in-page confirm: {kind: "everywhere" | "password" | "remove", user}.
  const [pending, setPending] = useState(null);
  const [newUser, setNewUser] = useState("");
  const [newPass, setNewPass] = useState("");
  const [newConfirm, setNewConfirm] = useState("");
  const [addErr, setAddErr] = useState("");
  const [addBusy, setAddBusy] = useState(false);
  const [pwNew, setPwNew] = useState("");
  const [pwCurrent, setPwCurrent] = useState("");
  const [pwMsg, setPwMsg] = useState("");
  const [pwBusy, setPwBusy] = useState(false);
  const [removeErr, setRemoveErr] = useState("");
  const [removeBusy, setRemoveBusy] = useState(null); // username being removed
  // A LOCAL session may reset any OTHER account's password with no current_password
  // (api_users_password's whole reason to exist -- "closes the last CLI-only account
  // operation"). resetTarget scopes a second, per-row inline form to that one route call.
  const [resetTarget, setResetTarget] = useState(null);
  const [resetNew, setResetNew] = useState("");
  const [resetMsg, setResetMsg] = useState("");
  const [resetBusy, setResetBusy] = useState(false);

  const refresh = async () => {
    try {
      const d = await apiGet("/api/panel/summary");
      if (!d.error) setUsers(d.web_users || []);   // else keep showing the last-known list
    } catch { /* keep showing the last-known list */ }
  };

  const loadDevices = async () => {
    try {
      const d = await apiGet("/api/devices");
      if (d && !d.error && Array.isArray(d.users)) {
        const m = {};
        d.users.forEach((x) => { m[x.user] = x.devices || []; });
        setDevices(m);
      }
    } catch { /* fail-soft: no device rows */ }
  };
  useEffect(() => { loadDevices(); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // Revoke ends that record at once, no confirm (signing in again is the undo).
  const revokeDevice = async (user, id) => {
    if (devBusy) return;
    setDevBusy(id); setRowErr(null);
    const d = await apiPost("/api/devices/revoke", { id, csrf: summary.csrf || "" });
    setDevBusy(null);
    if (d && d.error) { setRowErr({ user, msg: errLine(d.error) }); return; }
    loadDevices();
  };

  const addUser = async () => {
    if (addBusy) return;
    setAddBusy(true); setAddErr("");
    const d = await apiPost("/api/users/add", {
      username: newUser, password: newPass, confirm: newConfirm, csrf: summary.csrf,
    });
    setAddBusy(false);
    if (d.error) { setAddErr(d.error); return; }
    setNewUser(""); setNewPass(""); setNewConfirm("");
    refresh(); onChanged();
  };

  const removeUser = async (username) => {
    if (removeBusy) return;
    setRemoveBusy(username); setRemoveErr("");
    const d = await apiPost("/api/users/remove", { username, csrf: summary.csrf });
    setRemoveBusy(null);
    setPending(null);
    if (d.error) { setRemoveErr(d.error); return; }
    refresh(); onChanged(); loadDevices();
  };

  const changePassword = async (username) => {
    if (pwBusy || !pwNew) return;
    setPending(null);
    setPwBusy(true); setPwMsg("");
    const body = { username, new_password: pwNew, csrf: summary.csrf };
    if (username === summary.current_username) body.current_password = pwCurrent;
    const d = await apiPost("/api/users/password", body);
    setPwBusy(false);
    setPwMsg(d.error ? errLine(d.error) : "✓ password changed");
    if (!d.error) { setPwNew(""); setPwCurrent(""); loadDevices(); }
  };

  /* Sign out all devices (2026-11-19, app security review finding 6): the route Log Out already
     uses, with scope "everywhere" -- every cookie for this account stops working, this one
     included, so it ends like Log Out does: caches purged, then the sign-in page. */
  const [allOutBusy, setAllOutBusy] = useState(false);
  const signOutEverywhere = async (username) => {
    if (allOutBusy) return;
    setAllOutBusy(true);
    const other = username && username !== summary.current_username;
    if (other) setRowErr(null);
    const d = await apiPost("/api/logout", {
      csrf: summary.csrf || "", scope: "everywhere", ...(other ? { username } : {}),
    });
    if (d && d.error) {
      setAllOutBusy(false); setPending(null);
      if (other) setRowErr({ user: username, msg: errLine(d.error) });
      else setPwMsg(errLine(d.error));
      return;
    }
    if (other) { setAllOutBusy(false); setPending(null); loadDevices(); return; }   // someone else's: this device stays
    const go = () => { window.location.href = "/login"; };
    if ("caches" in window) {
      caches.keys().then((ks) => Promise.all(ks.map((k) => caches.delete(k)))).catch(() => {}).then(go);
    } else {
      go();
    }
  };

  const resetOtherPassword = async (username) => {
    if (resetBusy || !resetNew) return;
    setResetBusy(true); setResetMsg("");
    const d = await apiPost("/api/users/password", {
      username, new_password: resetNew, csrf: summary.csrf,
    });
    setResetBusy(false);
    if (d.error) { setResetMsg(errLine(d.error)); return; }
    setResetMsg("✓ password reset");
    setResetNew("");
    setTimeout(() => { setResetTarget(null); setResetMsg(""); }, 1200);
  };

  return (
    <>
      <div className="mgcp-sub-scrim" onClick={onClose} />
      <div className="mgcp-sub-host">
        <div className="mgcp-sub-slab" role="dialog" aria-label="Accounts">
          <div className="mgcp-sub-titlerow">
            <h3>Accounts</h3>
            <button type="button" className="mgv-x" style={{ marginLeft: "auto" }} onClick={onClose} aria-label="Close">×</button>
          </div>
          {users.map((u) => (
            <React.Fragment key={u.username}>
              <div className="mgcp-userrow">
                <b>{u.username}</b>
                {u.username === summary.current_username && <span>(you)</span>}
                {u.username === summary.current_username && (
                  <button type="button" className="mgcp-useraction mgcp-pairbtn" onClick={() => setPairOpen(true)}>
                    Pair a TV…
                  </button>
                )}
                {(u.username === summary.current_username || isLocal) && (
                  <button type="button" className="mgcp-useraction ruby" disabled={allOutBusy}
                    title="Signs this account out on every device"
                    onClick={() => setPending({ kind: "everywhere", user: u.username })}>
                    {allOutBusy ? "signing out…" : "Sign out everywhere"}
                  </button>
                )}
                {u.username !== summary.current_username && (
                  <>
                    {isLocal && (
                      <button type="button" className="mgcp-useraction"
                        onClick={() => { setResetTarget(resetTarget === u.username ? null : u.username); setResetNew(""); setResetMsg(""); }}>
                        reset password…
                      </button>
                    )}
                    <button type="button" className="mgcp-useraction" disabled={removeBusy === u.username}
                      onClick={() => setPending({ kind: "remove", user: u.username })}>
                      {removeBusy === u.username ? "removing…" : "remove"}
                    </button>
                  </>
                )}
              </div>
              {pending && pending.user === u.username && pending.kind === "everywhere" && (
                <ConfirmBox phone={phone} busy={allOutBusy} action="Sign out everywhere"
                  text={"Sign out on every device? Every browser and phone signed in as " + u.username +
                    ", including remembered ones, will need to sign in again."}
                  onCancel={() => setPending(null)} onGo={() => signOutEverywhere(u.username)} />
              )}
              {pending && pending.user === u.username && pending.kind === "remove" && (
                <ConfirmBox phone={phone} busy={removeBusy === u.username} action="Remove account"
                  text="Removing this account signs it out everywhere."
                  onCancel={() => setPending(null)} onGo={() => removeUser(u.username)} />
              )}
              {rowErr && rowErr.user === u.username && (
                <div className="mgcp-usererr" role="alert"><MsgLine m={rowErr.msg} /></div>
              )}
              <DeviceRows user={u.username} devices={devices[u.username]} phone={phone}
                busyId={devBusy} onRevoke={(id) => revokeDevice(u.username, id)} />
              {resetTarget === u.username && (
                <div className="mgcp-userform" style={{ marginTop: -2, marginBottom: 6 }}>
                  <input className="mgcp-userinput" type="password" placeholder={"new password for " + u.username}
                    value={resetNew} onChange={(e) => setResetNew(e.target.value)} />
                  <button type="button" className="mgcp-chip" disabled={resetBusy}
                    onClick={() => resetOtherPassword(u.username)}>Reset…</button>
                  {resetMsg && <span className={lineIsErr(resetMsg) ? "mgcp-usererr" : "mgcp-usermsg"}><MsgLine m={resetMsg} /></span>}
                </div>
              )}
            </React.Fragment>
          ))}
          {removeErr && <div className="mgcp-usererr">{removeErr}</div>}
          <div className="mgcp-mkick" style={{ marginTop: 14 }}>Change your password</div>
          <div className="mgcp-userform">
            <input className="mgcp-userinput" type="password" placeholder="current password"
              value={pwCurrent} onChange={(e) => setPwCurrent(e.target.value)} />
            <input className="mgcp-userinput" type="password" placeholder="new password"
              value={pwNew} onChange={(e) => setPwNew(e.target.value)} />
            <button type="button" className="mgcp-chip" disabled={pwBusy || !pwNew}
              onClick={() => setPending({ kind: "password", user: summary.current_username })}>Change…</button>
          </div>
          {pending && pending.kind === "password" && (
            <ConfirmBox phone={phone} busy={pwBusy} action="Change password"
              text="Changing your password signs out every other device, including remembered ones."
              onCancel={() => setPending(null)} onGo={() => changePassword(summary.current_username)} />
          )}
          {pwMsg && <div className={lineIsErr(pwMsg) ? "mgcp-usererr" : "mgcp-usermsg"}><MsgLine m={pwMsg} /></div>}
          <div className="mgcp-mkick" style={{ marginTop: 14 }}>Add user</div>
          <div className="mgcp-userform">
            <input className="mgcp-userinput" placeholder="username" value={newUser} maxLength={64}
              onChange={(e) => setNewUser(e.target.value)} />
            <input className="mgcp-userinput" type="password" placeholder="password" value={newPass} onChange={(e) => setNewPass(e.target.value)} />
            <input className="mgcp-userinput" type="password" placeholder="confirm" value={newConfirm} onChange={(e) => setNewConfirm(e.target.value)} />
            <button type="button" className="mgcp-chip" onClick={addUser} disabled={addBusy}>+ Add</button>
          </div>
          {addErr && <div className="mgcp-usererr">{addErr}</div>}
        </div>
      </div>
      {pairOpen && (
        <PairSheet phone={phone} csrf={summary.csrf} onClose={() => setPairOpen(false)} onPaired={loadDevices} />
      )}
    </>
  );
}

const TRASH_LIMIT = 60;

export function TrashSubOverlay({ isLocal, onClose }) {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [sel, setSel] = useState(() => new Set());
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState("");
  const [confirmWord, setConfirmWord] = useState("");
  const [confirmMode, setConfirmMode] = useState(null); // 'selected' | 'all'
  // Snapshot of what "selected" meant AT THE MOMENT the dialog opened -- sel itself keeps
  // changing if the grid stays interactive, so the delete call must use this, not the
  // live Set (see docs/DECISIONS.md's Control Panel review entry, 2026-08-02).
  const [confirmIds, setConfirmIds] = useState([]);
  // #66: which trashed files are the only copy (PixAI no longer has them). The list says so per file,
  // and for the whole trash once; the typed-DELETE confirms below name the count. `onlyFlags` fills
  // as pages load, so a selection that spans pages is still counted.
  const [onlyTotal, setOnlyTotal] = useState(0);
  const onlyFlags = useRef(new Map());

  const load = async (p) => {
    setLoading(true);
    try {
      const d = await apiGet("/api/trash/list?page=" + p + "&limit=" + TRASH_LIMIT);
      if (d.error) { setMsg("Network error loading the trash."); }
      else {
        setItems(d.items || []); setTotal(d.total || 0); setPage(d.page || p);
        setOnlyTotal(d.archive_only_total || 0);
        (d.items || []).forEach((it) => onlyFlags.current.set(it.media_id, !!it.archive_only));
      }
    } catch { setMsg("Network error loading the trash."); }
    setLoading(false);
  };
  useEffect(() => { load(1); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const totalPages = Math.max(1, Math.ceil(total / TRASH_LIMIT));

  const toggle = (id) => setSel((s) => {
    const next = new Set(s);
    if (next.has(id)) next.delete(id); else next.add(id);
    return next;
  });
  const selectAll = () => setSel((s) => (
    s.size === items.length ? new Set() : new Set(items.map((it) => it.media_id))
  ));

  const openConfirm = (mode) => {
    setConfirmMode(mode);
    setConfirmWord(""); // a mode switch must never inherit the OTHER mode's typed word
    setConfirmIds(mode === "all" ? [] : [...sel]);
  };
  const cancelConfirm = () => { setConfirmMode(null); setConfirmWord(""); setConfirmIds([]); };

  const restore = async () => {
    if (!sel.size) return;
    try {
      const d = await apiPost("/api/trash/restore", { media_ids: [...sel] });
      if (d.error) { setMsg(errLine(d.error)); return; }
      setMsg((d.restored || []).length + " restored" + ((d.errors || []).length ? ", " + d.errors.length + " failed" : ""));
      setSel(new Set());
      load(page);
    } catch { setMsg("Network error — nothing was restored."); }
  };
  const deleteForever = async (all) => {
    const ids = all ? [] : confirmIds;
    if (!all && !ids.length) return;
    const body = all ? { confirm: true } : { media_ids: ids, confirm: true };
    try {
      const d = await apiPost(all ? "/api/trash/empty" : "/api/trash/delete-forever", body);
      if (d.error) { setMsg(errLine(d.error)); cancelConfirm(); return; }
      setMsg((d.deleted || 0) + " deleted forever");
      setSel(new Set()); cancelConfirm();
      load(1);
    } catch { setMsg("Network error — nothing was deleted."); cancelConfirm(); }
  };

  const confirming = !!confirmMode;
  const onlyNote = confirmMode
    ? trashOnlyCopyNote(confirmMode, { total, onlyTotal, ids: confirmIds, flags: onlyFlags.current })
    : "";

  return (
    <>
      <div className="mgcp-sub-scrim" onClick={onClose} />
      <div className="mgcp-sub-host">
        <div className="mgcp-sub-slab wide" role="dialog" aria-label="Trash">
          <div className="mgcp-sub-titlerow">
            <h3><Icon name="trash" /> Trash</h3>
            <button type="button" className="mgv-x" style={{ marginLeft: "auto" }} onClick={onClose} aria-label="Close">×</button>
          </div>
          <div className="mgcp-trashhead">
            {total} item{total !== 1 ? "s" : ""} in the trash
            {totalPages > 1 ? " · page " + page + " of " + totalPages : ""}
            {msg ? <> · <MsgLine m={msg} /></> : ""}
          </div>
          <div className="mgcp-trashbar">
            <button type="button" className="mgcp-selectall" onClick={selectAll} disabled={confirming}>
              <span className={"mgcp-checkbox" + (sel.size && sel.size === items.length ? " on" : "")} />
              Select all loaded
            </button>
            <div style={{ flex: 1 }} />
            <button type="button" className="mgcp-chip" onClick={restore} disabled={!sel.size || confirming}>
              ↺ Restore selected{sel.size ? " (" + sel.size + ")" : ""}
            </button>
            {isLocal && (
              <button type="button" className="mgcp-pinkpill" disabled={!sel.size || confirming} onClick={() => openConfirm("selected")}>
                Delete forever
              </button>
            )}
          </div>
          {loading ? (
            <div className="mgcp-trashempty">Loading…</div>
          ) : items.length ? (
            <div className="mgcp-trashgrid">
              {items.map((it) => (
                <button type="button" key={it.media_id}
                  className={"mgcp-trashtile" + (sel.has(it.media_id) ? " on" : "")}
                  onClick={() => toggle(it.media_id)} disabled={confirming}>
                  <img src={it.thumb} alt="" loading="lazy" />
                  {sel.has(it.media_id) && <span className="mgcp-trashcheck">✓</span>}
                </button>
              ))}
            </div>
          ) : (
            <div className="mgcp-trashempty">Nothing in the trash.</div>
          )}
          {totalPages > 1 && (
            <div className="mgcp-trashpager">
              <button type="button" className="mgcp-chip" disabled={page <= 1 || confirming} onClick={() => load(page - 1)}>← Prev</button>
              <span>page {page} of {totalPages}</span>
              <button type="button" className="mgcp-chip" disabled={page >= totalPages || confirming} onClick={() => load(page + 1)}>Next →</button>
            </div>
          )}
          {isLocal && (
            <div className="mgcp-trashfoot">
              <span>emptying is destructive — serving machine only, asks first</span>
              <div style={{ flex: 1 }} />
              <button type="button" className="mgcp-pinkpill" disabled={!total || confirming} onClick={() => openConfirm("all")}>
                Empty trash…
              </button>
            </div>
          )}
          {confirmMode && (
            <div className="mgcp-userform" style={{ marginTop: 12 }}>
              <span className="mgcp-tilenote" style={{ padding: 0 }}>
                {onlyNote ? onlyNote + " " : ""}Type DELETE to permanently {confirmMode === "all"
                  ? "empty the trash (" + total + " items)"
                  : "delete " + confirmIds.length + " selected file" + (confirmIds.length !== 1 ? "s" : "")}:
              </span>
              <input className="mgcp-userinput" value={confirmWord} onChange={(e) => setConfirmWord(e.target.value)} />
              <button type="button" className="mgcp-pinkpill"
                disabled={confirmWord !== "DELETE" || (confirmMode === "selected" && !confirmIds.length)}
                onClick={() => deleteForever(confirmMode === "all")}>Confirm</button>
              <button type="button" className="mgcp-chip" onClick={cancelConfirm}>Cancel</button>
            </div>
          )}
        </div>
      </div>
    </>
  );
}

/* THE UPDATE MODAL -- the one click that is never silent, and (Identity Chrome handoff C2)
   the one card that never hands off to another surface. It opens as the confirm: current
   -> new version, the release's own title and notes link, and a plain account of what is
   about to happen, because "Update now" on a server you are using deserves to say what it
   will do to it. Pressing it MORPHS this same card in place -- the "what happens" list and
   the buttons give way to three phases and one meter, and the card never closes, moves or
   re-titles under the pointer that just pressed it.

   The three phases advance on the server's REAL transitions (useControlPanel.js's
   applyUpdate polls /api/update/status; each finished phase is stamped with the time it
   actually took), and the meter is a function of how many have finished -- there is no
   timed animation pretending to know how long a pull takes.

   A refusal replaces the METER, not the modal, in one of exactly three presentations the
   handoff draws: offline gray, busy gold, failed ruby. All three are tokens. The failed
   one keeps the tool's VERBATIM words (git's or pip's), which is the thing that actually
   tells you the fix.

   THE RUNNING HALF MOVED OUT, 2026-09-07 (owner: "phone gets update"). The phases list, the
   meter, the hold line, that refusal block and the three "what happens" lines now live in
   UpdatePhases.jsx, so the phone's Control tab shows the SAME card instead of a second
   drawing of it that would drift. Same markup, same classes, no visual change here -- this
   modal is still the surface the handoff describes. */

/* `target` is the SNAPSHOT taken when the user pressed Update now (useControlPanel.js).
   Once the apply is under way this card is making a claim about a specific version -- what
   is being installed, and afterwards what WAS installed -- and the hourly background check
   can land at any moment: bound to the live payload, a card that promised 3.7.2 could sign
   off as "Updated to 3.7.3". Before the confirm there is nothing to protect and the live
   answer is the right one, so the pre-confirm card still reads `update`. */
export function UpdateModal({ update, target, phase, refusal, steps, onApply, onClose }) {
  const busy = phase === "applying" || phase === "done";
  const running = !!steps && busy;
  const shown = (busy && target) ? target : update;
  const title = phase === "done" ? "Updated to " + shown.latest
    : running ? "Applying " + shown.latest
      : "Update available";
  return (
    <>
      <div className="mgcp-pwr-scrim" onClick={busy ? undefined : onClose} />
      <div className="mgcp-pwr-host">
        <div className="mgcp-pwr-card" role="dialog" aria-label="Update available">
          <div className="mgcp-pwr-title">{title}</div>
          {running ? (
            <div className="mgcp-updsub">The library stays put; only the app restarts.</div>
          ) : (
            <div className="mgcp-updver">
              <span className="cur">{shown.current || "?"}</span>
              <span className="arr" aria-hidden="true">→</span>
              <span className="new">{shown.latest}</span>
            </div>
          )}
          {!running && shown.title ? <div className="mgcp-updname">{shown.title}</div> : null}
          {!running && shown.notes_url ? (
            <a className="mgcp-updnotes" href={shown.notes_url} target="_blank"
              rel="noopener noreferrer">Release notes ↗</a>
          ) : null}

          {running ? (
            <UpdatePhases steps={steps} phase={phase} />
          ) : refusal ? (
            <UpdateRefusal refusal={refusal} />
          ) : (
            <ul className="mgcp-updwhat">
              {UPDATE_WHAT.map((line) => <li key={line}>{line}</li>)}
            </ul>
          )}

          {!running && (
            <div className="mgcp-updacts">
              <button type="button" className="mgcp-toolbtn" onClick={onClose}>
                {refusal ? "Close" : "Not now"}
              </button>
              <button type="button" className="mgcp-updgo" onClick={onApply}>
                {refusal ? "Try again" : "Update now"}
              </button>
            </div>
          )}
        </div>
      </div>
    </>
  );
}

export function PowerModal({ mode, phase, error, onClose }) {
  const isRestart = mode === "restart";
  const done = phase === "done";
  const failed = phase === "failed";
  const busy = !done && !failed; // still spinning / still polling
  const title = failed
    ? (isRestart ? "Restart didn't start" : "Stop didn't start")
    : mode === "stop"
      ? (done ? "The Athenaeum is dark" : "Stopping the server…")
      : (done ? "Back online" : "Restarting the Athenaeum");
  // On failure the error itself is the whole story -- shown once, in .mgcp-pwr-err below,
  // not duplicated into this line too (a real, confirmed defect: the busy chrome used to
  // keep showing "jobs drain first" right next to the refusal text, reading as though a
  // restart already refused outright was still somehow in progress).
  const line = failed ? "" : mode === "stop"
      ? (done ? "Server stopped. There's no restart-from-here — close this tab or window to finish." : "The web interface goes offline until you relaunch it.")
      : (done ? "Reconnected." : "It goes offline for a few seconds, then this page reconnects automatically.");

  return (
    <>
      <div className="mgcp-pwr-scrim" />
      <div className="mgcp-pwr-host">
        <div className="mgcp-pwr-card">
          <div className="mgcp-pwr-mascotwrap">
            <div className={"mgcp-pwr-halo" + (busy && isRestart ? " busy" : "")} />
            {/* No spin class any more (owner, 2026-09-05) -- the mascot holds still and the
                halo above it keeps pulsing, which is the busy signal the ruling kept. The
                greyed `off` state is untouched. control-panel.css carries that ruling. */}
            <div className={"mgcp-pwr-mascot" + (mode === "stop" || failed ? " off" : "")}
              style={{ backgroundImage: "url(/branding/mascots/" + (mode === "stop" ? "nel_shutdown.png" : "nel_restart.png") + ")" }} />
          </div>
          <div className="mgcp-pwr-title">{title}</div>
          {line && <div className="mgcp-pwr-line">{line}</div>}
          {/* Control Panel.dc.html:687's powerBarStyle drove a discrete 0-100% bar off
              RESTART_STAGES' fake stage index -- replaced (disclosed above) with real
              ping-polling that has no stage index to compute a real percentage from.
              An indeterminate bar (same real pattern the job console already uses,
              .mgcp-runbar i.indeterminate) is the honest middle ground: visible progress
              feedback without claiming a fake percentage. Restart-busy only -- stop has
              no comeback signal to show progress toward (see below). */}
          {isRestart && busy && (
            <div className="mgcp-runbar mgcp-pwr-bar"><i className="indeterminate" /></div>
          )}
          {error && <div className="mgcp-pwr-err">{error}</div>}
          {failed ? (
            <button type="button" className="mgcp-pwr-primary" onClick={onClose}>Close</button>
          ) : isRestart ? (
            done ? (
              <button type="button" className="mgcp-pwr-primary" onClick={onClose}>Return to the Panel</button>
            ) : (
              <>
                <div className="mgcp-pwr-hint">jobs drain first — nothing is lost mid-write</div>
                <button type="button" className="mgcp-pwr-ghost" onClick={onClose}>Cancel</button>
              </>
            )
          ) : (
            done ? (
              // window.close() only succeeds on a tab/window the page itself opened via
              // script; a normally-navigated tab silently ignores it (browser security,
              // not a bug here). onClose is kept as a fallback so the button still does
              // *something* -- it dismisses back to the (now server-less) Panel -- rather
              // than looking dead if the close is blocked.
              <button type="button" className="mgcp-pwr-primary"
                onClick={() => { window.close(); onClose(); }}>Close this tab</button>
            ) : (
              <div className="mgcp-pwr-hint">this tab can be closed — the archive sleeps until the server returns</div>
            )
          )}
        </div>
      </div>
    </>
  );
}
