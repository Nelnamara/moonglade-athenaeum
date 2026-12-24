/* videoModelCardsCore -- the Video tab's model cards, as pure functions (3.21.x look pick round
   2, topic 4 option C: "a card for each model"; moonglade-internal/design/board/
   LOOK_BOARD_2026-11-19_round2.html #video). One card per engine the picker offers: its name
   and "in use" / "Use this", its tags (videoDrawerCore.modelCaps -- the chips the engine
   slab already drew), the shot modes it takes (and the fields it does not), its length range,
   the price at the drawer's length for THIS picture, and what the free card does.

   3.24 (DESIGN_3.24 4, board LOOK_BOARD_2026-12-11_v42-video mock 1A): the length is the
   picker header's slider, so each card prices ONE length -- the slider's -- and an engine the
   length does not fit says "up to N s" (or "5 or 10 s only") and is not quoted. The old
   CARD_LENGTHS / cardLengths (5 · 10 · 15 on every card) are retired with the switch they fed.
   While a template is on, the other engines read "set by template" and are not quoted.

   The board's rule for the prices: "Prices come from the same price check the button uses, for
   the picture you have chosen, and fill in as they come back. With no picture chosen the
   prices read 'pick a picture'." So each card's price at each length is a real /api/price
   answer for the drawer's own payload with only the engine and the length changed -- built by
   videoDrawerCore's own gating and payload functions, never a per-second guess. Asking is the
   drawer's (VideoDrawer.jsx, through gen/priceRequest.js, the one transport); this file says
   what to ask and how to word the answers. Nothing here sends or decides a spend: "Use this"
   only picks the engine, exactly as the chip grid it replaces did.

   No React, no DOM, no network -- pinned by loom/test/video-model-cards-core.test.js. */
import {
  MODEL_CARD, MODEL_VMODES, SHOT_LABEL, applyModelGating, buildPayload,
  durationRange, flfMissingStart, hasAnyRef, inputSeconds, modelCaps, modelTakes, pickerModels,
  rangeFits, rangeText, rangeTop,
} from "./videoDrawerCore.js";
import { priceKey } from "./priceProbeCore.js";

function fmt(n) { return Number(n).toLocaleString("en-US"); }

/* "First Frame · First & Last · Multi-Reference · no negative, no camera" */
export function cardModes(model) {
  const modes = (MODEL_VMODES[model] || ["i2v", "flf", "r2v"]).map((m) => SHOT_LABEL[m] || m);
  const no = [];
  if (!modelTakes(model, "negative")) no.push("no negative");
  if (!modelTakes(model, "camera")) no.push("no camera");
  return modes.join(" · ") + (no.length ? " · " + no.join(", ") : "");
}

/* The drawer's own state, on another engine at another length: the SAME gating the engine pick
   runs (applyModelGating -- the mode an engine lacks falls to one it has, the length clamps and
   snaps), on a copy, so the drawer is never touched. */
function onEngine(s, model, duration) {
  const c = { ...s, model, duration,
    slots: (s.slots || []).slice(), imgSlots: (s.imgSlots || []).slice(),
    vidSlots: (s.vidSlots || []).slice(), modeNote: "" };
  applyModelGating(c, false);
  return c;
}

/* What to price for one card at one length -> {payload} or {why}:
     why "pick"   no picture chosen (the board's "pick a picture") -- or a First & Last with an
                  End Frame and no Start Frame, which the drawer itself refuses to price;
     why "mode"   this engine has no <the drawer's shot mode>: what it would price is a
                  different shot, so it is not priced at all. */
export function cardPayload(s, model, duration, promptText = "") {
  const c = onEngine(s, model, duration);
  if (c.mode !== s.mode) return { why: "mode" };
  const p = buildPayload(c, promptText);
  if (!hasAnyRef(p) || flfMissingStart(c)) return { why: "pick" };
  return { payload: p };
}

/* Every card the picker offers, with the request its price needs. `price(key)` looks up an
   answer the drawer already has: undefined = not asked / not back yet, null = the check
   failed, else the parsed /api/price body. `s` is the drawer's state, `prompt` its text,
   `order` the catalog's engine order (pickerModels). One cell per card, at s.duration:
     why "lock"  a template is on and this is not its engine (not quoted);
     why "len"   the length is outside this engine's range (not quoted; "up to N s");
     else cardPayload's own (a payload, or "pick" / "mode"). */
export function modelCards(s, { prompt = "", price = () => undefined, now, order } = {}) {
  const d = Number(s.duration);
  return pickerModels(now, order).map((m) => {
    const locked = !!(s.template && m.value !== s.template.engine);
    const range = durationRange(m.value, inputSeconds(s, m.value));
    let cell;
    if (locked) cell = { d, why: "lock", key: "" };
    else if (!rangeFits(range, d)) cell = { d, why: "len", key: "" };
    else {
      const r = cardPayload(s, m.value, d, prompt);
      if (!r.payload) cell = { d, why: r.why, key: "" };
      else { const key = priceKey(r.payload); cell = { d, key, payload: r.payload, answer: price(key) }; }
    }
    const cells = [cell];
    return {
      value: m.value, label: m.label, inUse: m.value === s.model, locked,
      caps: modelCaps(m.value), modes: cardModes(m.value),
      range: rangeText(durationRange(m.value)),
      cells,
      line: priceLine(cells, SHOT_LABEL[s.mode] || s.mode, range),
      // The board's peach "up to N s": the length does not fit this engine.
      lineNo: cell.why === "len",
      cover: coverLine(m.value, cells, s.duration),
    };
  });
}

/* The card's price line at the slider's length (board 1A): "≈ 92,160 credits" once the answer
   is back ("…" while it is out), "up to 15 s" / "5 or 10 s only" when the length does not fit
   the engine, "pick a picture" with nothing picked, "no <mode> on this model", and "—" for an
   engine a template has locked out. `range` is the engine's (durationRange). */
export function priceLine(cells, modeLabel, range) {
  if (!cells.length) return "";
  const c = cells[0];
  if (c.why === "len") return range && range.stops ? rangeText(range) + " only" : "up to " + (range ? rangeTop(range) : "") + " s";
  if (c.why === "lock") return "—";
  if (c.why === "pick") return "pick a picture";
  if (c.why === "mode") return "no " + modeLabel + " on this model";
  return cellText(c);
}

export function cellText(c) {
  if (c.why === "pick") return "pick a picture";
  if (c.why === "mode" || c.why === "lock") return "—";
  const a = c.answer;
  if (a === undefined) return "…";
  if (!a || a.error) return "?";
  // The price of the length, as the board writes it ("≈ 92,160 credits"), whether or not a card
  // covers it -- the card line below says what the card does. "free" only when no number came back.
  if (a.cost != null && isFinite(Number(a.cost))) return "≈ " + fmt(a.cost) + " credits";
  if (a.free) return "free";
  return "?";
}

/* What the free card does on this engine, at the drawer's own length when the card prices it
   (else the first length that has an answer):
     a settled free answer       -> "Your free card covers this", or "6 of your free cards
                                    cover this" when the length takes several (emerald)
     a card matched, not enough  -> "Your cards don't cover this length"
     an engine cards never cover -> "Never card-covered"
     a settled paid answer       -> "No free card covers this"
     nothing back yet            -> "Card coverage checked when priced"
   -> {text, ok} (ok = the emerald line). */
export function coverLine(model, cells, duration) {
  if (MODEL_CARD[model] === false) return { text: "Never card-covered", ok: false };
  const pick = cells.find((c) => c.d === Number(duration) && c.answer)
    || cells.find((c) => c.answer);
  const a = pick ? pick.answer : null;
  if (!a || a.error) return { text: "Card coverage checked when priced", ok: false };
  if (a.free) {
    const k = Math.floor(Number(a.cards_needed)) || 1;
    return { text: k > 1 ? k + " of your free cards cover this" : "Your free card covers this", ok: true };
  }
  if (a.card_short) return { text: "Your cards don't cover this length", ok: false };
  return { text: "No free card covers this", ok: false };
}

/* The requests still to make, in the order the cards are read: the engine in use first, then
   the list top to bottom; within a card the drawer's own length first. Each key once. */
export function pendingPrices(cards, duration, have = () => false) {
  const seen = new Set();
  const out = [];
  const ordered = cards.slice().sort((a, b) => (b.inUse ? 1 : 0) - (a.inUse ? 1 : 0));
  for (const card of ordered) {
    const cells = card.cells.slice().sort((a, b) => (b.d === Number(duration) ? 1 : 0) - (a.d === Number(duration) ? 1 : 0));
    for (const c of cells) {
      if (!c.key || seen.has(c.key) || have(c.key)) continue;
      seen.add(c.key);
      out.push({ key: c.key, payload: c.payload });
    }
  }
  return out;
}

/* The picker's family headings (video drawer layout A, 2026-11-20). A family is read off the
   engine id, never a list of names: "tbk..." is Tsubaki, "v<N>.<..." is "V<N>.x", anything else
   lands in "Other" (last) so an engine added later is grouped, never dropped. Groups appear in
   the order their first engine does in the roster; each keeps the roster's own order. */
export function modelFamily(value) {
  const v = String(value == null ? "" : value).trim().toLowerCase();
  if (/^tbk/.test(v)) return { key: "tbk", label: "Tsubaki" };
  const m = /^v(\d+)\./.exec(v);
  if (m) return { key: "v" + m[1], label: "V" + m[1] + ".x" };
  return { key: "other", label: "Other" };
}

export function groupCards(cards) {
  const groups = [];
  const by = new Map();
  for (const c of cards) {
    const f = modelFamily(c.value);
    let g = by.get(f.key);
    if (!g) { g = { key: f.key, label: f.label, cards: [] }; by.set(f.key, g); groups.push(g); }
    g.cards.push(c);
  }
  const other = groups.findIndex((g) => g.key === "other");
  if (other >= 0 && other !== groups.length - 1) groups.push(groups.splice(other, 1)[0]);
  return groups;
}