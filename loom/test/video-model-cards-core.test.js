import "./fixtures/pin-video-clock.js";
import { test, describe } from "node:test";
import assert from "node:assert/strict";
import {
  cardModes, cardPayload, modelCards, priceLine, cellText, coverLine, pendingPrices,
} from "../../gallery/src/gen/videoModelCardsCore.js";
import { buildPayload, pickerModels, modelCaps, DEFAULT_MODEL, durationRange, catalogOrder } from "../../gallery/src/gen/videoDrawerCore.js";
import { priceKey } from "../../gallery/src/gen/priceProbeCore.js";

/* CHOOSING A VIDEO MODEL: A CARD PER MODEL (3.21.x look pick round 2, topic 4 option C; the board
   is moonglade-internal/design/board/LOOK_BOARD_2026-11-19_round2.html #video). Each card: the
   engine's tags, the shot modes it takes, the price at every length FOR THIS PICTURE (real price
   answers, filling in as they come back -- "pick a picture" with none chosen) and what the free
   card does. These pin the pure half; the drawer asks, one request at a time. */

const fmt = (n) => Number(n).toLocaleString("en-US");
// The drawer's state, as VideoDrawer keeps it: a First Frame shot on the default engine.
const drawer = (o = {}) => ({
  mode: "i2v", slots: [{ media_id: "111", thumb: "/t/111.jpg" }], imgSlots: [null], vidSlots: [null], audSlot: null,
  model: DEFAULT_MODEL, duration: 5, camera: "unset", quality: "professional", channel: "normal",
  audioGen: false, audioLanguage: "english", videoHelper: false, negative: "", modeNote: "", ratio: "adaptive",
  ...o,
});

describe("what a card says about its engine", () => {
  test("each card prices ONE length, the slider's, and names its own range (3.24, board 1A)", () => {
    const cards = modelCards(drawer({ duration: 12 }));
    for (const c of cards) {
      assert.equal(c.cells.length, 1, c.value);
      assert.equal(c.cells[0].d, 12);
    }
    assert.equal(cards.find((c) => c.value === "v4.2").range, "5–30 s");
    assert.equal(cards.find((c) => c.value === "v4.0.1").range, "5–15 s");
    assert.equal(cards.find((c) => c.value === "v3.0.2").range, "5 or 10 s");
  });
  test("an engine the length does not fit says so and is not quoted", () => {
    const cards = modelCards(drawer({ model: "v4.2", duration: 20 }));
    const v40 = cards.find((c) => c.value === "v4.0");
    assert.equal(v40.line, "up to 15 s");
    assert.equal(v40.lineNo, true);
    assert.equal(v40.cells[0].key, "", "nothing to ask PixAI");
    assert.equal(cards.find((c) => c.value === "v3.0.2").line, "5 or 10 s only");
    assert.equal(cards.find((c) => c.value === "v4.2").lineNo, false);
    assert.ok(cards.find((c) => c.value === "v4.2").cells[0].key, "the engine in use is quoted");
    assert.deepEqual(pendingPrices(cards, 20).map((p) => p.payload.video_model).sort(), ["v4.2", "v4.2.1"]);
  });
  test("the shot modes it takes, and the fields it does not (the board's Tsubaki line)", () => {
    assert.equal(cardModes("v4.0.1"), "First Frame · First & Last · Multi-Reference");
    assert.equal(cardModes("tbkv1.0"), "First Frame · First & Last · Multi-Reference · no negative, no camera");
    assert.equal(cardModes("v2.7"), "First Frame");
  });
  test("the cards follow the catalog's engine order, falling back to the built-in one (3.24, C2)", () => {
    const cat = { models: [{ value: "v4.0.1" }, { value: "v4.2.1" }, { value: "v9.9" }, { value: "v3.0.2" }] };
    assert.deepEqual(modelCards(drawer(), { order: catalogOrder(cat) }).map((c) => c.value), ["v4.0.1", "v4.2.1", "v3.0.2"],
      "an engine this table does not know is not shown; one the catalog omits is not shown");
    assert.deepEqual(modelCards(drawer(), { order: catalogOrder({ models: [] }) }).map((c) => c.value),
      ["v4.2", "v4.2.1", "v4.0", "v4.0.1", "tbkv1.0.1", "tbkv1.0", "v3.0.2"], "no catalog: the fallback order");
    assert.equal(catalogOrder(null), null);
  });
  test("one card per engine the picker offers, its tags the engine slab's own chips, the one in use marked", () => {
    const cards = modelCards(drawer());
    assert.deepEqual(cards.map((c) => c.value), pickerModels().map((m) => m.value));
    const cur = cards.filter((c) => c.inUse);
    assert.deepEqual(cur.map((c) => c.value), [DEFAULT_MODEL]);
    for (const c of cards) assert.deepEqual(c.caps, modelCaps(c.value));
  });
});

describe("what a card prices: this drawer's payload with only the engine and the length changed", () => {
  test("the engine in use at the drawer's own length prices exactly what Go would send", () => {
    const s = drawer({ duration: 10 });
    const r = cardPayload(s, s.model, 10, "a walk");
    assert.deepEqual(r.payload, buildPayload(s, "a walk"));
  });
  test("another engine is gated as a pick would gate it -- and never priced as a different shot", () => {
    const r2v = drawer({ mode: "r2v", slots: [null], imgSlots: [{ media_id: "222" }] });
    assert.equal(cardPayload(r2v, "v3.0.2", 5).why, "mode", "V3.0 Lite has no Multi-Reference: not priced at all");
    const ok = cardPayload(r2v, "tbkv1.0", 10);
    assert.deepEqual([ok.payload.video_model, ok.payload.duration, ok.payload.mode], ["tbkv1.0", 10, "R2V"]);
    assert.equal(ok.payload.negative, "", "an engine without a negative is priced without one, as it sends");
  });
  test("no picture: nothing to price, and the line says \"pick a picture\"", () => {
    const s = drawer({ slots: [null] });
    assert.equal(cardPayload(s, s.model, 5).why, "pick");
    for (const c of modelCards(s)) {
      if (c.line.startsWith("no ")) continue;   // an engine without this shot mode says so instead
      assert.equal(c.line, "pick a picture", c.value);
    }
  });
  test("the drawer is never touched: the gating runs on a copy", () => {
    const s = drawer({ mode: "r2v", slots: [null], imgSlots: [{ media_id: "222" }], duration: 15 });
    const before = JSON.stringify(s);
    modelCards(s);
    assert.equal(JSON.stringify(s), before);
  });
});

describe("the price line and the card line", () => {
  test("the slider's length as its answer arrives: ≈ a number, free, still out, or ?", () => {
    const answers = new Map();
    const s = drawer();
    const first = modelCards(s, { price: (k) => answers.get(k) }).find((c) => c.inUse);
    assert.equal(first.line, "…");
    answers.set(first.cells[0].key, { cost: 27500, free: false });
    const card = modelCards(s, { price: (k) => (answers.has(k) ? answers.get(k) : undefined) }).find((c) => c.inUse);
    assert.equal(card.line, "≈ " + fmt(27500) + " credits");
    answers.set(first.cells[0].key, null);
    assert.equal(modelCards(s, { price: (k) => answers.get(k) }).find((c) => c.inUse).line, "?");
    assert.equal(cellText({ d: 5, answer: { free: true, cost: 27500 } }), "≈ " + fmt(27500) + " credits", "the price, covered or not (the card line says the card)");
    assert.equal(cellText({ d: 5, answer: { free: true } }), "free");
    assert.equal(cellText({ d: 5, answer: { error: "x" } }), "?");
  });
  test("an engine with none of the drawer's shot mode says so", () => {
    assert.equal(priceLine([{ d: 5, why: "mode" }], "Multi-Reference"), "no Multi-Reference on this model");
    assert.equal(priceLine([{ d: 20, why: "len" }], "First Frame", durationRange("tbkv1.0")), "up to 15 s");
    assert.equal(priceLine([{ d: 5, why: "lock" }], "First Frame"), "—");
  });
  test("the card line: covered (emerald), short, never, paid, or not known yet", () => {
    const at = (answer, d = 5) => [{ d, answer }];
    assert.deepEqual(coverLine("v4.0.1", at({ free: true }), 5), { text: "Your free card covers this", ok: true });
    assert.deepEqual(coverLine("v4.2.1", at({ free: true, cards_needed: 6 }, 30), 30), { text: "6 of your free cards cover this", ok: true });
    assert.deepEqual(coverLine("v4.2.1", at({ free: true, cards_needed: 1 }), 5), { text: "Your free card covers this", ok: true });
    assert.deepEqual(coverLine("v4.0.1", at({ free: false, cost: 1, card_short: true }), 5), { text: "Your cards don't cover this length", ok: false });
    assert.deepEqual(coverLine("v4.0.1", at({ free: false, cost: 1 }), 5), { text: "No free card covers this", ok: false });
    assert.deepEqual(coverLine("v2.7", at({ free: true }), 5), { text: "Never card-covered", ok: false }, "a no-card engine says so whatever comes back");
    assert.deepEqual(coverLine("tbkv1.0", [{ d: 5 }], 5), { text: "Card coverage checked when priced", ok: false });
    assert.deepEqual(coverLine("v4.0.1", [{ d: 5, answer: { free: false, cost: 1 } }, { d: 10, answer: { free: true } }], 10).text,
      "Your free card covers this", "read at the drawer's own length first");
  });
});

describe("what the drawer asks next", () => {
  test("the engine in use first, every payload once, nothing already answered", () => {
    const s = drawer({ duration: 10 });
    const cards = modelCards(s);
    const all = pendingPrices(cards, 10);
    const inUse = cards.find((c) => c.inUse);
    assert.equal(all[0].key, inUse.cells[0].key);
    assert.equal(new Set(all.map((p) => p.key)).size, all.length, "no payload twice");
    for (const p of all) assert.equal(p.key, priceKey(p.payload), "keyed the probe's way: a prompt keystroke asks nothing");
    const have = new Set(all.slice(0, 3).map((p) => p.key));
    assert.deepEqual(pendingPrices(cards, 10, (k) => have.has(k)).map((p) => p.key), all.slice(3).map((p) => p.key));
    assert.deepEqual(pendingPrices(modelCards(drawer({ slots: [null] })), 5), [], "no picture: nothing is asked");
  });
});
