# The Control Panel

Reached from **Panel** (the gear) in the gallery header. It runs the same maintenance commands the
CLI does, as background jobs with a live log and a progress bar, so routine upkeep never
needs a terminal. It also holds your login accounts and Stop / Restart for the
server itself.

**Most of it runs itself.** The block at the top of the console — **Runs itself** — lists the
jobs the app performs on its own: what each one is, how often it runs, when it last ran, when
it next will, and a **Run now** beside it. The buttons below it are still there and still work;
they are simply no longer the only way anything happens. See
[Runs itself — the living library](#runs-itself--the-living-library).

**Panel** opens the Panel as an **overlay on top of the gallery**, not a separate
page — click it again or `Esc` to close. Its tabs are **Maintenance** and **Tidy** (duplicates,
stray files and broken files, all in one place — see [Tidy](#tidy--duplicates-stray-files-and-broken-files)),
plus **✦ Branding** once it is earned; **Accounts**,
**Trash**, and **PixAI account** (your cards, coupons and credit ledger) are their own
tiles inside Maintenance, each opening as a further overlay on top of the Panel itself.
**PixAI account** opens on a strip of figures — credits, how much of that is paid and how
much free, free cards on hand, coupons, and your **followers** and **following** — above
tabs for the card roster, coupons and the credit ledger. The card history says what happened
to each card — consumed, refunded, expired or revoked — and names a task only beside a card
that was attached to one. Every figure on it is a reading:
the window never spends, redeems, purchases, follows or unfollows anything.
The **Runs itself** list heads the job console; the older single **Standing order** (the timer) — the
auto-sync schedule — still lives in that console's **Ledger** view. (The old separate
`/panel` page retired with the classic interface, 2026-08-08.)

Like every page in the gallery, it needs a login (see [Setup](Setup)).

The round **?** in the Panel's header opens the app's [guide](Home#help-inside-the-app) on this
page. The first time you open the Panel, a welcome card offers a short tour of the console, **Runs
itself**, **Sync now** and the About row (see
[The first-run guide](Home#the-first-run-guide)).

## Library at a glance

The sidebar's **The library → At a glance** list shows the images, videos and collections in
your catalog, plus your live PixAI credit balance (with how much is paid and how much free)
and free-card count. The **Catalog & files** tile holds the downloads and the library folder.
**Download catalog (CSV)** saves the whole catalog to your browser's
Downloads — it does *not* write a file into your backup folder. **Download curation (JSON)**
beside it saves just what you made of the library — ratings, collections and their order,
smart collections, tags, keeper/reject marks and notes — as one file that goes back in with
`--import-curation` (see [Collections → Backing up your curation](Collections)). The
**library folder…** chip, drawn only on the machine running the gallery, sets where the
library lives (see [Backing Up](Backing-Up#where-the-library-lives)).

## Running a maintenance job

The job console has two views, **Pipelines** (the buttons) and **Ledger** (the history).
Click a button and the job starts as a background run of the command-line tool
(`python -m moonglade`):

- **One job runs at a time.** While one is running, the console shows that job — its name, a
  progress bar and the live log — in place of the buttons, and a second request comes back
  with *"a job is already running"*.
- The **live log** streams the command's output when you're signed in locally; a LAN
  session sees a placeholder line instead — job output is shown only on the server's own
  screen. A **progress bar** shows done / total (and how many are new) for jobs that
  report progress, for both.
- When it ends the console shows **✓ Finished** (or **Finished with N warnings**) with the
  last lines of the log, and the run lands in the **Ledger**.
- **■ Stop this job** terminates the run. Like the destructive jobs below, stopping is
  restricted to the machine hosting the gallery.

The buttons are in three groups: **Sync — the daily pull**, **Tend — care for the files** and
**Check — read-only**.

### Sync — the daily pull

**↻ Sync now** (*pull new + fill metadata*) is the one-shot refresh (`--sync`): incremental
pull with full metadata, re-resolve unlabeled model names, fill rows still missing
prompts/seeds/models, build missing thumbnails, and flag rows deleted on PixAI. This is
the button you'll use most. See [Backing Up](Backing-Up). Under it, a line shows when it last
ran and how that went, and whether Sync runs by itself — *auto on — every 12 hours* — the same
answer its **Runs itself** row gives. When the Ledger's standing order is on and names Sync, the
line says *· the standing order*, because then that is what runs it; *auto off* means Sync runs
only when you press it.

### Tend — care for the files

Anything that moves or overwrites files asks first: the first click turns the
button into **Confirm — …** with its name, and a second click runs it. These only run for a
request from the machine hosting the gallery. Signed in from a tablet on your LAN you can
browse, generate and run the read-only checks, but a job that changes files returns *"this
action changes files; localhost-only"* — deliberate, because they move or overwrite files on
the server's own disk. The same rule holds in the [Tidy](#tidy--duplicates-stray-files-and-broken-files) tab.

**Organize into month folders** and the **Dedup** chain moved to the **Tidy** tab on
2026-11-19; a line here, *Organize and Dedup moved to Tidy ›*, takes you there.

- **Thumbnails & Similar index** — **Rebuild ALL thumbnails** regenerates every thumbnail at
  current settings, extracts posters for poster-less videos, and sweeps orphans. It
  overwrites in place, so the gallery never goes blank. **Top up Similar** embeds any images
  the visual-similarity index doesn't have yet and leaves everything already in it alone.
  **This is the one you normally want.** It can't lose existing work, and if a previous
  build was interrupted it carries on from where that stopped instead of starting over.
  No network; needs the optional `pixeltable` install. **Rebuild Similar (slow)** drops the
  index and re-embeds **every** image from scratch. Reach for it only when the index is
  actually *broken* (wrong or duplicated results), not merely incomplete — on a large
  library it takes roughly three times as long as a top-up and discards whatever was already
  there. Both Similar jobs are heavy: don't run them beside GPU- or RAM-heavy programs.
  **Backfill perceptual hashes** computes the fingerprint for every image that lacks one,
  which powers the near-duplicate tier of the duplicates finder (local work, no network).

### Check — read-only

Each row shows when it last ran, with a **run ▸** beside it:

- **Catalog stats** — counts summarized straight from `catalog.db`.
- **Inventory count** — counts what's on your account so you can compare it to what's
  local. Downloads nothing.
- **Sync published-artwork metadata** — merges titles, tags, likes and aesthetic scores onto
  matching rows. It re-reads your whole published list, so it takes much longer than
  **Sync now**. You rarely need it: the **Published-artwork sweep** in
  [Runs itself](#runs-itself--the-living-library) keeps this current on its own. This is
  the *whole* re-read, for when you want every work refreshed this instant.
- **Sync i2v videos** — finds image-to-video tasks and downloads their mp4s. It also
  re-scans your whole history, which is why the automatic version is in
  [Runs itself](#runs-itself--the-living-library).

Below the rows, **Test pull** takes a number — the box (1–200, default 20; anything outside
that range is clamped) — and **Fetch N recent** pulls that many of your most recent tasks.
Good for a quick smoke test after changing settings.

The full re-walk (re-pull ALL history + metadata) has no button of its own. It appears in
[Runs itself](#runs-itself--the-living-library) purely as a sixty-day floor, never as a timer,
and its **Run now** starts it by hand.

(**Verify _duplicates/** and **Verify library integrity** moved to the **Tidy** tab, beside the
files they check.)

## Tidy — duplicates, stray files and broken files

One tab for everything that tidies the library's files (2026-11-19). Before it, the same work
sat in three places: Health's Duplicate Review and Broken files list, the Dedup chain and
**Organize into month folders** under Maintenance's Tend, and **Verify library integrity** under
Check. Tidy runs the same jobs and the same checks as before; nothing new deletes anything, and
nothing that moves or deletes files got any easier to reach.

The tab has three columns, each with its count and its buttons. The counts are Health's own,
re-read when a job here finishes. While a job runs, the console's running view (name, bar,
log, **■ Stop this job**) sits above the columns, and the finished job's result box stays there
until you dismiss it or start another. It is the same console as Maintenance's: one job at a
time, whichever tab started it.

### Duplicates

The count is Health's **Duplicates** tile (copies of a picture saved in more than one folder),
with **Reclaimable** under it.

- **Find** — the duplicate audit and the dedup preview, one after the other. Both are
  read-only: nothing moves. The audit runs the full check (identical files under different
  names too) and writes `audit_report.csv` to the library's `_moonglade/records/` folder (the
  quick same-id-only check is `python -m moonglade --audit --no-content` on the command line);
  the preview starts only if the audit finished cleanly. The result box leads with one plain
  sentence (for example *"14 duplicate files would move to _duplicates/ (25.6 MB). Nothing moved
  yet."*), and the file list sits folded under **Show the 14 files**.
- **Review** — opens **Duplicate Review** on top of the Panel (← **Tidy** brings you back). It
  shows each group side by side; you keep one copy in each group and the rest move to
  `_duplicates/`, with **Undo** on each group. See [Health → Duplicates review](Health#duplicates-review).
- **then** — the rest of the road:
  - **Move all to _duplicates/** (marked with a lock; greyed out until **Find** has run in this
    Panel session) moves every redundant copy the preview listed aside to `_duplicates/`, keeping
    the copy that opens as an image, then the larger, then the most-organized one. It checks the
    moved files afterwards on its own.
  - **Check _duplicates/** (read-only, any time) confirms every quarantined file is
    byte-identical (or pixel-identical) to a copy still in the library, and flags anything that
    differs and any orphan (a file with no copy kept). Its sentence says how many files and how
    much space, for example *"All 14 files in _duplicates/ (25.6 MB) have a copy kept in the
    library. Safe to delete."*
  - **Empty _duplicates/** (locked) is the last step. It opens only straight after a **Check**
    that found every file safe — any other job, or a move in Duplicate Review, closes it again
    until the next **Check**. The first click turns it into **Confirm — send 14 files (25.6 MB)
    to the Recycle Bin**; the second sends exactly the files that **Check** passed (and their
    Duplicate Review undo notes) to the **Recycle Bin**, removes the folders left empty and
    reconciles the catalog. Before it moves anything it makes sure `_duplicates/` is still
    exactly what **Check** saw — a file added, removed or changed since stops it — and checks
    every file again on the spot. Like the other steps that change files it runs only on the PC
    running Moonglade, and `READ_ONLY` refuses it. Nothing is deleted outright: if the
    `send2trash` package is missing (the launcher installs it with the rest), it refuses and
    changes nothing. Its run lands in the **Ledger**.
- **or, with no _duplicates/ safety net** — **Delete library copies outright** (locked) re-runs
  the dedup and deletes redundant copies **in the library** directly, instead of moving them —
  no `_duplicates/`, no Recycle Bin, no undo. It never deletes a copy that is not the same
  picture as the one kept. It keeps the old chain's gate: greyed out until **Find**, **Move all**
  and **Check** have run, in that order, in this Panel session.

### Stray files

The count is the pictures not in a month folder (the flat `images/` folder and any old
`batches/`). **Preview** shows the organize plan without moving anything, and what it found
replaces the line under the count (*"7 would move"*). **Move** (organize into month folders)
normalizes the backup into `YYYY-MM/` folders with readable filenames, writing an undo manifest.
**Undo** replays that manifest backwards, then deletes it, keeping any move it could not undo for
the next Undo. There's no second manifest to undo the undo.

### Broken

The count is the rows on the **Broken files** list from the last integrity check, with how many
of them can be fixed. **Check** runs that check (`--verify-library --verify-deep`, read-only):
missing and empty files, files cut short, missing or empty thumbnails; the log shows the summary
and the first lines of `integrity_report.csv`, and the column says when it last ran. **Fix all**
opens the **Broken files** list's own confirm (the totals, then **Fix all recoverable**).

Under the three columns, when the last check found broken files, sits the **Broken files** list
itself — chips, rows, each row's one fix, **Mark lost** — exactly as described in
[Health → Broken files](Health#broken-files). Health's problem tiles, its **Duplicates**,
**Reclaimable** and **Missing files** tiles, and a fix run's Activity row all open this tab.

On the phone, the Control tab still carries Organize, the Dedup chain and the two checks, and
Health still opens Duplicate Review and the Broken files list; the phone layout's own redesign
brings Tidy there.

## Download workers

How many images download in parallel (1–16, default 4) is part of the standing order. The
**Ledger** view shows it at the end of the **Standing order** line (*· 4 workers*) — it is shown
there, not changed there. The number is used by **both** your button clicks and every
automatic run. More workers mainly speed up a big metadata backfill or a first catch-up;
**Sync now** only pulls what's new, so it rarely needs many.

## Runs itself — the living library

**Runs itself** is the block at the top of the console, above the buttons. It is the list of
jobs the app performs on its own, and each row says the same four things: what the job is,
**how often** it runs, **when it last ran**, and **when it next will** — with a **Run now**
beside it, because a job that runs itself should still be one you can start by hand.

Everything in it is on by default. Flip a row **off** to stop it; change its **every** to
change its cadence. (Before 3.21.2 the sweep ran every 15 minutes and Sync every 6 hours. A row
still at one of those old defaults moves to the new one by itself; a cadence you picked in the
Panel stays as you set it.)

| Job | How often | What it does |
|---|---|---|
| **Published-artwork sweep** | every 6 hours | Re-reads PixAI's list of your published works and refreshes their titles, tags, likes, comments and visibility. It never reads view counts. Publishing a piece, and starting the app, still run it straight away. |
| **Sync now** | every 12 hours | The one-shot refresh (`--sync`), then a perceptual-hash backfill straight after it. The live mirror keeps new work coming in between. |
| **View counts** | weekly | Reads how many views each published work has. Asking adds one view to each, so this is the only job that touches those numbers — see below. |
| **Sync i2v videos** | daily | Backs up your image-to-video generations. |
| **Reconcile deleted** | weekly | Flags catalog rows whose task is gone from PixAI. |
| **Top up Similar** | daily | Embeds anything the visual-similarity index is missing. Needs the optional ML install; without it the row stays asleep rather than failing nightly. Heavy: don't run it beside GPU- or RAM-heavy programs. |
| **Full re-walk** · **Rebuild Similar** · **Rebuild ALL thumbnails** | only if it hasn't run in 60 days | The three jobs with no incremental form. They are not on a cadence — this is a floor under them, so a library can't drift for months untended. Rebuild Similar is the heavy one: don't let it run beside GPU- or RAM-heavy programs. |

### The sweep, and why it's cheap

The **published-artwork sweep** is the one that matters most, because publishing is written
only to *this* machine's catalog: nothing else on earth hears about it until something reads
PixAI's own list back. (That is how a piece published from the app could vanish from **My
Art** on the other install.) So the sweep reads it back — on a timer, once shortly after the
app starts, **and the instant you publish, unpublish or re-tag anything**, which makes the
machine you published from right immediately instead of within the next quarter hour.

It costs almost nothing because it stops early. It walks your published works newest-first
and gives up after two pages in a row that hold nothing it needs — the same "stop when you
reach what you already know" the incremental pull has always used. So a quiet sweep is one
or two pages, not your whole history.

Two consequences worth knowing:

- Works **younger than 90 days** have their like and comment counts refreshed on **every**
  sweep — those are the numbers still moving.
- **Older** works refresh at most **once every 48 hours**. Every two days the sweep walks
  the whole history once to collect them, and is quiet again after that.

The **Sync published-artwork metadata** row under **Check — read-only** is unchanged and still does the full
re-walk, for when you want every work re-read this instant.

### View counts have their own row, on purpose

Asking PixAI how many views a work has **adds one to that number** — PixAI's behaviour, not
Moonglade's, and there is no way to look without it counting. So the view read is not part
of anything that runs unattended:

- The **published-artwork sweep** never reads a view count at all.
- **View counts** is its own weekly row, on by default. Turn it off and your view numbers are
  never touched by the app again; press its **Run now** and it reads them once, that minute.
- A **scheduled** run of **Sync published-artwork metadata** — from this list, or from the
  standing order — skips the view read too. Clicking that button **by hand** still reads
  them, because that is you asking.
- With `READ_ONLY` set in `config.json`, the view read is skipped everywhere, by hand
  included: it changes a number on your account, so it sits behind the same switch as
  publishing and deleting.

### What never runs itself

**Nothing destructive, ever — not now, and not as an option.** Organize, undo organize
and dedup (quarantine or delete) have no row here and cannot be given one:
they stay buttons, with their confirm and their server's-own-machine gate exactly as before.

### The rest of the rules

- It's an **in-process timer, not an OS cron**: jobs fire only while the gallery is running.
  On a Mac, start Moonglade when you log in (**System Settings > General > Login Items**, add
  `Moonglade.command`) and this timer does the rest.
  For always-on backups on Windows, point Task Scheduler at the CLI instead. The action runs
  `python` with the arguments below, and its **Start in** is the app's folder (the one
  holding `config.json`), which is where `python -m moonglade` finds the app:

```bash
python -m moonglade --update
```

  The task uses the library folder set in the Control Panel. Add `--out <folder>` only for a
  task that should use another library: a run that names its own library never moves one, and
  refuses a library still in an older layout.

  The code folder also runs on its own, which suits a task with no **Start in**:
  `python "C:\path\to\app\moonglade" --update` works from any folder.

  A task made before 3.20 names `moonglade_backup.py`, which is gone. Moonglade finds such a
  task when it starts and says so in the corner: **Fix it** rewrites it to the code-folder
  line, with the same arguments.

- **One job at a time**, as always. A job whose turn arrives while another is running simply
  waits for the next minute.
- **A finished job never moves the page you are reading.** It announces itself the way
  everything else does — the notice in the corner and a row in **Activity** — and touches
  nothing else: not your page, your search, your address or the pictures you have ticked.
- Changing a row (**on/off**, **every**, **Run now**) requires a request from the server's
  own machine, like the destructive buttons. A LAN session — including the phone — still
  **sees** the whole list and what it is doing.

### The standing order

The single **Standing order** in the console's **Ledger** view is still there and still
works: one job, one cadence, chosen from the **Run** dropdown. It predates the list above,
it is independent of it, and the list never doubles up on whatever job it names.

## Recover a task by ID

Paste a numeric task id and click **Import** to pull that one generation or edit straight
into your gallery. Handy for edits and anything in Favorites that the normal listing skips.
It downloads your own finished media and spends nothing; if the task is already catalogued
it tells you and links straight to it.

## This device

One display setting, kept in **this browser** rather than in your settings file — so the
same account can have it one way on the phone and another way at the desk.

**Blur behind popups.** The gallery's popups — the Panel itself and its own sub-windows
(Trash, the accounts pages, the Stop/Restart confirm), the Folio, My Art, Contests,
Publish, the command palette, the AI Tools catalog, the Generate dock's settings
— dim the gallery behind them and blur it. The blur is the expensive half: for as long as
the popup is open the browser is
re-blurring your whole library behind it, and on a phone or an older laptop that is the
single heaviest thing on screen.

Switch it **Off** and popups keep the dark backdrop exactly as before; the pictures behind
it just stay sharp. It applies the moment you click it, including to the Panel you clicked
it in, and it is remembered for next time on this device only. Turning it back **On**
restores the same blur — nothing else about how popups look or open changes either way.

The same switch is on the phone's **Control** screen, in its **This phone** section.

**On a phone** the Control tab is in three sections. **Jobs** opens first: **↻ Sync now** and
**Tidy** (the duplicates, the same review Health opens) side by side, when Sync last ran, then the
job console — each scheduled job with how often it runs and whether it is on, Sync once, read
the way the desktop Panel reads it — and under it the Pipelines and the Ledger (with the standing order), Recover a task by ID, the Live Mirror with Restart and Stop, and Accounts.
**Health** has At a glance and [Collection Health](Health), Trash and the two downloads. **This
phone** has Library paging, Data saver and About, then the blur switch, Branding and the skins.

**Library paging** (phone). The first row of the phone's **Control → This phone** section: **Pages** (the default — **‹ Prev · Next ›**, a page at a time) or **Continuous** (the library
loads as you scroll). It is the same choice the gallery's long-press sheet makes (see [Gallery](Gallery)),
kept in the phone's browser like the blur. Tapping either one here also clears the small dot under the
gallery's ▦ ▭ keys, the same as the long-press does.

**Data saver** (phone). Library paging's neighbour on the phone's **Control** screen, with three modes — **Off**,
**Auto on metered** (the default) and **Always** — kept in the phone's browser like the blur. While it
is on: thumbnails are the small 256 px size, a picture opens as a blurred thumbnail with **Tap to load
full size** (and its size) until you tap, videos do not autoplay or preload, the phone's own automatic
refresh after a generation finishes waits (a pull still works), and a **◐ Saver** chip shows in the
header. **Auto** follows the connection where the browser can report it — Chrome on Android says whether
you are on cellular — and where it cannot, which is every iPhone browser, Auto stays off and the row says
so; choose **Always** there. The server's own scheduled sync runs on the machine it is on and is not
affected.

## Identity

The **mark** beside the title and the **skin** the whole suite wears, in one strip at the
foot of the Maintenance tab, with a small sample showing the two together — a mark and a
palette are judged as a pair, so they are picked as one.

Free marks and unlocked skins are one click each and apply everywhere immediately; the
skin is saved to your account and follows you to every device. Anything still locked is
shown rather than hidden — a gold padlock tile that names what unlocks it when you hover over
it.

### Type

Five curated pairs of faces — one for the italic display voice (titles, headings, the
sample above) and one for everything else. Tap a pair and both change at once, everywhere.

Both faces come off **your own machine**: nothing is downloaded and nothing is served, so
the picker costs nothing to load and works with no network at all. A face a particular
computer doesn't have falls back inside the same pair, which is why each one is a short
list rather than a single name. Monospaced labels — the small uppercase kickers all over
the app — never change; they are meant to read as machine type whatever else is on screen.

Your pair is remembered **in this browser**, like the popup-blur switch above and unlike
the skin: the same account can read Verdana on the phone and Palatino at the desk. It is
applied before the page paints, so there is no flash of the old face on the way in.

## Live Mirror

A status readout for the push connection that mirrors each generation the instant it
finishes: connected or reconnecting, when the last event arrived, and how many items it has
mirrored this session. It's read-only, free, and always on while the server runs — which is
why `--update` is a fallback rather than the only way new work lands locally.

PixAI closes these connections from its side now and then, several at once. When a connection
that had been up for a while drops, Live Mirror reconnects within a second or two and then
reads back your most recent generations, collecting anything that finished while it was
away. A connection that keeps failing straight away waits a little longer each time, up to a
minute, so a PixAI outage never turns into a flood of retries.

Finished generations arrive on their own **task feed** (a separate connection that only listens);
the push connection above carries your notifications. The tile's line says how the task feed is
doing: live, idle (it wakes when you send a generation), waiting, reconnecting, or stopped with
the reason, such as PixAI refusing the API key. Whatever the feed misses, the catch-up reads back
after every reconnect.

> Not to be confused with **Mirror to PixAI** (Maintenance tab, below), which goes the
> *other* direction. Live Mirror pulls what you make on PixAI *into* your local library;
> Mirror to PixAI files what you make *in Moonglade* out to your PixAI web library.

## LAN discovery

The card that says how other devices reach Moonglade: whether it is broadcasting its name on your
network, the address to open (with **Copy** and **QR**), and, on the server machine, **Reach**
(**This PC** or **LAN**), the port and the broadcast name. With **Reach** on **LAN**, the address
other devices use is `https://`. The card links **this PC's certificate**: install it once on a
phone, tablet or Mac and that device stops warning about Moonglade's certificate. The card also
shows that certificate's **SHA-256 fingerprint** to check before you install it (see [The
Gallery → Using HTTPS](Gallery#using-https)). Read the fingerprint here on the PC, not on the
device you are checking. If the card says the network traffic is not encrypted, the line after it says why.

The **QR** shows whenever this PC has a home-network address and **Reach** is on **LAN**, whether
or not the name is being broadcast, with the address written under it. It carries only that
address: no sign-in, password or token. The phone that scans it signs in the normal way when it
gets there. While the name is not broadcast, the address is this PC's numbers (such as
`https://192.168.1.20:5057/`), since a `.local` name only answers while it is.

## Mirror to PixAI

*(Maintenance tab.)* Off by default. When it's on, each new generation you make in Moonglade
is also filed into your **pixai.art web library** — the same place things land when you
generate on the website — instead of living only in your local backup. Handy if you like
having your work visible in your PixAI account too. When it's off, nothing changes.

It works by riding your own PixAI sign-in from the website. There are two ways to connect. On the
PC running Moonglade, the tile's **Connect** button reads the pixai.art sign-in from that PC's
Chrome, Edge or Brave in one click (the sign-in has to be there; if it isn't, it says so). It too
accepts only a sign-in for the **same PixAI account as your API key**. The bookmark below works
from any browser and any device on your home network:

1. Drag **Connect from PixAI** from the tile to your browser's bookmarks bar. (Clicking it
   on the Control Panel itself does nothing but remind you; it has to run on PixAI.) The
   bookmark remembers the address you opened Moonglade at, so make it in the browser you
   use for PixAI, from the address that browser reaches Moonglade on.
2. Open **pixai.art**, sign in, and click the bookmark. A small Moonglade window opens (sign
   in to Moonglade there if it asks), takes your PixAI sign-in from that tab, and shows
   *Connected · N days left*, or a plain reason it wasn't. It only accepts a sign-in for the
   **same PixAI account as your API key**; a tab signed in as anyone else is refused. Close
   the window when you're done.
3. Flip the toggle to **on**. It refuses to turn on until a session is connected, and tells
   you so. The switch only works from the server machine itself; the bookmark works from any
   device on your home network. From another device it works only at Moonglade's `https://`
   address, so the sign-in is always encrypted on its way across the network: make the bookmark
   from the `https://` address (the LAN discovery card shows it), and a bookmark made from an old
   `http://` address is refused with a sentence saying so (see [The Gallery → Using
   HTTPS](Gallery#using-https)). On the PC itself, `http://localhost` is fine.
4. From then on it renews itself while the app is running. PixAI's session lasts a week from
   each renewal, and Moonglade renews it about once a day, so it survives the app being closed
   for up to about six days. You only need the bookmark again if you sign out of PixAI, or if
   the app was closed long enough for the session to lapse.

**Disconnect** (on the tile, from any device on your home network, while a sign-in is stored) makes Moonglade
forget the PixAI sign-in: it deletes the stored copy, stops renewing it and turns the switch off.
That ends Moonglade's hold on it, not PixAI's: to end the sign-in itself, sign that session out on
pixai.art's own sessions page (your profile's settings). Use both if you think the sign-in was
copied.

The ring on the tile shows how much of the current session is left, out of its own week. It
stays green through the normal renewal; it turns peach only if a renewal actually failed (it
keeps retrying, and says so) or if `READ_ONLY` is stopping it, and red once the session has
expired. Renewal never runs while the mirror is switched off or while `READ_ONLY` is set.

Things worth knowing:

- Generations filed this way follow the **website's** content policy, not the stricter
  mobile-app one — the same rules as generating on pixai.art in a browser.
- **Every spend guard still applies.** `READ_ONLY` blocks it like everything else, it's a
  single create per submit, and if the session isn't usable it **refuses and spends
  nothing** rather than quietly falling back to your API key. See
  [Trust & Safety](Trust-and-Safety).
- `python -m moonglade --mirror-check` verifies the renewal loop from the command
  line without spending anything, once the bookmark has connected a session.

## Server

- **⟳ Restart** — needs the managed launcher, **`Moonglade Launcher`** (it relaunches the
  process); the button is disabled when the server was started headlessly, and the tile
  says *Unsupervised* instead of *Supervised*.
- **■ Stop** — shuts it down cleanly from the browser. No Task Manager.

Each asks first: the button turns into **Confirm — Restart?** or **Confirm — Stop?**, and a
second click does it. Both are available to any signed-in session. A reconnect overlay waits for the server to
come back after a restart. If you close the Panel (or the page reloads it) while that wait is
running, reopening it picks the wait back up instead of showing an idle Panel.

## Updates and About

Moonglade watches for new releases **while it is running** — it asks about once an hour, so
you find out that a version is out without having to come and look. When one turns up it
says so in three places at once: the **About** row at the foot of this sidebar gains a gold
dot and reads *"About Moonglade · ● 3.7.3 available"*, a strip appears across the top of
whatever screen you are on — *"Moonglade v3.7.3 is ready"*, with **Update** and **Not now** —
and the row opens **About** when you click it. **Not now** folds the strip into a small
*v3.7.3 ready* pill.

**Your catalog is copied before every update.** Before anything is pulled, the update saves
`catalog.db` as `catalog-before-update-<date>-<time>.db` beside it in your library folder, and
keeps the last three. It is a proper copy of the live database, safe to take while the app is
using it. If that copy cannot be made, the update stops there and nothing changes. To go back
to one, stop Moonglade, put your `catalog.db` aside and rename the copy to `catalog.db`. The
update window shows it as its first step, *Back up the catalog*.

**It never installs anything by itself.** The check tells you a release exists and stops
there; the update is pulled, applied and restarted only when you press **Update now** in
the update window and confirm it. There is no silent update and no automatic one — see
[FAQ](FAQ) for what pressing it actually does. To reach that window, click the gold stamp:
About opens leading with a card that reads *"v3.7.3 is out"* (with the release's title) and a
**View the update ›** button, and that button opens the update window. While an update is
running the stamp reads *updating…* and opens the window that is reporting it.

**About** is the app's own "what am I running" card. It shows Nel, the name, and a line such
as *app 3.15.0 · art pack v6 · 2026-10-01*, then **this version's changelog** — the headline
changes of the release you are running, and a short *Under the hood* line for the rest.
**Earlier versions ›** lists the older entries in this install's changelog; click one to read
it and **‹ This version** to come back. Along the bottom, **Guide** opens the
[in-app guide](Home#help-inside-the-app), **Report an issue ↗** opens the project's issue
page and **Releases ↗** its release notes. Up to date, the stamp shows the build (for
example `v3.15.0 · 1a2b3c4`) and opens the same card. On a phone it is **Control → This phone →
About Moonglade**, and the guide's last page is About too.

**An update that worked says so when the app comes back.** Pressing **Update now** ends in
the page reloading into the new version, and a small note appears in the corner on the way
back in — *"Updated to v3.8.1"* — and waits there until you close it. It is checked, not
assumed: the note appears only when the version the app is really running is the one you were
promised. An update that failed or was rolled back says nothing at all, and cannot say
it later against some future release that happens to match. It appears once, for the update
that earned it; reloading the page again does not bring it back.

**What's new.** The first time each account signs in after an update, that note is replaced
by one that also carries the release's title and a **What's new** button (there it writes a
version as `3.8` for a `.0` release and `3.8.1` for a patch). For a new feature release the
button opens a one-time sheet,
**New in 3.8**: up to four of the release's headline changes, each with **Show me ›** where it
belongs to a screen (it opens that screen), then **Full changelog in About ›** and
**Continue**. For a patch release the button opens About instead. Closing the note skips the
sheet — About keeps the changelog a click away — and it is shown once per version per account,
after any achievement notices from the same sign-in. A brand-new account is never told it was
"updated": it was just made.

The strip that says a release is *available* appears **once per version** — not once an hour, and not again the next
time you load the page. Opening this Panel asks GitHub for a fresh answer rather than
showing you one that could be half an hour old; opening and closing it repeatedly costs
nothing, and neither does the hourly check (roughly two dozen requests a day against an
allowance of sixty an hour). A machine that is offline simply doesn't hear anything — the
check is deliberately quiet about its own failures.

## Accounts

The **Accounts** tile in the Maintenance tab lists your gallery login accounts; its
**Manage…** button opens them. To pair an Apple TV, press **Pair a TV…** on your own row and type the six-character code the TV shows; the TV then appears in your device list with a Revoke.

- **Add user** — username, password, confirm, then **+ Add**. Appears **only when you're using the browser on
  the server machine itself**; a LAN session gets a short note where the form would be, and a
  request made by hand comes back `localhost-only` (403). A new account is a permanent key to
  the whole library and can spend your PixAI credits, so creating one is an
  owner-at-the-keyboard action rather than something any open tab can do. Duplicate usernames
  are refused outright rather than quietly resetting an existing account's password.
- **remove** — takes effect immediately: that account is signed out on every device at once.
  Removing **your own** account works from anywhere *unless it's the only account left* (see the
  next bullet); the window draws **remove** only beside the *other* accounts, and removing
  **someone else's** is restricted to the server machine, for the same reason **Add user** is. (Signing yourself out of your own account can
  only cost you; evicting another account is the other half of the same mint-yourself-a-login
  problem.)
- The **last remaining account can't be removed** from here — from *any* address, loopback
  included, because that would leave the gallery with nobody able to sign in. To deliberately
  take the count to zero and re-open the first-run bootstrap, use `--remove-web-user` on the
  server machine; that's the escape hatch, and it's CLI-only on purpose.
- **Change your password** — change your own from anywhere, including a tablet on the LAN. You have
  to enter your current password to prove it's you. Changing it signs out every other device
  on your account and keeps the one you're using — the way to sign out everywhere if a device
  is lost (**Log Out** signs out only the device you press it on).
- **sign out all devices** — beside your own name (**(you)**). Signs your account out on every
  device at once, the one you're using included and remembered devices and a paired TV too,
  without changing your password; you land on the sign-in page. Works from anywhere. On the
  server machine it is also offered beside each other account, and signs only that account out.
- **Remembered devices** — under each account, every browser signed in with **Remember this
  device** and every paired TV: its name (such as *iPhone · Safari*), when it signed in, when it
  was last seen and when it runs out (90 days after it signed in). **Revoke** signs it out at
  once; the device you are using shows *this device* instead (use Log Out there). Your own
  account's from anywhere, another account's only on the server machine. Changing your password
  keeps the remembered device you changed it on and ends the others; removing an account ends
  all of its.
- **reset password…** — appears next to each *other* account, and only when you're using the
  browser **on the server machine itself**. It sets a new password without needing the old
  one, which is what makes it a recovery path rather than a convenience.

Reading the roster is not restricted — every signed-in session sees who exists. It's changing
the roster that needs the server machine.

There's no separate admin tier: every account has equal access to the gallery itself (browse,
generate, edit, Fix, curate, The Loom, the safe maintenance jobs), and no account holds a power
another one lacks. The line that actually exists is *where you're sitting*, not who you are —
adding an account, removing someone else's, resetting their password, the destructive jobs above,
emptying the Trash, deleting from your PixAI account, and writing the API key or library folder
all need the machine hosting the gallery, and they refuse the owner's own account just as firmly
when it's signed in from a tablet.

The two operations that *do* turn on a username — changing your own password, removing your own
account — aren't a privilege either: what varies is whose account is being changed, not what your
login is allowed to do. `dev/tests/test_route_tiers.py` is what keeps this page honest; it enumerates
every route the app actually registers and fails the build if one doesn't declare and enforce its
tier against a live LAN request.

**Why the reset button is local-only.** Being at the server machine is the proof of identity
here — it's doing the job an emailed reset link does for a hosted app. That's also why there's
no *"forgot password?"* link on the login page and no email anywhere in Moonglade: without an
out-of-band channel, a logged-out reset would let anything on your network reset your account.
So recovery is three cases:

- **You know your password** → change it from anywhere, here in **Accounts → Change your password**.
- **You forgot it** → someone at the server machine resets it, **Accounts → reset password…**.
- **It's the only account and you forgot it** → `--add-web-user` on the server machine, whose
  add-or-update behaviour still doubles as a reset. See [Setup](Setup).

## Where jobs are recorded

If the app is closed or the machine restarts while a job is running, that job is marked
**Interrupted** the next time the server starts, rather than sitting at "running" forever.
Nothing is corrupted when that happens — just start it again. (A top-up will pick up where the
interrupted one left off.)

Every panel job also writes to the shared activity log, so the paper trail survives a page
reload: open the **Activity** control in the header (it sits at the right end of the row by default, and the panel has a switch to move it to the left end; it is also in The Loom) to see
what you set going — your generations, imports, deletes, claims, an update, a Health fix run
and a Sync (or other job that pulls art in) you pressed — in one newest-first list. Jobs that
run by themselves (everything in **Runs itself**) and the Panel's maintenance jobs (Duplicate
audit, Catalog stats, the Similar index, hashes, Organize …) are not listed there; they are in
the **Ledger**. A maintenance job you pressed still says how it ended in the corner. Activity
keeps the 50 most recent, ages finished entries out after a day, and lets you dismiss a
finished or failed row.

Open a **failed** generation's row and its whole **Prompt** is there with a **Copy** button, read
back from PixAI — even though the run left no picture in your library. It is offered for as long
as the row is listed.

A generation's row says which phase it is in rather than just spinning. **Queued** means
PixAI has accepted the job and no worker has picked it up yet — nothing is rendering — and
the icon holds still to say so; it starts spinning once a worker takes it. While queued, the
row also shows the queue wait PixAI itself predicted for that model, and clicking the row
gives you the full version (`Est. wait — 27s (PixAI, when queued)`) right under a live
**Time Spent**, so a job that is genuinely stuck is obvious: a 27-second estimate beside six
minutes elapsed is your answer. That estimate is a prediction of the *wait*, taken once when
the job went into the queue — it is not a countdown, and there is no percentage or progress
bar, because PixAI does not report progress on a running task at all. A job that stays
unstarted long enough is marked **stale** with an explanation; PixAI cancels and refunds
tasks it never starts at about 60 minutes. The Generate dock's own runs strip shows the same
figure on a queued tile, in the same words — see
[Generating](Generating).

**That live Time Spent stops when the job does.** It only ever ticks while the job is
actually running, and it's re-checked on every poll rather than decided once when you opened
the popover — so leaving the popover open across a finish now leaves the real final duration
on screen. It used to keep counting: a second after the true figure rendered, the clock
overwrote it with an ever-growing "X so far" for a job that was already done. On a panel
whose whole purpose is telling a slow generation from a stuck one, an elapsed time that
never stops is worse than no elapsed time. (If a **stale** job is later heartbeated back to
running, the clock simply starts again — that status isn't final server-side.)

## This build

The last card shows the build you're running and the path to your library folder — when
you're signed in locally. A LAN session sees `(local to the server)` instead; the install
path never crosses the network boundary.
