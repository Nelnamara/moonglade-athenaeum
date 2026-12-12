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
  templateDefaults, templateBlocked, TEMPLATE_UNAVAILABLE,
} from "../../gallery/src/gen/videoDrawerCore.js";
import { fetchVideoCatalog, resetVideoCatalog, RETRY_MS } from "../../gallery/src/gen/videoCatalog.js";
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
  clipSeconds: 10.041667, defaults: { seconds: 10, ratio: null, audio: null }, defaultSeconds: 10,
  fill: [{ path: "/referenceVideo/prompt", value: "x" }], imageIndex: 0,
};
const TSUBAKI = { ...DOOR, toolId: "cozy-room", recipeId: "77", engine: "tbkv1.0", engineLabel: "Tsubaki Video Flash",
  slots: [{ kind: "text", owner: "pixai" }, { kind: "image", owner: "user" }, { kind: "duration" }, { kind: "aspectRatio" }],
  clipSeconds: 0, defaults: { seconds: 10, ratio: "9:16", audio: "none" }, defaultSeconds: 10 };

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
  test("the clip's seconds: the catalog's raw clipSeconds; a clip of unknown length hides the template", () => {
    assert.equal(templateClipSeconds(DOOR), 10.041667, "unrounded, as the server counts it");
    assert.equal(templateClipSeconds({ slots: [{ kind: "video", owner: "pixai", duration: 5.04 }] }), 5.04);
    assert.equal(templateClipSeconds(TSUBAKI), 0);
    assert.equal(templateUsable({ ...DOOR, slots: [...DOOR.slots.slice(0, 2), { kind: "video", owner: "pixai", duration: null }] }), false,
      "never guessed as 15 s");
  });
  test("the slider's top on a raw clip is the server's floor(30 - raw + 0.25), not the rounded one's", () => {
    // 10.254 rounds to 10.25, whose top would be 20; PixAI's limit on the raw seconds gives 19.
    const s = drawer();
    applyTemplate(s, { ...DOOR, clipSeconds: 10.254 });
    assert.equal(durationRange(s.model, inputSeconds(s)).hi, 19);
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
    assert.equal(p.ratio, "16:9", "no ratio in the recipe: the owner's");
    assert.equal(p.audio, true, "no audio in the recipe: the owner's");
  });
  test("the recipe's ratio and audio are where the form starts, and stay the owner's (C5 defaults)", () => {
    const s = drawer({ ratio: "adaptive", audioGen: true });
    applyTemplate(s, TSUBAKI);
    assert.equal(s.ratio, "9:16", "the recipe's ratio");
    assert.equal(s.audioGen, true, "audio 'none' is PixAI's SE Only: audio on");
    assert.equal(s.audioLanguage, "none");
    assert.equal(ratioOffered(s), true, "never hidden by a template");
    assert.equal(audioOffered(s), true, "never locked by a template");
    s.ratio = "1:1"; s.audioGen = true;
    const p = buildPayload(s, "");
    assert.equal(p.ratio, "1:1", "the owner changed it");
    assert.equal(p.audio, true);
    const t = drawer({ audioGen: false, audioLanguage: "english" });
    applyTemplate(t, { ...TSUBAKI, defaults: { seconds: 5, ratio: null, audio: "japanese" } });
    assert.equal(t.audioGen, true);
    assert.equal(t.audioLanguage, "japanese", "a language = audio on in that language");
    assert.equal(t.ratio, "16:9", "no ratio in the recipe: the owner's stays");
    assert.deepEqual(templateDefaults({ defaultSeconds: 7 }), { seconds: 7, ratio: null, audio: null },
      "the first 3.24 shape still reads");
    applyTemplate(t, null);
    assert.equal(t.audioGen, false, "Remove puts the owner's audio back");
    assert.equal(t.audioLanguage, "english");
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

describe("the Loom's echo after a template pick, and Remove (review M2)", () => {
  test("pick on V4.0 Lite -> the echo prefill -> Remove: back on V4.0 Lite with the owner's refs", () => {
    const s = drawer({ mode: "r2v", slots: [null], imgSlots: [REF(1), REF(2)], vidSlots: [REF("V1")],
      audSlot: { media_id: "A1", filename: "a" }, model: "v4.0.1", duration: 8, ratio: "adaptive" });
    applyTemplate(s, DOOR);
    assert.equal(s.model, "v4.2.1");
    // The Loom's one echo prefill after mg-template-commit: the same shot, its template stated,
    // the template's engine and length, and the shot's own (empty) banks.
    applyPrefill(s, { same_shot: true, video_model: "v4.2.1", mode: "r2v", duration: 10, template: DOOR,
      images: [], video_refs: [], audio_ref: null });
    assert.equal(s.template && s.template.toolId, "open-the-door", "the echo keeps the template");
    assert.equal(s.preTemplate && s.preTemplate.model, "v4.0.1", "and the drawer as it was before it");
    removeTemplate(s);
    assert.equal(s.template, null);
    assert.equal(s.model, "v4.0.1");
    assert.equal(s.mode, "r2v");
    assert.equal(s.duration, 8);
    assert.deepEqual(s.imgSlots.map((x) => x && x.media_id), ["1", "2"]);
    assert.deepEqual(s.vidSlots.map((x) => x && x.media_id), ["V1"]);
    assert.equal(s.audSlot && s.audSlot.media_id, "A1");
    const p = buildPayload(s, "mine");
    assert.equal(p.video_model, "v4.0.1");
    assert.equal(p.template, undefined);
    assert.deepEqual(p.video_refs, ["V1"]);
  });
  test("an echo naming ANOTHER template still replaces it", () => {
    const s = drawer();
    applyTemplate(s, DOOR);
    applyPrefill(s, { same_shot: true, template: TSUBAKI, images: [REF(9)] });
    assert.equal(s.template.toolId, "cozy-room");
  });
});

describe("a shot whose template the drawer cannot apply (review H1)", () => {
  test("held as missing: Go and the price blocked, nothing dropped silently", () => {
    const s = drawer();
    applyPrefill(s, { mode: "r2v", video_model: "v4.2.1", images: [REF(3)], template: null, template_missing: "open-the-door" });
    assert.equal(templateBlocked(s), true);
    assert.equal(s.templateMissing, "open-the-door");
    assert.match(TEMPLATE_UNAVAILABLE, /isn't available right now — nothing will be sent/);
    applyPrefill(s, { same_shot: true, duration: 9 });
    assert.equal(templateBlocked(s), true, "the same shot's echo keeps it");
    applyTemplate(s, DOOR);
    assert.equal(templateBlocked(s), false, "the catalog's copy, once it lands, clears it");
    assert.equal(s.template.toolId, "open-the-door");
    applyPrefill(s, { mode: "r2v", template: null, template_missing: "open-the-door" });
    applyPrefill(s, { mode: "i2v", video_model: "v4.0.1", images: [REF(5)], template: null });
    assert.equal(templateBlocked(s), false, "another shot without a template clears it");
  });
});

describe("the catalog read (gallery/src/gen/videoCatalog.js, review H1)", () => {
  const answers = [];
  let calls = 0, now = 1000;
  const reply = (body) => ({ ok: true, status: 200, json: async () => body, headers: { get: () => null } });
  const run = async (fn) => {
    const realFetch = globalThis.fetch;
    globalThis.fetch = async () => { calls += 1; const a = answers.shift(); if (a instanceof Error) throw a; return reply(a); };
    try { await fn(); } finally { globalThis.fetch = realFetch; }
  };
  test("a failed or template-less answer is read again after the backoff; a full one is kept", async () => {
    await run(async () => {
      calls = 0; now = 1000;
      resetVideoCatalog(() => now);
      answers.push(new Error("down"));
      assert.equal(await fetchVideoCatalog(), null);
      assert.equal(calls, 1);
      assert.equal(await fetchVideoCatalog(), null, "inside the backoff: no new read");
      assert.equal(calls, 1);
      now += RETRY_MS;
      answers.push({ models: [], templates: [] });
      assert.deepEqual((await fetchVideoCatalog()).templates, []);
      assert.equal(calls, 2, "after the backoff the failure is read again");
      now += RETRY_MS;
      answers.push({ models: [], templates: [DOOR] });
      assert.equal((await fetchVideoCatalog()).templates.length, 1, "an empty template list is not kept for the page");
      assert.equal(calls, 3);
      now += 10 * RETRY_MS;
      assert.equal((await fetchVideoCatalog()).templates.length, 1);
      assert.equal(calls, 3, "an answer with templates is kept");
      resetVideoCatalog();
    });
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
  test("a template shot sends Multi-reference and only its first picture (review L4)", () => {
    const thumbs = { t1: "111", t2: "222", t3: "333" };
    const proj = { draft: false, acts: [], assets: [] };
    const c = card({ mode: "V2V", recipe: { recipe_id: "2088069539411259426", tool_id: "open-the-door", model: "v4.2.1" },
      refs: [{ id: "r1", kind: "image", thumbId: "t1", tag: "@image1" }, { id: "r2", kind: "image", thumbId: "t2", tag: "@image2" },
        { id: "r3", kind: "image", thumbId: "t3", tag: "@image3" }] });
    const p = shotPayload({ c }, proj, (id) => thumbs[id] || "");
    assert.equal(p.mode, "R2V");
    assert.equal(p.images.length, 1);
    const plain = shotPayload({ c: { ...c, recipe: null, mode: "R2V" } }, proj, (id) => thumbs[id] || "");
    assert.equal(p.images[0], plain.images[0], "the shot's first picture");
    assert.ok(plain.images.length > 1, "a plain shot keeps all of them");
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
