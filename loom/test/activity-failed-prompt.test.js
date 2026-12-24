import { test } from "node:test";
import assert from "node:assert/strict";
import { render, query, loadModule } from "../test-support/render.mjs";

/* A failed run's prompt in Activity (owner, 2026-12-23: "id really like to be able to recover the
   prompt from it"). The server half is dev/tests/test_task_prompt.py. */
const ROW = "gallery/src/notify/ActivityRow.jsx";
const job = (o) => ({ job_id: "2092683996366565401", type: "loom", status: "failed", label: "A·01",
  ts: 1700000000, started_at: 1699999990, ...o });

test("only a PixAI run that failed or stalled offers its prompt", async () => {
  const { promptRecoverable } = await loadModule(ROW);
  assert.equal(promptRecoverable(job()), true);
  assert.equal(promptRecoverable(job({ status: "stale" })), true);
  for (const o of [{ status: "done" }, { status: "running" }, { job_id: "panel-sync-1" }, { job_id: "" }]) {
    assert.equal(promptRecoverable(job(o)), false, JSON.stringify(o));
  }
});

test("the row reads it only once open", async () => {
  const shut = query(await render(ROW, "default", { job: job(), expanded: false }));
  assert.doesNotMatch(shut.byClass("at-row")[0].text, /Prompt/);
  const open = query(await render(ROW, "default", { job: job(), expanded: true }));
  assert.match(open.byClass("at-detail")[0].text, /Prompt\s*Reading it from PixAI…/);
});

test("the whole prompt is shown with a copy button; a failed read says so and offers neither", async () => {
  const text = "@image1 walks in.\n\nKeep consistent";
  const ok = query(await render(ROW, "FailedPrompt", { taskId: "1", got: { prompt: text } }));
  assert.equal(ok.byClass("at-prompt").length, 1);
  assert.match(ok.byClass("at-prompt")[0].text, /@image1 walks in\.[\s\S]*Keep consistent/);
  assert.equal(ok.byClass("at-copy").length, 1);
  for (const [got, words] of [[{ error: "x" }, /Couldn't read it from PixAI/], [{ prompt: "" }, /sent without a prompt/]]) {
    const $ = query(await render(ROW, "FailedPrompt", { taskId: "1", got }));
    assert.match($.byClass("at-dv")[0].text, words);
    assert.equal($.byClass("at-prompt").length + $.byClass("at-copy").length, 0);
  }
});
