import { test } from "node:test";
import assert from "node:assert/strict";
import { missingPicturesLine, coveredLine } from "../src/loom-core.js";

const p = (prompt, images, o = {}) => ({ mode: "R2V", prompt, images, ...o });

test("a prompt naming a picture that is not attached is said, once per picture, in order", () => {
  assert.equal(missingPicturesLine(p("@image1 then @image2, her from @image3. @image3 again", ["a", "b"])),
    "The prompt mentions @image3, but only 2 pictures are attached.");
  assert.equal(missingPicturesLine(p("@image4 @image2 @image3", ["a"])),
    "The prompt mentions @image2, @image3 and @image4, but only 1 picture is attached.");
  assert.equal(missingPicturesLine(p("@image1", [])), "The prompt mentions @image1, but no pictures are attached.");
  assert.equal(missingPicturesLine(p("@image0", ["a"])), "The prompt mentions @image0, but only 1 picture is attached.");
  assert.equal(missingPicturesLine(p("@image10", ["a", "b"], { mode: "V2V" })),
    "The prompt mentions @image10, but only 2 pictures are attached.", "ten is not one");
});

test("nothing to say: every mention has its picture, a frame mode, a template, no payload", () => {
  assert.equal(missingPicturesLine(p("@image1the same angle, @image2", ["a", "b"])), "");
  assert.equal(missingPicturesLine(p("no mentions", ["a"])), "");
  assert.equal(missingPicturesLine(p("@image3", ["a"], { mode: "I2V" })), "");
  assert.equal(missingPicturesLine(p("@image3", ["a", "b"], { mode: "FLF" })), "");
  assert.equal(missingPicturesLine(p("@image3", ["a"], { template: { tool_id: "1" } })), "");
  assert.equal(missingPicturesLine(null), "");
});

test("a covered job says how many cards it takes", () => {
  assert.equal(coveredLine({ free: true, cards_needed: 6 }, "this shot"), "6 free cards cover this shot.");
  assert.equal(coveredLine({ free: true, cards_needed: 1 }, "this shot"), "A free card covers this shot.");
  assert.equal(coveredLine({ free: true }), "A free card covers this.");
});
