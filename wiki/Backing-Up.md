# Backing up

## First run

```bash
python -m moonglade --probe               # confirm connection
python -m moonglade --count               # how many images you have
python -m moonglade --max 40              # small test download
python -m moonglade                       # download everything (parallel; full metadata is captured by default)
```

### Where the library lives

By default everything goes in `pixai_backup/` next to the app. To keep it somewhere else — a
big drive, an external disk — set the folder with the **library folder…** chip in the **Catalog & files** tile of the Control Panel
(it shows only on the machine running the gallery). It
takes effect when the server next starts, and it offers to restart for you.

**Changing it never moves files from one folder to another.** It points Moonglade at a different
folder; whatever is in the old one stays exactly where it is. If you want to bring an existing
library along, move the folder yourself first, then point the setting at its new home. If the
folder you point it at is a library from an older Moonglade, the next start brings it into the
3.20 layout (its records go into its `_moonglade` folder). So don't point it at a library an
older install is still using: update that install first, or stop it with **■ Stop** in its
Control Panel (closing its browser tab doesn't stop it).

**On a Mac the library can be on a network drive.** Connect the drive first, then pick the folder.
Moonglade works from a copy of the catalog on the Mac, because reading it across a network is very
slow, and saves your changes back to the library: shortly after you make them, every few minutes
while a long job runs, and when it stops. Pictures and videos stay on the drive. If the drive drops
or the Mac crashes, your changes are safe on the Mac and are saved next time. Use one computer at a
time: if another one changed the library meanwhile, nothing is overwritten, and Moonglade asks at
the next start which catalog to use and keeps the other.

The gallery picks its folder in this order:

1. `--out <folder>` on the command line — always wins, so a one-off launch or a second
   install can point anywhere without disturbing the setting. A run that names its own
   library never moves one, and refuses a library still in an older layout.
2. The library folder in `local\settings.json` — what the Control Panel writes.
3. `pixai_backup` — the default.

**A command you type reads the same setting** (since 3.20). `python -m moonglade …` opens the
library the Control Panel names, as the gallery and the Claude tools do; add `--out <folder>`
for a run that should use another one. A command never moves a library's files: one still in an
older Moonglade's layout is refused until its own launcher has opened it once. Your presets, Loom boards and achievements live inside
the library (in its `_moonglade` folder), so they follow it. See
[Where Things Live](Where-Things-Live).

By default everything lands in `pixai_backup/` (git-ignored): `images/`, `catalog.db` and — once
organized — `YYYY-MM/` month folders, with the app's records (`raw_tasks.jsonl` included) in
`_moonglade/records/`.

## Fast downloads & incremental updates

The download path is parallel and incremental. For routine "grab what's new":

```bash
python -m moonglade --sync                             # one-shot: the whole refresh chain
python -m moonglade --update                           # stops when it reaches what you have
python -m moonglade --update --workers 8               # more concurrency
python -m moonglade --workers 8 --page-size 500 # fast full backfill
```

- `--sync` is the one-shot refresh: incremental pull **with** full metadata (same as
  `--update --full-meta`), then fill any rows still missing prompts/seeds/models,
  re-resolve unlabeled model names, build missing thumbnails, and flag rows deleted on the
  website. Every step is idempotent, so re-running it on a clean catalog costs almost
  nothing. `--update` on its own is the narrower primitive. **Videos aren't part of
  `--sync`** — videos you make *in* Moonglade are caught the moment they finish, but ones
  generated on the PixAI website need the separate `--sync-videos` pass (below).
- `--workers N` (default 4) = how many images download at once. 6–8 saturates most
  connections; composes with every flag.
- `--update` stops after `--update-grace` consecutive already-on-disk pages (default
  2). It only starts stopping early once one full pass has reached the end of your history,
  so an interrupted first backup resumes all the way instead of quitting at the first gap.
  Every run ends by going back for any picture your library lists but never received, however
  old it is, so a brief PixAI error doesn't leave a hole.
  To pull items from the **middle** of your history that your library doesn't list at all, run
  **without** `--update` (it only walks the newest items).
- The progress total comes from your catalog (instant). `--accurate-count` forces a
  full-history API count.

### Download tuning

| Flag | Default | Meaning |
|---|---|---|
| `--page-size` | `250` | tasks per API page — bigger = fewer round-trips. Keep it at 2,000 or under; PixAI fails larger pages now and then (5,000 failed 2 of 4 reads) |
| `--max` | `0` (all) | stop after N tasks — for a small test (`--max 40`). With `--backfill-phash` it caps how many rows that run processes instead |
| `--delay` | `0.4` | seconds between API requests (politeness throttle). Always paces the page listing, the per-task metadata fetch, and single-worker downloads. The **multi-worker** download stage is paced only when you type `--delay` yourself — left alone, it downloads as fast as your connection, which is what the `--workers` guidance above assumes. Typing `--delay` throttles the whole pool to one image per that interval, so it slows a big backfill down a lot; that is the point of it. |
| `--count-page-size` | `2000` | page size `--count` uses to tally — bigger = fewer requests, but PixAI fails larger pages now and then (5,000 failed 2 of 4 reads) |
| `--collect-only` | off | scan and catalog without downloading any files (also forces single-worker mode) |
| `--name-length` | `60` | max characters of the prompt used in filenames |
| `--name-sep` | `_` | word separator in filenames (`_` or `-`) |

## Full metadata

```bash
python -m moonglade                               # captured by default on every pull
python -m moonglade --backfill-full-meta          # fill existing catalog rows
python -m moonglade --catalog-stats               # how much is already filled in
```

Captures the complete prompt, seed, steps, sampler, CFG, human-readable model name,
LoRAs, and the generation's actual credit cost (`paid_credit`; `0` = free via a card
or the daily free tier) — plus **the full generation surface**: everything PixAI records
about a run that the catalog used to drop. That's the inference profile (quality mode),
quality-tag prefix, prompt-helper state, control nets, LoRA parameters, priority, how many
seconds it took to render and on which backend, the run's own started / ended / updated
timestamps, retry count, the moderation result, and for a video its mode and model. Derived
pictures and videos also record their **source image** and how they were made (edit,
upscale, image-to-video) — that's what powers Image Details' Lineage panel.

All of this is captured **as a generation happens**, so a picture you make in Moonglade
arrives complete — no backfill needed for new work.

**Skipping metadata for speed (`--no-full-meta`).** The per-task metadata call is what
captures a row's prompt, seed and model, and it runs by default. On a first backup of a
very large history you can pass `--no-full-meta` for a faster pull — the rows it writes
carry no prompt, seed or model until a later `--backfill-full-meta` fills them in.

**Steps / Sampler / CFG on models that don't report them.** Some models (Tsubaki.2 and other
AuraFlow models) run on their own baked-in defaults and don't write those numbers into the
run. Moonglade fills them from the model's own preset instead — so a Tsubaki.2 picture shows
its real step count. Where the model genuinely *has* no sampler or CFG, the field stays an
em-dash: that's the honest answer, not a gap.

### Giving older pictures the full surface

Rows captured before this existed already have their prompt and model, so the normal
backfill leaves them alone. To bring your history up to the same standard:

```bash
python -m moonglade --backfill-full-meta --with-surface --workers 8
```

- It re-fetches each older run once and fills in everything above. On a big library that's
  a long run — tens of thousands of pictures is an hour or more — so it's opt-in rather than
  something an ordinary `--sync` springs on you.
- **It's safe to interrupt.** The backfill saves its progress as it goes, so a Ctrl-C, a
  dropped connection, or a laptop going to sleep loses at most a minute or two of work. Run
  the same command again and it picks up where it stopped — the first line it prints tells
  you exactly how many runs are still to do.
- Once it reports **"Nothing to backfill,"** your whole history has the full surface, and
  ordinary `--sync` runs won't touch those rows again. If a small number keeps showing up
  on later `--with-surface` runs, those are runs you've since deleted on PixAI (or the odd
  one PixAI returns without a timestamp) — harmless, and nothing to fix.
- Spends nothing: it's all reads.

The two older opt-ins work the same way for their own columns:

- `--backfill-full-meta --with-loras` widens the backfill to rows that already have
  full meta but no LoRA data yet (older images predate LoRA capture) — a long run,
  since each needs its task re-fetched.
- `--backfill-full-meta --with-credit` does the same for the credit cost: rows
  cataloged before cost tracking (2026-07-23) recover what they actually cost from
  the task record — also a long run. `--catalog-stats` then shows the spend total.
- `--backfill-meta` (no "full") is the lightweight sibling: it only fills missing
  url/width/height, no prompt/seed/model fetching.

## Videos & published artwork

```bash
python -m moonglade --sync-videos                 # back up image-to-video mp4s
python -m moonglade --sync-artworks               # published titles/tags/likes/comments/views
python -m moonglade --sync-artworks --with-videos
python -m moonglade --sync-artworks --no-views           # everything except the view counts
python -m moonglade --sync-artworks --views-only         # ONLY the view counts, no re-walk
```

`--sync-artworks --with-videos` also downloads your animated artworks' video files into `videos/`.

`--sync-artworks` is what fills **My Art** — until it has run once, that screen has nothing
to list and tells you so. The Panel has the same job under Maintenance as **Sync
published-artwork metadata**, if you would rather not use a terminal.

### View counts, and the one thing worth knowing about them

`--sync-artworks` also collects the **view count** of every published work, which is what
lets **My Art** show a lifetime views total, a number and a little bar on every published
card, and a **Most viewed** sort. It costs a handful of requests for your whole library,
however many works that is.

**Asking PixAI how many views a work has adds one to that number.** That is PixAI's
behaviour, not Moonglade's, and there is no way to look without it counting. So Moonglade
looks *rarely and deliberately* — once per `--sync-artworks`, adding exactly one view to
each published work — rather than every time you open a screen. (It used to do the latter:
opening My Art fetched twelve view counts live, which both made the panel slow and quietly
added twelve views to your own most-watched pictures every time you looked at them.)

Use **`--no-views`** for a run that refreshes titles, tags, likes and comments without
touching your view numbers at all, and **`--views-only`** for the opposite — the counts on
their own, with no listing re-walk.

That split is how the app schedules it. The Control Panel's **View counts** row is a weekly
`--views-only` run, on by default; every *unattended* run of the metadata refresh passes
`--no-views`; and the published-artwork sweep never reads a view count at
all. Clicking **Sync published-artwork metadata** yourself still reads them, because that is
you asking. With `READ_ONLY` set in `config.json` the view read is skipped everywhere — it
changes a number on your PixAI account, so it sits behind the same switch as publishing and
deleting.

Because the counts are stored, everything that reads them — My Art's totals, the bars, the
sort — is instant and works over your LAN with no network call. They are as fresh as your
last sync, and My Art says so when only part of the library has been swept.

## Converting formats (`--convert`)

PixAI serves `.webp`; if you'd rather keep `.png` or `.jpeg` on disk (needs Pillow):

```bash
python -m moonglade --convert png                   # convert as files download
python -m moonglade --convert-existing              # convert what's already on disk (no token needed)
python -m moonglade --convert-existing --dry-run          # preview first
```

| Flag | Default | Meaning |
|---|---|---|
| `--convert` | — | `png` or `jpeg` (`jpg` works too); replaces each `.webp` after download |
| `--convert-existing` | off | one-shot pass over already-downloaded `.webp` files (defaults to png if `--convert` isn't given) |
| `--keep-webp` | off | keep the original `.webp` alongside the converted copy |
| `--jpeg-quality` | `92` | JPEG quality 1–100 (with `--convert jpeg`) |
| `--jpeg-bg` | `white` | `white` or `black` — the color transparency is flattened onto for JPEG |

## Live watch (`--watch`)

A live feed of your account: watch generations complete in real time, and
optionally auto-collect each one the moment it finishes.

```bash
python -m moonglade --watch                            # stream events until Ctrl-C
python -m moonglade --watch --watch-backup             # + download each finished gen immediately
python -m moonglade --watch --watch-seconds 600 # auto-stop after 10 minutes
```

## Importing your own media

From the **CLI**:

```bash
python -m moonglade --import-local                # catalog files dropped into the backup
python -m moonglade --import-local <DIR>          # copy an external folder in
```

Or from the **gallery** — click **Import** in the row under the banner (between **Train** and **Contests**) to open the
drop-zone window. Drop images, a folder, or a `.zip` (or browse), review the preview, optionally
add everything to a collection, and import. A big drop previews a capped grid, but the whole
selection is imported — a folder of thousands is sent in batches and added up, and if the server
ever leaves files out, the finished message says how many. Web import writes files onto the machine the gallery is hosted from, so
the **Import** pill is drawn only on that machine, and the import itself is refused for
anyone connecting from another device on the LAN — only a session on the server's own machine
can complete it. A LAN device can browse and generate, just not write files onto the host.

Where the files end up depends on where they came from. A folder from **outside** your backup
is copied in — pictures into `imported/`, videos into `videos/`. Files already **inside** the
backup (`--import-local` with no folder) are catalogued where they sit and not moved. Either
way they are tagged `source='local'` and given an ffmpeg poster if available (videos), and they
show under **Source → Imported** in the gallery. A file already in your library is skipped, so
re-running is safe. Nothing is uploaded to PixAI — this is your own library, separate from
sending a file to PixAI as a generation reference.

## Organizing files

One mode: normalize the whole backup into `YYYY-MM/` month folders with readable
`<prompt>_<taskid>_<mediaid>` names. It's idempotent, byte-safe, dry-runnable, and
**reversible**.

```bash
python -m moonglade --organize --dry-run               # preview
python -m moonglade --organize                         # do it
python -m moonglade --organize --embed-metadata # also embed meta into PNG/JPEG
python -m moonglade --undo-organize                    # roll back via the manifest
```

Organizing never breaks the gallery — file lookup is by `media_id`, so images can
live in any subfolder. (This is also why [Collections](Collections) survive
Organize.)

`--undo-organize` reverts the last `--organize` run. A file it cannot move back (one open in another program, or one whose old place already holds another file) stays in the manifest, so running it again finishes the job.

## Duplicate audit & dedup

```bash
python -m moonglade --audit                 # report -> _moonglade/records/audit_report.csv
python -m moonglade --dedup                 # dry-run plan
python -m moonglade --dedup --apply         # quarantine redundant copies
python -m moonglade --verify-dupes          # confirm quarantine is safe to delete
python -m moonglade --empty-duplicates      # preview: what would go to the Recycle Bin
python -m moonglade --empty-duplicates --apply   # send _duplicates/ to the Recycle Bin
```

`--empty-duplicates` empties `_duplicates/` only after a `--verify-dupes` that found every
quarantined file safe (a byte- or pixel-identical copy still in the library, nothing that
differs, no orphan), and only while `_duplicates/` holds exactly what that check passed: a file
added, removed or changed since stops it, and you check again. With `--apply` it checks once
more on the spot, then sends those files (and their Duplicate Review undo notes) to the
**Recycle Bin**, removes the folders left empty and reconciles the catalog. It never deletes a
file outright: without the `send2trash` package it refuses and changes nothing, and with
`READ_ONLY` set it refuses too.

`--verify-dupes` is read-only — unless you add `--restore-orphans`, which moves any
quarantined file whose keeper no longer exists back into `images/`.

In the gallery, all of this is the Control Panel's **Tidy** tab: **Find** (the audit and the
dry-run plan), **Review** (Duplicate Review), then **Move all to _duplicates/**, **Check
_duplicates/** and **Empty _duplicates/**, with **Delete library copies outright**
(`--dedup-delete`) kept apart — see
[Control Panel → Tidy](Control-Panel#tidy--duplicates-stray-files-and-broken-files).

Two modifiers: `--dedup-delete` (with `--dedup --apply`) deletes the redundant copies outright instead of moving them to `_duplicates/`. It keeps the copy that opens as a picture (the larger one when both do), and deletes another copy only when it is the same picture or is damaged; any other copy stays where it is and is listed. `--no-content` (with `--audit`/`--dedup`) skips the slower content-hash pass and does only the fast same-`media_id` location dedup.

## Curation backup

```bash
python -m moonglade --export-curation [FILE]                        # ratings, collections, tags, marks, notes
python -m moonglade --import-curation FILE                          # dry run
python -m moonglade --import-curation FILE --apply                  # fill-only
python -m moonglade --import-curation FILE --apply --curation-overwrite
```

Everything you made of the library, keyed by media id, so a catalog rebuilt from a fresh pull
gets it back. Local only. The rules (fill-only, unknown pictures, the undo file) are in
[Collections → Backing up your curation](Collections).

## Integrity check

```bash
python -m moonglade --verify-library                        # missing, empty, thumbnails
python -m moonglade --verify-library --verify-deep          # + files cut short
```

`--verify-library` is read-only. It checks every catalogued file for a missing or zero-byte
file, a missing or empty thumbnail (a video's poster), images on disk with no catalog row and
thumbnails with no row, and writes `integrity_report.csv` (one line per problem) and
`integrity_report.json` (counts and the time it ran) in the library's `_moonglade/records/` folder. `--verify-deep` also
reads the end of each file — PNG, JPEG, WebP and GIF end markers, an MP4's index — and lists a
file that stops short as *suspect*, without decoding it. Health's **Missing thumbs** and **Last
verified** tiles read the JSON report; see [Health → Library integrity](Health).

## Catalog repair one-shots

Each runs its pass and exits; all are idempotent and safe to re-run.

| Command | What it fixes |
|---|---|
| `--fix-model-names` | re-resolves catalog rows whose model name is blank or a raw numeric id (one API call per distinct model). Also runs inside `--sync`. |
| `--fix-model-names --relabel-removed` | additionally labels ids that **PixAI answered about and had no name for** (deleted models) as "Unknown or removed model" instead of leaving the raw number. An id whose lookup simply *failed* — timeout, 5xx, a dropped connection — is a different thing, and is now left exactly as it was and reported as `not checked`, so the next run picks it up. It used to get the "Unknown or removed model" label too, which is a permanent-looking answer to a temporary problem: a re-run then read the row as already resolved and never came back for it. |
| `--backfill-meta` | fills missing url/width/height only (see [Full metadata](#full-metadata) for the full-meta variant) |
| `--backfill-lineage` | fills in `source_media_id`/`derive_kind` (which image an edit, upscale or video was made **from**) for rows that predate lineage tracking, via `getTaskById`; powers Image Details' Lineage panel. Idempotent. |
| `--backfill-phash` | computes a perceptual difference-hash (dHash) for every image row that lacks one, powering the near-duplicate ("upscaled or recompressed copy") tier of the duplicates finder. Local Pillow work, no network. |
| `--faststart-videos` | losslessly rewrites every video so iOS/Safari can stream it over HTTP (`ffmpeg -c copy +faststart`; needs ffmpeg on PATH; skips already-fixed files; safe to run while the gallery or a live watch is collecting — each remux uses its own unique temp file) |

**Every clip the faststart sweep walks lands in exactly one of *rewritten*, *already OK*
or *failed*** — the closing `Done: … rewritten, … already OK, … failed (… total)` line
adds up. That's worth stating because you only ever run this command *because* a video
wouldn't play on your phone, and a clip ffmpeg refused to remux used to land in none of
the three: the totals quietly came out short and nothing named the file still broken. Now
a refusal is called out as it happens and listed again at the end as
`still not faststart:` with its full path, so you can go and look at it. Add `-v` and each
failure carries ffmpeg's own reason for refusing, which is the only thing that tells you
whether the file is salvageable.

### Thumbnails and the Similar index

Two more one-shots keep what the gallery shows in step with your files. Each has a button in
the Control Panel too (**Rebuild ALL thumbnails**, **Top up Similar**, **Rebuild Similar (slow)**).

| Command | What it does |
|---|---|
| `--rebuild-thumbs` | regenerates **every** thumbnail at the current size and quality (cures quality drift between eras), makes posters for videos that have none (needs ffmpeg), and sweeps thumbnails whose picture is gone. It overwrites in place, so the gallery never goes blank. |
| `--sync-similar` | tops up the **Similar** index — embeds only the images it doesn't have yet. This is the one you normally want: it can't lose existing rows, and after an interrupted build it resumes instead of starting over. |
| `--rebuild-similar` | drops the Similar index and re-embeds every image from your files. Only for an index that is actually broken (wrong or duplicated results). No network. |

Both Similar commands need the optional `torch` and `pixeltable` packages. Both are heavy:
don't run either one beside GPU- or RAM-heavy programs, because the index build holds a
large working set in memory.

## Account: credits, coupons & cards (read-only)

Quick CLI views of your PixAI account state. Each one prints and exits; none of them spend
or change anything.

```bash
python -m moonglade --credit-log             # full credit ledger: purchases, claims, gifts, spend, refunds
python -m moonglade --coupons                # Credit Boost coupons you currently hold
python -m moonglade --card-history           # recent benefit-card history (uses, refunds, expiries)
```

| Modifier | Applies to | Effect |
|---|---|---|
| `--credit-log-count N` | `--credit-log` | how many recent entries to show (default 30) |
| `--credit-log-before CURSOR` | `--credit-log` | page further back using a cursor printed by a previous run |
| `--coupons-history` | `--coupons` | show the past (redeemed + expired) view instead of what you hold now |
| `--card-history-all` | `--card-history` | page all the way back and print every card TYPE ever used |
| `--card-history-count N` | `--card-history` | how many recent records to show (default 20) |

The same information is in the Control Panel's **PixAI account** view — see
[Control Panel](Control-Panel).

### More account commands

```bash
python -m moonglade --account                          # credit balance, membership, subscription (read-only)
python -m moonglade --cards                            # your free-generation cards and how many tickets each holds (read-only)
python -m moonglade --claims                           # rewards ready to claim: daily credits, agent stamina (read-only)
python -m moonglade --claim all --confirm              # claim them (or --claim <id> for one)
python -m moonglade --mirror-check                     # is the Mirror to PixAI session alive, and for how many more days?
```

`--claim` is the only one of these that grants anything: free credits or stamina, to your own
account. It needs `--confirm`, and `READ_ONLY` in `config.json` refuses it. `--account`,
`--cards` and `--claims` only read. `--mirror-check` checks (and, where it can, refreshes) the
saved session; it spends nothing and never prints the credential, only the days left. For
`--cards`, and how a matching card is applied to a generation, see
[Generating → Free cards](Generating#free-cards---cards--auto-applied); for what `READ_ONLY` covers,
[Trust & Safety](Trust-and-Safety#the-read_only-flag).

## Reclaiming disk space

A mature backup accumulates things you may want to remove. Nothing below touches your
images — but read the notes, because two of these are *regenerable* rather than *disposable*,
which is a different promise.

The app's own leftovers are never yours to clear: since 3.20 it removes them itself (the old
desktop app's `pixai_gui_settings.json`, an empty stray `catalog.db` beside the program, the
legacy `catalog.csv`), and its logs keep themselves small.

### Yours to choose

| Path | What it is |
|---|---|
| `pixai_backup/catalog.db.bak*` | Copies of the catalog someone saved before a risky change. The live catalog is `catalog.db`; Moonglade never makes or reads these, so it leaves them to you. Once you've used the app since, they're dead weight — and they are large, often ~85–100 MB each. |

### Safe once verified

**`pixai_backup/_duplicates/`** is the dedup quarantine — copies `--dedup --apply` moved aside
rather than deleted, precisely so you could change your mind. There is a command whose whole
job is to confirm emptying it is safe:

```bash
python -m moonglade --verify-dupes
```

It re-checks that every quarantined file still has a surviving copy elsewhere in the backup.
Only delete the folder once that passes.

### Regenerable, but you'll pay to rebuild

**`pixai_backup/gallery/`** holds the gallery's thumbnails — one per image, so on a large
library it is tens of thousands of files and several GB. Deleting it costs you nothing
permanent, but the gallery will regenerate them on demand and the first browse afterwards
will be slow. Worth doing only if you're genuinely short of space.

### Not cruft — just untidy

If a lot of files sit directly in `pixai_backup/images/` rather than in `YYYY-MM/` month
folders, they simply predate (or postdate) the last organize run. That's cosmetic, not a
problem, and it's reversible:

```bash
python -m moonglade --organize --dry-run          # preview, changes nothing
python -m moonglade --organize                    # normalize into YYYY-MM/
```

`--organize` writes `organize_manifest.csv` (in `_moonglade/decisions/`) and `--undo-organize`
reverses it, so this is a safe thing to try.

### Where the space actually goes

Before deleting anything, it's worth knowing the shape of your own backup — on a large
library the answer is almost always "the images themselves", and the reclaimable cruft is a
rounding error by comparison:

```bash
python -m moonglade --catalog-stats
```

**Images you've already deleted are counted separately, not as part of the library.** A
gallery delete moves the file into `pixai_backup/_deleted/` rather than destroying it (see
[Deleting & Sync](Deleting)), so it is still real bytes on your disk — but it is not part
of your collection any more, and folding it into "Image files on disk" inflated the exact
number you are reading this screen to decide about. It now gets its own line with its own
size and where to go and reclaim it:

```
  + 412 soft-deleted in _deleted/ (1.9 GB) -- purge in the gallery's Trash to reclaim
```

The line only appears when there is something in there. `--count` reports the same split
under its **On disk** heading.

> **A note on where your library lives.** By default `pixai_backup/` sits *inside* the
> install folder, which is why the app directory looks enormous. Nothing requires that —
> the Control Panel's library folder points anywhere you like (`--out` does it for one run),
> and keeping the library on a separate path (or drive) makes the app folder itself small, easy
> to back up, and easy to replace wholesale when you update.
