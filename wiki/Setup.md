# Setup

## Start here

**You need a PixAI membership.** The API key this app runs on comes with a membership; a free PixAI account cannot get one, and without a key nothing here works.

1. **Download** the zip from the [latest Release](https://github.com/Nelnamara/moonglade-athenaeum/releases/latest) and unzip it somewhere you will keep it.
2. **On Windows, double-click `Install Moonglade.cmd`.** It sets up Python and everything else for you. If Windows asks "Do you want to run this file?", choose Run. **On a Mac, double-click `Moonglade.command`**; the first time, macOS needs your permission ([On a Mac](#on-a-mac)).
3. **Paste your API key** when Moonglade asks for it.
4. **Open the gallery.** It opens by itself; after that, double-click `Moonglade Launcher.pyw` on Windows or `Moonglade.command` on a Mac.

Stuck? Read the rest of this page before asking; most questions are answered there.

## 1. Install

**On Windows, first time?** Double-click **Install Moonglade** (`Install Moonglade.cmd`) in the app's folder, once. It looks for Python 3.10 or newer and, if the PC has none, installs Python 3.13 for your account only (it uses winget and needs no administrator; if winget is missing it opens python.org and tells you what to tick). Then it installs the packages and opens Moonglade in your browser. For a downloaded folder Windows may ask "Do you want to run this file?"; choose Run. After that, double-click **Moonglade Launcher** whenever you want Moonglade, and skip the rest of this section. `Install Moonglade.cmd --check` only reports what it found and what it would do, and installs nothing. The setup file does not run from a network share (`\\server\share`); copy the folder to the PC first.

### On a Mac

1. **Get Python 3.10 or newer**, if you don't have it: the macOS installer from [python.org](https://www.python.org/downloads/macos/), or `brew install python`. The Python that comes with Apple's developer tools is too old, and Moonglade never uses it.
2. **Double-click `Moonglade.command`** in Moonglade's folder. If you downloaded the zip, macOS refuses the first time, because the file isn't from the App Store or a registered developer. Click **Done**, open **System Settings > Privacy & Security**, scroll down to the line about `Moonglade.command` and click **Open Anyway**. You only do this once.
3. A Terminal window shows what it is doing. The first time, it makes Moonglade its own Python environment (a hidden `.venv` folder inside Moonglade's folder, so nothing is added to your Mac's Python) and installs the packages. Then Moonglade opens in your browser at [localhost:5057](http://localhost:5057), and you can close the window.

After that, double-click `Moonglade.command` whenever you want Moonglade. To stop it, use **Stop** in the Control Panel; closing the Terminal window doesn't. To start it when you log in, add `Moonglade.command` under **System Settings > General > Login Items**.

- **The port is 5057 on a Mac**, not 5000: macOS's own AirPlay Receiver uses 5000. Where this guide says `localhost:5000`, use 5057.
- **Commands.** Where this guide says `python`, type `.venv/bin/python` from Moonglade's folder: `.venv/bin/python -m moonglade --count`.
- **Video posters and the Loom's export** need ffmpeg: `brew install ffmpeg`.
- **Other devices on your network.** When you turn on LAN discovery, macOS asks whether Python may accept incoming connections. Choose **Allow**.
- **Moving from a PC?** Copy `config.json` and your library folder, not the PC's `local` folder: its settings name Windows folders. Then set the library folder in the Control Panel.

### On anything else, or by hand

Everyone else, on any system: Python 3.10 or newer (`python --version`), then:

```bash
python -m pip install -r requirements.txt
```

If that ends in `externally-managed-environment` (Homebrew's Python and most Linux systems), give
Moonglade its own environment; the launcher finds it by itself:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Or skip that line: double-click **Moonglade Launcher** (`Moonglade Launcher.pyw`) and, if a
package Moonglade needs isn't installed yet, it names it and asks before installing it. Either
way the packages must land in the Python that *runs* Moonglade, which is the one that opens the
launcher. A bare `pip` on Windows often belongs to a different Python, which is how a first
start used to stop with "Flask is required"; the launcher installs with the Python that runs
it, and `python -m pip` installs for the `python` you typed.

| Package | Needed for |
|---|---|
| `requests` | all network operations (required) |
| `pillow` | thumbnails, conversion, metadata embedding |
| `flask` | the local web gallery (`moonglade/gallery.py`) |
| `websockets` | `--watch` / `--watch-backup`, and the web gallery's auto-starting live-mirror thread |
| `truststore` | fixes HTTPS cert errors behind corporate proxies / AV (`requirements.txt` installs it on Python 3.10+) |
| `numpy` | the "more like this" picture search (`moonglade/similar.py`) |
| `zeroconf` | the Bonjour name on your network, so devices can find Moonglade (the app runs without it, just not announced) |
| `cryptography` | the gallery's HTTPS certificate for your other devices ([Using HTTPS](Gallery#using-https)); without it they reach Moonglade over plain `http://` |
| `ffmpeg` (on PATH) | optional — posters for backed-up/imported videos; required for The Loom's video export, last-frame splice, re-anchor and music bed, and it cuts the frames the Loom's continuity ribbon shows |
| `pytest`, `pytest-mock`, `pytest-cov`, `pytest-xdist` | dev only — running the test suite (`requirements-dev.txt`, which includes `requirements.txt`) |

## 2. Configure — one value

**In the browser (recommended):** once you've signed in (below), a fresh install with no
key yet walks you through pasting one and running the first sync right there. If the art
pack (the app's own artwork, the file `moonglade.mgpack` in the `local` folder beside the program) hasn't arrived yet
it is fetched first — a one-time download with a progress bar (**↻ Try again** if it is
interrupted, or **Continue without the default artwork** to let it finish later). An install
that still has the pack under its old name, `moonglade.dat`, or beside the program where 3.19
kept it, renames it and moves it into `local` by itself when the app starts, so a current pack is
never downloaded twice. Then a short intro, a spot to paste the key (validated for
real before it's saved), a live sync progress screen, and a **Welcome home.** screen with what
your library holds. Nothing to edit by hand. Skip to [3. First run](#3-first-run) if you're
doing it this way.

**By hand (headless / scripting):** copy `config.example.json` to `config.json`
(git-ignored) and set **one** value:

```json
{ "PIXAI_API_KEY": "your-api-key" }
```

`config.json` is only for what you type yourself: the key, the logins, `READ_ONLY` and the
overrides. What you set in the Control Panel (the library folder, the port, LAN discovery, the
Mirror switch, branding) the app keeps in `local\settings.json` beside the program. See
[Where Things Live](Where-Things-Live).

Generate a key at [platform.pixai.art](https://platform.pixai.art) (requires
membership; lifetime up to ~2 years). It's the Bearer credential for **every** call, and:

- **`USER_ID` is auto-resolved** from the key (via the `me` query) — no DevTools.
- **There are no "hashes" to capture any more** — nothing the app sends depends on one. A
  `DELETE_TASK_HASH` or `REFRESH_TOKEN_HASH` left in an old `config.json` is simply not read.
  More detail: [How It Works](How-It-Works).

> **No API key?** A legacy browser-token path still exists (leave `PIXAI_API_KEY`
> blank, add `U3T`, supply a short-lived token via `token.txt` / `PIXAI_TOKEN` /
> `--token`, set `USER_ID`). It expires every few hours — the API key avoids all of
> this.

## 3. First run

Run every command in this guide from the app's folder (the one holding `config.json`):
`python -m moonglade` finds the app from there. From any other folder, name the code folder
instead: `python "C:\path\to\app\moonglade" --sync`. Before 3.20 the commands named the
files (`python moonglade_backup.py ...`); those files are gone. Going back to an earlier version
after 3.20 isn't supported, because it won't find your records or settings.

Web gallery (browse, generate, The Loom) — at [localhost:5000](http://localhost:5000), or [localhost:5057](http://localhost:5057) on a Mac:
```bash
python -m moonglade.gallery
```

**Create your login (v2.0.0+).** The gallery requires an account on every path, including on
the machine running it, so the first thing you'll see is the login page. On a fresh install
it offers to **create the first account** right there — no terminal step. That form appears
only for a request from the server's own machine while zero accounts exist, so nobody on
your network can claim the first account before you do. From then on, sign in with it from
any device.

**Adding more accounts.** The login page offers to *create* an account only during that
first-run bootstrap; once one account exists it goes back to sign-in only, so nobody on your
network can register themselves — deliberate, since it's your library and your PixAI account
behind it. To add a person or a second device after that, open **Panel → Accounts → Manage…** *on the
machine running the gallery* and add them under **Add user**. **Adding an account is localhost-only.** The
**Add user** form isn't even drawn for a browser that reached the Panel across the network,
and a request made by hand comes back `localhost-only` (403). The reason is real rather than
bureaucratic: a new account is a permanent key to your whole library and can spend your PixAI
credits, so minting one sits in the same tier as removing somebody else's account or resetting
their password — an owner-at-the-keyboard action.

That's not an admin role; there isn't one. Every account carries equal trust: once signed in, any
of them can browse, **generate, edit and run Fix**, curate, use The Loom, move things to the
Trash and pull them back out again, and run the safe maintenance jobs — and none of them can do
anything the others can't. What differs is *where you're sitting*, not who you are — sign
in as yourself from a tablet and minting an account is refused exactly as it would be for a
guest. Sit down at the server machine and the restriction lifts, whichever account you used.

The only account operations that turn on a username at all are the two you aim at *yourself*:
you may change your own password from anywhere (typing the current one), and remove your own
account from anywhere — unless it's the last one, which is refused everywhere. That isn't a
privilege tier either; it's the difference between acting on yourself and acting on someone else.

**Resetting a password.** Usually you don't need the command line for this: the Control
Panel's **Accounts** tile (**Manage…**) can change your own password from anywhere
(**Change your password**), and can reset any other
account (**reset password…**) when you're browsing from the server machine itself — see
[Control Panel](Control-Panel). The CLI below is the fallback for the one case the browser
can't cover: you're locked out of the *only* account, so you can't sign in to reach the
Panel at all.

**Locked out, or resetting a forgotten password.** On the server machine,
`python -m moonglade --add-web-user` prompts for a username (typed normally) and a
password (hidden — never echoed) and writes the hash straight to `config.json`. It *adds or updates*, so it doubles
as a password reset for an existing name. Companions: `--list-web-users` shows who exists,
`--remove-web-user <name>` deletes one — including the *last* one, which is the point: the count
drops to zero and the first-run bootstrap re-opens on the server machine, a deliberate escape
hatch rather than a bug. The Panel's **Remove** button deliberately won't do that from any
address, loopback included, so emptying the roster on purpose stays a CLI act you have to mean.

Prefer a double-click, no-console launcher? Use **`Moonglade Launcher.pyw`** — it starts the web
gallery (and supervises it) without a terminal window.

Headless:
```bash
python -m moonglade --probe          # connection sanity check
python -m moonglade --count          # how many images you have
python -m moonglade --max 40         # small test download
python -m moonglade                  # download everything
```

Everything lands in `pixai_backup/` (git-ignored). Next: **[Backing Up](Backing-Up)**.

**Finding your way around.** The first time you open the gallery, the Generate dock, The Loom,
the Folio and the Control Panel, a small welcome card offers a short tour (or **Got it** to skip
it), and a round **?** — or the **?** key — opens this wiki inside the app. See
[Help inside the app](Home#help-inside-the-app).
