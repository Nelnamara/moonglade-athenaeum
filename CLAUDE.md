# CLAUDE.md — Project Context for Claude Code

This file is committed so it is available on every machine that clones the repo.

---

## What this project is

**Moonglade Athenaeum** — *"a library against the Void."* It began as a backup tool for the **owner's own** PixAI.art generations and grew into a full local PixAI **client**: back up · browse · generate · curate. Talks to the same API the browser uses, pages the entire history at full resolution, keeps a searchable SQLite catalog, **creates** new images via the API, and manages both the local archive and the cloud account. See `../moonglade-internal/architecture.md` for the module breakdown, function reference, and catalog schema.

Built by reverse-engineering site network traffic (catalogued privately in `../moonglade-internal/private/API_OPERATIONS.md`). The `gql_adhoc()` ad-hoc POST path and the `/v2` REST routes mean no operation needs a persisted-hash capture (#92). There is no official API for listing your own generations. Be polite to their servers (paced requests). PixAI's terms grant users copyright of their generations. User-facing docs live in `wiki/`.

---

## Working across machines (home ⇄ work) — READ THIS FIRST

This repo is edited from more than one machine. Cross-machine breakage here is almost
always **config drift, not real changes** — do not blame the user, do not "fix" it with a
mass commit. Follow this protocol:

1. **Line endings are pinned by `.gitattributes`** (LF in the repo). Do NOT change
   `core.autocrlf`, do NOT run line-ending "fixes", do NOT commit a mass line-ending diff.
   If `git status` shows *every* file modified, STOP — that's line-ending drift. Re-check
   `.gitattributes` is present and run `git add --renormalize .`; never `git checkout -- .`
   away someone's real work to make it "clean."
2. **`master` is the trunk.** Work on a short-lived feature branch and merge back with
   `--no-ff`. Do not commit directly to `master` for anything beyond a doc typo.
   **MERGING TO MASTER REQUIRES THE OWNER'S EXPLICIT SAY-SO — every time.** Standing
   rule since the project's inception; written down 2026-08-14 after a session violated
   it by treating task go-aheads as merge authorization. (The merge commits in history
   are NOT counter-evidence — each had the owner's yes in its own conversation; the
   permission just isn't visible in git.)
   A task go-ahead ("go on X", "run the Y pass") authorizes building and pushing the
   BRANCH only. Finish by reporting "branch pushed, tests green, ready to merge" and
   stop; leave the branch on the remote for his review. "Merge it" / "ship it" or
   equivalent explicit words are the only merge trigger.
   (Historical note so an old transcript does not mislead: `loom-v2` was the long-running
   default branch through v2.5.0 and `naming-pass` after it. Both are merged and deleted --
   `git checkout loom-v2` will fail, and any instruction to do so is out of date.)
3. **Pull before you start, push when you stop:** `git pull --rebase --no-edit` at session
   start, `git push` at session end. This is what prevents "updates were rejected" /
   divergence. If push is rejected, it's the remote moving — pull --rebase, then push.
4. **Never `git add -A` / `git add .`** — stray untracked files live here (`config.json`,
   `.coverage`, `design_refs/`, old `pixai_*.py` side scripts). Stage **explicit paths** only.
5. **`config.json` is git-ignored and machine-local** — it will NOT be on the other machine,
   and that's correct. Don't recreate, commit, or complain about its absence. (`private/` used
   to be named here too; it moved on 2026-09-06 — see 7.)
6. **Commits: no `Co-Authored-By: Claude` trailer** (standing preference).
7. **The internal dev docs live in a PRIVATE companion repo at `../moonglade-internal`**
   (sibling of this checkout, both machines — `Nelnamara/moonglade-internal`). That's where
   DECISIONS.md, ART.md, STANDARDS.md, LOOM.md, architecture.md and ROADMAP-internal.md are,
   plus **`design/`** (the Design Handoffs — the pixel source of truth for visual builds) and
   **`private/`** (the reverse-engineering notes and the harvest capture, moved out of this repo
   on 2026-09-06: git-ignored in a PUBLIC checkout was the wrong home, and ignored files never
   sync between machines).
   Pull it at session start and push it at session end, alongside this repo — same rhythm,
   both repos. If the clone is absent on this machine, SAY SO rather than guessing at what
   those documents contain; do not recreate them in this repo.

## Session checkpoint protocol (anti-compaction drift) — owner-agreed

Long sessions get compacted; summaries lose design intent. Standing rule:

1. **Checkpoint** after every shipped increment (and before starting any new build). **One fact,
   one home — do not write the same status into two files:**
   - **What shipped** → `CHANGELOG.md [Unreleased]`, a dated tagline. Nowhere else.
   - **Planned/outstanding work** → `dev/ROADMAP.md` (sorted by what each item waits on, with real context).
     When an item ships, **delete it from ROADMAP** and add the CHANGELOG line — moving it, not
     annotating "done" in place. **The split rule:** the public `dev/ROADMAP.md` is the DEFAULT home
     for every item; `../moonglade-internal/ROADMAP-internal.md` may hold ONLY items matching a
     short list — hidden achievements/easter eggs, reward assignments, security or API probing.
     An item lives in exactly one file, never both.
   - **Why a decision was made** → `../moonglade-internal/DECISIONS.md`, reasoning only. If what you're about to
     write contains a status word (shipped/done/deferred/next), it belongs in one of the two
     files above instead.
   - **Bugs** → GitHub Issues (`gh issue create`), not prose in a doc.

   This split exists because `STATE.md` and then `DECISIONS.md` both rotted into grow-only
   status logs that contradicted the code and themselves; DECISIONS was cut from 7,285 to
   ~3,100 lines on 2026-08-13 to undo it. Do not restart the pattern. **This includes `wiki/` — there
   was a standing pre-1.9.1 practice of updating docs AND the wiki on every commit as needed;
   it silently dropped because it was never written down here, only followed by habit. Writing
   it down now (2026-07-15) so it can't drop again the same way.** If a shipped change is
   user-facing, check whether any `wiki/` page describes the area it touched and update it in
   the same pass — don't let the wiki decay into a separate, forgotten catch-up task.
2. **After any compaction**, the FIRST act is to re-read **`../moonglade-internal/DECISIONS.md`** and re-open every
   artifact/doc the next task depends on — never build from the conversation summary alone.
   Say what was re-read before proceeding.
3. **Flair/user-visible features** name their locked design source (artifact id / doc
   section) in the plan, and verification includes a "does it match what was decided" pass.
   A "locked" marker in a doc is a deliverable, not background.
4. **Visual builds require a PIXEL source of truth** (a Figma frame via the Figma plugin's MCP,
   a Claude Design project via DesignSync, or a locked mockup artifact) — never prose alone —
   and the verify pass compares against that source. Restyling a shipped, owner-approved surface
   needs an explicit owner go. See `../moonglade-internal/STANDARDS.md` Part 2 (originally `docs/DESIGN_WORKFLOW.md`,
   added 2026-07-15 `6a0f99d` after the Trophy Hall reformat landed off-target from prose notes;
   merged into STANDARDS.md 2026-07-17).
5. **Hierarchy when sources disagree:** for a measurable fact (test count, version, branch lead,
   release status) the **code/git/pytest/gh answer wins over every doc** — never trust a number a
   command can answer. For decisions already taken, `../moonglade-internal/DECISIONS.md` wins. For how it works,
   the code, then `../moonglade-internal/architecture.md`. For owner preferences, memory wins. A memory that
   describes code is verified against the code before acting on it.

## Standing rules — how to work here

*Behavioural. Violating one is a mistake, not a preference. Several exist because the owner had
to say them more than once. (Moved here from `../moonglade-internal/DECISIONS.md` on 2026-08-13 — they only take
effect if they're in the file that loads every session.)*

- **Verify visual work in a real browser, always.** Live-check through the built-in browser or
  Claude in Chrome — element-level checks and computed styles are not enough. A stale grid class
  once auto-placed full-width sections into narrow columns while every per-element assertion
  passed; the owner caught it on the live install as a scrambled render.
- **Anything touching a visual surface gets a design or workshopping step first.** Case by case
  on how much — a full pixel source (Figma frame / Claude Design / locked mockup) for a real
  surface, a quick workshop for something small — but never build a visual change straight from
  prose. Verify against whatever that source was.
- **Treat and launch the dev server the way a plain user would** — through `Moonglade Launcher.pyw`:
  never `python -m moonglade.gallery` bare; use the launcher. On a Mac that is `Moonglade.command`, which
  starts the launcher in the app's own `.venv`. Only the launcher sets supervised
  mode, and without it `/api/server/restart` 409s, silently removing the owner's Restart
  button. This machine's settings live in the git-ignored `local\settings.json` beside it (3.19
  and earlier: `serve.txt` and config.json's app-written keys, which the first 3.20 start folds
  in and deletes). Its `library_dir` is C:'s pin, and it matters: it is what `serve.txt`'s
  `--out` became, and without it a C: launch would open some other library (before 3.20,
  config.json's `LIBRARY_DIR`, which named the D: install's). The launcher passes no flags; a
  lasting launch switch goes in `launch_args` there.
- **The D: install is the owner's domain.** He tests branches live there, so the D: run-copy and
  the C: repo drift by design — that is normal operation, not corruption. Never mass-commit to
  "reconcile" them. If D: looks badly behind, **say so and let him drive**; a periodic heads-up is
  welcome, a fix-up is not.
- **A stray copy of the repo or its assets is a flag-to-owner, never a silent delete.** The wrong
  copy can be the live one, and deletion is unrecoverable.
- **Adversarial review before shipping generation-lifecycle changes.** Design it, then have it
  independently reviewed before implementing. This has caught real bugs testing would have missed
  — stale closures, a guard wired so it could never fire, a check structurally incapable of
  triggering.
- **Don't archive or consolidate a doc without first moving its live items** into the current
  trackers (`dev/ROADMAP.md`, GitHub Issues). Archive-then-forget silently deletes real asks; it has
  happened more than once here.
- **Historical records keep the old module names.** A v1.9 CHANGELOG entry naming `pixai_backup.py`
  is TRUE about v1.9 — don't rewrite history to current names. Live instructions (this file, the
  wiki, command examples) have the opposite duty: they must match what ships today.
- **Safety documentation is never deferred.** Any page a user reads *before* an irreversible
  action (deleting, spending) gets corrected immediately, even mid-freeze. Being wrong there
  costs more than rework.
- **`../moonglade-internal/ART.md` is the one home for art direction** — badge style, tier palette, slot sizes,
  prompt bank. Don't restate hexes or sizes anywhere else; duplicated pixel facts are how the
  docs drifted in the first place.
- **Never write a count in prose that a command can answer** — test counts, LOCALHOST route
  counts, commit leads. Name the command or the test instead. Both of those have already drifted
  twice, and `dev/tests/test_docs_dont_hardcode_counts.py` fails the suite over it.
- **Broken or unearnable achievements are not app-breaking and are not bugs.** Don't file them,
  don't put them at the top of a defect list. They're design work; the known-dead ones are
  already tracked in `dev/ROADMAP.md`.

## Architecture / request flow

There is no official API for listing your own generations, so a few personal-history
operations (listing, task detail) reuse the website's own interfaces, with working defaults
already shipped in the app — you never capture anything by hand. Auth is your official API
key (`PIXAI_API_KEY`), auto-resolving `USER_ID`; HTTPS verification is always on. Media URLs
come from `GET /v1/media/<mediaId>` (variant `PUBLIC`); videos expose their mp4 via the media
object's `fileUrl`. SSL trust store: `truststore.inject_into_ssl()` called at import if
present — fixes corporate/antivirus HTTPS interception.

> **Reverse-engineering detail (the retired persisted-query/hash mechanism, pagination internals,
> `gql_adhoc()` technique, Apollo header requirements) lives in
> `../moonglade-internal/private/ARCHITECTURE_RE.md`**
> — the private companion repo, not public. Read it there when you need the specifics; this section stays at
> the same redacted level as the public `../moonglade-internal/architecture.md` on purpose (owner's IP/security
> boundary, set 2026-07-04 — public docs describe how to USE the tool, never how it
> reverse-engineers PixAI). **This section was found duplicating the excised detail verbatim on
> 2026-07-15 — the 2026-07-04 redaction only touched `../moonglade-internal/architecture.md`, not this file. Do
> not let mechanism detail creep back into this section.**

---

## Module map, functions, catalog schema

The `moonglade/` package (the command-line engine, the gallery server and their companion
modules), the shared SQLite catalog, the on-disk layout, and the full function/helper
reference all live in **`../moonglade-internal/architecture.md`** — do not restate them here; that's how
this file drifted (a stale "three-file" table, a wrong function shape) badly enough that
`dev/tests/test_docs_dont_hardcode_counts.py` had to exist.

---

## INVARIANTS — do not break

The seven numbered invariants (media_id parsing, resume ordering, incomplete-file
handling, catalog-as-source-of-truth, `--organize` normalization, gallery-thumbnail
exclusion, and the shared media-id → file matcher) are documented in full, with the
historical bugs each one prevents, in **`../moonglade-internal/architecture.md`**'s Invariants section.
Read them before touching resume, organize, or file-resolution code — they are not
stylistic preferences, each one is there because breaking it caused a real, previously
shipped bug.

---

## Critical constraints

- **NEVER** append `Co-Authored-By: Claude` trailers to commits.
- **NEVER** commit `config.json` — git-ignored; contains a real user credential (`PIXAI_API_KEY`). USER_ID and U3T are optional legacy overrides, absent from a normal live file (`USER_ID` auto-resolves).
- `token.txt`, `pixai_backup/`, `*.webp` are also git-ignored.
- No real credentials or user-specific values should appear in any committed file.
- All traffic is HTTPS with verification on; do not add `verify=False` anywhere.
- **Server page-size cap:** PixAI fails a big page now and then with a Prisma `Internal server error` (5,000 rows failed 2 of 4 reads on 2026-10-25; 2,000 and under answered every time). Keep `--page-size` and `--count-page-size` ≤ 2,000.
- **A mutation that spends or changes the account goes through `gql_mutate()`, never
  `gql_adhoc()`.** `gql_mutate` hard-codes `retries=0` and offers no retries argument; a
  re-POST after a lost response (read timeout, dropped connection, proxy 502 *after* the
  backend succeeded) submits and pays for a SECOND generation. `gql_adhoc`'s default is
  document-aware as a backstop (0 for a mutation, 3 for a query), but new spend paths call
  `gql_mutate` so the intent is reviewable. Guarded by `dev/tests/test_spend_no_retry.py`.
- **Every image, edit, video, reference video, AI-Tools scene, enhance and Fix send goes
  through `PixAIClient.create()` (the create door), never a hand-built request.** It makes ONE
  POST on PixAI's REST route for that kind, with no retries argument and no loop; a lost answer
  comes back as `CreateOutcomeUnknown` ("may have started"), which nothing re-sends. It checks
  `READ_ONLY`, the kind, the identity, the template rules and the final bytes before anything
  leaves. Video (First frame, First & last) rides `/v2/task/create`; reference video and video
  templates ride `/v2/reference-video/create` with the flat body PixAI's site sends. There is no
  GraphQL create left: `gen_road.CREATE_ROAD` is "rest" for every kind, and
  `dev/tests/test_create_door.py` and `test_spend_no_retry.py` guard it.
- **`READ_ONLY` in config.json overrides `--confirm`/`--apply`.** Any new code path that
  submits a generation, submits a fix, deletes a task, or claims a reward must call
  `_check_read_only(...)` before the network call fires — it is not optional per-path opt-in,
  it is the contract the `Trust & Safety` wiki page makes to users. See
  `submit_generation`/`submit_fixer`/`delete_task`/`claim_reward` for the pattern.

---

## Security & GitHub hygiene

- `config.json` is git-ignored and will never be committed.
- `config.example.json` (committed) shows the required structure with placeholder values only.
- The output folder (`pixai_backup/`) contains images, prompts, and catalog — git-ignored.
- The repo is public on GitHub at `Nelnamara/moonglade-athenaeum` (only the local directory is still named `pixai-gallery-backup`).

---

## Deleting from your account

**There are two deletes and they are NOT interchangeable.** The per-image delete
(`delete_task_media`: `POST /v2/task/{id}/media/{mediaId}/delete`, since 3.22; before that a
GraphQL `deleteBatchMedia`) drops ONE member of a task's `outputs.batch[]`, and PixAI
accepts it only while the task would still have an output left afterwards. For a lone-image
task (no `batch` key — the picture is `outputs.mediaId`) and for the LAST live member of a
batch, PixAI answers 403 `task outputs does not include any media with mediaId`; their own
site sends its whole-task delete for those two cases. The gallery's single-image delete sent
the per-image delete unconditionally from v2.5.0 to 2026-09-06 and had never once worked on a
single-image generation.

- **Read, then route.** `route_image_delete(task, media_id)` (pure) decides from a live
  `task_detail_gql` read; `delete_image_routed()` fires the branch it names and RETURNS
  which one fired. Never re-derive the branch from local row counts — the catalog cannot see
  a sibling deleted from PixAI's own website.
- **Facts a 2026-09-06 read-only probe established** (do not re-derive them by guessing): a
  deleted batch member keeps its place in `outputs.batch[]` and gains `deletedAt`, so array
  length and position say nothing about how many images are live; `outputs.mediaId` on a
  batch task is the combined preview picture and is never one of `outputs.batch[]`; the
  task's `updatedAt` does NOT move on a per-image delete; `getTaskById` still resolves a
  whole-task-deleted task, so it cannot be used as an existence check.
- **The fail-safe direction is always refuse.** A read that failed, a media id the task does
  not list, an already-deleted member, a video task: no mutation, a plain-words message. So is a
  DEGRADED read: the task read's fallback record (`_rest_fallback`) lacks the deleted-member marks
  and the video outputs, so `route_image_delete` refuses it and no delete is routed off it. The
  per-image delete is a single attempt and `{"success": true}` is its only success, exactly like
  the whole-task delete below; anything else leaves the image counted as NOT deleted and its local
  copy in place.
- The whole-task delete is `delete_task`: `POST /v2/task/{id}/delete` on the API key, through `rest_post` (#92), the route pixai.art's own task menu calls. **Single attempt** (no retry loop anywhere on that road, and no redirect followed: every write verb — `rest_post`/`rest_put`/`rest_patch`, a mutation document over GraphQL, the Mirror's renewal — sends `allow_redirects=False` and treats a 3xx as an error). **`{"success": true}` is the only success** — any other 2xx, a body that is not JSON, any non-2xx or a network error raises, and the task counts as NOT deleted. The route is **idempotent** (deleting an already-deleted or missing task also succeeds), so a success is never an existence check. A task id that could leave its path segment is refused before anything is sent.
- **There is no command-line delete.** `--delete-task` (deprecated 2026-09-06) and the `--yes` that only it used are gone. The roads are the gallery's per-image delete (`/api/delete-image`, two-phase: preview then confirm) and the bulk task delete (`/api/delete-tasks`: localhost-only, typed `DELETE`, `READ_ONLY` refuses before any job starts). `delete_task` stays because those routes call it. A bulk delete sent with `purge_local: false` is cloud-only and leaves local rows behind for `--reconcile-deleted`.
- `cloud_deleted_at` is the PER-ROW catalog column for "PixAI dropped this one image", set from that `deletedAt`. It is deliberately not `deleted_remote`, which is task-level and is rewritten by every `--reconcile-deleted`.

> **Reverse-engineering detail (frontend handler flow, sibling mutations) lives in `../moonglade-internal/private/RE_NOTES.md`** — the private companion repo,
> not public. Read it there when you need it.

## Logging (`-v` / `--verbose`, and the persistent file log)

- `set_verbose()` + `vlog()`: timestamped diagnostics (per-page fetch, per-image resolve/download timing, startup disk-scan time) to stdout. Console output is a no-op until enabled with `-v` / `--verbose`.
- `moonglade/logs.py` is the persistent baseline: a rotating file at `local/logs/moonglade.log` beside the launcher's `serve.log` (3.19 and earlier: the library's `logs/`), always on regardless of `-v` (only the console mirror is verbose-gated). See `../moonglade-internal/architecture.md`'s module reference for the full design.
- `serve.log` also carries `[launcher]` start/end lines for every server run and a `[server]` line at every stop, with the reason; read it first for "it stopped and nothing said why".

## When PixAI changes their site

No operation rides a saved (hash-only) request any more (#88, #89, #91, #92): every GraphQL read
and write sends a full document through `gql_adhoc()`/`gql_mutate()`. Since 3.22 more of it is
REST: every create (image, edit, video, reference video, AI-Tools scene, enhance and Fix) goes
through the create door (`PixAIClient.create`), the whole-task and per-image deletes and the task
read have `/v2` routes, and the Mirror's session renewal (`POST /v2/auth/refresh-token`, on the
Mirror's own JWT, never the API key) is REST as well. Most reads are still GraphQL.
Symptoms of a site change are "Cannot query field…" on a document or a REST 4xx (a create the
door's wire guard refuses before sending reads as a refusal naming the field), and the fix is in
code, not in `config.json`. The monthly probe that finds the change first is
`../moonglade-internal/probes/RUNBOOK.md`.

---

## Creating, the web suite, and feature history

Creation is on one road (`gen_road.CREATE_ROAD`, "rest" for every kind). Image, edit (Edit,
Edit Pro multi-reference, Toolbox presets), video, reference video and video templates, AI-Tools
scene, enhance and the hand/face Fix go through the create door, `PixAIClient.create`, on
PixAI's REST routes, web and CLI alike. There is no GraphQL create, no fallback and no setting
to switch roads. Every credit-spending path is
preview-only until `--confirm` — see `../moonglade-internal/architecture.md`'s function reference for the
per-command shapes and the **Quick command reference** below for usage. The Flask gallery
is a full web creation suite (Generate drawer, Picker, The Loom, live-events push, Control
Panel jobs, branding) — its structure lives in `../moonglade-internal/architecture.md`'s "The web suite"
section; dated history in `CHANGELOG.md`. Don't restate feature detail here —
that's how this file drifted badly enough to need `dev/tests/test_docs_dont_hardcode_counts.py`.

`--sync`'s reconcile step (`run_reconcile_deleted`) is caught with a deliberately **BROAD
`except Exception`** — do NOT narrow it to `except PixAIError`, or a transient network blip
during the advisory reconcile scan can crash a sync that already succeeded. Guarded by
`dev/tests/test_sync.py`; full rationale in `../moonglade-internal/architecture.md`.

Achievement/Folio-of-Honors art direction (badge style anchor, tier palette, prompt bank)
lives in `../moonglade-internal/ART.md` — don't restate hexes or sizes here.

## Test suite

The suite, its `pytest.ini` and the developer tools live in `dev/` (since 3.20). From the repo
root, `python -m pytest -q dev/tests --ignore=dev/tests/test_similar.py` runs the whole suite;
CI runs that command in two pytest-xdist halves split by the `render` marker (`-m render` and
`-m "not render"`, each `-n auto`, as separate jobs); from
inside `dev/`, a plain `python -m pytest` runs the same suite. Full run instructions live in
`../moonglade-internal/architecture.md`'s Testing section. **Never write the
test count in this or any live doc** — `dev/tests/test_docs_dont_hardcode_counts.py` fails the
suite if you do; it was wrong in every one of six-plus files it was ever stated in, most
recently within hours of a "correction." All tests must pass before merging to master.

- **`python dev/tools/ci_local.py` is THE pre-merge command.** It runs CI's commands — pytest
  in CI's two halves (side by side when the machine has the cores, each half on xdist
  workers), then the loom build, the stale-`loom/dist` check (via
  `git status --porcelain`, the same comparison CI makes, so a new untracked or
  already-staged file in `dist/` fails here too) and the Loom's `node --test` suite — on
  *this* machine's Python, Node, OS and installed packages, and exits non-zero if any of
  them fails. **It does not reproduce CI's environment.** Green here means those commands
  passed here and the skip-prone gates really ran; only CI's own run proves CI. `pytest`
  alone is not the pre-merge check: a
  front-end move goes red in the node job while pytest stays green, which is how master
  went red twice in two days (2026-09-08/09).
  It **refuses to start** until three things hold — `gallery/node_modules` and
  `loom/node_modules` are present, the harness's browser engine actually *launches*
  (chromium by default, or whatever `MG_HARNESS_BROWSER` names, which is the engine the
  harness itself will launch), and every package on CI's `pip install` lines imports here
  (read off the workflow file, not copied into the script, so it follows CI; a token on a
  line that is not a plain distribution name refuses the run and is printed verbatim rather
  than quietly dropped) — because
  the three checks that need them (both committed-bundle freshness tests and the whole render
  harness) are written to skip themselves, so a run without them prints green while saying
  nothing about the bundle it never rebuilt or the layout it never measured. It names the
  command for each gap and installs nothing. `--dry-run` lists the jobs and runs those file
  and package presence checks only: it launches no browser and executes no job.
  **And it checks afterwards that those three
  really ran**, off both halves' own junit reports, because a preflight can only answer "could
  this check run": the harness skips on a failed browser *launch*, not on a missing path, and
  each bundle test also skips on its own `MOONGLADE_SKIP_*_BUILD` env var or a half-missing
  `dist/`. A gate that skipped fails the run and is named. Be exact about which of the three
  CI itself runs: its `pytest` job installs node and `npm ci`s `gallery/`, so the
  gallery-bundle test really runs there, and its `render-harness` job installs chromium, so
  the harness does; neither installs
  `loom/node_modules`, so the **loom-bundle test skips in CI every time** and CI catches a
  stale `loom/dist` in its other job instead — the `git status --porcelain` step this script
  mirrors. A green that skipped the gate you needed is worse than a red.
- **A test that fails locally is traced to its cause.** Never labelled flaky, never blamed on
  "timing" or "this machine" without the trace that proves it, and never skipped, gated or
  `xfail`ed unless the commit message names the cause. The browser-driven render harness
  stays in the local run for the same reason — without it every guard in that file is
  decoration, and the one local failure it ever had was a real precondition bug in a test.
- **No test opens a connection that leaves the machine** (#98). `dev/tests/conftest.py` installs
  `dev/tests/netguard.py` for the whole run: any non-loopback connect or lookup is refused, in any
  thread (the render harness's server runs on one), in each xdist worker and in the Python
  processes a test starts, and it fails the test that made it, naming the address and the caller.
  The cure is a stub in the fixture (`_harness_stays_offline` in the render harness is the
  pattern), not a mark; `@pytest.mark.network` exists for a test truly about the network, and
  none uses it.
- **Achievement and celebration work runs from an unearned baseline.** Before building or
  verifying a celebration, put the feat under test back to genuinely unearned on the dev
  library — flag cleared, `earned_at` un-pinned, `seen` cleared — because a re-earn never
  fires and a "nothing happened" from an already-earned feat looks exactly like a broken
  build. `earned_at` is the one that catches people: since pin-once it is authoritative, so
  clearing the flag alone un-earns nothing.
- **No test reads or writes the checkout's real coded tree or the pack beside it.** A fixture
  that needs branding art or a sealed roster pins its own `branding_root()` AND
  `moonglade.paths.local_dir()` / `local_path()` (the pack, `settings.json` and the other
  machine files go through those, not through the tree's parent) and seeds its
  own container from the private donor (`dev/tests/conftest.py`'s `seed_sealed_container`) —
  including module-scoped fixtures, which are set up *before* the per-test autouse isolation
  and so used to read whatever `moonglade.dat` happened to sit beside the checkout: a full
  roster on a dev box, an empty one on CI, different fixture state per machine (2026-09-10).
  Two things hold that: `dev/tests/conftest.py` pins `branding_root()` for the whole SESSION, so
  a fixture that forgets lands in a tmp dir rather than the owner's tree and the real pack;
  and its session-scoped guard snapshots that tree (files *and* folders) at session start and
  fails the run if anything in it was added, removed or modified — a run that creates it
  counts. The pin is the one that matters, because a read leaves nothing for a guard to see:
  on a checkout where that tree already exists, an un-pinned `create_app()` writes
  nothing new and still reads the real pack. That the pin holds is itself asserted, in
  `dev/tests/test_fixture_hermeticity.py` — deliberately NOT inside the render harness, which
  self-skips without playwright and is excludable with `-m "not render"`: a suite-wide
  invariant whose only assertion can be gated away is not an invariant.

---

## Current state

**`docs/STATE.md` was stripped and deleted on 2026-07-27**, together with
`docs/AUDIT_2026-07-21.md` and the whole `docs/archive/` tree. It is gone on purpose: it
accumulated contradictions faster than they could be reconciled, which is the exact failure
its own "delete a fact that stops being true, never annotate" rule existed to prevent. Do
not recreate it, do not cite it, and do not treat any older instruction to checkpoint into
it as live — an instruction to update `STATE.md` is out of date by definition.

What survived lives in **`../moonglade-internal/DECISIONS.md`** (decisions already taken). Version, branch
lead, and release status are commands, not prose — ask git/pytest/gh, never a doc. Owner:
Nelnamara / Kil'jaeden — Balance Druid, WoW addon dev. Branch strategy: feature branches,
merge to master with `--no-ff`, tag releases.

## Changelog & releases

- **`CHANGELOG.md` (repo root) is the source of truth** — update its `[Unreleased]` section with
  every notable change, and cut it into a dated `## [x.y.z]` block when a release is tagged.
- Releases are **git tags** + **GitHub Releases**. Whether a given tag has a published Release is a
  live fact — `gh release list` against `git tag` — not something to transcribe here and let drift.
  Two durable history notes that a command *won't* tell you: Releases were published through **v1.6.0**,
  paused, then **v1.8.0–v1.10.0 were back-published on 2026-07-10** from reconstructed notes; and
  **there is no v1.7.x** (the series jumped 1.6.0 → 1.8.0).

---

## Quick command reference

Run from the app's folder (the one holding `config.json`). Since 3.20 the code is the
`moonglade/` package; from any other folder, `python "<app folder>\moonglade" ...` runs the
same tool. The old root scripts (`moonglade_backup.py` and the rest) are gone. Every command
opens the library `local\settings.json` names (the Control Panel's library folder) unless it
passes `--out`. A run that names its own library (`--out`, `MOONGLADE_OUT`) never moves one,
and refuses a library still in an older layout. The MCP server runs as
`python -P -m moonglade.mcp_server` with `PYTHONPATH=<app folder>` (and `MOONGLADE_OUT` to
name another library).

```
python -m moonglade --probe                           # connection sanity check
python -m moonglade --count                           # tally tasks + images
python -m moonglade --max 40                          # small test download
python -m moonglade                                   # full download (4 workers, 250/page)
python -m moonglade --update                          # fast incremental: stop at already-downloaded history
python -m moonglade --update --workers 8              # incremental + higher concurrency
python -m moonglade --workers 8 --page-size 500       # fast full backfill
python -m moonglade --no-full-meta                    # faster pull, but rows land with no prompt/seed/model
python -m moonglade --backfill-full-meta              # fill existing rows
python -m moonglade --sync                            # ONE-SHOT refresh: pull+full-meta → backfill → fix-models → thumbnails → reconcile-deleted (idempotent; videos are --sync-videos)
python -m moonglade --backfill-full-meta --with-surface --workers 8  # give older rows the full generation surface (issue #18); checkpoints as it runs, resumable
python -m moonglade --organize --dry-run              # preview month-folder normalize
python -m moonglade --organize                        # normalize into YYYY-MM/ (reversible)
python -m moonglade --catalog-stats                   # summarize catalog.db
python -m moonglade --sync-artworks                   # merge published-artwork metadata (title/likes/tags) by media_id
python -m moonglade --audit                           # read-only duplicate report → audit_report.csv
python -m moonglade --audit --no-content              # fast: same-media_id location dupes only
python -m moonglade --dedup                           # dry-run dedup plan (nothing changes)
python -m moonglade --dedup --apply                   # quarantine redundant copies to _duplicates/
python -m moonglade --dedup --apply --dedup-delete    # delete instead of quarantine
python -m moonglade --verify-dupes                    # confirm _duplicates/ is safe to delete
"Moonglade Launcher.pyw"                              # launch the gallery (double-click; never `python -m moonglade.gallery` bare, use the launcher -- see the standing rule above; this machine's settings live in local/settings.json)
python -m moonglade -v --update                       # verbose: per-page / per-image timing diagnostics
python -m moonglade --watch                           # live event stream (WS push): watch tasks complete
python -m moonglade --watch --watch-backup            # + auto-collect each finished gen as it completes
python -m moonglade --contests                        # list live PixAI contests (read-only)
# --- creating (all preview-only until --confirm; --task-id recovers a task for free) ---
python -m moonglade --account                         # read-only credits/membership dashboard
python -m moonglade --cards                           # read-only free-card (kaisuuken) balances + ids
python -m moonglade --claims                          # read-only claimable rewards (daily credits, stamina)
python -m moonglade --claim all --confirm             # claim ready rewards (gated; grants to your account)
python -m moonglade --suggest-prompt <id|file>        # image-to-prompt: tags + description (free)
python -m moonglade --upload path/to/image.png        # local file -> media_id (free; S3 upload)
python -m moonglade --generate --prompt "..."         # preview an image gen (add --confirm to spend)
python -m moonglade --generate-video --image <media_id> --prompt "..."  # preview i2v (EXPENSIVE; --confirm)
python -m moonglade --reference-video --ref-image <id1> --ref-image <id2> --prompt "@image1 ... @image2 ..."  # preview multi-ref video
python -m moonglade --edit-image --edit-src <media_id|file> --prompt "make it night"  # preview an edit
python -m moonglade --generate-video --task-id <id> --dump-params  # recover a task (free) + print its full submit shape
```

**Free cards auto-apply** (shipped 2026-07-03): on `--confirm`, `_apply_kaisuuken` calls PixAI's
`/v2/kaisuuken/check` with the submit params, finds the nearest-expiry matching card, and attaches its
`kaisuukenId` → the generation costs **0 credits**, exactly like the website. Works for every create path
(generate / edit / video / reference-video). Preview prints FREE-vs-paid up front. `--no-card` forces
credits; `--kaisuuken-id <id>` forces a specific card. `--dump-params` banks any submit shape off a
recovered `--task-id` (no browser). Deep RE detail (incl. the full `/v2` REST surface) in
`../moonglade-internal/private/GENERATOR_SURFACE.md`.
