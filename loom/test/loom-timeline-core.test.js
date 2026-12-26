import { test, describe } from "node:test";
import assert from "node:assert/strict";
import { timelinePlan } from "../src/loom-timeline-core.js";
import { edlPlan } from "../src/loom-edl-core.js";
import { splitCardAt } from "../src/loom-mutations.js";

/* THE iMOVIE TIMELINE's shot list: the same shots, takes and trims Play, ⇧ Render and the EDL
   use. The times become frames on the server (moonglade/loom_timeline.py). */
const card = (id, extra = {}) => ({ id, title: "", status: "done", mode: "I2V", duration: 5, trimIn: 0, trimOut: null,
  resultMid: "7" + id.replace(/\D/g, "").padStart(3, "0"), actualDur: 5, cast: [], refs: [], prompt: "p", ...extra });
const board = (acts) => ({ name: "Moonwell", assets: [],
  acts: acts.map((cards, i) => ({ id: "a" + i, name: "Act " + (i + 1), cards })) });

describe("timelinePlan", () => {
  test("board order, across acts, with each shot's code, title and act", () => {
    const { shots, skipped } = timelinePlan(board([[card("c1", { title: "Opening" }), card("c2", { resultMid: "" })], [card("c3")]]));
    assert.deepEqual(shots.map((s) => [s.mid, s.code, s.title, s.act]),
      [["7001", "A·01", "Opening", "Act 1"], ["7003", "B·01", "", "Act 2"]]);
    assert.deepEqual(skipped, ["A·02"]);
    assert.deepEqual([shots[0].in, shots[0].out, shots[0].crop, shots[0].own_audio], [0, null, null, false]);
  });
  test("the ★ take's clip with the card's own trims and crop", () => {
    const takes = [{ id: "t1", n: 1, mid: "7101", trimIn: 0, trimOut: null, dur: 5 },
      { id: "t2", n: 2, mid: "7102", trimIn: 0, trimOut: null, dur: 6 }];
    const crop = { x: 0.1, y: 0, w: 0.5, h: 0.5 };
    const [s] = timelinePlan(board([[card("c1", { resultMid: "7102", takes, selectedTake: 2, takeSeq: 2, trimIn: 1, trimOut: 2.5, crop })]])).shots;
    assert.deepEqual([s.mid, s.in, s.out, s.crop], ["7102", 1, 2.5, crop]);
  });
  test("a shot with its own sound says so", () => {
    const { shots } = timelinePlan(board([[card("c1", { audioGen: true }), card("c2")]]));
    assert.deepEqual(shots.map((s) => s.own_audio), [true, false]);
  });
  test("the same clips as the edit decision list, a split included", () => {
    const p = splitCardAt(board([[card("c1", { actualDur: 8, duration: 8 }), card("c2")]]), "a0", "c1", 3, "c1b");
    const { shots } = timelinePlan(p);
    assert.deepEqual(shots.map((x) => x.mid), edlPlan(p).clips.map((c) => c.mid));
    assert.deepEqual(shots.map((x) => [x.in, x.out]).slice(0, 2), [[0, 3], [3, null]]);
  });
  test("an empty or broken board is no shots", () => {
    assert.deepEqual(timelinePlan(null), { shots: [], skipped: [] });
    assert.deepEqual(timelinePlan({ acts: [] }), { shots: [], skipped: [] });
  });
});
