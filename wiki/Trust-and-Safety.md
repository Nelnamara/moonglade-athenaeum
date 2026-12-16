# Trust & safety — what this tool can and can't do to your account

One page, plain language, for anyone deciding whether to hand this tool their PixAI API key.

## What it can do

- **Spend credits** — generating an image, video, edit, or reference-video, running a
  hand/face fix, or training a LoRA. Every one of these is gated: on the CLI you must pass
  `--confirm`; in the web app, the button click you press *is* the confirmation (there's no
  extra network step hiding behind it). Nothing spends silently in the background. Where more
  is at stake, the app asks first: a batch of two or more pictures, a **Random** run or a
  **Matrix** run shows **one confirm** with the count and the total credits, and sends nothing
  until you press its button; **Start training** first gets PixAI's price for exactly
  that run and asks once, with a tick for a paid one, and Advanced training's **Describe
  automatically** shows PixAI's own price on a confirm card and sends only from that card's button; and **The Loom
  never renders on its own** — every render is your own click on **Render**, **Re-render**, the
  drawer's **Generate video** or **Generate all**, and a paid one is priced and asked about
  before it goes. (The **art filters** in the Darkroom
  (Edit → Enhance → Open the Darkroom) are not in this list: they are gradient composites
  applied in your own browser, and they make no network request and cost nothing.)

  **A free card is used when it covers the whole job, and the price you see is the price you
  pay.** Image and edit cards cover one generation each; a video card is a book of tickets and a
  clip costs one per 5 seconds (5s = 1, 10s = 2, 15s = 3). When you hold enough, the clip is free
  and the send button reads "Free · uses N cards". When you don't, **no card is used and the clip
  costs the full credit price** — nothing is partly applied — and the button says exactly that. A
  button that spends stays dim until the price is known, and stays dim if the price check fails
  ("Couldn't check the price"), so nothing is sent at a price you were not shown. It is
  not refused: matching the website, Generate still spends if you click, and The Loom's batch
  confirm counts tickets against your pool and names which shots will spend before you confirm.
  The guarantee is honesty, not refusal: a paid clip is never shown as free. The other way round
  is refused: if the card a free price was shown for has been used elsewhere or has expired by
  the time you send, nothing is sent and the app says the card is gone, so a send shown as free
  is never charged. A card is all or nothing: if PixAI answers that a job needs credits beyond
  what the card covers, the app adds none and does not send it again. The words "the free card
  doesn't cover this" show when PixAI answers that a job needs credits beyond the card: an
  image generation, an edit, a video or a reference video (the Generate dock, a `{a|b}` prompt,
  Upscale, the Video tab, video templates and The Loom's renders included) all go out on PixAI's
  own REST routes, where the app can read the answer's code. Enhance, AI scenes and Fix never
  use a free card. **A video is sent once, never retried, and a refusal never spends.** A length
  that does not fit the engine is shortened in the web app before it is priced, with a line on
  the receipt (the command line refuses it instead), and a private send on an engine PixAI
  offers no private mode for is refused before anything is sent. The Loom never uploads a
  refused frame again and sends a second time.
  **When the answer is lost, the send is treated as one that "may have started"**, not as a proven refusal,
  because that answer does not prove nothing was made. The app says "PixAI may have started
  this. It was not sent again; check the Activity tray (or pixai.art) before sending it
  again", and for the next 60 seconds the same request is refused before anything goes out
  ("The last one may still be starting, so this was not sent"). Look in Activity before you
  send it again. A training run's confirm prices it
  again and asks before it charges. The price and the send check your cards under the same
  sign-in. Details and the
  exact preview wording are in [Generating → Free cards and videos](Generating#free-cards-and-videos).
- **Delete from your PixAI account** — irreversible on PixAI's side. Gated behind typing
  `DELETE` in the gallery's confirm dialog, and it works only from the machine running the
  server. That dialog is the only way to do it: the old `--delete-task` command is gone, so
  nothing on the command line can delete from your account. A **single-image** delete asks PixAI what it still has of that generation
  first and tells you which of two things the click will do — remove just this picture, or,
  when it is the last one that generation still has on PixAI, remove the whole generation
  record. It never sends a delete on a generation it could not read in full: if PixAI's
  answer comes back only in part, the delete is refused and nothing is removed. Whenever a delete
  removes a whole generation record, the dialog also says if that generation is published on
  PixAI: its own description of that delete says the published artwork goes with it.
- **Claim your own daily rewards** (credits/stamina) — a routine entitlement, not something
  that costs you anything, but it's still a real account change, so it's covered by the same
  guarantees below. The same goes for a **gift** PixAI sends you in a message, claimed from the
  gift box: it shows what it holds, the account and its expiry first, and **Claim** is one
  attempt that the app then reads back.
- **Reply to a comment on your own published work, and delete your own reply.** These are your
  words, in public, under your PixAI name — so the app never writes one for you. You type it;
  **Send** asks once, quoting the full text and naming the account, the person and the work;
  only **Post publicly** sends it, once, never re-sent; and the app reads the thread back before
  it says *Posted*. If PixAI's answer is unclear and the reply isn't found, you are told to check
  on PixAI, and Send stays off until you change the text. PixAI has no edit, so **Delete my
  reply** is offered under a reply you just posted, behind the same kind of question. Other
  people's comments are read live and kept in memory for five minutes — never saved to your
  library, a file or a log.
- **Mark your PixAI notifications read** when you open one in the Inbox (one write for what
  that row gathers) or press **Mark all read**. Opening the inbox, scrolling it and new arrivals
  never mark anything, and opening the gift box writes nothing at all.
- **Read** your generation history, account/credit balance, and free-card status (including
  how many video tickets each card holds — `--cards`).

## What it will never do

- **Like, bookmark, follow, react or report** on anyone's behalf, and never **check in to,
  claim from or play** one of PixAI's events: the gift box only shows them and opens PixAI.
- **Move money.** There is no payment or subscription code path in this tool at all — not
  behind a flag, not commented out, not planned. `--account` only ever *reads* your
  credits/membership status.
- **Touch anyone's account but yours.** Every request rides your own API key — or, if you
  turn on **Mirror to PixAI** (Control Panel ▸ Maintenance), your own PixAI website
  sign-in. You hand it over yourself, by clicking the **Connect from PixAI** bookmark on a
  pixai.art tab you are signed in on: the sign-in goes from that tab to your own Moonglade
  (the address the bookmark was made from) and nowhere else, and Moonglade keeps it only if
  it belongs to the same PixAI account as your API key. It is stored on the server machine;
  the tile shows how many days it has left, never the credential itself. If you click the
  bookmark on another device on your home network, the sign-in travels from that device to
  the server **encrypted, always**: from another device Moonglade takes it only over its
  `https://` address and refuses it over plain `http://` (see
  [The Gallery → Using HTTPS](Gallery#using-https)). It is never accepted from outside your
  home network. **Disconnect** on the tile (from any device on your home network) makes Moonglade forget it and stop renewing it;
  pixai.art's own sessions page is where the sign-in itself is ended.
  And it's a hard switch, not a preference: when
  mirroring is on and the session isn't usable, the submit **refuses and spends nothing** —
  it never quietly falls back to your API key and files the piece somewhere you didn't
  ask. `python -m moonglade --mirror-check` verifies the session without spending.
- **Charge you twice for one generation.** A submit is sent **once**, never re-sent. That
  sounds obvious, but it isn't free: the tool retries ordinary *reads* when the network
  hiccups, and until **2026-07-26** a submit was treated the same way. The danger is that a
  lost reply looks exactly like a lost request — if PixAI creates and charges for your
  generation and the answer never makes it back (a timeout, a dropped connection, a proxy
  erroring after the fact), a retry would quietly buy a second one. Now it can't: submits,
  edits, videos, uploads and cloud deletes all go out through a path that has no retry to
  give. If the network eats one, you get an error and decide for yourself whether to try
  again. The same holds for the bigger sends: a Matrix stops at the first picture PixAI
  refuses and sends no more, a cell whose answer never came back is reported as *may have
  started* and is never re-sent, a training run that may have started can't be started again
  for a while, and a Loom render that the page lost touch with stays held until you check
  Activity yourself.
- **Answer a web page that borrowed your PC's address.** A page on another site can point a
  name of its own at your PC (DNS rebinding) and try to talk to Moonglade from inside your
  browser — on a fresh install with no account yet, that could have reached the first-account
  form. Moonglade answers only to its own names and addresses and refuses every other name
  before anything runs ([The Gallery](Gallery#which-names-it-answers-to)).
- **Be reached by anyone who hasn't signed in.** As of **v2.0.0** the gallery is default-deny:
  every route except the login page itself requires an account, and that applies on the
  machine running the server exactly as it does over the network. Nothing is browsable
  anonymously — the only things served without an account are the login page itself, its own
  sign-out endpoint (a harmless no-op if nobody's signed in — needed so a stale cookie can
  still be cleared locally), and the static pieces the login page needs to render: your
  branding art and the web-app manifest, none of which carries any library content. Sessions
  are signed cookies over scrypt-hashed passwords,
  rate-limited per address. Every other device on your network reaches Moonglade over
  `https://`, so your password and that cookie cross the network encrypted, and the cookie is
  marked so a browser never sends it over plain `http://`; only the server machine's own
  `http://localhost`, which never leaves it, stays plain
  ([The Gallery → Using HTTPS](Gallery#using-https)). A device's browser warns about the
  certificate until you install this PC's certificate on it once; check its fingerprint against
  the one the Control Panel's **LAN discovery** card shows before you install it or go on. That
  certificate can only vouch for this PC's own names and home-network addresses, never for a
  website. It covers this PC under any home-network address and any `.local` name, so a new
  address from your router does not break it. Its private key stays on this PC, readable only by
  your Windows account, so keep this PC free of malware: a copied key could pose as other
  devices on your home network to the phones and Macs that installed the certificate. A sign-in lasts at most 30
  days, however often it is used. **Log Out** signs out the device you pressed it on and
  nothing else — your other devices stay signed in — and it ends that session on the server
  too, so a copy of its cookie stops working with it. If a device is lost, or you think a
  session was captured, press **sign out all devices** beside your name in **Control Panel →
  Accounts → Manage…**, or **change your password** there: either signs out every other
  device on your account at once, remembered ones and a paired TV included. A device that was
  signed out lands on the sign-in page with one line saying so, never why or by whom.

  **Remember this device**, under **Sign in**, keeps that one browser signed in for 90 days
  instead of 30. It is off every time the page opens. A remembered device can do everything any
  signed-in device can, spending included, so **never tick it on a shared or borrowed
  device**. Each remembered device is listed under its account in **Control Panel → Accounts →
  Manage…** with when it signed in, when it was last seen and when it runs out, and a
  **Revoke** that signs it out at once: the answer to a lost phone. You can revoke your own
  account's devices from anywhere; another account's only on the server machine. Log Out on a
  remembered device forgets it too.

  **A paired TV.** A TV app pairs with Moonglade by showing a six-character code that a
  signed-in device approves; the TV then belongs to that account. It can only look at the library and rate
  pictures: it cannot spend, delete, read your inbox or account, or reach anything on the
  server machine's own list. It pairs and talks to Moonglade only over `https://`. It is listed
  with your remembered devices, and **Revoke** ends it the same way. (Nothing that merely
  *links* to the sign-out address can sign anyone out — it only answers the button's own
  request.) **Log Out also clears anything your browser
  cached locally** — installing this as an app (see [FAQ](FAQ)) keeps a copy of images you've
  viewed so it can work offline, and signing out deletes that local copy too, so a shared or
  borrowed device doesn't keep showing them after you log out.
  Account creation is **closed after the first local bootstrap**: the login page mints the very
  first account (only from the server's own machine, only while none exist), then never offers
  signup again. New accounts come only from **Panel → Accounts → Manage…** *on the machine running the
  server* or the `--add-web-user` CLI there — never a public registration form, and never from
  across the network even with a valid session. A minted account is a lasting key to the whole
  library and to your PixAI spend, so it takes more than an open tab to create one. The lockout
  escape hatch is deliberately **CLI-only**: `--remove-web-user` on the server machine will take
  the count to zero and re-open that first-run bootstrap. The Panel's **Remove** button will
  not — it refuses to remove the *last remaining* account from every address, loopback included,
  because a browser is far too easy a place to strand yourself from with one click.

- **Touch the server machine, irreversibly delete anything, or hand out access to it, from
  another device — even signed in.** The boundary is drawn around **what you cannot take back**,
  not around what touches files: **permanent deletion, writes to `config.json`, the destructive
  maintenance jobs, and creating a login are localhost-only; everything else — including spending
  your credits — works from any signed-in device.**

  Note what that deliberately does *not* say. It is not "anything that moves files", because
  delete-to-Trash moves your file and is allowed from anywhere — it is reversible. It is not
  "anything that runs a maintenance job", because most of them are allowed too. The question the
  tier boundary asks is only ever *can this be undone*.

  So a signed-in phone or tablet really does do the work, and that is the point of the login —
  it exists so tablet generation is *possible*, not to keep you out. **Generating, editing and
  Fix all run over the LAN**, and so do rating, collections, The Loom, CSV export, claiming your
  daily rewards, stopping and restarting the server, the maintenance jobs that aren't marked
  destructive, and ordinary **delete-to-Trash and restore-from-Trash** — reversible by
  construction, which is exactly why they are not gated. ("Not destructive" is not the same as
  "read-only": rebuilding the Similar index, for instance, drops and re-embeds it, which costs
  time but loses nothing you can't regenerate.)

  What stays on the machine running the server, no matter who is signed in: the **destructive**
  Control Panel jobs (organize and undo-organize, dedup `--apply` and dedup-delete,
  restore-orphans, rebuild-thumbnails), plus cancelling a running job and editing the schedule;
  **emptying the Trash, or deleting from it forever** — the one Trash action with no way back;
  **deleting from your PixAI account**, per-image or in bulk; writing the **API key**, the
  **library folder**, or the launcher icon; **importing local files** (the **Import**
  drop-zone, host only / `--import-local`, which copies files onto the server machine); and **changing who
  has an account** — creating one, removing an account other than your own, or resetting another
  account's password.

  The first group acts on your files, rewrites your `config.json`, or destroys something with no
  undo; the last hands somebody a durable login to the library and your credits, or takes theirs
  away. Both are a different class of trust than spending credits, which a signed-in device is
  deliberately allowed to do — a generation you regret costs you credits, and every item above
  costs you something you cannot buy back.

  This is not an admin tier in disguise, and the distinction is worth stating exactly. **No
  account holds a power another one lacks.** The gate never asks *who* you are, only *where you
  are sitting*: your own account is refused from the LAN exactly like a guest's, and any account
  can do all of the above while sitting at the server machine.

  Two operations additionally ask *whose account you are acting on* — which is still not a
  privilege tier, just the difference between acting on yourself and acting on someone else.
  Changing **your own** password works from anywhere (you have to type the current one);
  resetting **someone else's** needs the server machine. Removing **your own** account works
  from anywhere **unless it is the only account left** — that is refused from every address,
  loopback included, and the CLI escape hatch above is the only way past it. Removing **someone
  else's** needs the server machine.

  None of this is kept honest by hand. `dev/tests/test_route_tiers.py` walks the app's own routing
  table — every route it has, not a list someone remembered to update — and fails the build if
  any of them lacks a declared tier or fails to enforce it against a live LAN request. If this
  page and the app ever disagree, that test is the tie-breaker, not this paragraph.

- **Send your credentials anywhere but PixAI's own API.** `config.json` (your API key) and
  the git-ignored `private/` notes never leave your machine and are never logged or uploaded.
  On the machine itself, the files that hold a secret — `config.json` (the API key, the
  sign-in key and the account passwords' hashes), `local\mirror_session.json` (the Mirror's
  PixAI sign-in) and `local\tls_key.pem` (the network certificate's key) — are readable by
  your own Windows account only (and the system), set every time Moonglade writes them and
  once at each start. Another Windows account on the same PC cannot read them. Keeping the
  app under your own user folder still matters: the program files themselves keep the
  folder's permissions.
- **Act on a request another web page sent.** Anything that changes something — a save, a
  delete, a spend, a stop — is refused unless it comes from one of Moonglade's own pages, at
  the address you opened. A page from another website cannot, and neither can a page served
  from another port on the same PC (another program's web page, a second Moonglade): the
  browser says where each request came from, and Moonglade checks it before anything else.
  Moonglade's own pages also refuse to be shown inside another page, and run only their own
  scripts.
- **Take files without limit.** One upload or import is capped, and a zip is unpacked only
  up to a size and a file count, counted as it is written; past either, it is refused with a
  sentence saying so and nothing in it is imported.
- **Update to anything but the release it announced.** The Control Panel's one-click
  **Update** moves the install to exactly the release it offered you (its tag), and only by
  a fast-forward from where it is; a checkout that has its own changes is refused and left
  as it was.

## The `READ_ONLY` flag

If you want a hard guarantee that nothing above can happen — for a first run, for testing,
for handing the tool to someone else — add this to your `config.json`:

```json
{ "READ_ONLY": true }
```

With it set, every path that can actually mutate your account — submitting a generation
(image, video, reference video, or an edit, including each picture of a Random or Matrix run
and each Loom render), submitting a hand/face fix, starting, describing, publishing or retrying
a LoRA training run, deleting a task or one picture of it, claiming a reward, publishing an artwork, publishing or
changing a recipe or a recipe set, saving a model or LoRA to PixAI or changing its sets (the
pickers' **⊕ Save** and **Keep this model**), uploading a frame from The Loom (splice and Re-anchor),
posting or deleting a reply to a comment, claiming a gift, marking a PixAI notification read, or
**entering a contest** — refuses itself with a clear error, **regardless of `--confirm`
or `--apply`**, whether you triggered it from the CLI or the web app. Those flags
exist to skip prompts on a run you already trust; `READ_ONLY` is for a run you don't want to
trust yet, so it overrides them rather than just changing their default. Browsing, backing up,
and searching your existing catalog all keep working normally — only the account-mutating
paths refuse.

**View counts are covered too**, and they are the one case that does not look like a write.
Asking PixAI how many views a published work has **adds one to that number** — PixAI's
behaviour, and there is no way to look without it counting. So it is a change to your
account's own numbers, not just a look, and with `READ_ONLY` set the view read is skipped
everywhere: the weekly **View counts** job, a hand-run `--sync-artworks`, and its **Run now**
button alike. The rest of that command — titles, tags, likes, comments, visibility — is a
plain read and keeps working, so backing up is not blocked, only the counting is.

Contests deserve a word of their own, because they used to be read-only and are not any
more. Browsing the contest board still changes nothing. But **entering** one is a real,
public, account-changing act — your artwork goes into a public contest under your name, and
PixAI offers no way to withdraw it — so it is covered by this flag like every other write,
whether you enter from a contest's page, from My Art, or by picking a contest while you
publish. Checking whether an entry won is the opposite kind of act: the daily check and the
**Check** button on My entries only *read* PixAI's winners list, so `READ_ONLY` has nothing
to refuse there and they keep working.

`READ_ONLY` does **not** cover purely local operations (`--organize`, `--dedup`) — those never
touch the network in the first place, so there's no account to protect. They're safe in a
different way, and **not the same way as each other**: `--dedup` is dry-run by default (an
explicit `--apply` makes it act), while `--organize` runs live by default and is instead
opted *out* of with `--dry-run` — its safety net is that moves are reversible
(`organize_manifest.csv` + `--undo-organize`), not that it waits for permission first. This
flag is specifically about your PixAI *account*, not your local files. The one local exception
is the gallery's **Duplicate Review**: with `READ_ONLY` set, moving a duplicate aside and
undoing that move are both refused, since they are the browser's way to run a dedup. So is
**Empty _duplicates/** (the Control Panel's Tidy tab, and `--empty-duplicates --apply`): with
`READ_ONLY` set it refuses, and it never deletes outright — the files go to the Recycle Bin.

## Found a real gap in any of this?

If you find a way for a request to spend, delete, or read data it shouldn't, please **don't**
open a public issue — see the Security section of
[`CONTRIBUTING.md`](https://github.com/Nelnamara/moonglade-athenaeum/blob/master/CONTRIBUTING.md#security)
for how to report it privately.
