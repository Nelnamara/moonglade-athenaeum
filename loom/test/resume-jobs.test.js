import { test, describe, beforeEach, afterEach } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resumable } from "../../gallery/src/notify/resumeJobs.js";
import { STALE_AT_MS } from "../../gallery/src/notify/pollCadence.js";

// Owner's walk 2026-12-11: a page reloaded while a video was queued never asked about it again,
// and it reached the library 14 minutes after PixAI finished it.
const NOW = 1_800_000_000_000;
const row = (over) => ({ job_id: "2088349403318782486", type: "generate", status: "running",
  source: "web", started_at: NOW / 1000 - 60, ...over });
const ids = (rows) => resumable(rows, NOW).map((j) => j.id);

describe("which jobs a page load picks back up", () => {
  test("a running generation of ours, at its own age", () => {
    assert.deepEqual(resumable([row()], NOW), [{ id: "2088349403318782486", startedAt: NOW - 60_000 }]);
    assert.equal(ids([row({ source: undefined, status: undefined })]).length, 1);
  });
  test("nothing finished, stalled, somebody else's, or not a PixAI task", () => {
    for (const over of [{ status: "done" }, { status: "failed" }, { status: "stale" },
      { source: "pixai" }, { source: "cli" }, { type: "delete" }, { type: undefined },
      { job_id: "panel-sync-12" }, { job_id: "" }])
      assert.deepEqual(ids([row(over)]), [], JSON.stringify(over));
    assert.deepEqual(resumable(undefined, NOW), []);
  });
  test("an old job still gets watched, and a clock running behind cannot start it in the future", () => {
    assert.equal(resumable([row({ started_at: NOW / 1000 - 8 * 3600 })], NOW)[0].startedAt, NOW - STALE_AT_MS);
    assert.equal(resumable([row({ started_at: NOW / 1000 + 500 })], NOW)[0].startedAt, NOW);
  });
});

describe("resuming reads and never sends", () => {
  const was = {};
  let calls;
  beforeEach(() => {
    for (const k of ["fetch", "window"]) was[k] = globalThis[k];
    calls = [];
    globalThis.window = new EventTarget();
    globalThis.fetch = async (url, opts) => {
      calls.push({ url: String(url), method: (opts && opts.method) || "GET" });
      return { ok: true, status: 200, json: async () =>
        (String(url).startsWith("/api/task-status") ? { phase: "done", media_ids: ["1"] } : { jobs: [] }) };
    };
  });
  afterEach(() => { for (const k of Object.keys(was)) globalThis[k] = was[k]; });

  test("one status read per job, no POST, and the library is told once", async () => {
    const jobs = await import("../../gallery/src/notify/jobs.js");
    let told = 0;
    globalThis.window.addEventListener("mg-gen-done", () => { told += 1; });
    const rows = [{ ...row(), started_at: Date.now() / 1000 - 60 }];
    jobs.resume(rows);
    jobs.resume(rows);
    await new Promise((r) => setTimeout(r, 30));
    assert.equal(calls.filter((c) => c.url.startsWith("/api/task-status")).length, 1);
    assert.deepEqual(calls.filter((c) => c.method !== "GET"), []);
    assert.equal(told, 1);
  });
});

test("the gallery resumes; the Loom, which follows its own renders, does not", () => {
  const read = (p) => readFileSync(new URL(p, import.meta.url), "utf8");
  assert.match(read("../../gallery/src/main.jsx"), /installNotify\(\{ resumeJobs: true \}\)/);
  assert.doesNotMatch(read("../master-storyboard.jsx"), /resumeJobs/);
});
