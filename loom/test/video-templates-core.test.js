import "./fixtures/pin-video-clock.js";
import { test, describe } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
import {
  DURATION_RANGE, MAX_TOTAL, durationRange, clampDuration, rangeText, inputSeconds,
  catalogTemplates, templateSlotRole, templateUsable, templateWords, templateClipSeconds,
  applyTemplate, removeTemplate, applyPrefill, buildPayload, applyModelGating, ratioOffered, audioOffered,
  VIDEO_PREFS_KEY, defaultQuality, savedQuality, openingQuality,
} from "../../gallery/src/gen/videoDrawerCore.js";
import { modelCards } from "../../gallery/src/gen/videoModelCardsCore.js";
import { shotPayload, shotSendBody, engineOf, shotModeOf, shotTemplate, renderingLine } from "../src/loom-core.js";

/* 3.24: the length slider's range (DESIGN_3.24 3.2 and 4; contract C1) and the video templates
   (DESIGN_3.24 5; contracts C2, C3 and C5). The pure half: what a template does to the drawer,
   what goes out, and the Loom shot that holds one. The drawer's paint is VideoDrawer.jsx's. */

const REF = (id, extra) => ({ media_id: String(id), thumb: "/thumbs/" + id + ".jpg", ...(extra || {}) });
const drawer = (o = {}) => ({
  mode: "i2v", slots: [REF(111)], imgSlots: [null], vidSlots: [null], audSlot: null,
  model: "v4.0.1", duration: 8, camera: "unset", quality: "basic", channel: "normal",
  audioGen: true, audioLanguage: "english", videoHelper: false, negative: "", modeNote: "", ratio: "16:9",
  template: null, preTemplate: null, ...o,
});
// open-the-door as the catalog answers it (C2 + C5).
const DOOR = {
  toolId: "open-the-door", recipeId: "2088069539411259426", name: "Open the door", engine: "v4.2.1",
  engineLabel: "V4.2 Lite", membershipTier: null, art: null, prompt: "Use @video1 as the reference…",
  slots: [{ kind: "text", owner: "pixai", duration: null }, { kind: "image", owner: "user", duration: null },
    { kind: "video", owner: "pixai", duration: 10.04 }, { kind: "setting", owner: "user", duration: null }],
  clipSeconds: 10.04, defaultSeconds: 10, userSettings: ["aspectRatio", "audio"],
  fill: [{ path: "/referenceVideo/prompt", value: "x" }], imageIndex: 0,
};
const TSUBAKI = { ...DOOR, toolId: "cozy-room", recipeId: "77", engine: "tbkv1.0", engineLabel: "Tsubaki Video Flash",
  slots: [{ kind: "text", owner: "pixai" }, { kind: "image", owner: "user" }, { kind: "duration" }, { kind: "aspectRatio" }],
  clipSeconds: 0, defaultSeconds: 10, userSettings: ["aspectRatio"] };

describe("the length range (C1)", () => {
  test("the table is the contract's, and every whole second fits", () => {
    assert.deepEqual(DURATION_RANGE["v4.2"], [5, 30, 1]);
    assert.deepEqual(DURATION_RANGE["v3.0.2"], { stops: [5, 10] });
    assert.deepEqual(MAX_TOTAL, { "v4.2": 30, "v4.2.1": 30 });
    assert.deepEqual(durationRange("v4.2.1"), { lo: 5, hi: 30, step: 1 });
    assert.deepEqual(durationRange("v2.7"), { stops: [5, 6, 10] }, "a read-only engine keeps its old lengths");
    assert.equal(rangeText(durationRange("tbkv1.0")), "5–15 s");
    assert.equal(rangeText(durationRange("v3.0.2")), "5 or 10 s");
  });
  test("V4.2: reference video seconds + output <= 30, never below 5", () => {
    assert.equal(durationRange("v4.2", 10.04).hi, 20, "PixAI's form: floor(30 - 10.04 + 0.25)");
    assert.equal(durationRange("v4.2", 10.9).hi, 19, "10.9 + 20 passes PixAI's 30.25");
    assert.equal(durationRange("v4.2", 27).hi, 5);
    assert.equal(durationRange("v4.0", 10).hi, 15, "no total rule on V4.0");
    assert.equal(clampDuration("v4.2", 25, 10.04), 20);
    assert.equal(clampDuration("v4.2", 12.6), 13);
    assert.equal(clampDuration("v3.0.2", 8), 10);
    assert.equal(clampDuration("tbkv1.0", "x"), 5);
  });
  test("inputSeconds counts the owner's sent video refs on V4.2 (known seconds only), Multi-Reference only", () => {
    const s = drawer({ model: "v4.2", mode: "r2v", imgSlots: [REF(1)], vidSlots: [REF("V1", { duration: 6 }), REF("V2", { duration: 4 }), REF("V3", { duration: 9 })] });
    assert.equal(inputSeconds(s), 10, "V4.2 sends two video refs: 6 + 4");
    assert.equal(inputSeconds(s, "v4.0"), 0, "no total rule there");
    assert.equal(inputSeconds({ ...s, mode: "i2v" }), 0);
    s.duration = 30;
    applyModelGating(s);
    assert.equal(s.duration, 20);
  });
});

describe("which templates the shelf shows", () => {
  test("a known engine and known slot kinds only; names in words", () => {
    assert.equal(templateUsable(DOOR), true);
    assert.equal(templateUsable(TSUBAKI), true);
    assert.equal(templateUsable({ ...DOOR, engine: "v3.2" }), false, "an engine no picker offers");
    assert.equal(templateUsable({ ...DOOR, slots: [...DOOR.slots, { kind: "mask", owner: "user" }] }), false, "an unknown slot kind");
    assert.equal(templateSlotRole({ kind: "audio" }), "audio");
    assert.equal(templateWords("open-the-door"), "Open the door");
    const shown = catalogTemplates({ templates: [DOOR, { ...DOOR, toolId: "x-y", engine: "v9" }, { ...TSUBAKI, name: "" }] });
    assert.deepEqual(shown.map((t) => t.name), ["Open the door", "Cozy room"]);
    assert.deepEqual(catalogTemplates(null), []);
  });
  test("the clip's seconds: the catalog's clipSeconds, else 15 per clip without a duration", () => {
    assert.equal(templateClipSeconds(DOOR), 10.04);
    assert.equal(templateClipSeconds({ slots: [{ kind: "video", owner: "pixai" }] }), 15);
    assert.equal(templateClipSeconds(TSUBAKI), 0);
  });
});

describe("applying a template, and Remove", () => {
  test("locks the engine, Multi-Reference, carries the picture, starts at its own length", () => {
    const s = drawer({ duration: 25 });
    applyTemplate(s, DOOR);
    assert.equal(s.model, "v4.2.1");
    assert.equal(s.mode, "r2v");
    assert.deepEqual(s.imgSlots.map((x) => x && x.media_id), ["111"], "the owner's picture is 'Your picture'");
    assert.equal(s.duration, 10, "defaultSeconds, inside 5-20");
    s.model = "v4.0";
    applyModelGating(s, true);
    assert.equal(s.model, "v4.2.1", "nothing moves the engine off the template's");
    s.duration = 30;
    applyModelGating(s);
    assert.equal(s.duration, 20, "floor(30 - the clip's 10.04 s + 0.25)");
  });
  test("what goes out: the template's two ids, never the fill; no owner video or audio refs", () => {
    const s = drawer({ vidSlots: [REF("V1")], audSlot: { media_id: "A1" } });
    applyTemplate(s, DOOR);
    const p = buildPayload(s, "my own words");
    assert.deepEqual(p.template, { recipe_id: "2088069539411259426", tool_id: "open-the-door" });
    assert.equal(p.mode, "R2V");
    assert.equal(p.video_model, "v4.2.1");
    assert.deepEqual(p.images, ["111"]);
    assert.deepEqual(p.video_refs, []);
    assert.deepEqual(p.audio_refs, []);
    assert.equal(p.prompt, DOOR.prompt, "the recipe's prompt, shown read-only");
    assert.ok(!("fill" in p.template));
    assert.equal(p.ratio, "16:9", "aspectRatio is the owner's here");
    assert.equal(p.audio, true, "audio is the owner's here");
  });
  test("a setting the template does not leave to the owner is hidden or locked", () => {
    const s = drawer();
    applyTemplate(s, { ...DOOR, userSettings: [] });
    assert.equal(ratioOffered(s), false);
    assert.equal(audioOffered(s), false);
    const p = buildPayload(s, "");
    assert.equal(p.ratio, undefined);
    assert.equal(p.audio, false);
  });
  test("Remove (or the same card again) puts the drawer back: engine, mode, length, slots", () => {
    const s = drawer({ vidSlots: [REF("V1")] });
    const before = JSON.stringify({ model: s.model, mode: s.mode, duration: s.duration, slots: s.slots, vidSlots: s.vidSlots });
    applyTemplate(s, DOOR);
    applyTemplate(s, TSUBAKI);          // switching templates keeps the first "before"
    assert.equal(s.model, "tbkv1.0");
    applyTemplate(s, TSUBAKI);          // the same card again removes it
    assert.equal(s.template, null);
    assert.equal(JSON.stringify({ model: s.model, mode: s.mode, duration: s.duration, slots: s.slots, vidSlots: s.vidSlots }), before);
    assert.equal(buildPayload(s, "x").template, undefined, "no template key once removed");
    removeTemplate(s);                  // nothing on: harmless
    assert.equal(s.model, "v4.0.1");
  });
  test("the cards: other engines read 'set by template' and are not quoted", () => {
    const s = drawer();
    applyTemplate(s, DOOR);
    const cards = modelCards(s);
    for (const c of cards) {
      if (c.value === "v4.2.1") { assert.equal(c.locked, false); assert.ok(c.cells[0].key); }
      else { assert.equal(c.locked, true, c.value); assert.equal(c.cells[0].key, ""); }
    }
  });
  test("a prefill for another shot drops the template; the same shot keeps it; one can name it", () => {
    const s = drawer();
    applyTemplate(s, DOOR);
    applyPrefill(s, { same_shot: true, duration: 12 });
    assert.equal(s.template && s.template.toolId, "open-the-door");
    applyPrefill(s, { mode: "i2v", video_model: "v4.0.1", images: [REF(5)] });
    assert.equal(s.template, null);
    applyPrefill(s, { mode: "r2v", video_model: "v4.0.1", images: [REF(6)], template: TSUBAKI });
    assert.equal(s.model, "tbkv1.0");
    assert.deepEqual(buildPayload(s, "").images, ["6"]);
  });
});

describe("the Loom: a shot that holds a template (DESIGN_3.24 5.5)", () => {
  const project = { draft: false, acts: [], assets: [] };
  const card = (extra) => ({ id: "c1", mode: "I2V", duration: 40, prompt: "p", cast: [], refs: [],
    openFrame: { thumbId: "", source: "" }, closeFrame: { thumbId: "", source: "" }, videoModel: "v4.0.1", ...extra });
  test("a plain shot's length is clamped by the range function; no template key", () => {
    const p = shotPayload({ c: card() }, project, () => "");
    assert.equal(p.duration, 15);
    assert.equal("template" in p, false);
  });
  test("the shot records what mg-template-commit carries; the design note's spelling reads the same", () => {
    const c = card({ recipe: { recipe_id: "2088069539411259426", tool_id: "open-the-door", name: "Open the door", model: "v4.2.1" } });
    assert.deepEqual(shotTemplate(c), { recipe_id: "2088069539411259426", tool_id: "open-the-door", name: "Open the door", model: "v4.2.1" });
    assert.deepEqual(shotPayload({ c }, project, () => "").template, { recipe_id: "2088069539411259426", tool_id: "open-the-door" });
    assert.equal(shotTemplate(card({ recipe: null })), null, "Remove clears it");
    assert.equal(shotTemplate(card({ recipe: { name: "no ids" } })), null);
  });
  test("the send record line names the template", () => {
    assert.equal(renderingLine(card(), "1234567890"), "Rendering… (task 567890)");
    assert.equal(renderingLine(card({ recipe: { recipe_id: "1", tool_id: "open-the-door", name: "Open the door" } }), "99"),
      "Rendering… (task 99) · template Open the door");
    assert.equal(renderingLine(undefined, "7"), "Rendering… (task 7)");
  });
  test("the template holds the engine and the mode, and its two ids ride the render body", () => {
    const c = card({ recipe: { id: "2088069539411259426", toolId: "open-the-door", model: "v4.2.1" } });
    assert.equal(engineOf(c), "v4.2.1");
    assert.equal(shotModeOf(c), "R2V");
    const p = shotPayload({ c }, project, () => "");
    assert.deepEqual(p.template, { recipe_id: "2088069539411259426", tool_id: "open-the-door" });
    assert.equal(p.video_model, "v4.2.1");
    assert.equal(p.duration, 30, "the engine's range; the clip's seconds are the server's to count");
    const body = shotSendBody(p, { boardId: "b", cardId: "c1", submitId: "s" });
    assert.deepEqual(body.template, p.template);
  });
});

describe("quality opens on the saved choice, else the engine's default (DESIGN_3.24 3.3)", () => {
  test("V4.2 and V4.2 Lite start on Basic; the rest on Professional", () => {
    assert.equal(defaultQuality("v4.2"), "basic");
    assert.equal(defaultQuality("v4.2.1"), "basic");
    for (const m of ["v4.0", "v4.0.1", "tbkv1.0", "tbkv1.0.1", "v3.0.2"]) assert.equal(defaultQuality(m), "professional", m);
  });
  test("one saved choice, kept whatever the engine; a bad stored value is no choice", () => {
    assert.equal(VIDEO_PREFS_KEY, "gen.video");
    assert.equal(openingQuality(savedQuality({ quality: "professional" }), "v4.2"), "professional");
    assert.equal(openingQuality(savedQuality({ quality: "basic" }), "v4.0"), "basic");
    for (const bad of [null, "basic", [], { quality: "ultra" }, { quality: 1 }]) {
      assert.equal(savedQuality(bad), "", JSON.stringify(bad));
      assert.equal(openingQuality(savedQuality(bad), "v4.2"), "basic");
    }
  });
});

describe("the Loom host keeps a shot's template (master-storyboard.jsx source guards)", () => {
  const here = path.dirname(fileURLToPath(import.meta.url));
  const ms = readFileSync(path.join(here, "../master-storyboard.jsx"), "utf8").replace(/\r\n/g, "\n");
  test("mg-template-commit lands on the shot as card.recipe; null clears it", () => {
    const h = ms.slice(ms.indexOf('el.addEventListener("mg-template-commit"'), ms.indexOf('el.addEventListener("mg-channel-commit"'));
    assert.ok(h.length > 0);
    assert.match(h, /const next = \{ \.\.\.c, recipe,/);
    assert.match(h, /: null;/);
  });
  test("the prefill hands the template back, and re-runs when it changes", () => {
    assert.match(ms, /template: shotTemplate\(active\.c\) \? \{ tool_id: shotTemplate\(active\.c\)\.tool_id/);
    assert.match(ms, /active\.c\.recipe,\n/);
  });
  test("every running line of a video render is the send record line", () => {
    assert.equal((ms.match(/msg: "Rendering… \(task "/g) || []).length, 0);
    assert.ok((ms.match(/msg: renderingLine\(/g) || []).length >= 3);
  });
});

describe("VideoDrawer source guards (the mounted harness needs a node_modules this suite may lack)", () => {
  const here = path.dirname(fileURLToPath(import.meta.url));
  const vd = readFileSync(path.join(here, "../../gallery/src/components/VideoDrawer.jsx"), "utf8").replace(/\r\n/g, "\n");
  test("the slider asks once, 400 ms after it stops -- never per tick", () => {
    assert.match(vd, /const SLIDE_SETTLE_MS = 400;/);
    const slide = vd.slice(vd.indexOf("const slideTo = "), vd.indexOf("const onSlideKey"));
    assert.ok(slide.indexOf("reprice(") > slide.indexOf("setTimeout("), "the only re-price is inside the settle timer");
    assert.match(vd, /if \(!cardsOn \|\| cardBusy\.current \|\| sliding\.current\) return;/, "the cards wait for the slider too");
  });
  test("the shelf reads the catalog's usable templates; the engine pick refuses a locked engine", () => {
    assert.match(vd, /const templates = catalogTemplates\(catRef\.current\);/);
    assert.match(vd, /if \(st\.current\.template && v !== st\.current\.template\.engine\) return;/);
    assert.match(vd, /Model set by the template/);
  });
  test("quality: the saved choice through the account prefs store, never in the Loom", () => {
    assert.match(vd, /import \{ accountPrefs \} from "\.\.\/hooks\/useAccountPrefs\.js";/);
    assert.match(vd, /if \(loomCtx \|\| qPinned\.current\) return;\n    st\.current\.quality = openingQuality\(qSaved\.current, st\.current\.model\);/);
    assert.match(vd, /store\.set\(VIDEO_PREFS_KEY, /);
    assert.match(vd, /st\.current\.quality = v; rerender\(\); reprice\(\); saveQuality\(v\); \}\}/);
  });
  test("mg-template-commit carries {recipe_id, tool_id, name}", () => {
    assert.match(vd, /recipe: on \? \{ recipe_id: String\(on\.recipeId\), tool_id: String\(on\.toolId\), name: String\(on\.name \|\| ""\)/);
  });
});
