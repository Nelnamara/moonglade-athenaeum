import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

// D-12 increments 2-4: the Image tab already had a working submit path (confirmSpend's
// window.confirm) but no live preview of the cost before you click Go. Fixed with a
// <CostBadge> per tab (the shared React component, ported from the vanilla <mg-cost-badge>
// element in the 2026-08-08 no-vanilla campaign), kept live via a debounced read-only
// /api/price check.
//
// These three tabs' window.confirm is NOT removed alongside it --
// confirmSpend was built as this project's fail-closed guardrail after these exact tabs
// "used to lie" about cost (see confirmSpend's own comment in master-storyboard.jsx), so
// the badge here is an ADDED preview, not a replacement for the submit-time gate. Every
// assertion below that checks for a badge is paired with one confirming confirmSpend/
// window.confirm is still wired into genImage/genEdit/genRef.
//
// master-storyboard.jsx has no jsdom/React test harness in this runner (same situation as
// the shared ModelPicker.jsx / GalleryPicker.jsx it mounts) -- source-presence assertions
// are the established pattern for files in that position; real interaction verification
// needs a real browser (done live, 2026-08-08: the Gallery drawer's CostBadge priced a
// picked model to its FREE state).
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const src = readFileSync(path.join(__dirname, "../master-storyboard.jsx"), "utf8");

test("each of the three Deep Focus gen tabs gets its own cost-badge ref", () => {
  assert.match(src, /const imgCostRef = useRef\(null\);/);
  assert.match(src, /const editCostRef = useRef\(null\);/);
  assert.match(src, /const refCostRef = useRef\(null\);/);
});

// 2026-11-19: each badge is mounted through a bind (bindCost) that writes the same ref and
// re-prices a badge that comes back on a tab switch -- the badge's price now rides inside its
// tab's send button (look pick round 2, topic 1 B), which must never sit dim beside a prompt.
test("a <CostBadge> is actually mounted in the Image, Edit, and Reference tab JSX", () => {
  assert.match(src, /<CostBadge ref=\{imgCostBind\}[^>]*onButton onCost=\{setImgQuote\}/,
    "the Image tab's badge must actually be in the rendered tabBody, not just declared as a ref");
  assert.match(src, /<CostBadge ref=\{editCostBind\}[^>]*onButton onCost=\{setEditQuote\}/,
    "the Edit tab's badge must actually be in the rendered tabBody, not just declared as a ref");
  assert.match(src, /<CostBadge ref=\{refCostBind\}[^>]*onButton onCost=\{setRefQuote\}/,
    "the Reference tab's badge must actually be in the rendered tabBody, not just declared as a ref");
  for (const [bind, ref] of [["imgCostBind", "imgCostRef"], ["editCostBind", "editCostRef"], ["refCostBind", "refCostRef"]]) {
    assert.match(src, new RegExp("const " + bind + " = useCallback\\(bindCost\\(" + ref + ", set\\w+Quote\\), \\[\\]\\);"),
      bind + " must write " + ref + " -- priceInto reads the badge off that ref");
  }
  assert.match(src, /refObj\.current = el;\s*if \(el && el !== was\) setCostEpoch\(\(n\) => n \+ 1\);\s*if \(!el\) setQ\(null\);/,
    "a badge that mounts must be re-priced, and one that goes must take its button's quote with it");
  const epochDeps = (src.match(/active\.c\.(imgPrompt|editPrompt|refPrompt), costEpoch\]\);/g) || []).length;
  assert.equal(epochDeps, 3, "each of the three price effects lists costEpoch");
});

test("badge refreshes are debounced read-only price checks, not the spend endpoints", () => {
  assert.match(src, /const priceInto = \(ref, body\) => \{/);
  assert.match(src, /badge\.setChecking\(\);/);
  // Re-anchored 2026-08-23: the needle was this tab's own hand-rolled
  // fetch("/api/price", {method:"POST"...}). The nine hand-rolled blocks in this file
  // collapsed onto priceBody, the Loom's ONE price call site over gen/priceRequest.js -- so
  // the read-only route is asserted through the function that owns it now. What the test
  // protects is unchanged: a READ-ONLY price check, never a spend endpoint, and never a
  // second inline request. (price-probe-structure.test.js walks the file to prove there is
  // exactly one.)
  assert.match(src, /priceBody\(body\)\.then\(\(d\) => \{ if \(ref\.current === badge\) badge\.setPrice\(d\); \}\);/,
    "priceInto must ask through priceBody, and push whatever comes back (null included) at the badge");
  // three separate setTimeout-debounced effects driving priceInto -- not a synchronous
  // call on every keystroke
  const debounceCount = (src.match(/setTimeout\(\(\) => priceInto\(/g) || []).length;
  assert.equal(debounceCount, 3, "expected one debounced priceInto call per tab (image/edit/reference)");
});

test("the Image tab's badge price body omits unresolved LoRAs from ever being submitted for pricing", () => {
  assert.match(src, /if \(!imgModel \|\| !prompt \|\| anyLoraUnresolved\(imgLoras\)\) \{ badge\.clear\(\); return; \}/);
});

test("confirmSpend's window.confirm gate is UNCHANGED and still runs at submit time for all three tabs", () => {
  // genImage calls confirmSpend directly; genEdit/genRef go through runGen, which also
  // calls confirmSpend before ever hitting the network. The badge is additive.
  //
  // L536: genImage's confirmSpend argument changed from a narrow {model_id, prompt} to the
  // FULL buildImgGenBody() shape (size/mode/count/seed/etc now all affect real cost) -- the
  // gate itself is unchanged, only what it prices got more accurate. See
  // loom-mutations.test.js's "buildImgGenBody" suite for the body-shape coverage.
  // 2026-11-18: a yes is `{ quote }`, a no is false; the send carries the quote's verdict
  // (quotedSendBody), so one that went with no ask because it was FREE is sent expect_free.
  assert.match(src, /const body = buildImgGenBody\(imgModel, imgLoras, imgAdv, prompt\);\s*\n\s*const ok = await confirmSpend\(body, `Generate a reference image[^\n]*\n\s*if \(!ok\) return;/,
    "genImage must still gate its real submit on confirmSpend, pricing the exact body it submits");
  assert.match(src, /body: JSON\.stringify\(\{ \.\.\.quotedSendBody\(body, ok\.quote\), \.\.\.loomTargetOf\(c\.id\) \}\) \}\);/,
    "genImage must send the quote's verdict with the body it priced, and its board");
  assert.match(src, /body: JSON\.stringify\(\{ \.\.\.quotedSendBody\(body, ok\.quote\), \.\.\.loomTargetOf\(cardId\) \}\) \}\);/,
    "runGen (Edit, Reference, Fix) must send the quote's verdict, and its board");
  assert.match(src, /if \(pr && pr\.free\) return \{ quote: pr \};/,
    "a FREE quote, sent with no ask, hands that quote to the send");
  // The trailing `jobLabel` param (2026-07-24 Job Tracker registration fix -- see
  // loom-image-job-register.test.js) is additive and sits AFTER `label`; the gate below is
  // what this assertion is about, so the signature is matched up to `label` rather than
  // pinned to an exact arity that any future additive param would break again.
  // The parameter was renamed priceBody -> quoteBody on 2026-08-23: `priceBody` became this
  // file's one price call site, and a parameter of that name shadows the function runGen and
  // confirmSpend now have to reach. The GATE is untouched -- same position, same short-circuit,
  // same confirmSpend.
  assert.match(src, /const runGen = async \(setState, cardId, endpoint, body, quoteBody, label[^)]*\) => \{\s*\n\s*const ok = quoteBody \? await confirmSpend\(quoteBody, label\) : \{ quote: null \};\s*\n\s*if \(!ok\) return;/,
    "runGen (genEdit/genRef's shared submit path) must still gate on confirmSpend");
  assert.match(src, /return window\.confirm\(`\$\{label\}/,
    "confirmSpend itself must still fall through to a real window.confirm");
});

// issue #15 (multi-ticket free cards): /api/price's `free` is now the server's card_covers()
// -- false BOTH when no card matched and when one matched but the tickets held fall short
// of what the duration costs. The old flat "No free card covers ... it will spend ~N" was a
// FALSE sentence for the second case. OWNER RULING: the app still spends when short (the
// site does), but every surface must say exactly what happens -- nothing attaches, the
// FULL price is charged -- and the batch must count tickets against the held pool BEFORE
// its confirm. Wording lives in loom-core.js (priceIsShort / shortSpendLine /
// tallyPricesDetailed) and is unit-tested there; these pins prove the .jsx actually
// routes its confirms through them, keeping the fail-closed structure above intact.
test("confirmSpend and generateShot branch short-vs-unmatched, and still fail closed on an unverified price", () => {
  assert.match(src, /priceIsShort, shortSpendLine,/, "the .jsx must import the shared short-case helpers");
  // confirmSpend: `${label}\n\n${line}` where line is short OR the original not-matched sentence
  assert.match(src, /const line = priceIsShort\(pr\)\s*\n\s*\? shortSpendLine\(pr, "this"\)\s*\n\s*: `No free card covers it — it will spend ~\$\{pr\.cost\.toLocaleString\(\)\} credits\.`;\s*\n\s*return window\.confirm\(`\$\{label\}\\n\\n\$\{line\}\\n\\nGenerate anyway\?`\) \? \{ quote: pr \} : false;/,
    "confirmSpend must word the short case honestly and keep the not-matched sentence otherwise");
  // askShotSpend (video; generateShot's ask and the Loom Video tab's Go's): names the shot's
  // duration in the short sentence, and (issue #90 K) the engine the payload renders on in
  // every one of its sentences -- `shot` is "<engine label> shot"
  assert.match(src, /const shot = `\$\{engineLabel\(p\.video_model\)\} shot`;/,
    "the shot ask must name the payload's engine");
  assert.match(src, /const line = priceIsShort\(pr\)\s*\n\s*\? shortSpendLine\(pr, `this \$\{p\.duration \? `\$\{p\.duration\}s ` : ""\}\$\{shot\}`\)\s*\n\s*: `No free card covers this \$\{shot\} — it will spend ~\$\{pr\.cost\.toLocaleString\(\)\} credits\.`;/,
    "the shot ask must word the short case honestly and keep the not-matched sentence otherwise");
  // fail-closed shape untouched: both gates still ask on a null/unverified price
  assert.match(src, /return window\.confirm\(`\$\{label\}\\n\\nCouldn't verify the cost or free-card coverage — it may spend credits\./);
  assert.match(src, /\} else if \(!pr \|\| !pr\.free\) \{\s*\n\s*if \(!window\.confirm\(`Couldn't verify this \$\{shot\}'s cost or free-card coverage/);
});

test("batchGenerate tallies tickets against the held pool (tallyPricesDetailed) and words the overflow before the confirm", () => {
  assert.match(src, /const \{ free, paid, credits, unknown, overflow, pools, overflowIndexes \} = tallyPricesDetailed\(prices\);/,
    "the batch confirm must use the pool-aware tally (incl. overflowIndexes), not the per-shot buckets");
  assert.match(src, /\$\{free\} covered by free cards\$\{cardsUsed > free \? ` \(uses \$\{cardsUsed\} cards\)` : ""\}\\n` \+\s*\n\s*`≈ \$\{paid\} will spend credits — about \$\{credits\.toLocaleString\(\)\} total`/,
    "the batch confirm must state covered vs will-spend with the credit total");
  assert.match(src, /overflowNote \+/, "the overflow explanation must be part of the confirm message");
  assert.match(src, /Once the cards run out, no card is used and each remaining shot spends its full price/,
    "overflow wording must say nothing attaches and the FULL price is charged -- never partial application");
  // Review 2026-08-16: the docs promise 'shot by shot' -- the confirm must NAME the shots that
  // may spend (overflowIndexes -> shot codes), and word it as an UPPER bound ('Up to N ... may'),
  // because the tally drains only the card each shot was priced against alone and a second
  // covering card can still fund one at submit time.
  assert.match(src, /overflowIndexes \|\| \[\]\)\.map\(\(i\) => todo\[i\] && todo\[i\]\.code\)/,
    "the confirm must map overflowIndexes to shot codes");
  assert.match(src, /Up to \$\{overflow\} of those priced free on their own may spend credits/,
    "overflow must be worded as an upper bound, not a certainty");
  // The confirm is still the only thing that lets the batch spend, and submission order is
  // unchanged (todo order). Session P (review F12/F13) CHANGED ON PURPOSE what each shot is sent
  // with: the fingerprint of the payload the confirm priced (a shot changed since is skipped,
  // never sent unconfirmed) and whether the pool tally counted it covered (expect_free). Those
  // only ever send LESS than the confirm allowed.
  assert.match(src, /if \(!window\.confirm\(msg\)\) \{ setBatching\(false\); return; \}/);
  assert.match(src, /for \(const \[i, e\] of todo\.entries\(\)\) \{[\s\S]*?r = await generateShot\(e, \{ skipConfirm: true, onlyIfNeeded: true, confirmedFp: fps\[i\], expectFree: covered\[i\],/);
});
