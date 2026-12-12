<div align="center">

# 🌙 Moonglade Athenaeum

### *A library against the Void.*

**Back up · browse · generate · curate** — a complete local companion for **your own** [PixAI.art](https://pixai.art) work.

![Version](https://img.shields.io/github/v/release/Nelnamara/moonglade-athenaeum?color=8839ef) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Platform](https://img.shields.io/badge/platform-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-lightgrey) [![Tests](https://github.com/Nelnamara/moonglade-athenaeum/actions/workflows/tests.yml/badge.svg)](https://github.com/Nelnamara/moonglade-athenaeum/actions/workflows/tests.yml)

*The local web gallery — your entire PixAI history, full-resolution, searchable.*

</div>

---

PixAI's site only shows a handful of images at a time and nothing older is easy to reach. Moonglade Athenaeum talks to the same API your browser uses to pull your **entire** generation history at full resolution, keeps it in a searchable SQLite catalog (prompts, seeds, models, LoRAs, dates), serves a local web gallery, **creates** new images, and helps you prune both your local archive and your cloud account — so nothing is ever lost to the Void.

📖 **[Full documentation lives in the Wiki →](../../wiki)**

---

## Start here

**You need a PixAI membership.** The API key this app runs on comes with a membership; a free PixAI account cannot get one, and without a key nothing here works.

1. **Download** the zip from the [latest Release](https://github.com/Nelnamara/moonglade-athenaeum/releases/latest) and unzip it somewhere you will keep it.
2. **Double-click `Install Moonglade.cmd`.** It sets up Python and everything else for you. If Windows asks "Do you want to run this file?", choose Run.
3. **Paste your API key** when Moonglade asks for it.
4. **Open the gallery.** The installer opens it for you; after that, double-click `Moonglade Launcher.pyw`.

Stuck? Read the [Setup page](https://github.com/Nelnamara/moonglade-athenaeum/wiki/Setup) before asking; most questions are answered there.

---

## ⚡ Quickstart — one key, that's it

**On Windows, first time?** Double-click **`Install Moonglade.cmd`** in the app's folder, once. It installs Python for your account if the PC has no Python 3.10 or newer (no administrator needed), installs the packages Moonglade needs, then opens Moonglade in your browser. If you downloaded the folder, Windows may ask "Do you want to run this file?"; choose Run. After that, double-click **`Moonglade Launcher.pyw`** whenever you want Moonglade.

**On a Mac?** Install Python 3.10 or newer ([python.org](https://www.python.org/downloads/macos/) or `brew install python`), then double-click **`Moonglade.command`** in the app's folder, now and whenever you want Moonglade. It sets everything up the first time. macOS asks for your permission once for a downloaded copy: [On a Mac](https://github.com/Nelnamara/moonglade-athenaeum/wiki/Setup#on-a-mac).

Everyone else follows the steps below.

```bash
python -m pip install -r requirements.txt
```

1. Generate an API key at **[platform.pixai.art](https://platform.pixai.art)** (lifetime up to ~2 years).
2. Copy `config.example.json` to `config.json` and paste your key:
   ```json
   { "PIXAI_API_KEY": "your-key-here" }
   ```
3. Go:
   ```bash
   python -m moonglade.gallery              # launch the web gallery (browse · generate · curate)
   python -m moonglade --count              # …or headless: how many images you have
   python -m moonglade                      # back up everything
   ```
   Or double-click **`Moonglade Launcher.pyw`** in the app's folder: it starts the gallery with
   no console window and opens it in your browser. If a package Moonglade needs isn't
   installed yet, the launcher names it and offers to install it first, so the install line
   above is only a head start.
4. First time opening the web gallery: sign in from the machine running the server — the
   login page doubles as an account-creation form the very first time, before any account
   exists (see the [FAQ](../../wiki/FAQ)).

That's the whole setup. Your `USER_ID` is auto-resolved from the key, and everything else has working defaults. No DevTools, no token to recapture. *([Why so simple? →](../../wiki/How-It-Works))* What you set in the Control Panel is kept in `local\settings.json` beside the app, and everything you make and earn stays inside your library folder *([Where things live →](../../wiki/Where-Things-Live))*.

---

## 🔴 Please read before you run

> [!IMPORTANT]
> **This is a personal-use tool for your *own* PixAI account.** It is built to *preserve and organize what you made* — not to game the platform. It defaults to **cheaper generation priority**, has **no credit-buying or farming automation**, and every destructive action touches **only your own account**. Please keep it that way.

> [!WARNING]
> **"Delete from PixAI" is irreversible.** From the Actions dropdown it deletes the whole task from your cloud account *and* locally. On a single image it asks PixAI what it still has of that generation and tells you before you commit which of two things the click does: remove just that picture, or — when it is the last one PixAI still has of that generation — remove the whole generation record. Both are gated behind a confirm dialog and typing `DELETE`, and there is no undo on PixAI's side.

> [!NOTE]
> **Your credentials never leave your machine.** `config.json`, `token.txt`, and your backup are git-ignored and local-only. Nothing phones home.

> [!NOTE]
> **Unofficial.** Not affiliated with or endorsed by PixAI. It uses your own API key plus PixAI's private frontend queries, so a major PixAI frontend change *can* break a feature — you'll get a clear error. PixAI's terms grant you copyright of your own generations; this tool is rate-paced to be polite to their servers.

---

## ✨ What it can do

| | |
|---|---|
| **Back up everything** | Full-resolution downloads past the gallery limit · fast parallel workers · instant incremental `--update` · deduplicated SQLite catalog holding the **whole generation record** (prompt, seed, model, LoRAs, render time, quality mode, moderation, lineage — captured as each piece is made) · image-to-video backup · published-artwork sync |
| **Browse & search** | Local web gallery: wildcard prompt search, model/LoRA/tag/rating filters, date pickers, lightbox, ZIP export, saved views, privacy blur · four layouts (masonry · grid · hero · timeline) · **◈ Similar** finds lookalikes by *eye* and fills the library's own space, handing it back untouched when you dismiss it · **session stacks** fold a night of re-rolls into one card that opens as a window over the gallery · the library stands still while you read it — a generation finishing announces itself in the corner instead of moving your page · mobile/PWA, contests included: read one, enter it and track your entries from the phone |
| **Generate** | Full creation suite in the **web gallery** (dockable drawer: image · edit/enhance/fix · video with gallery-picked references), plus a matching CLI — model + LoRA pickers, live cost preview, and **free generation cards auto-apply** so covered gens cost 0 credits (video cards are tickets, one per 5 s of clip — the preview shows "uses N of H", and if you're short it says the clip is charged in full); results drop straight into your catalog, and the dock's **History** is a seven-day timeline of everything you've made — from the catalog, not just this session — with what each run actually cost, one click from reusing its recipe. **The Loom** is a full video storyboard tool built on top of it, for multi-shot sequences with continuity · **the Darkroom** gives the art filters a room of their own — source and filtered side by side at a size you can judge, free and entirely browser-side, no network request at all |
| **Curate** | **Collections** (group images/videos without moving files) · **Select mode** with drag-paint multi-select · star ratings · inline prompt edit · bulk find/replace · the **Folio of Honors** tracks achievements as your archive grows |
| **Stay in sync** | Instant incremental updates · live **event watch** (`--watch --watch-backup` auto-collects finishing gens) · optional **Mirror to PixAI** files what you make in Moonglade into your pixai.art library too (rides your own browser session; off by default) · bulk delete locally or cloud-side · `--reconcile-deleted` for cloud-deleted orphans · Collection Health dashboard |
| **Run & control** | Web **Control Panel**: one-click maintenance jobs with a real progress bar and a Stop button, scheduled auto-backups, and **server Stop/Restart from the browser** · double-click `Moonglade Launcher` · **one-click updates**: it notices a new release on its own and says so wherever you are, and never installs one by itself — the pull, the restart and the *"Updated to vX.Y.Z"* note afterwards all follow your press · **make it yours**: the **Identity** strip pairs the header mark with the skin from your first day — a small set ships with the app and it takes your own art too; pick a mark + its animation, choose the **Type** the app is set in from curated pairs off your own machine, then set the Desktop launcher icon to match. The app's small marks are a drawn icon set that takes your skin's colour rather than a borrowed keyboard character |

---

## 📚 Documentation

Everything deep lives in the **[Wiki](../../wiki)**:

[Setup & Configuration](../../wiki/Setup) · [Backing Up](../../wiki/Backing-Up) · [The Gallery](../../wiki/Gallery) · [Generating Images](../../wiki/Generating) · [The Loom](../../wiki/The-Loom) · [Collections & Curation](../../wiki/Collections) · [Deleting & Cloud Sync](../../wiki/Deleting) · [Collection Health](../../wiki/Health) · [Control Panel](../../wiki/Control-Panel) · [Folio of Honors](../../wiki/Folio-of-Honors) · [Troubleshooting](../../wiki/Troubleshooting) · [Trust & Safety](../../wiki/Trust-and-Safety) · [FAQ](../../wiki/FAQ) · [How It Works](../../wiki/How-It-Works)

In-repo: [`CONTRIBUTING.md`](CONTRIBUTING.md) (how to contribute) — the deep material lives on the [Wiki](../../wiki) above, [How It Works](../../wiki/How-It-Works) included.

---

## Requirements

`requirements.txt` lists what Moonglade needs: `requests` (all network work), `pillow` (thumbnails/convert), `flask` (the gallery), `truststore` (HTTPS behind AV/proxies), `websockets` (`--watch` and the gallery's live-mirror), `numpy` (similar-image search) and `zeroconf` (LAN discovery; the app runs without it). **Moonglade Launcher** checks that file at every start and offers to install whatever is missing. `ffmpeg` on PATH is not a Python package: it is required for the Loom's export and frame handoff, and optional for video posters.

```bash
python -m pip install -r requirements.txt
```

---

<div align="center">
<sub>Unofficial · personal-use · <a href="LICENSE">MIT licensed</a>. Made for Nelnamara's archive, shared in case it helps yours.</sub>
</div>
