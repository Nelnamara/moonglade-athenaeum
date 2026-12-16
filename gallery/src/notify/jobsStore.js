/* notify/jobsStore.js -- the Activity-tray state machine, ported from static/mg-notify.js's
   JobsCard IIFE (no-vanilla campaign, component 6) with the DOM rendering removed to React
   (<ActivityTray>). A MODULE SINGLETON: the adaptive poll loop, the transition-toast memory
   (`last`/`seeded`) and the open/closed persistence all live here, independent of any view --
   recreating them per-mount is the double-toast-the-whole-backlog bug the vanilla's module
   scoping existed to prevent.

   Renders SERVER TRUTH: /api/jobs is the log (survives reload); this store GETs it, fires
   transition toasts, and hands the rows to React. It never talks to /api/task-status and never
   drives a spend callback -- that is notify/jobs.js's job. They meet only at refresh().

   Poll cadence (verbatim): 2500ms while anything is running, else 7000ms; document.hidden
   reschedules WITHOUT fetching (pauses in a background tab). Busy is derived from the fetched
   rows (running > 0) rather than read back off a DOM class like the vanilla did -- same value,
   no DOM dependency. */

import { apiGet, apiPost } from "../api.js";
import { show as toastShow } from "./toastStore.js";
import { note as noteUpdate } from "./updateStore.js";
import { noteServerNotice } from "./serverNotice.js";
import { doneNotice } from "./doneNotice.js";
import { trackerRows } from "./trackerRows.js";

const LSK = "mg_jobs_open";

let jobs = [];
let allRunning = 0;         // every running row, listed or not -- the poll cadence's busy
let open = false;
let started = false;
let timer = null;
let seeded = false;
const last = {};            // job_id -> previous status, for transition toasts
const subs = new Set();

function emit() { subs.forEach((fn) => fn({ jobs, open })); }

export function subscribe(fn) {
  subs.add(fn);
  fn({ jobs, open });
  return () => subs.delete(fn);
}

export function getState() { return { jobs, open }; }
export function runningCount() {
  return jobs.filter((j) => (j.status || "running") === "running").length;
}

function readOpen() {
  try { return localStorage.getItem(LSK) === "1"; } catch { return false; }
}
function setOpen(v) {
  try { localStorage.setItem(LSK, v ? "1" : "0"); } catch { /* private mode */ }
  open = !!v;
  emit();
}
export function openTray() { setOpen(true); refresh(); }
export function closeTray() { setOpen(false); }

/* `stale` toasts alongside the real terminal statuses even though the server keeps it OUT of
   its own terminal set on purpose (resolve_orphan_jobs -- a later sweep can still resolve the
   job for real). It is written for a generation PixAI accepted and never dispatched, or one
   stuck so long the server can no longer reach PixAI to ask. Leaving it out here meant the one
   outcome nobody can see coming was also the only one that arrived in silence: five unstarted
   generations died unnoticed that way. Keep stale in this map. */
const TERMINAL = { done: 1, failed: 1, done_with_errors: 1, stale: 1 };

function toastTransitions(rows) {
  rows.forEach((j) => {
    const st = j.status || "running";
    const prev = last[j.job_id];
    // A claim row is BORN terminal (the server writes it "done" -- claiming is
    // instantaneous), so the transition rule below would read its first appearance as a
    // just-finished job and toast "— done / Added to your gallery." Wrong on both counts:
    // nothing was added to the gallery, and the claim already toasted its real "+N
    // credits" at the moment of the click, seconds before this poll. The tracker LINE is
    // what this feature adds; the toast was never missing.
    if (j.type === "claim") { last[j.job_id] = st; return; }
    // THE OLD UPDATE SUCCESS TOAST, retired 2026-09-04 (Identity Chrome handoff C2: "the
    // modal IS the receipt"). An update row is born terminal the same way a claim row is
    // -- the server writes "Updated Moonglade / done" and only THEN restarts -- so the
    // rule below read its first appearance as a just-finished job and fired
    // "Updated Moonglade — done / Added to your gallery." Wrong twice over: nothing was
    // added to the gallery, and the update modal was at that moment sitting right there
    // showing its own three-phase account of the same event.
    //
    // SUCCESS ONLY. The handoff retires the success toast, not the failure one, and the
    // two are not the same event: a success is watched (the modal is right there, and the
    // reload that follows is itself the receipt), while a FAILURE routinely lands with
    // nobody looking -- the modal closed, the tab moved on. Swallowing that one would make
    // a failed update the single outcome that arrives in total silence, which is the exact
    // hole `stale` was added to TERMINAL to close. So a failed / errored / stalled update
    // falls through to the sticky "see the activity card" toast like any other job, and
    // the tracker line stays either way.
    if (j.type === "update" && st === "done") { last[j.job_id] = st; return; }
    // HEALTH'S FIX RUN SAYS ITS OWN END (Session W, W4c): "Fixed 11 of 12. 1 couldn't be
    // re-downloaded." with [Show], from lib/brokenFixRun.js, which watches the run itself. The
    // generic line below would add a second toast, call it "done / Added to your gallery.", and
    // turn a run with one refused file into a red error. The tracker line stays.
    if (j.type === "integrity") { last[j.job_id] = st; return; }
    // NOBODY CLICKED IT, SO NOBODY IS TOLD (owner's walk, 2026-09-07: "The automated tasks
    // in the living library stack up completion toasts in the corner -- with the new
    // tracking window I would like to remove the notice toasts completely").
    //
    // ALL FOUR terminal states, not just the successful one -- and that is the difference
    // between this rule and the `update` rule right above it. A retired success toast leans
    // on something else having been watched (the update modal is the receipt); there is
    // nothing to watch for a job the library started by itself at 4am, and the ruling is
    // that the Activity window IS where you see it. So a scheduled sweep that fails, stalls
    // or finishes with errors is a LINE in that window rather than a corner notice, exactly
    // like one that succeeds. Owner-started jobs are untouched: a job you pressed still
    // toasts every one of its outcomes.
    //
    // `scheduled` is server truth -- moonglade_gallery.py's _panel_run writes it onto the
    // job's start event, and the artworks sweep's own log_event carries it for the boot
    // kick, the fifteen-minute tick and the publish kick (Run now, being a click, does not).
    // The tracker reads the same rows and is unaffected.
    if (j.scheduled) { last[j.job_id] = st; return; }
    // A finished job the app only learned of from PixAI's inbox (Sessions R + Y, R2c: started
    // on PixAI's site while the app was closed) is BORN done, so the rule below would read its
    // first appearance as a just-finished job and toast "Added to your gallery". Nobody here
    // pressed it, so nobody is told: it is a quiet line in the Activity window, like a
    // scheduled sweep.
    if (j.via === "inbox") { last[j.job_id] = st; return; }
    if (seeded && !TERMINAL[prev] && TERMINAL[st]) {
      if (st === "done") {
        const mid = (j.media_ids || [])[0] || "";
        // A delete row (2026-09-07: single deletes write one, bulk deletes always did) says what
        // it did; "Added to your gallery." is a generation's sentence and was wrong on both.
        // Likewise a Control Panel maintenance job (Duplicate audit, Catalog stats ...) adds
        // nothing: doneNotice() says "Added to your gallery." only for jobs that add art.
        const dn = doneNotice(j);
        toastShow({
          kind: "ok", title: dn.title,
          msg: dn.msg,
          thumb: mid ? "/thumbs/" + encodeURIComponent(mid) + ".jpg" : null,
        });
      } else if (st === "done_with_errors") {
        toastShow({
          kind: "err", sticky: true, title: (j.label || "Job") + " finished with errors",
          msg: j.error || "Some files failed — see the activity card.",
        });
      } else if (st === "stale") {
        // Deliberately not worded as a failure -- nothing reported one. The server writes the
        // message that says WHICH stall it is (never dispatched vs unreachable); pass it through.
        toastShow({
          kind: "err", sticky: true, title: (j.label || "Job") + " — stalled",
          msg: j.error || "See the activity card.",
        });
      } else {
        toastShow({
          // a refused delete's label already reads "Refused: <reason>"; "failed" on top of it is noise
          kind: "err", sticky: true, title: (j.label || "Job") + (j.type === "delete" ? "" : " failed"),
          msg: j.error || "See the activity card.",
        });
      }
    }
    last[j.job_id] = st;
  });
  seeded = true;
}

/* One listener for the first REAL answer after a page load (a dropped read is not one, so it
   waits for the next): main.jsx hands it to jobs.resume, which picks unfinished generations
   back up. A hook rather than an import: jobs.js already imports this module. */
let firstRows = null;
export function onFirstRows(fn) { firstRows = fn; }

export function refresh() {
  return apiGet("/api/jobs")
    .then((d) => {
      const rows = (d && d.jobs) || [];
      toastTransitions(rows);
      if (firstRows && d && !d.error) {
        const fn = firstRows;
        firstRows = null;
        fn(rows);
      }
      // The release announcement rides this same poll -- it is the one server-truth channel
      // every open tab already runs, so the background update check reaches a person wherever
      // they are without a second loop. updateStore decides whether it is news; it announces
      // and never applies. (Server: update_notice() in moonglade_gallery.py.)
      //
      // Only on a real answer. api.js turns a dropped read into {error}, which carries no
      // `update` field -- passing that on would read as "nothing is out" and blank a standing
      // notice over one blip, exactly the way the release check refuses to cache a failure.
      if (d && !d.error) noteUpdate(d.update);
      // A sentence the server asks every open tab to say once per server start (3.20: things
      // outside the app that still name its old files, with a Fix them button). Same poll,
      // same rule: only on a real answer.
      if (d && !d.error) noteServerNotice(d.notice);
      // The inbox's live count rides this same poll for the same reason (Sessions R + Y,
      // R4b): the live mirror counts PixAI's newNotification and this payload carries it.
      // Handed to whoever listens (inbox/inboxStore.js, in the gallery's shells only).
      if (d && !d.error && d.inbox) pollListeners.forEach((fn) => { try { fn(d.inbox); } catch { /* its own */ } });
      // The LIST leaves out maintenance (notify/trackerRows.js); the transition rules above
      // read every row, and the poll cadence below counts every running one.
      allRunning = rows.filter((j) => (j.status || "running") === "running").length;
      jobs = trackerRows(rows);
      emit();
    })
    .catch(() => {});
}

function schedule() {
  if (timer) clearTimeout(timer);
  const busy = allRunning > 0;
  timer = setTimeout(() => {
    if (document.hidden) { schedule(); return; }
    refresh().then(schedule);
  }, busy ? 2500 : 7000);
}

/* Listeners for the poll's `inbox` field: {seq, connects} from the live mirror. */
const pollListeners = new Set();
export function onInboxLive(fn) {
  pollListeners.add(fn);
  return () => pollListeners.delete(fn);
}

export function dismiss(id) {
  apiPost("/api/jobs/dismiss", { job_id: id })
    .then(() => { delete last[id]; refresh(); });
}

export function clearFinished() {
  apiPost("/api/jobs/dismiss", { finished: true }).then(refresh);
}

// Called once by installNotify() (the DOMContentLoaded equivalent). Idempotent.
export function start() {
  if (started) return;
  started = true;
  open = readOpen();
  emit();
  refresh().then(schedule);
}
