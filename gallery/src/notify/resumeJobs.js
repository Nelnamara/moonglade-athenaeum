/* notify/resumeJobs.js -- which jobs a freshly loaded page picks back up, and nothing else.
   PURE: no DOM, no fetch, no module state (loom/test/resume-jobs.test.js drives it directly).

   A poll chain lives in its tab (notify/jobs.js), so a reload ends it. Until 2026-12-11 nothing
   started it again: the owner's first V4.2 video finished at 21:00 and reached the library at
   21:14, when the live mirror's sweep happened on it, because the page had been reloaded while
   it was queued.

   Only generations this app's own pages sent (`source` "web", or a server-written row with no
   source). A website task belongs to the live mirror and a CLI job to its own process. Only a
   numeric id is a PixAI task: a panel or delete job has a word in it, and asking PixAI for one
   would be refused. */

import { STALE_AT_MS } from "./pollCadence.js";

export function resumable(rows, now) {
  return (rows || [])
    .filter((j) => j
      && (j.status || "running") === "running"
      && j.type === "generate"
      && (j.source || "web") === "web"
      && /^\d{6,}$/.test(String(j.job_id || "")))
    .map((j) => {
      /* The job's own age, so an old render resumes at the slow cadence it had reached. Never
         older than the last step: the 6h ceiling counts watching, and a reload is how a person
         asks for more of it. Never in the future either (a phone's clock can run behind). */
      const began = (Number(j.started_at) || 0) * 1000 || now;
      return { id: String(j.job_id), startedAt: Math.min(now, Math.max(began, now - STALE_AT_MS)) };
    });
}
