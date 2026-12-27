# Changelog

All notable changes to **Moonglade Athenaeum** — *a library against the Void.*

Format loosely based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); releases are
git tags. Full prose notes for tagged versions live on
[GitHub Releases](https://github.com/Nelnamara/moonglade-athenaeum/releases).

> **Maintenance note.** This file is the in-repo source of truth — **update the `[Unreleased]`
> section with every change, and cut it into a dated version block when you tag a release.**
> **Which tags have a published GitHub Release is a live fact — check `gh release list` against
> `git tag`, never transcribed here** (it drifts). Two durable history notes a command won't tell
> you: publishing paused after **v1.6.0**, then **v1.8.0–v1.10.0 were back-published** on 2026-07-10
> from tag messages + git history; and **v1.11.0 is tagged but has no Release of its own** (its
> commits reached master as part of **v2.0.0**, which does). There is **no v1.7.x** (1.6.0 → 1.8.0).

## [Unreleased]

## [3.24.0] - 2026-12-26 — Far Afield

### Changed
- **Video and reference video now go to PixAI's current routes.** Both used to use PixAI's older route, which is gone; there is no fallback to it and no setting to go back. A video is still sent once, never retried, and a refusal never spends. (2026-12-11)
- **Video quality opens on your saved choice.** The Video drawer opens on the Basic or Professional you last picked, and on V4.2 and V4.2 Lite it opens on Basic when you have not picked one. (2026-12-11)
- **The Loom no longer re-uploads a frame by itself.** When PixAI refuses a frame, the shot says so and nothing more is sent; it used to quietly upload the frame again and send a second time. (2026-12-11)
- **The Mirror to PixAI switch works from your home network.** It used to work only on the computer Moonglade runs on; now any signed-in device at home can turn it on or off, as it can already connect and disconnect. While it's off, the tile says whether you're connected instead of always "Not connected". (2026-12-25)

### Added
- **Moonglade starts on a Mac with a double-click.** `Moonglade.command` finds Python, sets Moonglade up the first time without touching your Mac's own Python, and opens it in your browser. It keeps running when you close the window. (2026-12-11)
- **V4.2 and V4.2 Lite video engines.** Both appear in the Video drawer and the Loom's Video tab. (2026-12-11)
- **A Length slider for video.** V4.2 takes 5 to 30 seconds, V4.0 and Tsubaki 5 to 15, and V3.0 Lite 5 or 10. On V4.2 the clips you attach count against the 30 seconds: a template's own clip counts too. A length that does not fit is shortened to fit before anything is priced or sent, and the send's receipt says so; the command line refuses it instead. (2026-12-11)
- **Video templates.** A shelf of PixAI's video templates in the Video drawer and the Loom: pick one, add your picture and send. The price shown is for exactly what is sent. (2026-12-11)
- **Remember this device.** Under Sign in, "Remember this device…" opens one box: tick it and that browser stays signed in for 90 days instead of 30. It is off every time the page opens, and it should never be ticked on a shared or borrowed device. Each remembered device is listed under its account in Control Panel › Accounts with when it signed in, when it was last seen and when it runs out, and Revoke signs it out at once. Log Out on it forgets it; sign out all devices, a password change and removing the account end it too. (2026-11-23)
- **Pairing a TV.** A TV app can now pair with Moonglade: it shows a six-character code, and you type it under Control Panel › Accounts › Pair a TV… on your phone or PC. The TV can then browse the library and rate pictures, nothing more. It talks to Moonglade only over https://, is listed with the remembered devices, and Revoke ends it. (2026-11-23)
- **The LAN card's QR shows whenever this PC has a home-network address**, not only while its name is broadcast, with the address under it. It carries only the address. (2026-11-23)
- **A signed-out device says so.** A device whose sign-in was ended elsewhere lands on the sign-in page with one line, "This device was signed out. Sign in again to continue." (2026-11-23)
- **Get the prompt back from a failed run.** Open a failed run in Activity and its whole prompt is there, read from PixAI, with a Copy button. (2026-12-23)
- **Open a storyboard in iMovie.** The Loom's Export menu has a new line, Timeline for iMovie. It downloads a zip that opens in iMovie on a Mac as a project: every rendered shot in order, with its trim still adjustable and a marker giving its number, shot code, name and act. The whole clips are inside, numbered the same way, with the music when there is some. (2026-12-26)

### Fixed
- **V4.2 videos made from reference images now name their shape.** With the shape on Auto, Moonglade sent PixAI nothing where PixAI's own site sends "adaptive". (2026-12-23)
- **The Loom says when a prompt names a picture that isn't attached.** A prompt with @image3 and two pictures used to go out without a word; now it asks first, and Generate all names the shot. (2026-12-23)
- **A free video says how many cards it uses.** The engine cards, the Loom's questions and Generate all give the number, where they used to say "a free card" for a video that takes six. (2026-12-23)
- **A brief PixAI error no longer leaves a picture out of your library.** Sync asked for each picture once, so an error at that moment left it out, and later Syncs stopped before they reached it again. Now it asks up to three times, and every Sync ends by going back for any picture it still doesn't have, however old. (2026-12-25)
- **On a Mac, Moonglade no longer collides with AirPlay.** It uses port 5057 there, because macOS keeps 5000 for AirPlay Receiver. A port you saved yourself is kept. When a port is taken, the message now says how to find out why on your own system. (2026-12-11)
- **A library folder copied from Windows no longer opens an empty library.** On a Mac or Linux, Moonglade stops and names the folder instead. (2026-12-11)
- **The launcher's messages show on a Mac**, in a message box as on Windows, and it offers to install missing packages there too. (2026-12-11)
- **More finds its way on a Mac:** ffmpeg from Homebrew is found however Moonglade was started, the Mirror's Connect looks in the Mac's browser folders (macOS may still refuse; the bookmark works either way), and the Windows-only Desktop shortcut button is hidden. (2026-12-11)
- **A library on a network drive is fast on a Mac.** Moonglade used to read the catalog across the network again for every question, which could take minutes a page. It now works from a copy of the catalog on the Mac and saves your changes back to the library, shortly after you make them and when it stops; pictures and videos stay where they are. If another computer changed the library meanwhile, nothing is overwritten: Moonglade asks which catalog to use and keeps the other. (2026-12-11)
- **Reloading the page no longer loses track of a running generation.** The gallery picks unfinished pictures and videos back up when it loads, so they reach your library when PixAI finishes them. Before, one could arrive minutes late. (2026-12-11)
- **The Generate drawer asks less of your graphics chip while its settings are open.** It no longer blurs a page that is already blurred behind it. This may stop the gallery flickering now and then on a Mac. (2026-12-11)
- **"Fix" on a broken file says it started when it did.** On a fast computer it could say it hadn't, after finishing. (2026-12-11)
- **A HEAD request can no longer change a setting.** A handful of routes that answer both reading and saving took the save path for any request that wasn't a read, HEAD included, and a HEAD request was checked at the reading level. A signed-in device on the network could set the library folder that way, which is meant for this PC only. Those routes now save only on a real save request, and HEAD is checked exactly like the read it stands for. (2026-11-23)

## [3.23.0] - 2026-11-22 — Load-Bearing

### Changed
- **The module split is finished.** Every route family is out of `create_app` into its own module, and `gallery.py` and `backup.py` hold only their cores, with each section that left them in a module of its own. Behaviour is unchanged. One visible effect: the server's own log lines in `moonglade.log` now carry the name `moonglade.gallery` (they said `__main__` before). (2026-11-21)
- **The Video drawer has a new layout.** Mode and channel sit in one strip under Runs, with the channel's caption hanging below its pair. Shot mode's slots wrap in a row beside a picker twice as wide, grouped by family and held to two rows of cards. The length (5, 10 or 15 seconds) is picked on the picker only. The Loom's Video tab has the same layout. (2026-11-21)

### Fixed
- **Deleting from PixAI in bulk now needs the typed DELETE on the server too.** The gallery's bulk delete used to rely on the page alone to ask; a request that skips the page and does not say DELETE is now refused with a plain sentence and nothing starts. (2026-11-22)
- **One-click Connect for the Mirror is limited to this PC and your home network.** It was the one Mirror change that did not check where the request came from; it now turns away any other address first, like Connect from PixAI and Disconnect, and reads and stores nothing. (2026-11-22)
- **The certificate note in Control Panel › LAN discovery names the address.** It said "open Moonglade at https://." with the address missing; it now shows the same address as the row above it. It also says where a Mac takes the certificate: the System keychain, since the iCloud keychain refuses it. The wiki's Mac steps say the same. (2026-11-22)
- **A visit under a name that isn't this PC's is turned away before the HTTPS step.** With HTTPS on, a plain visit carrying a name the PC doesn't own used to be sent on to https:// at that same name; it now gets the same refusal it gets with HTTPS off, which says Moonglade answers only to this computer's own names and addresses. Visits under the PC's own names are sent to HTTPS as before. (2026-11-22)
- **Adding or removing a login from the command line while Moonglade is running no longer loses a change.** `--add-web-user` and `--remove-web-user` now wait their turn with the running server, so an account, a Users-tab change or a saved API key made at the same moment is kept. If another copy holds config.json for more than ten seconds, the command stops and says so instead of waiting forever. (2026-11-22)

### For developers
- **The REST no-retry guard reads the real code.** `test_spend_no_retry.py::test_rest_post_has_no_retry_loop` used to read three of its six functions through the suite's network stub, so it never checked the command-line engine's REST verbs. It now parses each function from its module file and fails on any loop or comprehension, and also checks that `_rest_post`, `_rest_put` and `_rest_patch` stay one-line hand-offs to the client. (2026-11-22)

## [3.22.0] - 2026-11-20 — New Roads

### Added
- **Edit Pro can make SVG and GIF.** The Edit request accepts an output format (SVG, or an animated GIF with a frame count and a frame length), and a see-through background with an auto-tone switch. What a model may do is read from PixAI's own record of that model, and a combination it does not allow is refused with a sentence before anything is sent, never quietly changed. The Edit card has no controls for these yet. (2026-11-20)
- **SVG and GIF results are recorded and shown.** A picture's record keeps its output format (and a GIF's frame count and length); a GIF's thumbnail is its first frame; an SVG is drawn from the file itself. The picture list the Apple TV client reads leaves SVGs out. (2026-11-20)
- **The live feed shows how finished generations arrive.** The Control Panel's Live Mirror line now says whether the task feed is live, idle, waiting, reconnecting or stopped, and why. (2026-11-20)

### Changed
- **Generations ride PixAI's own REST create routes.** Image, Edit (Edit Pro multi-reference and the Toolbox presets included), the AI Tools scenes, the Enhance presets and the hand/face Fix are each sent once through one door, on the PC and the command line alike. Video and reference video stay on the route they used. Nothing is re-sent after a lost answer, and a send the door cannot check is refused before it leaves. (2026-11-20)
- **Finished generations arrive on a new task feed.** PixAI stopped sending task updates on its WebSocket, so Moonglade listens on a separate stream for them and keeps the WebSocket for notifications. The catch-up still reads back anything missed after a reconnect. (2026-11-20)
- **Deleting one picture of a generation uses PixAI's own per-picture route.** What the dialog tells you and the question it asks are unchanged. (2026-11-20)
- **The Contests board reads the whole list.** It is no longer cut off at the first thousand contests: it reads newest first, keeps contests that have ended and paid out in a small local cache, and no longer re-reads them every time. A forced refresh from the board is limited to one full read every few minutes. (2026-11-20)
- **An SVG or a GIF is refused where PixAI refuses it, before anything is uploaded.** An SVG can't be edited, used as a reference or base picture, framed for video or sent through an AI tool; a GIF can't be edited, used as a reference or base picture (Upscale included), or framed for video; a GIF can still be read for a prompt. (2026-11-20)
- **A free card that can't cover a job says so.** If PixAI answers that the job needs credits beyond the card, the message reads "the free card doesn't cover this"; the app never adds credits to a card, and the send is not repeated. (2026-11-20)

### Fixed
- **A half-read generation can no longer lead to a delete.** If PixAI's full record of a task can't be read, a single-picture delete is refused ("Couldn't read the task from PixAI; nothing was deleted, try again.") and nothing is routed from a partial record. Collecting with full details and the full-details backfill now fall back to PixAI's plainer record for the prompt and settings, leaving the per-picture seed and position blank rather than guessing. (2026-11-20)
- **The picker no longer scrolls the library behind it.** While the Gallery picker is open the page behind it stays still, which also stops the flicker on a Mac in Chrome. (2026-11-20)
- **SVG files draw in the gallery and still download safely.** They are served with their real type so a picture can show them, as a download only, under a strict sandbox. (2026-11-20)
- **SVG tiles are no longer blank.** An SVG has no thumbnail, so its tile, picker tile and viewer now draw the SVG itself. (2026-11-20)
- **The Activity row says when a free card went unused.** If a send meant for a free card was charged instead, its row reads "Your free card wasn't used. PixAI charged N credits.", and the note survives a restart. (2026-11-20)
- **The AI Tools confirm says what it knows about the cost.** A scene's price can't be read before it runs, so the confirm now says it couldn't verify the cost and may spend credits, in the same words as Enhance. (2026-11-20)
- **The command-line edit names its model and price first.** With no `--edit-model` the preview's first line says it is using Edit Pro and its price, and an edit model id the app doesn't know is refused before anything is sent. (2026-11-20)
- **The AI Tools catalog stops asking for pictures that aren't there.** It asks for a scene's own art only when the library has it, and uses PixAI's picture otherwise. (2026-11-20)
- **See-through pictures sit on a checkerboard in the grid.** A transparent PNG or a Background Remover result used to show a black box with stray colours in its tile; its thumbnail now sits on a dim checkerboard, and thumbnails made before the fix rebuild themselves once. (2026-11-20)
- **The Contests board opens at once.** It shows its saved list straight away with "Updating…", and swaps in the fresh read when it lands; the "you've used…" model check also remembers across a restart instead of re-reading every model. (2026-11-20)
- **Two copies collecting the same account no longer share a download's temp file,** and a usage-tally save that fails is now logged instead of dropped silently. (2026-11-20)

## [3.21.4] - 2026-11-20 — The Extra Day

### Fixed
- **iPhones, Macs and the Apple TV accept Moonglade's HTTPS certificate.** It ran 826 days, one past Apple's limit, so Apple devices refused it as "not standards compliant" even with Moonglade's certificate installed. The next start replaces it with one that fits, under the same authority, so the fingerprint on the LAN discovery card stays the same and nothing needs installing again. (2026-11-20)

## [3.21.3] - 2026-11-19 — The Second Look

### Added
- **Download and Remix on the viewer's top bar**, on the desktop and the phone. The bar is now two groups with a thin line between: Edit, To Video, Remix, Upscale, then Download, Publish, Make a recipe, Similar, Details, then Slideshow and Close. Download is the bright button, as it is on a picture's record; Publish is a plain button now. `D` downloads the open picture. Remix loads the recipe into the Generate drawer and spends nothing, exactly as on the record. (2026-11-19)
- **My Art has an All time / 30 days switch.** Beside Sort, it changes the totals, each card's views bar and hearts, and the Most viewed and Most liked sorts to the last 30 days. PixAI only reports lifetime counts, so Moonglade now keeps one reading per day; until 30 days of them exist the totals say "since" and the first day instead of "30 days". (2026-11-19)
- **Empty _duplicates/ to the Recycle Bin.** The last step on the Tidy tab's duplicates road, and `--empty-duplicates` on the command line (a preview unless `--apply`). It runs only after a Check _duplicates/ that found every file safe, and only if nothing in `_duplicates/` changed since; it checks every file again first, asks with the count and size, runs only on the PC running Moonglade, and `READ_ONLY` refuses it. The files go to the Recycle Bin, never straight off the disk: it needs the small `send2trash` package, which the launcher now installs with the rest, and refuses without it. Then it removes the emptied folder and tidies the catalog. (2026-11-19)

### Changed
- **Delete locally moved off Download's row** on a picture's record, to the end of the second row, just before Delete from PixAI. (2026-11-19)
- **The price is on the button that spends.** Generate, Edit, Generate video, Fix, Upscale, the Enhance presets, the phone's Create tab and The Loom's send buttons say what they will spend on a second line inside the button ("≈ 2,400 credits", or "Free · uses 1 card" with a green ring); the price line above the button is gone and your balance stays beside it. (2026-11-19)
- **A button that spends stays dim until it knows the price.** It says why ("pick a model first", "checking the price…"); if the price check fails it stays dim and says "Couldn't check the price". The Video button no longer looks ready before anything is priced. (2026-11-19)
- **The Video tab shows a card for each model.** Each engine's tags, the shot modes it takes, its price for the picture you picked at 5, 10 and 15 seconds, and what your free card does; "Use this" picks it. The prices fill in as PixAI answers. (2026-11-19)
- **One Tidy place: a Tidy tab in the Control Panel.** Duplicates, stray files and broken files sit in one tab beside Maintenance, one column each with its count and its buttons. They used to live in three places: Health's Duplicate Review and Broken files list, the Panel's Dedup chain beside Organize, and Verify library integrity under Check. (2026-11-19)
- **One road for duplicates.** Find runs the audit and the preview together, Review opens Duplicate Review over the Panel, then Move all to _duplicates/ (after Find), Check _duplicates/ (read-only, any time) and Empty _duplicates/. Every step that moves files still asks first and still runs only on the PC running Moonglade. The step that deletes duplicate copies in the library itself, with no safety net, is now called Delete library copies outright and keeps its old gate: Find, Move all and Check, in that order. (2026-11-19)
- **Health keeps its numbers and opens Tidy.** The Duplicates, Reclaimable and Missing files tiles open the Tidy tab, and a peach problem tile opens Tidy's Broken files list at its kind; the list no longer sits in Health on the desktop. The phone is unchanged for now. (2026-11-19)
- **The phone's header is smaller.** On the Gallery it is two short rows: the mark, the name and its line, then the counts, the claim and the credits, with three round buttons (Folio, The Loom, Menu) where there were five. It slides away as you scroll down the library and comes back when you scroll up; the search box and the media chips stay at the top. Create and Control have a one-row header: the mark, the name and the credits. (2026-11-19)
- **The phone's Create tab is in sections.** Under Image · Edit · Video, Prompt, Model, Frame, Recipes and More each show one part of the form. The price and Generate sit in one bar above the tab bar on every section. ↺ Last, Presets, { } and Lists are one row under the prompt, and a line under it names the model, the LoRAs and the size. (2026-11-19)
- **The phone's Control tab is in sections: Jobs, Health and This phone.** Jobs opens first, with Sync now and Tidy side by side, the last sync under them and the job console as a list, with Sync in it once: how often it runs and whether it is on, as the desktop Panel reads it. The standing order is in the Ledger. Tidy opens the duplicates. Health has the counts and Collection Health; it was the Menu's Health screen. This phone has Library paging, Data saver and About, then the blur switch, Branding and the skins. (2026-11-19)
- **The phone's Menu is a grid of cards.** Each card has a name and one line under it: My Art, Collections, Publish, Contests, Train a LoRA, Inbox, Gift box, Import, Activity and Guide, with Log Out under the grid. Activity and the guide were round buttons in the old header. When something is running, the Menu button shows a dot. Contests no longer has a trophy. (2026-11-19)
- **On the phone, notices appear under the top controls.** A corner notice used to sit at a fixed height that now covered Create's and Control's top rows, and one that stays until dismissed kept them covered. Notices now sit just under the header and the row of controls below it, on every tab. (2026-11-19)
- **The second row of buttons on a picture's record is full size**, the same as the first row, only dimmer. (2026-11-19)

### Fixed
- **The Mirror to PixAI tile is tidy again.** The two Connect buttons are their own height, the bookmark hint is one line under them instead of three cramped columns, and Disconnect is a real button. From another device, the arm switch says it is turned on or off on the PC Moonglade runs on, instead of "localhost-only". (2026-11-19)

## [3.21.2] - 2026-11-19 — The Spare Key

### Added
- **One-click Connect is back, now checked to be the same account as the API key.** The Mirror to PixAI tile's Connect button reads the pixai.art sign-in from this PC's Chrome, Edge or Brave again (the Connect from PixAI bookmark stays); a sign-in for any other PixAI account is refused and nothing is stored. Disconnect now shows for any device on your home network, not only the page opened on this PC. (2026-11-19)
- **A refused API key no longer empties the app.** When PixAI refuses the API key (as it did on 2026-11-19 for an account whose membership had lapsed), what the app READS — your history, catch-up, Contests, credits, free cards — is asked once more on your Mirror sign-in, the one your own pixai.art tab handed over, for the same account. Nothing that spends or changes your account ever switches: generating, claiming, deleting and every other change still use the key alone. Connect from PixAI also keeps working while the key is refused, checked against the account your stored sign-in names. (2026-11-19)
- **Sign out all devices**, beside your name in Control Panel → Accounts. It signs your account out everywhere, this device included, without changing your password. (2026-11-19)
- **Disconnect on the Mirror tile.** On this PC, it makes Moonglade forget the stored PixAI sign-in, stop renewing it and turn the Mirror off. (2026-11-19)
- **Search understands numbers and date ranges.** `lora:detail>0.7` and `lora:*>=0.5` compare a LoRA's weight (`>`, `>=`, `<`, `<=`, `=`); `created:2026Q3` is a quarter, `created:2026-08..2026-10` an inclusive range (either end can be left open), and `created:>=2026-09-15` starts from a day. The Advanced search help and the Gallery wiki page list them, and both now say that ticked pictures are rated all at once with 1–5. (2026-11-19)
- **The command line can search, list and export.** `python -m moonglade --search "<query>"` takes the same query language as the gallery's search box and prints one line per match (media id, date, model, rating, start of the prompt); `--limit N` and `--json` shape the output, and `--export-csv PATH` writes the matches with the same columns as the gallery's Export view. It reads the catalog only and never touches the network. `--help` is now grouped under Backup, Library, Create, Account, Maintenance and Search; no flag changed. (2026-11-19)
- **One-line explanations for the app's own words.** Mirror to PixAI, its Armed · tier live line, the AI Tools tier buttons and Tier 1, The Loom and the Folio button each say what they are in one line: a pointer shows it at once on hover (or keyboard focus), and a long press shows it on a phone or tablet while a plain tap still does what it did. The Glossary and FAQ carry the same words. (2026-11-19)
- **The README and Setup page open with "Start here".** First line: you need a PixAI membership for the API key; then download, double-click the installer, paste the key, open the gallery. (2026-11-19)

### Changed
- **Your other devices reach Moonglade over HTTPS.** Once Moonglade is on your home network, a phone, tablet or Mac opens it at an `https://` address, so your password, your session and the Mirror's PixAI sign-in cross the network encrypted; an old `http://` address takes them there. This PC keeps `http://localhost`. Moonglade makes its own certificate once and keeps it; install it once on a device, from the link on the Control Panel's LAN discovery card, and that device stops warning. The card shows its fingerprint to check first. If the certificate can't be made, Moonglade starts anyway on plain `http://` and says why. `--https` now also puts this PC on HTTPS, and no longer makes a new certificate at every start. (2026-11-19)
- **Connect from PixAI from another device works only at the `https://` address.** Over plain `http://` it is refused with a sentence saying where to go, so a PixAI sign-in never crosses your network unencrypted. (2026-11-19)
- **Log Out really ends that session.** A copy of the signed-out cookie stops working too, and a sign-in now lasts at most 30 days however often it is used. Each device signs in once more after this update. (2026-11-19)
- **One-click Update installs the release it announced.** It moves to exactly that release, never to whatever has been added to master since, and still only by a fast-forward from where your install is. (2026-11-19)
- **Your catalog is copied before every update.** Before the update pulls anything it saves `catalog.db` as a dated `catalog-before-update-…db` beside it and keeps the last three; if the copy can't be made, nothing changes. The update window shows it as its first step. (2026-11-19)
- **Every version reads in full.** The phone's About row said "v3.21" where the desktop said "v3.21.0"; both, and the guide's what's-new note, now print the whole version. (2026-11-19)
- **Contest cards say whether you've used what a contest requires.** A contest that needs a model or LoRA shows "Required LoRA: used ✓", "not used yet" or "1 of 2 used" on its card, on the desktop and the phone. A recipe says it isn't recorded here, and one the app couldn't look up says so; neither is ever shown as not used. (2026-11-19)
- **A LoRA training run says when it finishes or fails.** The normal corner notice appears once, wherever you are in the app. (2026-11-19)
- **Hover or tap Backed up to see what's missing.** It says how many generations are still to fetch (Sync now fetches them) and how many failed or were cancelled on PixAI and never made a picture, which nothing can back up. (2026-11-19)
- **The Sync line in the Control Panel says the same as its Runs itself row.** It used to read "auto off · every 6 hours" from the standing order while Sync was running by itself. (2026-11-19)
- **Maintenance jobs are gone from the Activity tracker.** It lists what you set going; jobs that run by themselves and the Panel's maintenance jobs are in the Ledger. (2026-11-19)
- **The published-artwork sweep runs every 6 hours, not every 15 minutes, and Sync every 12 hours, not 6.** Publishing and starting the app still run the sweep at once. A cadence you set yourself is kept. (2026-11-19)

### Fixed
- **Another web page can no longer make Moonglade act.** A save, delete, spend or stop is refused unless it comes from one of Moonglade's own pages; a page from another site, or from another program's page on another port of this PC, is turned away before anything happens. (2026-11-19)
- **Moonglade's own pages refuse to be framed and run only their own scripts,** so one slip in showing someone else's PixAI text can't run code as you. (2026-11-19)
- **The files that hold your secrets are readable by your Windows account only:** `config.json`, the Mirror's stored sign-in and the certificate's key. (2026-11-19)
- **Uploads, imports and zips have size limits, sized for a whole library.** A zip that unpacks past 50 GB, holds a single file over 8 GB or holds too many files is refused with a plain sentence that points to the command-line import, and nothing in it is imported. (2026-11-19)
- **`--https` works again.** With the package that fixes HTTPS errors behind antivirus and company networks installed, as it is on most installs, it stopped the server as it started. (2026-11-19)
- **A Sync no longer undoes what you do while it runs.** A rating, collection or prompt correction made in the gallery during a Sync used to go back to how it was when the Sync started, and a picture you removed came back; a picture you deleted on PixAI could lose its "deleted on PixAI" mark too. Each save now keeps what changed in the meantime, and a removed picture stays removed. (2026-11-19)
- **Dedup's Delete never keeps a damaged copy and deletes the whole one.** When the same picture sat in two folders, Dedup kept whichever folder ranked first, even when that copy was a broken half-download, and Delete then removed the good one for good. It now keeps the copy that opens (the larger one when both do), and deletes the other only when it is the same picture or is damaged; anything else stays and is listed. Verify also stopped calling two different pictures under one name "safe to delete". (2026-11-19)
- **Undo organize no longer forgets the files it could not move back.** It used to clear its list even when a file was open in another program, so those moves could never be undone, and after an organize with Convert it looked for each file under its old name and skipped it. A move it can't undo now stays on the list for the next Undo, it never moves a file over another one already at the old place, and converted files are found under their new name. (2026-11-19)
- **The command line refuses V3.2 video after 23 Nov on every road.** A raw `--params-json` on `--generate-video`, `--reference-video` or `--edit-image` skipped the retirement check and could still send a V3.2 video. It is now refused before anything is sent, preview included. (2026-11-19)
- **Delete from PixAI only does the delete you agreed to.** A delete request that arrived without saying which delete its dialog showed skipped the "this changed while the dialog was open" check, and could take a whole generation. It is now refused with nothing sent. The gallery's own Delete always says, so it works as before. (2026-11-19)
- **Moonglade answers only to its own names.** A web page that pointed its own name at your PC could reach the server from your browser, and on a fresh install create the first account. Any name that isn't this PC's address, its name, its `.local` name, its Bonjour name or one you list in `allowed_hosts` is now refused. (2026-11-19)
- **A contest's Rules doc link is only made for an ordinary web address.** (2026-11-19)
- **Backed up can reach 100%.** It counted generations that failed or were cancelled on PixAI, which never made a picture, as missing, and counted ones you deleted on PixAI as here. (2026-11-19)
- **A send with no clear answer says it may have started, and Generate waits.** When PixAI's answer was lost (a timeout, a dropped connection, a server error, an answer with no task id), Generate, Edit, AI presets, AI Tools, Fix and the Video tab showed a plain error and could be pressed again, which could pay twice. They now say "PixAI may have started this" and refuse the same send for a minute, on every screen and the Loom's tabs; the same send is also refused for a few seconds after one that went through. When PixAI gave a reason (a flagged picture, an image too large, a sign-in that ran out), it is shown after the sentence. A send that went through always shows its task, even when recording it afterwards fails. The command line prints the same warning and exits with an error. (2026-11-19)
- **A timeout is no longer read as "PixAI said no".** A 408 or 499 answer, or an error page with no PixAI reason, counted as a refusal, so a LoRA training Start, Describe or Retry could be pressed again while the first one ran. Only PixAI's own refusal reasons count now; anything else, a server error included, holds the button. A training refusal PixAI names (the run moved on, too few images) still frees Start, Describe and Retry at once. (2026-11-19)
- **SVG pictures are no longer listed as broken.** The Library check called every SVG "no thumbnail" and its Fix failed every time; an SVG has no thumbnail by design and is no longer listed. A missing SVG can be re-downloaded, and one cut short is found and fixed. (2026-11-19)

### For developers
- **The picture list a client reads now carries each picture's star rating**, so a viewer such as the Apple TV client in development can show and change stars without a second request. `dev/tools/tv_fixtures.py` captures that list and four other read-only answers from a library into a folder, for a client's tests. (2026-10-26)

## [3.21.1] - 2026-11-19 — The Right Key

### Changed
- **Mirror connects only through Connect from PixAI.** The old way, which picked up whatever PixAI sign-in a browser on this computer held without checking it was your API key's account, is gone, and `--mirror-check` now only renews the sign-in you already connected. (2026-11-18)
- **The help pages tell one story about HTTPS.** Moonglade serves plain `http://` unless you turn on its `--https` switch; The Gallery page now says how, and Trust & Safety, the FAQ, the Control Panel page and the Control Panel's network card all say the same: your password, your session and the Mirror's sign-in are encrypted across your network only at an `https://` address. (2026-11-18)
- **V3.2 leaves the video pickers when PixAI retires it on 23 Nov.** From 03:00 UTC that day it is no longer offered, a remix or saved setting that names it uses the default engine and says so, and a V3.2 submit is refused before anything is sent. Old V3.2 videos in your library keep their "V3.2" label. (2026-11-18)
- **About is a clear row at the foot of the Control Panel's left column, like the phone's.** It reads "About Moonglade · 3.21.1 ›" in place of the tiny version text, and when a release is out it shows the gold dot and "3.21.1 available". The library folder stays under it. (2026-11-18)
- **Dedup results now say what they found in one sentence.** Audit, Preview, Quarantine, Verify and Delete each end with a plain line such as "14 duplicate files would move to _duplicates/ (25.6 MB). Nothing moved yet.", and the file list is folded under "Show the 14 files". The phone's Control tab does the same. The command line prints the same line, starting "Result:". (2026-11-18)
- **The Panel's Audit now runs the full check,** so it finds the same copies Preview does. It used to stop at the quick same-id check and report none while Preview found byte-identical copies. (2026-11-18)

### Fixed
- **An SVG in your library opens as a download, never as a page.** Opening one at its own address could run code inside it as Moonglade. Pictures and videos still show as before, and every file the gallery hands out now tells the browser not to run it. (2026-11-18)
- **The branding folder only serves pictures.** A web page or SVG dropped into it is no longer handed to anyone who asks. The art pack's moment clips and sounds still play. (2026-11-18)
- **The Loom's "spent" figure counts only renders sent from that board.** It used to add up whatever clip each shot showed, so a linked, imported or example clip could be counted as spending; on one board an example card left over from testing showed as "+1 unk". The Loom now keeps a record of each render a board sends, and of each picture its Image, Edit, Reference and Fix tabs make, with what PixAI charged for it (0 when a free card covered it), and the figure adds up only that record. A re-render counts its own charge, and "unk" now means a render that was sent but whose charge isn't known yet. Older boards are filled in once, from the renders they kept a task for. (2026-11-18)
- **A generation the cost badge called free is never charged.** Generate (a prompt with `{a|b}` choices too), Edit, Upscale, the Tsubaki edit bar, AI presets, the gallery's Video tab and the Loom's Image, Edit and Reference tabs look for your free card again when you send. If the card the badge found has been used elsewhere or has expired by then, the send used to go out at full price, and only the server's console said so. Now nothing is sent and the line says the card is gone, so you can check the new price. The badge also checks your cards under the same sign-in the send uses, so the two can't disagree, and an AI preset no longer shows "free card" for a card that only partly covers it, or for an hour after that card is gone. In the Loom's Image tab, a send whose price couldn't be read now asks before it goes, instead of going straight out. A send the badge priced goes out as before, including a video your cards only partly cover, which is charged the full price shown. The Loom's own Render already worked this way. (2026-11-18)
- **An SVG result from Edit is saved as .svg.** It used to be saved as a .png that no program could open. The file is kept and catalogued; it has no thumbnail yet and is left out of Similar. (2026-11-18)
- **The corner notice after a Control Panel job no longer says "Added to your gallery."** Duplicate audit, Catalog stats, Organize preview and the other maintenance jobs now say just "done"; generations, imports and syncs that collect art keep the old line. (2026-11-18)
- **Mirror to PixAI connects again.** PixAI changed how it keeps you signed in, so Moonglade can no longer pick up your PixAI sign-in from this computer's browser. The Mirror tile now offers a **Connect from PixAI** link instead: drag it to your bookmarks bar, then click it on any pixai.art tab while you are signed in. It only accepts a sign-in for the same PixAI account as your API key, and only from this computer or your home network. (2026-11-18)
- **The Mirror keeps its sign-in renewed again.** It used to wait until the last three days of PixAI's week-long sign-in, so a few days with the app closed could let it lapse. It now renews once the sign-in is a day old, so it survives the app being closed for up to about six days. (2026-11-18)
- **The Contests window fits its cards again.** A contest with a long title made the community cards wider than the window, so it scrolled sideways. (2026-11-18)

## [3.21.0] - 2026-11-18 — Moving Day

### Changed
- **The two largest files are split into smaller modules.** The command-line engine (`moonglade/backup.py`) and the gallery server (`moonglade/gallery.py`) each handed whole sections to modules of their own: the library scan, duplicates, organize, series, health, account settings, the job log, the PixAI client, the updater, About, the Mirror, media tools, the living library, telemetry, contest sync, achievements and branding. Each section moved word for word, a test maps every seam between them, and nothing you see or use should behave any differently. (2026-11-18)
- **Log lines name the module they came from.** Lines written by moved code now carry that module's name in `local/logs/moonglade.log`, such as `moonglade.telemetry`. (2026-11-18)

### Fixed
- **A generate from the web that used a free card is now counted in your stats,** the same as one from the command line always was. (2026-11-18)

## [3.20.7] - 2026-11-16 — Fresh Ink

### Changed
- **The wiki and the README match the app's labels and layout again.** The Control Panel's job buttons, Accounts, Stop and Restart, Import and the setup package list read the way the screen does now. (2026-11-12)

### Fixed
- **`--page-size`'s help text no longer suggests a page size PixAI can fail on.** It said to keep the page under about 8,000; PixAI answered every read at 2,000 and under, so it now says 2,000 or below. Text only. (2026-11-12)
- **The message about an older Moonglade still using your library names the right button.** It said "Stop server"; the Control Panel's button reads "■ Stop" and asks you to Confirm, so the message now says that. (2026-11-12)
- **A render test that fails saves a screenshot and the page.** A one-off timeout like the one in [#99](https://github.com/Nelnamara/moonglade-athenaeum/issues/99) now leaves something to look at, on disk and as a download from the GitHub test run. (2026-11-12)

## [3.20.6] - 2026-11-11 — Indoor Voice

### Changed
- **The whole app takes a quieter look, chosen from real renders of it.** Labels read in sentence case, a size larger, instead of spaced capitals. The colour emoji that stood in for icons are line icons from one set. Headings, figures and buttons are semi-bold rather than heavy. The glossy glass pills are matte. Buttons, inputs and search fields have squarer corners, while chips, counts and tags stay round. The metal buttons shine when you point at them instead of all the time, and decorations that only looped (the Folio title's glint, the full moon's breathing) hold still. A gallery card answers a hover with its border and a fade instead of lifting. The chrome has no coloured glows left. Motion that shows something live keeps moving: job spinners, the activity dot, the power card while it works, and the mark. Prompts, titles and anything you typed are untouched, and the wiki's labels and icon names now match the screen. (2026-11-03)
- **Effects the build had added beyond the design are gone.** The AI Tools entry's glow and its pulsing NEW flag, the claim button's endless ring, the Control Panel's coloured glows and washes, and the emoji glyphs in the import overlay and the Folio. The gallery's match line is one plain line again. Each of these now looks the way its design draws it. (2026-11-02)

### Fixed
- **The Loom's top bar no longer runs into itself.** On a narrower window the goal chip shrinks before Render and Export do, and the end of the bar wraps only when even the shrunk chip does not fit. A live Activity chip leaves room for its job rings, so they no longer cover the link beside them. The right rail draws its icons from one set. (2026-11-02)
- **The import overlay's error line is announced as an alert, and a preview tile cut short by the size cap names its file.** (2026-11-02)

## [3.20.5] - 2026-11-11 — Loose Ends

### Fixed
- **Generate's model picker opens in the middle of the screen again, whole.** It was centred by a shift that its own opening motion undid as soon as it finished, so the picker's left edge settled at the middle of the screen: on an iPad, upright or sideways, and on any window narrower than about 1,440 px, its right half was cut off, and on a wide screen it sat right of centre. It is now centred without that shift. (2026-10-29)
- **On an iPad, the header's chips read as a row again instead of a pile at the right.** Below 1,200 px, the row under the nav reads as a row with your account at its right end: the inbox and gift box, the credits, the claim button and the **?** stay together; sideways the **?** no longer sits alone on a line of its own. Wider windows are unchanged. (#72) (2026-10-29)
- **On an upright 11-inch or larger iPad the header bar is two lines when nothing is waiting: the tabs, then one row.** That row starts with the size slider, carries the status chips and ends at the right with your account (inbox, gift box, credits, the ?); there the activity chip reads just "idle" or "2 running", and, below 1,000 px wide, the credits chip shows its number and CARDS without the word CREDITS. A pinned goal, a claim waiting or a job running sends the end of the row, your followers and your account together, to one more line, your account still at its right; it never sits alone on a line. At 1,200 px and wider nothing changes. (2026-11-01)
- **The inbox no longer jumps back when it reads older messages.** Reaching the end of the inbox reads the next, older page (and a first page short enough to fit without scrolling reads up to five older pages by itself, so you have something to scroll); a like or a comment there on a picture not shown yet added its card above the rows you were reading, so they slid down out of view, most of all on an iPad held upright. What you are reading now stays where it is, and a new notification still shows at the top when the list is at the top. (2026-10-29, 2026-11-01)
- **When the gallery stops, `serve.log` now says what ended it and why.** The launcher writes a line when the server starts and when it ends (the time, how long it ran and its exit code, in plain words for Stop and Restart, and as a hex status when Windows gives one), and a line if an error ends the launcher itself. The server writes its own line when it stops: Stop, Restart or an update, with the address, user and browser that asked, or the error that ended it. A crash inside the program's native code now leaves a stack in the same file. Before, a Stop, a crash after the first half minute and a process ended from outside all left nothing there, so a Stop from the Control Panel looked like the program vanishing, and a frozen computer looked the same. Each now reads differently, and `wiki/Troubleshooting.md` says how. (#95) (2026-10-28)
- **A contest that requires particular recipes now says so, with a link to each one, instead of "0 required models" (#94).** PixAI added a "required recipes" rule beside required models and LoRAs (3 of the 150 newest contests on October 26); both contest pages read any rule that was not a LoRA rule as a model rule. The Models row now has a line for a recipe rule with links to the recipes on pixai.art, and a rule kind the app has not seen before is shown by its own name with no links rather than counted as models. The Contests board also now says so, under the list, when PixAI's board is longer than the 1,000 newest contests this app reads; until now it cut the oldest silently and only the log noted it. (2026-10-28)
- **On a phone held sideways, the gallery's columns stack without gaps.** Each row used to be as tall as its tallest picture, so most of a short sideways screen was empty space and it showed no more pictures than upright. Each of the four columns (three on smaller phones) is now its own stack, as upright. (#73) (2026-10-28)
- **Chrome on iPhone: a phone held sideways leaves room for the island once, not twice.** Sideways, the gallery, the viewer, the record and the side panels each kept a band clear of the island on both sides, and where the browser had already kept that room itself the page lost it a second time, as dark strips down both edges. The phone now sees when the browser has already made room and does not add it again; Safari still keeps both sides clear. The What's new card no longer sits under the island, and a picture's record sideways shows the picture at its own shape instead of in a grey box. Developers: `?turndebug` now also shows the safe areas and the screen. (#73) (2026-10-28)
- **Deleting a whole generation from PixAI, and the Mirror to PixAI session renewal, now go the way PixAI's own site does them, so they no longer lean on a saved copy PixAI has stopped using.** Both used a saved request that this month's site check found PixAI's site no longer sends. PixAI's servers were still answering them from a cache. When that stops, a whole-generation delete would have been refused (nothing lost, but nothing deleted), and the Mirror would have stopped renewing itself, leaving you to press **↻ Refresh session** every week. The delete now goes to PixAI's task-delete address with your API key, and the renewal goes to PixAI's session-renewal address with the Mirror's own session token. These are the same two requests pixai.art sends. A token that has already run out still needs **↻ Refresh session**: current Chrome locks its sign-in where no app can read it. The preview, the confirm and the typed **DELETE** are unchanged. Every request that changes your account (a delete, a generation, a Fix, a claim, the renewal) now refuses a redirect instead of following it, so a proxy or an edge server can never send it somewhere else or a second time. The Bookmarked tab's spare saved request is gone too: nothing had used it. No saved request is left anywhere in the app, and `DELETE_TASK_HASH` and `REFRESH_TOKEN_HASH` in `config.json` are no longer read (#92). (2026-10-28)
- **The Fixer's cost line shows the price again, and a Fix repairs one kind at a time (#93).** On October 21 PixAI launched new Hand Fix and Face Fix, priced per pass (4,800 credits during PixAI's launch offer, 8,000 before), and stopped pricing the request the Loom's Fixer asked about, so its cost line and its confirm both said the price couldn't be verified. The Fixer now asks PixAI the price of the exact Fix it is about to send, and the cost line names it ("face pass · 40% off 8,000"). PixAI's Fixer takes faces or hands, not both at once: picking the other kind clears the boxes you drew, so fix the faces, then the hands. A Fix still always spends and still asks first. (2026-10-28)
- **On the phone, the Loom's Fixer repairs the area you boxed (#96).** The phone Fixer measured your boxes against the small preview picture rather than the picture itself, so on any picture over 768 pixels it sent PixAI a smaller box in the wrong place, and the repair landed somewhere else. It now draws on the full picture and sends the boxes in its real pixels; the price is asked for the same boxes it sends. (2026-10-28)
- **On the computer, the Loom's Fixer repairs the area you boxed on square and portrait pictures, and no Fix is ever sent twice (#93).** The computer's Fixer shows a tall picture shrunk to fit with bars beside it, and it measured your boxes against the whole frame, bars included, so a face boxed on a portrait picture was repaired far above it at a fraction of the size. It now measures against the picture itself, on the computer and the phone alike; a box dragged past the picture's edge stops at the edge, and the part of a box off the picture is cut off rather than moved. Two quick taps on ✦ Fix used to price, ask and spend twice: the button now stays off from the first tap until that Fix is sent or you say no, and the app turns away the same Fix asked for again within a few seconds, unless the first one was refused with nothing charged. (2026-10-28)
- **On an iPad, the gallery's header no longer runs off the right edge.** With a PixAI account linked, the row of chips under the nav (activity, your pinned goal, followers, the inbox and gift box, credits, the claim button) can be wider than an upright iPad, so the credits, the claim button and the **?** sat past the edge, or the page shrank to fit. That row wraps onto a second line now, like the rows above it, and the inbox door, the gift box and the credits chip move together when it does. The same row also ran off the edge of a plain desktop window at 1280 px or narrower with the banner collapsed. (#72) (2026-10-28)
- **The Generate dock's top row wraps instead of squeezing on a narrow window.** The model button, the "pick a model" line and the `{ }` toggle were crushed to a sliver at iPad widths; they keep their size and drop to a second line. (2026-10-28)
- **In the Lightbox, the arrows stay beside a wide picture** held on an iPad upright, instead of sitting on its edges. (2026-10-28)
- **Details keeps "MODEL . v1" on one line** beside the picture on a tablet, and a model name with no spaces in it breaks instead of pushing "find more" out of the row. (2026-10-28)
- **The inbox and gift box panels fit on a short window, and their list scrolls (#97).** The panel was sized as if it opened near the top of the screen, but it opens under the header, so on a 1280 x 800 window the last rows sat below the bottom of the screen where nothing could scroll to them. It now takes the room under the header, and the list inside it scrolls. (2026-10-28)
- **The test run no longer opens a connection that leaves the machine (#98).** The browser-driven render harness serves the real gallery with a made-up key, and each page boot asked api.pixai.art for the account (and, on the refusal, retried it three times), the Control Panel's update check asked api.github.com, the LAN-address lookup opened a UDP socket toward 8.8.8.8, a viewer's More-like-this made pixeltable ask huggingface.co for the CLIP model, and the setup-file test's failing `pip` asked pypi.org about a package that does not exist. The harness now stands an unreachable PixAI, an offline release list and an unbuilt similarity index in front of those, `lan_ip` answers "no LAN" in every test (its own test drives it against a stand-in socket), and the pip test runs with `PIP_NO_INDEX`. `dev/tests/conftest.py` carries a suite-wide guard (`dev/tests/netguard.py`) that refuses any non-loopback connect or lookup, in every thread (the harness's server included), in each xdist worker and in the Python processes a test starts, and fails the test that made one, naming the address and the code that asked; a test truly about the network marks itself `@pytest.mark.network` (none does).

## [3.20.4] - 2026-10-27 — Upright

### Fixed
- **A generation's details and a model's details are read with the full request, so they no longer lean on a saved copy PixAI has stopped using.** Sync's fill-in-details step, `--backfill-full-meta`, `--sync-videos`, the delete preview's live check, the Lightbox's live reads, the last read when a generation finishes, the model-name fixer and the Runs reel's reuse of a model each asked PixAI for a generation's details or a model's details with a saved request. PixAI's own site no longer sends either saved copy, and its servers were still answering them from a cache, the same cache that turns the history feed down part of the time (on October 26 the saved model request was turned down on one read and answered on the retry); when that cache stops, each of those would have failed with "recapture the hash". They now ask with the full request, as the history feed and the published-artworks list do, and `TASK_DETAIL_HASH` and `MODEL_DETAIL_HASH` in `config.json` are no longer read (#91). (2026-10-26)
- **Chrome on iPhone: the gallery fits the screen again after you turn the phone back upright** (#75). After a turn from sideways, the two upright columns ran off the right edge until a reload or a page change. A live readout on an iPhone in Chrome showed every width right except the grid's own columns, which kept the sideways width split in two: the upright gallery's columns were allowed to grow to fit their pictures, and the pictures had just been laid out sideways. The upright columns now size from the screen alone, as the sideways ones always did. Confirmed on the owner's iPhone. Developers: `?turndebug` on the phone gallery shows the widths that matter after a turn. (2026-10-27)

## [3.20.3] - 2026-10-26 — Full Scene

### Fixed
- **Published artworks' titles, likes and tags refresh on every sweep.** The fifteen-minute sweep and `--sync-artworks` (Control Panel → Maintenance → Sync published-artwork metadata) read your published list with a saved request PixAI has turned down part of the time since late September (about half the sweeps on most days, nearly all of them on some), so a refresh landed only when a sweep happened to get through. They now ask PixAI with the full request, which needs no saved copy on PixAI's side, and never read view counts (reading them counts as a view) (#88). (2026-10-16)
- **When PixAI won't give the app your published artworks, the log says why, once,** instead of a bare "page 1 fetch failed" every fifteen minutes, and `--sync-artworks` ends with a plain error that names the reason. (2026-10-16)
- **When PixAI turns down your sign-in at the free-card check, Moonglade now says so, instead of "wait a moment and try again."** Waiting can't fix a refused sign-in, and the old words sent you to wait and retry; the check is now asked once, and the message says nothing was submitted or spent. With Mirror to PixAI on, it tells you to sign in at pixai.art and press **↻ Refresh session** on the Mirror to PixAI tile in the Control Panel; with it off, it names the API key in `config.json`. A check that fails for any other reason is still tried twice, with the same words as before. (2026-10-19)
- **Install Moonglade now finds a Python installed in a folder with an accented letter (such as a user name like José) even when the command window is set to UTF-8.** (2026-10-19)
- **A Loom shot keeps its own engine, channel, audio, language and prompt helper, and the price and every render use them (#90).** The Generate drawer kept the engine, the Normal or Private channel and the Video prompt helper only in the open drawer; nothing saved them on the shot. So the standing estimate, **Generate all** and a card's **Render** always priced and sent V4.0 Lite (setting all twenty shots to Tsubaki left the estimate where it was), and a drawer that had been closed and opened again came back as V4.0 Lite with every option off. Each pick is now saved on the shot: the estimate, **Generate all**, **Render** and the drawer's own button all use the shot's engine, channel and helper, a take remembers them, and **Reuse settings** puts the engine and helper back. A shot its engine can't send as it stands (a single frame in First & Last on V3.2) is refused on its card with **Nothing was sent.** A First Frame or First & Last shot never sends a cast or reference picture in place of a missing frame (picking V3.2 or V2.7 for a Multi-Reference shot of two cast pictures used to render from one portrait to the other); one with no frame of its own is refused the same way, as the drawer's own button refuses it. Reference videos on a Tsubaki engine are held back, as the drawer holds them: not sent and not deleted, and the question before the render names them. **Generate all** refuses a shot whose engine, channel or helper changed after you confirmed. On the phone, a shot's screen shows its engine (read-only) where it used to show a fixed "PixAI Motion v2" row, and the price preview follows the shot's engine, channel and helper. **Shots made before this have no engine saved, so each one still prices and renders V4.0 Lite, as it always did; the drawer now shows that instead of a leftover engine. Use these settings for every shot (below) sets a whole board in one press.** (2026-10-26)
- **The Generate drawer shows the selected shot's settings and pictures the moment the panel opens.** Opening the panel, or opening it again after closing it, showed a fresh drawer (V4.0 Lite, Normal, audio off, 5 s, First Frame, no reference picture) until you clicked a video-type button. It now fills from the shot as soon as it appears, and again when the shot's own pictures finish loading. Closing the panel with a prompt edit still pending saves the edit to the shot first, so nothing you typed is lost. (2026-10-26)
- **A shot's frames can no longer ride along to the next shot on an engine without Multi-Reference.** Opening a Multi-Reference shot on V3.2 or V2.7 switches the drawer to a frame mode, and the drawer was still holding the first and last frames of the shot before it, so a render could send those pictures instead of the shot's own. The drawer now empties its frames whenever a shot's own reference pictures land in Multi-Reference, so a render carries only that shot's pictures. This is in the gallery's Video tab as well as the Loom. (2026-10-26)

### Added
- **New shots copy the shot before them.** A shot added with **+ Add shot** starts with the engine, channel, audio and language, prompt helper, shot type and length of the nearest earlier shot on the board (it looks from the end of that act, then back through earlier acts, and skips a clip you imported); the first shot of a board starts with the defaults. **Send to The Loom → as shots** copies the engine, channel, audio, language and helper the same way, and still makes 5 s First Frame shots. **Duplicate** and **Split** keep a shot's settings too. Nothing is rendered or priced. (2026-10-26)
- **Use these settings for every shot.** A small button in the Generate drawer's ENGINE card (the Loom only) sets the drawer's engine, channel, audio and its language, and prompt helper on every shot in the storyboard after one question that says what it will do and how many shots it will leave as they are: imported clips, shots whose type the new engine doesn't offer, and Multi-Reference shots with more reference videos than the new engine takes. It never changes a shot's type, length, frames or references, and it sends and prices nothing; the estimate updates by itself. (2026-10-26)
- **The question before a paid render names the engine.** The ask before a card's **Render** or the drawer's **Generate video** says which engine the render is for, and the **Generate all** question lists the engines, with how many shots use each, when they differ. The ask before a card's **Render** and the **Generate all** question also say when a shot goes out without reference videos its engine can't take (the drawer shows that note itself). (2026-10-26)
- **Sync now, `--sync`, `--update`, `--count`, the probe, the video sync and the deleted-reconcile no longer stop at the first page of your history PixAI turns down.** They read the pages of your history with a saved request PixAI has been turning down now and then this month (about one read in five on one install on October 25; this month's site check found PixAI's own site no longer uses that saved copy at all), and any one refusal ended the run at that page. They now read the full request, which needs no saved copy on PixAI's side, as the Live Mirror's catch-up and the published-artworks sweep already do. A count reads 2,000 at a time (#89). Sync's later steps (filling in a picture's full details, model names) still use saved requests, as before. (2026-10-26)

## [3.20.2] - 2026-10-15 — First Light

### First start
- **A PC with no Python can get Moonglade going with one double-click.** A new file in the app's folder, **Install Moonglade**, does the first-time setup: it finds Python 3.10 or newer, installs one for your account only (no administrator) if there is none, installs the packages Moonglade needs, then opens Moonglade in your browser. It copes with a folder name that has spaces, brackets, an ampersand or an accented letter, and if you open it from inside the downloaded zip it tells you to extract the zip first. Windows may ask "Do you want to run this file?" for a downloaded file. (2026-10-15)
- **A first start installs what Moonglade needs.** If a package the app needs isn't installed, Moonglade Launcher names it and offers to install it with the Python that runs Moonglade, then starts; it used to stop with "Flask is required…" (#87). Saying No, or an install that fails, shows the exact command to paste. (2026-10-15)

### The move (from the 3.20 release gate, #79)
- **The move keeps more of what it used to set aside and delete.** An older art pack in the app folder that differs from the one in `local\` is kept in the safety copy instead of deleted; two `runs.db` files meeting at the first move are merged run by run; a library banner your install can't wear (it already wears another) is kept in `local\banners\`; a login file named by the login's plain name never replaces the live one because a copy tool gave it a newer time; an empty file (a save cut short) never replaces a real record just because it is newer; and a file named like a temp (`.part`, `.tmp`, `.lock`) goes into the safety copy before it is removed. (2026-10-15)
- **A damaged or empty file in `_moonglade\` no longer stops every start.** An empty file is read as empty and the older copy takes its place; a file saved with a byte order mark reads as it is; a line file with torn bytes is still merged; and the stop that remains for a really damaged file names the safety copy and says deleting the file lets the next start bring the older copy in. Prompt snippets and the setup key are saved through a temp file, so a write cut short can't damage them. (2026-10-15)
- **The first move of a big Loom folder no longer takes minutes.** It rewrote its whole journal twice for every file; it now writes it once per group of files, and a start cut short part-way is still finished by the next one. (2026-10-15)
- **When an older install and this one both set a Mark lost or Keep as is choice for the same picture, the later one wins** (the choice it replaces is kept in the safety copy), and an older install's skin is kept where this one never chose one. A merge made while another PC's server writes the same file is read again instead of written over it. (2026-10-15)
- **A start cut short while bringing in a banner no longer leaves it unworn,** and an older launcher's log that Windows won't let go of is added to once, not copied into `serve.log` again at every start. (2026-10-15)
- **Libraries on a network share or mapped drive are recognised,** a `local\settings.json` that belongs to another program no longer makes a library fail, and Moonglade's own `local` folder can't be chosen as the library. (2026-10-15)
- **A library folder that appears just after the start (a NAS waking up) is moved before it is served,** a record with a file time before 1980 no longer stops every start, a `config.json` saved as UTF-16 or with a byte order mark reads, and a lock Windows briefly refuses to delete is retried. (2026-10-15)
- **The command line's `--list-web-users` and `--add-web-user` work even while the library is still in an older layout,** and the sentence for a run that names its own library (`--out`) says how to move it from a server with no launcher: set `library_dir` and start once without the flag. (2026-10-15)
- **The launcher says why the server stopped this time, not an earlier start's reason,** bows out when the stored `--https` server is already running, and a port that is taken or can't be opened points at `port` in `local\settings.json` instead of flags the launcher can't pass. (2026-10-15)
- **The notice about Claude's tools and scheduled tasks stays until you press Fix it or dismiss it,** even if a tab left open from the update showed it first; it reads "still use" and "now use"; and the Claude tools report the app's own version. (2026-10-15)

### Fixed
- **Live Mirror: the catch-up no longer fails about once an hour.** When PixAI doesn't recognize the app's saved history request (it answers it most of the time), the catch-up reads the same page once more the long way and carries on; if PixAI stops accepting it altogether, the log says so once in plain words instead of on every sweep (#80). (2026-10-15)
- **The Loom doesn't offer Release in a tab reloaded while a render is still being sent.** The shot says it is still being sent to PixAI and checks again by itself a few times (the same read ↻ Check makes, which sends nothing); two tabs saving one board no longer bring back a render marker the other tab already finished (#86). (2026-10-15)
- **View batch: a picture opened from a batch shows its place in that batch, and Prev and Next stay inside it,** on the desktop and the phone (#81). A picture opened from an opened stack does the same. (2026-10-15)
- **Import takes a folder of more than 1,000 files.** It sends them in batches and imports every one; if the server ever leaves files out, the finished message says how many (#82). (2026-10-15)
- **Control Panel: closing the Panel or reloading while Stop or Restart waits for the server no longer loses the wait;** reopening picks it back up (#84). (2026-10-15)
- **Trash: Delete forever and Empty trash say how many of the files are the only copy** (PixAI no longer has them) before you type DELETE. (2026-10-15)
- **Zip export's "embed prompt" writes the model** (its name, else its id) into each file; it wrote an empty model every time (#83). (2026-10-15)
- **The Similar index jobs say they are heavy** and shouldn't run beside GPU- or RAM-heavy programs: in the command-line help, on the Control Panel's Top up Similar and Rebuild Similar, in the "Runs itself" schedule notes and on the wiki pages (#85). (2026-10-15)

### Under the hood
- For developers: the test tools (pytest, pytest-mock, pytest-cov, and pytest-xdist for the parallel runs) moved from `requirements.txt` to a new `requirements-dev.txt`, which includes `requirements.txt`; `requirements.txt` now holds only what the app needs at run time. `Install Moonglade.cmd` is the one script allowed at the install root beside the launcher, kept in CRLF by `.gitattributes`; `"Install Moonglade.cmd" --check` reports what it found without installing or starting anything. (2026-10-15)
- The dead credit-log reason filter is gone (`--credit-log-reason`, the unused argument on `list_credit_log`, the route's `?reason=` and its wiki row): PixAI's read never took a filter and nothing sent it. The phone app calls its tested background-read helper instead of repeating the check inline. (2026-10-15)
- `/api/loom/submit-status` says `sending: true` while a render's request is still running in the server, so a reloaded Loom can tell a live send from one that died with an earlier run; the release's own refusal is unchanged. The pack builder's help names `local/moonglade.mgpack`, and Troubleshooting covers a damaged `_moonglade` file, a start without `--out` and a `config.json` restored from before 3.20. (2026-10-15)

## [3.20.1] - 2026-10-08 — Clean Sweep

### Fixed
- **Control Panel, Branding: what you open while a role is still folding shut stays open.** A role's editor finishes closing at the end of its short fold, and that close used to shut an editor opened on another row in the meantime, and the "Go back to the default?" question if you clicked the default picture right after **Use this**. Each row's close now shuts only its own editor, and leaves a question asked during the fold. (2026-10-08)

### Under the hood
- For developers: the test suite runs in a fraction of the time. CI runs it as two jobs side by side (the browser render checks on their own runner), `dev/tools/ci_local.py` runs the same two halves at once on pytest-xdist workers, and test apps no longer start the scheduler, wait out the sign-in hold or hash the suite's own logins at full cost. pytest-xdist joins the developer packages. (2026-10-08)
- For developers: a review of every test removed the duplicate, dead and stale ones and repaired the checks that had stopped checking what they name. The unused app code that only those tests pinned went with them. (2026-10-08)
- For developers: the Loom's node tests can draw components (React and react-dom are Loom developer packages, at the gallery's versions, and `loom/test-support/render.mjs` renders a component from its source). A first set of tests that matched component source text now draws the component and checks what it shows. The few rules they read as text (the cost badge's verdict, the cloud delete's fallback confirm, the drawer's mode bars and its version-change mode reset) moved into small helpers the components call. (2026-10-08)

## [3.20.0] - 2026-10-08 — Moving Day

### Where your things live now
- **Your stuff lives with your library, in its `_moonglade` folder.** Each login's presets, snippets, saved views and settings are in `_moonglade\accounts`, the Loom's boards in `_moonglade\loom`, and your achievements and skin, the Runs, the job list, the schedule, the spend guards and the reports in `_moonglade\records`. The choices the app must never lose (what you marked lost, the `--organize` undo list, a curation import's undo) are in `_moonglade\decisions`. Point another PC at the library and all of it comes along. Your pictures, `catalog.db`, the month folders and the thumbnails stay where they are, and every scan of the library skips `_moonglade`. (2026-10-07)
- **This PC's things live in `local` beside the program:** `settings.json`, the Mirror's sign-in, the art pack, the shortcut icons (`local\icons`), any banner you wear that can't be drawn again (`local\banners`), the caches (`local\cache`) and both logs (`local\logs`). (2026-10-07)
- **`settings.json` replaces `serve.txt`.** Everything the app sets for you is kept in `local\settings.json`: the library folder, the port and LAN discovery, the **Mirror to PixAI** switch and your branding picks. The first start brings across what `serve.txt` and `config.json` held. Where they disagree it keeps what your old version was really using: a `--out`, `--port` or `--host` in `serve.txt` first, then the Control Panel's setting. Lasting launch switches (`--https`, `--skip-thumbs`, `--allow-port-reuse`, `-v`) carry on at every start; one-off ones (`--rebuild-thumbs`, `--open-browser`) are dropped, and the log says so. Then `serve.txt` is deleted. (2026-10-07)
- **`config.json` keeps only what you type by hand:** your PixAI key, the logins, `READ_ONLY` and the overrides. `READ_ONLY` stays there and still refuses every spend. The keys the Control Panel used to write into it move to `settings.json`. (2026-10-07)
- **The command line and the Claude tools open the Control Panel's library folder too,** as the gallery does. `--out` (or `MOONGLADE_OUT` for the Claude tools) still picks another one for that run. Neither ever moves a library's files: only the launcher (and the gallery it starts) brings a library into the new layout, and only the one this install uses. A command or the Claude tools pointed at a library still in an older Moonglade's layout stop with a plain sentence saying to open it once with its own launcher, so a library another, older install is still serving is never pulled out from under it. (2026-10-07)
- **A `settings.json` that can't be read stops the start and says so.** Moonglade won't guess which library to open, and won't write over the file. One saved with a byte order mark (as Notepad and PowerShell do) reads fine. (2026-10-07)

### The move
- **The first start after the update moves everything into its new home by itself.** On the same drive each file is moved in one step, so even the art pack takes no time. Across drives each file is copied, checked byte for byte (a database by its own integrity check), and only then is the old one deleted. Every step is written down first, so if a start is interrupted, the next one carries on from where it stopped. Caches aren't copied: they're made fresh in their new place and the old ones are deleted. Going back to an earlier version after this update isn't supported: an earlier version looks for your records and settings in their old places, so it won't find them and starts as if it were new. (2026-10-07)
- **Where two copies of a file meet, nothing is lost.** Records and job lists are merged, two copies of a log become one with the older lines first, and anything else keeps the copy that was really changed last (a copy keeps its file's own time) and sets the other aside. (2026-10-07)
- **You never delete anything yourself.** Before any start moves anything, the app puts a zip of the small files it is about to move in a safety copy (never your pictures, the catalog or the art pack). Anything it can't sort out is set aside beside that zip. After five clean starts the app deletes both. (A Loom board or cast list an older install wrote that can't be merged is never set aside: it is kept in the Loom under a name of its own.) A start counts once the gallery has run for ten minutes, or was stopped from the Control Panel; the start that did the moving, or set anything aside, doesn't count. (2026-10-07)
- **Each login's files move into that login's own folder,** including the logins of another install that shares the library. A login's files are deleted only when you remove that login (the **Users** tab, or `--remove-web-user`). Files from before logins had their own keys go to the login they belong to; one that matches no login stays where it is, and the log names it. The old shared presets are copied into each login that has none of its own, another install's logins on the library included; with no login yet, they wait for the first one. Updates are supported from 3.10 onward. (2026-10-07)
- **An older Moonglade still using the library stops the start,** at the first move and at any start after it. While it still has its old log open, or if it writes to the library's old places after the move (even after a first start that stopped part-way), Moonglade stops and says so rather than move its records out from under it. Stop that one with **Stop server** in its Control Panel (closing its browser tab doesn't stop it) and start again, and the move brings in what it wrote. Moonglade can see it only when both installs run on Windows and open the same folder (a shared folder or a NAS share). If either runs on Linux or macOS, or OneDrive, Dropbox or another sync tool keeps the library in step between PCs (a separate copy on each PC), close every older install on the library yourself before the first start. (2026-10-07)
- **The app's own dead files go too:** the old desktop app's `pixai_gui_settings.json`, an empty stray `catalog.db` beside the program, the library's old `branding` folder and `branding.json`, and the legacy `catalog.csv` (the gallery's **Download catalog (CSV)** makes a fresh one). Each goes into the safety copy first. (2026-10-07)
- **The log says what moved.** `local\logs\moonglade.log` has one line for each file the move moved, merged, set aside or removed, and says when the program's folder and the library are tidy. (2026-10-07)
- **A file Windows holds for a moment no longer stops the start.** A file marked read-only is cleared before it is deleted, a short hold (OneDrive, a virus scan, the search indexer) is waited out, and when a start does stop, it says why (in use, read-only, the disk is full) and what to do. A library you can only read still opens when there's nothing in it to move. (2026-10-07)

### The launcher and the command lines
- **The launcher is now `Moonglade Launcher`** (it was `Serve Gallery`). It's the one Python file left beside the program, and every shortcut the app makes points at it, with its icon in `local\icons`. (2026-10-07)
- **A second double-click only opens the browser.** The launcher looks for a gallery already running before it does anything else, so it never moves files under one that is. (2026-10-07)
- **When the gallery can't start, the launcher says why** in a message box, with the reason from `serve.log`, instead of opening the browser on a dead page. (2026-10-07)
- **After updating from 3.19 or older, the app closes once the update is in.** The launcher that was running can't find the files it used to start. Double-click **Moonglade Launcher** in the install folder once. That start re-points your Desktop and Start-menu shortcuts (their target and their icon), and from then on they work as before. (2026-10-07)
- **The new command lines.** From the app's folder, `python -m moonglade` (for example `python -m moonglade --sync`). From any other folder, such as a scheduled task, name the code folder: `python "C:\path\to\app\moonglade" --sync`. The web server is `python -m moonglade.gallery`, though the launcher is still the everyday way to start it. The Claude tools run as `python -m moonglade.mcp_server` with `PYTHONPATH` set to the app's folder (add `-P` before `-m` on Python 3.11 or later). The old `python moonglade_backup.py` lines are gone, and so is every other Python file beside the program. The README, the wiki, the help text and **Copy as CLI** in a run's **Inspect** all say it the new way. (2026-10-07)
- **One click fixes what still names the old files.** When the app starts it looks for a Windows Task Scheduler job, a Claude tools registration or a shortcut that still runs the old files. If it finds one, the notice in the corner offers **Fix it** (or **Fix them**): each is rewritten to the new command line, and the notice says what it fixed and what it couldn't (a task that runs with a saved Windows password, say, which only you can enter). A task or a shortcut is copied into the safety copy first. A Claude config is never copied into the program's folder (it can hold keys): a copy is kept beside it until the rewrite reads back, and a change Claude makes at the same moment is kept. Only a tab on the machine running Moonglade sees the notice. (2026-10-07)
- **The Claude tools fix asks the registration's own Python first.** It writes `-P` only for Python 3.11 or later, says **Fixed** only once the config reads back with the new command, and then asks you to restart Claude. A registration that runs the tools through another program (such as `uv run`), whose Python can't run them, or that names the old file without saying which folder it starts in, is left as it is, and the notice gives the command line to use. (2026-10-07)
- **The launcher re-points only shortcuts that start the old launcher.** A shortcut whose only fault is its icon is offered in the notice instead, and then only its icon changes. A shortcut Windows won't let you change isn't tried again at every start. (2026-10-07)
- **On Linux and macOS, edit your service scripts by hand.** A systemd unit, launchd job or cron line that starts `moonglade_gallery.py` or `moonglade_backup.py` needs the new command line; the fixer only looks at Windows and the Claude configs. (2026-10-07)
- **The library folder can't be the program's own folder.** The Control Panel's library field refuses the install folder, or any folder holding a Moonglade program (its code, its `local` folder or its launcher), with a plain reason, and writes nothing. (2026-10-07)
- **The Claude tools keep their log lines out of Claude's stream.** A warning (the move's, the catalog's, a crashed thread's) goes to the log file and to stderr only, so it can no longer arrive as a line that isn't JSON. (2026-10-07)
- **The Desktop shortcut button works in a folder whose name has a curly quote,** and a folder name can no longer run anything: the shortcut is written by the same fixed script the one-click fix uses. (2026-10-07)

### Under the hood
- The art pack's manifest moved with the code, to `moonglade/manifest.json`. A pack still called `moonglade.dat` is renamed by itself, and an old `moonglade.dat` beside a pack that works is removed by the app. (2026-10-07)
- The schedule is written whole, so a crash mid-save can't leave it half-written, and the library check's reports are kept with the other records. (2026-10-07)
- For developers: the test suite, the tools, `pytest.ini`, `CONTEXT.md` and `ROADMAP.md` moved into a `dev` folder. Run the suite from the repo root with `python -m pytest -q dev/tests`. (2026-10-07)

## [3.19.0] - 2026-10-05 — Clearing the Ground

### Groundwork for the folder tidy
- **`serve.log` no longer grows forever.** When the launcher (`Serve Gallery`) starts and the log is over 1 MB, it moves it to `serve.log.1` (the older ones become `.2` and `.3`; the oldest is deleted) and starts a fresh one. A Restart from the Control Panel keeps writing to the same log. (2026-10-04)
- Behind the scenes, every file the app keeps in its own folder (`config.json`, the art pack, `branding.json`, `serve.log`, the wiki, the built pages and the rest) is now found through one place in the code, ready for the next release's tidy. Nothing moved, and nothing you see changes. (2026-10-04)

### Tidier code
- **`--delete-task` is gone.** It was deprecated on 2026-09-06. To delete from your PixAI account, use the gallery's **Delete from PixAI** (on one image's own page, or from the **Actions** dropdown for a selection): its `READ_ONLY` refusal, localhost-only rule and typed `DELETE` are unchanged. A script that still passes `--delete-task`, or the `--yes` that only it used, now stops with an "unrecognized arguments" error and deletes nothing. The Deleting and Trust & Safety wiki pages say so.
- **The old browser-cookie reader is gone.** The Mirror signs in through the JWT reader as before, off the token your browser keeps in its localStorage, and `--mirror-check` works the same.

## [3.18.0] - 2026-10-04 — Travelling Light

### Art pack v7
- **The art pack's file is now `moonglade.mgpack`.** An install that still has the old `moonglade.dat` renames it by itself, with its version note, the next time the app starts, so a pack that is already current is never downloaded again; when the new pack is newer, the usual checked download then replaces it in place, leaving one file. If both files are there, the old one is left untouched, and About says an old `moonglade.dat` is still beside the pack and is safe to delete. (2026-10-04)
- **On Windows, Explorer shows the pack's type as "Moonglade art pack", with the app's icon.** The app sets this for your own Windows account when it starts, and only rewrites what has changed; nothing machine-wide. The pack isn't meant to be opened; the app reads it by itself (double-click one and Windows asks which app to use). (2026-10-04)
- **The pack's animations are smaller.** Every animation in it (the mascots, the animated badges, the marks and the sign-in companion) is 360 px tall and plays every second frame over the same time, so the pack is 438 MB instead of 827 MB. The badge pictures keep their full colour. (2026-10-04)
- **Animated badges without a gray square.** Some animated badges' source art had a flat gray background, which showed as a square behind the medallion once the smaller animations played on a phone. In the new pack they carry real transparency, keeping their glow and any motion past the ring. (2026-10-04)
- **Broken files: the repair no longer trips over Windows.** When one repair finished its report at the same moment another started, Windows could briefly refuse the report's lock file and the second repair stopped without updating the list. It now waits and tries again. (2026-10-04)
- **The login companion's role in Branding takes art from 360 px tall**, the size of the pack's own sign-in animation now. (2026-10-04)
- **The Activity tracker's spinner loses its red fringe.** The old spinner had a red ring outside its gold rim; pack v7 carries a cleaned copy. (2026-10-04)

### Under the hood
- The old `/api/next/...` paths are gone. The app reads `/api/library`, `/api/detail/<id>` and `/api/history`, which have answered since 3.17.0, so nothing you see changes; a page left open since before 3.17.0 needs a reload. (2026-10-04)

## [3.17.0] - 2026-10-04 — Mail Call

### The pickers' Saved tab
- **Saved replaces Bookmarked in the model and LoRA pickers.** Bookmarked read PixAI's old bookmarks list, which has taken no new save since mid-August; Saved reads the list pixai.art's own Save button adds to, newest saved first, so a save made on their site shows up. On the desktop a narrow list beside it holds your named sets from PixAI, counting only models (or only LoRAs), and a narrower picker opens the same list from Saved ▾. The line above counts what is there and how many saved models PixAI no longer has, LoRAs filter by base, and a list that fails to load says so with Retry instead of looking empty. Opening it only reads. (2026-10-03)
- **Old bookmarks that never reached Saved show after it, tagged old.** The count line adds "M old", and Show old bookmarks at the end of the list hides them for your account. (2026-10-03)
- **⊕ Save on every model and LoRA card saves it to PixAI.** It adds the model to your Saved the way pixai.art's own Save does, then asks PixAI whether it landed: the card reads ✓ Saved only when PixAI says so, and a refusal stays ⊕ Save with the reason underneath. One tap sends once and is never re-sent; ✓ Saved opens the menu and never unsaves. Read-only mode dims it and says why. (2026-10-03)
- **▾ on a card opens Keep this model.** ★ Quick-pick (this app's own) comes first, then Saved and your PixAI sets to tick or untick, + New set and Open on PixAI ↗. The ☆ in the card's corner is gone: quick-pick moved into this menu, a small ★ shows it on the card, and the quick-pick rows above the prompt are unchanged. Saved models PixAI no longer makes available, in the count's "not available" list, can be taken out of Saved the same way, and only while PixAI still lists them so. (2026-10-03)
- **The phone's Model/LoRA sheet has Saved too.** Its row reads Market | Saved ▾ | Mine, and tapping Saved ▾ again opens your sets as a small sheet. Cards keep ⊕ Save | ▾ at thumb size, and ▾ or a long-press on a card opens Keep this model as a sheet. (2026-10-03)
- **Recipe sets can be opened and ticked.** Since recipe Sets shipped, opening a set, or ticking one under Save to a recipe set, stopped at "That isn't a valid id" before anything reached PixAI: PixAI's set ids are a different shape from recipe ids, and the app checked them with the recipe rule. They are accepted now. (#78) (2026-10-03)

### Phone paging and the Home Screen nudge
- **On the phone, a long-press on ▦ or ▭ opens a Layout and Paging sheet.** Layout is Grid or Feed, as the keys already were; Paging is **Pages** (the default, ‹ Prev · Next › as before) or **Continuous**. A tap on a key still only switches the layout. The choice is kept on that phone, and the same **Library paging** row is the first setting on the Control screen, right under At a glance with Data saver beside it. A small dot under the keys shows the gesture until you find the choice, by the long-press or by a tap on Control's row. (2026-10-04)
- **Continuous paging on the phone loads as you scroll.** The next 100 pictures load by themselves as you near the end and stack under the ones you have; the pill row shows "300 of 3,240" instead of a pager. The foot of the list shows a small spinner while a page loads, "Couldn't load more. Retry" if one fails (it never retries by itself; Retry asks once), and "That's all 3,240." at the end. Under Data saver on a metered connection it loads 50 at a time. A finished generation does not reload the list under you; a pull does. (2026-10-03)
- **In Continuous, a pull keeps what you had loaded.** Pull to refresh at the top runs Sync now, then puts the new pictures above the "N new since" line and keeps every page already loaded; the count grows by the new ones. The line stays where it is in the stacked list, and ↑ Newest scrolls back to the top without unloading anything. (2026-10-03)
- **A long Continuous list stays light on the phone.** At most five lots of 100 pictures are drawn at once around where you are; the rest keep exactly their height, so nothing jumps, and are drawn again when you scroll back. The full-screen viewer's ‹ › carry on past the last loaded picture, loading the next lot, and closing the viewer brings the list back to the picture you were on. (2026-10-03)
- **On the phone, a second long-press selects a run of pictures.** While selecting, long-press another picture and everything between the last one you ticked and it is selected, by its place in the library, even across pages not loaded; a card says how many are not loaded yet, and Actions waits until they are looked up, so every confirm counts all of them. In Continuous the select bar adds "All loaded (L)", ticks stay as more pages load, and a filter change clears the selection with a 10-second Undo. (2026-10-03)
- **After you sign in on a phone, a one-time line suggests adding the app to the Home Screen.** "Add to Home Screen for full screen ›" sits under the gallery's buttons, only on a phone browser that can add it and has not (iPhone Safari, or Android when the browser offers to install it). On an iPhone its tap points a small bubble at Safari's Share button; on Android it opens the browser's own install prompt; anywhere else nothing shows. ✕ hides it on that phone for good. The Control Panel's QR code stays just the address. (2026-10-03)

### Inbox, gifts and the current event
- **Your PixAI inbox has its own button, a mailbox.** Left of the credits chip, the Inbox button carries a lavender badge of the notifications you haven't read and opens a panel: kind tabs (All, Comments, Likes, Follows, PixAI), one card per work of yours ("♥ +12 · ❝ 2 new" with the newest comment quoted), then followers, contests and news. Opening a row marks it read on PixAI, one write per open; opening the panel, scrolling and new arrivals mark nothing, and read-only mode marks nothing at all. (2026-10-04)
- **The 🎁 gift box beside it is for rewards only.** Its badge counts the gifts waiting, and its own panel holds PixAI's live events, the free cards about to expire (in peach) and your gifts, or "Nothing waiting" when there are none. Opening one panel closes the other, and opening the gift box writes nothing. Each panel shows its button's picture, large, in its top-right corner (the phone's two sheets too). (2026-10-04)
- **New notifications arrive live.** PixAI's own push bumps the ✉ badge as it lands, and a new comment raises a notice with Later and Open thread. (2026-10-03)
- **Gifts can be claimed in the app.** A gift PixAI sends you shows what it holds, the account and its expiry before you press Claim; one attempt, then the app reads it back. Credit-pack bonuses open PixAI. Event-gift rows in the credit ledger show the gift icon. (2026-10-03)
- **On the phone, Inbox and Gift box lead the Menu.** The Menu button carries the badge (unread plus waiting gifts); Inbox and Gift box open full-height sheets, gifts live only in Gift box (the Inbox sheet has no Gifts tab), and the Gift box row shows the soonest card expiry in peach. The phone's header is unchanged. (2026-10-04)
- **Comments on your published work, in Details.** A published picture's comments are read live when you scroll to them (desktop and phone), with replies folded under each comment and your own marked "you"; they are kept five minutes in memory and never saved. (2026-10-03)
- **Reply to a comment on your own work.** Send asks once, quoting your text and naming the account, the person and the work; Post publicly sends it once, and the app reads the thread back before it says Posted. A reply you just posted can be deleted the same careful way. (2026-10-03)
- **PixAI's current event, one press away.** The gift box shows the events PixAI is running as banner cards that open PixAI's page, one per row across the panel at the banner's own shape, with the event's name in a readable strip underneath rather than on the picture (the phone's Gift box the same); the app never checks in or claims. (#69) (2026-10-04)
- **The credit ledger's reason chips show as known again.** The Control Panel's PixAI account → Credit ledger drew every reason chip in its "unknown" style, because the app's list of known reasons was spelled differently from what PixAI sends. (2026-10-04)
- **Free cards about to expire say so.** When a free card you hold expires within three days, the credits chip's CARDS half gets a thin peach underline and its hover lists them first, one line per kind ("5 Tsubaki.3 expire Oct 6 · in 3 days"). (#69) (2026-10-03)
- **Mark all read in the Inbox.** The ⋯ in the panel's title row marks everything unread on the tab you are on as read, with one write to PixAI, then reads the count back. Read-only mode marks nothing. (2026-10-03)
- **A generation PixAI's inbox names shows up in Activity.** A finished generation the inbox reports that Activity never saw is added as a done row marked as PixAI's, and a job Activity holds as failed or stalled that PixAI says finished carries a "PixAI says: done" line. Nothing is sent to PixAI. (2026-10-03)
- **Details opened from an inbox row lands at the comments,** and at the quoted comment when the row quotes one. (2026-10-03)

### Goal-tile art
- **Basic training's four goal tiles have pictures.** Step 1 now shows Character, Art style, Outfit and Something else as four square picture tiles in a row, each with its name in a strip underneath (hover for its description), where a glyph stood in since 3.15.0; on the phone each goal's row has a 44 px picture beside its name and description. A tile paints its colour at once with a soft sheen while the picture loads, and stays a flat colour, with no symbol, if it can't. The pictures ship inside the app; an art pack that carries its own wins when installed. (#61) (2026-10-03)

### Branding roles
- **The Branding tab has a Roles section.** Four rows, in the order you meet them: the login companion, the job tracker's mascots, the reward icons and the power poses. Each shows its art and a **Change** button that opens a drop zone (a file from your disk, or a picture from your gallery). Your picture is checked on the spot against the rules for that image, with a live tick or cross for each: its format, a transparent background, a shape between square and the art it replaces (give or take 8 %), and a minimum size (the login companion may be an animated WebP, like the one it replaces). One that breaks a rule is refused in plain words naming the rule and what the picture measured, with nothing uploaded; the server checks it again, and the app's own art always passes its own rules. A picture you've changed shows the app's own art dimmed beside yours, and tapping it asks once before putting the default back: only your file is removed, the art pack is never touched. If your file ever stops being readable, the app shows the default and the row says so. On the phone the same Roles open a screen per role, with just two buttons, Choose photo and Use default: a photo that passes every check is used at once, and one that doesn't shows what failed and changes nothing. (2026-10-03)

### Broken files
- **Health lists the broken files the integrity check found, and fixes them one at a time.** A **Broken files** section under Health's tiles (absent on a clean library) shows each missing, empty, cut-short ("suspect") or thumbnail-less picture with its pill — RECOVERABLE, SUSPECT, or LOST for one PixAI no longer has (with ARCHIVE and the date it went) — and only the fix that applies: **Re-download** (one attempt; the new copy must check out before it replaces the broken one) or **Rebuild** (the thumbnail, made here). **Mark lost** and **Keep as is** are a local note with a 10-second Undo. Nothing is deleted, and a picture PixAI no longer has is never re-downloaded. A missing file is listed under All, reads "missing · <path>", and goes back only to the catalog's own path inside the library. The problem tiles (Missing files opens it at All) and the Control Panel's Verify row ("N broken · Review ▸") open the list. (2026-10-03)
- **Fix all recoverable, in one go.** The Broken files list's **Fix all recoverable (N)** asks once — the re-downloads with their size, the thumbnails rebuilt here, the lost files left alone, "Nothing is deleted.", and a metered-connection line under Data saver — then shows "n / N fixed" with the moon and a **Stop**, the bytes of the file coming down, and a line in Activity you can close Health behind. It ends with a note of the counts and re-measures Health's tiles. `READ_ONLY` leaves only the thumbnail rebuilds. (2026-10-03)
- **Broken files on the phone.** Collection Health's problem tiles turn peach and, with a new "Broken files ›" row, open a Broken files screen: sideways chips, 64 px rows, a sheet per row (Re-download or Rebuild, Open details, Mark lost; Keep as is on a LOST row), and a Fix all recoverable that stays at the foot and confirms in a sheet. Progress shows at the top of the screen and in the Activity sheet; Control's Verify row says "N broken · Review ▸". (2026-10-03)

### Under the hood
- The app's library, details and history reads have plain names: `/api/library`, `/api/detail/<id>` and `/api/history`, instead of `/api/next/...` after the app's pilot codename. Nothing you see changes. The old paths still answer for one release, so a page left open from before an update keeps working. (2026-10-03)

## [3.16.0] - 2026-10-03 — Keeping Watch

### From the owner's walk (2026-10-03)

- **The Lightbox edit bar runs at High Priority.** PixAI's free Turbo lane was not starting picture edits, while the same edits at High Priority on PixAI's own site ran at once. The bar now always sends at High Priority; a free card covers it when you have one, otherwise the cost shows in the bar before you send, worked out from the same request. The Generate dock and the Loom keep their own High priority box, off by default. (2026-10-03)
- **The Lightbox edit bar sends the request PixAI's own site sends for the same edit.** It used the size tier's area (a 1280 × 768 picture went out as 1824 × 1088); it now sends the picture's own size (on the model's 16 px steps) whenever PixAI's own site would: at most 2,048 pixels a side and no bigger in area than the size tier's own. A bigger picture, an upscale say, still goes out at the Auto size. A context-image run, from the bar or the dock, also carries the empty `controlNets` list the site sends and leaves out the picture count when it is one, as the site does. The price shown is worked out from the same request. (2026-10-03)
- **A picture's record on a phone held sideways scrolls as one.** The record's buttons (Remix, Send to Video, Edit prompt, Filter by model, View batch, Suggest prompt) were pinned to the bottom of the side panel, where on a short sideways screen they took about half the height and the details scrolled in a small window and slid up under them. Sideways they now sit after the details and scroll with everything else; upright nothing changes. (2026-10-03)
- **The phone viewer's buttons wrap onto lines instead of scrolling sideways.** The row under the picture (Edit, To Video, Similar, Upscale, Details, Make a recipe, Enter contest, Slideshow) scrolled sideways with its scrollbar drawn across the buttons. Upright it now wraps onto two or three centred lines with even gaps, every button is at least 44 px tall to tap, and nothing scrolls sideways. Sideways the actions stay the rail's column. (2026-10-03)
- **On the phone, turning back upright puts the gallery back to two columns.** After the phone had been held sideways, the upright gallery could keep the sideways column count, with a column hanging off the right edge and the page scrolling sideways. The phone now reads the turn again once it has settled, an upright phone is held to two columns whatever was read last, and the gallery never scrolls sideways. (2026-10-03)
- **On the phone, "↑ Newest" no longer covers the pager.** At the bottom of the gallery the floating button sat on the "‹ Prev · Page 1 of 380 · 37,917 matches · Next ›" row and hid its middle, upright and sideways. It now steps aside while that row is on screen. (2026-10-03)
- **The desktop Lightbox's count is your real place in the library.** Its top bar read "1 / 100" and "OF 100" side by side — counted inside the page on screen, with the total twice. It now reads your place among everything your search and filters match and that total once ("101 OF 3,240"), as the phone viewer does. (#74) (2026-10-03)
- **The Lightbox's edit bar opens from ✎ Edit, below the picture.** The "Describe your edits…" bar no longer sits over the foot of every still. The Lightbox's **✎ Edit** (or **E**) opens it under the picture, which moves up to make room, and ✎ Edit again or **Esc** closes it; the bar ends in a **More options in the Edit drawer ↗** link to the Edit tab, and a video's ✎ Edit still opens the Edit tab. The phone's ✎ Edit opens the same bar right under the picture. What the bar sends, its price and its confirm are unchanged. (2026-10-03)
- **The Edit card's newest model is called by its PixAI name, PixAI Edit (v4.0)** — the latest version of PixAI's general Edit model (it is not Edit Pro, and not Tsubaki.3). It was "Edit v4.0"; nothing else about it changes, and the pictures it makes are filed under the new name. (2026-10-03)
- **The search operators live in the search box now.** Click into the search field and its suggestion list shows an **Operators** group (`ar:tall`, `ar:wide`, `ar:square`, `★4+`, `keeper`, `-reject`, `type:video`, `type:loom`); picking one adds it to the search and runs it, picking it again takes it out. The row of operator chips at the end of the **⚲ Filters** tray is gone. (2026-10-03)

### Docs and help text

- **The command help and the wiki's command pages now match what ships.** `--width`, `--height`, `--steps`, `--cfg` and `--seed` finally say what they do and their defaults; `--confirm` lists every command it gates (`--reference-video`, `--edit-image` and `--claim` too); `--duration` lists 5, 6, 10 and 15 with the per-engine limits; `--ref-audio` says it takes a media id only; and `--mode` says what happens to a mode a model doesn't offer. The wiki corrects the Hires denoising steps default (20, not 26), says plainly that a command typed in a terminal does not read the library-folder setting (add `--out`), documents `--account`, `--cards`, `--claims`, `--claim`, `--mirror-check`, `--rebuild-thumbs`, `--sync-similar` and `--rebuild-similar`, lists every option of the gallery server (`--allow-port-reuse`, `--skip-thumbs`, `--open-browser`, `-v`), and notes that Duplicate Review's move and undo are refused under `READ_ONLY`. (2026-10-02)
- **`--delete-task` is deprecated and goes in the next minor release.** It still works, still prints its own notice, and its help and the Deleting and Trust & Safety pages now say when it goes; the gallery's **Delete from PixAI** is the way to delete. (2026-10-02)

### The phone

- **The phone's "14 of 3,240" is your real place in the library.** A picture's record and the full-screen viewer used to count only the page on screen ("14 of 100", however many pictures matched); they now count through everything your search and filters match, the same walk the ‹ and › buttons step through. (2026-10-02)
- **The desktop picture page's "14 of 3,240" is your real place in the library too.** Its header counted only the page on screen ("14 of 100"); it now counts through everything your search and filters match, the same walk Prev and Next step through. (2026-10-02)
- **View batch shows on the phone's picture record.** The chip only appeared for pictures filed in an old batch folder, so on a library that has been organized it never showed. It now shows for any picture that came from a generation, as it does on the desktop. (2026-10-02)
- **The phone's Print sheet shows the pictures.** Each card in the contact sheet list drew an empty gradient box where its thumbnail belongs; it now shows the frame's own thumbnail (the small Data saver size while Data saver is on), loading as you scroll. (2026-10-02)

### The Loom

- **A storyboard that won't read now says which one.** The music bed's unused-file line used to vanish without a word when any storyboard's file was torn; it now names each such storyboard, when it was saved and where its file is (under `loom/kv/` in your library), and still removes nothing until the file reads again or is gone. (2026-10-02)
- **The two-tab message says what was undone.** When a storyboard saved in another tab overrides this one, the message used to say only that your takes were kept, while a split you had just made here was quietly undone. It now names it ("Your split of A·01 was undone because the board changed in another tab"), says which shots or acts the other tab deleted (they stay deleted), and where a shot kept for its new take went when its act was deleted; a kept shot is no longer described as a take-number change. (2026-10-02)
- **The continuity ribbon closes on the real last frame.** When a take's clip length had never been recorded, the ribbon took the closing frame at the shot's planned length, which is not the last frame when the clip runs a little longer. It now asks for the clip's true last frame, read from the file. A new take also records its real length when the finished render's length came back blank (it is measured once from the downloaded clip). (2026-10-02)
- A take whose clip length was saved as 0 now counts as unknown everywhere, as a length that was never reported already did: the continuity ribbon, a splice and Re-anchor no longer treat it as a clip that ends on its first frame, and the next change you make to that shot saves it as unknown. (2026-10-02)
- Under the hood: the Loom's credit line reads your account once after a run of shot clicks instead of on every click (each read asks PixAI three questions); a render or generation that spends still updates it at once. (2026-10-02)
- **Frames spliced before 3.15.0 draw again.** They had no thumbnail on this machine, so the shot card, Deep Focus and the drawer's frame box showed a broken picture. Opening a storyboard now fetches each missing one from PixAI once (a read only); a frame PixAI no longer has says "Frame not on this machine. Splice again." instead. (2026-10-02)

### Library safety

- Fixed: while another program (a running sync) holds the catalog locked, the gallery no longer re-tries its start-up schema check on every page and request, each one waiting up to five seconds. After a locked attempt it waits ten seconds before trying again, and requests that queued behind the locked attempt go straight through instead of each waiting their own turn. (#58) (2026-10-02)
- **Pictures PixAI no longer has are badged, and a delete names them before it takes them.** A picture whose task has left your PixAI history (as of the last check) or that PixAI dropped on its own wears **ARCHIVE** in the card's corner pill (hover: "Deleted on PixAI. This is the only copy."), and its detail page says so under More details. The selection's **Delete locally** and Duplicate Review take them with the rest, but say so first ("3 of these are the only copy — PixAI no longer has them."); the Trash's **Restore**, or Duplicate Review's **Undo**, brings one back with its catalog row. A picture's own page asks in the same words before it removes one. (#66) (2026-10-03)
- **Verify library integrity.** A read-only check, from **Control Panel → Check — read-only → Verify library integrity** or `--verify-library` (`--verify-deep` adds the end-of-file checks), lists every catalogued file that is missing, empty, cut short (marked *suspect*, never "corrupt"), or has a missing or empty thumbnail, plus files and thumbnails with no catalog row, one line each in `integrity_report.csv`. It changes nothing. Health gains three tiles: **Zero-byte files**, **Missing thumbs** and **Last verified**; the numbers it already showed keep their meaning. A broken picture PixAI no longer has is marked not recoverable. (2026-10-02)
- **Back up your curation.** **Control Panel → ⬇ Download curation (JSON)**, or `--export-curation`, saves your ratings, collections and their order, smart collections, tags, keeper/reject marks and notes as one file keyed by media id. `--import-curation FILE` puts them back into a catalog rebuilt from a fresh pull: a dry run unless `--apply`, fill-only unless `--curation-overwrite`, pictures the catalog does not have are listed rather than invented, and the state before the import is saved first so it can be undone. (2026-10-02)

### Security, sign-out and honor counts

- Under the hood: saving a view, a prompt snippet or a banked Toolbox preset now carries the page's own security token, like every other per-account write; a page left open from before a sign-in says to reload instead. A new test lists every other state-changing route that does not check the token yet, for the coming security review, and fails on any new one. (2026-10-02)
- **Log Out signs out only the device you press it on** (#70). Your other devices stay signed in. To sign out every device — a lost phone — change your password in Control Panel → Users, which signs out everything but the device you changed it from. (2026-10-02)
- **Honors count what you actually made.** Edits, the LoRA honors, LoRAs trained, the run of days you generate, deleted pictures and jobs at once now count from evidence — your library's own records of what you made in the app, the training runs PixAI reports finished, each deleted picture once — instead of from button presses a page could repeat. The first load after updating may unlock a few honors you had already reached. (2026-10-02)

### PixAI drift (2026-10-02 probes)

- **Edit Pro (v2.0) is in the Edit card**, right after Edit Pro: PixAI's newer version of Edit Pro, with up to ten images, 1K / 2K, low / medium / high, and the same price. Edit Pro stays the card's default. (#67) (2026-10-02)
- **Expired free cards no longer read as used.** The card history on the PixAI account screen now says "expired" or "revoked" for a card that ran out or was taken back, with no task beside it, instead of "consumed"; the lifetime card roster counts expiries too. (#68) (2026-10-02)
- **Live Mirror recovers from PixAI's dropped connections at once.** PixAI ends live connections from its side now and then; after a connection that had been healthy, the app now reconnects within a second instead of waiting up to a minute, and every reconnect reads back what finished during the gap instead of sometimes leaving it for the next sweep five minutes later. The log says how each connection ended and how long the app really waits. (#60) (2026-10-02)
- **Mirror to PixAI renews its session in the background.** PixAI's web session now lasts a week from each renewal, and the app used to renew it only when you generated or pressed Connect, so a quiet week let it lapse. The running app now renews it every few days by itself (never while the mirror is off or `READ_ONLY` is set). The tile's ring shows how much of the session's own week is left, stays green through the normal renewal, and turns peach only when a renewal actually failed or is blocked. (#71) (2026-10-02)

## [3.15.0] - 2026-10-01 — The Reading Room

- **On a phone or tablet, the bottom row of buttons is always within reach.** In the Lightbox with a long prompt open, on the image details screen, and in the sheets that slide up from the bottom, the last row of buttons could sit just past the end of the scroll — under the browser's own toolbar — where no amount of scrolling reached it. Every full-screen phone view now sizes itself to the part of the screen you can actually see, the Lightbox's lower panel scrolls with its action row pinned to the bottom, sheets are capped to the visible height with their buttons pinned to their foot, and everything leaves room for the home bar. (2026-09-28)
- Panels, menus, sheets and celebrations now stack in three fixed layers — page, overlays, celebrations — so a menu or dialog can no longer end up behind something it should sit in front of. Nothing moves on screen. (2026-09-28)
- On desktop, the update notice no longer covers the top of an image's details page, where it sat over the Back to Gallery button. The details page now starts below the notice and still ends at the bottom of the window. (2026-09-28)
- Under the hood: the installed app's manifest now says it can turn to landscape, instead of leaving that unsaid for a later edit to lock. (2026-09-28)
- Under the hood: a per-account settings store (one file per sign-in account, read and written through `/api/account/prefs`) for the features coming next that remember things per account. Nothing uses it yet. (2026-09-28)
- **Tsubaki.3 in the Generate dock and on the phone's Create screen.** The model's first panel is now Model & inputs: Pro and Ultra rows from your account's live profile list (Ultra dims under a Members tag if you are not one), and a LoRAs | Context images switch that asks once before it sets anything aside. Up to the live maximum of context images (from history, gallery or upload) are numbered in order, so `@image1` in the prompt means the first. The Frame row offers Portrait | Landscape over the full ratio set, Auto first on the Context side, with the size line showing exactly what is sent. A **Creativity** step (As written, Light touch, Embellished) replaces the old prompt-helper switch. (2026-09-28)
- **Context images are refused before you spend, never silently repaired.** A malformed or repeated list, a context image beside an upscale or a reference, `@image` with no slot, or a model that doesn't take them is turned back with a plain reason; LoRAs, recipes, the colour palette and the negative prompt are shown as held beside them. Removing a context image never leaves an `@image0` behind. (2026-09-28)
- **The Lightbox's Tsubaki edit bar shows on every still**, the same pictures that offer "Edit with Tsubaki", and its spend latch is pinned so a second press cannot send a second edit. (2026-09-28)
- **Colour palettes.** A PALETTE row in the dock's Tuning panel (and the phone's Advanced screen) opens a Library of PixAI's official palettes and a Custom tab with an editor: per-group on/off, shares that always add to 100, drag-to-reorder, hex entry and Extract from image. A palette is sent with the image request; it is held when context images are in use. The Library menu in the editor closes on a press outside it. (2026-09-28)
- **Edit v4.0 is in the Edit card**, first in the list: ten references, 1K / 2K / 4K, and the extreme aspect ratios under More. The card's default model stays Edit Pro, so nothing you already send changes. (2026-09-28)
- **Tsubaki Video Multi-Reference has PixAI's aspect-ratio picker.** A ratio chip on the prompt bar opens an Aspect Ratio popover (Auto, 1:1 through 21:9), sent with the job only when you pick one; on the phone it is a grid in the Shot mode panel. (2026-09-28)
- **Recipes.** PixAI's saved bundles of prompt words, LoRAs and pictures: a RECIPES row in the dock and on the phone's Create screen with chips (up to ten), a Browse recipes picker and market, a recipe's own page, Mine, Sets and a creator, and "Make a recipe" from both Lightboxes. A recipe that doesn't fit the chosen model shows peach with the reason; Generate refuses a bad combination before it spends. Recipes are attached before the creativity step-down reads them. (2026-09-29)
- **Train a LoRA, rebuilt in two roads.** The chooser offers **Basic** (a goal, your pictures, a review with the price) and **Advanced** (set-up, descriptions, parameters, start), with a Runs list and a pinned strip for the newest running job; a finished run can be published and made public. Pictures come from Upload, From history (paged, searchable, Grouped or All) or an imported dataset into one de-duplicated grid; a picture PixAI refuses stays in the grid in peach with its reason. The phone gets the same flows one step per screen. (2026-09-29)
- **Advanced training asks before every paid step.** "Describe automatically" shows PixAI's own quote on a confirm card and sends only from that card's button; a changed quote closes the ask so the number you confirmed is the number sent. An unclear answer to a paid describe, start or retry never lets a second one go: it says to check Runs, and refuses another confirm until PixAI's status has moved on. Train a LoRA's Use lands the LoRA on the dock's LoRA side. (2026-09-30)
- **A moon gauge wherever a real fraction exists.** A small moon whose phase follows a count out of a known total or a percentage the service reports (training progress, Folio goals, pull to refresh). A generation reports no progress and never gets one. (2026-09-28)
- **Help, About, What's new and a first-run guide.** A **?** in every surface header (and the ? key) opens Help: the wiki this install carries, searchable by title and heading, readable offline and always matching the installed version, with Glossary terms underlined once per page and a note when a newer copy of a page is online. The Control Panel's version stamp opens **About** (versions, this release's notes). After an update, a one-time What's new appears; a minor or major release shows a short highlights sheet with "Show me" for each surface. A first-run guide meets you once per surface per account: a welcome card, a tour on request, then short notes one at a time; Help can replay the tour, hide the notes or reset the guides. (2026-09-28)
- **The Loom's built-in quick guide is retired**: its **?** now opens Help on The Loom's page. (2026-09-28)
- **Sign-in looks right before the art pack is installed.** The app carries a small sign-in banner and mascot of its own, so a fresh install's sign-in page is no longer bare; the pack's art replaces it once downloaded. (2026-09-28)
- **The first-run guide stays out of your way.** Got it and Skip tour end the guide; every note can hide the notes; notes step aside for dialogs and the header chips, and never sit over a header or navigation control (they drop below it, or are skipped). Help and the guide's cards keep the dock open and sit under the update strip, and What's new shows only real highlights. (2026-09-29)
- **The Folio for completionists.** Every unearned honor with a measurable count shows "N to go" with the moon gauge and a jump to the surface that advances it; the header shows a completion meter, and the All tab can sort by Default, Closest to earning, Rarest or Newest earned. A pin on a row keeps one goal in a chip beside your credits on the gallery, the dock and the Loom (and above the phone's tab bar), and the **Vigil** counts the days in a row you have made something, with a switch to show it in the header. An **Honors card** is drawn on your device to save or share; nothing is uploaded. The phone has the same meter, N to go, Sort, pin and Vigil. Relics are grouped by kind. (2026-09-29)
- **Feats you haven't found stay veiled.** The Folio lists the feats you have found in the order you found them, then one veil card with a riddle and a shadow of the next one; counts read "found", never out of a total. The reveal plays once on your first Folio view after an earn (reduced motion shows it at rest), the earn moment offers "See it in the Folio", and on a phone a banner heads the list. Search never matches the veil. (2026-09-29)
- **Relics are display only.** Nothing in the Folio wears a skin or opens Branding, and Folio headers name their metrics in plain words. (2026-09-29)
- **The Control Panel's Branding tab arrives with a short beat** the first time you open it after unlocking Branding: the Maintenance tile cross-fades and the tab slides in with one shimmer. It is held still under reduced motion. (2026-09-29)
- **Send several generations at once.** Prompts can carry `{a|b|c}` variables and `__list__` tokens (tinted under the prompt, a refusal in peach, saved lists on your account); a **Random | Matrix** row sets x1-4 or a grid, with a Reroll, a summary, a preview and a reel of aspect-true result tiles. Any send of more than one picture opens **one confirm** with the count, the total and the free cards that cover it; Cancel sends nothing, Go sends exactly what was quoted, and a changed price reopens it with the new numbers. A matrix of one cell is an ordinary single send. (2026-09-29)
- **Ordinary braces are literal text.** A `{...}` group is a variable only when it holds a `|`; `{masterpiece}` and `{{best quality}}` go out exactly as typed, and a backslash is dropped only where it changes the parse. The same rule runs in the page preview and on the server alike. (2026-09-29)
- **Generate power tools.** A default negative prompt per model family (filled only into an empty or still-default box), **↺ Last** (the last send PixAI accepted, seed included), **Presets** (up to thirty, without the seed), recent-and-starred quick-pick chips for models and LoRAs (a ☆ on the picker cards), and **{ }** Inspect on the dock, each finished reel tile and the record's ⋯ menu, with Copy JSON and a copy-as-CLI line. All of it is saved to your account; nothing is written on open and a restore never sends. A restore never asks for more than one picture while Unlimited Mode is on. The phone's Create tab gets the same chips, sheets and a matrix grid. (2026-09-29)
- **Curation: smart collections, a collections manager and a personal layer.** A saved search becomes a live collection (pictures can't be added to one by hand); the Collection chip lists every collection with its count, and Manage renames, merges and deletes (delete only removes the label; the pictures always stay). Details gains **Your layer**: keeper or reject, tags and a note, searchable with `keeper`, `reject`, `note:`, `tag:` and `star-N+`, all kept in your local catalog and never sent to PixAI. Ticking pictures shows a bulk bar (stars, tag, keeper, reject, add to collection) with an honest count and a ten-second Undo; **1-5** rate and **0** clears. (2026-09-29)
- **Search by shape and type.** `ar:` finds pictures by aspect (portrait, landscape, tall, wide or a ratio) and `type:` finds images, videos or Loom storyboards; Advanced search has an Aspect field, the box suggests values and shows operator chips, cards know their own shape, and a half-typed `ar:` is not called a mistake. (2026-09-29)
- **Storage bars in Collection Health.** The Storage used number becomes stacked bars (by type, by model, by collection); a segment opens the gallery filtered to it. The bars follow your skin (image in the accent, video in an accent tone, Loom renders in the Loom's colour, never gold) and count every picture, including rows that hold only a bare file name. (2026-09-29)
- **Curation on the phone.** A Collections screen (swipe a row for Rename and Delete, Merge as a checkbox mode, the delete question pinned to the foot of the screen), Save as smart collection in Advanced Search, keeper and reject in the viewer, a Your layer card in Details, tappable stars, the Actions sheet's stars, tags and Undo, the storage bars on Health, and an Aspect row of chips. (2026-09-29)
- **The phone as a reading feed.** A ▦ Grid | ▭ Feed toggle (one picture per row at its true shape), a lavender "N new since" rule with a jump to Newest, **pull to refresh** on the Gallery and My Art (the moon fills as you pull, past the line the tab syncs), a placard of the accession stamp and sibling strip under the Lightbox picture, **↻ Remix** and **▶ Send to Video** on a picture's record, and **Data saver** (Control: Off, Auto on metered, Always) that draws small thumbnails and loads full size on tap. (2026-09-29)
- **A phone held sideways is still a phone.** A narrow rail, four columns (three under 700 px wide), a right-hand rail of actions in the Lightbox, side panels up to 380 px wide, and your place kept across a turn. The Loom's phone sheet no longer asks you to rotate. (2026-09-29)
- **Contest wins are verified.** The app checks each contest you entered once at its result time and then daily for two weeks, and a win shows its tier and prize (Tier 2, 200,000 credits) rather than a place. If a win isn't shown, paste its pixai.art link into **It won but isn't shown...** and press Check (a sheet on the phone). Only verified wins count; reading results writes nothing. (2026-09-29)
- **The Loom keeps every take.** Rendering a shot again adds a take instead of replacing the clip; the newest is ★ and is what Play, the cut and exports use. Pick another take, reuse a take's settings, or delete one; its clip stays in your library. The board card shows a takes strip with Render / Re-render. (2026-09-29)
- **Continuity warnings, never automatic re-renders.** When the shot a frame was taken from changes take or trim, the dependent shot shows a peach "anchor changed" with **Re-anchor** (a new frame, no render) and Keep. (2026-09-29)
- **One click, one render.** A double click, a second tab or a lost connection can no longer send a shot twice; a render shown free is refused rather than charged if its free card was used elsewhere; an unconfirmed render can be checked or released without being sent again. Opening a storyboard no longer saves over it, and a two-tab merge never loses a take. (2026-09-29)
- **A music bed.** One audio file per storyboard under Play and the rendered cut, with a level, 2 s in / 3 s out fades and a dip under shots with their own audio. It never leaves your machine. (2026-09-29)
- **Edit decision list export.** Export ▾ → Edit decision list: a zip with a CMX3600 `.edl`, a `.csv` and each shot's selected clip, for Resolve, Premiere or Final Cut. (2026-09-29)
- **Send a collection to the Loom as shots.** "As shots, in order" makes a new act with one image-to-video shot per picture. Nothing is rendered until you press Render. (2026-09-29)
- **Manual order for hand-picked collections.** Drag pictures into order (long-press on a phone); the contact sheet, the slideshow and "as shots" follow it. Collections without a manual order now print oldest first on the contact sheet. (2026-09-29)
- **A cast library.** Cast members live in one library per account; each storyboard ticks the ones it uses, and editing a member updates every storyboard that uses it. (2026-09-29)
- **Find in a storyboard.** Ctrl/⌘F searches shot codes, titles, prompts, cast tags and notes, with ⚠, status and mode filters and rings on the reel. (2026-09-29)
- **The continuity ribbon.** In the full timeline, each cut's closing and opening frames sit side by side, with a peach dot for a stale anchor or a strong colour jump. (2026-09-29)
- **The phone Loom** gets takes, re-anchor, the music bed, find and the ribbon. (2026-09-29)
- **The Loom's art filters save on desktop.** In the Generate drawer's Edit → Enhance → Open filters, Save and No filter failed with a script error before writing anything: Save left the dialog open and the shot unfiltered, and No filter left the saved filter in place. Both now write to the selected shot, or to the draft when no shot is selected. The phone Loom was not affected. (2026-09-29)
- **The Loom, rebuilt to its design handoff.** It opens on the rails with the board visible; click the timeline's grip to cycle its size (no dragging) and the full view keeps the board 240 px; the reel spans the whole cut; the top bar is one row with the storyboard's name; acts collapse; there is an add-shot tile; the Generate panel has its header and slabs; and every skin reaches the panels, rails, drawer, reel and Activity chip. (2026-09-29)
- **The Loom's spend safety was reviewed and tightened.** A render still being sent can never be released; the invalid-media fallback resubmits only after a definite refusal; the card's Render posts the exact payload it priced, privacy included; the Image tab's x2-4 and template prompts ride the same confirmed road as the dock; an imported reference video or audio is refused like a picture; a bundle import keeps only the bed its board names; the frame hand-off upload (Re-anchor, splice) is blocked by `READ_ONLY`; and nothing in the Loom renders without a press. (2026-09-29)
- **Under the hood: the generation road was spend-reviewed.** A job sends exactly what was quoted (no profile-drop or Turbo resubmit), runs go strictly one after another, a lost answer is read back rather than re-posted, an unreadable run store or failed read-back is reported, and Copy as CLI quotes for the shell. `/api/generate` stays a single send; groups of generations use their own run road. New tests pin every training, run and Loom writer to a single attempt with `READ_ONLY` checked first. (2026-09-29)
- **The Loom's Video tab asks before it spends.** "Generate video" now shows the same fail-closed question as a shot's Render, priced off the exact payload it will post; a No sends nothing. Before, a click sent the render at once. (2026-09-30)
- **A spliced frame draws everywhere.** Re-anchor and "splice the last frame" now save a thumbnail beside the frame they upload, so the Video drawer's frame box and the next shot's card no longer show a broken picture. (2026-09-30)
- **The Loom's credit line stays current.** The Generate panel's credits line is re-read when a render is accepted or lands and when you bind a shot, and it is grouped like the header. (2026-10-01)
- **The Loom's Video tab shows only the bound shot's progress and result.** Binding another shot no longer shows the previous shot's "Rendered" line or picture. (2026-10-01)
- **The Branding tab's arrival plays where you can see it.** The tile's fade and the tab's slide start once the Control Panel has drawn, not while it still says "opening the panel…". (2026-10-01)
- **The continuity ribbon no longer reports a false colour jump** for a take whose clip length was never recorded: it compares that clip's real closing frame. (2026-10-01)
- **The anchor warning names the right time.** A frame spliced from a shot's end is recorded with where it came from, so "anchor changed" no longer says "at 0.0 s". (2026-10-01)
- **Fixes from walking the app, desktop and iPad.** The header wraps instead of overlapping below 1180 px and keeps its four view buttons down to 521 px; Advanced search fits the screen with its buttons pinned; there is no Upscale on videos; the Generate dock's collapsed height is fixed per window (the tab row never jumps, and the run reel is no longer squeezed to a sliver on a short window); the matrix cost shows the total; the model hover preview draws above the picker; Recipes and Contests dialogs keep their size; the update strip and the guide's notes no longer cover header controls. (2026-09-29)
- **Fixes from walking the app, phone.** The Lightbox leads with Edit, To Video, Similar, Upscale and Details; the details page keeps its title and a "⋯ More" chip with its accessible name; the phone Grid | Feed toggle fits the narrow phones; the matrix grid's axis labels wrap to two lines; the Picker's ☆ is drawn rather than typed text; the record page's Inspect is a chip in the More row. (2026-09-29)
- **Fixes from walking the app, Training and live updates.** Train's From history thumbnails are square tiles again and goal tiles carry a glyph until real art exists; the live mirror pings a quiet connection instead of declaring it dead every four minutes; a collection name field's Enter commits the rename. (2026-09-29)
- **Fixes to the video tools.** The ffmpeg helpers no longer inherit standard input (a server started detached on Windows lost an export's audio and the last-frame extract), the last frame of a clip shorter than 0.15 s is now truly its last frame instead of its first, and a failed export says why (ffmpeg's last lines, redacted) instead of a bare exit code. (2026-10-01)
- Under the hood: a thumbnail tier of 256 px (`?s=256`) beside the strip's 32 px one, serving the phone's Data saver, cut from the 768 thumbnail and cached beside the badge cache. (2026-09-29)
- Under the hood: toasts can ask a question (up to two buttons and a foot line), the Folio narrator's on/off switch is kept with your account instead of the browser, the Folio's Statistics Storage figure reads the same total as the storage bars, and `type:loom` reads a board once per search rather than once per row. (2026-09-29)
- Under the hood: the app's help routes (`/api/help/*`) serve the shipped wiki as plain data and the running version's changelog entry, and the z-index ladder, the account store's keys, and the guide's layers each have a guard test. (2026-09-29)

## [3.14.0] - 2026-09-26 — Moving Pictures

- **Two celebrations now play as video.** Two of the hidden celebrations are full video moments, with their ceremony drawn over the clip and matched frame for frame to their design pages. Press Esc or click to skip one; with animations turned off, each shows a still instead. The page underneath pauses its drawing while a moment plays, and a moment waits for the page to finish loading before it starts, so it plays smoothly on a large library. (2026-09-26)
- **Update the art pack before you miss anything.** A feature unlocked through the new pack stays locked until the pack update has finished downloading. (2026-09-26)
- **Art pack v5.** The art pack moves to version 5, which adds new video artwork. An existing install fetches the new pack on its own. (2026-09-26)

### Under the hood
- Art served from the art pack answers HTTP byte-range requests (206, with `416` for a range past the end), so a video in the pack can stream and seek like a loose file. A pack video is read and checksum-verified once, then served from memory. (2026-09-26)
- Which achievement unlocks a piece of pack art is read from flags in the sealed roster, not from achievement ids in the public source; a pack that carries no such flag keeps that art locked. (2026-09-26)

## [3.13.0] - 2026-09-26 — The Infinite Lane

- **Tsubaki.3 Unlimited Mode.** While your account holds PixAI's Unlimited Mode for Tsubaki.3, the Generate drawer and the phone Create screen show a "∞ Tsubaki.3 Unlimited Mode" switch under the model, with the days you have left. Switched on, a band over the prompt says so, the cost badge reads "Free ∞", and Mode is held on Pro, the count on 1 and High priority off. A reference picture or a size over 1792 × 1792 can't be used, and the drawer says why instead of letting you press Generate. One Unlimited Mode picture runs at a time. Anything Unlimited Mode doesn't allow is refused before it is sent — never quietly turned into a paid generation — and a free card is never used on one. The app only reads your Unlimited Mode status from PixAI; claiming it stays on PixAI's own site. (2026-09-26)

## [3.12.0] - 2026-09-26 — House Rules

- **An achievement celebration rebuilt to its committed Design Handoff.** The build had drifted from its design page — a missing glow layer behind the mascot, an inverted stacking order, the toast in the wrong place and the wrong material, a different arrival and teardown, no reduced-motion rule. It goes back to the page point for point; its audio is unchanged. (2026-09-11)
- **A celebration of its own plays alone.** When a feat has its own celebration, the standard achievement toast waits for it to finish instead of playing over it, and the generic star-rain and confetti it replaces never fire under it — whichever of the two arrives first. A Folio replay clicked during one waits for it too, instead of stacking a second toast. (2026-09-11)
- **The achievement parade keeps every earn.** A second wave of earns arriving while the previous parade was bowing out could silently drop the earns still queued behind it; they play now. Escape keeps closing the Folio while a parade bows out. (2026-09-11)
- **Asset-folder rules.** Outside the few folders the app has always managed, it no longer changes anything on disk — nothing deleted, renamed, re-encoded, moved or registered. The banner images it renders for itself moved out of that tree into the app cache, beside the badge thumbnails, so each has exactly one home; an existing render is moved there at startup, never deleted, and a render is refreshed only when its own slot's pick changes. (2026-09-11)

### Under the hood
- The render harness is hermetic: every module-scoped server fixture pins its own asset root, seeds its own sealed container from the private donor, and pins the clock the achievement metrics read, so the suite behaves identically with or without a real pack beside the checkout and whatever the hour it runs in. A session-wide guard fails the run if any test changed the real asset tree, and `tests/test_fixture_hermeticity.py` asserts the pins outside the browser-gated module. (2026-09-11)
- `tools/ci_local.py` is the committed pre-merge command: it runs CI's commands on this machine, refuses to start on a machine that would skip the bundle or harness gates, and reads the run's junit report to fail if a skip-prone gate did not actually run. (2026-09-11)
- The two public-doc guards now cover `ROADMAP.md`. (2026-09-11)
- The Moonglade MCP server gets a PixAI session of its own, its first account tool (tag suggestions) and a duplicate finder. (2026-09-26)

## [3.11.0] - 2026-09-26 — Camellia

- **Tsubaki.3 and Tsubaki.3 Flash get what they actually take.** Sizes snap to the model's own grid and range (16 px on DiT models; 512–2496 on Tsubaki.3 and Flash), so 768×432 goes out as 912×512 and the size line shows what is sent. Face Fix and Quality Tag read disabled on models that don't take them and keep their state across a model switch. Quality Tag sends the picked version's own tag instead of a fixed "Masterpiece". A Flash negative prompt, and Enhance Details or Face Fix on Tsubaki and community DiT models, are no longer sent behind a greyed-out control. The prompt helper goes out as Tsubaki.3's creativity level.
- **A reference image on Tsubaki.3 or Flash is a context image now**, PixAI's Character/Style Reference, priced with its surcharge. Strength doesn't apply and the slider says so, on desktop and phone. A reference plus LoRAs is refused before any spend rather than one being silently dropped. An Upscale of a Tsubaki.3 picture already at PixAI's size ceiling is refused instead of quietly becoming a new generation.
- **The cost badge names every adjustment before you spend.** When the app changes a request to fit the model, the badge's note line says what changed, in the Generate drawer, on the phone Create screen and in the Loom (desktop and phone). The price, the free-card check and the submit all read the same checked request.
- **Tsubaki Video and Tsubaki Video Flash are in the Video drawer**, the CLI and Remix, with First Frame, First & Last and Multi-Reference, 15 s and audio. They take 5, 10 or 15 s; the negative box, camera and video references read disabled on them, and held video references stay held and named rather than deleted. New `--video-ratio` for Tsubaki reference videos.
- **Reference videos are priced with their real lengths.** A 15 s job with a 10 s reference clip quoted about 126,000 credits and now quotes about 105,000, because the clip's measured length is sent instead of PixAI's flat 15 s fallback. If any length is unknown, the preview says so. Every engine now sends its own model id with a reference video.
- **Video titles are real names.** Collected videos store the task's numeric model id and the model's title (for example "Tsubaki Video v1.0"); older rows are repaired once on first open.
- **Edit card:** Reference Pro offers Auto as its default aspect, as PixAI's Edit does; Edit Pro gains 3:5 and 5:3 and defaults to 3:5. The Loom's Edit and Reference shots follow suit.
- **Train a LoRA:** Tsubaki.3 (DiT.3) can be trained. Bases and prices come from PixAI's own training config, training free cards are checked and used, the confirm names the amount and closes if the quote changes, trigger words follow PixAI's rules, and images PixAI won't train on are named and refused. A free run shows the base's normal price, and the desktop picture picker keeps loading as you scroll instead of stopping at your 60 newest pictures.
- **Delete from PixAI** says when a generation being deleted is published on PixAI and may take the published artwork with it.
- **Lineage:** a Tsubaki.3 or Flash picture made from a reference names its source in Image Details; existing ones are re-read by the next `--backfill-lineage`. The contest board is read to its last page.

### Under the hood
- One per-model image gate applied once at build (sizes, strips, context images, LoRA weight ranges); receipts ride `/api/price`. Per-engine video rules are hand-kept tables with a parity test. One-time catalog repairs are guarded by a marker table so they never replay. READ_ONLY now stops a CLI `--confirm` before any PixAI lookup. (2026-09-26, SCOPE_2026-09-26 Tsubaki.3 parity.)

## [3.10.3] - 2026-09-08 — Signed For

- **An install carrying an older art pack now updates to the current one.** A pack placed by hand (rather than fetched by the setup wizard) was trusted for good, so even after a newer pack was published the app kept the old one and never offered the update. It now notices when the installed pack is not the one the current build expects and fetches the new one, the same as a fresh setup would. (2026-09-08)

### Under the hood
- Retired a stale documentation test left over from a prior wiki convention; the current guardrail already covers it. This is the follow-up that turns the master CI run green after 3.10.2. (2026-09-08)

## [3.10.2] - 2026-09-08 — The Last Mile

- **Installs now fetch the current default art pack.** The manifest the released app carried still named the previous pack, so updating an install pulled nothing new even though a newer pack had already been published. It names the current pack now, so a fresh setup and an existing install both pick it up on their next check. (2026-09-08)

### Under the hood
- The tests that depend on the private donor are skipped when it is absent, so the public CI run is green with the donor not checked out. (2026-09-08)
- Public records were swept and a guardrail test now pins them; nothing user-visible changed. (2026-09-08)

## [3.10.1] - 2026-09-08 — Under Lock

- **A mark can be tied to an achievement, and stays locked until you earn it.** The header mark works the way skins already do: a mark bound to an achievement shows greyed with a lock and what unlocks it, and the app refuses to set it, serve its art, or make it the launcher icon until the achievement is earned. Marks with no achievement stay free picks, so nothing you have today changes. The bindings ride the next art pack; the mechanism is here now. (2026-09-08)

## [3.10.0] - 2026-09-08 — In Plain Sight

- **The model and LoRA pickers page past their first 24 again, on every tab and sort, computer and phone.** Scrolling to the bottom of a list stopped loading more because the picker listened for scrolling on its grid while the element that actually scrolls is the grid's wrapper. It now watches a marker at the end of the list, which works whichever ancestor scrolls. On a phone the hover preview no longer opens on a tap and stands over the sheet. (2026-09-07)
- **The pickers show each model once, a search replaces the whole list, and the next page is on its way before you reach the end.** PixAI's trending feed hands the same model back on two different pages now and then, and since the 2026-08-08 rebuild the picker could not cope with that: a card behind a repeat could never be removed again, so it stayed at the top of every later list, on top of the real results — a few more with every search. That pile was "it's always the same LoRA" and "search fails": the matches were there, underneath. The list now holds each model once, and the next page loads about a page before you get to it instead of when you are already looking at the bottom, which is what the old picker felt like. (2026-09-07)
- **On an iPhone, the LoRA sheet has its head again: Models, LoRAs, the search box and Confirm selection.** Safari does two things no desktop browser does: it sizes `vh` against the screen with its toolbars hidden, and it confines a fixed panel that lives inside a scrolling area to that area. The sheet lived inside the phone's scrolling body and was sized in `vh`, so with the toolbars up it grew past the top of its space and lost exactly its head and search row, leaving the model list with no way out. The sheet and its dimmer now live outside the scroller and follow the visible viewport. (2026-09-07)
- **The picker's search shows what the site shows, your adult LoRAs included.** PixAI filters the market by what kind of client is asking, and the app asked as a backup tool, which gets the stricter policy meant for the mobile app: a search for a word that fills pages on pixai.art came back "No LoRAs match" here. The drawer now browses the market the way your own browser does, on the same key, so the same rows come back. (2026-09-07)
- **Search on the Bookmarked and Mine tabs searches.** PixAI answers a bookmark search with rows that mostly do not carry the word, and ignores it entirely on your own LoRAs; those two lists are your own, so the app now walks them and keeps the rows whose title or description carries every word you typed. (2026-09-07)

- **The widest phones get the phone build again.** The phone build switched on at 430 CSS pixels of width; the Pro Max class has been 440 since the iPhone 16, and Safari's page zoom widens the number further, so a real phone could land on the desktop build, as the owner's did on a fresh install on 2026-09-07. The line is 520 now: every phone made is under it, and the narrowest tablet held upright, an iPad mini at 744, is still well above it. (2026-09-07)
- On the phone, a feat's detail sheet shows the whole badge instead of cropping it. (2026-09-07)
- The library's five-minute catch-up no longer re-collects pictures it already has; the log stops claiming they were never mirrored. (2026-09-07)

- **Generations you start on the PixAI website now show in the app's Activity window as they render, with the usual spinner, and land in it when mirrored.** The window shows a run started on the website exactly as it shows one started here — queued, then rendering with Nel's spinner, then done with its pictures once they have been mirrored — with a small **website** mark on the row as the only difference. A run the app missed because it was closed gets its row when the app catches up, already finished. One row per generation, never two. (2026-09-07)
- The live mirror's own lines — connected, mirroring, disconnected — now reach `pixai_backup/logs/moonglade.log`, so the log can answer whether the socket was up when a generation finished. (2026-09-07)
- Removed leftover styles from retired screens (the classic grid, the old Edit-tab slots, the retired jobs tray and others); nothing you see changes.
- The Blur toggle now also blurs the gallery picker's thumbnails and the generate drawer's reference images.
- **A custom mark you upload can now be the launcher's icon.** The Desktop shortcut is the only place the app has a real icon of its own, and it takes that icon from the mark you are wearing — but only the marks that shipped with a cut icon file ever had one. Upload your own mark and **Put a shortcut on the Desktop** simply refused it, saying no icon had been cut, with nothing you could do about it. The icon is cut for you now, the moment you upload, at all four of the sizes Windows asks for; the mark's own tile shows it as ready, and the shortcut takes it. A mark that isn't square is centred rather than squashed, and the space around it stays transparent. If the cut fails for any reason your mark is still saved and still wears normally — only the icon is missing. Replacing or removing a custom mark takes its icon away with it, so a shortcut can never end up pointing at one that is gone. (2026-09-07)
- **The art pack now carries a build stamp the app checks before trusting it.** The pack the app downloads on first run — every mark, banner, mascot and badge, plus the achievement roster — announced only "this is a Moonglade pack" and nothing else. So a pack whose index had been edited, trimmed or re-ordered opened perfectly well and then went wrong slowly and quietly, one missing picture at a time, each looking exactly like a picture that had never been there. A pack built from now on carries its own index fingerprint, the time it was built and what built it. The app re-derives that fingerprint every time it opens the pack — it costs nothing, it reads no artwork to do it — and a pack that does not match is refused whole, the same way a corrupt file already was, rather than half-trusted. A pack built by a **newer** version of the builder than the app knows is refused too, instead of being read with rules that may since have changed. **Packs you already have keep working**: one built before this simply has no stamp, and is opened exactly as it always was. The builder checks its own stamp survived the pack before it will call a build good. (2026-09-07)
- **Every place the mark appears now sizes from one hero size, so a size change reaches them all.** The marks board settled the sizes back in August — hero 96, slim 56, everything else scaling from the hero — and the stylesheets only half kept it. Five different places typed a mark size of their own: the banner's 96, the slim banner's 56, and three more that nothing tied to either of them — the sign-in card's mark, the sign-in card on a phone, and the brand mark on the phone's own header. Change the hero and four marks stayed exactly where they were, quietly out of proportion with it. The hero and slim sizes are written once now, and every other mark states itself as a share of the hero, so moving the hero moves all of them together. **Nothing on screen changes today**: each share was chosen to land on the very pixel that mark already occupied, and there is a test that says so for each one. No animation was added anywhere it wasn't already. (2026-09-07)
- **The generate panel greys out quality modes a model does not offer.** The five bars under **TUNING** were always all clickable, but the set a model actually accepts is its own: some offer Lite, Standard, Pro and Ultra, others only Pro and Ultra. Picking one a model refuses was not an error you ever saw — the generation quietly re-ran on the model's own default tier, which is not the tier the price you were shown was quoted for. A mode this model does not offer is now dimmed where it stands, and says *Not offered for this model* when you point at it. It is dimmed, never removed, so the row keeps its shape and you can still see what the model is missing. **Auto is always available**, and a mode that asks for a membership stays available too — that gate is PixAI's to enforce, not this one's. When the app cannot find out what a model offers, nothing is dimmed and the panel behaves exactly as it did before. The phone's Create tab greys them out too, and switching to a model that does not offer the mode you had picked puts you back on Auto, so the price you were quoted is the price you are charged. (2026-09-07)
- Test coverage: dropped branding files end to end, the Control Panel's Mirror tile, and a fix for an order-dependent phone test.
- **Before a bulk delete, the preview checks each selected task on PixAI (up to 40) so the counts are exact; bigger selections say they are an estimate.** The dialog that shows you the whole blast radius of **Delete from PixAI** answered entirely from your own library, and your library cannot know about a picture you deleted on PixAI's website — so it counted images that were already gone among the files it was about to take. The delete itself always knew: it reads every task before it acts and leaves those files alone, because your copy is the last one anywhere. The preview now makes that same read. Select up to forty tasks and every one of them is read back from PixAI before the dialog opens: images PixAI has already dropped are counted separately, greyed out in the strip with a line saying they stay in your backup, and the headline number is what will actually be deleted. Select more than forty and nothing is read — the dialog says the counts are an estimate from your library, and that the delete still checks each task before it acts, which it does. A task that could not be checked — a blip, or no PixAI credentials on this machine — is counted from your library and labelled *not checked on PixAI*, never quietly written off: a read that fails can only make the dialog report **more** than will really go, never less. The reads run several at a time and give up after twelve seconds, so the dialog opens in a moment rather than waiting on forty round trips. Nothing is written and nothing is deleted by looking. What the check finds is written down at once, so a file the dialog promises to keep is kept even if the second check at delete time fails; the dialog opens within twelve seconds or says why it could not; and its numbers add up. (2026-09-07)
- **Closing the viewer lands you on the picture you were looking at; if you stepped onto another page, at the top of that page.** Stepping past the end of a page inside the full-screen viewer really does turn the page underneath it — so closing the viewer used to hand back a page you had never seen, held at the scroll offset of the page you left, dropping you in the middle of nothing. Close it now and the picture you were looking at is on screen: if it was already fully in view nothing moves at all, and if it was not, the library steps to it, instantly rather than gliding. Step onto another page while you are in there and you land at the top of that page, which is the only honest answer — there is no "where you were" on a page you have not read. A picture that has no card to land on — filtered out, or folded under a stack cover — leaves the library exactly where it is. This is the same promise the library has kept since 3.8.1, not a hole in it: nothing moves your view except your own hands, and closing the viewer is your own hands. Every other way out of the viewer — Edit, To Video, Lookalikes, the full record — is untouched and still goes where it always went. In Timeline layout it lands you inside the timeline pane, which scrolls on its own. (2026-09-07)
- **The restart card's halo now pulses and glows together, cyan, on a quicker beat, with a bigger Nel.** When you restart the Athenaeum, the card that stands in while it comes back had a single slow emerald ring leaving a small mascot. The mascot is half again as large, the halo around it sits further out, and it now does two things on one beat: the ring still leaves it, in the Loom's cyan and reaching further, and the halo itself brightens and swells and settles — one beat, a touch quicker than before. Every line of the card's text is unchanged, the mascot still holds still rather than spinning, and a device set to reduce motion still gets no animation at all. (2026-09-07)
- **Batch cards open in the same popup as series, marked BATCH, instead of taking over the library.** With **Stack sessions** on, a card holding one generation's several outputs used to be a trapdoor: clicking it re-loaded your whole library as that one batch, and getting back out meant finding Clear. It opens the same popup a series does now — over the library, which does not move — and the popup says which of the two you are looking at, **BATCH** or **SERIES**, above the title. A batch reads *"— the batch"* and *"4 images · one generation"* where a series reads *"— the series"* and *"23 images · 4 runs"*. Esc closes it and you are back exactly where you were. The **View batch** button inside a picture's own record is a different thing and is unchanged — that one still filters the library to that picture's siblings, which is what it is for. (2026-09-07)
- **The phone's LoRA picker has a Confirm selection button, so it no longer reads as stuck after a pick.** Picking a *model* closed the sheet by itself, because you only get one. Picking a **LoRA** did not, because you can pick several — so the sheet just sat there, with no obvious way out but the small **✕** in its corner, which is a leftover from the desktop and is labelled with a key a phone does not have. The sheet's top-right is a proper **Confirm selection** button on a phone now, worded the way PixAI's own LoRA dialog words it, for both the Models and the LoRAs tab. Tapping outside it still closes it too. On a computer nothing changes: the **✕** and Esc are exactly as they were. (2026-09-07)
- **An update-available banner shows on every screen, desktop and phone, until the update is applied.** A new release used to announce itself once, as a single corner notice, on whichever screen you happened to have open when the hourly check found it — dismiss it, or simply not be at the keyboard, and the Control Panel was the only place left to learn there was anything to update to. There is now a strip across the top of every screen — the library, the composer, the Control tab, The Loom, the setup wizard — saying which version is ready, with **Update** on it. It stays until you actually update; there is no × that makes it go away. **Not now** folds it into a small pill in the corner of that one tab, which taps back open, and a reload brings the strip back. It never covers anything: the page moves down by exactly the height of the strip, notch and all on a phone. **Update** takes you to the same place it always was — the Control Panel's update window on a computer, the Control tab's update screen on a phone — and the strip itself still cannot install anything. Everything it stands over starts below it, the Loom and the full-screen viewer included; on the setup wizard it says to finish setup instead of offering a dead Update button; from the Loom one press opens the update box. (2026-09-07)
- **The phone's Control tab can apply an update, with the same steps and receipts as the desktop.** Updating was a computer-only thing: told a release was out while holding your phone, you had nowhere to go with it. The Control tab now leads with **Update available** when there is one. Tap it and you get the same card the desktop shows — which version you are on, which one you are going to, what the update will do to the server, and **Update now** — and once it is running, the same three steps with the same real timings and the same meter. A refusal reads the same way it does on a computer, in the tool's own words. The tab reloads itself when the server is back and tells you the update landed, exactly as it does on a computer. Nothing about who may update changed: it is the same signed-in-only action, with the same confirmation, on both. (2026-09-07)
- **The wiki now has a Glossary — the names for what is on screen.** Reporting something that went wrong meant describing it, because the parts did not have names you could look up: the dark blurred layer behind a popup, the panel at the bottom that makes pictures, the run of achievement moments when several land at once. There is a page for that now, 44 terms, one line each, and each line says where you meet the thing — so a report can say the screen and the button rather than the shape of them. It ends with the two lines worth following when something is wrong: name the screen, then the control, then what happened. Linked from the wiki's Reference list. (2026-09-07)
- **The Branding tab scrolls again.** Adding the font section pushed the sections past the bottom of the slab they sit in, and there was no way to reach them: the slab quietly shrank back to its own height and cut off whatever did not fit, so the Control Panel never saw anything hanging below and never offered to scroll. The slab keeps its full height now, and the panel scrolls to the end of it the way every other tab already did. (2026-09-07)
- Jobs the library runs on its own schedule no longer pop a notice when they finish; the Activity window is where they are.
- **The delete dialog stops calling a single picture a "whole batch".** Every task in the blast-radius list was labelled *whole batch*, including the ones that made exactly one image — and in the one dialog whose job is to tell you the truth about something you cannot undo, that reads as a warning about files coming along that do not exist. A task holding one file now says *single image*, or *single video* where the strip already marks it with a ▶; two or more still say *whole batch*, which is what that phrase was always for. (2026-09-07)
- The generate panel's LoRA list scrolls again past the first rows.
- Searching LoRAs by name now searches, instead of showing the trending list; a match the base model you picked cannot run is shown greyed, with what it needs, instead of being left out of the results. The empty state is for when nothing matched at all.
- Deleting a single image from PixAI now shows in the Activity window, like a bulk delete does. (2026-09-07)

- **A first backup that was stopped part-way now resumes to the end on the next Sync, instead of stopping after two pages it already had. Sync says whether it walked to the end of your history or only caught up.** (2026-09-07)
## [3.9.0] - 2026-09-06 — Runs Itself
- **A storyboard is somewhere you can go back to.** The Loom opened at one address, `/loom`, and which storyboard you found there was whichever one the app happened to remember — you could not bookmark a board, and you could not send yourself a link to the one you were working on. Each storyboard has its own address now: `/loom?board=…`, and the address in the bar follows whichever board is open, so it is always there to copy. A plain `/loom` still opens the last board you had open, exactly as before — that memory is the fallback now rather than the only answer, and the two can never disagree, because opening a board by address is what sets the memory. Following a link to a storyboard while signed out still lands you on **that** board once you have signed in, rather than the front of the Loom. And an address naming a storyboard this account doesn't have is not a broken page: you get the board you would have got anyway, with a note in the corner saying which one it opened and why. (2026-09-06)
- **← Gallery puts you back exactly where you were.** It went to the front of the library — so crossing over to plan a video and coming back cost you the page you were reading, the picture you had open, and your place on the page, every single time. The crossing remembers now: the page, the open picture and how far down you had scrolled all come back with you, whichever door you went in by — the header's **▰ The Loom**, the command palette, **Send to Loom cast**, or the phone's own **Open The Loom**. If you take hold of the page yourself while it is settling — a scroll, a touch, a key — it stops immediately and leaves the view where you put it. The phone's own door is not the poor relation: leave the library from a phone and the page, the picture and how far down that screen you were all come back too. A Loom opened straight from a bookmark, in a tab that was never in the library, goes to the front door as it always did, and says nothing untrue by doing so — and so does one opened in a **new tab** beside a library you left standing, which never got the chance to note where you were. The promise is for leaving and coming back in the one tab; if you keep the library open in another, that is where it still is. Your search and filters are still cleared, the same as on any other reload of the library. The link's wording and look are unchanged. (2026-09-06)
- **On a phone, the Loom opens its phone layout by itself.** It has had a real phone view for a while — the board and reel, built for a narrow screen — but it sat behind a checkbox in the desktop top bar, which is the one bar a phone cannot comfortably reach, so on a phone you met the wide four-panel tool and had to go hunting. A phone now gets the phone layout on arrival. **Tablets are untouched** and still get the full desktop tool, deliberately — the app's existing test for "this is a phone" is what decides, and a tablet has never matched it. Both switches still exist and both still win: untick **📱 Mobile view** to get the wide board on a phone, or tap **🖥 Desktop** in the phone bar, and that choice is remembered in that browser from then on — it is never a one-way trip in either direction. **A browser that had already used the old switch keeps whatever it was set to**; the new default speaks only for a browser that has never answered, so nobody is moved off a choice they made. The view is settled when the Loom opens and only those two switches change it after that — **turning the phone over does not swap the tool out from under you** mid-session, which it did while the layout was being re-decided on every repaint. The phone's own **Open The Loom** sheet describes the board-and-reel view you actually get, and points at **🖥 Desktop** for the wide board rather than telling you to rotate for one you were never given. (2026-09-06)
- **The Loom tells you what a project has already cost, not just what finishing it will.** The top bar has always carried an estimate of the credits still ahead of you — *≈420 cr to finish* — and nothing anywhere told you what the shots already rendered had actually cost. Only the account-wide credit history knew, and it doesn't know which project. A second figure now sits beside the first — *~1,180 cr spent* — and the two read as before and after. It is a **record, not a guess**: every finished shot is matched to PixAI's own charge for the generation that made it, the real number off the receipt rather than a price quoted beforehand, which is why it wears a different mark (**~** for what was spent, **≈** for what is still estimated). Hover it and you get the breakdown, act by act, with anything the number couldn't account for named out loud. **A re-rolled shot no longer forgets what the first try cost.** A shot remembers one clip, so re-rolling used to erase the only trace of the attempt it replaced — the money was spent, the picture was in your library, and the project's total quietly pretended neither had happened. Every superseded attempt is kept from now on and counted, so "spent" means spent. Attempts re-rolled before this existed can't be recovered, and the hover says so rather than letting you assume otherwise. **And it never rounds an unknown down to zero.** A shot whose charge PixAI never reported, and one whose picture has since been deleted from the library, are two different gaps — they are counted apart, shown as *(+3 unk)* beside the total instead of folded into it, and if the total is *only* unknowns it says **3 unpriced** rather than a confident and wrong **0 cr**. A clip you brought in from your library rather than rendered here is left out of the sum entirely — that money was spent somewhere else, on some other day — and the hover names it instead of silently dropping it, whether you brought it in through the Footage tab or attached it to a shot with **Use an existing video instead**, and whether or not anything on the board was ever rendered here at all. Two shots that came out of one generation are one charge, and the act that did not get billed for it says **counted in Act 1** rather than a **0 cr** that would mean it was free. Nothing is fetched from PixAI to work any of this out: it is one read of your own catalog, and it costs nothing. (2026-09-06)
- **The library keeps itself up to date now — the buttons stopped being the only way anything happens.** The Control Panel could hold exactly one automatic job on one cadence, so everything else waited for you to press it: the app was a living library that had to be watered by hand. The console now leads with **Runs itself**, a list of the jobs it performs on its own, and every row says the same four things — what it is, how often it runs, when it last ran, when it next will — with a **Run now** beside it, because a job that runs itself should still be one you can start yourself. **Sync now** every six hours, with the perceptual-hash backfill following it straight after. **Sync i2v videos** and **Top up Similar** nightly, **Reconcile deleted** weekly. Flip any row off, or change its *every*, and it is remembered. Three jobs that have no quick form — the full re-walk, the Similar rebuild, and rebuilding every thumbnail — are not on a cadence at all: they only run if they have not run in **sixty days**, a floor under a library left untended rather than a slot in a calendar, and a fresh install never opens by firing them. That floor is kept by the app itself rather than by the absence of a dial to lower it with: a schedule file edited by hand — or anything else asking — cannot put a full re-walk, a Similar rebuild or a whole thumbnail pass on a one-minute timer. Rebuilding every thumbnail also writes each new one beside the old one and swaps it in only when it is finished, so a rebuild interrupted half-way — now that it can start on its own, with nobody watching — cannot leave a half-written thumbnail sitting under a real name for the app to treat as done for the next two months. And if the older single automatic job is switched on and set to one of these same jobs, that row says so out loud — *the standing order below runs this one — this row waits* — instead of showing a cadence it is not keeping. **Nothing destructive is ever automatic, and cannot be made to be:** organize, undo organize, dedup and restore orphans have no row here and no way to get one — they stay buttons, with the same confirm and the same this-machine-only gate. And a job finishing never moves what you are reading: it announces itself in the corner and in **Activity**, and leaves your page, your search, your address and your ticked pictures exactly as they were. (2026-09-06)
- **A piece you publish stops going missing on your other machine.** Publishing was written only to the catalog of the machine you did it on — nothing anywhere ever re-read PixAI's own list of your published works unless you pressed **Sync published-artwork metadata** — so a piece published from the app could simply be absent from **My Art** on the other install, indefinitely. It is read back now: **every fifteen minutes**, once shortly after the app starts, and **the instant you publish, unpublish or re-tag anything**, so the machine you published from is right immediately and the other one catches up within the quarter hour. Titles, tags, likes, comments, aesthetic scores and visibility all come along with it. It is cheap because it stops early — it walks your published works newest-first and gives up after two pages in a row holding nothing new, the same "stop when you reach what you already know" the incremental pull has always used, so a quiet sweep costs one or two pages instead of your whole history. Works **younger than 90 days** have their like and comment counts refreshed on every sweep; **older** ones at most **once every 48 hours**, when the sweep walks the whole history once to collect them. Nothing you own is touched by any of it: it edits eleven columns PixAI owns, on rows that already exist, so a rating, a collection or a title you typed cannot be reached by it, and a work whose image was never downloaded is skipped rather than invented. One work PixAI describes in a shape this app has never seen is skipped with a note in the log, rather than costing the whole sweep the work it had already gathered. It stands aside while one of the big jobs is running — a sync, a full re-walk, a video pull — instead of writing the same rows out from under it, and it no longer repeats the sweep it does at start-up half a minute later. **And the full re-read stopped being able to undo your work.** Pressing **Sync published-artwork metadata** used to read your whole catalogue into memory, merge the new information into it, and write every row of it back — so anything saved while it was running, by you or by the app itself, was quietly rolled back to how it stood when the re-read began: a star you had just given a picture, a collection you had just put one in, on any row in the library, not only the ones it was updating. It now writes only the works it actually read, and only the columns PixAI owns, exactly as the fifteen-minute sweep does — so there is no window left in which it can undo anything. That was true before any of this: the re-read has always worked that way, and a library that now writes to itself every quarter hour is what turned an unlikely collision into a routine one. The **Sync published-artwork metadata** button is otherwise unchanged and still does the whole re-read on demand. (2026-09-06)

- **On a phone, Back closes what you opened instead of leaving the app.** Everything the phone opens over your library — a picture full-screen, a picture's own record, all six things in the **☰** menu (**My Art**, **Publish**, **Train a LoRA**, **Import**, **Contests**, **Collection Health**), the **Folio**, a printed contact sheet, the contest entry screen, and the three drill-ins inside **Branding**, the composer's **Advanced** and **Duplicates** — used to be invisible to the phone's own back swipe. You were reading a picture, you swiped back, and you were out of Moonglade entirely, on whatever you had been looking at before it. Every one of them now holds its place in the phone's history for as long as it is **open**, so one Back closes one thing and leaves what was underneath standing — and *open* means visible: several of these take a fifth of a second to slide away, and a second Back inside that moment is answered here rather than let out of the app while the screen is still on it. Back out of the Folio and the menu screen you opened it from is still there; back out of that and you are on your library. Nothing about the address changes — this is *depth*, not a place, so no link is created and nothing becomes bookmarkable. Looking at lookalikes has worked this way since it shipped and is unchanged; it is simply the first of many now rather than the only one. Bottom sheets — **Sort**, **Advanced Search**, **Actions**, the menu itself — are deliberately not included: a sheet already dims the screen and closes when you tap outside it, which is the way out a full screen has never had. And with nothing open, Back does exactly what it always did and leaves. (2026-09-06)
- **Turning the page on a phone starts you at the top of it.** Tapping **Next** halfway down your library opened page 2 already halfway down — the search box, the **All / Images / Videos** row and the entire first row of pictures scrolled away above a page you had not read a word of, on a page you had asked for. Both arrows land at the top now, every time, and so does stepping off the end of a page inside the full-screen viewer. A page refreshing itself in the background still moves nothing at all, which is the rule that has governed the library since 3.8.1. (2026-09-06)
- **Each of the three tabs keeps its own place.** **Gallery**, **Create** and **Control** shared one scroller, so reading deep into your library and then tapping **Create** dropped you into the middle of the composer, and coming back put you somewhere neither had chosen. Each tab is remembered separately now: leave the library deep and it is still deep when you return, and the tab you switch to opens where *you* left *it*. A pushed screen still parks everything underneath it, so the tab it was opened from is exactly where it was when the screen closes. (2026-09-06)
- **A sheet on the phone holds the page still behind it.** While **Sort**, **Advanced Search** or **Actions** is up, the library behind the dim is latched — it cannot slide around while you are being asked a question — and it is exactly where you left it the moment the sheet goes. The sheet's own list keeps its scrolling to itself. The picture record and the Folio got the same treatment: a flick that runs off the end of either now stops there instead of nudging what is behind it. (2026-09-06)
- **The phone respects the notch and the home bar at last.** The app has been written for years to leave room for a phone's rounded corners, sensor housing and home indicator — the tab bar's gutter, the footer under every sheet, the padding at the top of the picture record — and none of it was doing anything, because the page itself never asked the phone for those measurements. It asks now, on the gallery, on the sign-in page and in **The Loom**, so all of that room appears where it was always meant to. The gallery's own top row of buttons gets the same guard its bottom edges already had. On a phone without a notch, and in a desktop window, nothing changes at all. (2026-09-06)
- **The Folio's own title wears the drawn trophy.** The button that opens it took a real drawn trophy in the 2026-09-05 pass and the chip at the top of the screen it opens was still showing the typed one, so the same door said two different things. One trophy, both ends. (2026-09-06)

- **My Art tells you how your work is actually doing — every piece of it, not twelve.** The panel could only ever report on your top twelve published pictures, and it bought that report the expensive way: twelve separate questions to PixAI every single time you opened it, six at a time, which is why the panel was slow. All it kept from them was one summed figure labelled *VIEWS (TOP 12)*, and the per-picture numbers behind it were thrown away. **View counts are collected by `--sync-artworks` now, along with the titles and likes and comments it already collected**, so the panel reads them off your own machine and every one of the four things you could not have before is simply there: a real **lifetime views** total across your whole published library — counting an animated work once, not once for its still and again for its video; a **view count and a small comparison bar on every published card**, showing at a glance how each picture is doing against your best; a **Most viewed** sort beside Most liked; and the panel opening instantly, over your LAN, with nothing asked of PixAI at all. **Comment counts reach the cards too** — the number was already being fetched for every card and summed into the COMMENTS figure at the top, and had simply never been drawn beside the ♥ where it belongs. A picture the sync has not reached yet shows nothing rather than a confident zero, and when only part of your library has been swept the heading says so instead of passing a subtotal off as a total. (2026-09-06)
- **Moonglade tells you when something takes off.** A quiet picture that suddenly finds an audience used to be something you'd notice weeks later, if at all. When a sync finds one, a single notice appears in the corner — *"◈ Moonwell is taking off — +400 views in the last 24h, about 25× its usual pace"* — and that is the entire feature. It names the one work that is moving and counts the rest rather than listing them, because a notice naming six things is a feed. **It announces and does nothing else**: no view moves, nothing opens, nothing scrolls, and your library stays exactly where you left it. Once per sync, not once per page load, and not again after a reload. A picture is "taking off" when its pace over the window since the last sync is at least **three times its own lifetime average** *and* it has gained at least **25 real views** — so a busy picture needs a genuine surge rather than a good day, and a near-dormant one going from 3 views to 9 stays quiet. **A picture that had no views at all counts too**, and it is the plainest case there is: there is no usual pace for it to beat three times over, so the 25-view floor is the whole of the test, and the notice says *up from nothing* rather than quoting a multiple of zero. An animation is one picture here, not two — its still and its video share every number, and only one of them takes a place in the notice. The first sync of a library announces nothing at all: with no previous reading there is nothing to compare against, and a rule that fires on everything at once the first time it looks is a rule that means nothing. (2026-09-06)
- **Your followers and following are on screen.** Both numbers already arrived with every credit-balance check the app made, and no screen had ever shown them. They sit beside the credits figure in the header, and again in the Control Panel's **PixAI account** window. They report and nothing more — there is no follow button here, and following someone is a change to your PixAI account, which this surface does not make. When the account can't be read they show nothing rather than a confident zero, because *"nobody follows you"* and *"we couldn't ask"* are different sentences. (2026-09-06)
- **Looking at a view count adds one to it — so Moonglade looks rarely, and says so.** This is PixAI's own behaviour and there is no way around it: asking how many views a picture has registers a view. The old design asked twelve times every time you opened My Art, which means opening the panel to check on your most-watched pictures was quietly inflating them by twelve views a look. So nothing that runs unattended looks at all. The fifteen-minute sweep never reads a view count; a **scheduled** run of **Sync published-artwork metadata** skips them too, and the counts have their own row in **Runs itself** — **View counts**, once a week, on by default, doing the counts and nothing else. Turn that row off and the app never touches those numbers again. Pressing **Sync published-artwork metadata** yourself still reads them, because that is you asking, and **`--sync-artworks --no-views`** is there for a hand-run refresh where you'd rather not; **`--views-only`** is the opposite, the counts alone with no re-walk. With **`READ_ONLY`** set the view read is skipped everywhere, by hand included — it changes a number on your PixAI account, so it sits behind the same switch as publishing and deleting. A page that fails is reported as a failed page rather than quietly read a second time, so a sweep adds exactly one view to each work or says it did not finish. The blow-up rule subtracts the sync's own view before deciding anything, so a picture nobody looked at reads as nobody having looked. (2026-09-06)

- **On a phone, the finished picture in Activity opens when you tap it.** A generation lands, the notice appears in the corner, and the row in **Activity** shows its thumbnail — and on a phone that thumbnail did nothing whatever you did to it. It has mattered more since the library started standing still where you left it: that row is the phone's one way from *your image is done* to the image itself. It opens the picture now, the same as the same tap has always done on a computer — the Activity sheet steps aside and the picture's own screen comes up over the app. Nothing about the row, the notice or the library changes. (2026-09-06)
- **My Art says why it is empty.** The titles, tags and like counts on that screen all arrive with the published-artwork sync, so on a library where that sync has never run there is nothing for My Art to list — and it said *"Nothing here yet."*, which is also exactly what it says when you have genuinely published nothing. Two quite different situations, the same silence, with the answer to one of them a single button away. When the cause really is the missing sync it now says so and names the button: **Sync published-artwork metadata**, in the Control Panel under Maintenance — or `--sync-artworks` if you would rather use the command line. Every other kind of empty keeps the plain line: an Animations tab with no videos in it, a Visibility filter that matches nothing, a library that truly has published nothing. Those are all it can honestly claim. On the phone as well as the desktop. (2026-09-06)
- **Opening the banner back up is one movement.** Collapsing the hero banner down to its slim bar has always been smooth. Expanding it again was not: it jumped most of the way in a single frame and then slid the rest, two motions where there should be one. It grows in one now, from the slim row to the full hero, over the same half-second and along the same curve the collapse already used. In a narrow window the last stretch still settles at the end — there the banner is as tall as what is inside it rather than as tall as the window, and that is a height the movement cannot know before it starts. It is a shorter step than the jump it replaces, and in a narrow window the expand had no movement at all before this. (2026-09-06)
- **The restart mascot holds still.** Restarting the server from the Control Panel set the little mascot on the confirm card spinning, endlessly, for as long as the restart took — and it read as wrong rather than busy. It stays put now. The halo pulsing around it stays exactly as it was, and it is still what tells you the restart is under way; whether anything ever takes the spin's place is a question left open rather than answered with the first thing to hand. (2026-09-06)

- **"Delete from PixAI" on a single picture works on every picture now — including the ones it had never once worked on.** PixAI has two ways to delete, and which one it accepts depends on the generation: it will lift one picture out of a batch only while that batch still has another picture in it, and for anything else — a generation that made a single image, or the last image a batch has left — it removes the whole generation record instead, which is what PixAI's own website does. Moonglade only ever asked the first way. So on any generation that made one image, the button had been quietly refused by PixAI **every time since v2.5.0**, and on the last surviving picture of a batch it was refused too; you clicked, something failed, and the picture stayed. Now the app reads the generation back from PixAI at the moment you click and asks the way PixAI will accept. Nothing about this was a change on PixAI's side — the app had been wrong from the day the button shipped. And if that read fails — the network drops, PixAI is having a moment — **nothing is deleted at all**: an app that cannot see what it is about to delete does not get to guess. The same goes for a picture PixAI has already dropped, one its copy of the generation no longer lists, and a video clip, each of which now says so in a sentence instead of failing. (2026-09-06)
- **And it tells you the truth about what it is going to take.** The confirm dialog used to count the pictures sitting in your own library and word itself from that — *"the other 2 images in its batch stay on your account"* — which it had no way to know: a sibling you deleted on PixAI's own website is gone there while its row is still here. It asks PixAI first now and repeats **PixAI's** answer. If the rest of the batch really is still there, it says how many stay. If this is the last picture that generation has on PixAI, it says the whole generation record goes — and **names every file of yours that will move to your trash folder** with it, before you type `DELETE` rather than after. If the generation changes while the dialog is open, the delete is refused instead of doing the other thing. **Any images of that generation you had already deleted on PixAI are left alone** — their files and catalog rows stay exactly where they are. Those exist nowhere but your library, and a whole-generation delete does not change that; it can be one of them or several, and the dialog says how many. Deleting a picture also no longer leaves a way for it to come back: a re-sync used to list images PixAI had deleted and download them straight in again. (2026-09-06)
- **The Actions dropdown's "Delete from PixAI" leaves those same files alone now.** Deleting a selection takes each generation whole, on PixAI and here — and it used to take *every* local row of that generation with it, including the row of a picture you had deleted on PixAI's own website weeks earlier. PixAI has no copy of that one; yours was the only copy of it left anywhere, and a delete of its siblings quietly took it to the trash folder. It reads each generation back from PixAI once before it purges anything now, and any picture PixAI has already dropped keeps its file and its catalog row exactly where they are — the same rule the single-picture delete already followed. The Activity card says how many it kept, so the numbers add up rather than quietly disagreeing. If that read cannot be made — the network drops, PixAI is having a moment — nothing is purged that your library already knows PixAI dropped: a read that failed never widens what a delete takes. What PixAI deletes on their side is exactly what it was. (2026-09-06)
- **When your library finds out PixAI dropped a picture, it writes the date down there and then.** Every time the app reads a generation back from PixAI for a delete — the question the confirm dialog asks before you commit, the delete itself, and the Actions dropdown's **Delete from PixAI** — it records the date on the row of *every* picture of that generation PixAI no longer has, not only the one you clicked, off the answer it was reading anyway. That is what stops those pictures from being presented as ones PixAI still holds, and it costs no extra asking. `--backfill-full-meta` records it too, but only on rows it re-fetches — the ones still missing their prompt or their model details — so on a library you have already filled in, that pass records nothing and a delete is what teaches it. That filling-in is also a step of a plain sync, and **Sync now** is one of the jobs the app runs itself every six hours, so it can happen while you are not watching — on the same terms either way, only ever on a row that was being re-read for its missing details. Nothing else writes it at all: `--reconcile-deleted` works on whole generations that have left your feed and never looks at the pictures inside one, and neither the fifteen-minute published-artwork sweep nor the weekly view-count job touches it. Nothing is removed by any of this: a row carrying that date is one whose file is the only copy left anywhere, and it stays. (2026-09-06)
- **`--delete-task` on the command line is deprecated.** It still works this release and it says so when you run it, pointing at the two places deletion is looked after now: **Delete from PixAI** on a single picture, and **Delete from PixAI** in the Actions dropdown for a selection. Both of those check with PixAI first and move your local copies to the trash folder so your library and your account stay in step; `--delete-task` does neither — it removes the generation on PixAI and leaves the rows behind for `--reconcile-deleted` to find later. Nothing about how it behaves has changed while it lasts: still a dry run until `--apply`, still asking you to type `delete`, still one attempt per task. (2026-09-06)

## [3.8.1] - 2026-09-05 — By Hand
- **A picture finishing no longer throws you back to the top of your library.** You were on page 7, reading; something you asked for ten minutes ago landed — an edit, an enhance, a fix, a scene, a plain generate, an upscale, a video — and the gallery replaced what you were looking at with page 1. Nothing moves under you now: the page you are on, its address, the pictures on it and your place among them all stay exactly where they were, and the finished picture announces itself the way it already did — the notice in the corner, and a row in **Activity** whose thumbnail opens it. On page 1 the library still refreshes where it stands, because that is where a new picture arrives anyway: nothing moves there either, the new one simply appears at the top. **The three views you can be holding open are held still too**, at page 1 as much as anywhere: a picture open full-screen stays that picture rather than quietly becoming its neighbour, a set of lookalikes and a session stack keep the library beneath them exactly as you left it, so closing one still puts you back where you were. **And a page you asked for is the page you get.** Turning to page 2 the instant something lands used to be a race the finished picture could win — your page arrived and was thrown away, and the address slid back to the front of the library. Your own hand wins now, whenever you reach: the page you asked for is the page that loads, keeps its address, and stays. Deleting a picture from its own page behaves the same way — you come back to the page you were reading rather than the front of the library — and if it was the last picture on that page you step back one page instead of being thrown to the start. If you had pictures ticked, any that are no longer in front of you afterwards are un-ticked — after a page refreshes itself and after a delete alike — so a bulk action can never reach something you cannot see; ticking pictures across pages yourself is untouched. **And the phone has caught up.** It never noticed a generation finishing at all, so the credits figure sat at the pre-spend number and no achievement was ever checked; it does both now, under the same rule — the library only refreshes if you are already at the top of it, and never while you are looking at lookalikes. And the race is the phone's too: tapping **Next** the instant something lands used to lose the page you asked for, silently, because the phone keeps no address to argue with — the tap simply did not happen. Your hand wins there now as well, from the pager and from stepping off the end of a page in the full-screen viewer alike. (2026-09-05)
- **The little marks around the app say what they mean now — and nine of them are drawn pictures instead of borrowed typing characters.** Most of the small symbols beside a label had been picked out of whatever the keyboard could reach, so the same shape ended up doing two jobs and some of them said nothing at all. Nine now have a real drawn icon: **search** wears a pair of binoculars *everywhere there is a search box* — the library bar, the command palette, the picture-search on the Folio, the duplicate list, the AI Tools list and the phone — a model's **use count** and the **USER LORA** badge each get their own, an **Entered** contest badge wears a check-badge on every screen that shows one (it was a star on five of them), the composer's **Snippets** button wears quote marks, the phone's **Folio** button wears a trophy where a moon used to sit, **both doors into the Control Panel** — the phone's Control tab and the palette's *Control Panel* row — wear the same laptop-and-cog, so the Panel is one place rather than a gear that also means ordinary settings, every **Collection:** row in the command palette wears a shelf of books, and **every Undo in the app** — Undo, Undo delete, Reset crop, on the desktop and on the phone — wears the same clock winding back. The icons are drawn in the app's own colour rather than pinned to one, so they change with your skin, your hover, and a button that is greyed out. Five more marks are simply better characters: **✎ Edit this**, a purple **♛** on the AI tools that need a PixAI membership (it was a gold star, which this app uses for ratings), **⚔ counts toward The Arena**, **❖ unlocks … skin** beside the Folio's **⚑ unlocks a banner**, and **☁ Publish** in the phone's menu, which was the only Publish in the app wearing the *Edit* pencil. **Printing is one mark now.** Four buttons across the app all meant *print* and wore three different symbols between them — **▤** on the Actions menu (which is also the mark for the masonry layout), **🖶** on the contact sheet and in the Advanced flyout, **🖨** on a picture's own details. All four wear **⎙**. Two marks got their meaning back by being taken off everything else: **◈** means *lookalikes* and nothing else now, and **❖** means the Folio's skin flag and nothing else — leaving **↺** to mean Remix and **⟳** to mean Sync, which is what they always meant. Nothing moved, nothing was renamed, and nothing new is fetched from the internet to draw any of it. (2026-09-05)
- **The buttons that pick your mark show the marks.** In the Control Panel's Branding card — and worse, on the phone, where it was every one of them — a row of buttons that let you choose the mark beside the app's title drew a stand-in diamond instead of the actual picture, so five different marks looked like five identical tiles and you were choosing blind. Each button shows its own mark now, on both screens, and so does the little sample that pairs your mark with your skin. A mark whose picture is genuinely missing shows an empty dashed tile that says so, rather than a wrong picture or the blank button you used to get. (2026-09-05)

## [3.8.0] - 2026-09-05 — By Design

- **The art filters have a room of their own: the Darkroom.** They used to open in a panel floating over the drawer, with the two pictures squeezed into a third of it and the filter swatches crammed three-across in a column beside them — you were judging a filter on a thumbnail. The Darkroom takes the whole window: the filters run down a rail on the left — ours first, then PixAI's, each one showing its own colours — and your **source** and the **filtered** version sit side by side big enough to actually see. Strength and angle sit under them, **Esc** closes it, and it remembers the filter, the strength and the angle you were working with for the rest of the session, so stepping out to change the picture doesn't lose your place. Two buttons change: **Send to image gen** is now **Send to Edit**, because that is where it always sent you — it loads the filtered picture into the Edit tab as its source, and only the label was misleading. And **Publish** is gone: it never worked, it was drawn as the brightest button on the panel, and a dead button that looks like the main one is worse than no button. Publishing returns when there is something behind it. (#48) (2026-09-04)
- **The Enhance drawer is laid out like a drawer again.** Everything lived in one narrow column with an empty third of the drawer sitting beside it: the presets were two-across and tiny, the Generate button was buried halfway down, and a strip of filter swatches promised a picker it wasn't. It is two balanced columns now — the presets three-across in the wide half, your source and the **Enhance** button in the narrow one, with the button pinned to the bottom where you can always find it. The swatch strip and "Open compare view — M1–M7" are replaced by a single door, **Open the Darkroom ▸**. And the line beside the heading — *"Dispatches in seconds…"* — reads as one sentence at last: it was laid out as a row of separate pieces, so it came apart on screen into fragments with the spacing wrong. (#48, #44) (2026-09-04)
- **Change Emotion asks in families instead of handing you a wall.** Picking the expression for a Change Emotion run meant scrolling every expression PixAI ships in one undifferentiated grid, hunting for "the angry one". They are sorted into five families now — **Bright · Soft · Dark · Startled · Playful** — one family on screen at a time, four across, no scrolling: you pick a mood, then pick from a handful. The colour of each family rides the mark on the tile and nothing else, so the grid stays calm. If PixAI adds an expression this app has never heard of, it appears under **More** rather than quietly not being there, and a ★ still marks the ones that need a PixAI membership. (#49) (2026-09-04)
- **The AI Tools catalog leads with the picture.** Every tool sat in a six-across grid of small cards that all looked alike, and the thumbnail — the one thing that tells you what a tool actually does to a picture — was a thin strip above the name. The cards are three across now with the artwork on top at proper size, and the chip saying how much work a tool needs (**1-Click**, **Select**, **Text**, **Language**, **Dual**) sits on the art where you see it before you open anything. Those chips are colour-coded to the app's own scheme — one-click tools are the green ones, which used to be grey, the colour this app uses for "unavailable". Every tool still opens exactly as it did, and one with no artwork of its own still falls back to PixAI's, then to a lettered placeholder. (#53) (2026-09-04)
- **The Darkroom is usable in a narrow window.** In a window too narrow for the filter list and the pictures to sit side by side, the room folded into something you could not work in: the list of filters stood on end and ate the top third of the screen, the two pictures were sized off the width and spilled over their own space — painting straight across the sliders and the buttons underneath — and the third button dropped onto a line of its own. The same room now lies down properly. The filters become one strip along the top that slides sideways, each one still showing its own colours, with the group it belongs to marked at the left. Your **source** and the **filtered** version stack, sized to the room actually left so they always fit and can never cover anything. **Strength** and **Angle** each get their own line with their reading beside them, and **Save to library**, **Send to Edit** and **Reset to source** share one row across the foot, all three readable and all three reachable. Nothing changes in a normal window. (#48) (2026-09-05)
- **The AI Tools pictures are no longer cropped.** Each tool's card art was filled to the card, so a tall or square picture lost both edges and a face near the top of the frame could be sliced clean off. The whole picture is shown now, sitting on a soft blurred wash of itself so the card still reads as artwork rather than a picture stranded in a dark box. The card shape, the corner chip and the **Tier 1** badge are exactly where they were, and a tool with no artwork of its own still falls back to PixAI's, then to its lettered placeholder. (#53) (2026-09-05)
- **The layout switcher is four small marks beside the SIZE slider now.** Picking masonry, grid, hero or timeline used to mean opening the Filters tray and finding a full row of labelled buttons taking up its whole top edge — for a choice you make once and then live with. It is four glyphs in the header instead, ▤ ▦ ▣ ≡, sitting right next to the thumbnail-size slider they belong with; hover any of them and it tells you its name. The layout you pick is remembered the same way your thumbnail size is. **On a phone there is no switcher at all** — the phone has always laid the library out one way, and offering a control that changes nothing was worse than not offering it. (2026-09-05)
- **Looking for pictures that look alike is one thing now, everywhere in the gallery, and it no longer takes your library away from you.** On a computer the ◈ mark is the door on every surface that shows you a picture: on a card when you hover it, in the card's right-click menu, on the big viewer's button row, and on the detail page's row of lookalikes. Whichever one you press, the same thing happens — a small **◈ Similar to [the picture]** tag appears in the search bar with the number of matches beside it, and the lookalikes fill the library's own space. Press the tag's **✕**, or **Esc**, and your library is back exactly where it was: same search, same filters, same page, same place on the page, because none of them were ever touched to show you the matches. Any lookalike's own ◈ moves the search onto that picture, so you can follow a resemblance from one image to the next. The desktop detail page's **Find similar (model)** button is called **Filter by model** now — it never did find lookalikes, it filtered by the model that made the picture, and borrowing the word "similar" made two unrelated buttons look like a pair. **The phone speaks the same way now.** The big viewer's **◈ Similar** button was a message saying a phone pass was coming; it finds lookalikes for real, and they fill the library's own space under the same **◈ Similar to [the picture]** tag — in the phone's search bar, on its own line under the field so the field is still usable. The tag's **✕** puts your library back exactly as it was, and so does the phone's own Back gesture. The picture screen's lookalike row and the sheet it opens both read **◈** now instead of ✧, and its **Find similar (model)** button is called **Filter by model** there too. (#43) (2026-09-05)
- **Opening a session's stack of pictures no longer replaces your gallery.** A stacked card — a dial-in session where you kept re-rolling the same idea — used to swallow the whole library when you clicked it, and getting back meant hunting for Clear. It opens as a window over the gallery instead, and **Esc closes it straight back**: nothing underneath it moved, so there is nothing to undo. Inside, the session's runs are listed down the left as a descent line, each with its own picture count, headed by **All runs** — click one to see just it. Underneath them sit small chips for portrait, video and rated, which narrow whichever run you have picked rather than replacing it. The header sorts by **run №** or by **newest**, and every picture is stamped with the run it came from (r2·3 — run two, third picture) so the order you asked for is one you can actually read. An open stack has its own address, so it can be bookmarked and the Back button closes it. (#34) (2026-09-04)
- **You can choose the type the app is set in.** The Branding tab has a **Type** picker under the marks: five curated pairs, each one face for the italic display voice — page titles, headings, the mark's own line — and one for everything else. Tap a pair and both change at once, across every screen. Both faces come off **your own machine**: nothing is downloaded, nothing is served, and a face a particular computer doesn't have falls back inside the same pair, which is why each one is a short list rather than a single name. The small uppercase monospaced labels never change — they are meant to read as machine type whatever else is on screen. Your pair is remembered *in this browser*, like the popup-blur switch and unlike the skin, so the same account can read Verdana on the phone and Palatino at the desk; it is applied before the page paints, so there is no flash of the old face on the way in. The five pairs themselves are a starting set and will be revisited. (2026-09-04)
- **"Update now" shows the update happening, in the window you pressed it in.** The confirm no longer hands off to a spinner and a vague "updating…" — it turns into the update itself: **pull**, then **applying files**, then **restart**, each ticked off as it really finishes, with how long it actually took. The restart is the one step nobody can watch (the server is away by then), so it shows what your own machine's last restart took rather than a made-up number. The bar only moves when a step really ends. When the third tick lands the window holds the finished list for a moment and then closes itself as the page refreshes into the new version — the refresh is what makes the version at the foot of the sidebar the new one, because until the page reloads the app you are looking at is still the code the update just replaced. The old "Updated Moonglade — done / Added to your gallery" toast, which was wrong on both halves, is retired; the window is the receipt now. An update that *fails* while you are elsewhere still says so out loud, as it always did. A refusal lands in the same window in place of the bar, and says which kind it is: **grey**, the request never reached the server and nothing was attempted; **gold**, come back in a moment because something is still running; **red**, this install will keep refusing until something is changed — with the tool's own words, which are usually the whole fix. (2026-09-04)
- **Moonglade notices a new release on its own now — and tells you.** It only ever looked when you opened the Control Panel, so a release could be out for days with the app never mentioning it. While it is running it now asks about **once an hour**, and when a new version turns up it says so wherever you happen to be: the version stamp at the foot of the Panel's sidebar turns gold as it always has, and a single notice appears in the corner — *"Moonglade v3.7.3 is ready — open the Control Panel to update."* Once per version, not once an hour, and not again after a reload. Opening the Panel still asks for a fresh answer rather than showing you one up to half an hour old, and opening and closing it repeatedly costs nothing. **It only tells you.** Nothing is fetched and nothing is installed until you press **Update now** in the Panel and confirm it: the app does not update itself, and is not going to. (2026-09-04)
- **The mark and the skins are yours from the start.** The Control Panel used to offer a lone row of skins — so the mark beside the title, the most visible piece of the app's identity and something the app has always let you change, simply wasn't on offer. There is now an **Identity** strip: the marks, the skins, and a small sample showing the pair together, because a mark and a palette are judged as one and were being chosen apart. Anything still locked is shown rather than hidden — a gold 🔒 tile that names what unlocks it when you hover over it, the same way the skins have always done it. (#50) (2026-09-04)
- **A ladder's badge now shows how far up it you are.** In the Folio's **All** tab, the row of ten tracks showed each ladder's *first* rung forever — the same ten pictures on your first day and after a year of collecting. Each badge now wears the art of the **highest rung you have earned** on that track, edged in that rung's rarity colour and marked with its number, and it upgrades itself the moment a higher rung lands. A track you haven't started shows its first rung — art and number both — dimmed, so every badge in the row names where you are on it. The badges sit still under the mouse and nothing is drawn around them but the edge itself. Fixed alongside it: every rung on that tab was being drawn **twice** — once in the selected ladder's own grid and again in *Every rung, every ladder* a few hundred pixels below. The duplicate grid is gone; the census lists each rung exactly once, and the ladder you have selected is detailed by the showcase at the top of the tab. (2026-09-04)
- **An update that worked now says so when the app comes back.** Pressing **Update now** ends in the page reloading into the new version — and what came back was the gallery, looking exactly as it did before, with nothing anywhere saying the update had landed. You had to go back into the Control Panel and read the version at the foot of the sidebar to find out. A small note now appears in the corner on the way back in — *"Updated to v3.8.0"* — and waits there until you close it. It is checked, not assumed: the note appears only if the version the app is actually running is the one you were promised. An update that failed or was rolled back says nothing at all, and cannot say it later. It appears once, for the update that earned it; reloading the page again does not bring it back. (2026-09-05)
- **The five skin swatches in the Identity strip show their own palettes.** Each little tile is meant to be the skin it stands for at a glance; two of them were painted by a rule rather than by their palette, so **Moonglade** ended on gold instead of its emerald and **Nightfallen** on a pale lavender instead of the deep plum the whole app's colour was drawn from. All five now read as themselves, and the sample beside them matches. Alongside it, the mark you have chosen is **filled** rather than gold-edged: gold in that strip means *locked*, so the mark you were using and the one you cannot have were wearing the same colour. (2026-09-05)

- **Contests work on the phone now — you can read one and enter it without leaving for the website.** Tapping a contest on a phone used to do exactly one thing: open pixai.art in a browser tab. The Contests screen is the real thing now — the official contest as a wide picture at the top, the community ones as a list under it, and a **MY ENTRIES** count in the corner that turns that same list into just the contests you have a piece in, each saying where it stands. Opening one gives you PixAI's own brief, the prize breakdown and the entry requirements, folded so only the part you are reading is open and the rest still shows its headline figure, with the deadline and one **Enter this contest** button held at the bottom of the screen where your thumb is. Entering opens a full-screen picker: tap as many of your published pictures as you want and the bar underneath counts them and waits for you to confirm — **nothing enters on a single tap**, and the line at the top says which tag gets added and that the piece publishes to PixAI. You can start an entry from three places — a contest's own page, the full-screen viewer, or a published picture's details — and the last two arrive with that picture already ticked. The pixai.art link survives as a footnote on a contest's page, for when the website is what you actually want. (2026-09-04)
- **Fixed: scrolling a contest on the phone no longer drops you into the Control panel.** Open a contest, flick down past the brief, and the whole contest page slid away underneath your thumb — leaving you looking at the Control panel, with the **Enter** button seeming to hover over the wrong screen. What was actually scrolling was the tab you had left behind, which was still sitting under the contest page and still taking your flicks once the page itself ran out. A contest page now scrolls only itself, the tab behind it is held still while any menu screen is open, and **Enter this contest** is fixed to the bottom of the contest page it belongs to. The same fault could also open a menu screen apparently blank — if the tab underneath happened to be scrolled, the new screen was drawn off the top of the display; screens now always open at the top and the tab keeps its place for when you come back. (2026-09-05)
- **There are no contest entry fees, and nothing says otherwise any more.** Entering a contest costs nothing, but three screens still carried a cost line — the phone's picker said *"Entry fee unverified"*, and the confirm boxes on the desktop and at publish time had an **Entry cost** row. Every one of them is gone. (2026-09-05)
- **OFFICIAL and COMMUNITY are the same two colours everywhere now — and the official mark is gold metal.** The two words were coloured one way on the phone and the opposite way on the desktop, so the same label meant a different colour depending on which screen you were holding. They agree now, on the pairing the desktop board was already built around: an official contest is framed in gold there, so its **OFFICIAL** mark is gold too — a small brushed-metal tag with dark lettering, made the same way as the app's own metal buttons, catching the light slowly as they do. **COMMUNITY** takes lavender. If you have asked your device to keep motion down, the tag is still gold metal, it just holds still. Gold goes on meaning the prize, an entry you have made, and a win, on both screens. (2026-09-05)

## [3.7.2] - 2026-09-04 — Out of the Way

- Fixed: **"Update now" no longer refuses over stray files it was never going to touch.** The very first live update was turned away by a personal folder sitting beside the app — with the untrue explanation that the update would overwrite it, when nothing in the release lived at that path. The check now asks the right question of each kind of file: a **tracked file you have edited** still stops the update and is named, because the update really does write that path; an **untracked file or folder of your own** stops it only if the update genuinely needs that exact spot, and then says so honestly — *"an untracked file is where the update needs to write"*. Everything else — a notes file, a scratch folder, a launcher you keep next to the app — is stepped around and left alone, and the activity tracker records how many were passed over. (2026-09-04)
- Under the hood: **the classic interface's leftovers are gone from the stylesheet** (2026-09-04). The rebuilt gallery replaced the old collapsing banner, its living brand mark, the old lightbox chrome, the old Actions dropdown and the old Generate drawer shell one at a time, but every one of them left its styling behind — hundreds of rules for elements the app had stopped drawing years of releases ago, shipped to your browser on every page load. They were traced against both the source and the built bundle, confirmed to match nothing the app renders, and removed, so the stylesheet your browser downloads is smaller. One orphaned constant left over from the website mirror's cookie era went with them. Nothing you see changes.
- **A LoRA you pick now brings its trigger words with it — on the phone as well as the desktop.** Most LoRAs only wake up when their activation words are in the prompt, and until now the desktop drawer made you click **+words** to put them there while the phone offered no way to do it at all — so a LoRA added on mobile quietly did nothing to a picture you paid for. Picking one now writes its words straight into the prompt, the way PixAI's own composer does, and it will not write a word that is already there — so picking, un-picking and re-picking never leaves you with the same token three times. **Removing a LoRA takes its words back out again**, exactly as PixAI does — so un-picking one doesn't leave you paying to generate against activation words for a LoRA that is no longer attached — while sparing any word a LoRA you're *still* using also needs, so dropping one of two that share a word never disarms the other. Your prompt closes up around the gap and is otherwise untouched: a word you reworded, or wrote into a sentence of your own, is your writing and stays put, and **+words** stays on both screens to put a LoRA's words back whenever you want them. Restoring a recipe with **Remix** is untouched: it gives you the prompt that actually made the picture, word for word. (#45) (2026-09-04)
- **A long run of achievement unlocks can be ended early.** When a wave of them plays one after another, **Esc** — or the **skip** chip that appears beside the running count — ends the run: the moment on screen fades out as if you had clicked it, and the ones still waiting are passed over. Every achievement is earned and recorded either way; this skips the show, never the reward. Esc belongs to the parade only while one is actually playing — with nothing celebrating it closes whatever it always closed. (2026-09-04)
- **You can turn off the blur behind popups.** The gallery's popups dim and blur the library behind them, and on a slower machine — a phone, an older laptop — that blur is the most expensive thing on screen for as long as the popup is open. The Control Panel now has a **This device** card with **Blur behind popups**; switch it off and popups keep their dark backdrop while the pictures behind simply stay sharp. It takes effect immediately, even on a popup already open, and it is remembered *per device*: turn it off on the phone and the desktop keeps its blur, because it lives in that browser rather than in your settings file. The same switch is on the phone's Control screen. (2026-09-04)

## [3.7.1] - 2026-09-04 — The First Pull

- Fixed: **the living mark shows one animation — yours.** The old glass-sheen effect (a selectable option back in the classic interface) had been welded onto the mark as permanent furniture, so it played under every treatment you picked — and with the treatment set to "none" it just sat there as a frozen pane of glass. It is a *selectable pick* again — **Sheen**, back on the roster beside Classic — and it sweeps across the art itself rather than lighting the empty square around a transparent mark. *Classic* returns to what it originally was: the star. The resting halo follows the art's own shape now too, instead of glowing as a rounded tile behind it. And the *Eclipse* shadow crosses **in front of** the mark again — the sideways-scroll fix had left it stranded behind the art, where an eclipse is invisible. (2026-09-04)

- **The `/next` codename is retired.** The gallery lives at one address — `/` — and the version reveal on the sign-in page (click the tagline) now shows just the version and its build sha, with no "next" in front of it. A bookmark from the pilot era pointing at `/next` no longer resolves; use `/`. (#51) (2026-09-04)
- Under the hood: **every way a picture enters your library now writes its catalog entry through one piece of code** (#19, 2026-09-04). Seven of them -- a generation, an edit, a video, a video sync, a local import, a recovered task, a storyboard bundle -- each assembled that entry by hand, and they drifted: an earlier pass found the "made from" link missing from all of them at once, and the video paths quietly dropping fields the image ones kept. The September data-loss fix -- collecting a generation twice no longer erases what you did to it -- had to be applied to two of them by name; it is now part of the shared builder, so *every* path keeps your rating, collections, title, tags and published link by construction rather than by remembering to. Each path writes exactly the entry it wrote before, pinned by tests that compare against a frozen copy of the old code. Nothing you see changes.
- Fixed: **AI Tools now shows every tool PixAI actually offers.** The tile grid was a fixed list written into the app, so three tools PixAI has added since — Daily Fortune, Daily Setlog and Mini Mart Ad — had no tile at all and could not be opened, and the “All 28” count had stopped being true. The grid now asks PixAI what exists when you open it, so a tool added tomorrow appears without an update on your side — with PixAI’s own artwork standing in until a thumbnail ships for it. If the list can’t be fetched, the tools you already had render as before rather than an empty window. (#36) (2026-09-04)
- **An animated badge now actually animates.** Badge art could only ever be a still: the server turned every master into a PNG thumbnail, so an animated medallion arrived flattened to its first frame — the same wall the header marks came through in 3.7.0. An animated `.webp` dropped beside a badge's still now plays wherever that badge appears: the unlock moment's medallion, and the Folio of Honors' tiles, rails, ladder heroes and detail sheet. It is passed through exactly as you made it — every frame, its own timing, its transparency — and a badge with no animation beside it is served precisely as before. (2026-09-04)
- **A queued run on the Generate dock now says how long the queue is.** A tile waiting for a worker used to show only the mascot and a moving bar; it now also reads *est. 27s wait* — the queue wait PixAI itself predicted for that model, the same figure the Activity tracker already showed for the same job. It is an estimate of the *wait*, taken once when the job entered the queue: it never ticks down, it is never dressed up as render progress (PixAI reports none), and it disappears the instant a worker picks the job up. (2026-09-04)
- **The overlays reopen instantly, and Health no longer waits on a walk of your library.** Every nav overlay — Health, the Folio, My Art, Contests, the Control Panel, Publish — now paints the numbers and rows you last saw in its first frame and refreshes them behind, rather than showing an empty panel while it loads; anything that actually changes the library drops what it remembered, so a reopen after a publish, an import, a duplicate cleanup, a finished generation or a maintenance job always re-reads. Health's own measurement is kept on the server and re-taken the moment anything moves — a write to `catalog.db`, or a picture you delete or drop into the library folder by hand — instead of on a two-minute timer, with a ten-minute backstop so nothing can sit stale indefinitely; it is pre-taken at startup so even the first look is quick, and hands back the previous reading while it re-measures, so it is never stale and effectively never slow. Alongside it: the page no longer shifts sideways when an overlay opens, the backdrop blur is applied once the open animation has settled rather than re-computed every frame over the live grid — for every full-screen dimmed backdrop in the app, not just the shared overlay one (the resting look is unchanged) — and contest cover art loads lazily. (2026-09-04)
- Fixed: **the living mark no longer drags the page sideways.** With the *Eclipse* mark animation picked, the shadow crossing the mark swung right out past the window's edge and the whole page grew a horizontal scrollbar that pumped in and out in time with the orbit -- on every screen, at every window width. The shadow now sweeps across the mark itself: same disc, same path, same speed, but it can no longer leave the mark's own bounds. Every other treatment on the roster was then checked the same way in a real browser, at both header sizes, and none of them moves the page. *Moon dust* sat past the edge too -- its particle field was drawn wider than the mark on purpose -- and on the owner's call its field is drawn tighter now: the motes orbit closer to the mark and the page never grows the bar. (2026-09-04)

## [3.7.0] - 2026-09-03 — The Third Life: the Folio at 94, and the contest hall

- **One-click updates.** The Control Panel now checks for a new release when you open it, and the version stamp in its sidebar turns gold when one is out — click it and you get the release, its notes, and a plain account of what will happen before anything moves. Pressing **Update now** pulls it, installs dependencies only if they changed, restarts the server, and reloads your tab when it's back. Nothing is ever applied silently, and if your checkout has local edits, sits on a branch, or is mid-job, it says so instead of touching it. Updating by hand still works exactly as before. (2026-09-01)
- **A command palette and a real keyboard layer for the desktop gallery.** `Ctrl/⌘ K` opens a search-anything palette — jump to the Library, the Loom, the Control Panel, Contests, My Art, Health, the Folio or any of your collections; switch layout or fold sessions into stacks; open the Generate dock, jump to search, run a sync, claim waiting credits; and, whenever a picture is focused, act on it with the same actions its right-click menu offers. Type to filter, arrows to move, Enter to run. Alongside it: `/` jumps to search, `N` opens the Generate dock, `G` then `L`/`S`/`C` goes to Library/Storyboard/Control Panel, `R` re-rolls the focused picture, `?` shows the whole map, and `Esc` closes whatever is on top. **`R` and "↻ Again — new seed" never spend anything** — they load the picture's own recipe into the composer with a fresh seed and stop there; you press Generate. Global keys stay out of your way while you're typing in any field. (2026-08-31)
- **The mark in the header is alive again — bigger, and it finally wears the animation you picked.** The Control Panel has always let you choose one and nothing ever showed it; now the header does, and the marks themselves are considerably larger (every surface that shows one grew to match). The roster is the ten that survived a two-round design pass, each rebuilt so it scales with the mark instead of looking loose at the new size — including **Moon dust**, a drifting particle field, and a **Glow** you can colour and aim. Two new sliders set the speed and size of whatever you pick, and the Control Panel's preview now shows the real thing rather than an imitation of it. Marks can also be **animated `.webp` files** now, so a mark you animate yourself just plays. (#24) (2026-08-31)
- **The sign-in page wears your Banner art.** The Branding tab's login slot has been croppable for a while but never actually showed up anywhere — the login card wore the small mark instead. Now the login banner runs full-width across the top of the card, above the title, exactly as the slot's 1920×480 crop is cut. A fresh install is dressed too: with nothing cropped yet, the shipped default art serves. (#25) (2026-08-31)
- **Claiming a daily reward now leaves a line in the activity tracker** — "+30,000 credits claimed", alongside your generations and jobs, so the day's rewards are part of the same record instead of a toast you might have missed. Claimed from the header pill or from the popup, it lands the same way, and it survives a reload like every other tracker line. (2026-08-31)
- Changed: **the video channel's second option now says what it does — "Private", works can't be published.** It read "Enhanced — for professional creators", which described a membership tier rather than the effect; PixAI renamed the same channel to Private, and the drawer, the Loom's per-shot Channel select and the CLI's help now match the site. Nothing about what gets submitted changed — the same field, the same behaviour, clearer words. (2026-08-31)
- Fixed: **a reward claimed in another window no longer strands its dialog.** The claim modal used to sit open offering "+0" after the reward had already been claimed elsewhere (or otherwise vanished upstream); it now closes itself, and a zero-value claim can never be offered in the first place. (#52) (2026-08-30)
- Fixed: **collecting a generation twice no longer erases what you did to it.** If the app picked up a finished generation again -- a relaunch re-checking a task it had already fetched was enough -- it rebuilt that picture's catalog entry from scratch and wrote it over the top, blanking the published link, title, rating, collections, tags and score you had put there. (Found live: a published piece lost its link to the published artwork.) A finished generation is now recognized as already collected and left alone, and if anything does re-fetch it, your own fields survive the write. (2026-09-03)
- **A contest's page now tells you what the contest actually wants.** Opening one shows PixAI's own brief in full — no longer cut off mid-sentence — alongside a prize breakdown that reads tier by tier (what each rank pays, how many people place there, what the pool comes to) and the entry requirements: the tag your piece must carry, whether particular models or LoRAs are required, the rules document if there is one, and how the winners get chosen. You can read the whole ask and decide, without leaving for the website. (2026-09-03)
- **Contest entries are counted once, and every screen agrees which contests exist.** A review pass found the app reading the contest board four different ways, so a contest far enough down the list could be shown to you and then refused as unknown when you tried to enter it — and an entry could be recorded twice, nudging the contest badges along early. One shared reading of the board now serves every screen, an entry is recorded once by whatever made it, and a contest deadline shows the same date the rest of the app shows. Opening Contests no longer holds the window while it checks. (2026-09-03)
- **Honest words on the publish screen.** It used to say entering a contest at publish time was free; PixAI has never told us whether entry costs anything, so it now says so instead of guessing. A failed entry no longer claims nothing was submitted when the truth is that it might have been — it points you at My entries to check before you try again. (2026-09-03)

- **The overlays open fast again on a modest machine.** Folio, My Art, Contests, the Control Panel and Publish were each doing real work before they would paint — a full walk of your library's metrics, a live pull of the contest board, a complete contest sweep — on every single open. They now reuse a recent answer instead of recomputing one, the Folio's badges load as you scroll to them, and the Control Panel shows its frame immediately rather than nothing at all while it waits. Same numbers, same freshness where it matters; the wait is gone. (2026-09-03)

- **Contests became a workbench: enter from the app, and track what you've entered.** Contest cards now open a real page inside the app — banner, prize pool, both dates with a countdown that goes gold in the last 48 hours, a preview of the entries, and the winners once results land. Entering happens in three places (a contest's page, a published piece in My Art, or right at publish time — picking a contest while you publish now genuinely enters the piece, and says so if the entry itself doesn't land) and every one of them funnels through the same explicit confirm, because PixAI offers no way to withdraw an entry. A new **My entries** tab lists every contest you have a piece in with its deadlines and result dates, and opening it really does refresh from PixAI — so an entry made on the website, or a result decided while the app was closed, shows up on the next open rather than whenever something else happened to look. Desktop for now; the phone gets its pass next. (2026-08-31) And when a wave of achievements lands at once, they now play as a parade instead of one flat summary: each one takes the stage with its full moment, then settles into a shrinking stack behind the next, with a running count keeping score. (2026-09-03)
- Fixed: **an earned achievement stays earned.** Badges measured against your library's live counts could quietly un-earn themselves after a cleanup pass shrank a number back under its threshold — the honor record is now append-only: once recognized, always yours. Also fixed alongside: the skin picker's unlock check now agrees with the Folio about what's earned (a latent mismatch that would have refused future unlocks the Folio showed as won). (2026-08-29)
- Fixed: **tapping a picture on the phone opens the full-screen viewer again**, the way the mobile design always drew it — a regression had routed taps to the Details page instead. Details stays one tap away inside the viewer, and if the gallery shifts underneath a tap mid-reload, the tap opens Details rather than doing nothing. (2026-08-29)
- Fixed: **Publish, Similar, and Upscale no longer open invisibly behind the lightbox.** The full-screen viewer had quietly outgrown the layer the overlays live on, so opening any of them from inside it looked like nothing happened — the panel was there, painted underneath the picture. The whole overlay layer now sits above the viewer (with every stacked modal moved in step), and a test guards the layer order so this class of bug can't silently return. (2026-08-29)
- Fixed: the **Contests window fits its prize chips again** — big official pools and the community prize-plus-vote pairs were crowding out of the cards; the window returned to the shared overlay width, giving each card room. (2026-08-29)
- Fixed: **printed contact sheets have real margins** — the art was bleeding to the paper's edge; the print area now carries its own margin as well as the page rule, so every engine and print dialog honors it. (2026-08-29)
- Fixed: the **bulk Actions menu can no longer run off the bottom of the screen.** Opened from the phone's bottom sheet, its tail items — the delete pair — could land past the edge with no way to scroll to them; the menu now flips above its button or pins itself on-screen, scrolling internally when space is tight. (2026-08-29)
- Fixed: **your own mark shows cleanly in the header.** When the mark is a real (transparent) logo, the accent-colored square and centered "M" carried over from the original mockup used to peek through around it; the mark image now stands on its own, keeping its slow 3D tilt and sheen. (2026-08-27)
- Fixed: **signing in no longer cuts off its own send-off.** The mascot's pop-in and the "the gallery is waking" line now get their full beat before the library loads, instead of being skipped past the instant login completes (a real sign-in returns almost immediately, where the mockup's demo ran on a timer). A failed sign-in is unaffected — it drops straight back to the form with the error. (2026-08-27)
- **The new PixAI models price and generate correctly — the previewed cost matches what you're charged.** PixAI's 2026-08-25 platform overhaul split its image models into two families that take different generation settings, and the app was sending the wrong family's settings *and*, worse, quoting a price with one shape while submitting another — so the number you saw before generating could differ from what you actually paid. Image generation now sends each model family exactly the settings it expects, and sends the **identical** shape when quoting the price as when charging, so preview equals charge. (2026-08-27)
- Fixed: **Private videos stay Private on the new platform.** PixAI moved the video privacy switch to a new top-level field; the app now sends it — while still sending the legacy field too, so privacy can't regress — matching what the site itself submits. (2026-08-27)
- Changed: **image upscale (Hires) now runs 20 denoising steps** (was 26), matching PixAI's current default for the same visible result. (2026-08-27)
- Fixed: the **Generate drawer no longer feels sluggish**, and the price stops reloading as you type. The app was re-fetching each model's generation profile from PixAI on nearly every keystroke because the cache was keyed to a value that changed every request; it now remembers each model version's profile for an hour, so the drawer stays responsive and the price settles. (2026-08-27)
- **Start the artwork download from any device on your network.** The one-time art-pack download that dresses a fresh install used to be startable only at the server's own keyboard, so a phone or tablet that opened Moonglade *before* the PC ever did sat on an undressed library with no way to fix it — you had to go to the machine. A signed-in device on your network can now kick it off straight from its own Setup Wizard, and watch the real progress while it runs. Nothing else loosened: you still have to be signed in, it still fetches the one pinned, checksum-verified pack to the one place it belongs, and it still runs one download at a time — a second device asking simply joins the one already in flight instead of starting another. (2026-08-26)
- Security: some easter-egg triggers are now recognised only at the server's own keyboard. They were never worth anything — they light up a bit of flair and nothing else, they unlock no feature and spend nothing — but they could previously be nudged from any signed-in device on the network without the moment that earns them. Nothing you can *do* in Moonglade changed, on any device. (2026-08-26)
- Fixed: in the video Generate drawer, the **@image/@video reference chips no longer pile up** when the prompt field loses and regains focus — each focus-out used to wrap every chip in another copy of itself (a stack of icons deep, in the owner's QA recording), and a field corrupted by the old behavior now **repairs itself** on the next edit instead of needing a reload. The piled-up chips were visual only — the prompt a paid generation carried was always correct. Fixed alongside: hovering a chip's **thumbnail preview now opens beside the chip** instead of popping far away or off-screen (the dock's styling was hijacking its positioning). (2026-08-25)
- **Find Moonglade on your network — Bonjour/mDNS discovery.** The server can advertise itself on your LAN, so a phone, tablet, or any Bonjour-aware browser **sees “Moonglade” and taps it** — no more typing an IP — and the app owns its own name (`moonglade.local`) instead of borrowing the PC’s. A new **Bonjour** card in the Control Panel (under Server) is the one place to set it: broadcast on/off, reach (this PC vs the LAN), port, and the advertised name, with a live status line and a **Copy / QR** of the reachable address (scan it with the iPad). Broadcast and name apply instantly; changing the reach or port restarts the server. Off by default — it advertises only when you turn it on and the server is bound to the LAN, and it widens reachability only, never trust: a discovered `moonglade.local` still has to sign in. Needs the optional `zeroconf` package; without it the app is unaffected, it just doesn’t broadcast. (2026-08-25)
- Under the hood: the server now shuts down **gracefully** (a real `make_server`/`shutdown` rather than a hard process kill), so Stop/Restart flush cleanly — which is also what lets the Bonjour goodbye fire on the way out. Host, port, and the Bonjour settings now live in `config.json` (written by the chip), no longer hand-edited in the launcher’s `serve.txt`. (2026-08-25)
- Fixed: a finished generation could **land late in the Activity tracker** when you switched away from Moonglade to another tab while it was still running — for instance, flipping to pixai.art to watch the render finish there. A backgrounded browser tab throttles its own timers, so the completion poll effectively slept until you returned, and the spinner cleared only when that throttled timer next fired (it usually lands the instant the task finishes). Refocusing the tab now **immediately re-checks every in-flight task**, so completion lands as soon as you come back. The refocus check is a read of task status, never a resubmit, and cannot fork the completion poll (it clears the pending timer before re-firing the single loop); the same pass also closes a latent double-completion that a generation's own completion callback could trigger if it threw. (2026-08-25)

## [3.6.0] - 2026-08-24 — The Dial-In: series-aware browsing, on internals rebuilt to one road each

- **The dial-in, named.** When you chase a detail across a run of near-identical generations, the app now sees the *session*: each card and Image Details shows which version of the run it is and which output of its batch (`· v3 · 2/4`), and Image Details gains a **Session** strip — the whole dial-in laid out task by task, what changed at each step, with long reroll runs folded away and the one you're viewing lit. Series get a real name pulled from your own prompts (your character, not the filename). Same convention PixAI uses for its own downloads.
- **Stack a whole session into one card.** A new **Stack sessions** toggle (beside the layout picker) folds each dial-in series — and each multi-image batch — into a single **stacked card**, so the grid shows one cover per session instead of a wall of near-identical siblings. Each stack wears a badge (`SERIES · 4 versions · 12 images`, or `BATCH · 6`) and opens *into* just that session's members rather than the lightbox. Off by default; flip it back and every image is its own card again, exactly as before. Exporting a stack's CSV carries the stack, not the whole library.
- **Image Details, rebuilt to its design.** The picture sits still on the left; the record on the right is the only thing that scrolls — the page itself never does, and a wide image no longer stacks the record on top of itself. The headline is a quoted excerpt of the prompt (never the filename, which keeps its own ledger row); the main actions (Download, Publish, Copy prompt, Upscale, Delete locally) sit under the picture; the rest are grouped below the record, with the rarely-used ones in a quiet row at the end. An inline **Similar** strip shows the eight closest pieces by eye when the similarity index is built. Rarely-needed generation details fold away behind “More details.”
- **The card placard grew up.** The filename — word salad cut mid-word — is gone as the card's title. Each card now carries a small **accession stamp** (the day and time you made it, in your timezone, and the model), and a piece from a multi-image batch shows a **sibling strip**: tiny thumbnails of the batch's other outputs with the one you're looking at lit — so two siblings are finally telling apart at a glance. A real title you've typed appears above the stamp; nothing machine-written ever goes in that slot. The strip steps aside at the smallest thumbnail sizes. **View Batch** in Image Details works again for organized libraries.
- **The gallery remembers your page.** The address bar carries `?page=N`, so a bookmark, a reload, or the browser’s Back button returns you to the page you were on — including after closing Image Details, which used to drop you back to page 1. **Arrow keys** walk the grid (Up/Down go to the card actually above or below you), Enter opens the lightbox, and Right on the last card flips to the next page.
- **Lightbox: the picture is as big as it can be.** It fills the screen on whichever side is tighter, or shows at actual size if it fits — no more squares at half the screen. Publish wears the metal. And a portrait **video** no longer grows off the bottom of the screen.
- Fixed: dates now show **your** day, not UTC's. PixAI timestamps everything in UTC and the app was displaying that raw day, so anything you made in the evening filed under *tomorrow* — about half the library was a day off, and those pieces never landed in the Timeline's "Today" band. The card caption, the Timeline bands and Image Details all read the day in your own timezone now.
- Added: a video that fades in from black no longer gets a black thumbnail — the poster is now the clip's first *representative* frame, not a fixed half-second mark. And a **Rebuild poster** button in a video's Details re-extracts one clip's thumbnail on demand, so a bad poster is a one-click fix instead of a full thumbnail rebuild.
- Fixed: **a video you start on your phone now shows up in Activity** like everything else (2026-08-23) — it was rendering and billing perfectly, just invisible to the app's own job list, the Activity tray and the tidy-up that closes out abandoned tasks. And a long render now eases off its status checks on **every** surface at the same pace: every few seconds at first, then slower after twenty minutes, slower again after ninety, with the same "taking longer than expected" and "still going — unusual" notes wherever you started it. **Upscale** joins them: it was billing and delivering fine, but it never showed in Activity either — which is exactly what its own “watch it in Activity” message had been promising.
- Fixed: a video **Remix** whose references were uploads (not in your library) no longer silently inherits the *previous* remix’s reference tiles into the new, paid render. Every remix now writes its reference banks authoritatively — image, video, and audio — so an unrecoverable ref clears the slot (and says so) instead of leaving a stale one from the last clip to be priced and generated.
- Fixed: a **reference video** made from library images no longer re-uploads them to PixAI first. The upload was running PixAI's content scan a second time on art it already hosts, which is what refused some frames the website accepted (403). References now go through as-is; the upload survives only as a one-shot fallback if PixAI rejects an id outright.
- Fixed: six Generate-dock niggles — **History** is reachable on short windows (its button used to hide with the run strip); a rapid second tile click can't land the older recipe; the cost re-check refusal now shows in the dock instead of being swallowed; a stray price lookup no longer fires after leaving Edit/Fix; a hovered run tooltip can't linger after the strip unmounts; a scene with no selector options no longer errors.
- Fixed: **Upscale no longer asks for a model** — it never should have, since PixAI's own upscale dialog has none (2026-08-23). The "choose a model" control is gone entirely: an upscale now always uses the picture's **own** model automatically, exactly like the site. And when there's no price to show, the cost line explains the **real** blocker — *"already at PixAI's size ceiling for Hires"*, say — instead of the misleading "the cost appears once this image has a model", which was the wrong explanation on a picture whose model was never what stood in the way. A related trap is closed too: a picture already at the ceiling can no longer be dragged into a paid same-size re-render by switching methods.
- Fixed: an over-ceiling **enlarge/upscale ratio is now named in the receipt** instead of being lowered in silence (2026-08-24). When your requested ratio tops out at the picture’s size ceiling — a 1400×784 source caps Hires at 1.4× — the adjusted-cost receipt now records *asked 1.9, used 1.4*, the same disclosure the width / steps / CFG / count clamps already make. What is submitted and billed is unchanged; only the disclosure is new.
- Fixed: **the cost badge and the button under it can no longer disagree**, and every cost line now waits for a price that belongs to what you are about to submit (2026-08-23). The price you are quoted and the job that is actually submitted are built once, by the same code, and handed to both — before, the badge worked one out and each **Generate / Edit / Fix / Upscale / video** button worked another out for itself, so a quote could describe a slightly different job than the one you paid for. The guard that stops a settled “FREE” from carrying a *different*, chargeable job used to live on the video drawer alone; all six cost lines share it now, so a setting changed a moment before you click can’t ride the old quote — and after any submit the price is re-checked, because the tickets it just spent are gone. Knock-on fixes: picking a model by name in the Loom prices properly instead of a permanent “couldn’t verify the cost”; **Upscale** shows a price for pictures whose model your catalog doesn’t know (it was quoting nothing while still offering the button); an **Edit** instruction no longer blanks the cost and greys out ✦ Edit on every keystroke (an edit’s price can’t change with its wording); and on a read-only install a blocked generation stops **before** the app talks to PixAI at all rather than after.
- Fixed: importing a task **by id** now says *already in your library — nothing new to fetch* when the task is already in your catalogue — on desktop **and** on mobile (the phone Control panel had still read the misleading “imported — 0 added”) — instead of the wrong count. And on mobile, **Create ▸ Video** and the **LoRA picker list** scroll again (both were stuck — a touch-drag couldn’t start a scroll). (2026-08-23..24)
- Fixed: **`--update` now builds missing thumbnails** (previously only `--sync`/server-start did), so batch tiles show right after a plain update. (2026-08-23)
- Fixed: **the browser tab icon loads again** across all three served shells — gallery, login, and **the Loom** (2026-08-24). They asked for `/branding/favicon.ico`, but no `.ico` bytes ship — the favicon is a plain `favicon.png` — so the tab icon 404’d on every page, including the pre-sign-in login screen; `rel=icon` now points at the PNG through the same public `/branding` route, and the mobile-web-app meta is current (the modern `mobile-web-app-capable` sits beside the retained Apple one for older iOS; the Loom shell carries no meta block, so none was invented).
- Fixed: the **login fields** (username, password, confirm password) carry accessible names now, so a screen reader announces each one. (2026-08-24)
- Fixed: **the grid's right-click menu was dead.** Every action on it — Edit, Send to Video, Remix, Find similar, Copy id, Open details — silently did nothing, because the menu closed itself on the very mousedown that was meant to fire an action, unmounting before the click could land (which is why "Remix from Details" worked but "Remix" on the menu didn't — Details' Remix is a separate button). The whole menu works again, and a **video's** menu gains **Rebuild poster** — the same on-demand poster re-extract as Image Details, now one right-click away. (2026-08-24)
- Added: **My Art marks a piece PixAI flagged as Sensitive.** An amber **Sensitive** pill now sits beside the Public/Private badge — read from PixAI's own moderation flag, not guessed — so a moderated work is no longer shown as a plain "Public". `--sync-artworks` backfills the flag for everything already in your catalog. (2026-08-24)
- Fixed: **the Animations tab was empty.** A synced video was tagging the *source image's* catalog row instead of its own, so nothing matched the Animations filter and animated works never showed; `--sync-artworks` now tags the video's own row (by its `videoMediaId`) and they appear. (2026-08-24)
- Fixed: **signing in on a deep link returns you to that exact page and image.** The front-door login redirect kept only the path, so opening something like `/?page=5&image=…` while signed out bounced you to page 1 after login — the query string is preserved now. (2026-08-24)
- Fixed: **the daily-reward claim keeps offering itself until you actually take it.** The claim popup used to show once and, if you dismissed it, never come back — not on a reload, not on returning to the tab — so a reward could sit unclaimed behind a toast you'd closed a single time. It now re-appears on a reload, on moving between the gallery and the Loom, and when you come back to the tab, and stops only once you claim. It still stays quiet as you move between in-app panels — no popup-on-every-click. (2026-08-24)
- Improved: the achievement-unlock celebration — a larger, crisper badge medallion (kept phone-safe on small screens), the mascot rests higher above the card, a gentler tier glow, and the badge now loads from a cached thumbnail so the toast appears instantly instead of pulling the full-resolution art.
- Under the hood: **the catalog road — opening `catalog.db` and upgrading its schema are two separate acts now, and the web routes have stopped writing their own SQL** (2026-08-23..24). Every read of your catalog used to re-run the whole schema-upgrade script first — forty-one statements, at every one of some thirty-nine places that open the file — so listing a page paid for an upgrade that had been finished for months. The upgrade now runs **once per process**, the first time a catalog is opened, and every later read just reads; a library from an older release still upgrades itself on first touch exactly as before. Separately, eleven web routes had been reaching past the catalog helpers to write SQL of their own — the delete preview, My Art, the lineage panel, the History feed and the rest — and each is now a named question asked of one place. And the two-dozen-odd helpers underneath them, which had each still opened a connection by hand through a deprecated shim and closed it in a `finally`, now open through the one `catalog()` context that closes the connection and rolls back an uncommitted write for them — so a helper that missed a close on some error path can no longer leak one. With its last caller gone, the `_connect` shim is retired. Nothing you see changes; the same reads and writes, opened one way.
- Under the hood: **everything the app says to PixAI now leaves through one named door** (2026-08-23). There was no such door before: a bare connection object was handed down through some seventy functions, and the five pieces of code that actually spoke to PixAI each re-derived the rules from it — including the one rule that costs money, that a generation is submitted **once and never re-sent**. That rule now lives in a single place with no way to ask for the unsafe version, and it is checked from both sides. The test suite gained a stand-in PixAI that answers only what a test asked it to and refuses everything else by name, so "the tests never touch the network" is now built into the shape of the thing rather than maintained by hand in three hundred places. Nothing you do changes.
- Under the hood: **your account id now rides the connection instead of a slot the whole module shared** (2026-08-24). When the app connects to PixAI it works out which account the key belongs to; that id was being kept in one module-wide value every part of the code read from. The single helper that builds the history-feed request — the one that pages backward through your library — couldn't see the connection at all, so it had nothing to read but that shared value, which is what kept the value alive. It is handed the id now, taken from the connection the run authenticated as, and the four other places that read the shared value (the published-artwork list, the artwork-sync check, the account read-out, and the gallery's "my LoRAs" filter) take it off the connection too. What goes on the wire is identical — same account id, same request — and the value survives only as the place the connection is first told its own id. Nothing you do changes.
- Under the hood: **the last six PixAI reads now leave through the same one door as everything else** (2026-08-24). When the app's single connection to PixAI landed, most calls moved onto it, but six read-only lookups were left still hand-building their own request and speaking to PixAI directly — reading one task back, your bookmarked models, a model's name, a version's base model, a version's default sampler settings, and your published-artwork list. They ride the one client now too, so *every* PixAI call goes through the single place. The request each one puts on the wire is byte-for-byte what it was — same operation, same captured id, same variables (the published-artwork call's extra CSRF header included) — and the test suite's stand-in PixAI answers these six the same way it answers the rest, so the "tests never touch the network" guarantee now covers them by shape. Nothing you do changes.
- Under the hood: **the command-line create commands were measured against the app's one price/submit road and deliberately kept on their own** (2026-08-24). The web app builds, prices and submits every generation through a single piece of code, so a quote can't describe a different job than the one you pay for; the four command-line creators — image, image-to-video, reference-video and edit — were each read in full and checked against it, and left separate on purpose. They carry things that shared road has no way to express without changing what actually goes to PixAI: forcing a specific free card, handing in a raw parameter block verbatim (how `--task-id` recovery banks a submit shape), and their own size limits and model defaults — so routing them through it blind would quietly alter a real, paid submission. The result is a new test that pins exactly where they already agree (the plain case) and every place they don't, so a later attempt to merge them trips a guard that names what would have changed rather than discovering it on a spend. The commands themselves are untouched — same preview, same `--confirm`, same wire. Nothing you do changes.
- Under the hood: **the app asks what a generation costs from one place now** (2026-08-23). The Loom had nine separate hand-written copies of that request — the three Generate tabs, the Fixer, the cost-to-finish pill, the batch confirm — each with its own idea of what a dropped connection meant, and the gallery had a tenth. They share one now, and it draws the line the money depends on: a refusal the server actually sent is an answer, while a request that never arrived is "couldn't verify" — which is what turns the badge red and makes a confirm still ask before it spends. What each surface does with the answer is untouched, deliberately: the standing cost estimate still runs off its own warm cache, and "Generate all" still re-prices every shot fresh in the moment before you confirm. Nothing you see changes.
- Under the hood: **every part of the app that scans your library folder now uses the same scanner** (2026-08-23). Ten of them — the duplicate audit, `--organize`, `--import-local`, the Health page, the disk counter, resume, the Similar index and three more — each walked your folders with their own private list of what to skip, which is how a fix twice reached some of them and not others. They share one scanner now, and each still sees exactly the files it saw before; the places where two of them deliberately differ (the Similar index reads fewer file types, for instance) are kept and written down rather than quietly merged. Nothing you see changes, with one cosmetic exception: `--import-local`'s progress line now counts the media files it found instead of every file it looked at.
- Under the hood: **every ffmpeg and ffprobe call now goes through one place** (2026-08-23). Seven separate spots each decided for themselves whether the tools were installed, how long to wait for them and what to do when one failed — and they disagreed, including two that asked the same question about a clip's length and answered it differently. Video thumbnails, the faststart remux, the frame handoff, the Footage tab's duration and the Loom export now share one answer to each. "ffprobe isn't installed" is now something the app can *see* rather than something each spot happened to survive, so an export on a machine without it degrades on purpose, the way it already promised to. Nothing you do changes.
- Under the hood: the gallery front end now makes **every** call to the app's own server through one place, which decides once whether a reply is an error — the app's spending routes deliberately refuse with an "OK" status and an error in the body, and forty-six files had each been guessing at that rule for themselves, four of them from hand-copied helpers that disagreed. Nothing you do changes; failures that used to be swallowed silently in a few corners now surface. The library bar was rebuilt around the same idea — it takes the library as one thing instead of thirty-one separate pieces, and thirteen dead props that nothing had read in months are gone. (2026-08-23)
- Under the hood: **each web route now states its own permission level** — public, signed-in, or must-be-the-server-machine — right where the route is written, and one gate enforces all three. The permission used to be spelled out in a test file that mirrored every route by hand, with the strictest tier additionally re-typed as a check inside each of the handlers that needed it; a route could be added without one, or quietly lose one, and only a full test run would say so. Now a route with no stated permission stops the server at startup instead. Nothing about who can reach what changed — same refusals, same wording. (2026-08-23)
- Under the hood: **`catalog.csv` is retired as a moving part** (2026-08-24). The legacy auto-seed that rebuilt your catalog from a stray `catalog.csv` on startup is gone — it was a footgun (a stale CSV left in the folder could silently re-seed over the live `catalog.db`, which is the one source of truth), and it had never actually been needed. The command-line `--export-csv` dump goes with it. The gallery's **⬇ Download catalog (CSV)** browser download is untouched — that's a live, on-demand export, not a file the tool keeps on disk. Nothing you do changes.
- Under the hood: **the `--organize-adv` alias is gone** (2026-08-24). It did exactly what `--organize` does — a back-compat spelling with no reason left to exist; `--organize` and `--undo-organize` are unchanged.
- Under the hood: **the Similar index's embedded Postgres waits longer to start** (2026-08-24). `pixeltable_pgserver`'s start timeout was widened from 10s to 90s, so building the semantic-similarity index no longer fails on a busy machine where a cold Postgres takes a few extra seconds to accept connections.

## [3.5.0] - 2026-08-22 — Across the Bridge: the Mirror opens PixAI's AI Tools and Enhance, a History dock, Remix, four gallery layouts, and the art goes incognito

Moonglade now crosses into the half of PixAI that only a logged-in browser could reach — the **Mirror** files your work into your pixai.art library, and with it on, PixAI's own **AI Tools** and **Enhance** workflows open up inside the app. Creating gains a memory: **Remix** any picture or clip back into the composer, and a **History** timeline of everything you've made, with what it really cost. The library learns four **layouts** and a density slider, Details shows the whole generation record, and the default art now ships as a pack that keeps its secrets.

**Updating an existing install:** first launch after this release downloads the new art pack (about 685 MB, verified before use) and moves the contents of your old `branding/` folder into the app's new arrangement — moved, never deleted; anything unrecognized stays where it was, and every move is logged. The paths the app asks for (`/branding/…`) are unchanged, and your own files still win over the packed defaults. If the Gem Tome was your active mark, the app falls back to the default mark — it's retired from the roster (a 2026-07-23 ruling, finally executed).

### The Bridge
- **Mirror to PixAI website** (Control Panel → Maintenance). An optional toggle that files each new generation into your pixai.art web **library**, not just your local backup. It rides your own logged-in browser session — read locally from Chrome/Edge/Brave and sent only to pixai.art, renewing itself — and files generations under the website's content policy rather than the stricter mobile-app one. Off by default; when off, nothing changes. **Connect** reads the session; the toggle can't be switched on without one. `--mirror-check` verifies the renewal from the CLI without spending. Every spend guard still applies: read-only mode blocks it, each submit creates exactly one generation, and if the session is unavailable it refuses — spending nothing — rather than silently falling back to the API key. If the server was down while you generated on the website, the mirror catches up on its own at the next start.
- **AI Tools — PixAI's 28 one-image "scenes", in the app.** Turn a character into a plushie, a tarot card, an SSR gacha pull, a magazine cover, an acrylic standee, a giant statue, a visual-novel screen, and more. A **✦ AI Tools** entry appears in the nav **only while the Mirror is on** (off, there's no entry and no hint) and opens a searchable, tier-tabbed catalog; pick a scene and the Generate drawer builds a **scene generator** for it live — one-click tools just Generate, others offer their real presets (tarot's Major Arcana, the fantasy classes), a language choice, a name/caption field, or a **second character**. Each runs on the Mirror — the only credential these tools work on — and the runs/History reel shows the result and its real cost. The scene list and every control come live from PixAI, so the catalog self-updates.
- **Enhance — PixAI's one-click workflows, behind the same gate.** Background removal, line-art, sketch coloring, hand-fix, face-enhance and change-emotion run only on a logged-in browser identity, so the Generate drawer's **Enhance** sub-tab offers them as selectable presets that work **while the Mirror is on** (off, the sub-tab says so and points at the toggle). All six were re-verified end to end; four had silently stopped working while still charging, and **Change Emotion** — the one preset with a control — was sending a malformed request (charged 2,000 credits, refunded within the hour, image unchanged). All six now work; Change Emotion offers the full **35-expression** set with the **25 that need a PixAI membership** marked. Each spends credits and **no free card covers a workflow task**, so the price shows before you generate. Wiki: [Generating → Enhance](https://github.com/Nelnamara/moonglade-athenaeum/wiki/Generating).

### Creating
- **↺ Remix** ([#4](https://github.com/Nelnamara/moonglade-athenaeum/issues/4)). Load a picture's *full recipe* back into the Generate drawer in one click — right-click a thumbnail or use the button in Image Details. Prompt, negative, size, steps/CFG/seed, the model at the **exact version** it rendered with, and its **LoRAs at their real weights**, recovered from the task itself by exact id — never guessed by name, because a name collision could wire a different LoRA into a paid generation. It only fills the composer; generating is still your click, and Generate waits until the whole recipe has settled. Anything that can't be restored is said out loud: the "↺ from #…" chip turns amber and lists what's missing. The History reel's reuse click restores LoRAs and exact model version the same way.
- **↺ Remix for videos.** Video Details — and the dock's History and runs-reel video tiles — carry a working ↺ that loads a clip's full recipe (engine, duration, shot mode, camera, audio, prompt, and the reference frames) back into the Video tab, with the same amber chip for anything that genuinely can't be recovered. Fixed alongside: a finished video in the runs strip used to open the *image* recipe path and drop its prompt on the Image tab. Wiki: [Generating → The Generate drawer](https://github.com/Nelnamara/moonglade-athenaeum/wiki/Generating#the-generate-drawer-web-gallery-v190).
- **History in the Generate dock.** The **History** button turns the runs strip into a **seven-day timeline read from your own catalog** — not just this session's jobs — one column per day, newest first, two rows deep, empty days saying "No runs", and **Load N older days ⌄** paging further back for as long as there is history. Tiles keep their real shape (a video tile is 16:9 with a ▶ tag); anything still cooking sits at the top with the mascot and a moving bar (PixAI reports no per-image progress, so no percentage is invented); hovering shows tag and time, model, size or clip length, the prompt, and **what it actually cost** — PixAI's own recorded spend, or "free card". Click a finished picture to load its recipe. History can be open alongside the ▲ settings, and Escape closes one layer at a time. A pure local read — no network.
- **The Generate dock matches its intended design on every tab.** The same composer and footer everywhere (▲ settings bottom-left on Image, Edit *and* Video), the "Pick a model first" notice inline, a roomier six-row prompt that grows with the text, and a runs strip that **stays visible while you tune** in ▲. **Video** gets its three-slab layout — Shot Mode with the reference banks, an **inline engine chip grid** in place of the old flyout picker (Camera now sits under Shot Mode, Duration under Mode & Channel), and a **Video prompt helper** switch wired end to end. **Edit** gets its three slabs too — one Source strip shared by Edit, Fixer and Enhance, Edit Model, Quality — plus Fixer's Region slab.
- **Free video cards now cover 10 s and 15 s clips** ([#15](https://github.com/Nelnamara/moonglade-athenaeum/issues/15)). A video card is a book of tickets — one per 5 seconds — but the card check only ever knew single-ticket cards, so every longer clip went out uncovered at full price. It now asks the way the website does, and the preview reads **"uses N of H cards"**. When you're short it says so: no card is used and the clip costs the full price — nothing is partly applied — and, matching the website, Generate still spends if you click. The Loom's batch confirm counts each shot's tickets against your pool and names the shots that may spend. `--cards` shows the held count per card. Wiki: [Generating → Free cards and videos](https://github.com/Nelnamara/moonglade-athenaeum/wiki/Generating#free-cards-and-videos), [Trust & Safety](https://github.com/Nelnamara/moonglade-athenaeum/wiki/Trust-and-Safety).
- **The Loom** (the storyboard tool) wears its designed top bar in full: ▶ Generate all is the one metallic accent, the cost chip reads "≈ N cr to finish", the Draft and Mobile-view chips draw the design's check square, Render carries the ⇧ glyph, and the bar opens straight with the controls.

### The library
- **Four gallery layouts.** A picker in the Filters tray lays the same cards out four ways — **Masonry** (the original), **Grid** (uniform tiles; wide art spans two), **Hero** (the newest piece featured large every dozen tiles — never a video), and **Timeline** (date bands — Today, Yesterday, then by month — with sticky headers and a jump rail at the edge). Select, marquee, lightbox and every card affordance behave identically in all four; the choice is remembered. The thumbnail-size control became the app's own **Custom Slider**, now also the gallery's density control.
- **The Lightbox got its Classic feel back.** The fold-out prompt slab is gone — the lightbox is for looking, Image Details is for reading — so the picture fills the window (94% wide, 86% tall) the way the original did, and **double-tap zooms 2×** to inspect detail. Arrow-key browsing and the Publish/Upscale buttons are unchanged.
- **Image Details shows the full generation surface** ([#18](https://github.com/Nelnamara/moonglade-athenaeum/issues/18)). The fields PixAI records but the catalog used to drop — inference profile, quality-tag prefix, prompt-helper state, control nets, LoRA parameters, priority, render time, backend, the task's own started/ended/updated stamps, retry count, moderation result, and (for video) mode and model — are captured **as a generation happens**, so a fresh picture arrives complete. Steps/Sampler/CFG follow the model, not the request: a model that runs on baked-in defaults (Tsubaki.2 and other AuraFlow models) shows its true step count and a blank Sampler/CFG — the honest answer, and the same one a backfill fills. Derived pictures and videos record their source and how they were made. Older rows gain all of this with `--backfill-full-meta --with-surface`, which checkpoints as it runs and resumes after a Ctrl-C or a dropped connection.

### Art & the Folio
- **The default art ships as a sealed pack, and the branding folders go incognito.** The packed `moonglade.dat` now carries more of the app's built-in data than just the default art, in a hardened format; and the on-disk branding tree no longer wears its purposes as folder names — the app lays out, and packs its default art from, coded folder names it translates internally, documented nowhere public, this file included.
- **Achievement art is genuinely earned.** Badge masters and per-achievement artwork serve only once their achievement is actually unlocked, instead of being fetchable early by anyone guessing addresses. The app's regular dress — narrator, tracker art, banners, marks — is unaffected, and the Folio's locked tiles still show their art as designed.
- The Branding surface's customization slots are now exactly what the panel shows — the three banners plus Icons & marks; mascot and reward art are no longer accepted as upload targets. The Change Emotion picker's expression thumbnails ship as lightweight WebP.

### Fixed
- Two small reward icons that had been blocked by the very guard that keeps reward art unspoiled — a quiet, long-standing 404 — are served again.
- The first-run download screen's mascot ships inside the app itself, so it shows on the very first launch, before the art pack it's downloading has arrived. Its glow swells purple roughly in time with the animation.
- Honors no longer fire part-way through the first-run sync; they wait for it to finish and land as a real moment. Existing libraries are unaffected.
- ([#8](https://github.com/Nelnamara/moonglade-athenaeum/issues/8)) Recovering a task that's still rendering now says so — "still 'queued' on PixAI — nothing to collect YET" — instead of "no media found", which read as a lost paid generation.
- ([#12](https://github.com/Nelnamara/moonglade-athenaeum/issues/12)) The Loom Mobile Draft chip's active glow shows in the skin's own gold instead of a faint default-yellow smudge under non-default skins.

### Also new
- First-run setup: once the first sync has pulled in a few dozen items you can leave the sync screen with "Browse the gallery" — the sync keeps running in the background.

### Under the hood
- ([#6](https://github.com/Nelnamara/moonglade-athenaeum/issues/6)) The video parameter builder refuses to build a submit without an explicit quality mode — omitting it silently costs ~3×. Every current path already sent it; this closes the trap for the next one.
- Every catalog data-fill path now persists lineage and the full generation surface the same way; `--sync-videos` keeps a video's negative prompt; `--sync` fills metadata before resolving model names so a fresh row gets its clean label in the same pass.
- The API-surface harvest tool fingerprints a PixAI build by its chunk set, not the CDN's reused version label, so a diff between crawls is a real diff.
- The asset-container builder and the container's multi-block read path have real test coverage.
- The internal development documents moved to a private companion repo; the wiki remains the full public documentation, `wiki/The-Loom.md` is now the one Loom manual, and `ROADMAP.md` still lists pending features.

## [3.1.0] - 2026-08-12 — Dressed out of the box: the default look ships with the app and fetches itself on first run
- **The app now dresses itself out of the box.** Its default look — marks, banners, mascots, and badge art — ships in one packed asset file (`moonglade.dat`) and displays on a fresh install with no setup at all. Your own files in `branding/` always take precedence over the packed defaults, exactly as before. (Built with `python tools/build_container.py`; the file rides alongside the app rather than living in the repository.)
- **First-run setup fetches that file for you.** The Setup Wizard gains a one-time download step — real progress bar, checksum verification, and automatic retry across mirrors — before the rest of setup continues. If it can't reach the server you can retry or continue without the default artwork and pick it up later; the app is fully usable either way, and a later launch that's still missing the file routes back to finish the download on its own.
- Fresh art for the narrator, the Setup Wizard's three later slides (now animated), and the job-tracker spinner.
- Under the hood: hardened the test suite. The LoRA-training and artwork publish/edit/delete paths now have real runtime tests proving they refuse to run under `READ_ONLY` and submit exactly once (previously only a source scan guarded them), and the request-pacing tests were rewritten to assert on the slots the pacer books rather than on real wall-clock timing, so they no longer flake under machine load. No behaviour change.

## [3.0.0] - 2026-08-09 — One app, front to back: the classic interface retired, the whole front end unified into a single build, and the shared video Generate drawer ported
- Under the hood: **the migration to a single app build is complete.** Every loose front-end script has now been folded in — the art-filters engine, the image picker, the model/LoRA picker, the cost badge (the "this costs N credits / a free card covers it" line), the image-view Upscale panel, the whole notifications system (the corner toasts, the Activity job tracker, and the achievement celebrations), and finally the shared video Generate form (the Video tab and The Loom's video drawer, the biggest and most cost-sensitive of them). No loose scripts remain. Also switched The Loom to its real pre-built bundle instead of transpiling itself in the browser — faster to load, drops a 3 MB dependency. No visible change to any of it.
- Fixed: the falling-stars flourish on legendary/feat achievement celebrations now plays on The Loom too (it silently did nothing there before — only the confetti showed).
- Fixed: Upscale's "Choose a model" button (offered when a picture has no recorded model) had been broken since the model picker moved into the main app build — it said "picker not loaded" instead of opening. It works again. Upscaling itself was never affected (it falls back to PixAI's own upscale model), only the option to pick a different one.
- **The classic interface is gone.** The React app is now the only interface — the old server-rendered pages (`/classic`, the old image page, `/health`, `/panel`, `/duplicates`, the old login/logout pages) and their offline service worker have been removed, along with roughly 6,400 lines of legacy code. Everything they did lives in the React app; result links from the job tray now open the new Image Details. Two API paths were renamed for consistency (`/rate` → `/api/rate`, `/edit-prompt` → `/api/edit-prompt`). "Add to home screen" installability is unchanged.
- Fixed: Image Details now truly takes over the whole window — it was rendering underneath the banner. Also fixed alongside it: "← Back to gallery" was a dead click (only Escape closed the view), and the app's stylesheets/scripts could be served days-stale from browser cache after an update (they now always revalidate, so a fix you just got is the fix you see).
- Gallery grid: right-click a thumbnail for a quick menu — Edit, Send to Video, Find similar, Copy id, Open details.
- Login: the React sign-in page now covers every first-run case, including a device that reaches the app over the network before any account exists (it shows a "set this up on the server machine first" message instead of a form it can't use). The old server-rendered login page is no longer needed for that case.
- Generate drawer: ★ Snippets is now a real per-account manager (save the current prompt, insert, delete with one-level Undo) instead of four fixed chips — your saved snippets sync across machines.
- Advanced search: you can now **save** the current view as a named preset and delete saved views (loading them already worked), and a "⬇ Export view" link downloads exactly the filtered rows as CSV (the whole-catalog dump stays in the Control Panel).
- Gallery header: hovering the credits chip now shows a full breakdown — the paid/free credit split plus your free cards broken out by type (with Model/Video Card labels and soonest expiry). The paid/free split is hidden while the grid privacy-blur is on, so your real balance isn't left sitting on screen.
- Control Panel: a new "PixAI account" panel — your benefit cards (on-hand + lifetime usage), coupons, and the real credit ledger (daily claims, event gifts, spend…), opened from the Control Panel, all read-only. The rail gains a free-cards count and the real paid/free credit split.
- Contests: each contest card now has a "☆ Shortlist" button — select images in the gallery, open Contests, and stage your picks into a collection named for that contest in one click (no files moved, no credits). Re-implemented on the new React Contests panel from the earlier classic-only version.
- Hardened sign-in: a failed login attempt now refreshes its security token so the next try always goes through (previously a second attempt after one failure could be rejected as "session expired"), and the whole login path now has real automated test coverage.
- Fixed: the Control Panel could get stuck on a spinning button if a background action hit a network hiccup — actions now recover and show the error instead.
- Fixed: re-sending the same image to the Edit tab after clearing it now reloads it (it silently did nothing before); Escape inside the Control Panel now closes just the top layer (a sub-panel or the picker) instead of the whole panel; and a failed Publish/Train confirmation on mobile now shows the error instead of hiding it behind the dialog.
- Fixed: duplicate review can no longer be tricked into removing the copy you chose to keep via an alternate spelling of its path.
- Fixed: mobile My Art's per-card Delete ran the irreversible PixAI delete on a single tap — it now asks first, through the same confirm sheet bulk delete uses. A mid-action network error can also no longer leave the screen stuck on "working…". Both caught by the 2026-08-07 branch review.
- Fixed: `--backfill-lineage` no longer marks a task as "checked" when its lookup merely errored (rate limit, network blip) — errored tasks are retried on the next run instead of being silently excluded forever.
- Mobile: My Art, Publish, and Train a LoRA are real now, replacing a stale placeholder list and two "no backend route" placeholders. Same real pipelines as desktop; the Train dataset picker groups your recent generations by task and adds each task's true image count (not a fixed guess), and a new ☁ Publish button on Image Details opens the mobile Publish flow.
- Fixed: publish/re-tag could silently attach the wrong PixAI tag on an ambiguous partial match, and confirming a cleared title could silently republish the old one. Both caught by ultrareview.
- My Art: bulk Manage (multi-select publish/unpublish/delete, one confirm for the whole batch) and a real Models & LoRAs tab showing your own published LoRAs.
- Image Details: a real LINEAGE section — batch siblings and the derivation chain (which edit/upscale/video an image came from, and what came from it), click-to-navigate, hidden when there's nothing to show.
- Train panel: the Model Theme list is now PixAI's real curated base-model set (Illustrious, NoobAI XL, Moonbeam, …) with covers, and the cost line quotes the real training price per base when free trainings run out.
- Train panel: the Category dropdown now carries PixAI's real nine LoRA categories (character, animal, style, realistic, pose, clothing, background, detail, other), replacing the design mockup's placeholder three.
- Train panel: Model Type (DiT.2/DiT.1/SDXL/SD 1.5) and Model Theme now use PixAI's real trainable-model list — real names and covers, themes filtered by the selected architecture, and the correct model-version id sent on submit.
- Train a LoRA: pick a dataset from your recent generations, name it, set trigger words/category/base model, and submit a real PixAI training. Shows how many free trainings you have left, and refuses to spend credits without an explicit extra confirmation.
- Publish panel: the inline image strip, ✦ suggest-a-title (PixAI's own image-to-prompt, free) and the live tag dropdown are all built as designed.
- Publish is live: the nav Publish panel plus the ☁ Publish buttons in the Lightbox and Image Details all open a real publish flow (title/description/tags/contest/private), with a preview-and-confirm step and no credits spent. Already-published images say so instead of offering to publish again.
- My Art: publish, re-tag and delete your artworks on PixAI directly from the card grid. Every action previews what it will do (including which tags resolved) and only runs when you confirm; no credits are spent.
- My Art: rebuilt as the design's tabbed card gallery (Artworks/Animations with real thumbnails, visibility badges, tags, likes; sort + visibility filters).

### Added

- **The job console's Ledger — run history, the standing order, and last-run stamps.** A
  Pipelines/Ledger toggle in the Control Panel's console header (both platforms) opens the
  real maintenance run history: dated rows with result + exit code, "run again" on safe
  jobs, a "Never run here" footer of safe jobs with no recorded run, and the auto-sync
  standing order (editable on/off + interval from the serving machine). The Sync card gains
  its "last run … · auto on/off — every N hours" meta line and every Check row remembers
  when it last ran. All real data: panel runs were always logged to `jobs.jsonl`, the React
  UI just never read them — the only backend change is two enriched event fields (`action`,
  `rc`). Full account in `docs/DECISIONS.md`.
- **The daily-credit claim UI, ported to `/next` for the first time.** Classic's `#acct-claim`
  pill (instant-claim, hidden until something's ready) never reached the React front door —
  the backend (`POST /api/claim`, `/api/account`'s `claim_credits`) was already fully shared
  and working, just never read by any component. Shipped as two pieces: the pill itself
  (`SeparatorBar.jsx`/`AppMobile.jsx`), and a new popup (`ClaimModal.jsx`, owner-requested,
  modeled on the Power modal's mascot-in-a-halo shell but its own `mgclaim-*` namespace) that
  fires at most once per real session — deliberately not PixAI's own every-page-load pattern.
  Both share one `useClaimModal.js` hook and one claim action, not two copies. On close
  (claim or dismiss), a CSS-drawn coin pops out and arcs away — no art dependency. New mascot
  art (`nel_redeem.png`/`.webp`) ships with the feature, git-ignored like the rest of the app's
  bundled art, so it needs a manual copy onto any other real install. Live-verified against
  the real running server (the real
  `/api/claim` route, not mocked) — full account in `docs/DECISIONS.md`.

### Added (2026-08-06 handoff corrections, gallery-era pass)

- **Image Details is a full-window takeover** — floating blurred bar, centered image,
  internally-scrolling record; the page never scrolls.
- **Contests: full-width 3:1 official banner** with overlaid info + a fixed 2-column
  community grid.
- **Health charts animate** — bars grow in; Images-over-time gains a Trend view (SVG area
  line on a sqrt scale) and Top models gains a Share donut, each behind a toggle.
- **Loom Frame Handoff clarified** — shows on Reference/Video/Edit with a label naming its
  role per tab; hidden on Image.
- **Speed:** the localhost IPv6 stall fixed (restart required), lightbox neighbors
  preload, large images decode async.

### Added (2026-08-06 polish pass)

- **The Generate composer's ★ Snippets** — the design's quick-insert prompt chips, plus the
  size summary corrected to the design's own "1024×1024 · Auto · ×N" format.
- **Loom Mobile's four missing animations** — the metal shimmer on every primary button
  (skin-aware, stops when disabled/reduced-motion) and real slide-down + fade sheet closes
  replacing instant unmounts, on all three bottom sheets.
- **The Upscale panel became the design's centered modal** (Details + Lightbox): blurred
  click-to-close scrim, centered card, and a custom animated dropdown for the upscaler
  instead of a native `<select>` — with the Escape-closes-list-first chain. The mobile
  sheets' inline mount and every spend-safety guard are unchanged.
- **The Loom Mobile frame/gallery picker got its own bottom sheet** — the same shared
  picker, reshaped into the mobile design's glass sheet with real slide-up/down closes,
  instead of the desktop modal squeezed onto a phone.
- **The Loom's video Channel (Normal/Enhanced) reaches every submit path** — the real
  `is_private` setting the Generate drawer always had is now carried per-shot through the
  Loom's own price previews and generates too, with the design's Channel row on the mobile
  Video tab. An earlier audit note claiming the field didn't exist was wrong and is
  corrected in the tracker.
- **The Contests overlay footer is honest now** — the mockup's fake "+12 more below the
  fold" became the real live community-contest count plus a link to the official PixAI
  Discord, on both platforms.

### Fixed

- **The "lightbox and details sometimes load slowly" mystery, solved.** It was never the
  images or the database — it was Windows trying IPv6 first on every fresh `localhost`
  connection and burning ~300ms falling back to the IPv4-only server. The gallery now
  listens on IPv6 loopback too (takes effect on the next restart). The lightbox also
  pre-warms the previous/next images so arrow-key browsing renders from cache, and large
  images decode off the main thread.

- **Two render-harness tests had been silently failing since 2026-08-05** — one broken by a
  test-environment isolation gap (a button the test clicks never renders in an isolated test
  environment, since the isolation correctly hides a folder the feature's own code reads), one
  by the floating-glass-panel rebuild (the Loom's side panels now float over the board with
  click-blocking backdrops, so the test's direct card double-click could never land — a real
  user collapses the panels first, and the test now does too). Both verified pre-existing
  against the pre-session baseline commit, both fixed at the harness level: the fixture now
  pre-seeds notification state so no toast races page load. 15/15 module green. Full failure
  chains in `docs/DECISIONS.md`.
- **Power modal's "Close" button on a stopped server dismissed the modal but didn't actually
  close anything** — the server is dead at that point, so returning to the (now non-functional)
  Panel behind it was a dead end. Button now attempts `window.close()` first, with a code
  comment flagging the real browser limit (only tabs opened via script can be closed by script;
  a normally-navigated tab silently ignores the call). Copy also updated to state plainly that
  there's no restart-from-here.
- **Control Panel's Trash tile showed a hardcoded "—" instead of a real count**, on both
  platforms — nothing had ever fetched one. `/api/panel/summary` now carries a real
  `trash_count`.

- **Loom Mobile follow-up — the per-shot kebab (⋮) actions sheet.** Move up / Move down /
  Duplicate / Delete, reusing the exact same `moveCard`/`dupCard`/`delCard` functions
  desktop LoomV2's own board already calls — they simply weren't threaded into
  `LoomMobile`'s props before. The delete confirm gate is byte-identical to desktop's own
  message, a real early return so cancelling touches nothing. Verified live with a genuine
  destructive round trip (duplicate → move → delete with the confirm stubbed both ways →
  full server-side page reload confirming exactly one shot remained). 708/708 loom tests,
  1539/1539 pytest. Closes one of the two disclosed gaps from increment 6's completeness
  pass — a Loom-specific Fixer port remains open.

- **Loom Mobile increment 6 — Filter compare ("Art filters"), the last screen of the locked
  mobile design.** Applies one of PixAI's real, free, client-side art filters
  (`static/mg-art-filters.js`, already used by the Gallery's own `FiltersPanel.jsx`) to a
  shot's frame — Original/Preview comparison, live Strength/Angle sliders, no reimplemented
  blend/gradient math anywhere (traced and live-verified against the real library).
  `filter`/`filterStrength`/`filterAngle` are new, optional card fields; `loom-core.js`/
  `loom-mutations.js` untouched. Needed one real backend change — the Loom's page shell never
  loaded `mg-art-filters.js` at all — verified end to end (Save→reload→persisted,
  Clear→reload→cleared) against a real, freshly-restarted dev server, not a workaround.
  687/687 loom tests, 1539/1539 pytest. **Two real, disclosed gaps remain, so this is
  "complete except two follow-ups," not flatly done:** the shot card's Move up/down/Delete
  actions sheet has no mobile path at all yet (Duplicate has a workaround via Shot Detail's
  Copy button); Fixer (face/hand touch-up) was correctly left out of this pass but is a real,
  already-shipped Gallery feature never ported to a Loom shot, not a nonexistent one. Full
  reasoning in `docs/DECISIONS.md`'s entry of the same date.

- **Contact Sheet Mobile + Duplicate Review Mobile.** Both reuse this session's
  hook-extraction pattern (`useContactSheet.js`/`useDuplicateReview.js`) against
  already-real, already-shipped backends — no new endpoints, no forked write paths.
  Contact Sheet Mobile wires the Gallery Actions sheet's existing "Print sheet" action;
  placeholder-quality thumbnails and a Share-based (not `window.print()`) export, per the
  locked design. Duplicate Review Mobile wires Health's previously-non-tappable
  Duplicates/Reclaimable tiles; per-group Resolve gets its own bottom-sheet confirm (a real,
  deliberate difference from desktop's no-confirm), Auto-resolve-all shows a live-computed
  blast-radius count in a centered modal. A real Resolve→Undo round trip was verified against
  the owner's actual library and left it unchanged; swipe gestures are explicitly deferred,
  per the design. Both desktop overlays refactored to consume the same new hooks, unchanged
  behavior. 1539/1539 pytest, clean build (124 modules). Full reasoning — including a
  parallel-build cross-contamination risk caught by review and independently re-verified
  clean — in `docs/DECISIONS.md`'s entry of the same date.

- **Loom Mobile increment 5 — Review & trim.** Crop rectangle + trim handles on a finished
  shot, opened from a new ▶ badge on the board. `trimIn`/`trimOut`/`crop` were already real
  fields on the card (used by desktop's `ShotPreview`, export, and split) — no schema
  changes. Pointer-drag math traced against the locked design's own real formulas with
  hand-computed expected values, not just "it moved" — found and correctly did not port a
  real bug in the design's own reference implementation (its trim-handle math reads off a
  div that moves every render; sourced off the static track instead, matching the pattern
  already used elsewhere in this codebase for the same reason). One real Rules-of-Hooks bug
  caught only by the live render check (static tests can't catch it), fixed same pass. Live
  verification wrote real values onto a real shot in testing; restored via the app's own
  existing reset controls, confirmed clean. 669/669 loom tests, 1539/1539 pytest. Only
  Filter compare remains to complete Loom Mobile. Full reasoning in `docs/DECISIONS.md`'s
  entry of the same date.

- **Loom Mobile increment 4 — the Image/Edit/Reference/Video standalone-asset generate
  rail, completing "Generate" on mobile.** Adds Image/Edit/Reference tabs (real
  `genImage`/`genEdit`/`genRef`, no forked submit or pricing logic) alongside increment 3's
  Video tab. Found and fixed a real, pre-existing credit-safety bug along the way: desktop's
  `<mg-generate-drawer>` (Video tab) has a genuinely component-local poll loop that dies
  silently on unmount with no recovery event — since the Mobile-view toggle unmounts the
  whole desktop view, a real in-flight video render was left permanently frozen until a full
  page reload. Fixed by extending the generation pipeline's existing "resume any in-flight
  shot" effect to also re-run on the toggle. Verified via the same injected-fake-state
  technique as increment 3 (a synthetic submit event proved the fix without any real spend).
  One real Image-tab generation was submitted under the owner's new gated testing
  allowance (credits confirmed ≥250,000): model `Tsubaki.2`, an in-theme prompt from the
  owner's own recent catalog, succeeded first try, cost 0 credits (free-card covered) —
  independently cross-checked by the reviewer against the real catalog/job logs, confirming
  no scope violation. 651/651 loom tests, 1539/1539 pytest. Remaining for Loom Mobile:
  Review & trim, Filter compare. Full reasoning in `docs/DECISIONS.md`'s entry of the same
  date.

- **Loom Mobile increment 3 — Generate, real submit for a shot's video clip.** Wires the
  mobile Generate screen through `generateShot`/`pollShot`/`priceShot` — the exact real
  functions the desktop batch-generate path already calls, no forked spend logic, no
  duplicated pricing math. Rather than reproduce desktop's own `<mg-generate-drawer>`
  mount-lifecycle fix a second time for the Mobile-view toggle, submit routes through the
  app-level generation-pipeline hook instead (instantiated once above both views, with a
  plain `setTimeout`-based poll loop with no DOM lifecycle to break). Verified end to end
  **without ever submitting a real generation** — a synthetic in-flight job was injected
  through the app's own real storage layer to exercise the exact same poll/lifecycle path a
  real job would, independently cross-checked against the real server logs to confirm zero
  real submissions occurred. Disclosed scope: this covers only the per-shot video-clip
  submit; the separate Image/Edit/Reference tabbed asset-generation panel is a further
  increment. 640/640 loom tests, 1539/1539 pytest. Full reasoning in `docs/DECISIONS.md`'s
  entry of the same date.

- **Loom Mobile increment 2 — Shot Detail, Cast & assets sheet, Frame picker.** Built by
  reusing three of the Loom's existing real, shared components rather than reimplementing
  them: `FrameSlot` for the opening/closing frame (real `@imageN` tagging, upload, gallery-
  pick), the one real `<mg-gallery-picker>` for the Frame picker (the locked design's own
  version was a fictional mock grid with no real backing data), and desktop's exact
  `copyShot` clipboard call. Five disclosed, independently-verified deviations from the
  design (a 4th "paused" status the data model doesn't have, a hardcoded reference-slot
  count that would misreport on a real FLF shot, mode-chip order, no "Select in Generate →"
  since Generate doesn't exist on mobile yet, no per-row cast picture upload — matching the
  design exactly, flagged as a real gap regardless). Generate, Review/trim, and Filter
  compare remain later increments, guarded by a source test. 626/626 loom tests (20 new),
  1539/1539 pytest, verified live against the real account (real shot data, real cast
  budget, real gallery picker showing the real 2,313-image count). Full reasoning,
  including a review-process failure caught and corrected mid-pass, in
  `docs/DECISIONS.md`'s entry of the same date.

- **Loom — a real "📱 Mobile view" toolbar toggle, plus the first increment of a new
  portrait mobile UI (board + reel).** The Loom is a real, shipped, working app with a
  real backend — this ships the first of several increments toward a portrait-first
  presentation matching the locked `Loom Mobile.dc.html` design, not new backend work. A
  checkbox-chip in `.lv-top` (styled like the existing Draft chip) switches between the
  existing desktop-style UI and the new `LoomMobile`, persisted via `localStorage`
  (`mg_loom_mobile_ui`) — both views read the exact same live project data, so switching
  never re-fetches or loses the board. An in-progress, not-yet-attached generation draft
  (`draftCard`/`draftTarget`/`draftAttachedInfo`) was lifted from `LoomV2`'s own local
  state up to `App()` specifically so it survives a toggle instead of being silently
  discarded — `LoomV2`'s own behavior is otherwise unchanged (verified live: a marker
  typed into the draft prompt survived two full round-trips of the toggle). This
  increment builds only the board/reel — a real hand-rolled pointer-drag scrub (verified
  live with dispatched `PointerEvent`s, matched frac-to-shot resolution exactly) and the
  act-grouped shot board (add shot/add act, real thumbnails, cast-missing warnings). Shot
  detail, Cast sheet, Generate, Review/trim, and Filter compare are explicit later
  increments (guarded by a source test asserting none of that copy exists yet). One
  disclosed deviation from the design: added a reciprocal "🖥 Desktop" return chip inside
  the new mobile view, since the locked design's own mobile top bar has no way back — a
  straight port would have made the toggle one-way. Full suite green (1539 pytest, 607
  loom `node --test`, 28 new). Full reasoning in `docs/DECISIONS.md`'s entry of the same
  date.

- **Folio of Honors Mobile — real data, and the real celebration engine confirmed reused,
  not duplicated.** This is the exact surface where an earlier build this session made a
  real, corrected mistake: building a custom achievement-celebration toast instead of the
  real, shared engine in `static/mg-notify.js`. Before touching anything here, the desktop
  `FolioOverlay.jsx` and the full `Ach` engine were re-read fresh (not from memory) to
  confirm the corrected state was still exactly what shipped earlier — it was; nothing had
  drifted, on either the code or the design side.
  `FolioMobile.jsx` is a real full-page destination reached from the hero's gold Folio icon
  (previously a "coming later" toast). A new `useFolio.js` hook is a mechanical, byte-for-byte
  extraction of `FolioOverlay.jsx`'s entire data/narrator/glitch-reveal/replay engine —
  desktop's overlay now consumes it too, rather than holding a second copy (verified line-by-
  line against the pre-extraction version; the one real behavior change, a stale-variable
  reference caught during extraction, was checked and is provably equivalent, not a
  regression). Click-to-replay calls the exact same `window.Ach.replay(a, {line})` desktop
  does — confirmed by grepping every new file for any confetti/toast/celebration/fanfare
  reference: every hit is a comment pointing at the real engine, never a locally-rendered one.
  Verified live against a real account:
  tapping an earned achievement fires the real `.ach-m2` celebration node with real roast
  text, not a mock. One hardcoded hex caught by review (a checkmark color that should have
  tracked the active skin via `var(--base)`) fixed before shipping. Full suite green (1539).

- **Lightbox Mobile — real swipe-navigate, real data, and the mount-race lesson applied
  proactively this time.** `LightboxMobile.jsx` is the real destination for Image Details
  Mobile's "full-screen viewer" button (previously a "coming next" toast). Deliberately
  does **not** reuse `useImageDetails.js` — that hook's eager full-row fetch and eager
  Upscale mount would be a real regression on a fast swipe/filmstrip surface. Instead it
  mirrors desktop `Lightbox.jsx`'s own already-correct pattern exactly: chrome fields read
  straight off the same `items` array the Gallery tab already has loaded, and only the
  prompt slab's negative/LoRA fields are lazily fetched (and cached) on demand, matching
  desktop's identical mechanism field-for-field.
  Real swipe gesture (Pointer Events, drag-follow at 0.4× damping, strict >60px commit
  threshold, matching the design's own values exactly — distinct from desktop's own
  0.35×/70px) — verified live against the real account: a real drag genuinely advanced the
  index from "1 OF 100" to "2 OF 100," not just in an isolated harness.
  **A real mount-race risk — same family as Image Details' Upscale bug — was found and
  fixed proactively this time, during the build, not discovered afterward:** stepping across
  a page boundary can leave a transient render where the loaded page has already changed but
  the index hasn't caught up yet, so the component's `if (!it) return null` guard fires and
  tears down the Upscale host div. Desktop's own `Lightbox.jsx` mounts that panel with a
  one-shot `[]`-keyed effect — safe only because desktop's own step-across-a-boundary path
  doesn't hit the same transient window in practice, but genuinely fragile if it ever does.
  This build keys the mobile effect on `[mid]` instead, so any real navigation reliably
  re-creates the panel on the very next valid render. Desktop's own latent version of this
  risk was deliberately **not** patched (out of scope for this surface) — flagged separately
  for its own look rather than silently changed.
  Full suite green (1539); real Upscale panel confirmed opening correctly on the real
  account too, same as Image Details Mobile.

- **Image Details Mobile — ships, plus a real Upscale race condition caught on the real
  account and fixed before shipping.** `ImageDetailsMobile.jsx` reuses the exact same data
  and Upscale math as the already-shipped desktop `DetailsView.jsx`, via a new shared
  `useImageDetails.js` hook (same extraction pattern used throughout this pass). Real entry
  point: tapping a gallery tile outside select-mode now opens this real screen instead of
  the earlier "coming later" toast.
  While unifying the shared code, two real desktop bugs surfaced and got fixed as a
  byproduct: desktop's own Upscale button was silently dead (the host div only rendered
  once `upscaleOpen` was already true, but the mount effect that creates the panel runs
  once, right after the *first* commit, while it's still false), and Prev/Next while
  Upscale was open left the panel visibly open and bound to the old image. Both fixed to
  match `Lightbox.jsx`'s own already-correct pattern.
  **A third instance of the identical bug class was caught live against the real account,
  after the above two were already "fixed" and independently reviewed:** `ImageDetailsMobile.jsx`
  has an early-return for its loading state before the real JSX (with the Upscale host div)
  ever paints. On a genuine network fetch, the mount-once effect's first run lands during
  that loading branch — `upHost.current` is null, the effect bails, and with an empty
  dependency array it never gets a second try once the real content finally renders. This
  is exactly why it survived the build and review's own checks: both used a stubbed/instant
  fetch, which resolved fast enough to dodge the race entirely — a real network round-trip
  against the real account exposed it immediately. Fixed by keying the mount effect off
  `row` instead of mounting once, so it re-fires the moment the loaded content actually
  exists; the existing `firstChild` guard keeps every later re-render a no-op.
  Verified live against the real account (not a stub): Details opens with real ledger/tags/
  stars data, the Upscale panel now genuinely opens with real method descriptions and cost
  math on both mobile and desktop, and Prev/Next correctly closes it rather than leaving it
  open on stale data. One real, previously-undisclosed gap closed in the same pass: mobile's
  ledger was missing the conditional **Clip Skip** row desktop shows; added, matching
  desktop's own conditional-render rule. Full suite green (1539).

- **Mobile pass, surface 3 (part 8): real content for 4 of the hamburger menu's 6
  destinations — My Art, Collection Health, Import, and Contests.** Part 7 shipped the
  push-screen mechanism with an honest placeholder per destination; this increment
  replaces 4 of those 6 placeholders with the real, live-data surface, following the
  extract-a-shared-hook pattern `useLibrary.js`/`useGenerate.js`/`useEditGenerate.js`/
  `useControlPanel.js` already set 4 times this session. New hooks
  (`useMyArt.js`/`useHealth.js`/`useImport.js`/`useContests.js`, `gallery/src/hooks/`)
  mechanically lift each desktop overlay's fetch/state/derivation logic out —
  `MyArtOverlay.jsx`/`HealthOverlay.jsx`/`ImportOverlay.jsx`/`ContestsOverlay.jsx` are
  refactored to CONSUME their own hook rather than hold a second, drifting copy, and 4
  new mobile components (`MyArtMobile.jsx`/`HealthMobile.jsx`/`ImportMobile.jsx`/
  `ContestsMobile.jsx`) consume the identical hook instance — same route, same fetch,
  never re-derived.
  Design mock vs. real-data deviations, disclosed in full in each component's own
  header comment (matching every desktop overlay's own precedent for this): My Art
  keeps the real stat-label set (the route can't back the mock's plain "Views" total)
  and drops the row click-through (no mobile Lightbox/Details surface exists yet, same
  disclosed-gap treatment as Health's Duplicate Review link below); Collection Health
  shows all 12 real stat tiles (not the mock's 8), adds a real "Top models" section the
  mock omits, wires tag/LoRA chips as LIVE filters through the already-lifted
  `useLibrary()` instance (switches to Gallery tab + closes the screen so the filtered
  result is actually visible), renders Duplicates/Reclaimable as plain non-clickable
  tiles (no mobile Duplicate Review surface exists yet — disclosed, not built this
  round, per instruction), and scopes out the prompt word-cloud/folder-breakdown as a
  deliberate trim; Import gets one real native file-picker button (the design specifies
  no picker at all; desktop's second "Browse a folder…" button is dropped —
  `webkitdirectory` has no reliable mobile support) plus a real `<select>` collection
  picker (live `collections` data + new-collection input); Contests ports the
  official/community split, live vote-type pills, real cover art, and the pixai.art
  click-through forward, with community cards showing a computed "days left" (the
  design's own compact shape) instead of desktop's literal date range.
  Verified: full suite green (1,539 passed), `npm run build` clean (a CSS-comment typo
  containing a literal `*/` sequence — caught by the build's own minifier warning, not
  by a human proofread — was fixed before it shipped), and live in the running dev
  server: all 4 screens push correctly (back chevron + correct title), and — since this
  dev session isn't authenticated — each one's real fetch genuinely round-trips and
  correctly renders its own coded error state (`couldn't load — HTTP 401` / `couldn't
  load health data — HTTP 401`), confirming the wiring end-to-end rather than only the
  happy-path markup. Import's empty state (no fetch on mount) rendered its real
  drop-zone/button copy correctly.
  **Follow-up verification against the real account** (this commit shipped from an
  unauthenticated dev session, so its own live check only reached the 401 error state —
  re-verified separately against real data): My Art shows a real, honest empty state (0
  published); Collection Health shows real numbers across all 12 tiles (2,486 images on
  disk, 2.7 GB, 99% full metadata, a real top-models breakdown); Import's real upload UI
  renders correctly; Contests shows real live PixAI contest data (1 official + 21
  community contests running, real prize amounts up to 54,500,000 CR, correctly computed
  "days left"). Zero console errors across all four.

- **Mobile pass, surface 3 (part 7): the hamburger menu's real push-screen navigation.**
  The ☰ Menu sheet's 6 destinations (My Art/Publish/Train a LoRA/Import/Contests/Health) no
  longer just show a disclosure toast — tapping one now genuinely dismisses the sheet and
  pushes a real full-screen destination, reusing `MobileScreen.jsx` exactly as-is (the same
  component Create's Advanced screen already uses — no fork,
  no new push-screen convention). A new `screen`/`screenClosing` pair generalizes the pattern
  the same way `sheet` already generalizes `MobileSheet.jsx`: one state key driving one shared
  mount, not six separate open/closed booleans. The screen mounts once at the app-shell level
  (a sibling of the three tab bodies, not nested inside Gallery specifically) since the
  hamburger is reachable from all three tabs — verified live that it genuinely survives an
  underlying tab switch (opened from Gallery, switched to Create while it stayed open, closed
  it and landed back on Create, not forced back to Gallery).
  This increment is the navigation mechanism only, not the 6 destinations' real content yet
  (that's next) — each pushes an honest, destination-specific placeholder rather than generic
  filler: My Art/Import/Contests/Health each name the real desktop overlay and API route
  already backing them (`MyArtOverlay`/`GET /api/your-art`, etc. — real, shipped, just not
  yet ported to this screen). Log Out is untouched — it was
  never part of the screen mechanism, still a real, direct logout.
  Verified live end-to-end: hamburger opens all 7 rows in the design's exact order, tapping
  a destination dismisses the sheet and pushes the screen on the same frame (no animated
  sheet-close, matching the design's own spec), the back chevron closes cleanly, and Health's
  screen correctly reads "Collection Health" — distinct from its row label. One cheap cleanup
  caught by review and applied: an orphaned `.soon`-styling CSS rule left over from before
  these rows became real navigation. Full suite green.

- **Mobile pass, surface 3 (part 6): Control tab — a real full-page destination, not a
  placeholder anymore.** `ControlMobile.jsx` replaces `AppMobile.jsx`'s Control placeholder.
  Data layer (`useControlPanel.js`) is a mechanical extraction of `ControlPanelOverlay.jsx`'s
  own fetch/poll/action/power logic — desktop's Control Panel modal now consumes this same
  hook instead of holding a second copy, the identical "refactor the one place this state
  lived to consume its own extracted hook" call `useLibrary.js` already made for `App.jsx`.
  `ActionChip`/`UsersSubOverlay`/`TrashSubOverlay`/`PowerModal` are
  now also named exports of `ControlPanelOverlay.jsx`, reused verbatim by the mobile tab —
  Trash/Accounts management is therefore
  full-featured on mobile from this first pass. Chrome call: Control is a sibling tab body
  (the DC's own `tab` state includes it alongside Gallery/Create, same scrollable body
  region), not `MobileScreen.jsx`'s push chrome — that IS used one level down, for the
  Trash/Accounts sub-overlay drill-ins, matching the DC's own documented full-viewport-push
  behavior regardless of what container Control itself
  lives in. Job-console outer-tab-switch safety was checked explicitly, per the 2026-08-03
  DECISIONS.md entry naming this exact console as the next surface to verify: unlike
  `<mg-generate-drawer>`, whose `disconnectedCallback` sweeps every poll timer on unmount
  with no way back, `useControlPanel()`'s job-status poll already re-derives `running`/
  `progress`/`log` from `/api/panel/status` on every mount — these are local maintenance
  jobs, not billed generations, so switching Gallery/Create ↔ Control just pauses this
  component's own polling, never the job itself, and resumes tracking correctly on return.
  So the hook is deliberately NOT lifted above the tab conditional the way `VideoMode` was —
  no credit-billing risk is being masked by that choice. Two honest departures beyond what
  `ControlPanelOverlay.jsx` already discloses for desktop: Live Mirror's dot/text are
  `GET /api/watch/status`'s own real fields (connected/last_event_at/mirrored/
  stale_reconnects/last_error, the same ones classic's `loadWatchStatus()` already renders),
  not the DC mockup's invented "watching N files — M pending" (no route computes that
  anywhere); and the Ledger sub-tab is an honest disclosure note, not the DC's fabricated
  run-history rows — nothing persists per-action run history, the same gap
  `ControlPanelOverlay.jsx`'s header comment already discloses for the identical desktop
  console. Full suite green (1539 passed); `npm run build` clean.
  **One claim corrected after a live check:** the extraction incidentally changed
  `ControlPanelOverlay.jsx`'s own Escape-key handler's dependency array (`[]` →
  `[power, subOverlay]`), which looked like a real fix for a stale closure that used to always
  close the whole desktop Panel instead of just its top sub-overlay. Pressing Escape against
  the real running app (Panel open → Trash sub-overlay open → Escape) still closes the whole
  Panel — `App.jsx` already owns Escape for any open overlay via its own capture-phase
  handler, which fires first and stops the event from ever reaching this component's handler
  at all. The dependency-array change is real but has no observable effect either way; not a
  regression, just not the behavior fix it looked like on paper. See docs/DECISIONS.md.

- **Mobile pass, surface 3 (part 5): Create tab, Advanced screen — the Create tab is now
  functionally complete.** A new shared `MobileScreen.jsx` primitive (full-screen push chrome
  — back chevron, slide-in, scrollable body) is the second reusable mobile overlay pattern
  alongside `MobileSheet.jsx`'s bottom sheet; no full-screen-push convention existed anywhere
  in this codebase's mobile surfaces before this. Image's Advanced screen (LoRA weight
  sliders, size stops + custom W×H, count, generation mode, steps/CFG/seed, the three
  boosters, negative prompt) and Edit's (resolution/quality/aspect, correctly reshaping
  between Edit Pro's and Reference Pro's different option sets) both read and write the exact
  same lifted state the main composer and the real cost quote already use — verified live with
  a genuine round-trip (changed the frame size inside Advanced, confirmed the change appeared
  back on the main screen after closing Advanced, not just inside the screen itself).
  Two small, disclosed corrections to the design's literal copy, not silent departures: Count
  uses the real `[1,2,3,4]` stops the backend actually clamps to, not the mockup's `1/2/4/6`
  (which would let you tap "6" and silently get 4 — a worse experience than not showing the
  option at all); and Edit's "⚙ Advanced" summary row drops the word "negative" from its
  copy — `editCore.js` genuinely has no negative-prompt field anywhere in Edit's state or
  wire payload, so that word was leftover phrasing carried over from Image mode's own summary
  text, not a real deferred field worth promising.
  Video mode needs no Advanced screen at all — confirmed the shared generate-drawer element
  builds its own camera/quality/channel controls entirely inside itself, so there was no
  reachable dead tap to fix. Full suite green. Edit's Edit Pro/Reference Pro sub-mode is now real: prompt, model choice,
  source + multi-reference picker, a real `/api/price` quote, and real submit — all through
  a new `useEditGenerate.js` hook wired to the exact same `editCore.js`
  (`buildEditPayload`/`editGate`/`switchEditModel`) and shared `submitTask.js` desktop's
  `EditTab.jsx` uses, confirmed zero-diff. Model choice is a two-chip row rather than the
  open-ended marketplace picker Image mode uses — a deliberate match to desktop's own simpler
  card-row control for this exact fixed 2-item field, not a workaround (an earlier code
  comment claimed this was needed to make Reference Pro reachable at all; review caught that
  the design's main pane already has its own independent route there, so the comment was
  corrected to state the real reason: `ModelFlyout.jsx`'s catalog-browsing picker doesn't fit
  a closed enum of two, desktop's own control is the better match).
  **Fixer ships as an honest, disclosed placeholder, not a shortcut on anything actually
  designed** — its touch box-drawing has no reference implementation anywhere, not in
  desktop's mouse-only version, not in the design mockup itself (its own copy is descriptive
  text only: "Drag a box over the hand or face..."). Building a novel touch interaction under
  overnight time pressure risked exactly the kind of new, unreviewed bug this pass has been
  trying to avoid, so it's deferred with the design's own real copy plus an honest "coming
  next" note, not a fake interactive canvas.
  **Enhance is not built anywhere in this mobile surface, confirmed dead-and-staying-dead**
  before and after: re-ran `tests/test_enhance.py` (6/6) both in research and in review,
  confirmed no `/api/enhance` route, no workflow/panelplugin surface, exists anywhere in the
  live server — this app's only two things still named "Enhance" are the free client-side Art
  Filters panel and the Image-mode hires booster, neither a paid generation dispatch, neither
  touched here.
  Verified live against the real account: Edit Pro/Reference Pro both render with the design's
  exact reference-count copy ("Edit Pro takes up to 4 references." / "...10 references."),
  cost badge correctly fails closed until a source is picked, Fixer shows the real design copy
  plus its disclosure, zero "Enhance" text anywhere in Edit mode. Full suite green.

- **Mobile pass, surface 3 (part 3): Create tab, Video mode — plus a credit-safety fix caught
  before shipping.** The Video-mode placeholder is now the real, shared `<mg-generate-drawer>`
  web component (`static/mg-generate-drawer.js`) — the exact same element desktop's
  `GenerateDrawer.jsx` mounts for its own Video tab, no reimplementation of form state, live
  cost, submit/poll, or the result strip.
  **First pass shipped a real gap, caught by review before it went out:** mounting the drawer
  only inside `CreateMobile.jsx` meant switching the *outer* bottom-nav tab away from Create
  (to Gallery or Control) unmounted it — and the element's `disconnectedCallback` sweeps every
  outstanding poll timer, so an already-charged, in-flight video render's UI tracking would
  silently die the moment the user left the Create tab (the job keeps running and billing
  server-side regardless; only the UI stops watching it). A 15s v4.0 render is roughly 210,000
  credits — this codebase treats spend paths as sacred everywhere else (no-retry mutations,
  `READ_ONLY` gating, etc.), so this got fixed in the same pass rather than shipped as a
  disclosed gap. Fix: the video host (`VideoMode`, now its own file) was lifted out of
  `CreateMobile.jsx` up to `AppMobile.jsx` itself — mounted once, unconditionally, for the
  lifetime of the whole mobile app, with only a `display:none` toggle controlling visibility —
  the same "lift shared state above the tab switch" pattern already used for `useLibrary()` and
  `useGenerate()`.
  Verified twice over, independently: an instrumented copy of the real, unmodified
  `mg-generate-drawer.js` proved the exact bug live (outer tab switch → disconnect → poll state
  lost) before the fix and proved it gone after (same clicks, same element, zero
  connect/disconnect churn across a Create → Gallery → Create round trip) — then reconfirmed a
  third time against the real running app with the real account: switching to Gallery leaves
  the video wrap genuinely `display:none` while the exact same `<mg-generate-drawer>` DOM node
  persists underneath, untouched. CSS positioning measured live (not just read): zero overlap
  with the header or tab bar, exact fill of the content area between them. No overflow at
  390/430px in any shot mode, including Multi-Reference with all 6 reference slots filled.
  Full suite green (1539 passed) both before and after the fix.

- **Mobile pass, surface 3 (part 2): Create tab, Image mode.** The Create tab's placeholder
  (shipped alongside the Gallery tab) is now a real, working Image generator — prompt, the
  real model/LoRA picker (`<mg-model-picker>`, the same shared web component the desktop dock
  uses), aspect chips, a reference picker, and a real `/api/price`-backed cost badge that
  fails closed ("No cost yet — pick a model first") rather than ever showing a fake or
  formula-derived number. Generate calls the exact same `submitTask()`/`/api/generate` path
  desktop uses — no mobile-specific fork of the spend logic exists anywhere. The design
  mockup's own Generate button is a hardcoded 1400ms fake-busy stub with no error handling;
  this ships the real spend-safety path instead (busy-ref double-submit guard, real
  error/result feed, real `Jobs.track()` completion callback).
  One real defect caught by review and fixed before shipping: a hardcoded hex gradient in the
  new CSS that should have been the existing `--purple-deep` token — fixed to use the real
  token plus a `color-mix()` derivation, matching this file's own established convention.
  Verified live against the real account: the segmented control, all fields, and the real
  model picker all render and open correctly; cost badge correctly shows its real "pick a
  model" fail-closed state. Full suite green.

- **Mobile pass, surface 3 (part 1): the Gallery/Create/Control shell — real Gallery tab.**
  The mobile app's nav skeleton — a 3-icon Gallery/Create/Control bottom tab bar — ships along
  with a fully real Gallery tab, not a decorative preview of one. Every field the design
  shows (search, media pills, Sort sheet, the Advanced Search sheet's 8 fields, the bulk
  Actions sheet) is wired to the same real data engine desktop uses, not the design mockup's
  own inert placeholder inputs — real search, real filter/sort, real pagination (Prev/Next,
  matching the deliberate choice already made for desktop over infinite scroll), real bulk
  actions via the existing `ActionsMenu.jsx` mounted as-is.
  A new `useLibrary()` hook (`gallery/src/hooks/useLibrary.js`) is a mechanical, byte-for-byte
  extraction of `App.jsx`'s own browse/search/filter/sort/paginate/select-mode logic — the
  same lift-out process already used for `useLogin.js`/`useSetupWizard.js`, except this time
  desktop's `App.jsx` itself was refactored to consume the new hook (there's no sibling
  desktop-only copy to preserve here, unlike Login/Setup Wizard) rather than left untouched.
  This is the single highest-risk change of the mobile pass so far — `App.jsx` is the app's
  most-used surface — so it got the most scrutiny: an independent review read the actual
  diff line-by-line and confirmed every prop `Grid.jsx`/`FiltersPanel.jsx`/`ActionsMenu.jsx`
  depend on is supplied identically, then independently re-ran the full suite itself rather
  than trusting the build's reported numbers (1539 passed, matching exactly).
  Selection needed a genuinely new mobile gesture, since desktop's marquee/shift/ctrl-click
  has no touch equivalent: long-press (480ms, cancelled by >10px movement so scrolling isn't
  mistaken for a hold) arms select mode, tap toggles once armed — built on Pointer Events, so
  it also works with a mouse on a resized desktop browser, not just touch.
  A few small calls made without stopping to ask (each cheap, each judged in the design's own
  spirit rather than a shortcut): **Log Out** and **The Loom** link were wired for real since both were cheap and
  it's a real signed-in session; tapping a tile outside select mode shows a disclosing toast
  rather than reusing desktop's `Lightbox.jsx` unadapted into a 390px sheet — that would have
  been exactly the "close enough" shortcut this pass explicitly rejects (Lightbox Mobile is
  its own separate, not-yet-built surface with its own locked design).
  Verified live against the real account (2,313 images, 22 videos) — real thumbnails, real
  pagination reading "Page 1 of 24 · 2,335 matches," a real Sort interaction, zero console
  errors. Full suite green (1539) twice over (build + independent review each ran it).

- **Mobile pass, surface 2: Setup Wizard Mobile.** `SetupWizardMobile.jsx` (intro carousel →
  key entry → sync → ready) built against `Setup Wizard Mobile.dc.html`, switched in via the
  same `useIsMobile()` hook Login Mobile established. Desktop `SetupWizard.jsx` is untouched —
  its state/handlers were mechanically lifted into a new `useSetupWizard.js` hook (the same
  tangled-logic shape `LoginPage.jsx` was in before `useLogin.js`), so mobile consumes the
  identical logic rather than a second copy.
  **The one thing this surface exists specifically to get right, after the Folio incident
  earlier this session:** the design mockup's sync-progress step is a fake fixed-timer
  animation with fabricated numbers, and its key-entry step is a dummy task-id 401/403 probe
  — neither is real. The shipped desktop wizard, it turns out, already calls REAL endpoints
  for both (`POST /api/setup/save-key` for live key validation against PixAI,
  `POST /api/panel/run{action:'sync'}` + polled `GET /api/panel/status` for real sync
  progress parsed from the actual `--sync` subprocess's stdout) — confirmed by reading the
  code, not assumed. `useSetupWizard.js` carries that real logic over unchanged; a dedicated
  review independently diffed the fetch calls in both the desktop and mobile-hook versions
  side by side and confirmed they hit identical endpoints, with zero trace of the mockup's
  fake stand-ins (no `localStorage`, no `SYNC_STAGES` timer, no fabricated counts).
  Verified live: viewport genuinely confirmed at the design's real 390×844 (not just a resize
  call's success message — see the Login Mobile entry's verification note, the same false-
  negative risk applies to every browser-automation surface used this pass), the mobile
  component confirmed mounting via direct DOM check, real click-through confirmed the intro
  carousel and "Skip to setup" phase transition genuinely work (not just render statically),
  and both the intro and key-entry phases' copy matched the real desktop wizard verbatim. A
  pixel screenshot wasn't obtainable this pass (the preview pane's compositor and the real
  Chrome window's resize were both unavailable in different ways) — verification instead
  relied on the DOM/interaction/computed-style checks above, stated plainly rather than
  claimed as a visual confirmation it wasn't. Full suite green (1539 passed). Gallery shell
  (Moonglade Mobile) is next — it defines the shared mobile nav pattern every remaining
  surface routes into.

- **Mobile pass, first surface: Login Mobile + real PWA installability.** The React app is
  installable now — a fresh, real `manifest.json` (correct `start_url:"/"`, this app's actual
  theme color, not copied verbatim from either the classic app's live manifest or the design
  bundle's demo one) plus the real 180/192/512 icon PNGs, wired identically into both app
  shells (`NEXT_PAGE` and `LOGIN_PAGE` in `moonglade_gallery.py`, and the Vite dev entry). No
  service worker, no offline caching — the owner called full offline support "overkill for
  this app," so this is installability only (Add to Home Screen, standalone look), matching
  exactly what any of the 7 mobile designs actually show.
  A new `useIsMobile()` hook (`gallery/src/hooks/useIsMobile.js`, matching the one existing
  hook's established convention) does a real reactive `matchMedia` check around ~430px — not
  a one-shot width read — and `main.jsx` now renders a genuinely native `LoginPageMobile.jsx`
  (built directly against `Login Mobile.dc.html`: mascot peek/bob, blurred "Welcome back"
  transition, live password-strength checklist) below that breakpoint, `LoginPage.jsx`
  unchanged above it. All error copy is reused verbatim from the shipped desktop page via a
  new `useLogin.js` hook — a mechanical, disclosed duplication of `LoginPage.jsx`'s own
  logic (not shared yet; nothing enforces the two stay in sync if one changes later, a real
  but deliberate trade-off for this first surface). Three demo-only QA preview chips in the
  design (expired/locked-out/remote-bootstrap error-state previews, meant for reviewing the
  mockup, not for shipping) were deliberately excluded, documented inline.
  Because this is the first mobile surface, it also doubled as the foundation-risk check for
  everything after it: a dedicated review independently re-read every changed file (not just
  the build report) specifically hunting for the one failure mode this app has hit for real
  before — the unauthenticated `LOGIN_PAGE` shell accidentally inheriting something that
  breaks it (a past incident had it 401/302-loop trying to load authenticated-only scripts).
  Confirmed clean: the only additions to either shell are six static `<link>`/`<meta>` tags,
  zero new `<script>` tags, and `/next/assets/` was already public before this change. Full
  suite green (1539 passed) after a dev-server restart to pick up the template changes;
  live-verified in a real browser at the design's actual 390×844 breakpoint (confirmed via
  DOM inspection, not just a screenshot, after the first verification attempt — the real
  Chrome window's resize tool turned out not to actually shrink the viewport, which would
  have made a screenshot alone a false negative) — desktop login and the authenticated
  gallery both confirmed unaffected at their normal width.
  Two real design questions surfaced during scoping and relayed back for Claude Design to
  resolve (`design_handoff/request-mobile-corrections.md`, on the owner's Desktop): the mobile
  PWA manifest's `orientation:"portrait"` lock contradicts the Loom's own in-app "rotate to
  landscape" instruction, and all 7 mobile designs are tap-only with no swipe gestures
  anywhere despite several natural spots for them (closing the Lightbox, dismissing a bottom
  sheet, the Setup Wizard's intro carousel) — worth an explicit confirm rather than an
  engineering guess either way. Setup Wizard Mobile is next.

- **Folio of Honors ships in the React front door.** Real `/api/achievements` data (real
  points, tiers, earn-dates and ladders) renders in a new
  `FolioOverlay.jsx`: Summary/All/Statistics tabs, the Evolution Ladder tracks, Milestones,
  Masteries, and (once earned) Feats, a category filter, search, and a "Within reach"/"Relics"
  rail — the client derives the same grouped shape the DC's own unshipped `trophy-data.js`
  mock implied, straight from the real flat achievements array (no backend change needed for
  browsing). The gold "🏆 Folio" banner button already fired (`onFolio` → `openOverlay("folio")`)
  but hit a dead overlay key with nothing mounted; that's now wired.
  **The Folio's interactive discovery bits are real, not mocks** — they feed the same real,
  persisted achievement-event endpoint classic's Trophy Hall used, so progress counts
  identically no matter which surface it happens on, and progress earned this way is genuine
  and persists across sessions.
  Live-celebration wiring closes a real, separately-verified gap (not React-specific in
  origin — it never fired after an action in *either* environment, just less noticeable in
  classic's more frequent full-page navigations): a new `Ach.check()` export on
  `static/mg-notify.js` re-runs the achievement-check-and-celebrate pass on demand, called
  from React's existing `mg-gen-done` event listener (`App.jsx`) and `submitTask.js`'s "done"
  branch, so an achievement earned mid-session now celebrates immediately instead of waiting
  for the next hard refresh.
  **A real correction mid-build, caught by the owner, not by review:** the first version of
  the click-to-replay interaction built its own small custom toast, closely following the
  DC prototype's own simplified corner-notification markup — but the DC prototype can't call
  into a real running app's JS, so its toast was necessarily a standalone mockup, not a
  pointer to the real thing. The result looked wrong, had no confetti/fanfare, and — worse —
  never auto-dismissed, sitting open like a warning until manually closed. The REAL, already-
  shipped celebration a genuine new unlock gets (`_mkMoment()`/`_play()`/`_fanfare()`/`_chime()`
  in `static/mg-notify.js` — badge medallion sweep, mascot pop, ring pulse, tier-colored glow,
  and on legendary/feat tiers a full 84-piece confetti + 46-star fanfare across the whole
  viewport, confirmed byte-for-byte matching `Ambient Layer.dc.html`'s own locked spec) was
  never touched by that first build — a second, drifting, incomplete copy got built next to it
  instead of reusing it. Fixed by adding one new export, `Ach.replay(achievement, opts)`, that
  plays the exact same real celebration on demand for an already-earned achievement (not
  queued — immediate, since it's a manual click, not a batch of real earn-events) and returns
  a handle so related card interactions can write directly into that real DOM.
  The custom toast component and its CSS were deleted outright, not kept as a fallback.
  Full suite green (1539 passed) after the fix; live-verified against a real account
  — a real earned feat's replay shows the actual badge, mascot, and full confetti/star fanfare,
  and auto-dismisses on its own after its rarity-scaled hold.

- **Duplicate Review — real matching, real (reversible) deletion, built via a 9-agent
  Workflow + adversarial safety review.** New `GET /api/duplicates` (LOGIN tier) with four
  honest tiers, no fabricated data: **same-media** (Class A, `duplicate_groups()`, same
  PixAI id in >1 location), **identical file** (Class B, `audit_collection(content=True)`,
  byte-hash match), **same seed** (new — a `GROUP BY (seed, prompt_full)` query; `seed` was
  already a real, populated catalog column), and **near-duplicate** (new — a hand-rolled
  dHash perceptual hash, Pillow-only, no new dependency; LSH-banded Hamming-distance
  clustering with union-find so a visual chain merges into one group; this is the only tier
  carrying a real percentage, computed from actual bit distance). Deliberately excluded: any
  CLIP-embedding "similar composition" tier — real infra exists (`/api/similar`) but it
  measures resemblance, not duplication, and wiring it to a delete action risked
  quarantining genuinely distinct images on a false positive.
  Measured against the owner's real ~2,460-file library: all three cheap tiers run in
  ~2.6s combined (zero same-media/identical-file duplicates found today — a clean library —
  but 218 real same-seed groups, so the new tier was exercised at real scale, not just
  synthetic data).
  **The owner's explicit, deliberate choice: Resolve really quarantines files from the web
  UI**, not just a link to run the CLI's Dedup job. New `POST /api/duplicates/resolve` /
  `POST /api/duplicates/undo` (LOGIN tier, matching `api_delete_local`'s reversible-file-move
  precedent; explicit-CSRF class, the same `_check_csrf()` account-mutation routes use).
  **Quarantine only, hard-delete is not reachable under any request body** — verified by a
  dedicated adversarial review pass that actively hunted for a bypass and found none. Every
  quarantine/restore call is gated by `_check_read_only()` and by a new
  `_validate_duplicate_pair()` anti-forgery check (every path must resolve inside `out_dir`,
  its filename's own media_id must match the claim, and the keep/remove pair is re-verified
  as a real duplicate relationship for that group's matchType *at request time* — closes a
  gap where a crafted request could pair real duplicate metadata with an unrelated file). A
  keep-count-0 resolution is refused **server-side**, not just disabled in the UI.
  New `DuplicateReviewOverlay.jsx`, reached from Health's own Duplicates/Reclaimable stat
  tiles (real `<button>`s now, previously static placeholders). Per-group Resolve has no
  extra confirm dialog (the keep/remove choice is already visible and deliberate, Undo sits
  one click away); **Auto-resolve-all gets its own harder-to-misclick gate** — an inline
  panel naming the real blast radius ("quarantine N files across M groups"), computed live,
  not estimated — more friction than per-group Resolve but not a typed-DELETE gate, since
  this is reversible quarantine, not permanent deletion, and overstating the stakes would
  misrepresent the real precedent this codebase's own typed-vs-simple confirm split sets.
  **A dedicated 4-way adversarial review** (one reviewer per angle: the READ_ONLY gate,
  quarantine-never-delete, CSRF/tier correctness, and the frontend click-guard/undo
  correctness) found one real bug before ship: a partial Undo failure (some files in a
  multi-file group restore, others don't) left the card permanently lying about which files
  were still actually quarantined, made a clean retry impossible, and skipped the grid
  refresh even for the files that did come back. Fixed: undo now tracks success per file, a
  tile shows a genuine `RESTORED` state distinct from `KEPT`/`QUARANTINED` when only part of
  a group comes back, a retry only re-attempts the files that actually still need it, and
  the grid refreshes on any real restore, not just a fully clean one. (A second, low-severity
  finding — two concurrent Undo calls for the *same* multi-copy media_id racing on one
  unlocked catalog-row reconcile step — is real but not data-destroying per the reviewer's
  own trace; tracked as a known gap rather than fixed in this pass, since it needs a small
  per-media_id lock and dedicated concurrency test, not a quick patch.)
  Full suite green: **1539 passed, 0 failed**. Live-verified against the owner's real library
  in his real running session: opened Duplicate Review off Health's tiles (218 real same-seed
  groups, 751.7 MB reclaimable, correct default keeper = highest-rated member), Resolved one
  real group (files genuinely moved, counters updated live), Undo restored it exactly
  (counters returned to their pre-resolve values, zero files left behind in `_duplicates/` —
  confirmed on disk, not just in the UI).
  **Optional `--backfill-phash` CLI flag** (+ a Control Panel job chip, since it turned out
  small to add) computes the new near-duplicate tier's hashes; skipped entirely, tier absent
  from results, until a library has run it at least once.

- **Contact Sheet — native React build, not a hand-off to classic.** New
  `GET /api/contact-sheet` (JSON twin of the existing `/contact-sheet` page,
  same `rows_for_media_ids`/`query_catalog`/rating→stars logic, LOGIN tier)
  backs a new `ContactSheetOverlay.jsx`: on-screen preview matching the DC's
  `Contact Sheet.dc.html` layout, plus a genuinely native print — `window.print()`
  scoped by `@media print`, not a redirect to the classic HTML route. Both
  real entry points wired: the Actions menu's "Print sheet" (explicit
  selection) and a new "🖶 Contact sheet" in the Advanced flyout (current
  collection view, added to `Flyout.jsx`). The classic `/contact-sheet` route
  is untouched and still serves `/classic`.
  **Two real bugs caught live, via direct browser verification against the
  owner's real library, before this shipped:** (1) a classic CSS grid
  overflow — a grid item's default `min-width:auto` let a real (large) `<img>`
  force its column wider than its `1fr` track, since the mock's placeholder
  art was too small to ever trip it; fixed with `min-width:0` down the cell/
  image chain. (2) A much bigger one: printing rendered as ~8 near-solid dark
  blank pages. Root cause — the overlay was nested inline in `App.jsx`'s tree
  like every other overlay, deep inside `#root` *after* the entire multi-
  thousand-image gallery grid in DOM order; the print CSS's `visibility:hidden`
  approach hides paint but not layout height, so print pagination reflected
  the whole hidden grid's real height, with the actual sheet content buried
  many pages down. Fixed by portaling `ContactSheetOverlay` straight to
  `document.body` (`createPortal`, matching `ActionsMenu.jsx`'s own portal
  precedent) so print CSS can just `#root { display: none }` outright instead
  of relying on visibility tricks. A third small fix in the same pass:
  `mg-notify.js`'s Activity FAB/toast host (`#jobs-fab`/`#mg-toasts`) also
  live outside `#root` (plain-JS, appended straight to `document.body`), so
  they needed explicit exclusion too — otherwise the Activity pill printed
  in the corner of every page.

### Added

- **Control Panel — ported as a MODAL, not the DC's own designed page, per the owner's live
  2026-08-02 correction** ("Control panel is now ALSO modal. no separate pages anymore").
  `ControlPanelOverlay.jsx` carries the DC's real content (Maintenance tab's job console +
  tile grid, Users and Trash sub-overlays, the server power modal) inside the
  same `.mgv-scrim`/`.mgv-host` shell every other overlay uses, sized much larger. The
  Panel nav pill (`NavSpine.jsx`) changed from a full-page `href:"/panel"` to
  `overlay:"panel"`. Confirmed before writing a line of it: the ENTIRE Maintenance job
  console (Sync, Organize, the 5-stage Dedup pipeline, Rebuild thumbnails, Similar index,
  Checks, Test pull) is already real, whitelisted backend via `PANEL_ACTIONS` +
  `/api/panel/run`/`/api/panel/status` — the same mechanism Setup Wizard's sync phase
  already uses — so this is a port, not new business logic, for that whole surface. Users
  (`/api/users/*`), Trash (`/api/trash/*`), and server Stop/Restart (`/api/server/stop|restart`
  + `/api/ping`) are all equally pre-existing and real. One new backend route:
  `GET /api/panel/summary`, a thin JSON twin of `/panel`'s own long-standing aggregation
  (same fields, same local/destructive action-visibility rule) — no new business logic,
  just a fetch()-shaped view of data `/panel` already computed every request.
  **Two disclosed departures from the DC:** the job console's "ledger" (run history) and
  "checks" last-run timestamps are the DC's own in-memory demo state — nothing in this app
  persists per-action run history, so they're dropped rather than fabricated. The power
  modal's `RESTART_STAGES` (5 fake timed stages, "Draining running jobs...") are replaced
  with classic's own real `_watchServer()` mechanism: poll `/api/ping` until the server
  goes down then comes back (restart) or stops answering (stop), then reload — the actual
  observable signal, not an invented progress bar.
  **A dedicated adversarial review pass (5 agents, one per sub-feature, each independently
  verifying its own findings against the real component and route code) caught 12 real,
  confirmed defects before this ever shipped — all fixed in the same pass:** a finished
  read-only Check's own output (the entire point of running one) was discarded the instant
  it completed, with no result ever shown; `done_with_errors`/`warn_count` were folded into
  an identical-looking "done"; an already-running job (e.g. from the scheduler) went
  undetected on open, showing the idle grid as if nothing were happening; destructive
  Maintenance buttons rendered from the unfiltered action list instead of the
  locality-filtered one, so a LAN session saw live buttons that 403'd on confirm; Stop's
  and account-removal's real error responses were silently discarded; there was no UI path
  for a local session to reset another account's forgotten password despite the backend
  route existing for exactly that; the Trash panel's typed-DELETE confirmation wasn't
  scoped per action (switching from "delete selected" to "Empty trash" without retyping
  could empty the whole trash on the leftover word) and didn't snapshot the selection
  (the grid stayed clickable underneath the confirm dialog); Trash had no pagination past
  its first 60 items; Restart could be clicked while unsupervised with no feedback until the 409 came
  back; neither Stop nor Restart had any confirmation step at all (classic gates both
  behind `window.confirm()`); clicking Cancel during Restart's in-flight POST didn't stop
  an orphaned ping-poll from later firing an unprompted reload; and a refused restart left
  the modal visually stuck showing a still-spinning "in progress" state next to its own
  refusal text. Fixes: capture and show a job's final tail in a dismissible result banner;
  branch on `done_with_errors` with its own warning treatment; check `/api/panel/status` on
  mount and resume polling if a job is already running; read actions from
  `summary.actions` (locality-filtered) instead of `summary.all_actions`; surface every
  discarded error into visible UI state; add a per-account "reset password…" control for
  local sessions; scope the Trash confirm word to a snapshot taken when the dialog opens
  and disable the grid/other trigger while it's open; add Trash pagination; disable Restart when
  unsupervised; add a real two-click arm-then-fire confirmation (reusing the same inline
  pattern `ActionChip` already used for destructive Maintenance actions) for both Stop and
  Restart; guard the post-Cancel race with a ref; and give a refused restart its own
  distinct "failed" visual state instead of leaving the busy chrome running next to it.
  New/updated coverage: `tests/test_panel.py`'s `/api/panel/summary` tests (parity with
  `/panel`, out_dir/action withholding for a LAN caller) and
  `tests/test_render_harness.py::test_control_panel_runs_real_jobs_and_manages_a_real_account`
  — a real safe job run against the harness's own real catalog (with its now-visible
  result), a real account added and removed, a real Trash round-trip, and the
  power modal's real two-click-confirm + ping-poll reconnect sequence (server
  stop/restart themselves stubbed — running them for real would kill the shared test
  server every other test in the file still needs).
  579 loom + 1485 Python tests green.

- **Setup Wizard — the React front door's own first-run onboarding, ported from the DC's
  theatrical 4-phase design (intro carousel → key entry → sync → ready), driven by the
  same real endpoints classic's plainer two-banner version has used for a long time**
  (`/api/setup/save-key`, `POST /api/panel/run{action:'sync'}` + polling
  `/api/panel/status`, `/api/stats`) — zero new backend routes. `next_gallery()`'s boot
  payload gained `needs_key`/`catalog_empty` (the identical computation classic's
  `index()` has always made — a fresh `config.json` read, not the module-cached
  `core._cfg`, so a key pasted moments ago takes effect on the very next load); `main.jsx`
  mounts `SetupWizard` instead of `App` whenever either is true, matching `LoginPage`'s
  own pattern (App never mounts against a keyless/empty session). Owner's call on seeing
  it live, unprompted: "a bit more theatric now but still gets the job done quickly."
  **One disclosed departure, forced by what the real backend actually reports:** the DC's
  sync phase is 5 fake, individually-timed stages (900ms/1100ms/900ms/800ms/700ms
  hardcoded) revealing 3 made-up per-media-type numbers one at a time. The real `--sync`
  job reports one combined done/total/new counter, not a per-type breakdown, and finishes
  whenever it actually finishes. Shipped instead: one real, continuously live-updating
  progress bar plus two real reveal chips (synced / new), and the DC's real per-type
  numbers (images/videos/collections) appear for real on the ready phase from `/api/stats`
  — relocated to where the app actually has that breakdown, not fabricated to fit a timer.
  The "get your API key" link uses the DC's own `pixai.art/en/profile/edit/api` verbatim
  (verified live to be the real, correct destination — `platform.pixai.art`, classic's
  link, is the developer-docs site and says as much itself: "generate an API key from your
  profile settings" on pixai.art).
  New coverage: `tests/test_render_harness.py::test_setup_wizard_onboards_a_genuinely_fresh_install`
  against a dedicated, genuinely fresh install (empty catalog, no key) — real intro
  carousel navigation, a real `POST /api/setup/save-key` write (only `core.account_info`
  mocked, this harness has no real PixAI credential), a real reload proving the
  server-side `needs_key` flip persists, then the sync phase's live progress/error/retry
  logic proven against realistic stubbed responses (a real subprocess sync needs a real
  account this harness doesn't have).
  **A real, serious mistake caught mid-build, not shipped:** the first version of this
  test's fixture redirected `core._config_path()` (the mechanism most config-touching
  code uses) but not `core.__file__` — the SEPARATE mechanism `/api/setup/save-key`
  specifically derives its path from (see its own docstring). The test's fake key landed
  in the actual checkout's real `config.json` instead of the fixture's throwaway one,
  overwriting the real `PIXAI_API_KEY`. Caught immediately by checking the file; the real
  value could not be recovered (never captured by anything), so the owner had to re-paste
  their real key. Fixed by redirecting both mechanisms in the fixture (matching
  `tests/test_setup_wizard.py`'s own `_redirect_config_to()` helper, which already existed
  for exactly this route and should have been the template from the start). The owner also
  had three leftover accounts in that same real `config.json` (`AUTH_USERS`) from earlier
  live-verification passes this session — not part of this mistake, but found while
  investigating it, and removed at the owner's request. See `docs/DECISIONS.md`'s
  2026-08-02 entry of the same name for the general lesson.
  579 loom + 1482 Python tests green; visually confirmed against the owner's real server
  (read-only — the real install's `config.json` was deliberately not touched again for
  this verification, so the check was limited to confirming the account-creation
  bootstrap page renders correctly against the now-empty `AUTH_USERS`, not a full
  logged-in run-through of the wizard itself, which the render-harness test above
  already covers in full against an isolated server).

- **Import — ported from classic's real, working `ImportUI` onto the React front
  door.** Confirmed before writing a line of the component: `POST /api/import-local`
  (multipart `files[]` + optional `collection`, localhost-only, no CSRF) has been
  live and proven since classic's own Web Import modal — zero backend changes
  needed. `ImportOverlay.jsx` is a straight behavioral port: drag-and-drop + native
  browse/browse-folder pickers, media-only filtering, de-dupe by (name, size), a
  24-item preview cap with an explicit "all N will still import" note (only the
  *preview* is capped — classic's real users import in the hundreds, unlike the
  design handoff's own 3-row demo), and the same collection picker with inline
  "+ New collection…" entry. Wired into `App.jsx`'s existing `collections` state /
  `fetchCollections()` / `afterMutation()` pattern (the same one My Art and Contests
  already reuse) so a newly-created collection reaches the picker without a page
  reload. `soon: true` removed from the Import nav pill.
  **Found and fixed live, via the new end-to-end test below, before this ever
  reached a real session:** the success path cleared `files` immediately on a
  successful import, and the confirmation banner was rendered *inside* the
  `files.length > 0` branch — so a successful import instantly flipped the view
  back to the empty drop-zone, swallowing its own "✓ Imported" message. The server
  logs showed the import genuinely succeeding; the UI never showed it. Restructured
  into an explicit three-way branch (empty / staged / done) so the confirmation
  renders regardless of the now-empty file list, with "Import more" / "Done"
  actions.
  New coverage: `tests/test_render_harness.py::test_import_overlay_uploads_real_files_and_updates_the_catalog`
  — a real Playwright test against the real live server (not the Flask test
  client, not a manual click-through): two real, differently-sized PNGs through
  the real `#mgim-file-input`, a real multipart POST, real bytes landing under
  `imported/`, real new `catalog.db` rows tagged to a brand-new collection typed
  through the real inline picker, and — the specific regression this test exists
  to catch — closing and reopening the overlay to prove the just-created
  collection is offered again without a page reload. `tests/test_import_local.py`
  already covers the backend contract itself (naming, zip-slip, localhost-only);
  this proves the new component actually drives it correctly.
  579 loom + 1481 Python tests green; visually confirmed against the owner's real
  logged-in session on the latest build.

- **My Art + Contests overlays — the other two of the five nav pills that turned
  out to already have real, complete designs sitting inside `Frontend Gallery.dc.html`
  (`ovMyArt`/`ovContests`) and real, working backend routes sitting unused
  (`/api/your-art`, `/api/contests`).** `MyArtOverlay.jsx` renders four real stat
  tiles (published / total likes / comments / views-of-top-N) and a top-posts-by-views
  list, row click opens the real post via `App.jsx`'s existing `openDetails`.
  `ContestsOverlay.jsx` renders one featured official contest plus a community
  grid with real prize/vote-type/dates/cover art; card click opens the real
  pixai.art contest page in a new tab. Both share `overlays.css`'s generic
  `.mgv-*` shell (scrim/host/slab), matching the pattern `HealthOverlay.jsx`
  established. Zero new backend work — same shape as Import. `soon: true`
  removed from both nav pills.

- **The React Login page — real JSON auth, per the 2026-07-31 feasibility map's
  own call.** That map named this explicitly as unfinished, real work: "A SPA
  needs real `POST /api/login` -> JSON and a JSON logout before auth can be
  driven from React at all." Built against `Login.dc.html`'s real spec verbatim
  (rotating 8-phrase tagline shared with the gallery banner's own `useFlavour`
  hook — extracted to `hooks/useFlavour.js` so both use the same one, not two
  copies; the metallic sign-in button; the mascot pop/bob; the welcome overlay)
  — with two disclosed departures: the DC's `signIn()` is a demo (2200ms then
  5600ms of hardcoded timeouts before it "succeeds"); this fetches
  `POST /api/login` for real and navigates the instant it resolves, no
  artificial hold. And the DC has no error state at all ("it always
  succeeds") — reuses Setup Wizard.dc.html's already-designed inline
  error-note treatment rather than inventing a new one. First-run/bootstrap
  account creation has no design of its own yet and stays on classic
  `/login` untouched — see `design_handoff/request-bootstrap-account-creation.md`,
  handed to design rather than improvised.
  New backend: `POST /api/login`/`POST /api/logout` reuse the classic route's
  exact CSRF/lockout/session-establish machinery (`_login_try_acquire`,
  `_establish_session`, `_safe_next`), JSON in, JSON out, never a redirect.
  `/login` GET now branches: a real account already existing (the common
  case) serves a new, deliberately minimal `LOGIN_PAGE` shell instead of
  reusing the full gallery template — caught live, not guessed: reusing
  `NEXT_PAGE` verbatim would have shipped 8 `<script src="/static/mg-*.js">`
  tags for surfaces the login page doesn't use, all newly unreachable by an
  unauthenticated visitor (302 loops back to `/login`, the module script's
  own fetch got HTML back and threw "Unexpected token '<'", the bundle never
  ran). `/next/assets/` joined the public allowlist (plain compiled code, same
  reasoning as the manifest); the 8 `/static/mg-*.js` files
  stayed exactly as gated as always, since `LOGIN_PAGE` never references
  them. Zero-accounts-and-not-local (a LAN device hitting a fresh,
  not-yet-bootstrapped install) still gets the classic safety message, not a
  functionally-pointless sign-in form — keyed on `no_accounts`, not
  `bootstrap_mode`, which was the wrong condition on a first pass and would
  have quietly regressed that state.
  **Caught and fixed in the same pass:** extracting `useFlavour` out of
  `Banner.jsx` dropped its own unrelated `useState`/`useEffect` import (the
  live-stats fetch) — a real `ReferenceError: useState is not defined`
  crashing the MAIN authenticated gallery page for every user, not just the
  new login page. Restored; verified live afterward with zero console errors
  on both pages.
  Verified live end-to-end: the isolated Browser pane's unauthenticated
  session (never the owner's real logged-in Chrome) — correct sign-in card,
  a wrong-password attempt showing the real inline error and nothing else,
  zero console errors — plus the owner's actual authenticated session
  reloaded clean. Full suite green (579 loom + 1480 Python, including a
  fixed race in `test_render_harness.py`'s login helper: `page.click()`
  doesn't wait for an async fetch-then-navigate chain the way it waits for a
  native form submit — `expect_navigation` now ties the wait to the real
  navigation instead of the current, already-settled page).

- **First-run account creation, on the React Login page — the answered design
  request, built the same night it came back.** `design_handoff/request-bootstrap-account-creation.md`
  (handed to design rather than improvised, per the owner's standing rule that screens
  are designed, not improvised by the assistant) came back with a real, complete spec: a toggle on the
  sign-in card, direct owner-framing copy ("You're setting up this server —
  this account will own it"), a proactive password-requirement checklist with
  live ✓/· marks, per-field errors, and a calmer non-red banner style for the
  rare remote-device refusal — all previewable via demo-only chips.
  Built against it, with one disclosed simplification: the sign-in⇄create
  **toggle links are not shipped**. `boot.no_accounts` already decides
  server-side which mode could ever succeed for a given visitor (the React
  page only reaches the zero-accounts state at all when `bootstrap_mode` is
  genuinely true — local request, no account yet), so there is exactly one
  meaningful mode per visitor; the DC's own note says the toggle is "gated
  server-side... shown here for review," not a real interaction to ship. The
  password-requirement checklist, per-field errors, and framing copy are all
  built in full for whichever single mode applies. The three demo "preview:"
  error chips aren't shipped either (explicitly demo tooling); every real
  error still surfaces through the one `.lgn-error` style already used
  elsewhere on the page.
  Backend: `POST /api/login` gained `mode="create"`, mirroring classic
  `login()`'s own bootstrap POST branch exactly — same `bootstrap_mode` gate
  re-checked server-side regardless of client state, same
  `core.username_problem`/`password_problem`/`add_or_update_web_user`. `/login`
  GET's routing widened from `not no_accounts` to `not no_accounts or is_local`
  so the bootstrap state reaches React too (previously it only ever got the
  classic form, before this design existed).
  **Caught and fixed in the same pass:** the mascot's `<img>` had a real
  animated-or-still fallback ladder in classic (`login_nel.webp` →
  `login_nel.png` → `mascots/login_nel.webp` → `mascots/login_nel.png` →
  `mascots/gen_nel.png`, a real regression fixed once already in this app's own
  history) that the first Login-page pass
  quietly dropped to "hide on first error." Ported in full via `onMascotError`.
  Also: the DC's `--emerald` hint-list color turned out to be a real,
  distinct token in this app (not a guess-and-fallback) — corrected from an
  initial `--green` substitution.
  Verified live end-to-end against a genuinely fresh (zero-account) install:
  create-mode renders with the real framing copy and hint list; a weak/
  mismatched submission is blocked with the right errors and the hints stay
  unmet; a valid submission creates the real account, establishes a real
  session, and lands on the live gallery; reloading `/login` now shows
  ordinary sign-in mode, and the new account signs back in for real. Full
  suite green (579 loom + 1480 Python).

- **The Runs reel rebuilt against the real click/prefill/batch spec — reuse, not
  reopen.** Owner correction (2026-08-02): a done reel tile's click was shipped as
  "open the image," when the design's own intent, present in the DC from the start,
  was "reuse this run's prompt and settings." Rebuilt: a done tile's click now calls
  `GenerateDrawer`'s `prefillFromRun`, which fetches the same `/api/next/detail`
  Details/Lightbox already use and maps the row onto the real composer setters
  (prompt, negative, frame from the row's true width/height, steps, cfg, seed) —
  never `g.generate()`, the user reviews and submits themselves. A composer chip
  ("↺ from #N") shows the lineage. Running tiles have no click. All fake-progress
  code (`pctOf`, the percent strip) is gone — PixAI reports no per-task render
  progress, so a running tile is an honest indeterminate placeholder, not a
  synthetic clock. A real count>1 submission is one atomic PixAI job with N
  media_ids: while running it now renders as a real NxN grid of placeholders
  "sized by how many images were requested, capped at 4" (the spec's own words);
  the instant the job resolves it fans out into N independently-reusable result
  tiles, one per real media_id — no synthetic per-image batch simulation needed,
  our data model is simpler than the DC's demo. `count` threads through
  `submitTask.js` → `Jobs.track`/`Jobs.register` (`static/mg-notify.js`, new
  optional 3rd param, byte-identical for every caller that doesn't pass it) →
  the job log, so the reel can render the real number without guessing.
  Adversarial verify caught a real issue here: the first pass's report justified
  skipping the batch grid with a spec quotation that did not exist — the
  technical reasoning (no `task_id` returned from `generate()` to correlate) was
  accurate, but should have been disclosed as a gap, not dressed up as spec
  authorization. Built for real instead once the actual blocker (attaching
  `count` at submit time) turned out to be a small, addressable gap, not a hard
  wall. Two smaller findings from the same pass also fixed: the reuse tooltip/chip
  copy ("Use the settings…") implied a full restore when LoRAs, count, mode, and
  the boosters are deliberately left untouched (data-forced — the catalog's
  `loras` column has no ids to fuzzy-match safely) — reworded to "prompt & core
  settings" everywhere it appears; and two CSS classes orphaned by the rewrite
  (`.mgdock-tilestrip`/`.mgdock-tiletrack`) were removed.
  **Fixed in the same pass, found live during verification:** reuse-prefill's
  model restore failed silently on every click, old runs and brand-new ones
  alike — "Model lookup failed" toast, model left unset. Root cause: the
  catalog's `model_id` column stores the *version* id a task actually rendered
  with, not the *base model* id the model-lookup flow expects — feeding a
  version id into "list this model's versions" always returns empty. Fixed with
  a real reverse lookup that asks PixAI for the base model behind a given
  version id (a rare one-off on a click, not a hot loop) and reads the
  base-model id it already returns but nothing was extracting. Exposed via
  `/api/model-version?version_id=X`; `prefillFromRun` resolves the base id
  first, then calls `applyModelRow` exactly as a fresh market pick would —
  never trusting either id blind. Fails soft: an unresolvable model (removed, or
  otherwise not resolvable) leaves the composer's model untouched rather than
  repeating the wrong-id failure toast for a case that isn't the user's mistake.
  7 new tests (model-version reverse-resolve + the route). Verified live end to
  end against the real account: submitted a real 3-image job (Tsubaki.2 +
  a real LoRA) — the running batch grid rendered correctly, the job resolved to
  3 independently-tagged tiles at 0 credits (free card), and reuse-clicking one
  restored prompt/frame/steps/seed *and* the model, clean, no error toast.
  579 loom + 1480 Python tests green.
- **The Generate dock — the centerpiece surface, actually installed.** Reshelled from
  the pilot's right-side drawer into the designed bottom-center glass dock: the RUNS reel
  (real jobs from `/api/jobs`, today/yesterday, live thumbnails, free-card/cost tags —
  no seeded data), the Image/Edit/Video tab strip with History, the peek pill when
  collapsed with runs live, the three staggered settings slabs (Model & LoRAs / Frame /
  Tuning) on the Image tab, the composer footer with the real `<mg-cost-badge>` and
  credits line, and the full measure/motion contract (dock-in/out, expand/collapse,
  reel sizing tiers) verbatim from the DC. Generation machinery is completely
  unmodified — submit paths, pricing, polling, the video prefill contract, the
  never-unmount rule — all traced and confirmed by adversarial review. One gap
  disclosed rather than faked: job records carry no settings snapshot, so a run's
  click opens its image today, not a settings reload; the header says so honestly.
  Verified live end-to-end in a real browser: dock open/close, Edit's Enhance→Open
  Filters flow, and Video's shared drawer machinery all confirmed working.
- **Fixed: the Art Filters compare panel could overlap the new dock.** Its placement
  math was inherited from the old side-drawer (try left of it; else centre) and never
  adapted — against a bottom-anchored dock, "beside" doesn't exist and the leftover
  vertical anchor hugged the bottom of the screen, overlapping the dock's own reel and
  composer instead of sitting cleanly above it. Now always centred horizontally with
  its available height capped and its bottom edge anchored above the dock's top edge.
  Caught by the same adversarial review, verified fixed live (Enhance → Open Filters
  now renders cleanly above the dock, zero overlap).
- **`<mg-model-picker>` conformed to the DC's "Base model" panel** (owner ruling: conform to
  the design, no exceptions) — card anatomy, search field, and grid now match the design's literal
  values (11px radius, accent-border-only selection, no hover rule, Official pill, the
  1:1 cover, 9.5px meta typography). The old green "compatible" text badge is gone (the DC
  has none); a confirmed-incompatible LoRA (`compat:'no'`) gets the DC's warning
  treatment — dimmed cover, ⚠ badge, blocked from a fresh pick — while `'unknown'`/no-base
  stays fully live (never overclaiming data the server doesn't have). Real data only: no
  base-model cost line (the search payload carries no rate), LoRA weight ranges from the
  live `MG_LORA` table, not the DC's demo numbers. The picker's open-path speed law holds
  exactly — still one fetch, verified byte-for-byte against HEAD; all four consuming
  hosts (classic, Loom, /next, the upscale panel) unmodified. Adversarial verify caught
  and fixed a real edge case first: a LoRA selected before a base-model switch could
  render both selected AND click-dead in the same grid (no way to remove it from the
  picker itself) — now matches the DC's own toggle order, where removing an
  already-picked item is always allowed even after it goes incompatible. The
  picker-parity-round2 suite (pins the component's source, no browser harness) updated
  to the new design's real values rather than reverted; full suite green (579 loom +
  186 Python).
- **THE FLIP: the redesigned app owns the front door.** `/` now serves the React app;
  the classic gallery moved to `/classic` (every `url_for("index")` in its own templates
  follows automatically). `/next` stays as an alias so pilot-era bookmarks and pushState URLs
  keep working; post-login lands on `/`. The flip also surfaced a real gap the suite then
  caught: the React page never carried the global
  401 session-expiry guard every classic page embeds — it does now.
- **The Health overlay — the first of the six designed nav overlays, ported for real.**
  In-app modal from the Frontend Gallery DC's ovHealth slab (980px glass slab, stats
  grid, months/models bars, tag chips, prompt word cloud, LoRA chips, folder breakdown,
  uncataloged note), fed by the new `GET /api/health` (gap-audit route #10 — the same
  `collection_health()` computation the classic page bakes into HTML, as JSON). The DC's
  live affordances are wired to real filters: clicking a top-model count, a tag, or a
  LoRA closes the overlay and applies that filter through the same path every filter
  control uses. The Duplicates/Reclaimable click-through is parked (styled, inert) until
  Duplicate Review ports. Health's two earlier stand-ins — the classic-page bounce and
  the dimmed dead pill — are both gone.
- **Grid crop clamp widened to fit 16:9** (`R_MIN` 0.62 → 0.55, disclosed deviation for
  the design side to adopt): the spec's floor sat above 16:9's 0.5625, which put every
  widescreen render "under the knife by design" — the exact residual cropping the owner
  flagged in QA. Only genuine panoramas and ultra-talls crop now, top-anchored.
- **Fixed: a job stuck 'running' for hours had no way to clear it from the Job Tracker.**
  The dismiss control only ever rendered for jobs already in a terminal or `stale`
  status — a job the orphan-reconciliation sweep hadn't (yet, or ever) resolved just sat
  there forever with no `×`. The backend's dismiss endpoint never actually required a
  terminal status; the gap was purely in the UI. Added a second, deliberately quieter
  "Stop tracking" text link for any non-finished job, gated behind a plain-language
  confirm that's explicit about what it does and doesn't do: it only stops the local
  tracker from watching the job — it does not cancel anything on PixAI or touch credits,
  and if the job really was still running, the finished image still lands in the library
  later. Verified live: registered a fake stuck job, confirmed Cancel leaves it alone and
  OK removes it from both the API and the tray.
- **The gallery grid, Loom Masonry v1 — real aspect ratios, no more random cropping.**
  Replaces the decorative "every 6th card spans 2 rows" pattern, which was fine over
  placeholder art and produced arbitrary crops over the real 35k-image library. Now: every
  card's row span comes from ITS OWN image's true `width`/`height` (clamped .62–1.85), so
  `object-fit: cover` has nothing left to crop in the common case; only genuinely
  out-of-range images (panoramas, ultra-talls) crop at all, top-anchored. The mock's
  double-height rhythm survives as chosen feature slots (1-in-9 cadence, drifting per
  page) — the squarest of the next 12 images is picked to fill the slot rather than
  whatever lands there getting cropped into it. Spec: design side's `grid-algorithm-spec.md`
  (round-2 relay, answering the owner's grid question). Verified live against the real
  library in Chrome: 11 feature slots landed at the exact predicted positions, zero
  unexpected crops across 44 sampled cards.
- **The React conversion, Phase 2 — the redesigned Frontend Gallery + Lightbox live at
  `/next`.** Banner (hero/slim) with the metallic Generate/Loom/Folio trio and live stats
  from the new `GET /api/stats`; glyph-spine nav; separator bar hosting the credits chip;
  the library bar's ⚲ Filters collapse pill with its own-row tray + the 8-item Actions
  menu (page-level render, selection-gated, ruby pair last); full select grammar (checkbox
  single-select, drag-marquee under Select, shift range, ctrl/⌘ toggle, click → Lightbox);
  the Generate dock as a true toggle with deferred unmount and `#image|#edit|#video` deep
  links; the new full-bleed Lightbox (stars, action chips, upscale flyout, filmstrip,
  slideshow, the innermost-first Esc chain). Backend: five JSON routes — `/api/stats`,
  `/api/delete-local`, `/api/collection`, `/api/replace-prompts`, and `/api/delete-tasks`
  (localhost tier kept, `_check_read_only` enforced, shares the page route's worker so the
  two can't drift) — with 19 new tests; the old redirect routes stay until demolition.
  Every workstream adversarially verified against the DC prototypes; the five confirmed
  defects (Esc blocked by the upscale panel's own focus, a page-boundary TypeError, a
  stale shift-range anchor across pages, one easing drift, the midless `#video` deep
  link) fixed before this commit.
- **The React conversion, Phase 1 — the `mg-*` components respecced to UI Kit v2.** Visual
  only, public APIs frozen (classic pages still mount everything unchanged). Generate
  drawer: metallic skin-aware submit + glass chrome + both-ways dock motion. Cost badge:
  metallic credits chip, gold membership-warning dot + gold-bordered billing tooltip
  (visual states now; expiry data arrives with the `/api/account` extension). Notify:
  toast kind hues + motion vocab, the toast's legendary/feat frames kept, and **the Folio
  grid-card ornate frames dropped** (owner call 2026-07-31 — tier now reads from band +
  glow). Pickers: glass surfaces, tooltip law, both-ways motion; picker-core untouched,
  zero new fetches (the one-fetch speed benchmark holds). Upscale panel: glass + metallic
  respec. Each component adversarially verified value-by-value against the kit card; the
  verify pass caught and we fixed a real spend-path defect the respec would have shipped
  (the upscale panel's new 340ms closing fade left a re-enabled Go clickable — a double
  click could have paid for a second generation; `pointer-events:none` on `[closing]`
  restores the guard the old instant-close provided). The React pilot (`gallery/`
  Vite app, the `/next` page + its purpose-built API, route tiers pinned at LOGIN) salvaged
  verbatim off `gallery-top`, which has now yielded everything it was kept for. Rode along:
  the per-port `SESSION_COOKIE_NAME` fix, so two Moonglade instances on different localhost
  ports no longer evict each other's login. The three z bands (components 0–7 ·
  overlays 300–500 · ambient/celebration 510–520) are documented at the top of
  `DESIGN_TOKENS_CSS`. The JSON-route gap audit ran over all 19 redesign surfaces:
  20 routes to build + 11 extensions, matrix in `design_handoff/gap-audit.md` (local
  working material), summary + owner calls in `docs/ROADMAP.md`.
- **`--loomc` token added to `DESIGN_TOKENS_CSS`** — the Loom's fixed-meaning cyan
  (`#47cbc3`), same value as `--blue`, added under its semantic name because the UI Kit v2
  designs (Claude Design, new-frontend era) reference the hue as `var(--loomc)` and it
  would fall back silently at handoff otherwise. Kit pages re-stamped by the exporter.
- **Fixed: a locally-imported image (Art filters' Save to library, or anything else through
  `/api/import-local`) could save successfully and still never appear on the gallery's first
  page.** Owner: *"It says saved but does not appear in the gallery."* Not a sandbox artifact
  and not a duplicate — confirmed directly against `catalog.db` rather than trusting a
  screenshot. The real cause:
  `created_at` is sorted as a **plain string** (`_SORT_SQL`/`_DEFAULT_SORT_SQL` have no
  `datetime()` wrapping), and `run_import_local()` stamped it in **naive local time** with no
  timezone marker (`time.strftime(..., time.localtime(mtime))`), while every PixAI-collected
  row stores `createdAt` in **UTC with a trailing `Z`**. A file saved at 23:0X PDT on the 29th
  reads as `"2026-07-29T23:0X:XX"` — a plain string that sorts *behind* `"2026-07-30T06:0X:XX.XXXZ"`,
  even though 06:0X UTC on the 30th is 23:0X PDT on the *same* evening the file was actually
  saved. The row was real, correctly thumbnailed, and correctly counted in the total the whole
  time (confirmed: filtering Source → Imported showed it immediately) — it just never sorted
  near page 1 of "newest first." Fixed by stamping UTC + `Z` instead, matching the PixAI
  convention exactly, in `run_import_local()` and in the four `createdAt`-missing fallbacks on
  the generate/edit/video/reference-video collect paths (same latent inconsistency, same fix).
  Required a server restart to take effect (the module was already imported in the running
  process) — verified live afterward: a fresh save's `created_at` lands as `…Z` UTC and the
  item is genuinely the first tile in the default view.
- **The handoff map: `static/design-handoff.html`, a new kit Reference card.** Component
  linkage measured against the live app (which of the three surfaces mounts each `mg-*`
  component, with real grep counts), each component's in/out interface (attributes and
  `mg-*` events), the live design decisions that touch them, and a measured tally of the
  hardcoded font-size/radius/gap/breakpoint/z-index values across all three surfaces —
  explicitly labeled as recurrence, not named tokens. Pushed to the Claude Design project
  along with `mg-art-filters.js` (the one component that had never been uploaded) and a
  refreshed `kit/design-tokens.css` carrying the app's since-added `--loomc`.
- **The design kit: generated token pages + the "Moonglade Athenaeum" Claude Design project.**
  Every standalone harness page in `static/` now carries the app's full design tokens between
  generated `mg-tokens` markers — `tools/export_design_kit.py` regenerates them (plus
  `static/design-tokens.css`) from `DESIGN_TOKENS_CSS`, and `tests/test_design_kit_sync.py`
  fails the suite on drift; the old hand-typed slices had in fact drifted. New pages:
  `design-tokens.html` (palette + type, self-deriving), `mg-upscale-panel.html` (the dynamic
  ratio cap is the demo), `mg-notify.html` (Toast kinds + the Activity shell). The whole kit is mirrored to a claude.ai/design
  design-system project via DesignSync, where each page is a card — see docs/DECISIONS.md
  (2026-07-29) for the project id and the `gallery-top` merge note.

- **`--sync-similar` — top up the visual-similarity index instead of rebuilding it.** Also a
  Control Panel job, *Top up the Similar index (adds only what's missing)*, listed above Rebuild
  so the non-destructive action reads first. `sync()` was always incremental — it skips
  media_ids already indexed — but the only way to reach it was `rebuild()`, which drops the
  table first. So the single available action was also the most destructive one, and after an
  interrupted build the obvious move discarded every row that had survived. Measured on a
  library of 35,106 images whose rebuild was killed at 75%: topping up the missing 8,706 took
  **11.7 min against ~38 min** to re-embed everything, and it cannot lose the rows already
  there — whereas a fresh rebuild dying again leaves strictly less than it started with. Reach
  for `--rebuild-similar` only to cure an index that is genuinely broken, not merely incomplete.

### Added

- **An imported clip now gets its opening and closing frames from itself.** A shot generated on
  the board takes its opening frame from whatever was fed in, but an imported, already-rendered
  video had nothing to take one from — so Deep Focus showed two empty frame slots for a shot
  whose frames were sitting in the very file already on disk. Both ends are now extracted with
  ffmpeg on import, uploaded, and thumbnailed. Uploading (free) rather than only writing a local
  still is deliberate: it makes them real media ids, so an imported clip's closing frame is a
  valid continuity hand-off into the next shot, exactly like a generated shot's. The card lands
  instantly and the frames fill in a beat later, so nothing waits on ffmpeg; if only one end
  survives extraction or upload, that end still lands.

### Changed

- **A board shot card actually shows its opening frame.** The frame box was 48px tall against a
  144px-wide card (`.lv-cards` minmax(158px) minus the card's padding), and `object-fit: cover`
  meant that discarded ~40% of the height and showed a middle band. A 16:9 frame wants ~81px at
  that width and a 2048x1072 clip wants ~75px, so the box is now 80px. Landed right after
  imported clips started carrying real first/last frames, which is what made the crop obvious:
  the frame had been there, just not visible.

- **The Loom is reachable from a phone.** Its nav button was hidden below 480px, on the theory
  that a dense multi-panel tool could not work on a phone screen. V2 made that stale — it is
  usable out of the box in landscape — so the gate is gone and the button is in the nav at every
  width. Hiding the only entry point did not protect anyone; it made a shipped feature look
  absent. Portrait is still cramped, which is a polish gap, not a reason to hide the door.

### Fixed

- **Desktop Loom's Edit tab had no Fixer or Enhance sub-tabs — mobile had both, fully built.**
  The real submit pipeline (`genFixState`/`genFix`) already existed at the App level; it was
  simply never passed as a prop to desktop's `<LoomV2>`. Fixed the wiring, ported the canvas
  box-drawing verbatim from `LoomMobile`'s own real port of `FixTab.jsx`, and rebuilt Filter
  compare as a genuine centered modal per the desktop design (not a reuse of mobile's
  full-page layout) using the same real shared `static/mg-art-filters.js` library mobile
  already uses. No new backend. Live-verified: real box-drawing enables the Fix button, real
  filter swatches apply a real live preview. 733/733 Loom tests green.
- **The Loom's left/right panels were a static, edge-to-edge split layout, not the design's
  floating glass panels.** `.lv-side` was a 3-column flex sidebar (`position: static`, zero
  radius, zero blur, zero shadow) sharing space with the board — a different, older UI
  paradigm than `The Loom.dc.html`'s actual spec (absolutely-positioned panels floating over a
  full-width board with a dimmed backdrop scrim, 16px radius, real blur+shadow, slide-in
  animation). Rebuilt to match: permanent 58px glass icon rail always in-flow, Cast/Generate
  now float as real `position: absolute` panels on open, backdrop scrim added, the design's own
  slide/fade keyframes added (none existed before). Verified live: correct computed style
  (radius/blur/shadow/position), settled geometry exact to the design's spec (`left:20px` /
  `right:20px`, wide-mode 572px cap), collapse→reopen cycle tested working. 733/733 Loom tests
  green.
- **Image Details (desktop) hid Steps/Sampler/CFG Scale/Clip Skip/Task ID/Media ID/Filename
  behind a "Full record ▾" toggle that neither classic nor the current design shows.** Both
  `moonglade_gallery.py`'s classic detail page and `Image Details.dc.html` render every
  metadata field flat and always visible — the toggle was a later implementer's own
  interpretation of a motion/composition decision ("Direction C") that never actually called
  for hiding fields. Restored to a single flat list, with per-row `⧉` copy icons for
  Seed/Task ID/Media ID/Filename (matching `Image Details.dc.html:95-97` and the pattern
  `ImageDetailsMobile.jsx` already used correctly) replacing the footer-only copy buttons
  that stood in for them.
- **Loom Mobile's Draft chip lost its active-state glow.** The design's `draftChipStyle`
  adds a soft gold `box-shadow` when draft mode is on; `.lm-chip.on` had the color/border/
  background but not the glow. Restored.
- **Contact Sheet's print output used dark-theme text colors on a white page.** The
  `@media print` block reset layout but never color, so printed text inherited the app's
  dark-theme tokens instead of the design's dedicated light/print palette
  (`#1b1733`/`#746c8a`/`#8a8398`/`#2a8f86`) — likely illegible on paper. Now overridden
  per class with the design's literal hex values.
- **Contests date/prize display didn't match the locked design on either platform.**
  `Frontend Gallery.dc.html` combines a real date range and computed days-left into one
  string for every card (`c.dates + ' · ' + c.left`); the official card showed range-only
  on both platforms, community cards disagreed with each other (desktop range-only, mobile
  days-left-only), and the ♦ diamond prefix on the CR pill was missing from every community
  card. `ContestsOverlay.jsx` and `ContestsMobile.jsx` now share a `dateWithLeft()` helper
  producing the design's exact combined string, and the ♦ prefix is consistent everywhere.
- **A Multi-Reference shot's Closing Frame was invisible to everything downstream.** The
  card showed its tag as "—", the cast numbered themselves one slot early, and the frame
  never reached the generator at all — the numbering only admitted a closing frame on
  First & Last, though Multi-Reference (and V2V, which the server treats identically) uses
  one too. Toggling the drawer's mode tabs *appeared* to fix it because the drawer only
  re-read the shot on unrelated changes — attaching a frame wasn't one of them, which was
  its own bug and is also fixed. Now: Opening Frame is `@image1`, a Closing Frame that has
  a picture is `@image2`, cast and references number from `@image3`, and the card, the
  panel, the composed prompt, the drawer's bank and the actual submit all say the same
  thing. The Cast & assets panel shows each member's live `→ @imageN` beside their
  project-wide `@tag`, with a visible reference budget (six images, frames claim theirs
  first) instead of silent trimming. Two traps found by review and closed on the way: an
  End Frame picked before the Start Frame used to land in the *Start* box — a paid render
  from the wrong frame — and now lands in End, with Go refusing (and the badge not
  pricing) an End-only First & Last, since the server would reinterpret that as a
  reference video; and the drawer's prompt and its image bank used to number through two
  different resolvers, so a locally-uploaded frame shifted every citation off by one.

- **A shot's prompt no longer names pictures that aren't attached to it.** A cast member added
  to a shot but not yet given an image was still cited by their project-wide tag — "Greg —
  reference @image4" when no @image4 is on that shot, and the reference drawer numbers purely
  by position, so it meant a different picture or none. They are now left out of the prompt,
  and the shot card carries a small badge naming who has no image, so the omission is visible
  while you build instead of discovered in the output.
- **Shots set to FLF mode now describe their opening and closing frames.** The frames were
  always attached and sent; the description lines were gated on a different field than the one
  that reserves the frame slots, so an FLF-mode shot handed PixAI both pictures with nothing
  saying what they were for.
- **Deleting a shot card asks first,** like every other destructive action in the Loom. It
  holds a prompt, its cast, its frames and any rendered result, and there is no undo.
- **The Loom stops pretending a failed save worked.** Its storage helpers each swallowed their
  own error and answered as though nothing had happened — a read that failed looked exactly
  like an empty one, which is what made storyboard deletion misbehave. They still never throw,
  but a real failure is now logged and surfaced once, and the delete path can tell the two
  apart.
- **A broken job-status check reports itself instead of looking slow.** The poller answers
  "still running" on any error so a PixAI blip keeps retrying rather than bricking the card
  with a false failure — but that also swallowed defects in our own code, which no retry can
  cure, for the full six-hour polling ceiling.
- **The Folio carousel stops when you close it.** Its 3.5-second auto-rotate kept running after
  the achievements modal was dismissed, rebuilding hidden DOM for the life of the page — and
  once more per time the modal had been opened.

- **Generations stopped working the day a membership lapsed.** Every submit was going out on
  PixAI's members-only fast lane, which is invisible while a membership is live — it simply
  runs fast and free — and the moment it lapses PixAI refuses *every* create path at once
  ("Only member can use turbo mode"). Moonglade now detects that specific refusal and
  automatically resubmits at standard speed, remembering for the rest of the session, so only
  the first generation of a session pays for the discovery. The premium (costs-extra) speed is
  never downgraded — that one is chosen deliberately.
- **Upscale refused pictures that plainly had a model.** The catalog stores a model *version*
  id (it comes from the task's own `modelId`), but the panel sent it in the field for model
  ids, so the server resolved it against nothing and answered "pick a model first". Separately,
  having no recorded model at all was treated as a hard stop — every locally imported file had
  a dead Go button, with the picker the only way out and no way at all if the picker failed to
  render. PixAI's own upscale dialog has no model control; this now falls back to the same
  model theirs submits, and the picker stays as an override.
- **Deleting a storyboard could blank a different one,** and storyboards inherited from the
  pre-per-account store could not be deleted at all — the delete unlinked only an account's own
  copy, so a board it had merely inherited came straight back on the next read. Deletes are now
  recorded per-account, and the shared layer is still never written to.
- **The similarity index could build completely empty.** Its folder exclusions matched every
  ancestor up to the drive root, so a library living under any folder named `gallery`,
  `_duplicates` or `_deleted` — e.g. `D:\Photos\Gallery\pixai_backup` — skipped every image
  with no error and nothing indexed.
- **Imported files could silently vanish.** Two different pictures sharing a filename meant the
  second was never stored while still being counted as imported. Imports are now content-
  addressed (`<name>_local_<hash>.<ext>`, matching the id-last convention backed-up files use),
  so a name collision is no longer an identity collision; existing imports migrate on the next
  run, carrying their rating, collections and title across.
- **`--sync-videos` wiped curation on every run,** rebuilding each video's row from a blank
  template instead of merging, which erased ratings, collections, titles, tags and published
  flags. Plain image-to-video generations were also catalogued with a blank prompt and duration,
  because only the multi-reference parameter block was ever read.
- **Read-only mode did not apply to a running server.** It was read once at startup, so turning
  the safety catch on while the gallery was up changed nothing for that process — against what
  the Trust & Safety page promises. Turning it on now takes effect immediately; turning it off
  still wants a restart, which is the direction worth being slow in.
- **Stop and Restart orphaned a running maintenance job.** The Panel already greys both buttons
  while a job runs, but the routes did not know that, so a stale tab could still post past them
  and `os._exit` left the job's subprocess running unsupervised — worst case a half-finished
  `dedup --delete`. Both now refuse with the same 409 the Panel already implies.
- **Two reflected-XSS holes and a set of open redirects** on the image detail page, the
  printable contact sheet, and the delete/collection redirect targets.
- **Deleting a picture could clear its catalog row while leaving the file behind** when the move
  to `_deleted/` failed (a locked file, or a library on another volume), making it invisible to
  both the gallery and the Trash panel — against the recoverability the Deleting page promises.
- Assorted: a right-click during select-mode silently toggled selection (and that selection is
  what "Delete from PixAI" acts on); the Fix dialog could quote a price for a different set of
  marked boxes; a video selected then scrolled out of view slipped into image-only sends; the
  Edit and Generate tabs shared one debounce timer; a failed shot in the Loom sat at "wip"
  forever and was skipped by every later batch; a stalled job never raised a toast; restoring an
  older quarantined video came back as a broken image; saving a new API key did nothing until
  restart; a disk error during download silently dropped the file; and `--collect-only` counted
  pages instead of tasks, overshooting `--max`.

- **The live mirror now catches up on anything it missed instead of losing it.** It watches a
  live push feed, which means it only ever sees what finishes *while it is connected* — and
  reconnecting never went back for the gap. So a dropped socket, a stale connection or an app
  restart permanently stranded whatever completed in the meantime, and the only recovery was
  running a maintenance job by hand. It now sweeps for finished work that never arrived, both at
  startup and on every reconnect, and collects it automatically. Bounded to one page of recent
  work, rate-limited so a flapping connection can't turn into a flood of requests, paced to stay
  polite to PixAI, and it only fetches things genuinely missing from your library.
- **The live mirror was invisible in the log.** Its entire state lived in memory, readable only
  through the Panel while the app was running — so after a generation failed to appear there was
  no way to tell whether the mirror had even been connected. It now records starting, connecting,
  each item it collects, disconnects, errors, and — as a warning — the case where its connection
  went silent while still looking healthy, which says outright that anything finishing during the
  silence was missed.
- **A finished item could be skipped by the mirror while still showing as done in Activity.** The
  two branches read the same event but disagreed on which statuses count as finished — one
  accepted a single spelling, the other five. Now they share one definition, with a test that
  keeps them in step.

- **Animating your own images could be refused as NSFW when the same job worked on PixAI's site.**
  The gallery's video path re-uploaded every source frame before submitting, and a fresh upload gets
  content-scanned — an image PixAI already hosts does not. So a frame you could animate fine on
  their site came back `403 NSFW_DETECTED` through the app, *before* a task existed, which is why
  nothing showed on your account and why it felt like moderation coming in waves. The content was
  never the problem: **the upload was manufacturing the rejection.** It existed because a
  2026-07-20 bug (`invalid_media_id` / `invalid_reference_image_media_id`) was fixed across every
  input path at once, but that second error name is the *reference-video* field — the requirement
  was real for reference video and never applied to image-to-video. Confirmed by surveying your own
  history: **every image-to-video task PixAI has run for you used a catalog id directly** — five of
  five, three different models, June 8th through July 22nd, including two on July 20th itself.
  Image-to-video now passes the id straight through, and if PixAI ever does refuse one the app
  uploads and retries automatically, so nothing breaks either way.
- **A failure's parameters were being cut off in the log by a long prompt.** The failure logging
  added the same day truncated the whole parameter block at 700 characters, so the first real
  failure it recorded lost `isPrivate`, `modelId` and `duration` — the fields that identify the
  problem — to a very long prompt. Prompts are now shortened separately so the structure always
  survives.

- **A failed generation told you the wrong thing, and left no trace to check it against.** A
  video submit that PixAI declined reported *"PixAI's content filter blocked this generation"* —
  in the gallery, worded as though you were in the Loom, and for a submit that never created a
  task on PixAI at all. Three separate faults stacked up. The message-mapper's moderation test
  matched bare words like `not allowed`, `violates` and `sensitive`, which are ordinary in
  *parameter* rejections — so a validation error was relabelled as moderation, pointing you at a
  prompt that was never the problem. It then **replaced** the raw error with that guess rather
  than adding to it. And no route logged the failure, so the true text existed nowhere
  afterwards. Now: the raw wording is always appended (*"… (PixAI said: …)"*), the moderation
  test needs a content-ish word beside those loose ones before it will claim moderation,
  unclassified errors come through verbatim, no message names an internal surface, and every
  spend path records the failure **with its parameter shape** — model, quality mode, duration —
  because for this class of bug the shape is the diagnosis.
- **The quality-setting explanation could never appear for video.** Video's quality field is
  `i2vPro.mode`; images use `inferenceProfile`. The message written to explain an unsupported
  quality setting only matched the image field, so video quality rejections fell through into the
  moderation test instead — the exact misdiagnosis path above.
- **15-second clips were offered on models that cannot render them.** `VIDEO_DURATIONS` has
  carried the note *"15 is v4.0-only"* since it was banked, but nothing enforced it, so a 15s
  request on (say) V3.0 Lite went to PixAI, which refuses the mutation — no task created, nothing
  on the account, an instant decline with no explanation. Non-v4.0 models now snap to 10.

- **A maintenance job left "running" was never resolved after a restart.** Panel, import and
  bulk-delete jobs are spawned by the server, and the Job Tracker's reaper only ever asked PixAI
  about *generation* jobs — reasonably, since local jobs "self-report" when they finish. But a
  killed process never reports anything, so the job displayed as running forever with no way to
  clear it. The silent-death detection added the day before did not cover this class at all,
  because it is built around asking about a task id these jobs do not have. Now swept once at
  startup, and the rule needs no timeout guesswork: when the server boots it has not yet created
  any job of its own, so a server-owned job still marked non-terminal necessarily belongs to a
  process that is gone. They are marked failed with *"Interrupted — the app stopped before this
  finished. Nothing was corrupted; run it again when you're ready."* CLI jobs are deliberately
  left alone — those belong to a separate process the server knows nothing about, and sweeping
  one would brand a genuinely-running command dead.

- **A generation could be submitted — and charged for — twice.** Every credit-spending
  submit went out through the shared request path on its default automatic retry, which
  re-POSTs on a network error or a 429/5xx. That is right for a *read*, and wrong here: a
  lost **response** looks exactly like a lost **request**, so a read timeout, a dropped
  connection, or a proxy's 502 arriving *after* PixAI had already created the task left the
  client thinking nothing happened — and the retry submitted a second generation and paid
  for it. Image generation, video, reference video, edits, the web Generate/Edit routes,
  The Loom, and media uploads were all on that path. The per-image delete had spotted the
  same hazard a day earlier and opted out by hand, which is precisely the shape of fix that
  the next call site forgets.

  Fixed structurally rather than one call site at a time: every credit-spending submit now
  runs on a single-attempt path that offers no way to ask for a retry at all, so the unsafe
  behavior cannot be requested — and a future spend path cannot inherit a retrying default by
  accident either. Reads are untouched: a flaky network still must not fail a lookup on the
  first blip. The remaining spend paths (hand/face Fix, reward claims) were already
  single-attempt and are now pinned as such rather than left to assumption.

- **A request that failed could read as an empty answer, in three different places.** The
  shape is identical each time: something asks PixAI a question, never gets one back, and the
  code that reports it says *there is nothing here* rather than *I could not find out*. They
  are listed apart because you meet them on three different screens.
  - **A whole backup could report your images as missing when the problem was your own
    machine.** Antivirus or a corporate proxy intercepting HTTPS breaks the handshake against
    PixAI's media host, and resolving an image is deliberately allowed to fail softly so a
    library walk doesn't stop dead at one deleted picture. The result was `no url for media
    <id>` printed for image after image — indistinguishable from PixAI having lost your entire
    history, for a fixable *local* trust problem. It now prints the same guidance the other
    network paths already do (`pip install truststore`, and whether truststore is active this
    run), says outright that every remaining image will fail the same way until it's fixed, and
    says it **once**: the media host is a single host, so it either works for all of them or
    none, and repeating the paragraph seventeen thousand times would bury the very thing it is
    trying to say. Every individual failure still goes to the log. It is written as one locked
    block, too, because the thing racing it for your terminal is the progress bar redrawing over
    itself, which would otherwise smear the one message you most need to read whole across
    several frames. (Once per *process* — on the long-running gallery server that means the
    first time and not again; the log has them all regardless.)
  - **The model picker's Bookmarks tab read as empty when the request had been refused.** The
    bookmarks fetch judged success by the shape of the reply alone: no status check, and only
    one kind of error response counted as a failure. An auth or gateway refusal that comes back
    in a different shape (a bare `401` from the edge) had neither, so it fell straight through
    to "no rows" and the picker drew **No results — try
    another search** over a request that never ran. A 401/403, a bad status, and a body carrying
    no `data` key are all failures now, and the tab shows the reason instead of a shrug.
  - **`--claims` said "No claimable rewards found" when it had failed to look.** The claims read
    fails soft on purpose — the gallery's account panels call it on every render and must not
    break over a hiccup — but the command printed one sentence for both an empty account and a
    request that never landed, so a transient server error left a ready daily-credit reward
    sitting unclaimed while telling you, in so many words, that there was nothing there. The
    empty result now carries *why* it is empty; `--claims` reports the failure, says plainly
    that this is a failed request and not an empty account, and tells you to re-run. Nothing
    about the soft-failing panels changes.

- **`--faststart-videos` could report a clean sweep while leaving videos broken.** A clip ffmpeg
  refused to remux was counted in neither of the two numbers the summary printed, so *fixed +
  already-OK* quietly came to less than the total — and the person who ran the command precisely
  because a video wouldn't play on their phone had no way to learn which file was still bad, or
  that any still was. Every video now lands in exactly one of **rewritten / already OK /
  failed**, each failure is named as it happens and listed again at the end, and ffmpeg's own
  reason for refusing — which it writes to a stream that used to be thrown away — goes to the
  log. "Failed" means ffmpeg was asked and could not, and nothing else: the wiki blesses running
  this sweep while the gallery or a live watch is collecting, so a clip the live mirror repaired
  (or a Trash purge removed) between the check and the remux counts as done. The first attempt at
  this accounting could print *FAILED … still not iOS-playable* about a file that had just been
  fixed.

- **The same model could be blurred in Search and unblurred in Market or Bookmarks.** The picker
  draws all three tabs into one grid from two different sources, and they disagreed about what
  NSFW means: the keyword search read PixAI's own `shouldBlur` — the only answer computed against
  *your* content settings — while Market and Bookmarks read the raw content flag, which knows
  nothing about the viewer. So a keyword search and a Market browse of one grid gave different
  answers about identical content. One rule answers for both now: the viewer-scoped flag wherever
  the reply carries it, the raw flag otherwise, and ambiguity resolves *toward* blurring rather
  than away from it. That direction is chosen, not overlooked — unwanted blur clears with one
  click, an NSFW cover on the screen of someone who never opted in does not. Market and Bookmarks
  now actually **ask** for the viewer-scoped field, which is the half that makes preferring it
  mean anything; if PixAI's schema turns out not to carry it, the same search is re-run without
  it — but only after **two consecutive** refusals, because PixAI answers a transient server
  error in exactly the shape of a rejected field, and giving up on one blip would silently
  reopen the disagreement for the life of a long-running gallery process.

- **A picture's model name could get stuck wrong forever, with no re-run able to repair it.**
  Two ways in, both ending at the same place: a permanent-looking label that `--fix-model-names` then
  reads as *already resolved* and never queues again.
  - **An edit made with a model this app doesn't know locally was filed as "Edit".** The label
    came from a small built-in table of edit models, so an edit made with anything outside it —
    a newer model id passed through by hand, or a chat task recovered by `--task-id` that was
    made on PixAI's own site — landed the literal word "Edit" in the catalog. That is worse than
    blank, because blank gets picked up again and "Edit" doesn't: the row showed the generic
    label forever, having also lost *which* edit model made it. An unknown edit model now goes
    through the same name lookup every ordinary generation uses, and whatever comes back is
    recoverable. "Edit" survives only for a task carrying no model id at all, where there is
    nothing to resolve and nothing to queue.
  - **One network blip could brand a perfectly good model as removed.** The name lookup returned
    the model's own id when it couldn't resolve a name, which conflated *PixAI answered, and this
    model is gone* with *the request never got an answer* — and `--fix-model-names --relabel-removed`
    acts on the first by permanently writing "Unknown or removed model" over the row. So a single
    timeout mid-run mislabelled every row of a still-perfectly-valid model. Worse, PixAI answers
    a refused query with a healthy-looking HTTP 200 carrying an errors array, so a rotated hash
    or an auth failure refuses *every* id in the run — one `--relabel-removed` could have stamped
    that label over the model provenance of your whole catalog at once. A lookup that failed is
    now told apart from one that answered "no such model": failures are left untouched, named on
    screen as they happen, counted separately in the summary (*N id(s) not checked — lookup
    failed, re-run to finish them*), and picked up again next run, because nothing was written
    over them.

- **Recovering a video task with `--generate --task-id` filed the clip as an image.** Hand an
  image-to-video or reference-video id to the image command — a mispaste, or a script looping
  over a mixed list of ids — and the mp4 was downloaded into `images/` and catalogued with its
  video flag blank, so the gallery served it as a picture: an `<img>` pointed at an mp4, which
  is a broken tile, with no poster thumbnail and no faststart remux. Video outputs now go to the
  code that handles video, whichever command recovered them, so the file, its video flag, its
  poster and its remux all land properly, and the run says what it is doing. Honest about what
  it can't fully recover: the image command submits an image-shaped parameter block, so a pure
  image-to-video task comes back with its prompt, duration and model blank until a
  `--backfill-full-meta` pass fills them in (a reference-video task keeps its prompt and
  duration). Two smaller repairs ride along: a video collection that fails now leaves the images
  already downloaded and catalogued alone, prints what happened and names the free command that
  fetches the clip, instead of exiting through the top-level error handler with the summary
  never printed; and recovering a *video-only* task finally counts as a recovery, so the
  achievement that exists to reward exactly that rescue moves.

- **The trash was being counted as part of your library.** An image you delete in the gallery
  moves to a quarantine folder and waits there for a purge, but the disk scan behind
  `--catalog-stats` and `--count` walked straight into it — so the number you read *before
  deciding what to clean up* already included what you'd deleted. Soft-deleted files are out of
  the library totals now, and reported on their own line with their size and where to reclaim
  them, rather than dropped without a word: dropping them would have traded one wrong number for
  another, with "files on disk" no longer matching the folder and nothing on screen explaining
  the gap.

- **`--delay` now paces the parallel download stage too — when you actually type it.** The flag
  is documented as a politeness throttle across the tool, but the multi-worker download branch
  paced only the page listing and the per-task metadata fetch, firing every image resolve and
  download back to back — so asking for pacing got you none on the one stage that makes the most
  requests. **The default is unchanged and still runs at full speed:** leave `--delay` alone and
  a `--workers 8` backup downloads exactly as fast as it always has, as do the Control Panel's
  jobs, which spawn the command with a worker count and no delay. Type it and the whole pool is
  throttled to one image per interval *across every worker*, not per worker — so `--workers`
  still buys latency hiding rather than a bigger burst, and the pace holds across page
  boundaries. That will slow a big backfill down a lot, which is the point of typing it: at the
  shipped 0.4s it is a hard ceiling of two and a half images a second no matter how many workers
  you give it. The first repair of this paced the pool off the flag's *default* and so would
  have re-throttled every install that had never asked for anything; a throttle nobody requested
  isn't politeness, so a typed `--delay` (including a typed `--delay 0.4`) and an untouched one
  are now told apart.

- **A rating that failed to save could set the picture to unrated.** The star widget advanced
  its own idea of the current rating the moment you clicked and never put it back, and the chain
  that saved it had no error handler at all — so a write that never came back (a dropped
  connection, or a server error whose HTML body can't be read as a result) simply fell off the
  end: the stars stayed unfilled while the widget had already recorded 4. Your obvious next
  move, clicking the same star again to retry, then read as *it's already 4, so this means clear
  it* and submitted a zero. **Clicking the fourth star twice through one failed write unrated
  the image.** The widget now keeps the gesture optimistic — so click-again-to-unrate keeps
  working while a write is in the air — and the paint confirmed, so only what the server actually
  stored is ever drawn; a failure rolls the gesture back to the stored value and repaints from
  it, and a slow response that a newer click has already superseded is ignored instead of
  overwriting it. And it tells you, which it never did: on the gallery through the usual notice
  toast, and on a picture's own page — which carries the largest star widget on the site and
  doesn't load the toast script — by flashing the stars red with the reason in their tooltip.

- **The Generate drawer's numbers were only bounded in the browser.** Width, height, steps and
  CFG went from the drawer into a real, paid submit with no ceiling on the server at all — and
  generating is deliberately open to any signed-in device, so the drawer's own min/max
  attributes were the only bound a well-behaved client honours and a hand-rolled request honours
  none: `{"width": 999999999, "steps": 999999}` reached PixAI and was priced at whatever that
  produces. They are bounded server-side now, at the same limits the drawer's own controls carry
  (64–4096 px, 1–150 steps, CFG 1–30, 1–4 images). And because clamping on a paid path is a
  **substitution** — you are charged for a generation other than the one you configured — a
  clamp that fires is reported rather than applied in silence: the response carries what was
  changed, and the drawer raises it as a receipt naming the field, what you asked for and what
  was used. That is not only a defence against a rogue client: the drawer adopts a model's
  published restrictions verbatim, so it can legitimately offer a number this clamp then
  rewrites. The price badge quotes the clamped request either way, since it builds its
  parameters through the same code.

- **A failed hand/face Fix left no record anywhere.** Every other spend path in the web app has
  recorded its failures — with the shape of the request, because for this class of bug the shape
  is the diagnosis — since the undiagnosable video decline of 2026-07-26. Fix was the last
  holdout: it handed the raw error to the browser, the browser replaced it with a friendlier
  guess, and the true text existed nowhere afterwards. That is money gone with nothing written
  down, on the one drawer action that always spends (no free card is ever applied to a fixer
  task). It now writes the failure to the log along with exactly what it asked for, boxes
  included.

- **A video missing from disk showed a dead black player and said nothing.** The image half of a
  picture's detail page has always asked whether the file is really there and degraded to a
  readable line; the video half drew a player unconditionally — so a clip that had gone missing,
  a state the Health dashboard explicitly counts, rendered as a black box with no explanation. It
  now says the file isn't on disk. The route that serves the bytes was also answering a narrower
  question than the page asked: it served the filename stored in the catalog and gave up when
  that was blank or stale — after `--organize` moved the clip, say, or a re-download landed it
  under a different name — while the page had a media-id fallback it didn't. When the two
  disagreed you got the dead player again, sitting on top of its own fix. One resolver answers
  for both now, so a clip whose stored filename has drifted plays instead of 404ing, and `.m4v`
  — which importing local files copies in and catalogues as video — is no longer reported missing
  on sight.

- **A filtered CSV export could silently ship fewer rows than matched.** It counted the matching
  rows and then asked a second, later query for exactly that many, with nothing holding the two
  together — so a write landing in the gap left the second query sized to the *old* count. Not
  an exotic race: **Sync now** inserts rows for minutes at a time while you keep browsing, and
  an export taken during one came out short with nothing in the downloaded file admitting it. It
  is a single query now, which has nothing to disagree with.

- **A video ticked on another page could ride into the Loom's cast.** The selection deliberately
  survives paging — that is the whole reason it lives in browser storage — but the filter that
  keeps videos out of the cast asked the *page* what kind each id was, and a video ticked on page
  2 has no card on page 1. The lookup came back empty, the guard was skipped, and the video
  sailed straight through a filter whose own comment said it couldn't. Which of your selected ids
  are videos is now recorded at the moment they're ticked — the one moment the page can answer
  the question at all — so **Send to The Loom (cast)** is correct off-page. The record is kept in
  step with the selection and cleared with it, and a fresh browser session still starts clean.

- **References could vanish from the drawer with nothing said — in two places, for opposite
  reasons.** It feels the same both times: you pick references, change one setting, and the strip
  empties.
  - **In the Edit tab they really were being left out of a paid submit.** Each edit model accepts
    a different number of images, and switching to a smaller one trimmed the extras off the strip
    in silence: pick six under a model that takes ten, tap one that takes four, and three
    disappear with no message anywhere — after which the edit is submitted, and paid for, in the
    belief all six were attached. It now says what happened: how many were kept, the model's real
    limit, that the picture being edited counts against that limit, and how many of yours were
    left out. (The bulk Send-to-Video path has announced its identical truncation since the day
    it was written; this is the same class of loss, treated the same way.)
  - **In the video drawer nothing was lost at all — the drawer just stopped showing it.**
    Multi-Reference keeps its images, video reference and audio reference in banks of their own,
    so leaving that mode repaints the Start Frame from an array nothing wrote to while you were
    in there, and four picked image references plus a video and an audio ref blink out at once.
    Worst on the path that switches *without being asked*: changing the Model dropdown to one
    that doesn't offer Multi-Reference forces the mode over, so merely changing model emptied the
    slots with no confirmation and no message. Every pick was still in its bank the whole time —
    what you lost was knowing that. The drawer now names what is still held, says nothing was
    deleted, and says that going back to Multi-Reference (on a model that offers it) brings it
    all back. Deliberately a notice and not a copy: promoting one of those references into the
    Start Frame would re-price the drawer and arm Go, one click from spending, off a switch you
    never asked for — and there is no honest way to guess which of six references you meant as
    the first frame. An empty slot you fill in one click is the right amount of opinion for this
    drawer to have. The notice is raised only for a switch a human caused, so the host re-syncing
    the drawer onto a different shot never narrates it as a choice you made.

- **Moving the Loom to another shot could leave the previous shot's End Frame in the drawer.**
  The drawer is re-filled from scratch when you switch shots, but the End Frame slot was exempt —
  deliberately, because the gallery's partial **Send to Video** writes only the start frame, and
  wiping a hand-picked End Frame *there* would be its own data loss. On the full re-sync path
  that left the last shot's closing frame sitting in place: prefill a First-and-Last shot, then
  move to one whose closing frame you haven't picked yet, and the drawer held one frame from each
  shot — priced by the cost badge, and one click from being generated that way. An explicit image
  list now clears the slot it doesn't fill.

- **Deleting a saved prompt snippet was instant, unconfirmed and unrecoverable.** The ✕ sits four
  pixels from the insert button in a popover a few hundred pixels wide, and it fired on
  mouse-*down* — committing before the button was even released, so there was no
  press-then-slide-away-to-cancel, and by the time you noticed, the shortened list had already
  been saved. One fat finger and a saved prompt was gone for good. Two cheap changes instead of a
  confirmation box: it fires on click, which restores the cancel gesture every destructive
  control in every app has, and the removed text is kept so the menu can hand it straight back —
  an **Undo** strip pinned at the top of the popover, nowhere near the ✕ that produced it, with a
  toast saying where it is. Deliberately not a confirm dialog: this menu exists to be used
  quickly, and a modal on every delete is friction paid by the deletes you meant, to protect the
  rare one you didn't. An undo taxes only the mistake.

- **A job's "Time Spent" kept climbing after the job had finished.** Whether that live clock
  should be running is a fact about the *job*, but it was decided once, when you opened the
  popover, and unwound only when the job disappeared from the list entirely — never when it
  merely completed. So a job that finished with its popover open rendered the correct final
  duration and then, one second later, had it overwritten by a clock that went on counting
  forever. The popover exists so you can diagnose a slow generation without server access; an
  elapsed time that grows past completion is worse than none. It is re-decided on every repaint
  now, from the job's status right then — which also means a job the orphan sweep marks stale,
  and which a later sweep can bring back to life, simply starts counting again when it does.

- **The Loom's cut export could come out permanently out of sync — and on a machine without
  ffprobe it now comes out silent, and says so.** Shots with no audio of their own get matching
  silence synthesised so the sound can't drift across a shot boundary, and the length of that
  silence has to be *right*: the audio is laid end to end, so silence shorter than its own shot
  doesn't merely mute that shot's tail, it starts every later shot's audio early and keeps it
  early for the rest of the file. When a shot's length couldn't be measured, that length quietly
  became a tenth of a second — manufacturing the exact desync the mechanism exists to prevent, in
  an export that reports *done* and looks finished until you watch past the first shot. Lengths
  are now resolved before a single frame is assembled, and a guess is never one of the answers.
  What happens instead depends on what is at stake:
  - **If no shot has real audio, the cut is exported with no audio track at all**, and an amber
    warning in the export dialog says so. Every segment's audio was going to be synthesised
    silence anyway, so the file sounds exactly the same and nothing can drift. This is the normal
    path on a machine that has ffmpeg but not **ffprobe**, where nothing is measurable and every
    clip reads as silent — so the warning names ffprobe, says it ships with the full ffmpeg
    build, and says that installing it restores measured lengths and audio. The export is
    deliberately *not* refused over a missing ffprobe: that machine used to get a file, and the
    wiki never asked for that dependency, so taking the deliverable away is the wrong trade.
  - **One case is still refused**: some shot has real audio *and* another shot's length can't be
    measured. A guessed length there would push your actual recorded audio permanently out of
    sync, and dropping the track would throw it away — both worse than not producing a file. The
    message names the shot and gives the two ways out: set that shot's out point, or fix the
    file. (Real audio being detected at all proves ffprobe is working, which makes that one file
    the suspect.)

- **The full-bundle export said "2 referenced file(s) couldn't be found" and left you to work out
  which.** A bundle whose media is partly missing is still a successful export, so that report is
  all you get — and it was a bare count, with no way to close the gap short of unzipping the
  bundle and hand-diffing its contents against every reference in the project. Two things name
  them now. The response carries the ids, so the Loom opens a proper dialog listing each one
  against the **shot code you see on the board** (A·01, plus the shot's title if it has one) or
  the cast entry it belongs to — a dialog rather than a browser alert, because this is a list you
  read while looking at the board, and dismiss-only, because the fix is off-screen. And the zip's
  own `project.json` now carries the same list with the same labels, permanently: it survives the
  download and travels to whoever you hand the bundle to. The count stays the authoritative
  number — the id list in the response is length-capped on purpose, since a header that grows
  with your project is how a bundle downloads fine on the machine that built it and is rejected
  by a proxy on the next one — so when the list overflows, the dialog says how many more there
  are and where to read the whole thing.

- **A shot's prompt could point the model at the wrong picture.** The Loom numbers the images it
  attaches to a shot — `@image1`, `@image2` — and the prompt cites those numbers, which only
  works if the numbers describe the pictures actually being sent. Three things could put them out
  of step:
  - A newly picked reference was stored with a number one past the highest anything in the shot
    happened to hold — a number that existed only to win a sort. A First-and-Last shot with two
    untagged frames and one cast member (three images) stamped its next reference **@image10**,
    on a bank PixAI caps at six. A picked reference now takes the number of the slot it really
    lands in, bumped up only far enough that two things on one card can never display the same
    number.
  - Shot references sorted ahead of cast members whenever their own tag held a lower number,
    while every screen that shows the two lists shows cast first. They rank behind cast now and
    keep their own order — which is the order the prompt prints them in, so the citations read 1,
    2, 3 down the page instead of jumping.
  - A reference with no live position fell back to whatever number was stored on it, and that
    number lives in the *same* namespace as every other citation in the same prompt — so it named
    a real picture in that shot, just not the one it meant. An out-of-range number is noise a
    model drops; an in-range one is an instruction it follows. Those now say what they actually
    are: past the six-image limit, or attached but not numbered in this shot. (That second case
    briefly read "not attached", which was simply false — a picture you uploaded yourself is
    uploaded again by the server before submitting, so it does travel.)

- **A crash in a background thread left no trace at all.** The app has recorded uncaught crashes
  to `moonglade.log` since the log existed, but Python has *two* hooks for that and only one was
  installed — the one that fires for the main thread. Anything raised in a background thread, the
  live-mirror watcher included, went to the other one, which prints a traceback to a terminal
  that in this app is usually closed or was never there, and returns. Nothing reached the log, so
  a background job that died looked exactly like one that quietly stopped. Both hooks are
  installed now and the thread is named in the entry, while an orderly exit inside a worker is
  still not filed as a crash. One gap is named rather than papered over: work handed to a worker
  pool parks its exception on the task instead of raising, so neither hook ever sees it — that
  one has to be logged where the results are collected, and no hook can do it.

- **Two of the assistant-facing tools could report something that wasn't true.**
  - **Rating an id that isn't in the catalog reported success.** The write is a plain update
    matching zero rows, and the tool answered `ok` regardless — so an assistant working through a
    review queue marked the picture done off a mistyped or stale id, and it stayed unrated
    forever. An unknown id is refused now, with nothing written.
  - **The similarity lookup could make your library look smaller than it is.** It answers from an
    index built ahead of time, and an image deleted or purged afterwards stays in that index
    until it's rebuilt. Those stale neighbours were dropped from the answer without a word, so
    asking for 24 similar images and getting 15 read as *there are only 15 similar images* —
    which is a bad conclusion to hand anything curating a library. The answer now carries how
    many were asked for, how many of the neighbours were stale entries whose catalog row is gone,
    which ids those were, and a note saying plainly that this is index drift rather than a
    shortage, and that rebuilding the index clears it (`--rebuild-similar`, or the Control
    Panel's Rebuild job). The lookup deliberately doesn't clear them itself: it's interactive and
    expected to answer fast, a rebuild is minutes of GPU time, and that is your call to make
    rather than a side effect of a search.

- **Documentation correction: the wiki said any signed-in device could add an account. Only the
  machine running the gallery can.** No code changed here — creating an account has been
  restricted to the server's own machine since 2026-07-22, and is enforced twice over: the **Add
  user** form isn't drawn at all for a browser that reached the Panel across the network, and a
  request made by hand is refused. The wiki simply never caught up and told you the opposite,
  which is the worst kind of documentation error — it describes a permission you don't have and
  sends you looking for a bug when it doesn't work. Setup and Trust & Safety now describe the
  real boundary, and it's worth stating precisely because it looks like an admin tier and isn't
  one: **no account holds a power another one lacks.** The gate asks where you are sitting, not
  who you are — your own account is refused from the LAN exactly as a guest's would be, and any
  account can do all of it sitting at the server machine.

### Fixed

- **Health: real stat order/gold target, heading text, mobile's two missing sections.** Stat
  tiles now match the design's real order and gold-highlight target (was showing gold on the
  wrong two tiles). Heading corrected to "Top tags & contests". Mobile gained the Prompt word
  cloud and Folder breakdown sections — real, already-working data desktop already shows,
  reversing a prior scope-trim call that wasn't owner-approved. Live-verified against the real
  library. 1539/1539 pytest.

- **My Art: real mobile row structure, desktop rank tiers, stat order, icon metric line.**
  Mobile was reusing desktop's bordered card component squeezed into one column instead of
  the design's flat dashed-divider row — new classes so this can't drift back. Desktop gained
  rank-tier coloring (gold #1, mauve top-3), correct stat order with VIEWS accented, and the
  design's icon-format metric line. Live-verified against the real account. 1539/1539 pytest.

- **Desktop Gallery shell: a real nav-bar overflow bug and the page
  caption.** The nav bar could literally overlap the credits/activity cluster at real desktop
  window widths (~500-580px, not a phone-only issue) — fixed with real flex-wrap, not a patch
  at one width. "Page X of Y · N
  per page · N items" restored under the pager, sourced from real pagination state.
  Live-verified across multiple widths and against the real library. 1539/1539 pytest.

- **Desktop Image Details: SIMILAR section, footer copy buttons, header nav.** SIMILAR reuses
  the exact real `SimilarModal.jsx` component the Lightbox already uses (not a rebuild); Copy
  Seed/Task ID/Filename joined the existing footer copy buttons; the header gained a real
  Lightbox link and "N of M" index label sourced from the actual loaded/filtered grid.
  Investigated the "hidden metadata fields" report too — found it's a deliberate, locked prior
  design decision ("Direction C"), not a gap, and left it untouched rather than overwriting a
  real decision to match an older mockup. Live-verified against the real library. 1539/1539
  pytest.

- **Loom Mobile Fixer sub-screen — properly disclosed.** This was built and verified before
  the design-fidelity audit started, then rode along uncommitted into two later commits
  without being called out on its own (a real process miss). Re-verified now: real
  Face/Hand box-drawing (ported from `FixTab.jsx`'s proven math), real price/confirm/submit
  through `/api/fix`, no real Fix ever submitted during verification. 733/733 loom tests.

- **The desktop Loom's hero banner** — a 160px radial-gradient strip with a real hide/show
  toggle, entirely absent before this. Live-verified both directions. 733/733 loom tests,
  1539/1539 pytest.

- **The desktop Loom's reel gets its real visual identity back** — the owner's original
  complaint that started this whole design-fidelity pass. Design specifies a 6-color rotating
  per-shot tint, a repeating-stripe texture, visible code/duration text on each segment, and a
  separate status bar under the tint; shipped code had none of the first three (4 flat status
  colors, no text, no texture — same-status shots were visually identical). All four restored;
  the resize handle and live scrub/trim preview, which already exceeded the design, are
  untouched. 733/733 loom tests, 1539/1539 pytest.

- **Control Panel: a real library-folder picker, desktop.** The design's own approach
  (`<input type="file" webkitdirectory>`) can't work for anyone — browsers never expose an
  absolute host path through a file input. Built a real text-path input against the
  already-complete `/api/library-path` route instead, including its "doesn't exist yet, create
  it?" confirm step. Read side live-verified against the real config; the write path wasn't
  exercised live (real consequence on next restart). 1539/1539 pytest.

- **Control Panel: sidebar footer shows the real build stamp.** The real version/git-SHA
  string was already fetched, just misplaced (occupying the header's credits slot before that
  fix). Moved to the design's own footer position; the local library path stays alongside it.
  1539/1539 pytest.

- **Control Panel: the restart power-modal shows real progress instead of nothing.** An
  indeterminate bar (matching the job console's own pattern) replaces the design's fake staged
  percentage, which the app had already, correctly, dropped in favor of real ping-polling with
  no stage index to compute a number from. One related design-fidelity item was investigated
  and closed as not fixable rather than built: a shutdown "Power back on" button (the server
  process is genuinely, fully dead after a real Stop — nothing could ever answer that request).
  See `docs/DECISIONS.md` for the full reasoning.

- **Control Panel: the running-job view now shows what else is really blocked.** A dimmed
  row of other-action chips (real labels + a real "+N more · one job at a time" count, sourced
  from the same action list the console already reads) replaces what rendered as nothing.
  Live-verified against a real running job. 1539/1539 pytest.

- **Control Panel: Organize's "N would move" result readout is real.** Design puts a real
  dry-run count between Preview and Apply; nothing rendered there before. Parsed from
  `cmd_organize()`'s own real stdout line, shared through the hook for both platforms.
  Live-verified: ran the real preview, chip showed the actual "2308 would move" for the real
  library. 1539/1539 pytest.

- **Control Panel: Dedup's 5-stage sequence is now really gated, not just visually implied.**
  Design locks each stage (Audit → Preview → Quarantine 🔒 → Verify → Delete 🔒) until the
  previous one has run; every stage was clickable in any order. Fixed in the shared hook, so
  both desktop and mobile got it in one pass. Only advances on a clean completion, never a
  partial/errored/cancelled run. Live-verified against the real library: ran real Audit,
  confirmed Preview unlocked while the destructive stages stayed locked. 1539/1539 pytest.

- **Control Panel (desktop): real credit balance and a real Live Mirror, both previously
  missing.** The overlay was never given the `account` data `App.jsx` already fetches, so its
  header fell back to a build-stamp string and its vitals list stayed 3 items instead of the
  design's 4. Live Mirror had working CSS and a working mobile implementation
  (`/api/watch/status`, already shipped) that was simply never ported to desktop's own,
  separate section. Both fixed; live-verified against real account/watch state. 1539/1539
  pytest. Second/third items off the design-fidelity punch list — see
  `docs/DECISIONS.md`.

- **Duplicate Review (desktop) rebuilt against its real, previously-unopened design.** The
  component's own header comment claimed no locked mockup existed for this overlay — it did
  (`Duplicate Review.dc.html`, complete, 244 lines) and was never read. Now matches it: the
  real header (← Library / divider / label / filter-by-filename search), a hero block
  (eyebrow/serif title/3 stat cards), a color-coded similarity badge (red/gold/purple/blue,
  driven by the real per-group `closeness_pct`), a "★ suggested keep" ribbon tracking the
  algorithm's own pick independent of whatever the owner has toggled, a corrected Resolve
  label ("keep 1, remove N"), and a session-local "Skip for now" (hides a card, no mutation).
  Live-verified against the real library (218 real duplicate groups). 1539/1539 pytest. First
  item off a full design-fidelity audit covering every shipped surface — see
  `docs/DECISIONS.md`'s "Design-fidelity audit... punch list" entry for the complete backlog.

- **A real, severe, pre-existing bug: opening Image Details (desktop and mobile) could
  enter an infinite refetch loop** — reported by the owner via two screen recordings
  ("even worse now," "seizure inducing"), reproduced live (~1,000 identical
  `GET /api/next/detail/<id>` requests fired in a few seconds), and root-caused to
  `App.jsx`'s (and `AppMobile.jsx`'s identical copy for `ImageDetailsMobile.jsx`)
  `advParams` object being built fresh every render and used by reference in
  `useImageDetails.js`'s fetch effect's dependency array — a new reference every render
  re-fired the effect every render, forever. This is what produced the reported stutter/
  stuck-loading/flashing: a real render briefly completing, then immediately reverting as
  the next re-render already had a new `advParams` object queued. Fixed by memoizing both
  call sites' `advParams` on the actual underlying values, not the object identity.
  Verified live post-fix: zero new requests over a 3-second settle window after the initial
  load, Details rendering and staying rendered. 1539/1539 pytest. Full reasoning, including
  why this affected every image on both platforms and not just the one in the report video,
  in `docs/DECISIONS.md`'s entry of the same date.

## [2.5.0] - 2026-07-25 — Upscale where PixAI puts it, five filters of our own, metadata that captures itself, and a settable library folder

### Fixed

- **The art-filters panel could reopen itself over a closed drawer, and could swallow its own
  confirmation.** Two bugs in the same pair of actions, both only reachable across the upload:
  **Save to library** and **Send to image gen** closed the panel by calling its *toggle*, and
  nothing disables the panel's own close paths while a multi-megabyte PNG uploads — the
  ✕, the scrim and the global Escape all stay live. Dismiss it mid-upload and the resolve
  handler put it back, floating over the gallery with no drawer behind it. Both also read the
  filter's name *after* the upload, and the tiles and **No filter** stay clickable, so the
  name could have changed or been cleared — and an unknown id answers `null` by design,
  which made `.name` throw inside a promise success handler where its own error handler
  cannot catch it. The upload landed, the panel closed, the source switched, and no toast or
  error ever appeared.

- **A destructive delete could be retried, despite promising not to be.**
  `delete_batch_media_gql` has documented SINGLE ATTEMPT since it was written, but it called
  a shared helper that defaults to three retries and re-POSTs on a network error or a
  429/5xx — and a read timeout can arrive *after* PixAI has already processed the delete.
  The promise was prose; it is now enforced, and asserted rather than assumed.

- **A failed bulk fetch reported a number and nothing else.** A 17,289-task metadata backfill
  came back "1,245 fetched, 16,044 failed" with not one reason attached, because worker
  exceptions were discarded outright — so a 93%-failure run was indistinguishable from a
  successful one apart from the digits, and the same total covers a rotated hash, an expired
  key, a rate limit and a deleted task. Failures are now tallied **by reason**, and a
  majority-failure run says plainly that nothing already fetched was lost and that re-running
  it unchanged will fail the same way.

- **`--delay` was ignored entirely once `--workers` was above 1.** The reasoning was that
  "concurrency itself paces" — it does not: eight threads firing as fast as they complete
  is a burst, not a paced request stream, and being polite to PixAI's servers is not
  something that should switch itself off because a flag was passed. The pool now honours
  `--delay` as a global floor between request starts, so raising `--workers` buys latency
  hiding up to that ceiling rather than a bigger burst.

- **The Activity card said "Generated" about a job that was still queued.** The stored label
  is the *completion* wording — the drawer passes it at submit time — so an in-flight card
  read in the past tense for the whole wait. In-progress rows now read **Generating /
  Editing / Rendering / Fixing**; a finished row keeps the stored wording, which is right by
  then and is what the completion toast beside it reads off. A label the tense table has
  never seen passes through untouched rather than being guessed at.

- **The Upscale flyout's model picker opened where you couldn't see it.** Reported from the
  lightbox: "asks me to choose a model but a picker does not open." It did open — below the
  fold. The flyout is 420px wide, which makes it 709px of content tall, and it is capped at
  `100vh - 72px` with its own scrollbar, so on any window shorter than about 780px the picker
  mounted outside the visible area and the click read as doing nothing. Measured at a 420px
  window: **9 pixels of a 254px control on screen**. It now scrolls the panel so the picker
  lands at the top, and focuses its search box. The Details page never showed this because
  that panel is wide, and therefore short enough not to scroll.

- **A generation captured as it happened lost most of its metadata.** The shared downloader
  (which the web app and the Job Tracker both go through) wrote the model id and little else,
  so a new image landed with an em-dash for **Steps, Sampler, CFG, negative prompt, natural
  prompt, clip skip and LoRAs** — not because PixAI never recorded them, but because they
  were never written down, and only a later `--backfill-full-meta` filled them in. That
  backfill is the manual step capturing-as-it-happens exists to remove. All of them are
  written now, asserted against `extract_full_meta`'s own output so a field added there later
  fails the test rather than silently going unwritten. An em-dash remains the honest answer
  where the task genuinely recorded nothing — an Edit or Fix has no such parameters at all.

- **A freshly generated image showed a raw model id instead of the model's name.**
  `extract_full_meta` only fills `model_name` for a chat task (Edit/Fix, resolved from the
  local table); for an ordinary generation it is blank and the caller has to look it up —
  which `--backfill-full-meta` did and the live capture never did. So every image captured as
  it was generated read `Model 1983308862240288769` on its detail page until a backfill
  happened past it. Now resolved at capture time, through the same process-wide cache, so it
  costs one call per distinct model for a whole run rather than one per image.

- **`--backfill-full-meta` counted two unrelated things as "failed".** A fetch that threw and
  a fetch that returned fine but carried no prompt (a deleted task, or a kind that records
  none) landed in one number, so a run reporting "157 failed" gave no way to tell which had
  happened — and the two have completely different answers. They are counted and reported
  apart now.

### Changed

- **LoRA weight is a slider, and its range follows the base model's architecture.** It was a
  number spinner clamped to 0–2. There is no single correct range — owner-verified against
  the live site:

  | Base architecture | LoRA weight |
  |---|---|
  | DiT (dit1, Tsubaki.2 / DiT.2, community DiT) | 0 to 1.2 |
  | SD1.5, SDXL | −2.0 to +2.0 |

  So the old spinner blocked the legal negatives SD allows, and a flat −2..+2 would offer
  DiT weights PixAI rejects. The slider's bounds now come from the selected base model's
  architecture, served from one table in core so the two surfaces (the Generate drawer and
  the Loom's Image tab) and the builder's own clamp cannot drift apart. Switching base model
  with LoRAs already attached re-clamps them, since a −0.8 left over from SDXL is a weight
  a DiT model refuses. An unknown or not-yet-picked base falls back to the **widest** range
  rather than the narrowest — an unrecognised architecture must not silently remove a
  capability the account has, and a refused weight costs nothing.

- **You can now delete a single image from PixAI, instead of its whole batch.** The
  gallery's existing **Delete from PixAI** is task-level: deleting any one image takes every
  image that task made. An image's own page now offers **Delete from PixAI** for just that
  picture, using PixAI's `deleteBatchMedia` — the siblings stay on your account.

  The two delete paths stay separated, because that split is a safety net: **Delete locally**
  moves the file to `_deleted/` and drops the catalog row, PixAI still has the image, and a
  later sync brings it back. The cloud one is irreversible, tells you how many images of the
  batch will survive, and asks you to type `DELETE`. Localhost-only, like every destructive
  cloud path — a logged-in LAN session may browse and spend, never destroy — and the button
  is not drawn at all for a locally imported file, which PixAI has no copy of.

  Order matters and is tested: the cloud delete happens first, and only a clean return purges
  the local copy. A failure leaves the image exactly where it was, on both sides, to try
  again.

- **You can set the library folder again, from the Control Panel.** This went missing when
  the desktop GUI was removed in v2.1.0 — the GUI's folder picker left with it and nothing
  replaced it, so a 47 GB library was addressable only by hand-editing an untracked launcher
  file. **Panel ▸ Library at a glance** now has the folder, and it takes effect on the next
  start (it offers the restart itself when you are running under the managed launcher).

  **Nothing is ever moved.** Changing this points Moonglade at a different folder; the one
  you leave behind is untouched, and there is deliberately no migrate option to get wrong.
  A folder that does not exist is not created silently — it asks first, because a typo
  would otherwise quietly make an empty library that looks like the real one vanished — and
  a path that turns out to be a file is refused before anything is written.

  Three pieces had to agree, and the middle one was the reason a setting could not have
  worked before: the server resolves its folder as **an explicit `--out`, then
  `LIBRARY_DIR` in config.json, then `pixai_backup`**; the **launcher no longer hardcodes
  `--out pixai_backup`**, which it always passed and which would have beaten any stored
  setting permanently; and `serve.txt` still appends, so an explicit `--out` there continues
  to pin that launcher regardless. Writing is localhost-only — it rewrites config.json, the
  file that also holds `AUTH_SECRET_KEY` and `AUTH_USERS` — and the field is not drawn at
  all for a LAN session rather than being drawn and refusing.

- **Upscale moved to where you actually look at a picture.** PixAI invokes Upscale on an
  image that already exists, not on one you are about to make — so the Generate drawer's
  three-way Off/Upscale/Hires segment is gone. What stays there is PixAI's **Enhance
  Details** booster (their Hires family), sitting with Face Fix and Quality Tag where it
  belongs. The old placement was wrong twice over: it is not where PixAI offers it, and a
  drawer has no source picture, so the ratio cap and the predicted output size were computed
  from the size the generation was *about to be* rather than from anything real.

  Both real upscale methods now live in a new **Upscale panel** on the image view — a full
  panel on the detail page, and a flyout off one icon in the lightbox, which stays open
  behind it because judging a ratio means seeing the picture. The panel offers **Upscale**
  (ESRGAN: the 5-option upscaler picker, cheaper, bigger ratios) and **Hires** (re-diffuses
  at the larger size: denoising strength and steps, roughly 3× the cost) with the control
  asymmetry PixAI's own dialog has, and the **ratio cap is derived from that picture's real
  dimensions** against a per-mode pixel ceiling served from core — so it says "max 2.7× for
  this picture", not a constant. It submits through the existing `/api/price` and
  `/api/generate` as an ordinary i2i generation; there is deliberately no `/api/upscale`,
  because a second submit path is a second place for the read-only guard, the free-card
  check and the job-tracker registration to be forgotten.

  An upscale needs a model, and the catalog does not always know which one made a picture —
  never, for anything imported from your own computer. The panel prefills it when the
  catalog knows, says which case it is when it does not, and offers the **same model picker
  the Generate drawer uses** rather than a second model-choosing UI. It never guesses:
  guessing a model on an upscale silently restyles the picture.

- **Full metadata is now captured by default on every pull, and the catalog can finally
  tell you how much of it is missing.** Prompt, seed, steps, sampler, CFG and model were
  the one thing you only got by asking for them (`--full-meta`), so a plain run or
  `--update` created rows that could not say which model made them — and nothing surfaced
  that until something needed one. It is the default now; `--no-full-meta` is the explicit
  opt-out for a faster pull, and `--full-meta` stays accepted so existing commands, scripts
  and the Control Panel's whitelisted jobs keep working unchanged. The cost is one extra
  call per unique **task**, not per image — a four-image batch shares one call, model
  names were already cached, and LoRAs ride along in the same response.

  `--catalog-stats` now reports **metadata coverage** — per field, with the number of
  unique tasks a sweep would have to fetch, since that is what it actually costs — and
  `/health` gains a **Model known %** tile beside its existing Full-meta %. Both were
  needed because the old numbers only ever described *files*: a stats screen could say
  "35,133 entries, all downloaded" about a catalog in which not one row knew its model.
  `loras` is deliberately left out of the report — a generation with no LoRAs stores that
  column blank too, so a blank one cannot be told apart from one never fetched.

- **`--backfill-full-meta` no longer skips rows that have a prompt but nothing else.** It
  used `prompt_full` as its only sentinel for "this row is complete", so a row holding a
  prompt and a seed while holding no model, steps, sampler or CFG was skipped by every
  backfill, forever — the sweep printed "Nothing to backfill" and the gap stayed exactly
  where it was. Measured on a real catalog before the fix: **788 of 800 rows had a prompt,
  5 had a model id**, and a backfill was a no-op. It now also refetches any row carrying
  none of the four detail-only fields, reports how many such rows it found, and settles —
  a filled row is not refetched on the next run.

### Added

- **Five art filters of our own, derived from the skins — and the filters panel is a
  comparison now.** The Enhance sub-tab shipped with PixAI's seven filters and one image: to
  judge a filter you toggled **No filter** on and off and held the difference in your head. It
  is three columns now — the untouched **original**, the **filtered preview** beside it, and
  the swatch rail — at roughly double the size, with each picture rendering ~430px against the
  old panel's single 373px rather than shrinking to make room for the pair. The rail is two
  headed sets: **Moonglade · Nightfallen · Moonlit Silver · Embercourt · Verdant Grove**
  first, then PixAI's **M1–M7**. Ours are derived from the app's five skin palettes — each
  filter built from its skin's own accent and lead colours, so a filtered image reads as this
  app rather than as a generic wash — and a test pins every stop colour to a real token of the
  skin it claims to come from, so retinting a skin and leaving its filter behind fails by name
  instead of drifting quietly. They deliberately use **only** the six blend modes that map
  exactly to CSS and canvas, so unlike four of PixAI's seven the saved PNG *is* the preview;
  and they carry no `image_parameters`, so what shipped is the recipe that was reviewed as
  swatches. PixAI's seven stay in their own array, untouched, because refreshing them is
  supposed to remain a paste of their public config endpoint. The action group is four: **No
  filter**, **Save to library**, the new **Send to image gen** — which uploads the filtered
  image free (the same S3 handshake as **↑ Import**) and loads it as the Edit source, so you
  can generate *from* a filtered version — and **Publish**, shown disabled with its reason
  until publishing is built. Pinned in a real browser: all three columns share one row, both
  pictures clear 200px, and the original stays genuinely unfiltered (computed `filter: none`,
  zero overlay layers) — sharing one `<img>` between the columns would have left two filtered
  pictures and nothing to compare, while every markup assertion still passed.
- **The gallery header says when you're browsing it from another device.** Several controls
  are deliberately restricted to the machine running the server — **↑ Import**, **Delete from
  PixAI**, **Set launcher icon**, the destructive Panel jobs — and since 2026-07-24 they are
  not even drawn for a remote session, which fixed a dead-end click and created a silent one
  in its place: the same owner, same account, same browser sees a different set of buttons
  depending only on whether the address bar says `localhost` or the machine's LAN IP, and a
  full day went by browsing via the LAN IP with the app simply looking broken. The head-nav
  now renders a quiet dashed **🌐 LAN session · local-only tools hidden** chip in that case,
  whose tooltip names every withheld control and says to open the gallery on the serving
  machine's own localhost address to get them back. It branches on `is_true_local`, the real
  `_is_local_request()` result that the Import button and `can_delete_cloud` already read —
  no second notion of trust, no gate touched, and every route still re-checks for itself. It
  takes the slot of an unreachable "read-only LAN view" note hung off `is_local` (hardcoded
  `True` at index()'s render call), which was also wrong on the facts: a signed-in LAN
  session is not read-only, it browses, generates, and drives the Loom and the Panel exactly
  like the owner at the keyboard. Pinned by a fail-first pair in
  `tests/test_route_tiers.py`, both halves proven to fail for their own reason.
- **"Delete from PixAI" now shows what it will take before you type `DELETE`.** Cloud
  deletion is **task-level** — selecting one image of a batch deletes the whole batch, from
  PixAI and from the backup — and the dialog said so in prose while never showing *which*
  siblings, so the one irreversible action in the app was also the only one whose real scope
  could not be seen before committing to it. A new read-only `POST /api/delete-preview`
  (LOCALHOST, catalog-only, no network) resolves the selection and `#cloud-del-modal`
  renders the answer: a headline count (*"7 files across 2 tasks … you picked 3; the other 4
  come with their batches"*), then every one of those files as a thumbnail grouped by task,
  the ones actually selected outlined, videos marked, and local imports listed separately as
  removals with no PixAI side. Selections spanning more tasks than the strip can show are
  truncated for **display only** — the counts always describe the whole selection
  (`DELETE_PREVIEW_TASK_CAP`) — and a preview that can't be loaded falls back to the
  prose-only confirm rather than a dead click. The typed `DELETE` gate and the localhost
  restriction are untouched: this makes a consequence visible, it does not replace a guard.
  The preview and `/delete-tasks-bulk` now share one selection-resolution helper, so the
  dialog cannot describe a different blast radius than the delete then acts on. Task
  membership is fetched in chunked `IN` passes, not one query per task: `catalog` has no
  index on `task_id`, so each `WHERE task_id=?` is a full table scan — measured on a
  36,000-row catalog, 24 of them cost 216ms and 800 cost 8.6s (the batched version: 38ms),
  all of it inside the request the dialog waits on. Guarded by a test that counts
  statements rather than milliseconds.

- **A running generation now says which phase it is in, in both Activity trays.** A plain
  generation used to go straight to one spinner and stay there until it finished, so the
  stretch where PixAI has *accepted* the task but assigned no worker to it — which can be the
  entire ~60 minutes before an undispatched task is reaped — looked identical to real
  rendering. The tray now separates the two: a job PixAI has not started reads **QUEUED**,
  with the same mascot icon but its animation stopped (motion is exactly what reads as "work
  is happening"), and flips to the ordinary spinner the moment a worker picks it up. This is
  the immediate version of a signal that already existed only after a 30-minute delay, where
  the orphan sweep escalates the same job to `stale`.
  Beside the queued label, **the queue wait PixAI itself predicted** — the number their own
  site shows next to Generate — read from `GET /v2/task/wait-time` (`priority` +
  `modelVersionId`; a submit's `modelId` is a model *version* id as far as that route is
  concerned) and recorded once, when the job is first seen queued. The detail popover spells
  it out as `Est. wait · 27s (PixAI, when queued)`, directly under the live **Time Spent** it
  is meant to be read against: an estimate of 27s beside 6m elapsed is the whole diagnosis.
  Deliberately **not** shipped: any percentage or progress bar for a PixAI generation, and any
  countdown. PixAI publishes no progress on a task at all — probed against a live control,
  none of `progress`/`percent`/`step`/`eta`/`queuePosition` exist — so the estimate is worded
  as a *wait*, is never recomputed as the wait grows, and disappears the instant the job
  starts rendering rather than becoming an implied render ETA nobody has data for.
  Both trays get this from one place: the phase is written to `out_dir/jobs.jsonl` by
  `/api/task-status`, which the gallery's poller, both of the Loom's, and the shared Generate
  drawer's all already call — so the signal is identical on `/` and `/loom` by construction,
  and it survives closing the tab that submitted. Written once per phase *change*, not once
  per poll: four pollers ask every 3s, and a per-poll write would add 1,200+ lines to the log
  for a single queued job and refresh its timestamp so often the orphan sweep could never see
  it age in. A generation a worker takes before its first poll costs no extra API calls at all.

- **PixAI's seven art filters, applied in your browser: free, offline, no generation.** They were
  never inference. Each filter is two or three linear-gradient overlays with a blend mode and an
  opacity, plus an optional brightness/contrast/saturation trim, and the recipes come from a
  **public, unauthenticated** config endpoint (`GET https://api.pixai.art/config/imageArtFilters`,
  200 with no key) that PixAI's own web client reads and composites client-side — which is why
  their Filters tab shows source and result side by side with no Generate button and no price on
  it. `static/mg-art-filters.js` bakes all seven in **as data** (re-fetched and compared
  field-by-field on 2026-07-25 — identical) so the feature works with the connection down, and
  applies them with no network access of its own: CSS `mix-blend-mode` overlay divs for the live
  preview (zero pixel work — the image stays the image), one canvas gradient fill per layer for
  the export, both pinned to the same gradient geometry so an exported PNG matches the preview it
  came from. Measured in a real browser: picking a filter, dragging strength, dragging angle and
  clearing make **0** requests between them.

  The surface is the Generate drawer's **Edit ▸ Enhance** sub-tab, which now opens a floating
  side-by-side panel instead of holding explanatory copy: **image large on the left** so a filter
  can actually be judged, swatches (each tile built from that filter's own gradients — the payload
  carries no swatch art) plus strength/angle/reset/save on the right. It is placed by the drawer's
  existing overlay idiom — `mg-model-picker`'s `_place()` rule, "prefer the side with room, then
  clamp to the viewport" — sized to the room that exists rather than a fixed width, because at
  1280×720 a 600px-wide Edit drawer leaves 647px beside it and demanding more would centre the
  panel on top of the drawer it is meant to sit next to. Where nothing can fit beside the drawer
  (the top/bottom docks, where it is a full-width bar) it centres over it, exactly as
  `#model-flyout` already documents for those docks. **Save to library** bakes the composite at
  full resolution and posts it to the existing `/api/import-local`, so it lands in `imported/`
  with a thumbnail and a `source='local'` catalog row like any other local file — nothing is
  uploaded to PixAI, and no credits are involved at any point.

  Six of the eight blend modes PixAI uses map exactly to CSS/canvas. `plus-lighter` is a rename
  only (canvas spells the same additive operator `lighter`). **`darker-color` and `lighter-color`
  are approximations and are labelled as such**, not presented as exact: Photoshop's *Darker/
  Lighter Color* compare whole colours and keep one of the two, while CSS `darken`/`lighten` take
  the per-channel min/max and can emit a third colour present in neither input, so those two
  layers can differ from PixAI's own render where a gradient crosses the image's hue. There is no
  CSS or canvas mode with the whole-colour behaviour. An unmapped mode (a ninth PixAI might add)
  returns `null` and gets its layer **dropped with a warning shown in the panel** rather than
  coerced to `normal`, which would paint a flat gradient and look like a working filter.

- **Two rendering-harness guards for that panel, both proved against their own pre-fix state.**
  The side-by-side layout is a fact no HTML-substring assertion can see, and it was wrong first:
  with `flex: 1 1 auto` on the left column its base size is the *image's* intrinsic width (900px
  for a normal generation, since `max-width:100%` cannot resolve against a container the image is
  itself sizing), so flex-wrap broke the line and stacked the controls under the image at every
  panel width — measured, a 604px image in a 647px panel. `flex: 1 1 0` renders the same image at
  373px beside the controls. The guard asserts the controls sit to the right of the image and
  share its top band, that the overlay stage is exactly the image's box (or the `inset:0` gradient
  layers paint over letterbox bars), that the browser really *accepted* the mapped blend modes
  instead of silently computing `normal`, and that `image_parameters` reach the `<img>` as signed
  offsets from 1 — then re-applies the pre-fix flex basis in-page and asserts the layout flips.
  A second guard pins viewport containment at 375×812, where the panel must fall through to its
  centred branch, including that the document gains no horizontal scroll.

- **A rendering-assertion harness: tests that the CSS *works*, not that it *exists*.**
  `tests/test_render_harness.py` drives a real chromium (playwright) against the real Flask
  app on a real ephemeral port — a live server, because a Flask test client never renders —
  logging in through the real `/login` form with a real scrypt-hashed account, and measures
  the resulting layout, stacking and computed style. This closes the bug class
  `docs/AUDIT_2026-07-21.md`'s **T5-CSS** row identified: a green suite that cannot see a
  layout defect, because nothing in it renders. Four guards, each a regression guard for a
  defect that reached the owner instead of CI, each stated with the value it was measured at:
  the model picker's grid fills its flyout panel (13.0px of panel chrome below it as shipped,
  442.4px before the fix — threshold 24px); `#model-flyout` is fully inside the viewport when
  open; Deep Focus's `.lv-df-veil` beats `#jobs-fab`/`#jobs-tray`, asserted as the effective
  stacking outcome via `elementFromPoint` where the two overlap rather than as a z-index
  number (which read 450 > 401 correctly the whole time the bug was live); and all five skins
  re-tint a real rendered component, applied pre-paint before `<body>` is parsed. Every guard
  runs a second phase that restores the pre-fix state in-page and asserts the same metric
  flips, so no threshold here is vacuous. Two measurement rules are deliberate and
  documented, because the earlier probe was burned by both: transitions/animations are frozen
  before any geometry read (an interpolated mid-transition value produced a false diff), and
  nothing sleeps — every phase waits on its real post-condition (a rendered `.mg-card`, an
  open `.lv-df-veil`, mg-notify's own localStorage write). Skips cleanly with no playwright
  and no browser binary, via `pytest.importorskip` plus a `render` marker registered in
  `pytest.ini`, so a bare machine and the current CI workflow (which installs no playwright)
  both stay green. Runtime ~13s for the whole module; the browser and server are
  session-scoped so the cost is paid once. The `<=480px` portrait case is committed as an
  `xfail(strict=False)` naming the in-flight fix for it, so it flips to XPASS on its own when
  that lands and starts failing again if it ever regresses.
- **The LoRA picker shows and enforces the account's real per-generation LoRA cap, on both
  the gallery and the Loom.** PixAI's own account API already returns it
  (`membership.privilege.lora`, falling back to `freeUserLora`) and this app already fetched
  it for the `--account` CLI dashboard, but it never reached either web picker, which had no
  cap at all. `/api/account` now exposes `lora_cap` (the Loom already polls this into its own
  `acct` state, no new fetch needed); both surfaces show a live "N / cap" count (red once
  over) and disable Generate with a clear "remove N to continue" message when exceeded.
  Deliberately a soft pre-submit guard rather than a hard refusal inside the picker itself —
  blocking the pick there would leave a card visually selected in `<mg-model-picker>`'s own
  state that never landed in the host's LoRA list, the same reason the old 6-LoRA cap was
  dropped during the O12 migration rather than reproduced. The comparison is a shared pure
  function (`overLoraCap`, `loom/src/loom-mutations.js`) so both surfaces stay in sync by
  construction rather than by two independently-maintained copies.
- **Per-LoRA version selection, on both the gallery and the Loom.** Mirrors the base model's
  own version switcher: resolving a LoRA now fetches `/api/model-version?...&all=1` instead
  of the plain single fetch, so the entry carries every published release, not just the
  silently-assumed latest. A version `<select>` appears on a chip only when that LoRA
  actually has more than one release, and switching applies the chosen version's own
  `version_id`/`lora_base_type`/`trigger_words` with no new network call. The fetch change
  lives in the shared `mg-model-picker.js`, so both surfaces got the real data for free; only
  the per-chip UI was written twice.
- **Capability gating on the Advanced panel, on both the gallery and the Loom.**
  `extra.compatibility` (which params a model actually honors — e.g. Tsubaki.2 ignores CFG
  scale and runs steps fixed at 16) and `extra.restrictions` (real min/max bounds) are now
  extracted and used, closing a gap probed live back on 2026-07-06 but never wired up: an
  editable Negative prompt/Steps/CFG control that silently did nothing was worse than none
  at all. A field the model doesn't honor is disabled (never hidden) with a plain tooltip;
  fails open on unknown data. Caught live during this pass, not by source reading: an
  earlier version of the gallery's gate only touched an input's min/max when the new
  model's restrictions had them, so switching from a restricted model to an unrestricted one
  left the bounds stuck at the previous model's numbers — fixed so the gate always resolves
  min/max to either the model's real bounds or the field's own default.
- **The picker's grid now supports continuous scroll, on both the gallery and the Loom.**
  `has_more` had been computed correctly server-side since picker-parity-round2; nothing
  client-side had ever read it or asked for a next page, and the GraphQL path (every LoRA
  search, and any base-model search using a category filter or "Newest" sort) had no way
  to even ask — the query requested `hasNextPage` but not `endCursor`, and took no `after`
  argument. Added forward Relay-cursor paging, the same spec this app already relies on
  elsewhere (`page_variables`'s cursor pagination for task history). `/api/model-search`
  now accepts one opaque `cursor=` a client just echoes back — the route decides what it
  means per-request (a real GraphQL cursor on the market path, a plain offset on REST) so
  the client never needs to know which path is serving it. The picker's grid now fetches
  and appends a next page near the bottom of the scroll, with its own staleness guard and a
  visible "loading more…" indicator; a transient error leaves pagination state untouched so
  the next scroll simply retries instead of wedging closed. Live-verified end to end with
  two mocked pages: the grid held both, in order, not replaced.
- **Model/LoRA search rows now carry the account's own `bookmarked` / `liked` state.**
  `GenerationModel` exposes both as viewer-scoped booleans on every connection that returns
  one — probed live against the owner's real account: `bookmarked: true` on 50/50 rows of his
  own bookmark connection, `false` on 3/3 plain market rows. They are genuinely free: two
  more leaf fields on a request `model_search_market_gql()` already makes, no extra round
  trip, no spend. The oRPC `/v2` REST search has no equivalent, so `model_search_rest()`
  defaults both to `False` — the mirror of the convention already running the other way
  ("REST-only rich fields absent here → empty so the card hides them"), so a consumer can
  read the key off a row from either path. On a REST row `False` therefore means "this path
  can't tell you", **not** "confirmed not bookmarked", exactly as `official: False` on a
  GraphQL row only means that connection doesn't carry curations. **Data plumbing only — no
  UI renders it yet;** the picker tab that consumes it is separate, later work.
- **The account payload now reports the account's PixAI roles.** `me.roles` rides along on the
  account query the header chip, `--account` and `/api/account` already run — one extra leaf
  field, no extra call, no spend — and nothing had ever read it. The owner's account carries
  `BETA_TO_INVITE`, the flag behind PixAI's early-access programs (directly relevant to the
  Tsubaki.3 / DiT.3 invite). `/api/account` exposes it as `roles`, normalized to a list of
  non-empty strings: only the field's *name* was probed, not its exact shape, so a bare single
  value is wrapped rather than dropped and an account with none gets `[]` rather than `null`.
  **Payload only — nothing reads it yet.**

### Added

- **LoRA search is filtered by base-model architecture server-side, by PixAI, before results
  ever come back.** This is the one that mattered: with a DiT.2 base selected, the LoRA
  picker's first page was 24-of-24 SD 1.5 rows — every one of them unusable — and the
  standing workaround was to go keyword-search "sdxl" on PixAI's own site instead. The
  `generationModels` connection has accepted a `loraBaseModelTypes` argument the whole time;
  this app never used it. Measured live: `[MMDIT26A_MODEL]` returns 23 of 24 rows compatible
  with a DiT.2 base. The already-resolved `base_type=` the picker was sending for the compat
  badge now drives the filter too — one caller-supplied value, three layers (server-side
  filter → per-page soft sort → per-row badge), no new client plumbing.

  **The gotcha, recorded because it cost real time once already:** the values are *unquoted
  GraphQL enum tokens* — `loraBaseModelTypes:[MMDIT26A_MODEL]`, never
  `["MMDIT26A_MODEL"]`. An earlier probe sent them as JSON strings, got a type error back,
  and the error was misread as "this argument doesn't exist," which is why the capability sat
  unused. Enums also cannot be bound as `$variables`, so this one value is interpolated into
  the query document while `keyword` stays a bound variable — which is exactly why it is
  gated on a fixed whitelist of known architectures (`LORA_BASE_MODEL_TYPES`), the same rule
  and the same reason as the existing `category` whitelist. An unrecognized architecture
  falls through to an *unfiltered* search rather than a rejected query, so a newly-added
  PixAI architecture can never break LoRA browsing outright.

  The filter is **approximate, not strict** — a search row's `loraBaseModelTypes` is a coarse
  union over the model's releases, not the resolved version's singular `loraBaseModelType`
  (measured: `[DIT7B_MODEL]` came back 12 DiT7B, 10 MMDIT26A, 2 SDXL). So
  `annotate_lora_compat()`'s per-row badge is deliberately **kept** as the precise layer on
  top, and so is the per-page soft sort — it is the only compat affordance left in the
  fail-open case, and it was verified working live (18 compatible cards, then 6 incompatible).
- **The Fix sub-tab has a real cost badge — the hand/face fixer can be priced after all.**
  It was the last spend surface in the app with no price of any kind, on the belief that
  `POST /v2/task/fixer` sits outside the `createGenerationTask` family `/v2/task-price`
  mirrors. It does — but the task PixAI *builds* from that submit is an ordinary
  `taskKind=chat` generation carrying a `chat.fixer` block, and `/v2/task-price` prices that
  happily. Measured 2026-07-25: a flat 8,000 credits, invariant to box count (1 / 3 / 10),
  canvas size and priority; strip the `chat` block from the same call and it falls back to
  the 1,200 base floor, so the block is what carries the cost. `Gen.fixCost()` now
  synthesizes that shape (`build_fixer_price_parameters`) and pushes the live figure into the
  same `<mg-cost-badge>` every sibling sub-tab uses — the number is **fetched, never
  hardcoded**, so it stays right if PixAI reprices a Fix. The badge and the submit share one
  canvas-to-original-pixel box scaler, so the price always describes the exact request the
  button sends. The price check runs with `no_card` forced on: `/v2/task/fixer` has no
  `kaisuukenId` field anywhere on it, so a free card can never cover a Fix and the badge must
  never claim one does. The `window.confirm()` guardrail stays for that same reason (every
  press really spends) and now quotes the badge's number instead of stating that no cost
  preview exists.

### Fixed

- **The Loom's per-shot preview plays sound now, but only when it is really playing.** The
  scrub player on each shot card was hard-muted like the reel was, so the one place you frame
  a trim or a split — the place where hearing the shot matters most — was silent. It now has a
  sound toggle beside the ⏪/⏩ controls, and the rule is deliberately narrower than the reel's:
  audio plays only while the shot is *actually playing*, never while scrubbing. That is not
  caution, it is the only workable rule here — this preview seeks on hover, so a hover-scrub is
  the playhead being thrown around and sounds like noise rather than like the shot, and a board
  holds many cards, so a pointer crossing it would fire audio from every card it passed. Sound
  therefore defaults off and is gated on `soundOn && playing`, applied imperatively through the
  ref because React does not reliably reflect a `muted` prop onto a `<video>`.


- **Fix outputs were all named from the same boilerplate, and a folder of them was
  unbrowsable.** A fixer task's `prompts` is a fixed template PixAI writes itself, so every
  hand/face repair landed as
  `images/Image_2_shows_the_areas_in_Image_1_that_need_fixing_Please_r_<task>_<media>.jpg` —
  a different file each time, with the same 60 characters of meaningless name. A Fix is now
  named from information it actually carries: the **source image's** own prompt (looked up in
  the catalog by media id, falling back to that media id for a source this backup has never
  seen) plus a `fix-face` / `fix-hand` / `fix-face-hand` marker read off the boxes that were
  drawn. Two ordering rules are load-bearing — the source slug leads, so a repair sorts
  directly beside the image it repaired, and the media id stays last, so invariant 7's shared
  `_<media_id>` matcher (resume, `already_downloaded`, `--organize`) still finds it. Scoped
  to this task family only; ordinary generations keep `build_stem_name` unchanged. **New
  output only — nothing already on disk is renamed.**
- **A Fix output's metadata was entirely blank: Model, Seed, Steps, Sampler and CFG all
  rendered as em-dashes.** Two causes, both closed. The meta extractor did not understand a
  `chat` task, whose model lives in `parameters.chat.modelId` — `build_chat_edit_parameters`
  sets no top-level `modelId` at all — and the shared collect path never wrote `model_id` or
  `model_name` onto the row it catalogs, on any task. Model now resolves, and reads
  **"Reference Pro"** rather than a 19-digit id: PixAI's two CHAT models are the ones this app
  already names in `EDIT_MODELS`, so the label comes from the local table with no extra
  network round trip. Seed, Steps, Sampler and CFG are **deliberately left empty** — a fixer
  task has no `outputs.detailParameters` and no seed, so those numbers were never recorded,
  and an honest em-dash beats a plausible-looking figure borrowed from a sibling generation.
  Dimensions already survived and still do.

- **The Loom's "Play sequence" was hard-muted while the rendered mp4 carries real audio.**
  `<video autoPlay muted>` with nothing able to turn sound on, so a storyboard could be
  reviewed end to end without ever hearing what the render will actually sound like, and
  nothing in the UI hinted the silence was a player choice rather than silent footage. The
  reel now owns a mute state with a toggle in its player bar. It still *starts* muted, on
  purpose: browsers refuse autoplay with sound absent a user gesture, and a reel that
  silently fails to start is worse than one that starts quiet. Two details are load-bearing
  and each has its own guard, because both are the kind of thing that silently reverts —
  the state is applied **imperatively through the ref**, since React does not reliably
  reflect a `muted` JSX prop onto a `<video>` (a source-only fix can look correct and do
  nothing live); and the effect **re-runs on shot change**, because the element is keyed by
  `clip.mid`, so advancing a shot destroys it and a fresh one returns with the initial muted
  attribute — without that, unmuting would quietly undo itself at every shot boundary, which
  is the same bug one step along. First test coverage of `SequencePlayer` at all.


- **Generations that PixAI accepts but never starts no longer die silently.** Five of the
  owner's jobs vanished this way between 2026-07-21 and 07-24 — three Enhance runs plus two
  more found during diagnosis — and nobody noticed, because nothing ever said anything. A
  task PixAI queues without assigning a worker stays at a **non-terminal** status for about
  sixty minutes before being reaped, so on status alone it is indistinguishable from real
  work: the tracker showed a spinner, the CLI eventually said *"the task is STILL RUNNING on
  PixAI"* — which was **false**, it had never run — and the only other signal was a vague
  "no mediaId" error. Fixed at the shared choke point rather than per-surface: `_GEN_STATUS`
  now also selects **`startedAt`** (the only field separating "no worker ever took it" from
  "genuinely working") and **`outputs`** (which carries PixAI's own explanation, e.g.
  `reason: "waiting timeout"`), and `generation_status()` returns both as `started` and
  `reason` alongside its existing three keys. On that foundation: the CLI poller now
  distinguishes a never-dispatched task from a running one and says so honestly, including
  that PixAI refunds an unstarted task at ~60 minutes; a terminal `cancelled` now carries
  PixAI's reason instead of reading as though the *user* cancelled something; and the orphan
  reaper marks a never-started job **`stale`** with a plain-language explanation. `stale` was
  reused deliberately rather than inventing a state — it already renders a warning glyph and
  message in the tracker, and it is deliberately **not** terminal, so if PixAI does eventually
  start the task a later done/failed still wins. Two deliberate abstentions, each with its own
  guard: the check is `started is False`, never `not started`, so a caller that omits the field
  reports *unknown* and does not get every in-flight job branded stale; and a poll that never
  observed the task at all (an expired timeout that never entered the loop) keeps the
  reassuring recover-it-free message, because "not observed" is not "not dispatched" — that
  would be the same class of confident lie the fix removes. Also caught during the work: the
  reaper's real caller passed `generation_status(...)["phase"]`, a bare string, so the new
  branch would have been **dead code in production** while every unit test around it passed —
  the mirror image of a mismatch that once made this same reaper resolve nothing at all. Now
  guarded end-to-end through the real `/api/jobs` endpoint, not just the library function.
  Verified against the owner's live account: two genuinely-unstarted tasks report
  `started: false`, the completed website Enhance reports `started: true`, and the reaped one
  yields `reason: "waiting timeout"`.

- **The Generate drawer's entire portrait-phone layout was dead CSS — it lost the cascade.**
  At `<=480px` the drawer rendered 352.5px wide with a 22.5px dead gutter beside a sheet meant
  to be full-width, and the model flyout landed at `y = -332.9px` — half the panel above the
  top of the viewport, unreachable. The cause is document order, not a typo: every rule in that
  pass leans on a bare `#gen-drawer` / `#model-flyout` / `.dock-ctl button` / `.gen-head .x`
  selector, and the shared mobile block sits ~1,500 lines *above* the drawer's own `<style>`
  block, so at equal specificity the base rules simply won. A media query adds no specificity.
  The measured scope was wider than the two symptoms the audit recorded: `.dock-ctl button` and
  `.gen-head .x` were also stuck at their 22px desktop sizes, so the touch targets the whole
  block exists to enlarge never grew, and the `dock-left` flyout sat off-screen right at
  `x=572.8`. Fixed by **co-locating rather than out-specifying** — the overrides now live at the
  end of the drawer's own stylesheet, immediately after the rules they override. Raising
  specificity (`#gen-drawer#gen-drawer`) would have fixed the symptom and kept the trap: the
  override would still sit 1,500 lines from its base, so the next base rule added re-breaks it
  silently, and two of the four selectors are class selectors that would each have needed a
  different trick. Scoping the base rules instead would have changed desktop. Verified in a real
  browser at 375x812 — drawer 375px at `x=0`, flyout fixed/centered and fully inside the
  viewport in **every** dock, 34px dock buttons, 28px close X — with 1280x900 measured
  byte-identical before and after. Why it survived so long: `.wide` and `.dock-left` rendered
  *correctly* throughout, because their compound selectors out-specify the bare base rule, so
  only the plain default dock was visibly broken. `docs/AUDIT_2026-07-21.md` **T5-CSS**.

- **`test_portrait_mobile_pass` asserted the rule's TEXT, so it could not fail** — it stayed
  green for as long as the layout above was broken, which is the defect that made the whole
  T5-CSS row worth writing. Replaced by `test_portrait_mobile_drawer_rules_actually_win`, which
  resolves the *winning* declaration the way a browser does (`!important`, specificity, document
  order) and asserts on that, plus that desktop still resolves to the base values. Confirmed
  non-vacuous: with the fix reverted it fails `assert '420px' == '100%'`. The resolver behind it
  is the new `tests/csshelp.py` — pure stdlib, no browser — and it exists for one specific
  reason: `tests/test_render_harness.py` is the stronger guard but skips without playwright,
  which is **every CI run today**, so this axis would otherwise have been unguarded on `push`.
  `test_css_cascade_resolver_can_actually_fail` guards the resolver itself by feeding it the same
  two rules in both orders and requiring the answers to differ. The render harness's
  `xfail(strict=False)` on the `<=480px` flyout went XPASS on this fix and **the marker was
  removed**, so it is a plain passing guard again rather than one that would report a future
  regression as "expected failure".

- **A local `--ref-video` file was uploaded to PixAI as an `IMAGE`, and a local `--ref-audio`
  file was silently mislabelled the same way.** `_resolve_refs()` resolved all three
  reference kinds through one call that let `upload_media`'s `media_type` default to
  `"IMAGE"`, so only the `--ref-image` case was ever right. Settled by probing the live
  schema (read-only, nothing executed): **`MediaType` is a real GraphQL enum with exactly
  two members, `IMAGE` and `VIDEO`** — there is **no `AUDIO`**. So local videos now register
  as `VIDEO`, and a local *audio* file is **refused with a message naming the workaround**
  (wrap it in a video, pass `--ref-video`) rather than uploaded under a type that cannot be
  correct — a junk media_id and a baffling downstream failure is worse than a clear refusal.
  An existing media_id passes through untouched on every kind, which is what the web UI
  sends, so the web reference-video path was never affected. Also corrects the private RE
  notes, which documented `type:"IMAGE"`/`provider:"S3"` as strings: that is the *variable*
  JSON form (GraphQL coerces a JSON string to an enum), and both are enums inline.

- **The Loom's Image / Edit / Reference tabs never registered their generations in the
  Activity tracker at all — a second, separately-discovered cause of "lost" generations,
  found in the owner's 2026-07-24 Loom field test.** He generated from the Image tab and got
  nothing in either tray, the Loom's or the gallery's. Confirmed against his real
  `jobs.jsonl`: **zero** entries for the task id he had to retrieve from PixAI's own site —
  while the generation itself succeeded and all four of its images were collected into the
  catalog by the live-mirror watcher. **This was not a tracker defect.** Both trays render
  from the shared job log and both were correctly empty, because nothing had ever told the
  log the generation existed: `genImage()` POSTed `/api/generate`, took `d.task_id`, and
  handed it straight to its own private `pollImg()`. `genEdit()`/`genRef()` had the identical
  gap through their shared `runGen()` helper. Only the per-shot VIDEO path (`generateShot`)
  and the shared drawer's `mg-submit` listener had ever called `Jobs.register()`. All three
  image paths now register on their success path — `Jobs.register()`, the register-ONLY
  entry point, **not** `Jobs.track()`, for the same reason `generateShot` gives: these paths
  already own a hardened private poller, and `track()` would start a redundant second poll
  of the same task id. Verified end to end before shipping, because registering a job that
  nothing ever resolves would be worse than the silent miss it replaces: both private
  pollers route through `pollTaskWithCeiling`, which polls `/api/task-status` — the exact
  route whose done/failed branches write the authoritative terminal event — so the poll that
  was already running is what closes the row out, with the same server-side
  orphan-reconciliation sweep as a closed-tab backstop (it only considers `type='generate'`
  jobs with a numeric id, which is precisely what `Jobs.register` posts).
  Tray labels lead with the tab the owner clicked, then the shot code + title (`Image · A·01
  · Establishing shot`, `Edit · …`, `Reference ×3 · …`) — `.jt-lab` is nowrap + ellipsis in a
  366px tray, so a long shot title truncates the tail and anything that must survive has to
  come first; a bare "Generated" on all three would have restated the standing complaint that
  this tracker isn't informative. `pollTaskWithCeiling` also nudges `JobsCard.refresh()` on
  its done/failed branches, the same treatment `pollShot` already got — the `/api/task-status`
  response reporting done is the very call that made the server write the terminal event, so
  the refresh cannot race it; deliberately NOT done on the 6h-ceiling path, where nothing
  server-side changed. Live-verified in a real browser against the real bundle and the real
  `static/mg-notify.js` with every PixAI call stubbed (no credentials, no spend, nothing
  written to the owner's backup): all three submits POST `/api/jobs` with the intended label,
  all three rows render un-truncated, and each resolves to `done` with `media_ids` off its own
  poll. Fail-first tested (`loom/test/loom-image-job-register.test.js`, 16 assertions, 10
  confirmed failing on the pre-fix source).

- **The Activity tracker's "lost" generations: FIRST CONFIRMED ROOT CAUSE, diagnosed from the
  owner's own production `jobs.jsonl` + catalog.** No data was ever lost, and no job was ever
  stuck — the tracker was permanently **under-reporting**. Two writers can mark a generation
  job terminal, and only one of them recorded which media the task produced:
  `/api/task-status`'s done branch logs `done` **with** `media_ids` (that's what puts the
  thumbnail in the tray), while the live-mirror watcher's `_reconcile_job`, firing off the
  same WebSocket push, logs a **bare** `done`. Meanwhile the watcher's own `_watch_mirror`
  *did* download and catalog the media — `_collect_single_flight` handed it back
  `{media_ids, saved, is_video}` — and threw that return value away, only bumping a counter.
  Observed on two back-to-back generations: while the browser was still collecting gen #1
  (several full-size downloads), the push event for gen #2 arrived and the reconciler won the
  race, so gen #2's job went terminal carrying no `media_ids`. Its four images are on disk and
  in `catalog.db`; its Activity card was blank **forever**, because `static/mg-notify.js`'s
  `row()` builds its thumbnail from `(j.media_ids||[])[0]`. Nothing could ever repair it: the
  orphan-reconciliation sweep only re-checks jobs stuck at `running`, and this job was already
  `done`. Fixed by having `_watch_mirror` log what it actually collected, in the exact event
  shape `/api/task-status` writes (`status='done'`, `media_ids`, `is_video` — deliberately not
  `duration`, which task-status only returns over HTTP and never logs), so whichever path wins
  the race the media ids land. Verified against `_reconstruct_jobs`: a later event **merges**
  over the current one (`cur.update(rec)`) rather than replacing it, and a terminal event can
  follow another terminal event, so the fix is correct in **both** orderings — a `media_ids`
  event after a bare `done` fills it in, and a bare `done` after a `media_ids` event cannot
  blank it (the bare event carries no `media_ids` key to clobber with). Purely additive:
  `_reconcile_job`'s bare-`done` write is untouched, since that's what correctly resolves a
  job whose submitting tab has closed. Three deliberate abstentions, each tested — an empty
  `media_ids` writes nothing (an empty list would blank a good entry), a task with no job
  entry of its own writes nothing (same "never invent a row for a website generation"
  contract `_reconcile_job` keeps), and a job that already carries `media_ids` writes nothing
  (one event per generation, not two). A collect that *raises* still writes no terminal
  `failed`, matching `api_task_status`'s catch-all reasoning and for a stronger reason here:
  this path's "done" arrives on the WS push rather than from the same status query the detail
  read answers from, so empty outputs moments later is as plausibly a lagging read as a
  genuinely empty task — and a false `failed` would overwrite a perfectly good
  `done`+`media_ids` in the merge. Fail-first tested through the existing
  `app.extensions["mg_watch_mirror"]` seam (`tests/test_jobs.py`, 6 new tests, 3 confirmed
  failing on the pre-fix source), including one that pins the owner's real logged sequence.

- **A real Loom-only bug in the base-model version-resolve guard**, found by the owner
  testing the identical model on both surfaces: the gallery showed a version dropdown, the
  Loom didn't. The Loom's resolve-fetch updater carried a redundant `model_id` re-check on
  top of the sequence-counter guard the gallery's own `onBasePick` has always used alone —
  could silently drop the whole versions/compatibility/restrictions payload for any reason
  `imgModel` changed mid-fetch that wasn't a newer pick, which the counter already handled
  correctly by itself. Simplified to match the gallery's proven guard exactly.

- **Two picker performance fixes**, after the owner reported scrolling "still slow and a
  bit choppy" and called it "a step backward in function" following the pagination work
  above — the first pass verified the feature worked, not that it worked well. (1) The
  scroll listener did an unthrottled layout read (`scrollHeight`/`scrollTop`/
  `clientHeight`) on every native scroll event, on a grid that now grows with every
  load-more instead of staying capped at 24 cards the way the old flyout always was —
  textbook scroll jank. Throttled to one check per animation frame via
  `requestAnimationFrame`. (2) Opening the flyout fired two full searches at once, not
  one: both the Gallery and the Loom mount a base AND a LoRA picker together on first
  open (so tab-switching never re-fetches), but the hidden one searched anyway, wasting a
  full request nobody asked for on every single open. `<mg-model-picker>` now defers its
  own search when it starts hidden; each host reveals-and-searches the tab actually being
  viewed via a new idempotent `ensureSearched()`. Live-verified: exactly one search on
  open, one more the first time each tab is viewed, none on switching back.

- **The model picker's squished thumbnails and dead scrolling, and picking a model no longer
  leaving the panel stuck open.** Owner live-tested the same-day picker-parity-round2 work and
  found it worse, not better. Root cause for the squish + no-scroll (one bug, not two):
  `.mg-grid` gaining a real, definite height exposed that `.mg-card`'s `overflow:hidden` zeroes
  its automatic minimum size per spec, so with `grid-auto-rows` at its default `auto`, every
  implicit row track stretched/compressed to divide the container's fixed height evenly instead
  of sizing to content — 24 real cards measured live collapsed into 12 rows of ~41px each (a
  166px thumbnail cropped to a sliver), and the always-exactly-full rows meant `scrollHeight`
  never exceeded `clientHeight` either. One-line fix: `grid-auto-rows:min-content`
  (`static/mg-model-picker.js`) — same shared component, so this fixes the Gallery and the Loom
  together. Separately: neither `onBasePick()` (`pixai_gallery.py`) nor its Loom mirror
  (`master-storyboard.jsx`'s `bindPicker`) ever closed the picker on a successful pick — both
  now do, for a base-model pick only (LoRA picking stays open, it's multi-select). Root-caused
  this time by rendering real cards through the actual component and measuring
  `scrollHeight`/`clientHeight`/`getBoundingClientRect()` live rather than only checking for
  console errors on the DOM-event path — the verification gap that let this ship broken twice.
  Full detail, plus an honest accounting of what the owner also reported that turned out to be
  either already-working-as-designed (LoRA tab search chips) or genuinely never built or
  documented anywhere (per-LoRA version selection, subscription-tier LoRA caps,
  capability-gating on the Image/Edit tabs), in `docs/AUDIT_2026-07-21.md`'s O12 entry.

- **Two more redundant LoRA searches per flyout session, both gone.** The earlier
  deferred-search fix closed one of three. Picking a base model sets `base-type` on the LoRA
  picker — which is normally still *hidden*, since both hosts mount the base and LoRA
  instances together and reveal one — and `attributeChangedCallback` searched
  unconditionally, without ever setting `_searched`. So the hidden instance fetched a full
  page and built ~24 cards into a `display:none` element nobody had asked to see, and then
  the first reveal fired the *identical* request all over again. Two halves: `_search()` now
  owns the `_searched` flag itself, so **any** search counts as searched no matter what
  triggered it (the flag previously lived only on the two call sites that knew about it,
  which is exactly how it drifted); and a `base-type` change on a hidden instance defers
  instead of searching — either to the first `ensureSearched()`, or, if that instance had
  already searched, via a new `_stale` bit that makes the next reveal re-search exactly once.
  A **visible** instance still re-searches immediately on a base-type change, unchanged.
  Net: opening the flyout and picking a base model costs one search instead of two, and
  browsing LoRAs afterwards costs one instead of two.

- **The base-model version dropdown no longer appears when there is only one version to
  pick.** `renderVersions()` rendered the `<select>` unconditionally, so the majority of
  picks (most models publish exactly one release) got a dropdown that could not do anything.
  The gate already existed in two other places in this codebase and is reused rather than
  reinvented — the Gallery's own per-LoRA chips and the Loom's `.lv-versel` both condition on
  `versions.length > 1`. The row itself still opens for the capability badges alone, since
  those are independent of the version count, and submit still reads `selected.version_id`
  rather than the control's value, so hiding it cannot change what gets generated.

- **The committed esbuild Loom bundle crashed on load — a missing import.**
  `master-storyboard.jsx` calls `resolveGenDims` (the Advanced panel's "→ W × H" readout)
  but never imported it from `./src/loom-mutations.js`. The two delivery paths disagree about
  whether that matters: `/loom` inlines every module into one global scope for in-browser
  Babel, so it resolved there and the omission was invisible; `/loom?bundle=1` builds a real
  module graph, so esbuild renamed the module's own function and left the call site as a free
  global — `ReferenceError: resolveGenDims is not defined`, and the whole tab body failed to
  render. CI rebuilds and staleness-checks that committed bundle on every push, so this was
  broken code the project actively maintains. Import added, `loom/dist/` rebuilt. Verified
  live on the bundled path (`window.Babel` absent, `loom/dist/master-storyboard.bundle.js`
  loaded): the Video and Image tabs render, the picker opens, the readout that used to throw
  now prints `→ 1024 × 1024 px`, zero console errors. A new test generalizes the guard rather
  than pinning the one identifier — it diffs every export of both pure modules against every
  identifier the JSX actually calls, so the next silent omission of this kind fails in CI
  instead of only in the bundle. The gallery's nav link still points at `/loom` (the Babel
  path); switching it was deliberately left alone.

- **`docs/STATE.md` still described the deleted Enhance tools as live.** One bullet in the
  Gallery section listed the ten one-click workflow cards, `Gen.enhance(<workflow_id>)` →
  `/api/enhance` "priced-and-confirmed before it spends", and the ComfyUI catalog search into
  `#enh-list` — contradicting the bullet fifteen lines above it, in the same file, that
  correctly records all of that as removed on 2026-07-24. Deleted, per STATE.md's own rule
  (a fact that stops being true is deleted, not annotated); the surviving bullet already
  carries the true version, including that the sub-tab remains as explanatory copy and that
  Fix is the one that works. The `<mg-cost-badge>` consumer list in the same file was
  re-checked against the code at the same time and is accurate: the drawer's `.mgd-cost`, the
  gallery's `gen-cost` and `edit-cost`, and the Loom's three Deep Focus refs are the live
  mounts (`enhance-cost` went with the surface), and both "still no badge" claims —
  `generateShot`'s `priceShot` + `window.confirm`, and `loom-core.js`'s aggregate
  cost-to-finish — still hold.

### Removed

- **The Enhance sub-tab's one-click PixAI workflow tools are gone — they never could have
  worked.** PixAI does not assign a worker to a `pixai-panelplugin` task when the client
  authenticated with an API key: it accepts the submit, queues it, charges for it, then cancels
  it at roughly 60 minutes with `outputs.reason` "waiting timeout" and refunds. Measured against
  the live API on 2026-07-24 and isolated by elimination — the same payload built with PixAI's
  *own* official preset workflow id behaves identically, while their web client runs that
  workflow in 1-3 seconds, and a hand/face Fix submitted from this app minutes earlier
  dispatched in one second. No workflow id, input key or payload shape reaches a runner, so
  there was nothing to repair. Removed: the ten one-click cards (upscale / upscale 2×2 /
  upscale+enhance / remove-bg / precise-inpaint / outpaint / line-art / sketch-colorize /
  relight-sun / relight-backlight), the "browse all workflows" ComfyUI catalog search, the
  cost badge and Run button, the `/api/enhance` and `/api/workflows` routes, `/api/price`'s
  `mode=enhance` branch, `build_panelplugin_parameters()`, `workflow_catalog()`, and the
  `--workflow-id` CLI flag. **The Enhance sub-tab itself stays**, now holding a short
  explanation that those tools only run on pixai.art and a pointer to the **Fix** sub-tab,
  which goes through a different endpoint and does work here. A regression guard asserts no
  reachable path can build a panelplugin submit again. (The art-filter half of `--enhance` went
  too — see the next entry.)

- **The paid art-filter submit path — `build_filter_parameters()`, `--filter-id`, `--src`,
  `--strength`, `--enhance` and `run_enhance()`.** That path worked, and was still the wrong
  thing to do: it sent a `pixai-image-filter` generation to `createGenerationTask`, charging
  credits and waiting on a worker queue to perform two or three gradient fills. PixAI's own web
  client does not do that — it reads the recipes from a public config endpoint and composites
  them in the browser — and now neither do we (see Added). With the panelplugin half already
  gone, `--enhance` had no builder left at all, so the command and its three companion flags were
  removed rather than kept as an entry point to nothing; `tests/test_enhance.py` drives the real
  parser to prove the CLI no longer accepts any of them. Also gone: `TestRunEnhanceReadOnly`,
  whose subject no longer exists (a READ_ONLY guard on a deleted runner would pin a husk — the
  parser guard is the property that actually keeps the spend path closed).

- **Upscale and the Generate-tab boosters, on the generation path that actually works.**
  PixAI's "Confirm Upscale" dialog offers two methods as radio buttons, and each radio's
  `value` is the parameter name the submit carries — so *Upscale* sends `enlarge` + an
  `enlargeModel` (one of `ESRGAN_4x`, `R-ESRGAN 4x+`, `R-ESRGAN 4x+ Anime6B`, `SwinIR_4x`,
  `Lollypop`), while *Hires* sends `upscale` + `upscaleDenoisingStrength` /
  `upscaleDenoisingSteps` / `upscaleSampler`. Both are ordinary parameters on the same
  text-to-image / image-to-image submit every generation already uses, not a separate
  surface. The two are **mutually exclusive** and the builder refuses to send both. Also
  wired: `enableADetailer` (PixAI's **Face Fix**) and `qualityTag` (their **Quality Tag**).
  Every one of these keys is emitted **only when asked for** — a generation that does not
  opt in submits exactly what it did before, since an always-present default would silently
  change what existing call sites produce and cost.
  - **The maximum ratio is computed, not hardcoded.** It falls out of a per-method
    output-pixel ceiling, so the same method allows a different maximum on a different
    source size — a 1400×784 image tops out at 1.9× on *Upscale* but 1.4× on *Hires*, while
    a 768×1280 image reaches 1.5× on *Hires*. Asking for more clamps down to what the size
    allows, and a source already at the ceiling drops the upscale entirely instead of
    submitting a pointless 1×.
  - **New CLI flags:** `--enlarge RATIO`, `--enlarge-model NAME`, `--upscale RATIO`,
    `--upscale-denoise`, `--upscale-denoise-steps`, `--face-fix`, `--quality-tag [PREFIX]`.
    Named after the parameters rather than PixAI's button labels, because their *Upscale*
    button sends `enlarge` and naming the flags after the labels would have made
    `--upscale` mean the other method.
  - **New Generate-drawer controls:** an Off / Upscale / Hires segmented control, a ratio
    slider whose maximum is re-derived from the current output size as you change
    Aspect/Size/custom W×H, the resulting size shown their way (`1400×784 → 1952×1096`),
    the upscaler dropdown (Upscale only) and the denoising strength/steps controls (Hires
    only) — that asymmetry is PixAI's — plus Face Fix and Quality Tag chips. The live cost
    badge reflects all of it, which matters: the two methods differ by roughly 3× at their
    maximum ratio.

## [2.4.0] - 2026-07-24 — Concurrent generations, real trash recovery, and a nasty video-corruption bug fixed

A trash/quarantine restore panel, field-operator search (`model:`, `rating:>=3`, …),
concurrent generations (no more waiting for one render to finish before starting the next),
real credit-cost tracking in the catalog, and a full unification of the model/image pickers
across the Loom and the gallery — plus a data-loss video-corruption bug found and fixed, the
last open Privacy Blur security gap closed, and the audit board's entire Tier 1-5 defect list
(security, breakage, orphaned code, doc lies, test gaps) driven to zero open items. 1,057
Python tests pass, 301 Loom tests pass, CI green.

### Removed

- **Dead live-organize-into-batches code path removed from `run_download`.** The
  `organize_adv_live` runtime flag it was gated on has had no CLI argument setting it true
  since before this changelog's history (`--organize-adv` is only a back-compat alias for
  `--organize`, unrelated); confirmed via a full-repo grep (source + tests) that nothing
  ever sets it truthy. Simplified all five branches to their always-taken path: `img_dir`
  is now created unconditionally, the parallel-download gate dropped its always-true
  `organize_adv_live` clause, `task_folder` is always `img_dir`, filenames always go
  through `build_stem_name`, and the orphaned `_prompt.txt`/`_index.csv` batch-writing
  block (plus the `is_batch`/`batch_results` bookkeeping that only fed it) is gone.
  `--organize`'s month-folder normalization and its own legacy-`batches/`-tidying are
  untouched — this was only the unreachable *creation* path. 985 tests pass.
- **Internal dev/creative-process narration is out of the shipped code.** Code comments and
  test docstrings across `pixai_gallery.py`, `pixai_gallery_backup.py`, `static/mg-notify.js`,
  `static/mg-generate-drawer.js`, `loom/master-storyboard.jsx`, and seven test files no longer
  cite the git-ignored login mockup file, quote design-conversation directives, or carry
  "owner directive <date>" / Figma-provenance attributions — one such comment was even being
  served to every browser inside /login's `<style>` block. Each site now states its technical
  rationale on its own terms; product copy (achievement roasts, narrator voice) is untouched.

### Added

- **Trash / quarantine restore panel** (2026-07-24; docs/AUDIT_2026-07-21.md's restore-panel
  row, scoped 2026-07-23, now shipped). `_deleted/` had ~12k quarantined files with no restore
  UI even though the delete confirm promises files are "recoverable" — a false promise in
  practice until now. Ships as a **floating overlay panel** opened from a new "Open trash…"
  button in the Control Panel (`Trash.open()`/`Trash.close()` in `PANEL_HTML`'s own script,
  reusing the Folio of Honors/Contests/YourArt `.ach-modal`/`.ach-panel` chrome — copied into
  `PANEL_HTML`'s `<style>` the same way `.p-tabs`/`.htab` already are, since this page
  deliberately doesn't load `static/mg-notify.js`) — **not** a page embedded in the Panel's own
  layout, matching the owner's earlier correction on this exact point ("Achievements come up
  in a floating panel as well"). Server side: `list_quarantined()` is a directory scan (not a
  catalog query — the whole point of `purge_media_local` is that the row is already gone),
  paginated newest-first so a ~12k-file trash costs one cheap `os.scandir()`/`stat()` pass per
  request, never O(everything) worth of thumbnail work — thumbnails are generated on demand for
  only the current page (`_ensure_trash_thumbs()`, threaded like `build_thumbnails()`) by
  reusing the existing `make_thumbnail()`/`make_video_thumbnail()` functions, writing into the
  SAME `thumb_dir` slot `purge_media_local` already frees, so the unmodified existing
  `/thumbs/<media_id>.jpg` route serves them — no new thumbnail logic or serving route.
  `purge_media_local` now also snapshots the row to a `<media_id>.json` sidecar in `_deleted/`
  before deleting it from the catalog, so `restore_quarantined_media()` can reinsert a FULL row
  (rating/collections/prompt/task_id/…) on restore, not just a bare filename; files quarantined
  before this feature (or any sidecar write that failed) fall back to the file's own mtime for
  a "deleted" date and a minimal restored row. Four new routes: `GET /api/trash/list`
  (paginated listing) and `POST /api/trash/restore` are **LOGIN** tier (recovering something is
  not the same trust question as destroying it); `POST /api/trash/delete-forever` (selected
  items) and `POST /api/trash/empty` (the whole trash) are **LOCALHOST**-only + a server-side
  `confirm: true` body flag (matching `api_panel_run`'s existing destructive-action contract),
  with the client additionally demanding a typed "DELETE" via `prompt()` before either call
  fires (mirroring `confirmBulkDeleteCloud()`'s existing pattern byte-for-byte) — the
  LOCALHOST-only actions are hidden from a LAN session's view of the panel's own affordances,
  not just rejected server-side. All four routes registered + verified in
  `tests/test_route_tiers.py`'s catch-all tier sweep. 32 new fail-first tests in
  `tests/test_trash.py` (directory-scan pagination/sidecar-vs-mtime fallback, restore/
  delete-forever/empty-trash, the sidecar-vs-real-file disambiguation, and the LAN-refusal +
  confirm-required shape of both destructive routes).
- **`paid_credit` is persisted — what every generation actually cost is now catalog data**
  (2026-07-23; data layer only, no UI/charts yet). New catalog column `paid_credit` (the
  server-reported actual credit cost of the row's task; `'0'` = free via card/daily,
  `''` = never captured; task-level, repeated on each of the task's media rows), added via
  the three-place schema contract so existing databases auto-upgrade losslessly. Stored at
  every site that sees the value: `--generate` / `--edit-image` / video runs, the web
  suite's collect path (`/api/task-status` → `collect_generation`, which also covers the
  `--watch-backup` live mirror and `--task-id` recovery), `--sync-videos`, and the
  `--full-meta` / `--backfill-full-meta` task-detail mapping. **Historical recovery works:**
  the task-detail record returns the cost for old tasks too, so new
  `--backfill-full-meta --with-credit` (the `--with-loras` pattern) fills the column for
  rows cataloged before cost tracking existed. Read-only surfacing: the MCP `get_image`
  detail JSON gains the field, and `--catalog-stats` prints a spend total (counted once
  per task, never per batch image).
- **The search box speaks field operators** (audit Tier 6, Curator #3). `key:value` tokens
  reach every sanely filterable catalog column from the one search string: text fields
  (`model:` `lora:` `tag:` `title:` `sampler:` `negative:` `natural:` `batch:` `status:`
  `filename:`) as case-insensitive substrings with the usual `*`/`?` wildcards; numbers
  (`rating:>=3`, `width:>1000`, `aes:>6`, `likes:`, `steps:`, `cfg:`, `clip_skip:`,
  `comments:`, `duration:`) with `>` `<` `>=` `<=` or exact; exact ids (`seed:` `task:`
  `media:` `artwork:` `model_id:`); `video:`/`published:`/`nsfw:` booleans;
  `created:2026-07` date prefixes (with `<`/`>` compares); and `collection:`/`source:`
  mirroring their dropdowns. Quoted values carry spaces (`model:"Ether Real"`); unknown
  keys and malformed values degrade to plain prompt text, search-engine style. Plain
  free text compiles to byte-identical SQL as before (regression-pinned), everything is
  parameter-bound (hostile-value tested), and because `_build_where` is shared the grid,
  prev/next navigation, the filtered CSV export, all the pickers, saved views and the MCP
  server's `search_catalog` gained the syntax together. Grammar with copy-paste examples
  in `wiki/Gallery.md` § Search operators.
- **Every CLI flag is now documented, and `--help` is complete.** The 30 tuning/maintenance
  flags that existed with no documentation anywhere (edit tuning, video tuning,
  `--params-json`/`--poll-timeout`, format conversion, download shaping, catalog repair,
  `--watch-seconds`, `--all-contests`, `--restore-orphans`, …) are covered three ways:
  a grouped "CLI flags" map in `docs/architecture.md` (with the non-obvious gotchas —
  `--params-json` overrides everything, edit params clamp to the model, seconds-vs-count
  units, which modifiers need a partner flag), user-facing sections in `wiki/Backing-Up.md`
  (download tuning / converting formats / live watch / catalog repair) and
  `wiki/Generating.md` (edit tuning / video tuning / shared create flags / `--contests`),
  and real `help=` text added to the two flags that had none (`--audio-language`,
  `--poll-timeout`).
- **Activity tray job detail popover (owner field-report 2026-07-23): two stuck
  generations, no way to recover their task id without server access.** Clicking any row
  in the Activity tray now opens a small popover (`static/mg-notify.js`'s `JobsCard`) with
  the job's **Task ID** (one-click copy via `navigator.clipboard`, fully guarded — a
  missing clipboard API or a rejected write degrades to a silent no-op, never a thrown
  error), a real clock **Time Sent**, and an elapsed **Time Spent** (live-ticking while the
  job is still running). Backend fix underneath: `pixai_gallery_backup.py`'s
  `_reconstruct_jobs` used to let every later event's merge overwrite `ts` with its own
  timestamp, so a finished job's true registration time was unrecoverable by the time it
  reached `read_jobs()` — it now stamps a `started_at` off the FIRST event for a job_id and
  never lets a later merge clobber it (survives compaction too), sourced entirely from
  timestamps already being logged, no new capture needed. Escape and click-outside close
  the popover, matching the tray's existing dismiss patterns. Investigated the owner's
  model/LoRA-icon stretch idea and skipped it: no submit path threads model/LoRA info into
  `Jobs.register()`/`Jobs.track()` today (four independent call sites across the gallery
  and the Loom, in both `.jsx` and the compiled bundle), and there's no existing
  by-id icon lookup to resolve an already-submitted model/LoRA against — real new plumbing
  across multiple surfaces, not a cheap addition.
- **The Loom's Footage tab can now import an already-rendered gallery video straight onto
  the board as real, placeable footage** — the actual gap behind GitHub issue #3, found
  after live-testing that issue's earlier "picker selection" fix
  (`docs/AUDIT_2026-07-21.md`, `owner-2026-07-23` row): that fix correctly made a rendered
  video reachable and visible through the picker, but routed every pick into Cast & Assets
  (a reusable `@tag` prompt reference), with no way to actually place an already-rendered
  clip into an Act. Footage's own "Browse library" button now imports the picked video as
  a REAL shot entry — `status:"done"`, `resultMid` set to the picked media — landing in the
  project's first act (creating one if the project has none yet) and appearing in Finished
  Shots immediately; the owner repositions it from there via each shot card's existing
  "move to…" dropdown, the same mechanism a rendered shot already uses, not new UI. The
  button is now locked to video only (Cast & Assets keeps its own separate "+ add from
  gallery," reference use case, video included) since an imported "shot" can only be a
  video. Duration comes from the catalog's own `video_duration` where present, falling back
  to a new local `ffprobe` route (`/api/loom/video-duration`, sharing `_find_local_video_file`
  and `probe_video_duration` with the existing frame-handoff route) for older rows that
  predate that column. Imported entries carry `imported:true` for provenance — no PixAI
  task backs the clip — surfaced as a small badge on the board card and the Finished-Shots
  filmstrip. Clicking the per-shot "Generate video" button on one is a safe, already-live
  no-op: live-verified against a real running server that it's `<mg-generate-drawer>`'s own
  pre-existing `_hasAnyRef` guard (static/mg-generate-drawer.js) that catches it today —
  "Pick a source image first.", no request fired, footage untouched — not the
  `generateShot`/`shotPayload().hasInput` path (that one is batch-only and unreachable for
  an imported card regardless, since `batchGenerate` already excludes `status:"done"`
  shots before ever calling it; it still carries an imported-aware message as a defensive
  fallback). Both `batchGenerate` and the standing cost estimate already exclude
  `status:"done"` shots, so an imported clip is never accidentally resubmitted or priced.
  Fail-first tested: two new pure helpers in
  `loom/src/loom-mutations.js` (`importedFootagePatch`, `landInFirstAct`,
  `loom/test/loom-mutations.test.js`), rewritten/extended source-presence coverage in
  `loom/test/loom-picker-video-import.test.js`, and `tests/test_web_pick.py` for the new
  server route.
- **`/health` now surfaces an "Uncataloged" count — on-disk media with no catalog row at
  all** (audit Tier 6, Curator #9 — the integrity job, confirmed the cheapest backlog item:
  `collection_health` already walked the disk into `on_disk_ids`; the only gap was a
  matching unconditional `catalog_ids` set, since the existing catalog query filtered to
  `filename != ''`). `uncataloged = on_disk_ids - catalog_ids`, mirroring the existing
  `missing` stat's opposite direction, and deliberately reuses `on_disk_ids`'s existing scope
  (images only; `gallery/`, `_duplicates/`, `_deleted/`, `branding/` already excluded) rather
  than widening it. Renders as a new stat tile next to "Missing files", plus — only when
  nonzero — a note pointing at the library's existing local-file importer (the gallery's
  "↑ Import" button / `--import-local`) instead of a bare, actionable-less number; no new
  reconciliation machinery was built. `catalog_ids` is intentionally the *unconditional*
  media-id set (every row, regardless of filename) so the count matches what `--import-local`
  itself would actually do — it already treats a blank-filename row's media_id as "already
  cataloged" via the same `existing_mids` check. Fail-first tested:
  `tests/test_gallery_filters.py::test_collection_health_uncataloged_is_disk_minus_catalog`,
  whose fixture is sized so the correct answer, the reverse direction, the union, and the
  intersection all land on different counts (verified against a reversed-direction mutant and
  a union mutant, both caught).

### Security

- **`moonglade_mcp.py`'s setup-instructions docstring no longer hardcodes the owner's real
  Windows username path.** `claude mcp add`'s copy-pasteable example (`C:\Users\gwilkins\...`)
  and the matching `MOONGLADE_OUT` example (`D:\Moonglade Athenaeum\...`) are now generic
  placeholders (`C:\Users\<you>\...`, `D:\path\to\...`), matching CLAUDE.md's "no real
  credentials or user-specific values in any committed file" rule.
- **The Similar modal ("more like this") no longer leaks unblurred NSFW lookalikes.**
  `/api/similar` now includes `is_nsfw` in its response, and the client sets `data-nsfw`
  on its hand-cloned cards, so Privacy Blur now covers this surface like every other one.
- **Privacy Blur now reaches every surface that shows a catalog thumbnail, closing the
  last open Tier-1 security item.** `/api/gallery-images` now projects `is_nsfw` alongside
  `/api/similar`, and it's threaded through the pick-event chain on both host paths (the
  main gallery page and the Loom) so a picked reference thumbnail knows its own NSFW state
  too. The gallery Picker, `<mg-gallery-picker>`, the Generate drawer's reference slots, and
  the Edit tab's single reference slot (found during this pass, not in the original
  citation) each gained the same `data-nsfw` + blur-on-`body.privacy-blur` treatment `.card`
  already had — previously none of the four rendered `.card`, so Privacy Blur never touched
  any of them regardless of the flag.

### Fixed

- **Orphaned jobs no longer spin in the Activity card forever** (`docs/AUDIT_2026-07-21.md`,
  `owner-2026-07-23`, reproduced against the owner's own `jobs.jsonl`: task
  `2037215124834251576` logged one `"running"` event and never got a second one, though
  the generation had actually finished on PixAI's side). Two fixes:
  - **A task-id recovery (`/api/import-task`) now closes the ORIGINAL orphaned job entry
    too**, not just the new `import-<suffix>` job it logs for the recovery action itself —
    on either success path (a fresh collect, or the "already cataloged" short-circuit).
    Previously, recovering a stuck task correctly imported the media but left the Activity
    card spinning on the orphan forever, permanently disconnected from reality.
  - **`/api/jobs` now runs an ongoing reconciliation sweep** (`resolve_orphan_jobs(...,
    min_age=JOBS_ORPHAN_SWEEP_AGE)`, same "runs opportunistically off an existing poll"
    shape as `maybe_compact_jobs` beside it) that re-checks any `generate` job stuck
    `"running"` for more than `JOBS_ORPHAN_SWEEP_AGE` (30 minutes — comfortably past any
    real single generation, including video's own 600s `--poll-timeout`, while still
    surfacing an orphan same-day rather than waiting on `JOBS_MAX_AGE`'s 24h silent
    drop-from-view) against PixAI's real task status. A job that resolves for real gets its
    true terminal event; a job whose status check itself fails (PixAI unreachable) is
    marked a new, distinct, dismissable `"stale"` state instead of being silently left
    exactly as-is or guessed into a false `done`/`failed` — the owner can always see that a
    job got stuck. The live-mirror watcher's own startup sweep is unchanged (`min_age=0`,
    checks everything once immediately). Fail-first tested:
    `tests/test_web_pick.py::test_import_task_closes_the_original_orphaned_job_entry` (+ the
    already-cataloged and dismissed-orphan variants beside it) and
    `tests/test_jobs.py::test_stale_job_reconciliation_marks_stale_when_pixai_cannot_be_reached`
    (+ the min-age-gate, real-resolve, and ts-refresh-throttle variants beside it, plus an
    end-to-end `/api/jobs` test).
- **The Loom's own Activity tracker widget no longer goes stale mid-render, and no longer
  visibly disagrees with the per-shot "RENDERING… (task …)" badge** (owner field-test
  2026-07-23, `docs/AUDIT_2026-07-21.md` owner-2026-07-23 lens — "functionally dead" tracker
  and "status mismatch" were the same root cause). `generateShot` deliberately registers each
  submission with the shared job log via `Jobs.register()` only (no second poll loop — the
  Loom's own `pollShot` already owns real completion handling), but that left the shared
  Activity tray (`static/mg-notify.js`'s `JobsCard`) with no way to learn a shot finished
  except its own independent, unsynchronized ~2.5–7s poll cycle — a second hop the gallery's
  equivalent path never has, since `Jobs.poll()` there calls `JobsCard.refresh()` the instant
  it sees a terminal phase. `pollShot`'s `tick()` now makes that same call on its own `done`
  and `failed` branches, so the tray catches up the moment the shot's own (live, working) poll
  learns the truth, instead of drifting until its own cycle happens to catch up. The per-shot
  badge itself is unchanged. Fail-first tested:
  `loom/test/loom-activity-tracker-live-update.test.js`.
- **The Multi-Reference picker no longer corrupts a shot's composed prompt just by being
  opened** (owner-filed, pinned from a frame-by-frame video review: `docs/AUDIT_2026-07-21.md`
  `owner-2026-07-23` row "Loom shot-card reference sending bugs out past 2 images"). Two
  un-synced numbering systems were both writing "@imageN" syntax: each cast asset's own
  project-global tag (assigned once, in cast-add order — a cast member added 4th is "@image4"
  forever, project-wide) vs. the shared `<mg-generate-drawer>`'s own Multi-Reference bank,
  which has no concept of that global namespace and always numbers whatever it holds
  "@image1", "@image2", ... purely by array position. The two only agreed when a shot used
  every cast member from @image1 up with no gaps; the moment it didn't, `shotText()`'s
  "Keep consistent" line could cite a real, valid-looking tag the drawer's own bank had
  never assigned to that picture at all — and opening the "Pick from your gallery" picker
  (which steals DOM focus off the drawer's prompt box, forcing a synchronous re-chipify on
  blur) was enough to let that mismatch reassign a citation onto the wrong picture, drop it
  entirely, or freeze the mangled result as a hand-edited `promptOverride` ("override
  active"). Fix: `loom-core.js`'s new `shotImageRefs()`/`positionTag()` give `shotText()`
  and `shotPayload()` one shared, per-shot positional numbering, so the composed prompt can
  never disagree with the drawer's own bank about what a given `@imageN` means. Also fixed:
  picking a 3rd/4th reference now actually persists (`pickTarget()` + a durable
  `mg-pick-request` handler) instead of vanishing the moment any other field re-triggered
  the drawer's prefill — and that same durability now covers the drawer's other two pick
  paths, which had the identical gap: i2v/flf's Start/End Frame slots (write directly into
  `c.openFrame`/`c.closeFrame`) and r2v's separate video-reference bank (new
  `pickVideoTarget()` — video refs store their media id in `c.refs`' `.source`, not
  `.mediaId`). Both were already correct at generation time (the drawer's own submit payload
  reads its live in-memory slots directly) but invisible everywhere else — Deep Focus's own
  frame/ref UI, the composed prompt — and silently wiped by the next prefill. Fail-first
  tested: `loom/test/loom-reference-picker-corruption.test.js`,
  `loom/test/loom-picker-frame-video-persistence.test.js`.
- **Opening/Closing Frame could lose their own `@imageN` slot to a cast member — the THIRD
  manifestation of the un-synced-numbering bug class the previous two entries fixed**
  (owner live-test 2026-07-23: a shot with 2 cast members and both Opening Frame + Closing
  Frame set (FLF mode) showed "OPENING FRAME @image1" / "CLOSING FRAME @image2" in both the
  shot detail popover and the Generate drawer, while the composed prompt cited @image1/
  @image3/@image4 for cast and the drawer's live Image References bank told yet a third
  story — "Greg in the cast has usurped the image ref in the generator," in the owner's own
  words). Root cause: `c.openFrame.tag`/`c.closeFrame.tag` are a SEPARATE, freely
  owner-editable piece of state (a plain text `<input>` in `FrameSlot`, `master-storyboard.
  jsx`) from a cast asset's own project-global tag — `shotImageRefs()`'s old sort ordered
  everything by raw tag TEXT, so a cast tag that happened to tie with a frame's own stored
  tag (both claiming e.g. "@image1") always won the disputed slot, because cast entries were
  pushed into the sort array before frame entries by construction. The frame's own UI kept
  statically showing the number it thought it had, while the real, live-computed number
  (what the composed prompt and the drawer's bank actually used) silently disagreed. Fix:
  Opening/Closing Frame now ALWAYS reserve the first slot(s) — `@image1`, and `@image2` when
  Closing Frame applies (FLF only) — regardless of any raw `.tag` stored on the frame or any
  cast/ref tag that collides with it; cast/refs fill in from `@image3` on. They're
  structurally load-bearing for FLF/i2v generation (not flavor, like a cast portrait), and
  the UI already presents them first, above "Other references & @tags." `shotText()`'s own
  frame-description lines ("Opening frame @imageN: ...") now read the live `positionTag()`
  too, instead of the frame's raw, independently-driftable `.tag` — and `FrameSlot`'s tag
  field in both surfaces is now a read-only display of that same live number, not a second
  independently-settable "@imageN" next to the shot's real numbering. Also closed a gap the
  reservation scheme would otherwise have made easier to hit: PixAI's real caps (6 image
  refs, 3 video refs on a reference-video generation) were never enforced anywhere in the
  submit path — `shotImageRefs()` now truncates to 6 (frames always survive the cut, since
  they sort first) and `shotPayload()` truncates `video_refs` to 3, mirroring the existing
  6-image truncation `pixai_gallery.py`'s `bulkSendVideo()`/`Gen.addVideoRefs()` already
  apply to the gallery's own bulk-send-to-video path. Follow-up to commits `2e714fd` and
  `c7aaff2` above. Fail-first tested: `loom/test/loom-reference-picker-corruption.test.js`
  (new `describe` blocks "frame/cast @imageN slot collision" and "PixAI's real caps"),
  confirmed to fail pre-fix for the diagnosed reason (a cast tag tie beats the frame's own
  claimed slot by push order; no cap truncation existed at all).
- **Generate no longer locks until the task finishes — PixAI itself runs generations in
  parallel, so every gen panel now does too** (owner field-test 2026-07-23). The lock was
  two separate mechanisms, both fixed the same way: the gallery's `runTask()` (shared by
  Generate/Edit/Enhance/Fix) and the shared `<mg-generate-drawer>` (the gallery's Video tab
  and the Loom's Deep Focus) each disabled their Go button from submit until the task's poll
  reached a terminal phase. Both now free the button the moment the **server answers the
  submit** — accepted or rejected — not when the render finishes, and each concurrent
  submission gets its own line appended into the result strip instead of one shared
  `innerHTML` a second submission would overwrite (the drawer's poll loop also moved off a
  single shared timer that a second submission used to clobber via `clearTimeout`, onto a
  per-submission timer set). The Loom's per-shot pipeline (`generateShot`/`pollShot`/
  `batchGenerate`) needed no change — it already keys generation state per shot id and fires
  polling without awaiting it, so different shots already rendered concurrently;
  `batchGenerate`'s own `todo` filter already refuses to resubmit a shot still `"wip"`. Spend
  gates (the Fix tab's `window.confirm`, the live `/api/price` check) are unchanged and still
  gate every submission. Fail-first tested: `tests/test_concurrent_generations.py`,
  `loom/test/mg-generate-drawer-concurrent.test.js`,
  `loom/test/loom-batch-generate-concurrency.test.js`.
- **Videos no longer corrupt on collect** (owner field-test 2026-07-23: two clips fine on
  PixAI's side truncated mid-play locally — byte forensics traced it to two concurrent
  `ffmpeg +faststart` remuxes interleaving writes into the SAME deterministic temp file,
  because the live-mirror watcher and a `/api/task-status` done-poll both collected the
  same finished task seconds apart). Three layers, each fail-first tested:
  - `video_faststart()` uses a **unique temp name per invocation** (uuid suffix, real
    extension kept last so ffmpeg still picks the muxer) — the load-bearing fix, and the
    only one that also covers the separate `--watch-backup` process; the swallowed
    remux-failure path now `vlog()`s instead of hiding a lost race.
  - **Single-flight collect per task id** inside the gallery process: the live-mirror
    watcher, `/api/task-status`, and `/api/import-task` share a per-task lock — the first
    entrant runs the real `collect_generation`, a concurrent entrant waits and then
    answers from the catalog without re-downloading.
  - `download()` now **verifies bytes written against `Content-Length`** (when the body
    is not content-encoded) and fails a short body through the existing retry/backoff
    path instead of promoting a truncated `.part` — closes the adjacent mid-stream-cut
    hole next to the B1 zero-byte guard (not the cause of this incident, but real).
- **Four silent-failure paths now surface real errors instead of lying about success.**
  `/api/skin` and `/api/achievements?mark=1` used to answer 200 even when the disk write
  failed; they now report the failure and the actually-active value. `/api/loom/delete`
  used to answer `{"ok": true}` on a real `OSError`, indistinguishable from "already
  gone"; it now distinguishes the two. Prompt-snippet saves and saved-view saves were both
  fire-and-forget against endpoints that can answer 200 with an error body — both now show
  a Toast on failure.
- **A transient PixAI blip on `/api/task-status` no longer bricks the poller.** It used to
  answer `phase: "failed"`, which the client treats as terminal and stops polling — even
  though the code's own comment said this exact branch should be a soft, non-terminal
  retry. Now answers `phase: "running"` so polling continues as intended.
- **`bulkSendVideo()` no longer silently drops picks past a stale cap.** It pre-sliced to
  9 images before handing off to a drawer that only holds 6; the extra 3 vanished with no
  signal. Now passes the full selection and warns how many were left out.
- **`/export-zip` no longer ships silently-untouched files with no signal.** A failed
  convert-to-format or embed-prompt step used to fail silently and ship the original
  unchanged; now collects every such case into a `_export_warnings.txt` inside the zip
  plus an `X-Export-Warnings` response header.
- **The stray root `HEAD` file, finally root-caused.** Two of `tests/test_panel.py`'s ten
  `FakeProc` ffmpeg mocks patched `subprocess.Popen` globally with no command guard;
  `create_app()`'s own `git rev-parse --short HEAD` call rode the same patched `Popen` and
  got its output written to a file literally named `HEAD` in the repo root. Both classes
  now guard on the command being `ffmpeg`. Fail-first verified: reverting the guard
  reproduces a freshly-written `HEAD` file; restoring it does not.
- Fixed a timing-flaky live-server test in `tests/test_port_preflight.py` (a fixed 0.4s
  probe timeout could occasionally lose a scheduling race under full-suite thread
  contention) and tightened three weak assertions in `tests/test_js_syntax.py`,
  `tests/test_read_only.py`, and `tests/test_web_pick.py` that couldn't actually catch
  the regressions their own docstrings described.
- Fixed a Loom bug where the shared `<mg-generate-drawer>`'s own Camera and quality
  controls rendered alongside the Loom's equivalent controls (missing `data-loom-ctx`
  attribute on the mount) — added, with a new regression test.
- Extended a font-inheritance fix (host-neutral `font-family` on toast/tray roots, shipped
  2026-07-21) to two roots it missed: the achievement celebration and the Folio of Honors
  panel, both of which fell back to the browser default on `/loom`.
- Native `<select>` styling made consistent across the Generate drawer and the
  gallery-picker's filter dropdowns (some had the custom lavender-caret treatment,
  some didn't, with no reason for the split).
- The persistent Activity FAB no longer permanently sits on top of the grid's bottom-left
  corner eating clicks — the grid now reserves clearance for it.
- Added the missing delete-view control for saved views — the server route existed, no UI
  ever called it.
- **`--generate-video`/`--reference-video` now snap their duration to an allowed length,
  matching what the Loom already did.** `--reference-video`'s default was also inconsistent
  across three places in the source (5, 15, and 15) — unified to 5, matching its i2v sibling.
- **`--suggest-prompt` now refuses a video up front** instead of hitting PixAI's image-only
  endpoint and surfacing a raw 500, matching the guard the web gallery already had.
- **The `_deleted/` quarantine is now respected by all six bulk file-tree walks, not one.**
  `cmd_organize` — the only one that actually moves/deletes files — could silently
  hard-delete or resurrect a purged file that happened to share a media_id with a live
  copy; reproduced and fixed, along with resume, the audit, `--import-local`, and
  `duplicate_groups`.
- **`--sync-artworks --with-videos`'s resume check now actually recognizes an
  already-downloaded video** instead of re-resolving it from the network on every run.
- **The Loom's frame-handoff fallback (`/api/loom/handoff`) now requires an exact media_id
  match and excludes quarantined files**, closing a path where a purged or
  substring-matching clip could get uploaded to seed the next shot.
- **A backup that fails partway through `--sync-artworks` (or loses a page mid-pagination)
  now reports it**, through the same `done_with_errors` signal `--sync`/`--download`
  already had, instead of a complete-looking "done."
- **Per-account storage (saved views, prompt snippets, Loom storyboards, toolbox presets)
  no longer collides on Windows for usernames differing only by case** ("Nel" and "nel"
  used to share one file on disk, reproduced and confirmed fixed for all four stores).
- **The Loom's board cards now show when a shot's opening frame is already continuity-linked
  to the previous shot's closing frame** — a small badge, restoring a pure-logic function
  (`frameLinked`/new `continuityLinked`) that had zero callers since the V1→V2 migration.
- **The live-mirror watcher no longer goes silently dead while still reporting itself
  healthy** (2026-07-23, `docs/AUDIT_2026-07-21.md` owner-2026-07-23 — same "Job Tracker"
  reliability thread as the orphaned-jobs fix above, a distinct root cause). Live-checked
  via the app's own `/api/watch/status` on a real running server: `connected: true,
  last_error: null`, but `last_event_at` was ~21 minutes stale despite active generations
  finishing in that window — two of three generations that night sat spinning in the
  Activity tray for 13+ minutes even though PixAI had actually finished them in under a
  minute. The WebSocket had gone silent (no error, no close frame, not even a keepalive
  ping) but nothing was watching for that shape of failure — `_watch_loop`'s reconnect/
  backoff logic only runs when `core._watch_events_async` raises, and a socket that just
  stops producing frames never raises anything on its own. Fix: `_watch_events_async`'s
  receive loop now awaits each frame with `asyncio.wait_for(ws.recv(),
  timeout=_WS_STALE_TIMEOUT)`; a lapse raises the new `WatchStaleError` (a `PixAIError`
  subclass), which lands in `_watch_loop`'s existing `except`/backoff/reconnect exactly
  like any other dropped connection — no new thread, no polling, one bound on how long a
  single `recv()` may block. `_WS_STALE_TIMEOUT` = 240s (4 minutes): comfortably past any
  real per-frame cadence (the incident's own generations finished in under a minute, and
  ordinary keepalive pings are far more frequent than that) so a healthy connection is
  never cycled just for a quiet stretch, while still decisively shorter than the ~20-minute
  gap this was built to catch — see the constant's own comment in
  `pixai_gallery_backup.py` for the full reasoning. Deliberately NOT gated on whether jobs
  are "actively running": a watcher that's been silently dead for a while can't be trusted
  to know what's actually running either, so an unconditional idle-timeout is the simpler,
  safer check. `/api/watch/status` gains two additive fields for visibility —
  `stale_reconnects` (count) and `last_stale_reconnect_at` (timestamp) — surfaced in the
  Panel's watch-status line only once nonzero; every existing reader of that endpoint is
  unaffected. Fail-first tested: `tests/test_watch.py::
  test_watch_raises_when_connection_goes_stale_despite_looking_healthy` (confirmed failing
  against pre-fix code — `AttributeError: module has no attribute '_WS_STALE_TIMEOUT'` —
  then green) plus a companion `test_watch_pings_reset_the_staleness_clock` proving a
  steady trickle of bare keepalive pings, with no real events at all, does NOT trip the
  watchdog. Out of scope, deliberately: the separate, still-unresolved bug in the
  browser's own `/api/task-status` poll that also failed to catch those two stuck jobs —
  a different mechanism, not touched here.

### Removed

- Deleted three zero-caller GUI-era wrapper functions (`run_audit`, `run_dedup`,
  `run_verify_dupes` — the removed PySide6 GUI was their only caller) and `is_lora_type()`
  (referenced nowhere). The real underlying logic is untouched.
- Deleted two orphaned CSS rules (`.gen-ce`, `.vp-chip`) with zero producers left anywhere
  in the app.
- Deleted the dead `--variant` CLI flag's whole self-referential support cluster
  (`detect_variant`, `test_variant`, `media_url`, `MEDIA_TMPL`, `VARIANT_CANDIDATES`) — the
  flag itself was already gone; this was the ~55-line machinery nothing called anymore, plus
  the module docstring's stale claim that the script "auto-detects the full-res variant."
- Deleted the unused `ARTWORK_DETAIL_HASH` config read (its live sibling `ARTWORK_LIST_HASH`
  is untouched) and the dead `generateShot` prop threaded through the Loom's `LoomV2`
  component (per-shot generation moved to `<mg-generate-drawer>` some time ago).
- A broader dead-CSS-selector sweep (every class selector in the gallery's inline
  `<style>` blocks, cross-checked for a real producer) found and removed two more:
  `#gen-drawer.dock-right` (structurally unreachable) and `#model-preview .mp-tags`
  (never populated).

### Added

- A "Contact sheet" button next to "Download collection" — the `?collection=` printable
  contact-sheet route existed with no way to reach it from the UI.

### Docs

- `docs/architecture.md`: documented the 5 shared `mg-*.js` web components as a group for
  the first time; corrected the thumbnail-cache description (short-lived + ETag, not
  immutable) and `already_downloaded()`'s real behavior.
- Fixed stale claims across `wiki/How-It-Works.md` (`--watch`/`--claims` have web
  surfaces, not CLI-only), `wiki/Generating.md` (`--suggest-prompt` caveat), and
  `wiki/Setup.md` (`cryptography` isn't in `requirements.txt`).
  `README.md`/`CONTRIBUTING.md` got several small corrections (Python 3.9+ floor, orphaned
  screenshot captions, module count).
- Added `SECURITY.md` (private vulnerability reporting is off for this repo; falls back to
  the existing email convention).
- `.gitignore` now generalizes ignored generated-file patterns to any `--out` directory
  name, not just the default `pixai_backup/` (previously only `jobs.jsonl` had this).
- `docs/curation_reference_builder.py` (a committed template script) no longer hardcodes a
  personal path — reads `CURATION_INPUT_DIR`/`CURATION_OUT_DIR` env vars instead.
- Corrected four false claims in `docs/architecture.md`'s Invariants section (one shared
  media-id matcher, checked-before-any-network-call, catalog-as-source-of-truth for
  organize, and `media_id_of()` as a single source of truth all overstated the real,
  verified behavior) and a matching false claim in `CONTRIBUTING.md`.
- Corrected two nearby code comments that named only some of the surfaces gated by the
  header's `is_local` flag, omitting the Import button (which is separately, correctly
  re-checked as LOCALHOST-tier server-side — never a real security gap, just a misleading
  comment) — and `_task_detail_query`'s docstring, which overclaimed a fallback its two
  real CLI callers don't actually get.
- Documented the video-generation model roster for the first time: all 7 engines, the real
  5/6/10/15s duration set (6s was never mentioned anywhere), per-model duration caps,
  which two models no free card ever covers, and which Shot modes are gated per model.
- `wiki/Collections.md` now documents the "Remove from «collection»" action and the
  Actions ▾ menu it lives behind.

### Fixed

- **`--rebuild-similar` no longer re-embeds quarantined or purged images.** `pixai_similar.py`'s
  `scan_dir` excluded only `gallery/` (thumbnails); it now also skips `_duplicates/` (--dedup)
  and `_deleted/` (gallery delete), matching `find_image_file`/`find_files_for_media_id`'s
  existing exclusion set (INVARIANT 6). A purged or quarantined image can no longer surface as
  a "similar" match. Fail-first tested:
  `tests/test_similar.py::test_scan_dir_excludes_quarantine_dirs`.
- **`numpy` is now a declared dependency.** `pixai_similar.py` imports it unconditionally at
  module scope, but it was missing from `requirements.txt` — a clean install could break on a
  machine where nothing else happens to pull it in transitively. Fail-first tested:
  `tests/test_requirements.py::test_numpy_is_a_declared_dependency`.
- **The Loom's corner FABs (Activity chip, help button) no longer paint over the Deep Focus
  veil.** `.lv-df-veil` renders as a DOM descendant of `.lv-overlay`, so its `z-index:450` only
  ever competed inside `.lv-overlay`'s own stacking context — at the root, the whole overlay
  was just `z-index:400`, which lost to the body-level `#jobs-fab`/`#jobs-tray` (401/402).
  `.lv-overlay` now picks up a `.lv-overlay-df` modifier class while Deep Focus is open, raising
  its own root-context z-index to 450 (Deep Focus's own intended value) — no DOM move needed.
  `loom/dist/master-storyboard.bundle.js` rebuilt to match. Regression-tested:
  `loom/test/loom-df-veil-stacking.test.js`.
- **A rejected Mode (`inferenceProfile`) on the web Generate tab no longer surfaces PixAI's raw
  GraphQL error.** Found live 2026-07-24. `inferenceProfile` is model-type-specific on PixAI's
  side (e.g. an SDXL-family model rejects `pro`/`ultra` outright, `unknown inferenceProfile
  "ultra" for model type "SDXL_MODEL"`) — the CLI's `--generate` had quietly self-healed this
  since Mode shipped (drop the param, retry once on the model's default), but the shared
  `submit_generation()` choke point every web route goes through (`/api/generate`, `/api/edit`,
  `/api/loom/generate`) had no such protection, so a web user hitting an unsupported Mode just
  got the raw rejection text. **Primary fix:** the retry now lives in `submit_generation()`
  itself (`pixai_gallery_backup.py`), so every current and future caller gets it for free;
  `run_generate` was simplified to call through it instead of duplicating the try/except (it
  still keeps its own upfront `_check_read_only()` call ahead of `_apply_kaisuuken`'s free-card
  network call — see that function's updated docstring for why). **Backstop:** `friendlyGenErr`
  (`static/mg-generate-drawer.js` + `loom/src/loom-mutations.js`, kept in parity by their
  existing test) now recognizes an `inferenceProfile` rejection and shows "That quality setting
  isn't available for this model — try Auto instead." instead of raw GraphQL text, for whatever
  the retry doesn't catch. **Separate gap closed in the same pass:** the Gallery Image tab's own
  `renderResultInto` never called `friendlyGenErr` at all (unlike the Video tab's
  `<mg-generate-drawer>`, which already did) — it now has its own local copy (a third
  hand-maintained port, same reasoning as the drawer's) and calls it, so every error on that tab
  reads as a message instead of raw JSON/GraphQL text. **Deliberately not built:** client-side
  gating of the Mode `<select>` by the selected model's supported profiles — no response
  anywhere (model-search, model-version) currently exposes that set, and building it would mean
  inventing a new capability matrix to prevent an error the retry already recovers from
  gracefully; the retry-and-succeed behavior is arguably better UX than a block (nothing to
  configure, always current). Fail-first tested: `tests/test_model_grid.py::test_submit_generation_retries_on_inferenceprofile_rejection`
  (plus two scope-guard siblings and an end-to-end `run_generate` regression test);
  `loom/test/loom-mutations.test.js` and the extended
  `loom/test/mg-generate-drawer-parity.test.js` (now checks all three `friendlyGenErr` copies,
  not just two). `wiki/Generating.md` and `wiki/Troubleshooting.md` corrected — both had just
  been updated hours earlier the same night to accurately describe the *pre-fix* gap, which
  this fix immediately made stale again.
- **Owner-only controls no longer walk a LAN session through a confirm dialog just to
  403 it.** The "↑ Import" button, "Set launcher icon" (Panel → Branding), and every
  destructive Panel Maintenance action (Organize, Dedup — apply/delete, Rebuild
  thumbnails, Restore orphans, Undo organize) all used to render for ANY logged-in
  session, local or LAN, because their visibility only checked the blanket `is_local`/
  `panel_is_local` "is this session authorized at all" flag — never the same real
  `_is_local_request()` gate their target routes (`/api/import-local`,
  `/api/branding/shortcut`, `/api/panel/run`'s destructive branch) already enforced
  server-side (`docs/AUDIT_2026-07-21.md` P3 and the reachability-lens finding under
  §5, both explicitly left as "an owner UX call, not made" — the owner made the call
  2026-07-24: gate visibility on the real check). Not a security hole (every
  underlying route was already correctly gated) — a UX fix. Import now renders behind
  a new `is_true_local` template flag (the same un-hardcoded `_is_local_request()`
  value `can_delete_cloud` already used for "Delete from PixAI"); "Set launcher icon"
  and the Maintenance tab's destructive buttons now key off the Panel's existing
  `panel_is_local` (computed since 2026-07-22, previously wired only to the Users
  tab) — destructive actions are filtered out of the `ACTIONS` payload server-side
  before it ever reaches the client, with one explanatory note replacing the
  now-empty "Changes files · asks first" row instead of silently going blank. All
  three now match the Panel Users tab's own established precedent (hide a control the
  caller can't use, backed by the real server-side gate) instead of a dead-end
  confirm-then-403. Fail-first tested:
  `tests/test_route_tiers.py::test_index_withholds_the_import_button_from_a_lan_session`
  and `::test_panel_withholds_set_launcher_icon_and_destructive_buttons_from_lan`
  (confirmed failing against pre-fix source — both controls present in a LAN
  session's rendered HTML — green after), plus their localhost-still-sees-them
  companions.

### Fixed (2026-07-24 doc/dead-code cleanup, `docs/AUDIT_2026-07-21.md`)

A batch of small, independently-verified doc/comment fixes and dead-code removals from the
audit board. Each was re-verified against current code before touching it — one finding
(`build_chat_edit_parameters`'s kaisuukenId NOTE) turned out already fixed, and the
`--open-browser` flag turned out to live in `pixai_gallery.py` (not
`pixai_gallery_backup.py` as filed) and to be a genuine, working, human-typed CLI
convenience, not dead code — left alone in both cases, documented in the audit board.

- `/api/view-presets`'s docstring no longer claims there's no delete-view UI — a Delete
  button next to the saved-view select has existed for a while, wired to the same
  pre-existing `{delete: name}` endpoint shape the docstring already anticipated.
- `tests/test_route_tiers.py`'s stale "FINDING (2026-07-19, unresolved)" comment about
  `api_server_stop`/`api_server_restart` is corrected: the owner decided 2026-07-19 they
  stay LOGIN-tier on purpose, and the routes' docstrings already say "Login required," not
  "Localhost-only" — the finding was closed, the comment just never caught up.
- `docs/architecture.md` and `wiki/How-It-Works.md`'s on-disk layout diagrams now note the
  Pixeltable semantic-search index, which lives entirely outside `out_dir` (Pixeltable's own
  default home, `~/.pixeltable`) and was undocumented in both.
- `wiki/Generating.md`'s Mode-fallback paragraph sat under the "web gallery" heading even
  though its last sentence described CLI-only behavior, reading as if the drawer had the
  CLI's auto-fallback-and-retry when it (and the Loom, which reuses the same submit path)
  does not. Moved the CLI fact to the CLI section; `wiki/Troubleshooting.md` was already
  correct.
- `config.example.json`'s auth comments corrected two false claims (AUTH_USERS is not
  "CLI only" — the web bootstrap and Control Panel's Users tab can also write it; login is
  not a blanket "gates every non-localhost request" — it's three tiers, including a small
  PUBLIC surface reachable with no session at all) and added the previously-undocumented
  `AUTH_EPOCH_SEQ` key, matching how `ARTWORK_LIST_HASH` was documented. The same
  "gates every non-localhost request" pre-universal-login phrasing, stale since the
  2026-07-19 change that removed the localhost bypass entirely, was also corrected in
  `pixai_gallery.py`'s `/login` docstring, `pixai_gallery_backup.py`'s web-accounts
  comment block, and `tests/test_web_auth.py`'s module docstring.
- `docs/curation_reference_builder.py`'s own docstring now cites
  `docs/archive/CURATION_STANDARD_2026-07-17.md`, where the file actually moved to.
- `wiki/Generating.md`'s `--suggest-prompt` caveat dropped an unsubstantiated "fails on
  sufficiently old media" guess (the endpoint is image-only, full stop — not age-limited)
  and now just says the example id is illustrative.
- `wiki/Collections.md`'s "Send to Video … up to 9" is corrected to 6, the real cap
  (`Gen.addVideoRefs()`/`bulkSendVideo()`).
- Restored, in general form, a "watch for stale duplicate checkouts on this machine"
  warning that a 2026-07-17 doc consolidation dropped from `docs/STATE.md` without ever
  restoring — the specific folder it originally named is confirmed gone, so it's now stated
  as the standing rule rather than reattached to a path that no longer exists.
- Removed a genuinely-unused local: `App()` in `loom/master-storyboard.jsx` destructured
  `generateShot` from `useGenerationPipeline()`'s return value with no remaining use, after
  an earlier fix stopped threading it into `LoomV2` as a prop.
- `static/mg-gallery-picker.js`: removed 3 of its 4 documented optional attributes
  (`show-source`, `show-upload`, `show-copy-prompt`) — each had zero callers anywhere
  except the component's own standalone dev-verification page
  (`static/mg-gallery-picker.html`, updated to match) and no automated-test coverage.
  `show-type` stays; the Loom's own mount uses it.
- `pixai_gallery_backup.py`'s `_BUCKET_PRIORITY` comment no longer implies `--organize`
  currently produces or prefers `batches/` folders — no reachable code path has been able
  to create one since the old live-organize-into-batches mode's `organize_adv_live` flag
  lost its only CLI wiring; a `batches/` folder found on disk today is legacy data only,
  still worth preferring as a keeper if one exists. (The deeper dead `organize_adv_live`
  branches inside `run_download` itself are a separate, larger follow-up, flagged
  out-of-scope for this pass.)
- `docs/STATE.md` now records why `<mg-cost-badge>`'s `compact` attribute and `mg-cost`
  event have no production consumer yet without being dead code (audit O14): both are
  declared public API of a deliberately host-agnostic component, banked for the
  not-yet-wired cost-to-finish pill and the D-12 web-component consolidation.

### Changed (2026-07-24, picker/field unification — O12, O13, L536, reclassified HIGH severity)

The three items above were separately-tracked symptoms of ONE root cause: the gallery and
the Loom each hand-rolled their own model picker, gallery/reference picker, and generate
field set, so any given fix (LoRA support, a Size slider, a field) only ever landed on
whichever surface someone happened to be touching. This pass finishes the migration that
makes that class of drift structurally impossible: both surfaces now run on the SAME
`<mg-model-picker>`/`<mg-gallery-picker>` components, and the gallery's old duplicate
implementations are deleted, not just patched around.

**L536 — the Loom's Image tab reaches full PixAI field parity.** Advanced (negative/steps/
CFG scale, plus a "using this model's tuned preset" note + reset, mirroring the gallery's
`applyModelDefaults()` exactly), all 8 aspect-ratio buttons, Size + custom W×H, Mode, Count,
Seed, High-priority (Turbo), and Prompt helper — same field names/defaults/order as the
gallery's own Generate tab. One new `buildImgGenBody()` helper (`loom/src/loom-mutations.js`)
assembles the exact `/api/generate` body from model + LoRAs + the new field state, shared by
both the debounced cost-preview badge and the real submit, so the price a user agrees to can
never drift from what's actually sent. Base-model picks now also resolve `model_type` (the
Loom never fetched this before), which incidentally closes a real dangling loose end found in
review: the LoRA↔base incompatibility warning (`loraIncompat()`) was imported into
`master-storyboard.jsx` with zero call sites since D-11 explicitly deferred it for exactly
this missing piece — it's wired now, matching the gallery's own warning chip + Go-button gate.

**O12 — the gallery's Generate tab now runs on `<mg-model-picker>`, not `#model-flyout`.**
Two lazily-mounted instances (`kind="base"`, and `kind="lora" multi market` for LoRAs) replace
the flyout's own hand-rolled search/grid/hover-preview/market UI entirely — `search()`,
`render()`, `selectCard()`, `toggleLora()`, and the card-hover debounce are deleted from
`pixai_gallery.py`, not left alongside a second, newly-unreachable copy. `<mg-model-picker>`
gained a new opt-in `market` attribute (Popular/Newest sort + the same 6 category chips the
old flyout had for LoRAs — `/api/model-search` already accepted `sort=`/`category=`, only the
client UI was missing) so the gallery's LoRA browsing loses nothing in the swap; OFF by
default, so the Loom's existing LoRA mount is untouched. Page size (`size=12` → `24`, matching
the old flyout) shipped as an earlier, safe, additive step in this same pass.

**O13 — the gallery's own picker is `<mg-gallery-picker>`, not `#pick-modal`.** The `Picker`
module is a thin mount/unmount bridge now (mirroring the Loom's existing `openPick`/
`bindGalleryPicker` pattern) instead of a second, independent PickerCore-rendering
implementation; its public contract (`open(callback, opts)` / `close()`) is unchanged, so its
four call sites (the img2img reference picker, the Edit tab's source picker, the additional-
reference slot, and `<mg-generate-drawer>`'s `mg-pick-request` bridge) needed no changes.
`show-source`/`show-upload`/`show-copy-prompt` — all three real, gallery-only features — were
restored to `<mg-gallery-picker>` (see Removed, 2026-07-24 doc/dead-code cleanup, above: a
same-night dead-code sweep had just deleted them as having "zero callers outside the dev
harness," which stopped being true the moment this migration needed them) so the swap loses
nothing; the Size slider O13 originally flagged as gallery-missing arrives for free as part of
adopting the same component the Loom already had it on.

Both migrations were live-verified against a real running server (synthetic local catalog,
real thumbnail files, no PixAI network touched): logged in through the real `/login` page,
drove the gallery's reference-image pick, the Edit-tab source pick, the video-drawer's
`mg-pick-request` bridge, a base-model pick (including its version/metadata resolve and
error-handling path), and a LoRA multi-select add/remove — all through the real DOM event
path a click would take, not just source assertions. Zero console errors throughout. Full
suites green at every step: 993 Python, 261 Loom.

Two small, deliberate, documented behavior changes from the consolidation, neither treated as
a silent regression: (1) the LoRA picker's old hard cap of 6 (`if(loras.length>=6) return;`)
is not reproduced — `<mg-model-picker>`'s own multi-select already optimistically highlights
a picked card before the host's listener ever runs, so silently refusing the add here would
leave the picker showing a card as selected that never made it into the submitted LoRA list,
which is worse than no cap; the Loom's identical mount has run uncapped since D-11 with no
issue. (2) Removing a LoRA via its chip's own × no longer force-refreshes the picker grid (the
old `search()` this relied on no longer exists) — the removed entry's card can stay visually
highlighted in the picker until the user clicks that same card again, which self-heals it
immediately; `loras` (and therefore what actually submits) is correct the instant the × is
clicked, regardless of the grid's own highlight state.

**Not done in this pass** — precise, scoped, NOT started: exposing a model/LoRA's other
version rows (`resolve_version_meta()` in `pixai_gallery_backup.py` still always takes
`rows[0]`; PixAI's own site lists releases/iterations beyond the first, confirmed live by
the owner, all on one fixed architecture — no cross-architecture switching, an earlier draft
of this session assumed otherwise and was reverted before shipping); LoRA search results
filtered or sorted by the selected base model's architecture (`model_search_rest()` already
returns each row's loose `base_model` category string, but mapping it reliably onto the
strict `modelType` enum `loraIncompat()` uses needs a live data point this offline pass
couldn't get); a `sampling_method` field (fetched by `/api/model-version`, delivered to the
client, read by neither surface — and no UI slot exists for it on either side); and any
`capabilities`-driven per-model gating (fetched, never read; what the real capability
strings mean needs a live PixAI capture, not something derivable from this checkout). See
`docs/AUDIT_2026-07-21.md`'s O12/O13/L536 rows for exact next steps on each.

### Fixed (2026-07-24, `picker-parity-round2` — O12 reopened + re-fixed: layout, Loom flyout, LoRA architecture filter, version selection, tuned-preset surfacing)

The owner live-tested the O12/O13 migration above immediately after it shipped and found it
incomplete: **"Full parity is not achieved from where I sit."** Three concrete problems, plus
the two "Not done in this pass" items from the entry directly above folded in per owner
instruction ("fold these two in now rather than deferring a third time" — no live PixAI
capture needed for either, both were already fully specified). This entry reopens O12 in
`docs/AUDIT_2026-07-21.md` with an honest account of what was a genuine verification miss
(layout, Loom presentation) versus what was an already-disclosed remainder (LoRA architecture
filtering) before re-closing it. `O13` (`<mg-gallery-picker>`, a completely different
component — the general image-reference picker) was investigated and confirmed unaffected;
see its own note in the audit doc.

**Problem 1 — the Gallery's "Models & LoRAs" panel showed ~2 rows of cards then a large dead
area.** Root cause: TWO independent height constraints fighting each other. `#model-flyout`'s
`.gen-body` was an `overflow-y:auto` scroll container, AND `<mg-model-picker>`'s own `.mg-grid`
had a hardcoded `max-height:320px` completely independent of the panel's real (often much
taller) available height — so on any flyout taller than ~380px, `.gen-body`'s genuine extra
height just sat there empty below the capped grid. Fixed in the shared component itself
(`static/mg-model-picker.js`): the element's own default changed from `display:block` to
`display:flex;flex-direction:column`, and `.mg-grid` from a fixed `max-height:320px` to
`flex:1 1 auto` with no cap — in an UNconstrained parent (the standalone verification page,
or any future plain mount) this sizes to content exactly as `display:block` did before, zero
regression there; a host that actually constrains the element's height now hands real room to
the grid, which becomes the ONE scrolling region. New host-scoped CSS hands that real height
down the chain: `#model-flyout .gen-body{overflow:hidden;display:flex;flex-direction:column;
min-height:0;}` / `#gen-picker-host{flex:1;min-height:0;...}` / `mg-model-picker{flex:1;
min-height:0;}` in `pixai_gallery.py`, scoped to `#model-flyout` only — `#gen-drawer`'s own
`.gen-body` (the main Generate form, a plain tall scrolling form) is untouched.

**Problem 2 — the Loom's Image tab rendered the model/LoRA picker CRAMMED INLINE** into the
~560px right rail: model result cards, a "hide LoRA picker" toggle sitting in the middle of
the results, then a SECOND search box, then more LoRA cards, all stacked in the narrow
column. Owner feedback: the Loom's picker was cramped and needed a flyout like the gallery's.
Fixed in `loom/master-storyboard.jsx`: both `<mg-model-picker>` mounts move out of the
tab-conditional inline flow into a new `.lv-mpick-veil` — a `position:fixed` overlay covering
the full viewport with a Models/LoRAs segment toggle (mirrors the Gallery's `#model-flyout`
presentation as closely as the Loom's own established overlay idiom allows — a centered modal
matching the Loom's existing `.sb-pick-ov`/`.lv-df-veil` pattern, since the Loom has no
per-side "dock" concept the way the Gallery's `#gen-drawer` does). The old `loraOpen` inline
show/hide boolean is gone. Both pickers lazy-mount on first open (mirrors the Gallery's
`ensurePickers()` — "only fetch on first open," not an always-mounted base+LoRA fetch on
every Loom load just because the right rail happens to be expanded on its default Video tab),
then stay mounted for the rest of the session (CSS-hidden via `display`/`.open`, never
unmounted) so a close/reopen never loses either picker's search/scroll state — placed
alongside the always-mounted `<mg-generate-drawer>` so it survives Image/Edit/Reference/Video
tab switches, not just picker-segment switches.

**Problem 3 — LoRA search showed zero architecture filtering.** Root-caused live against the
owner's real PixAI account (by the orchestrating session): `base_model` (from `category`) is
PixAI's content CATEGORY (style/pose/character/…), never architecture — a prior investigation
wrongly assumed otherwise. The real signal is `modelType`/`loraBaseModelType` on a model
version, obtainable for every search row in ONE request via the `generationModels` GraphQL
connection (confirmed live: real rows return e.g. `modelType:"MULTI_LORA",
loraBaseModelType:"SD_V1_MODEL"`). `model_search_market_gql()` (`pixai_gallery_backup.py`)
now requests `latestVersion{modelType loraBaseModelType}` and surfaces them as
`model_type`/`lora_base_model_type` — the same key names `resolve_version_meta()` already
uses, so callers don't care which search path produced a row.

New pure function `annotate_lora_compat(results, base_model_type)`: SOFT-SORTS — compatible-
or-unknown first, confirmed-mismatch last, stable within each group — and tags every row with
a `compat` ('yes'/'no'/'unknown') instead of hard-filtering. **Soft sort chosen over a hard
filter deliberately:** a hard filter would make the Popular/Newest/category market-browsing
modes strictly worse for discovery (an owner who wants to browse "what's popular" shouldn't
lose rows just because no base is picked, or see nothing at all if their chosen base happens
to be a rare architecture); soft-sort keeps every row reachable while still surfacing the
compatible ones first and flagging the rest, and reuses `is_lora_compatible()`'s own
already-shipped fail-open rule (an unknown architecture is never treated as a hard negative —
sorts with the compatible group, but is NOT badged as confirmed-compatible, which would
overclaim data the function doesn't have). `/api/model-search` applies it whenever
`kind=lora&base_type=<model_type>` is present; absent (or `kind=base`) leaves results
completely untouched.

**REST vs. GraphQL, resolved:** `model_search_rest()`'s oRPC endpoint has no equivalent
architecture field to request at all (confirmed by inspecting its full response shape) — so
LoRA search (`kind=lora`) now ALWAYS routes through the GraphQL connection, for every query,
not just the category/Newest subset that already used it. Base-model search is UNCHANGED
(REST by default, GraphQL only for category/Newest — architecture filtering is a LoRA-picker
concept only). Trade-off, stated honestly: LoRA cards now uniformly show the "leaner"
GraphQL-sourced preview (no description/refCount/official badge) instead of REST's richer
one — already true for any LoRA search that hit a category chip or Newest before this change,
now true for 100% of LoRA searches; the card template already tolerates missing fields
(hides them). "Popular" sort's true REST-side popularity ranking is lost the same way it
already was for category/Newest picks — the connection's default order stands in.

Client wiring: `<mg-model-picker>` gained an opt-in `base-type` attribute, set by the host to
the currently-selected base model's resolved `model_type` (both hosts already resolve this
for their existing post-selection `is_lora_compatible()` gate — this reuses it, not a new
resolve). Threaded into `/api/model-search` as `base_type=` and re-searches automatically
when it changes, so switching the selected base re-sorts/re-badges already-open LoRA results
live. Renders the server's `compat` tag as a small badge (`✓ compatible` / `⚠ different arch`
/ nothing for `unknown`).

**Version selection (new).** `resolve_version_meta()` always silently took `rows[0]`
("presumed latest") from `GET /generation-model/{id}/versions` and discarded every other
published release — PixAI's own site offers a version selector on model/LoRA cards, this app
had none. New `list_model_versions()` maps EVERY row through the identical per-row shape
(split out as `_version_row_to_meta()` so the two functions can never drift on what a
"version" means), labeled (`Latest`, `v2`, `v3`, … + the row's own `createdAt` date when
present) via position in the list. `/api/model-version?model_id=…&all=1` exposes it — same
ONE GET as the existing default shape, no new network surface, no N+1. A version `<select>`
now appears next to the model row in both the Gallery (`#gen-version`) and the Loom
(`.lv-versel`) whenever a model has more than one release; switching re-applies that
version's own resolved meta (model_type, tuned preset, capabilities) with no extra network
call, since the full list is already in hand. `/api/generate` now honors an explicitly-chosen
`version_id` **if and only if it's confirmed to belong to the picked model's own real version
list** (validated server-side against `list_model_versions`, never trusted blind) — this
preserves the original anti-race guarantee byte-for-byte (a stale version_id from a fast
model switch, or one belonging to a different model entirely, still safely falls back to the
newest version, exactly as before this feature existed) while finally letting a deliberate,
validated choice through. **Scope, stated honestly:** the UI ships for base-model selection
only in this pass — a per-LoRA-chip version selector is a real, disclosed, NOT-yet-built
remainder; the backend capability (`list_model_versions`, the `?all=1` route mode) is fully
general and already works for LoRA model_ids too, so adding that control later is additive UI
work, not a new backend investment.

**Tuned-preset / capabilities surfacing (new).** `resolve_version_meta()` already returns
`sampling_method` and `capabilities` on every base-model pick — `negative_prompt`/
`sampling_steps`/`cfg_scale` were ALREADY prefilled into the Advanced section (confirmed by
reading the shipped code, `pixai_gallery.py`'s `applyModelDefaults()` / the Loom's identical
`bindPicker` logic — this predates this pass), but `sampling_method` and `capabilities` were
resolved and silently thrown away in both surfaces. Both now surface: `sampling_method` as
read-only text appended to the existing "✓ using this model's tuned preset" note (e.g. "…
tuned preset (Euler a)"); `capabilities` as small read-only badges next to the model row
(`#gen-caps` / `.lv-caps`). **`sampling_method` is deliberately READ-ONLY, not a new submit
parameter:** this app never sends an explicit `samplingMethod` to `createGenerationTask`
anywhere today (PixAI picks its own default sampler; only Mode/`inferenceProfile` is
user-facing) — unlike `inferenceProfile`, which has a confirmed, tested server-rejection
retry path (`submit_generation()`), there is no confirmed-safe fallback if an arbitrary
sampler value were rejected per-model, and this pass has no live PixAI access to verify one.
Surfacing it read-only is still real progress on the owner's actual complaint ("model traits
run deep and it's all in their info cards already") without risking a silent generation
failure this pass can't safely guard against.

**Testing.** Fail-first pytest for `annotate_lora_compat` (the core pure function) — including
a genuine mutation-test pass (temporarily broke the fail-open unknown-architecture handling,
confirmed the test caught it, restored, confirmed green again) — plus `list_model_versions`,
the `model_search_market_gql` architecture-field extension, and `/api/generate`'s
validated-version-choice logic (both the honored-choice and the falls-back-to-latest-when-
invalid paths). Route-level tests for `/api/model-search`'s `base_type=` wiring and
`kind=lora`-always-GraphQL routing, and `/api/model-version?all=1`. Loom JS source-presence
tests (this repo's established pattern for `master-storyboard.jsx`/`static/*.js`, which have
no jsdom harness) for the overlay markup/lazy-mount/Escape-close behavior and the shared
component's layout CSS + `base-type` wiring. **1,057 Python tests, 301 Loom JS tests, both
green.**

**Live verification.** This worktree has no live PixAI credentials (confirmed: no
`config.json` present), so verification split two ways. (1) Layout (problems 1/2): started an
isolated local server from this exact worktree, logged in via the real bootstrap flow, and
measured the ACTUAL rendered DOM via `getBoundingClientRect()`/`getComputedStyle()` on a live
page — screenshots were unavailable in this session's Browser pane (`computer{action:
screenshot}` timed out consistently; `read_page`/`javascript_tool` worked normally), so this
substitutes exact pixel measurement, arguably stronger evidence for a layout question than a
visual check. Reproduced the ORIGINAL bug on the same live page first (temporarily reinstating
the old CSS via inline style, scoped to the one visible element only) before confirming the
fix: dead space below the grid went from **535px to 0px** in a 789px-tall panel (Gallery); the
Loom's picker panel's bounding box was measured starting at x=410 while the narrow right
rail's own bounds start at x=720 — i.e. genuinely extends outside and centers across the FULL
1280px viewport, not confined to the rail. (2) Data-dependent behavior (problems 3/4/5): no
live PixAI account to search real LoRAs against, so the network layer was mocked with
response data matching the CONFIRMED real shape from the task brief, and driven through the
REAL custom-element/React event path (dispatching genuine `mg-pick` events, not calling
internal functions directly) on both live pages: picking a base model correctly propagated
`model_type` into the LoRA picker's `base-type` attribute on both surfaces, the real
`/api/model-search` request carried `base_type=`, results rendered in the correct
compatible-first/unknown/mismatch-last order with the correct badges, the version `<select>`
populated and re-applying a non-latest version correctly cleared/updated the capabilities
note, and the overlay's lazy-mount persisted across a close/reopen with zero additional
fetches. Zero console errors on either surface (the Loom's real in-browser Babel-standalone
path, not just the `esbuild` bundle, which was also rebuilt and confirmed to compile clean).

## [2.3.0] - 2026-07-23 — More security hardening, the Folio of Honors, and LoRA support in the Loom

### Changed

- **Trophy Hall is now The Folio of Honors, with a full visual redesign.** The owner's
  pick off the standing rename shortlist, shipped alongside a redesign built from a
  finished Figma Make export — itself built partly from the legendary/feat frame
  dimensions handed off earlier the same night (confirmed byte-for-byte identical
  tier-triad colors to what the unlock celebration already shipped). The All tab now
  leads with an auto-rotating carousel showcasing the active ladder's tiers, a badge row
  to jump between all 10 ladders, and every ladder/Milestones/Masteries/Feats grouped
  under a glowing divider. Legendary and feat cards carry the same ornate 9-slice frame
  the unlock celebration always has — extended to the grid for the first time, a
  deliberate change from "toast only." The sidebar's category list now filters in place
  instead of just scrolling to a section, and Relics (skins) show all five with lock/
  active state, not just the ones you've already unlocked. The Statistics tab gained
  achieved/points/feats summary cards plus by-rarity and per-ladder-completion
  breakdowns. Ported to this app's existing vanilla JS/CSS rather than adopted as React
  (the Loom stays the only React surface); real badge art throughout, not the export's
  placeholder images. Backend gained `track`/`rung`/`rungs_total` per ladder achievement
  and a `ladders` list so the client doesn't need a second hand-maintained id→name map.

### Added

- **The Enhance sub-tab now shows its real cost before you run anything.** It was the
  one price surface that never got the `<mg-cost-badge>` treatment every other screen
  already has — click-a-tool used to price it and pop a `window.confirm()` on every
  single click. Reshaped to select-then-run, mirroring the Edit sub-tab: clicking a
  tool (from the curated shelf or the 140+ browse-all list) just selects it and shows
  its price in a persistent badge; a separate Run button fires it. The badge is now the
  only warning, same as everywhere else — no confirm dialog left in this path.

- **The Loom's Image, Edit, and Reference tabs now show their real cost before you
  generate.** These were the last three price surfaces missing an `<mg-cost-badge>`.
  Each tab gets its own badge, refreshed by a shared debounced read-only `/api/price`
  check as the model/prompt/source/references change. Unlike the Gallery's Enhance
  sub-tab above, each tab's existing `window.confirm()` at submit time is **kept, not
  removed** — that confirm dialog is this project's original fail-closed guardrail,
  built after these exact tabs used to lie about cost, so the badge is an added
  preview, not a replacement for it.

- **The Loom's Image tab can now use LoRAs.** Previously it only offered a base model —
  the Gallery's own Generate drawer has had full LoRA support (multi-select, per-item
  weight, trigger words, compatibility warnings) for a while, but the Loom's picker
  never gained it. `static/mg-model-picker.js` (the shared component both surfaces
  mount) gained an opt-in multi-select mode; single-value mode is completely
  unchanged. Each picked LoRA resolves its real generation metadata the same way the
  Gallery already does, and Generate is disabled while any LoRA is still resolving or
  failed to resolve — never silently dropped from what you asked for. Verified live
  against the real running app: pending/resolved/failed/removed states, and the
  Go-button gating, all confirmed working end to end.

  Deliberately deferred: unlike the Gallery drawer, the Loom doesn't yet warn you
  before submit if a LoRA doesn't match the base model's architecture (would need the
  Loom to additionally resolve the base model's own type, which it doesn't today).
  Functionally safe to defer — PixAI's own servers already reject a real mismatch and
  explain why — but it means one fewer heads-up than the Gallery gives you.

### Fixed

- **Error messages could leak this machine's own file paths — including your Windows
  username — to any signed-in LAN account, not just you.** A caught exception's text
  (`str(e)`) routinely embeds an absolute path on a file-not-found, permission, or
  upstream-API error, and 37 places across the web app either served that straight back
  in a JSON error or stashed it for a later request to read. An earlier attempt at this
  fix was reverted for a real flaw (a regex that stopped redacting at the first space,
  so a spaced Windows username like "John Smith" still leaked in full). This re-spin
  does literal-prefix matching instead of a regex, and both new tests are built around a
  deliberately spaced directory name to make sure that exact regression can't recur.
  Adversarially reviewed before shipping, which caught three more real gaps in the same
  pass: a relative `--out .` could have turned the fix inside-out (mangling ordinary
  punctuation in every error message instead of protecting anything); two sites built
  their error text a way the sweep's search didn't recognize; one site was missing its
  length cap. All three fixed in the same pass.

- **The CLI's `--edit-image` could submit a resolution/quality the picked model doesn't
  support.** The web Edit tab has always clamped its request to the resolved model's real
  capabilities (`clamp_edit_config`) — the CLI's own defaults (1K/medium) never ran through
  that guard, so editing with a model like Reference Pro (2K/4K only, no quality knob at
  all) could send an invalid combo straight into a credit spend. Now clamped in the same
  place the CLI already builds its edit config, so both the preview and the real submit
  are covered.

- **The last per-account split from tonight's earlier work: Toolbox presets.** Imported
  presets were still one shared file for every account, so anyone signed in could see —
  and overwrite, one import at a time — everyone else's. Same fix shape as prompt
  snippets and Loom storyboards earlier tonight: a file per account, with the old shared
  file kept as a read-only fallback for an account that hasn't saved its own yet.

- **A backup that partially failed reported itself identically to a clean one.** If some
  files failed to download after retries, the run still printed a tally but nothing
  distinguished it from success anywhere downstream — the CLI job log, the Panel's Jobs
  tray, all said "done." Exit code is unchanged by design (still 0 — a partial failure
  must not break a scheduled task over one transient blip); what's new is a real
  `done_with_errors` status that's visible and dismissable everywhere a job shows up,
  plus a much louder console notice for a bare-terminal run.

- **Signing out no longer leaves your images sitting in the browser's cache.** The
  installed/offline view caches image responses in Cache Storage, and nothing
  previously cleared that on sign-out — a shared or borrowed device could still show
  a previous account's thumbnails after that account signed out. `/logout` now serves
  a small page that deletes every cached entry client-side before continuing on to the
  login page, the same way a redirect always did, plus a visible fallback link for a
  browser that blocks the page's own script. Deliberately not hooked onto `/login`
  itself — that path has no way to tell "you're signing out" from "you're already
  signed in and just landed here by accident," which is exactly what sank an earlier
  attempt at this fix.

- **Seven tests that couldn't actually fail.** Each guarded a real, working feature with
  a check loose enough to pass even if that feature broke — a substring that also
  matched an unrelated comment, an `or` fallback that widened the match to something
  structurally different (a desktop CSS rule instead of the mobile one, one branch of
  a service worker instead of the other), or a slice that grabbed the wrong end of the
  string. Every one now checks the exact thing it claims to, and was verified by
  temporarily breaking the real feature and confirming the test actually catches it —
  the service worker's thumbnail revalidation, two Deep Focus prompt-field behaviors,
  two branding-render checks, the mobile drawer's full-width rule, and the v4.0 video
  cost warning.

- **A doc-truth-up sweep across the repo.** Route docstrings, help text, and comments that
  no longer matched what the code actually does, verified one at a time against the real
  current behavior rather than trusting the earlier audit's own wording (which was itself
  sometimes stale by the time this landed). Route tier docstrings corrected to match
  `ROUTE_TIERS` (four routes wrongly claimed Localhost/Open); the first-run bootstrap
  docstring updated to describe the real web-based flow; every remaining reference to the
  deleted PySide6 GUI removed from user-facing strings and code comments (five sites, not
  the two originally estimated), two of which kept their original reasoning rather than
  just losing the GUI comparison; `docs/architecture.md`'s on-disk layout diagram brought
  up to date (11 missing entries) and its `/api/branding` tier claim corrected;
  `docs/STATE.md`'s self-contradictions resolved (some turned out to already be fixed by
  earlier work tonight — checked rather than assumed); `CHANGELOG.md`'s own v2.2.0 entry
  and release-history maintenance note corrected against `gh release list` and
  `git merge-base`; `config.example.json` gained two real, previously-undocumented config
  overrides; README's feature table and wiki index gained the Loom, Folio of Honors, and
  Control Panel. Two real (not doc-only) gaps surfaced along the way were deliberately
  **not** fixed here and are tracked instead: `--full-meta`/`--backfill-full-meta` don't
  get the fallback resilience their own docstring claims, and a LAN-signed-in session can
  see an Import button that always 403s.

- **The model-preview tooltip "jumped" while browsing, making it hard to scan a grid.**
  Two independently-drifted copies of the hover-preview mechanism (the gallery's own
  `#model-flyout`, and the shared `<mg-model-picker>` the Loom mounts) both fired an
  instant, un-animated, freshly-repositioned popup on every single card the mouse
  passed over while scanning — not just the one you paused on. Both now wait ~130ms
  of genuine hover before opening, so a fast scan across several cards never triggers
  it at all.

- **Prompt snippets and Loom storyboards were install-wide — any signed-in account
  could read, overwrite, or delete every other account's.** Same problem saved views
  already got fixed for, just never applied here. Both are now per-account
  (`out_dir/prompt_snippets/<user>.json`, `out_dir/loom/kv/<user>/`), falling back
  read-only to the old shared file/dir for an account that hasn't saved its own copy
  yet — nothing disappears on upgrade. One accepted, documented gap: deleting a Loom
  board you inherited from the shared layer but never saved yourself doesn't stick
  (a later read still falls through to the shared copy) — narrow enough not to matter
  for how this is actually used, revisit if that changes.

- **The Folio of Honors rendered as a scrambled, overlapping mess on first ship.** `#ach-grid`
  still carried its pre-redesign CSS class, whose rule forced every direct child into a
  ~216px tiled grid column — correct for the old flat card layout, wrong for the new one,
  where every direct child is a full-width section (the carousel, the ladder row, each
  section group). Those sections were being auto-placed into narrow tiles instead of
  stacking, which is what actually showed up on screen. Fixed to a plain vertical stack;
  also removed ~30 CSS rules confirmed dead in the new render code, left behind from the old
  design and part of what caused the confusion.

- **A flaky free-card check could silently spend real credits after promising "0
  credits."** `match_kaisuuken`'s fail-soft contract (returns `None` on error) is right
  for read-only/preview callers, but `_apply_kaisuuken` — the spend-time check — used the
  same call, so a transient `/v2/kaisuuken/check` glitch was indistinguishable from
  "genuinely no free card exists," and the generation proceeded to spend credits either
  way. The spend-time check now retries once, then aborts the submission with a clear
  error instead of guessing. Covers both the CLI and the web `/api/generate`/`/api/edit`
  routes.

- **A LoRA whose version lookup failed could silently vanish from a paid generation.**
  Adding a LoRA in the Generate drawer kicks off a background lookup for its
  `version_id`; the chip showed an hourglass until it resolved. If that lookup ever
  failed, the hourglass just... stayed forever, with no distinct failure state — and
  the submit payload quietly filtered any LoRA still missing a `version_id` out of the
  request. The generation fired anyway, at full price, missing a LoRA the user believed
  was included. Now a failed lookup is tracked separately from a pending one (a
  warning icon + explanatory tooltip instead of an endless spinner), Generate is
  disabled while any added LoRA is unresolved, and the submit handler itself refuses
  to fire on an unresolved LoRA as a second guard.

- **`--generate`/`--edit-image` with `batch>1` catalogued only the composite grid,
  losing every individual image.** Both built their saved-media list by reading
  `outputs.mediaId` (the composite grid PixAI returns for any `batchSize>1` task) and
  `outputs.batchMediaIds` (null on modern tasks) directly, instead of going through
  `_task_image_media` — the helper that already correctly prefers `outputs.batch[]`,
  written for `_download_image_task`/`web_generate` but never wired into the CLI's own
  generate/edit-image runners. A 4-image batch run downloaded and catalogued exactly
  one file: the grid thumbnail, not any of the actual generations paid for. Both now
  use the same helper, and pick up each image's real per-batch seed in the process
  instead of the shared submitted one.

- **The published GitHub wiki was 4 releases stale.** README calls it "full
  documentation," but it was frozen at 2026-07-17: still told new users to
  `pip install PySide6` and run the deleted GUI, said nothing about the login wall
  v2.0.0 added to every path including localhost, and was missing three pages
  entirely (The-Loom, Control-Panel, Folio of Honors) that only ever existed in the
  repo's own `wiki/` folder. Pushed the current, fact-checked `wiki/` source to the
  live wiki (10 pages updated, 3 added). Confirmed with the owner before publishing,
  since it's a public surface outside this session's standing repo-push permission.
  Still open: whether to automate this push (a CI job on tag) so it can't silently
  drift a second time — decision D-10 in `docs/AUDIT_2026-07-21.md`.

- **A test guarding the port pre-flight's wildcard-host handling couldn't actually
  catch a regression.** `test_wildcard_bind_addresses_probe_loopback` probed a free
  port and asserted `""` — but a wildcard host (`0.0.0.0`/`::`/`""`) returns `""`
  against a free port whether or not `port_owner` rewrites it to `127.0.0.1` first,
  since a connection to a free port refuses either way. Rewritten to probe a live
  server through the wildcard host and require it to be recognized, which only
  passes if the rewrite genuinely happened.

- **A failed free-card check now says so in plain, on-theme language instead of a raw
  technical error.** "Lost to the Void — the free-card check didn't come back before
  submitting, so nothing was spent. Wait a moment and try again." Still refuses to
  guess and silently spend credits (unchanged); just says it in the app's own voice
  now, per the owner's D-1 answer, mirroring how PixAI's own site reports a similar
  random failure.

- **`--variant`, a CLI flag that did nothing, is gone.** Verified directly (not taken
  on a prior audit's word, per the owner's D-5 request): `args.variant` was parsed but
  read nowhere in the codebase — zero occurrences. The variant *auto-detection*
  machinery it was meant to override (`detect_variant`/`test_variant`, used by
  `--probe` and the normal download path) is untouched and very much alive; only the
  dead manual-override flag is removed.

- **The published wiki now syncs automatically on every release tag.**
  `.github/workflows/wiki-sync.yml` pushes `wiki/*.md` to the wiki repo whenever a `v*`
  tag lands, so it can't silently drift the way it did for 4 releases / 6 days before
  tonight's manual fix. A `workflow_dispatch` trigger lets it be smoke-tested by hand
  without waiting for the next real release.

### Removed

- **`ENHANCE_PLUGINS` and the dead `plugin=` branch of `/api/enhance`.** The Edit
  tab's Enhance UI has only ever sent `workflow_id`, never `plugin`, so the dict's
  three entries were unreachable. `hand-fix`/`face-fix` are superseded by the real,
  working box-based `/api/fix` (`submit_fixer`); `detail-fix`'s workflow is already
  reachable the normal way, through the same `workflow_id` path every other Enhance
  workflow uses.

### Resolved (2026-07-28 reconciliation — originally filed as a known issue)

- **Roast/flavor text "spicy leak" — the gate was never absent.** Both gate lines shipped
  2026-07-12 in one commit and were untouched since; the report matched the (now-fixed)
  overlap bug making two different cards' text read as one. The one real roast defect ran
  the opposite direction — the carousel never printed a roast at all — fixed 2026-07-26
  (`f5cc94b`) with a pinned test. The owner's own roast-field diff remains his step before
  final closure.

### Fixed (continued)

- **A signed-in LAN account could evict the owner's own account, and register a fresh one
  for itself.** The only guard on removing an account was "not the last one left" — nothing
  stopped a caller from removing any *other* account by name, including yours, or from
  creating a brand-new one afterward. Adding an account, and removing anyone but yourself,
  now require the request to come from the machine running the gallery; removing your own
  account still works from anywhere, since that can only affect the person doing it. The
  Panel's Users tab reflects this directly — a LAN session no longer sees an "Add user" form
  or a "Remove" button on rows that aren't its own, rather than offering a control that
  would just 403.

- **The wiki said the Generate drawer and web import were more restricted than they
  actually are.** `wiki/Generating.md` claimed the Generate drawer was localhost-only —
  it's actually reachable from any signed-in device, including over the LAN, by
  deliberate design since v2.0.0. `wiki/Backing-Up.md` claimed the ↑ Import button only
  appears for a local session — the button shows for everyone signed in; only the actual
  import is refused from a LAN device. Both now describe the real (correct) restriction
  instead of a stricter one nobody built. Five smaller wiki corrections landed alongside
  these from the same fact-check pass: `Generating.md` (the web drawer doesn't
  auto-fall-back on an unsupported Mode — only the CLI does), `Setup.md` (only the
  password is hidden when adding a web user, not the username), `Deleting.md` (the CLI's
  typed `delete` confirmation is case-insensitive, and now mentions `READ_ONLY`),
  `Trophy-Hall.md` (The Moonforge counts Generated **and** Imported pieces, not just
  Generated), `Trust-and-Safety.md` (`/logout` was missing from the list of routes
  reachable without an account), `The-Loom.md` (Deep Focus's field list was missing its
  new Prompt field), `How-It-Works.md` (the on-disk layout diagram was missing four
  real files/folders), `Control-Panel.md` (a note on what a LAN session sees instead of
  the install path), and `README.md` (the Quickstart never mentioned that first login
  doubles as account creation).

- **The Control Panel no longer shows your library's file path to other accounts on your
  network.** `/panel` stays reachable to any signed-in account — managing accounts there is
  intentionally shared, same as the rest of the Panel — but the server's own install path is
  a different kind of fact, and only you see it now.
- **A job's logged error message could be unbounded in size.** Every other place that logs an
  error already trims it; one path — a bare terminal run hitting an unexpected failure — didn't,
  so an unusually long message could be written and later served back in full. It's capped now,
  the same as everywhere else.


- **Recovering a failed task said "completed."** If PixAI itself marked a task
  failed/cancelled/rejected, every recovery path (`--dump-params`, the web gallery's
  "⬇ Import", the CLI's own `--generate`/`--generate-video`/`--edit-image` recovery)
  still said *"task completed but no media ids found"* — which reads as a Moonglade bug
  even though the credits were already spent and PixAI genuinely rejected the task. The
  message now says which of the two actually happened. `--dump-params` also prints the
  task's status now, not just what was submitted — the params alone can't tell you
  whether PixAI ever ran the task, which is usually the whole reason you're recovering it.
- **A zero-byte file left by an interrupted download used to be permanent.** Nothing would
  ever re-download it — `--update`, `--sync`, and a full re-walk all treated it as
  "already have this one" — and the gallery would serve the empty file back if a filename
  match hit it first. All three sites now check size, not just that a file exists.
  `--dedup --apply --dedup-delete` could also pick an empty file as the "keeper" and
  hard-delete the real image with no safety net; a zero-byte file can no longer enter that
  comparison at all.
- **`READ_ONLY` now actually stops every CLI path that can spend credits.** It already covered
  the web app; on the CLI, five commands — `--generate`, `--generate-video`,
  `--reference-video`, `--enhance`, `--edit-image` — built their own submit call instead of
  going through the guarded choke point, so setting `READ_ONLY` in `config.json` and running
  any of them with `--confirm` still reached PixAI. Each now refuses itself before the
  free-card check or an upload runs, not just before the final submit.
- **The gallery's Video tab stopped showing up in the Activity card.** When it moved onto
  the shared `<mg-generate-drawer>` component, it lost the two listeners every other
  create tab (Image, Edit, Fix) still has: registering the new task with the Job Tracker,
  and refreshing your credit balance once it finishes. The drawer renders its own inline
  result, which is why this went unnoticed — the generation itself worked fine, it just
  never reached the Activity card or updated your balance on completion. The Loom's own
  mount already wired this correctly; the gallery now mirrors it.

## [2.2.0] - 2026-07-21 — Security fixes, the last two video models, and a sharper Loom

### Changed

- **Every cost display in the app is now the same component.** `<mg-cost-badge>` was built and
  then mounted nowhere while four surfaces each hand-rolled their own "is this free or does it
  cost credits" line — the one surface whose entire job is stopping an accidental 27,500-credit
  click. They are now one component: the Generate drawer (shared by the gallery's Video tab and
  the Loom), and the gallery's Image and Edit tabs. What you'll notice: the gallery's
  FREE line gains the card's name, how many are left, and when it expires (matching what the
  drawer already showed); and where a failed price check used to read as a neutral "cost
  unavailable", it now says plainly, in red, that the cost couldn't be verified and generating
  may spend credits. The V4.0-full caution stays **red** — a 15s clip is ~210,000 credits, and
  the app's loudest warning was not going to get quieter as a side effect of a refactor.
  Cost changes are now announced to screen readers.

### Added

- **The shot's prompt is editable in Deep Focus.** Until now the base prompt — the text that
  keeps recomposing as you change Camera, Lighting and cast — could only be written from the
  right-hand panel. Double-click a card and it's there, between the mode row and the frames,
  in the same reading order as the panel. Editing it clears an active drawer override and says
  so, the same way the panel already does.
- **You can create a collection while importing.** The "Add to collection" dropdown gained a
  **＋ New collection…** option: name it in the box that appears and it's created as the import
  lands. Previously you had to import loose and re-collect afterwards. Leaving the name blank
  won't quietly import into nothing — it asks you to name it first.

- **Export the current filtered view to CSV, from the gallery grid.** The filtered-export
  backend already shipped (an earlier blitz taught `/export-csv` to honour the grid's `?q=&model=…`
  filter args) but had no way in — the only CSV link lived on the Control Panel and always dumped
  the whole catalog, so a filtered view could not be exported at all. The grid's active-filter bar
  now grows an **⬇ Export this view (CSV)** link that carries the live query string to
  `/export-csv`, so you download exactly the rows you're looking at. It appears only when a filter
  is active (the whole-catalog dump stays the Panel's job); the empty-filter path is byte-identical
  to before. Exporting a *selection* of specific picked images is still a separate, unbuilt item.
- **The last two video models are selectable: V2.7 (High Dynamics) and V3.0 Flash.** They had
  shipped visible-but-disabled on the theory that a submit needs a numeric top-level `modelId`,
  which we only had for five of the seven. That theory was wrong. Two free `--dump-params`
  captures off real rendered tasks both carried an **image** checkpoint's id in `modelId`, and
  three read-only price probes settled it: the two models price *differently* (~56,000 vs
  ~44,800 credits for 10s) off an *identical* `modelId`, and dropping `modelId` entirely prices
  the same. `i2vPro.model` resolves the engine; the numeric id does not. Neither model is
  card-eligible — your free cards are V4.0-specific — so the cost badge honestly reads "no free
  card" rather than pretending otherwise.
- **Per-model duration caps in the Generate drawer.** 15s is exclusive to the V4.0 pair, but the
  duration control offered 5/6/10/15 for every model. Harmless while every enabled model allowed
  15s; enabling V2.7 and V3.0 Flash would have newly exposed an unsupported 15s option at roughly
  84,000 credits with no card to cover it. Over-cap options are now disabled *and* hidden — hiding
  alone leaves an `<option>` keyboard-selectable and still submittable.

- **You can take images back out of a collection from the UI.** `/collection-remove` had existed
  for a while with **zero callers** — the whole feature was written except the way in. While a
  collection filter is active, Actions gains **“− Remove from «name»”**, which takes the selected
  items out of *that* collection (the one the grid is already showing, so there's no "remove from
  which?" ambiguity). It's a label change only: no files are deleted and nothing leaves your PixAI
  account, and the confirm says so. A banner reports how many left.
- **Three new wiki pages** — **The Loom** (acts/shots, the frame handoff, cast & assets, generating
  a shot, Deep Focus, the two different Exports), **Control Panel** (every maintenance job with its
  real label, the risk tiers, the scheduler, Advanced sync, Users, the Activity log), and
  **Trophy Hall** (the ten evolution ladders and their rungs, milestones, masteries, and how rarity
  and points actually compute). All written against the code rather than the older docs.
- **`<mg-cost-badge>`** (`static/mg-cost-badge.js` + harness) — the last unbuilt shared web
  component. Renders the credit cost of a pending generation and whether a free card covers it,
  in five states (idle · checking · free · paid · couldn't verify). Host-neutral like its siblings:
  it never fetches, the host pushes an `/api/price` response in. **Not mounted anywhere yet.**
### Changed

- **95 dead CSS rules pruned from the Loom** — the classic (V1) render tree's leftovers.
  Retiring classic deleted its components but not their styles: 84 rules in `STYLES` (the
  classic header, board grid, card slate/body, editor rows, cast chips, reel bar, the old
  hand-rolled picker grid) plus 11 pre-redesign leftovers in `V2_STYLES` styled markup nothing
  renders anymore. Removed mechanically: every class token in a deleted rule was verified
  absent from the JSX, the Flask module, every `static/*.js`, and the Loom's `src`/`test`
  trees, with dynamically-constructed class names (`"sb-tick " + status` and friends) audited
  by hand — a rule survived unless *every* selector in it was provably unmatchable. `STYLES`
  shrank 39%; shared classes the Export dialog, ImportCollection, and Deep Focus still use
  (`.sb-pick-ov`, `.sb-field`, `.sb-btn`, …) are untouched, and the served bundle was rebuilt
  in the same commit (the stale-bundle gate enforces this now).

### Fixed

- **The Activity card, chip and toasts used a different typeface on The Loom than in the
  gallery.** They set their own text size but not their own typeface, so they picked up
  whatever the surrounding page used — and the Loom's page never specified one, leaving them
  on the browser's default font. Same components, two different looks depending on where you
  opened them. They now carry their own typeface, and the Loom's page sets a baseline for
  anything else mounted alongside them.

- **The Activity card was showing internal identifiers instead of words.** Every job run from
  a terminal read "Cli" underneath it — not a word — because the row printed the internal job
  type verbatim. Terminal runs also carried raw command names as their title, so
  "generate-video" sat in the list next to real sentences, and the completion toast popped
  "generate-video — done". Sources now read Terminal / Control Panel / Generate, and terminal
  jobs are titled in words: Image generation, Video render, Library sync, Incremental update,
  Full backup.

- **Saved views belong to your account, not to the whole install.** They shipped in a single
  shared file, by analogy with the skin choice — which is right for a theme and wrong for a
  saved search, since a view's name and query say what you look for in your own library. On an
  install with more than one login, everyone could read, overwrite and delete everyone else's.
  Now one file per account. Nothing is lost on upgrade: an account with no file of its own
  still reads the old shared set until its first save.
- **The Loom's ? help button no longer covers the Generate button or the cost readout.** Making
  it visible put a fixed circle in the bottom-right — which on `/loom` is where the Generate
  drawer lives — so scrolling the drawer to the end, right before submitting, tucked the edge of
  the Generate button and the tail of the cost line underneath it. The drawer now keeps clear
  space beneath its content.

- **Saved views now follow you between devices.** The gallery's "Saved views…" presets lived in
  each browser's own localStorage, so a view saved at the desktop simply didn't exist on the
  tablet sharing the same server. They now persist server-side (`/api/view-presets` →
  `out_dir/view_presets/<account>.json`, atomic write, login tier) — the same follows-you-everywhere
  contract as the skin choice. Any legacy localStorage set is merged up automatically on first
  load (server names win ties, so two browsers migrating in sequence can't fight over whose
  stale copy sticks) and then cleared. Stored queries must be `?…` filter strings — the client
  navigates a loaded preset via `location.href = '/' + query`, where a smuggled `//host` would
  resolve protocol-relative and turn a saved view into an off-site redirect; the server refuses
  those outright. A delete verb ships server-side (tested) with no UI control yet.
- **The Loom's help button and Activity chip are visible again.** Both the `?` help FAB
  (`z-index:300`) and the Activity chip (`#jobs-fab`, `z-index:234` from the shared `mg-notify.js`)
  are body-level widgets that the Loom's opaque `.lv-overlay` (`z-index:400`) painted straight over
  — invisible and unclickable on `/loom`, though the wiki documents both as usable there. A
  Loom-scoped raise to 401/402 (in `_LOOM_SHELL`, so the gallery's own `#jobs-fab` keeps 234) floats
  them over the board while staying under every modal/celebration tier that must cover them — the
  frame picker, Sequence/Export/Import overlays (500), toasts (510), and the unlock moment (520/521).
  The help FAB's own modal was raised too (it was buried at 301). One acknowledged residual: because
  Deep Focus's veil and the nested hover-preview flyouts render *inside* the overlay's stacking atom,
  the raised corner widgets now sit over those backdrops rather than under them — cosmetic only; the
  real fix (hoisting those overlays to root level) is a deferred refactor.
- **The Loom's gallery picker no longer ties the shell for z-index.** `<mg-gallery-picker>` sat
  at z-index 400 — exactly `.lv-overlay`'s own value — so the everyday frame/cast picker painted
  above the shell by DOM order alone, which is luck, not layering. Raised to 500, the shell's
  established full-screen-modal tier: above the overlay and Deep Focus's veil, below the
  notification toasts (510) and the unlock moment (520). The same fix `.sb-pick-ov` got a day
  earlier, closing out the z-400 sibling that review had found. The gallery loads the same
  script but never mounts the element yet, so the change has exactly one live surface.
- **Escape closes the Loom's project and Export menus.** Both popovers sit behind a
  full-viewport click-catching veil, so until this the only way out was finding somewhere to
  click — the rest of the app was dead until you did. They now close on Escape exactly like
  Deep Focus always has. (Shipped in the 2026-07-21 small-wins blitz; this entry was recorded
  after the fact — the fix predates it.)
- **`tools/name_inventory.py` was silently missing the launcher — and every machine-local
  file.** Two blind spots in the tool that sizes the `pixai_* → moonglade_*` rename: it split
  `git ls-files` output on whitespace, shattering `Serve Gallery.pyw` into two nonexistent
  paths that the read-error catch then swallowed without a word — dropping the launcher, one of
  the exact files the rename must not miss (now NUL-delimited via `-z`); and it walked tracked
  files only, blind to untracked and git-ignored files. It now also counts
  untracked-but-unignored files plus an existence-guarded machine-local set
  (`.claude/launch.json` · `config.json` · `serve.txt` · `private/`), reporting those
  separately since the rename branch can't fix them — each machine has to. The offline
  image cache only refused to store *failed* responses — but a request for an image you're no
  longer signed in for isn't a failure, it's a redirect to the login page, which arrives as a
  perfectly successful 200. The login page then got stored under the image's own address. For
  thumbnails that healed itself on the next load; for full-size images it never did, because
  those are served from cache without re-checking — so they stayed broken through re-login,
  reloads and restarts, fixable only with a hard refresh. The trigger was ordinary: Sign out
  revokes every device, so signing out at the desktop while the tablet was still loading its
  grid was enough. The cache now refuses redirected responses, and its version was bumped so
  anything already holding a poisoned entry clears itself.

- **The gallery refuses to become the second server on a port.** Windows lets a new server
  bind a port that another process is *actively serving* — both then hold it, and requests land
  on whichever the OS picks. The practical effect is that you change something, reload, and read
  a stale answer with no error anywhere; it has cost this project two debugging sessions chasing
  fixes that had actually worked, in a process nobody was talking to. Startup now probes the port
  first and stops with an explanation and the command to find the offender. The launcher had this
  check all along — it just lived only in the launcher, so starting the server directly walked
  straight past it. `--allow-port-reuse` opts back in.

- **Signing out is a button press again, not something a link can do to you.** `/logout` was a
  GET with no token that revoked *every* session for your account — so a page that got you to
  follow a link, or a link-prefetcher walking the header, could sign you out on your desktop,
  phone and tablet at once. (The `<img src=".../logout">` version never worked; `SameSite=Lax`
  already stopped that. A top-level navigation is the one Lax deliberately still allows.) Now:
  the header's **Sign out** is a POST carrying the same session token the login form uses, and
  it still revokes everywhere — that's the point of it. A bare GET only clears the browser
  you're sitting at and writes nothing on the server. `scope=this-device` opts out of the
  global revoke; its *absence* means global, so a malformed request fails toward more
  revocation, never less. A bad token is a visible error, never a quiet downgrade to a
  local-only sign-out.

- **`/manifest.webmanifest` is public now, and that removes a whole class of login bug.** The
  manifest handler returns a compile-time constant — app name, start URL, two colours, an inline
  icon — so there was never anything behind the gate to protect, and the login page is itself
  public and identifies the app far more loudly than a manifest could. What gating it *did* buy
  was a self-inflicted redirect: your browser requests the manifest on its own the instant the
  login page loads, the front door answered `302 -> /login?next=/manifest.webmanifest`, and that
  incidental traffic is what used to overwrite the login form's CSRF token and produce "Your
  session expired" on every attempt. `/sw.js` deliberately stays gated — serving the worker
  script is a separate question from what the worker caches.

- **`/api/panel/status` handed maintenance-job stdout to any logged-in account.** Starting a
  destructive Panel job required loopback, and cancelling one required loopback — but *reading
  the output* was a bare route with no tier check, so a logged-in account anywhere on your
  network could poll `lines`: the maintenance subprocess's own stdout, absolute paths out of
  your install and all. Moonglade is explicitly not single-user, so that mattered. `lines` is
  now loopback-only; a LAN caller gets one line saying so. Deliberately **not** a whole-route
  localhost gate — 14 of the 20 Panel actions are non-destructive and a LAN account is allowed
  to run every one of them, so gating the route would have left them watching a progress bar
  that never moves. Two tests pin both halves: the stdout stays hidden, and job state keeps
  reaching the LAN.

- **`V3.0 Flash` submitted a model string PixAI has never had.** The drawer shipped `v3.0f`, a
  guess; the real value is `v3.0.1`, confirmed by PixAI's own task detail ("Model Used: V3.0
  Flash") against that task's captured submit. The entry had been built from the correct model's
  tags with an invented value — it would have failed on the first real submit.

### Added

- **`tools/build_roster_board.py`** — renders the achievement roster JSON into one self-contained
  HTML board for review. Read-only; it never writes the roster back.
- **A real stale-bundle gate.** `loom/dist/master-storyboard.bundle.js` is committed and served
  verbatim by `/loom?bundle=1`, but nothing forced a rebuild — edit the `.jsx`, forget
  `npm run build`, and that route quietly serves old code (exactly how a blank-page bug once
  shipped). CI now rebuilds and fails if the committed bundle differs, with a message telling you
  what to run; a pytest mirror does the same locally and restores from a snapshot so a stale bundle
  is *reported*, never silently fixed. Both layers were negative-tested by corrupting the bundle on
  purpose. The narrower hook-preamble check stays.

## [2.1.1] - 2026-07-20 — Windows poster-lock fix

### Fixed

- **A finished video no longer vanishes from the panel when its poster thumbnail hits a Windows
  file-lock.** On Windows, antivirus / the Search Indexer briefly locks a just-written file, so
  the atomic rename of the poster's `.part` temp could throw `PermissionError [WinError 32]` — and
  because that happened *before* the video row was written, the clip downloaded to `videos/` but
  was never cataloged, so the Loom/Jobs panel never showed the completed result. Two guards:
  `download()`'s rename now retries a transient lock (`_atomic_replace`, a short backoff), and
  poster-thumbnail generation is now fail-soft in both the web collect (`_download_video_task`) and
  the CLI `--sync-videos` path — a poster failure logs and moves on, and the video is always
  cataloged (a missing thumb self-heals on the next `--rebuild-thumbs` / `--sync`).

## [2.1.0] - 2026-07-20 — Web parity, gallery fixes, and the retired desktop GUI

### Added

- **Web import — bring local files into the library from the browser** (closes web/CLI parity;
  unblocks the PySide6 GUI removal). A new **↑ Import** button (owner header, next to Generate)
  opens a drop-zone modal: drop images, a folder, or a `.zip` — or browse files / browse folder.
  The preview is adaptive — a removable thumbnail list for a handful, or a capped 24-tile grid
  with a "+N more" tile for a big drop — and the cap is *only* on the preview: the whole
  selection imports. Optionally tags everything to a collection. Server route
  `POST /api/import-local` is **localhost-only** (it writes into `imported/` and shells
  thumbnails on the server's machine — the same host-filesystem trust tier as the destructive
  Panel jobs, never the broader logged-in-LAN auth), reuses the CLI's `run_import_local`
  (copy → catalog `source='local'` → thumbnail, path-dedup), and expands zips with a zip-slip
  guard. Nothing is uploaded to PixAI — this is the web twin of `--import-local`, distinct from
  the PixAI `/api/upload`. Verified end-to-end in the browser: both preview states, a real
  multi-file upload into a named collection landing as catalogued local rows on disk.
- **Convert-and-download, on the surfaces the spec named.** Every download is an export-time
  transform on a temporary copy — your archive and catalog are never changed, and a converted
  file never re-enters the catalog. Three ways to reach it: the **detail page** has a plain
  one-click Download of the original (`/full/<id>?dl=1` saves the file rather than opening it in
  a tab); a **"Download collection"** button (shown while a collection filter is active) zips the
  collection's *full* membership, resolved server-side across pages; and the bulk **selection**
  Actions → Download ZIP opens an options dialog to convert to PNG/JPEG and/or embed the prompt +
  ids. Convert is always opt-in — the default (Original, no embed) is byte-identical. Videos
  always download as-is. There is no "zip the whole catalog" path — selection or named-collection
  only.
- **The gallery's Video generator is the full-parity form now.** The main-page Video tab was a
  hand-rolled "simple mode" (9 undifferentiated image slots, a 5-model select, no video/audio
  references, no negative prompt, no channel). It now mounts the shared `<mg-generate-drawer>`
  web component — the same one the Loom uses — giving the gallery the full split (6 image + 3
  video + 1 audio references), a negative prompt, the Channel control (Normal/Enhanced), and the
  complete model roster with capability gating, over the proven `/api/loom/generate` submit
  path. The video-reference slots browse your videos; "make a video from these" feeds the new
  form directly. Negative prompt and channel thread through server-side (negative in multi-ref
  is a PixAI API limitation, not ours). Retires ~130 lines of the old hand-rolled form.
- **Web entry points for five CLI-only maintenance actions** (web parity step 1). The Control
  Panel gained buttons for `--verify-dupes` and `--rebuild-similar`, surfaced `sync-artworks` /
  `sync-videos` (labeled "(full re-walk)"), and gave the existing audit/dedup buttons their
  missing variants — `audit-full` and `dedup-delete` — each as its own whitelisted action key.
  Groundwork for retiring the desktop GUI: what the GUI could do, the web can now reach.
- **Advanced sync options in the Control Panel** (web parity step 2). A collapsed "Advanced"
  section exposes the three sync variants the incremental "Sync now" can't do: a full
  non-incremental re-walk of all history (`--full-meta`), a read-only inventory count
  (`--count`, no download), and a test pull of the N most-recent tasks (`--max N`). Each is its
  own whitelisted action key; the test-pull's N is a single integer clamped server-side to
  [1, 200], so the panel's "whitelisted argv, never an arbitrary command" guarantee holds with a
  parameter in play. All three are read/append (never destructive) and kept off the scheduler.

### Removed

- **The legacy PySide6 desktop GUI is gone.** `pixai_gui.py` and its launcher
  `Moonglade Athenaeum.pyw` are deleted, and the `PySide6` dependency dropped. The two
  surfaces going forward are the **CLI** (`pixai_gallery_backup.py`) and the **web app**
  (`pixai_gallery.py`) — every GUI business capability already had a CLI flag and usually a
  web surface (a parity matrix confirmed zero GUI-only business capability), so nothing was
  lost; the GUI's only exclusives were local conveniences (open the quarantine folder in the
  OS file manager, a recently-used-models quick-pick). The web launcher `Serve Gallery.pyw`
  and the desktop-shortcut branding feature (which targets *that* launcher, not the GUI) are
  unaffected. Docs, wiki, CI comments, and the dependency list were scrubbed to match.

### Security

- **Error text is no longer an HTML-injection seam.** Several UI sinks concatenated a
  server-side `str(e)[:200]` exception string — plus job labels and a reflected task id —
  raw into `innerHTML`. The image detail page's "Suggest prompt" error now builds a text
  node (that page has no escaper in scope); the Control Panel's job-status and import sinks
  route every dynamic value through the `escH2` escaper. Proven in a browser: a crafted
  `<img src=x onerror=…>` returned as the API error renders as literal text with the handler
  never firing, and reverting the sink to `innerHTML` makes the same payload execute — so the
  fix genuinely neutralises a live payload. (`mg-notify.js` was already clean.)

### Fixed

- **Gallery-started generation, enhance, edit, and fix were failing outright (and refunding) —
  now fixed.** A catalog `media_id` is a generation *output*; the gallery drawer passed it
  straight to PixAI as an *input*, which PixAI rejected (`invalid_media_id` /
  `invalid_reference_image_media_id`) with a full credit refund — so every image, enhance, edit,
  and fix started from the gallery failed. All four paths (`/api/generate`, `/api/enhance`,
  `/api/edit`, `/api/fix`) now resolve the catalog id to its local file and upload it through
  PixAI's free S3 handshake, so PixAI receives an id it accepts — routed through one shared
  `_input_media_id()` helper.
- **An expired session no longer hangs the app instead of sending you back to login.** Around 90
  `fetch` call sites never checked the response status, so a `401` (expired login) resolved as if
  it were data: the job poller re-polled every 3s forever with the drawer stuck on "Rendering
  under the eclipse…", and the picker showed "No images found" for a full library. A single
  same-origin fetch wrapper now catches a `401` and redirects to `/login?next=<where you were>`.
- **Three more poll loops can no longer spin forever.** The Loom's `pollImg`, the Edit/Reference
  `runGen` poll, and the Jobs tray poll (`mg-notify.js`) lacked the `POLL_CEILING_MS` guard that
  `pollShot` already had, so a task that never reached a terminal state (or a persistently failing
  request) re-polled every few seconds indefinitely with the Go button stuck disabled. They now
  stop at the ceiling and report an error/stalled state.
- **A trailing-`*` wildcard no longer empties your search.** `night*` compiled to an anchored
  `LIKE 'night%'` that matched nothing (on a real library, `sample` → 24 rows, `sampl*` → 0),
  silently blanking a working search even though the box advertises the wildcard. Every term is
  now matched as a substring, so `night*` and `night` mean the same thing and a wildcard broadens
  rather than narrows; interior wildcards (`moon*light`, `n?ght`) keep their power.
- **The Loom's Image / Edit / Reference tabs now price-check before spending, like video does.**
  The video shots already verified cost + free-card coverage via `/api/price` and confirmed any
  credit spend (failing closed on an unverifiable price); the image/edit/reference generators
  only showed a flat "a free card auto-applies; otherwise it spends credits" confirm that never
  actually checked — a shot with no covering card spent silently past an OK click. A shared
  `confirmSpend()` now routes all three through the same fail-closed gate, pricing the exact
  submit body (so the number shown is what will run). `/api/price` also resolves a bare base
  `model_id` → current version the way `/api/generate` does, so the Loom's model_id-only Image
  picker gets a real cost instead of a "couldn't verify" fallback.
- **Usernames are length-bounded.** A 300-char username pushed a live **Remove** button ~980px
  outside its card, and there was no server-side limit anywhere. New `username_problem()` caps
  at 64 characters and rejects control characters — one policy shared by the `/login` bootstrap
  form, the Panel's Add-User, and `--add-web-user` — with a hard backstop in both account
  writers so even the CLI can't persist an over-long name. The account row now truncates the
  name with the Remove button pinned, so a legacy over-long name is contained too.
- **The skin-picker confirmation no longer lingers.** "✓ skin applied suite-wide" was written to
  the status line and never cleared, so it stayed on screen — and since a locked skin card is
  inert, a later click on one left the stale success showing, reading as though it had applied.
  The confirmation now clears after a few seconds.
- **The Loom's right rail no longer shows the tab strip twice.** Image/Edit/Reference/Video was
  rendered both in the rail header and again inside the generate panel, stacking a duplicate
  whenever the rail was expanded. It now lives only in the header, matching the left rail.
- **The `Serve Gallery` launcher no longer starts a second server on a port already in use.**
  Its single-instance guard bowed out only on a `200` from `/api/ping`, but that route now
  sits behind the login gate and answers an unauthenticated probe with `401`, which `urllib`
  raises — the bare `except` swallowed it and launched a second server every time (on Windows
  `SO_REUSEADDR` lets both bind the port and fight). Every response now carries an
  `X-Moonglade` marker (including the gated `401`, which runs no view), and the launcher keys
  off that: answered-with-marker → ours, connection-refused → nothing there. The browser-open
  poller shared the same blind spot and opened ~2 minutes late; it now uses the same check.
  No auth-boundary change — `/api/ping` stays gated.

- **The login lockout no longer locks you out silently.** The 5th failed attempt set
  `locked_until` but still rendered the ordinary "Invalid username or password", so you were
  locked without being told — and the *correct* password was then refused for 15 minutes with
  no stated reason. The attempt itself is unchanged (five real tries); only the message now
  tells you what happened. `_login_try_acquire`'s own docstring already promised to report a
  lockout that "was just now triggered".
- **The Jobs card no longer strands a job at "running" forever.** Two independent defects, both
  found by diagnosing one real stuck enhance:
  - `resolve_orphan_jobs` compares its `status_fn` return against `("done","failed")`, but the
    web caller passed `generation_status(...)` — which returns a *dict* — straight through. The
    comparison never matched, so **the orphan reaper resolved nothing on every run** while
    returning 0 and looking healthy. The unit tests stubbed `status_fn` with the documented
    string, so they honoured a contract the only real caller broke.
  - A task PixAI reports `done` whose outputs carry no media is terminal, but it fell into
    `/api/task-status`'s catch-all `except`, which deliberately withholds a terminal event so a
    transient 5xx cannot brick the card with a false failure. New `EmptyOutputsError`
    (subclassing `PixAIError`, so existing handlers are unaffected) separates the two.
- **Contrast and clipping, all measured in-browser rather than by eye:** the Loom's only exit
  ("← Gallery") rendered as an unstyled browser link at **1.69:1** because `.lv-top` styled only
  `button`/`label` and the control is an `<a>` — now **10.73:1**; locked skin cards used
  `opacity:.5`, dropping their description to 2.57:1 and the "locked" label to **1.88:1** (under
  even the large-text floor) — now `.82` with the label off `--overlay0`, measuring 9.00 / 4.77
  / 4.77; and the month filter was 64px against a 69px intrinsic width, so "Mon" collided with
  the native arrow and read "Mo|".
- **Native controls follow the theme.** `accent-color` was set on three individual controls, so
  everything else fell back to the browser's accent — bright blue on Windows Chrome. Declared
  once on `:root` (inherited, so a skin retinting `--accent` retints them free), plus
  `color-scheme: dark`, which is what actually stops *unchecked* boxes keeping white OS chrome
  over artwork. A grid checkbox that pinned `--lavender` now uses `--accent`, so it no longer
  drifts off-skin.
- **The saved-schedule confirmation matches the dropdown.** Picking "1 week" confirmed "every
  168h"; the status now reads the label back off the `<option>` rather than re-formatting the
  number, so the two cannot disagree again.

## [2.0.0] - 2026-07-19 — Multi-account auth, Loom V2, and the Trophy Hall

The first master update since 2026-07-07, carrying 179 commits: the Loom V2 rebuild, the
achievement system and Trophy Hall, the web creation suite, LICENSE/CI/community bucket, a
large docs consolidation, and a real multi-account authentication stack.

### ⚠ BREAKING

- **The gallery now requires a login on every path, including localhost.** Previously any
  request from the machine running the server was trusted implicitly; that bypass is gone, by
  explicit design decision — login is required from `127.0.0.1` exactly as it is from a LAN
  address. **On first run after upgrading, open the gallery locally and the login page will
  offer to create the first account.** That form appears *only* for a loopback request while
  zero accounts exist, so a LAN device can never claim the first account. Afterwards, sign in
  from any device. `--add-web-user` still exists as a recovery path but is no longer the
  primary one.
- **Password policy raised from 4 to 8 characters**, with a weak-password blocklist (repeated
  characters, sequential runs, common passwords). Applies at account *creation* only —
  existing accounts keep working and are not forced to rotate.
- **Classic Loom (V1) has been retired.** `/loom` opens straight into the V2 shell; the `v2`
  toggle and the `CardView`/`CardEditor` components are gone. There is one render tree now.
- **Destructive Control Panel actions and `/api/setup/save-key` are localhost-only.** A
  logged-in LAN session can browse and generate, but cannot organize/dedup, cancel a running
  job, edit the schedule, or overwrite the API key. `/api/server/stop` and `/restart` remain
  open to any logged-in session, deliberately.

### Known issues in this release

- **The `Serve Gallery` launcher's single-instance probe is broken.** It probes `/api/ping`
  unauthenticated to detect an already-running server; that route is now gated and answers
  401, so the probe fails and the launcher can start a *second* server on the same port.
  Observed for real during development. Fix pending — treat 401 as "ours, already running".
- **Service-worker registration fails on the login page.** `/sw.js` is gated, so a signed-out
  page gets a redirect and Chrome refuses to register a redirected worker script. It registers
  normally on the next navigation after signing in; the offline cache simply arms late.
- **`/logout` is a plain GET with no CSRF token** and revokes every session for that account on
  every device, so a hostile page can force-sign-you-out. Denial of convenience only — no data
  exposure — but tracked.

### Changed
- **Web-login password policy raised from 4 to 8 characters, with a weak-password blocklist**
  (2026-07-19, `pixai_gallery_backup.py`, `pixai_gallery.py`, `tests/`). The old rule advertised
  a 4-character minimum on a LAN-reachable app in a public repo — owner's call: "everyone is
  just gonna use 1111." New policy lives in one place, `core.password_problem()`, called by all
  three paths that can create an account (the `/login` first-run form, the Panel's Users tab, and
  the `--add-web-user` CLI recovery flag) — the previous rule was written out separately in two
  of them, so tightening it in one would have silently left the other weak. Deliberately shaped
  after NIST SP 800-63B: **length is the control, composition rules are not enforced** (forcing
  a symbol measurably pushes people toward `P@ssw0rd1` rather than toward entropy). What is
  rejected beyond length: one repeated character (`11111111`), a single ascending/descending run
  (`12345678`, `abcdefgh`), and a small common-password list, all case-insensitive. The low-level
  `add_or_update_web_user()` primitive is deliberately left unvalidated — policy belongs at the
  three human entry points, not the storage helper. Existing accounts are unaffected (the rule
  applies at creation, not at verification). 10 new tests, including the parametrized weak-password
  matrix and a guard that the policy is genuinely shared rather than re-duplicated. Also fixed a
  test that would have silently stopped testing what it claimed: the CLI mismatch test used a
  password that now trips the policy check first, so it would still have passed — for the wrong
  reason.

### Fixed
- **Four user-facing copy defects on the auth surface, two of them factually wrong**
  (2026-07-19, `pixai_gallery.py`). Found by a `/ux-copy` review pass. (1) `/login`'s sign-in
  state said *"Sign in to open this gallery from another device"* — false since the localhost
  bypass was removed, because the owner at the server keyboard now sees that exact line; now
  *"Sign in to open the Athenaeum."* (2) The zero-accounts message shown to LAN devices said to
  ask the owner to *"sign in from the machine itself"* — the wrong action, since there is no
  account to sign into; the owner must **create** the first one. (3) The same condition produced
  two different instructions — `/login` said *"session expired, please try again"* (advice that
  cannot work; the user already did) while the Users endpoints said *"refresh the page"*; both
  now say *"Your session expired. Reload the page and try again."* (4) The remove-account confirm
  warned *"This cannot be undone"*, which is both untrue (re-add the account) and less useful
  than the real consequence: it now says the person will be signed out on every device
  immediately, which is what session-epoch revocation actually does. Also replaced the ASCII `--`
  em-dash stand-ins with `&mdash;` in the two rendered strings that carried them.
- **The entire Control Panel's JS silently failed to parse, breaking everything on the page at
  once: no skins in the Skins grid, and clicking the Users tab did nothing** (2026-07-19,
  `pixai_gallery.py`, `tests/test_js_syntax.py`). Owner report: "All the skins are gone from the
  panel. Clicking the users tab does nothing." Root cause: `removeUser()`'s confirm-dialog string
  had a single-escaped `\n\n` instead of the double-escaped `\\n\\n` every other `confirm()` call in
  this file correctly uses — since the whole page is a Python triple-quoted string (not a raw
  string), Python's own lexer collapsed that `\n` into a real newline byte at *module load time*,
  before Jinja or the browser ever touched it. A JS single-quoted string literal can't contain a
  literal, un-escaped newline, so the browser's parser hit an unterminated string and refused to
  parse the *entire* `<script>` block — not just `removeUser()`. Every function it defines
  (`setPanelTab`, `loadSkins`, `renderJobs`, `loadAcct`, `loadBrand`, ...) silently never existed,
  and the tab buttons' inline `onclick` handlers failed with a swallowed `ReferenceError`. Pinned
  the exact line with `node --check` against the live-rendered page. One-character-class fix
  (`\n\n` → `\\n\\n`). The regression-guard test that exists precisely for this bug class
  (`tests/test_js_syntax.py`, Node-syntax-checks every embedded `<script>` block) never actually
  covered `/panel` — its parametrized path list predates the Users tab. Added `/panel` and `/login`
  to it so this class of bug can't silently ship again.
- **First-account creation on `/login` was completely broken: "Your session expired" on every
  attempt, surviving a cookie clear and a full server restart** (2026-07-19, `pixai_gallery.py`,
  `tests/test_web_auth.py`). Root cause: `_enforce_front_door()` redirects every unauthenticated
  request to `/login?next=<path>` — including background requests a browser fires on its own the
  instant the page loads (`favicon.ico`, `sw.js`, `manifest.webmanifest`, `/branding/*` images
  before that route went public, above). Each one is a real GET that lands on `login()`'s own GET
  branch, which used to unconditionally mint a fresh `session["csrf"]` on every single GET —
  silently orphaning the token already baked into the hidden input of whichever real, visible
  create-account/sign-in form the human had open, before they ever clicked submit. Reproduced
  deterministically via `fetch()`: load `/login`, let one incidental GET land, submit the
  *original* token — rejected, every time, which is exactly why clearing cookies or restarting the
  server never helped (the race re-fires on the very next page load, since a real browser tab
  always fires several of these background requests automatically). Fixed by only rotating the
  token unconditionally on a POST that falls through to an error (a consumed/bad token must never
  be resubmittable — unchanged); a GET now reuses the session's existing token via
  `session.setdefault("csrf", ...)`, only minting one the first time a session has none. Adversarially
  reviewed (Workflow tool, 4 independent passes): confirmed no other route has the same
  rotate-on-GET anti-pattern (`/panel` already used `setdefault`; `_check_panel_csrf` never writes
  the token at all), and confirmed the change introduces no new fixation/replay risk — the token
  was always session-scoped by design, "always mint fresh on GET" was never a deliberate security
  control, just the accidental cause of this bug. Two regression tests added
  (`test_incidental_get_does_not_invalidate_pending_csrf_token`,
  `test_failed_post_still_rotates_csrf_token`).
- **The new `/login` page didn't visually match its locked mock (`static/_mockup_login_panel.html`)
  in four separate, sequential ways** (2026-07-19, `pixai_gallery.py`, `tests/test_web_auth.py`).
  (1) Inputs had zero styling beyond `width:100%` — bare browser-default text fields on a dark
  page — fixed with real `--mantle` background/`--surface1` border/focus-ring CSS
  (`b03426f`). (2) `.login-card` itself had no background, border, radius, or shadow at all (just
  plain text floating on the page), and `.login-wrap` used `min-height:78vh` instead of the full
  viewport, pushing the card up off-center — fixed with the frosted-card treatment from the mock
  (`surface0`/`surface1` `color-mix`, 14px radius, real shadow) and a full-viewport centered wrap
  (`6578cbb`). (3) The shared brand mark's logo `<img>` (`/branding/logo.png`) was silently
  reduced to its bare "M" fallback on `/login` specifically: the front-door gate's allowlist never
  included `/branding/`, so an unauthenticated request for the image got a 302-to-`/login` instead
  of the PNG, tripped the image's own `onerror="this.remove()"`, and quietly dropped the real logo
  — invisible in the server logs unless you were watching for it. Fixed by adding `/branding/` back
  to `_enforce_front_door()`'s public allowlist (`_PUBLIC_PREFIXES`) — it's static cosmetic art
  (logo/marks/mascots) with path traversal already rejected in `branding()`, not gallery content, so
  it carries the same public trust tier as `/login` itself; a missing file still 404s, it just no
  longer redirects first. Regression test added (`test_branding_stays_public_unauthenticated`, both
  LAN and localhost) alongside removing `/branding/does-not-exist.png` from the "must be gated"
  parametrized list it used to sit in. (4) The "Moonglade Athenaeum" wordmark had no font styling of
  its own (not inside a `<header>`, so `header h1`'s rule never applied) and rendered as a plain
  bold browser-default sans H1, instead of the mock's deliberate editorial serif treatment —
  `Georgia,'Times New Roman',serif`, weight 400, 22px, `.04em` letter-spacing, plus an uppercase
  `.12em`-tracked tagline. Both are standard system serifs, no webfont needed. Scoped to
  `.login-card .brand-txt h1`/`.login-card .tagline` rather than editing the shared `.tagline` class
  every other page's header also uses. All four were only caught by live-rendering the page and
  comparing computed styles against the mock, never by reading the template.

### Added
- **Web-based first-account bootstrap + a Users tab on the Panel: no more CLI-only account
  creation** (2026-07-19, `pixai_gallery.py`, `tests/test_web_auth.py`,
  `tests/test_panel_users.py`). Owner directive, in reaction to the localhost-bypass removal
  just below making `--add-web-user` briefly the ONLY way into a fresh clone: no CLI-first
  login; the login screen designed in Figma is the front door. Design source:
  `static/_mockup_login_panel.html` (also published as a Claude Artifact) -- its
  FieldSet/SubmitButton/ErrorLine components and two login states (normal / first-run) are now
  server-rendered in `LOGIN_HTML` instead of being a client-side mock, using this app's existing
  `.setup-step`/`.setup-row`/`.btn`/`.btn-primary` classes rather than a second style system.
  `/login`'s old CLI-pointing banner is gone entirely, replaced by three real states: (1) accounts
  exist -> the ordinary two-field sign-in form, unchanged; (2) zero accounts AND the request is
  from the machine the server itself runs on (`_is_local_request()`) -> the SAME form doubles as
  an account-creation form (username/password/confirm, a hidden `mode=create` field) that
  validates like the mock (non-empty username, password >= 4 chars, confirm match), creates the
  account via the existing `add_or_update_web_user()`, and signs the new owner in immediately via
  a new shared `_establish_session()` helper (factored out of the normal-login success path so
  both routes set up a session identically); (3) zero accounts AND the request is from a LAN
  address -> a plain "No account has been set up yet. Ask whoever runs this server to sign in
  from the machine itself first." message, no form, no CLI mention. `bootstrap_mode` (`no_accounts
  and is_local`, recomputed fresh every request) is the REAL race-condition guard, not just the
  template branch that hides the form: a hand-crafted `mode=create` POST from a LAN address is
  refused server-side even though it can carry a technically-valid CSRF token for its own session
  (a LAN device can legitimately GET `/login` and receive one) -- confirmed by a regression test
  that does exactly that. Same CSRF-token + per-IP rate-limiter infrastructure `/login` already
  had is reused as-is for the bootstrap path, not reimplemented.

  The Control Panel (`/panel`) gained a **Users tab** alongside the existing Maintenance content
  (now wrapped, unchanged, in its own tab pane) via a `.htab`/`.hall-tabs` tab bar matching the
  Trophy Hall's Summary/All/Statistics tabs (copied as plain CSS rather than loading
  `static/mg-notify.js` on this page, which would also drag in the Jobs tray/Achievement modals
  this page doesn't use). Lists accounts (`list_web_users()`, usernames only); an Add User form
  (mirroring the mock's validation, plus a "that username already exists" check so it can never
  silently overwrite a stranger's password -- `add_or_update_web_user()`'s update-or-add semantics
  stay reserved for the CLI recovery case) posts to new `/api/users/add`; each row's Remove button
  posts to new `/api/users/remove`, confirmed via the same native `confirm()` dialog the Panel's
  own Run-job/Stop-job buttons already use (not a new inline-confirm UI). Both endpoints require
  nothing beyond the existing front-door login (every account has equal trust in this app's model
  -- no admin tier was invented) and check the same session-based CSRF token pattern via a new
  `_check_panel_csrf()` helper. `/api/users/remove` refuses to remove the last remaining account
  (a real self-lockout risk -- zero accounts re-triggers the local-only bootstrap state and locks
  out every remote device until someone bootstraps a new one from the server machine). Usernames
  are rendered via `data-username` attributes and read back client-side with
  `element.closest('.u-row')` rather than being templated into inline `onclick="fn('...')"`
  strings -- an early draft did the latter and, despite HTML-escaping, was a JS-string-breakout/
  stored-injection risk for any username containing a quote or backslash; fixed before it shipped.
  The pre-existing `--add-web-user`/`--remove-web-user`/`--list-web-users` CLI flags are
  untouched and remain a valid recovery path (e.g. resetting access if the web form is somehow
  unreachable) -- just no longer the only path, and no longer advertised as the primary one.
  `tests/test_web_auth.py`'s old CLI-banner assertions were rewritten for the new bootstrap
  states; new tests cover the local-vs-LAN split, the direct-POST race guard, end-to-end bootstrap
  login, mock-parity validation, and a missing-field POST that must not crash. New
  `tests/test_panel_users.py` covers the Users tab end-to-end (list, add, duplicate-name refusal,
  CSRF enforcement on both endpoints, last-account refusal, 404 on an unknown username, front-door
  gating). Full suite green (669 tests).
- **Universal login required: the localhost bypass is gone** (2026-07-19, `pixai_gallery.py`).
  Owner directive: "I would expect to require login via any path with this new setup whether
  localhost hostname or IP." `_is_authorized_request()` -- the canonical gate the front-door hook
  and every owner-level surface below call -- no longer short-circuits true for a request from
  `127.0.0.1`/`::1`/`localhost`; a valid logged-in session is now the ONLY way in, from any
  address, including the machine the server itself runs on. `_is_local_request()` still exists
  and is still called, but now ONLY as an independent, STRICTER, additional requirement on the
  couple of routes that must never run for a remote session even when logged in
  (`/api/branding/shortcut`, destructive Panel actions -- see those entries below). A fresh
  clone/install therefore has no way in at all until an account exists, so `/login` now detects
  the zero-`AUTH_USERS` case (a fresh, uncached read of `list_web_users()`) and renders first-run
  guidance above the sign-in form -- run `python pixai_gallery_backup.py --add-web-user` on the
  server machine, then sign in -- so a confused first-time visitor sees why the form in front of
  them can't succeed yet. Account creation stays deliberately CLI-only; `list_web_users()` returns
  usernames only, never hashes, so the guidance can't leak anything.

  **Adversarial review of this exact change** (2026-07-19) found one confirmed regression that
  predates this pass but is exposed by it: `POST /delete-tasks-bulk` (irreversibly deletes tasks
  from the owner's real PixAI cloud account) had lost its own `_is_local_request()` re-check
  during the earlier LAN-auth conversion (`0fd8cee`) and was relying solely on the front door --
  meaning any logged-in LAN account, not just the owner at the keyboard, could trigger it once
  this pass made LAN logins reachable everywhere. Restored the check (same trust tier as
  `/api/branding/shortcut` and destructive Panel actions); the "Delete from PixAI" bulk-action
  button is now also hidden server-side for non-local sessions (new `can_delete_cloud` template
  flag, computed from a real `_is_local_request()`, not the always-true `is_local` the header nav
  uses) instead of rendering unconditionally for anyone who can reach the page. New regression
  test `tests/test_purge.py::test_bulk_delete_cloud_refuses_authenticated_lan_session` (logs in
  from a LAN address, asserts refusal + nothing fired/deleted, then confirms the same account
  still works from localhost) -- the pre-existing `test_bulk_delete_cloud_is_localhost_only` only
  ever exercised an *unauthenticated* remote client, so it was satisfied by the front door alone
  regardless of whether this route's own gate existed, which is exactly why the regression shipped
  unnoticed. Two stale docstrings/comments that still described localhost as an alternate path
  into `_is_authorized_request()` (`_enforce_front_door()`'s docstring and a template comment above
  the header nav) were corrected to match. Full suite green (653 tests).
- **Default-deny "front door": one global gate replaces 43 scattered per-route checks,
  and closes every route that had never had one** (2026-07-19, `pixai_gallery.py`). The
  LAN-auth work above converted existing `_is_local_request()` checks to the broader
  `_is_authorized_request()`, but a route was only ever gated if someone remembered to add
  the check when writing it -- exactly the model the owner rejected ("Gate delete and all
  critical functions behind login. It should just have a front door login screen in
  general for LAN access"). New `app.before_request`-registered `_enforce_front_door()` now
  runs `_is_authorized_request()` for EVERY request by default; the allowlist is just
  `/login` and `/logout` (LOGIN_HTML is fully inline CSS off `BASE_HTML`/`DESIGN_TOKENS_CSS`
  with no `/static/` dependency, so nothing else needs to be exempted). An unauthorized
  request gets a JSON `401 {"error": "authentication required"}` for `/api/*` (plus the two
  legacy non-`/api/` JSON routes, `/rate/<id>` and `/edit-prompt/<id>`), or a redirect to
  `/login?next=<path>` (via the existing `_safe_next()` open-redirect guard) for everything
  else. This closes every route a prior adversarial review found with **zero** auth check at
  all: `/`, `/image/<id>`, `/delete/<id>`, `/delete-bulk`, `/rate/<id>`, `/edit-prompt/<id>`,
  `/collection-add`, `/collection-remove`, `/bulk-replace-prompt`, `/panel`, `/duplicates`,
  `/health`, `/contact-sheet`, `/export-zip`, `/manifest.webmanifest`, `/sw.js`, the raw asset
  routes (`/thumbs/`, `/img/`, `/video-file/`, `/full/`, `/branding/`, `/badge-thumb/`), and
  `/api/gallery-images`, `/api/similar`, `/api/collections`, `/api/contests`,
  `/api/achievements`, `/api/skin`, `/api/ach-event`, `/api/your-art`,
  `/api/loom/export-status`, `/api/loom/export-file`, `/api/ping` -- the exact gap flagged as
  "pending an explicit owner decision" in the hardening entry below, now resolved by making
  login required everywhere rather than picking which of those stayed open.
  All 43 individual `if not _is_authorized_request(): ...` blocks were deleted as dead code
  now that the hook runs first for every request; `/api/branding/shortcut` is the one
  exception, kept gated on `_is_local_request()` specifically (layered underneath the global
  hook) since it shells out to the SERVER machine's own PowerShell/COM -- a categorically
  different trust tier than "browse the library" or "spend the owner's credits" that a LAN
  login is meant to unlock. `index()`'s `needs_key`/`catalog_empty`/`is_local` template flags
  and `/api/your-art`'s enrichment branch dropped their now-always-true
  `_is_authorized_request()` conjuncts, since reaching those lines at all now guarantees it;
  the "read-only LAN view" UI tier they used to gate is retired along with the last route
  that could show it to someone unauthenticated. `tests/test_web_auth.py` gained a
  parametrized regression suite (one case per previously-ungated route, denied from a LAN
  address + confirmed still working from localhost) plus `tests/test_web_pick.py` and
  `tests/test_purge.py` updates for routes whose real behavior changed (login-gated instead
  of silently open, or a login redirect instead of an in-app error banner); every other
  existing test that asserted the OLD per-route 403 was updated to the new global-hook 401.
  Full suite green (646 tests).

- **Real session-based web login, gating every non-localhost request** (2026-07-19,
  `pixai_gallery.py` + `pixai_gallery_backup.py`). The gallery is public code with real external
  users running their own instances -- LAN "read-only browsing" was never meant to mean
  "any-network-device browsing" once a mobile route lands, so this adds proper auth ahead of
  that. `config.json` gains `AUTH_SECRET_KEY` (generated once via `secrets.token_hex(32)`,
  persisted so sessions survive a restart) and `AUTH_USERS` (a list of
  `{username, password_hash}`, hashed with `werkzeug.security` -- scrypt as of modern werkzeug,
  timing-safe compare). Account lifecycle is CLI-only, by design: `--add-web-user` (interactive,
  `getpass` -- password never echoed/printed), `--remove-web-user <username>`,
  `--list-web-users` (usernames only, never hashes). No account ever exists by default -- an
  empty `AUTH_USERS` makes LAN login impossible until one is added.
  New `/login` (GET renders a themed form reusing `DESIGN_TOKENS_CSS`; POST verifies a
  session-bound CSRF token via `secrets.compare_digest`, then credentials) and `/logout`.
  Failed logins always show the same generic "Invalid username or password" regardless of which
  field was wrong. An in-memory per-IP counter locks out 15 minutes after 5 failures in 5
  minutes (documented as single-process-only -- resets on restart, doesn't share state across
  gunicorn/uwsgi workers). Session cookie is `HttpOnly` + `SameSite=Lax`; `Secure` stays off on
  purpose (this app is typically plain-HTTP LAN, not HTTPS -- a documented, accepted tradeoff,
  not an oversight). New canonical gate `_is_authorized_request()` = local request OR a logged-in
  session; every genuine `_is_local_request()` access-control site (44 of them, across the panel,
  generation surface, The Loom, snippets/presets, branding writes, jobs, account/claims, etc.)
  now uses it instead, preserving each route's existing response contract (JSON API routes still
  return their same JSON 401/403 shape; the two real HTML page routes, `/export-csv` and
  `/loom`, now redirect to `/login?next=...` instead of a bare 403 so browser navigation works).
  Four purely-informational uses (`needs_key`/`catalog_empty`/the `is_local` template flag, and
  `/api/your-art`'s live-views enrichment) were deliberately broadened to the same rule too, so
  an authenticated remote session gets the identical experience a local owner already had,
  instead of the UI silently hiding controls whose endpoints now accept that session. A handful
  of pre-existing routes with **no** `_is_local_request()` gate at all (`/`, `/image/<id>`,
  `/panel`, `/delete/<id>`, `/delete-bulk`, `/duplicates`, `/api/gallery-images`,
  `/api/contests`, `/api/achievements`) were left untouched -- out of this pass's explicit scope
  (converting existing gates, not inventing new ones on routes that never had one) and flagged
  as a known gap for a deliberate follow-up decision, since two of those (`/delete/<id>`,
  `/delete-bulk`) delete local backup files with no gate at all today. New
  `tests/test_web_auth.py` (21 tests): login success/failure/CSRF/rate-limit(+clear-on-success),
  the gate itself (local/LAN/authenticated-LAN), account CRUD + hashing, and the CLI flags. Full
  suite green (586 tests). `config.example.json` documents the two new fields with placeholders.
- **LAN-auth security hardening, from three independent adversarial reviews** (2026-07-19,
  `pixai_gallery.py` + `pixai_gallery_backup.py`), fixing three confirmed gaps in the pass above:
  - **Session revocation.** The plain Flask session is a stateless, client-side signed cookie --
    there was nothing server-side to revoke, so a cookie captured off plain-HTTP LAN traffic (the
    documented, accepted tradeoff of `SESSION_COOKIE_SECURE=False`) kept full account access
    after the real user signed out, and even after `--remove-web-user` deleted their account
    outright. AUTH_USERS entries now carry a `sess_epoch`; a session embeds the epoch current at
    login and `_is_authorized_request()` re-validates it (and that the account still exists) on
    every request. `/logout` bumps the epoch before clearing its own session, so signing out
    revokes every outstanding cookie for that identity, not just the browser that clicked it;
    removing an account or changing its password does the same. Exploit-confirmed via a real
    two-client PoC (a "stolen cookie" client kept 200ing after the victim's own logout) before the
    fix, 403 after -- see `tests/test_web_auth.py`'s
    `test_logout_revokes_a_stolen_cookie_on_another_client` /
    `test_removed_user_loses_access_via_old_session` / `test_password_change_revokes_old_session`.
  - **Login rate-limiter TOCTOU race.** The lockout check (fast, lock-protected) and the failure
    counter (also fast, lock-protected) sandwiched `verify_web_user()`'s slow, deliberately
    UNLOCKED scrypt comparison in between, so N concurrent requests from one IP (the dev server
    runs `threaded=True`) could all read "not locked yet" before any of them recorded a failure --
    N free guesses per 15-minute lockout cycle instead of 5. Replaced `_login_record_failure` with
    `_login_try_acquire`, which checks-and-reserves the attempt in the SAME critical section,
    before the slow call runs. `tests/test_web_auth.py::test_login_rate_limit_race_does_not_grant_extra_guesses`
    reproduces the race with real threads + an artificial delay and fails against the old code
    (confirmed by temporarily reverting the fix and re-running it) -- no more than 5 of 10
    concurrent guesses are ever evaluated now. The same reservation point also sweeps stale
    sub-threshold entries for other IPs, closing a minor unbounded-growth gap in the same dict.
  - **`/api/branding/shortcut` wrongly broadened.** This route shells out to PowerShell/
    `WScript.Shell` COM to write a `.lnk` onto the SERVER machine's own Desktop --
    `make_launcher_shortcut()`'s own docstring says "caller must gate to localhost." The 44-site
    conversion above swept it into the broader `_is_authorized_request()` along with the rest of
    "branding writes," but unlike its sibling (`POST /api/branding`, which only writes
    `out_dir/branding.json`), this one lets any authenticated LAN account trigger host-machine
    PowerShell execution -- a materially different trust boundary than the credit-spending
    features LAN login is meant to unlock. Reverted to `_is_local_request()`. New regression test
    `tests/test_branding.py::test_shortcut_refuses_authenticated_lan_session`.

  **Reviewed and confirmed NOT a bug in this pass** (left as-is, with the reasoning captured
  here rather than re-litigated later): plaintext-password storage, hash strength, secret-key
  generation, session fixation, session-data template escaping, cookie flags, CSRF-token
  handling on `/login` itself, brute-force IP keying (not header-spoofable), and timing-safe
  comparisons everywhere they matter -- all independently checked against the actual code and
  found correct. **Flagged but deliberately NOT changed, pending an explicit owner decision:**
  (1) CSRF tokens exist only for `/login`; every other mutating endpoint relies on
  `SameSite=Lax` alone -- a real inconsistency, but closing it means wiring a double-submit
  token through ~35 routes and their JS call sites, a scoped feature decision rather than a
  bug fix. (2) `/delete/<id>` and `/delete-bulk` still have no auth gate at all (pre-existing,
  called out in the entry above as a known follow-up) -- the header explicitly tells
  unauthenticated LAN visitors they have "read-only LAN view," which this contradicts, so it
  reads more like an oversight than the deliberate "curate stays open" tier the comments
  elsewhere suggest; needs a go/no-go rather than a silent change to the access model.
- **Front-door hardening, from two independent adversarial reviews** (2026-07-19,
  `pixai_gallery.py`), fixing one confirmed bug in the front-door gate above:
  - **Open redirect via TAB/CR/LF-smuggled `next=`.** `_safe_next()` blocked a literal leading
    `//` (scheme-relative) and a literal backslash, but not an embedded `\t`/`\r`/`\n`.
    Werkzeug's own `Response.get_wsgi_headers()` strips those control characters back out of a
    `Location` header value (via `iri_to_uri`) before it reaches the socket, so
    `next=/%09/evil.example` sailed past the `//`-prefix check here, yet Werkzeug itself rewrote
    it into a literal `//evil.example` scheme-relative redirect -- handed to a user immediately
    after they entered real credentials. The `\r`/`\n` variants didn't even reach a response:
    `redirect()` raised an unhandled `ValueError` ("Header values must not contain newline
    characters"), turning a real login into a 500 instead. Both reproduced end-to-end against
    the real `/login` flow before the fix (confirmed via a throwaway script against the actually-
    installed Flask 3.1.3 / Werkzeug 3.1.8). Fixed by rejecting any embedded TAB/CR/LF in
    `_safe_next()`, not just a leading `//`. New regression tests in `tests/test_web_auth.py`
    (`test_login_next_tab_bypass_no_longer_open_redirects`,
    `test_login_next_newline_bypass_no_longer_500s`, plus baseline coverage for the
    already-safe `//` case and confirming a normal `next=/loom` still redirects correctly) --
    `_safe_next()` had zero test coverage before this pass. Full suite green (650 tests).
  - **Stale comment fixed (not a code bug).** The comment above `_is_local_request()` still said
    "every generation endpoint is gated to local requests" -- true before the LAN-auth pass
    above, false since it landed (every generation/panel/Loom/snippets/branding-write/jobs/
    account/claims site was deliberately broadened to `_is_authorized_request()`, see that entry).
    Updated to state the real rule and point at `/api/branding/shortcut` as the one deliberate
    exception, so it stops misleading the next reader.

  **Reviewed and confirmed NOT a bug in this pass:** the allowlist-completeness sweep (no
  `Blueprint`/second Flask app/custom `static_folder`/reloader to route around the single
  `before_request` hook; `//login`, `/Login`, and double-slash API paths all still fall into the
  deny branch, just with an HTML-vs-JSON content-type wrinkle on the double-slash case, not an
  auth hole); `/api/branding/shortcut` staying local-only for a logged-in remote session (its own
  inner `_is_local_request()` check, confirmed live); and the LAN-auth broadening itself (~44
  sites moved from `_is_local_request()` to `_is_authorized_request()`, including the panel and
  server-stop/restart) -- that broadening is this project's own deliberate, already-documented
  design (see the "Real session-based web login" entry above), not something the front-door hook
  introduced. Also reviewed: an owner visiting their own box via its LAN IP/hostname (not literal
  `127.0.0.1`) with zero `AUTH_USERS` configured now hits a hard login wall instead of the old
  "no gate at all" degrade-gracefully behavior on routes like `/` and `/panel` -- this is the
  direct, intended effect of building the front door the owner explicitly asked for ("It should
  just have a front door login screen in general for LAN access"), already covered by
  `tests/test_web_auth.py::test_empty_auth_users_makes_lan_login_impossible`, not a regression to
  fix. Documentation-hygiene item, left as-is: ~30 route docstrings elsewhere in the file still
  say "Localhost-only" despite calling `_is_authorized_request()` (the broader LAN-login check),
  a leftover from the same LAN-auth pass -- cosmetically stale but not misleading about an actual
  gate the way the `_is_local_request()` comment fixed above was, and touching ~30 docstrings is
  a separate cleanup pass, not a security fix.

  **Owner decision (2026-07-19):** `/api/server/stop`/`/api/server/restart` stay in the
  broader "any logged-in LAN session" tier, unchanged. Destructive Panel actions (the
  `--dedup --apply --dedup-delete`/organize/rebuild-thumbnails class, reachable via
  `/api/panel/run`) get the same carve-out `/api/branding/shortcut` already has: gated on
  `_is_local_request()` in addition to the existing `confirm=true` requirement, so a logged-in
  LAN account can generate and browse but not run destructive maintenance on the owner's local
  files. New regression test `tests/test_panel.py::test_destructive_action_refuses_authenticated_lan_session`
  (proves a logged-in remote session gets 403 while the same account from the real local machine
  still works). Full suite green (651 tests).
- **Job Tracker Step 2 complete: the CLI now logs to the same activity feed** (2026-07-19,
  `pixai_gallery_backup.py`). Closes the last of the three original Step 2 sources — Control
  Panel actions and bulk cloud-delete were already wired; running the CLI bare from a terminal
  (`--sync`, `--update`, `--generate`, `--generate-video`, plain download) now also writes to
  `out_dir/jobs.jsonl`, each run getting a `cli-<uuid>` job id (mirroring the existing
  `panel-`/`bulkdel-` convention). Logging is fail-soft (wrapped so a logging error can never
  break the actual command) and a no-op when spawned by the panel (`MOONGLADE_PROGRESS=1`), so a
  panel-run job still logs exactly once, never twice. New `tests/test_cli_job_logging.py` (10
  tests) covers start→done, failure→`failed`+error+re-raise, progress-heartbeat collapsing into
  one job entry, and the panel-parity no-duplicate case. Full suite green.
- **Mobile polish: three popups no longer run off a 320px-wide screen** (2026-07-19). The Job
  Tracker/Activity tray (`#jobs-tray`) and the snippet/tag popups (`#snip-menu`, `#tag-suggest`)
  had flat `max-width`s that could exceed the viewport itself on the narrowest real phone widths
  (confirmed live at 320px: the tray hung 60px off the right edge). All three now clamp to
  `min(<old-max>, calc(100vw - Npx))`; desktop/tablet sizing is unchanged. Live-verified at
  320px.
- **Job Tracker + achievement toasts, now shared with the Loom** (2026-07-18, `static/mg-notify.js`
  — the fifth shared file, and now the single source: the gallery's own inline copies are
  deleted). Extracted `Ach` (the achievement modal + celebration toasts), `Toast` (general
  corner notices), and `Jobs`/`JobsCard` (the activity tracker) verbatim out of the gallery's
  inline `<script>`; both the gallery and the Loom now load one `<script src>`. The Loom's own
  shell gained the two DOM anchors (`#jobs-fab`/`#jobs-tray`) the visible tracker card needs —
  the achievement-toast path needs no anchor at all, since it builds its own DOM from scratch.
  `Ach.open()`/`close()` gained a null-guard (a global Escape-key listener calls `close()` on
  every keypress app-wide; the original was unguarded and would have thrown in any host without
  the Achievements modal). `Jobs` gained a new `register(id,label)` entry point — logs the
  generation into the shared activity card without starting a redundant second poll loop, for
  hosts whose own generation flow already owns a hardened, independently-completing poller
  (the Loom's `pollShot`/`<mg-generate-drawer>`'s `_poll`); both the board's `generateShot` and
  the drawer's submit path (via the Loom's own `onVideoSubmit`) now call it, closing the
  confirmed gap where `/api/loom/generate` never showed up in the activity log until caught
  after the fact by the orphan-job reconciler. `.ach-m2`/`#mg-toasts` z-index raised so a
  celebration or completion toast is never silently swallowed by the Loom's own full-screen
  overlays (Deep Focus, the Sequence Player) — both common Loom interactions the gallery
  doesn't have an equivalent of. The Job Tracker's default bottom-left position was confirmed
  (via live measurement, not assumption) to collide with the Loom's own left Cast panel once
  scrolled to its end — fixed with a small, Loom-scoped position override. Designed then
  adversarially reviewed (Workflow tool) before shipping — the review moved the drawer-side
  wiring off the host-agnostic `<mg-generate-drawer>` component onto the Loom's own code,
  caught a missing de-dupe guard on the new `register()`, flagged a shared CSS rule
  (`.ach-modal`, base chrome for three different modals, not achievement-exclusive) that needed
  an explicit "don't scope this independently" comment, and caught that the tray-collision risk
  was asserted but never actually measured — it turned out to be real. 555 Python + 111 Node
  tests green (+1 new Python smoke test). Live-verified on both surfaces: Trophy Hall and the
  Contests/YourArt modals render correctly on the gallery with zero regressions, a real
  `Jobs.register()` call round-trips through `/api/jobs` into a rendered tray row, the
  tray-collision fix measures clean, z-index values sit above the Loom's overlay ceiling, zero
  console errors anywhere.
- **Design-mockup pass: cast-row gallery picker, wider Generate panel, Duration/Audio dedup**
  (2026-07-18, owner-approved against a locked interactive Artifact mockup before
  implementation). Three bundled pieces:
  - **Cast & Assets per-row gallery picker**: each detailed cast row (image or video kind —
    audio has no gallery to pick from) gets an icon, sized to match the existing thumbnail
    slot (38×32px) and placed first in the row, that opens the shared gallery picker and sets
    that row's media directly — previously the only way to pick from your own gallery was the
    bottom "+ add from gallery" button, which always created a brand-new row. The existing
    local-file-upload thumbnail and both bottom buttons are unchanged.
  - **Generate panel widened 380px → 560px**: the old width forced the Multi-Reference
    image-ref grid (6 slots × 72px + gaps) to wrap into an uneven 4+2 layout; 560px is well
    past the 500px point where all 6 fit in a single row.
  - **Duration + Generate-audio/Audio-language write-back, mirroring Mode-sync's pattern**:
    new `mg-duration-commit` and `mg-audio-commit` drawer events (fired only from a real user
    change, never from `prefill()`'s programmatic writes) let the host durably persist these
    fields onto the card, so the Continuity panel's duplicate Duration chips and
    Generate-audio checkbox + Audio-language chips are deleted outright — no reducer needed,
    since neither field has any cross-field coupling (confirmed by full grep, unlike Mode/
    Connect or the prompt override). `shotPayload`/`shotText`/`generateShot`/`batchGenerate`
    needed zero changes — verified, not assumed, that they already read these fields directly
    off the card. The dead `AUDIO_LANGUAGES` const was removed alongside its only reference.
  - **The Prompt textarea is deliberately NOT touched this pass** — it's the only write site
    for a shot's *base* prompt (the string `shotText()` keeps recomposing alongside later
    Camera/Lighting/cast edits); the drawer's own prompt box only ever writes a frozen
    override that's never re-woven. Flagged by adversarial review as a real capability loss,
    not a mechanical dedup — owner chose to hold it out pending a separate decision (ship the
    override-only model, or give base-prompt editing a new home in Deep Focus, mirroring how
    Deep Focus stayed the sole way to set V2V after Mode's chips were deleted).
  Both the Duration/Audio dedup and the cast-row picker + panel width were designed (and the
  dedup piece independently adversarially reviewed) before implementation. 111 Node tests
  green, live-verified against a real project: the picker opens correctly filtered by row
  kind, and duration/audioGen/audioLanguage all persisted correctly through a full
  unbind/reselect (fresh prefill from the card), zero console errors.
- **Drawer↔card Mode-sync fix + legacy Mode-chip removal** (2026-07-18, found live-testing a
  real multi-reference shot: the drawer's mode segment kept visibly "bouncing back" to First
  Frame). Root cause: the drawer's mode-segment click handler called its internal `_setMode()`
  directly, which never told the host anything changed, so the next prefill re-sync silently
  reasserted whatever the card's `mode` field still said. Fixed by adding a `mg-mode-commit`
  event, fired ONLY from a direct user click on the drawer's own segment buttons (never from
  `_setMode()` itself, which `prefill()`/`_applyModelGating()`/`setRefs()` also call internally
  — dispatching from those would create a host↔drawer sync loop). The host listener maps the
  drawer's 3-value `r2v` to the card's `R2V` (never `V2V` — confirmed at the server layer that
  V2V/R2V already resolve to the identical generation path, and V2V is excluded from pricing/
  telemetry) and routes through the existing, tested `setShotMode` reducer, preserving its
  Continuity-reset coupling (`connect:"flf"→"new"`). **The old duplicate Continuity-panel Mode
  chips are deleted outright** — the drawer's segment is now the single source of truth for a
  bound shot's mode; Deep Focus's own, structurally separate Mode chips are deliberately left
  in place as the sole remaining way to set a card to V2V (no drawer is mounted in that modal).
  Designed then independently adversarially reviewed before implementation (Workflow tool,
  design + review agents) — the reviewer caught two real bugs the design missed: (1) a model-
  gating auto-switch (`_applyModelGating`) can make the drawer submit a different mode than the
  card believes, with nothing reconciling it if the owner generates immediately after browsing
  models, permanently desyncing badges/telemetry from what actually rendered — closed by
  reconciling `card.mode` from the actually-submitted payload in the existing `mg-submit`
  listener; (2) the drawer's 3-value display can't distinguish an existing V2V shot from R2V,
  so a redundant click on an already-highlighted Multi-Reference button would have silently
  downgraded a real V2V shot to R2V — closed with a no-op guard. Also rebuilt the opt-in
  `/loom?bundle=1` pre-built bundle (`npm run build`), flagged by the same review as going
  stale otherwise. Live-verified against a real project: drawer clicks now durably update the
  card with no bounce-back across re-renders, the FLF↔Continuity coupling still fires, the
  redundant-click guard no-ops cleanly, Deep Focus's Mode chips still work, zero console
  errors. 93 Node tests green (no new test coverage needed — reuses `setShotMode`/
  `setShotConnect`'s existing coverage unchanged).
- **Standing cost-to-finish pill + durable prompt overrides + batch-generate hardening**
  ("Batch 2" of the generation-flow shakedown, 2026-07-18). Three items, each designed then
  independently adversarially reviewed before any code was written (one design agent's first
  attempt came back as an unusable placeholder stub; the rescue plan written to replace it
  was itself given a second, independent review before being trusted) — both review passes
  caught real bugs that would have shipped otherwise: stale React closures that would have
  made a tally silently never update, a busy-guard wired to an effect dependency array that
  would never actually fire, and an empty-prompt check written against the always-non-empty
  COMPOSED prompt string instead of the shot's real raw field (structurally incapable of ever
  triggering).
  - **Cost-to-finish pill**: a live free/paid/credits/unpriced estimate next to
    "Generate all (N)", not gated behind the confirm dialog. A per-shot price cache
    fingerprints only the fields that actually affect `/api/price` (verified against the
    server's own price allowlist — prompt/camera/lighting never do), so editing prose never
    triggers a re-price; refreshes on a 600ms board debounce plus click-to-force.
  - **Durable prompt overrides**: hand-editing the drawer's composed-prompt box now persists
    (`c.promptOverride`/`c.promptOverrideText`) across a shot deselect/reselect and reload,
    instead of only affecting one immediate Generate click. `shotText()` returns it verbatim
    (never merged with Camera/Lighting/cast composition — merging would duplicate that
    scaffolding deeper into the text on every re-sync). The toolbar's "Generate all" button
    now flushes a pending edit and locally patches it in before submitting, since React
    defers re-rendering past the same synchronous click that would otherwise read stale data.
  - **Batch hardening**: `batchGenerate` now excludes already-"wip" shots (not just "done")
    from resubmission, flags empty-prompt shots in its confirm text, and drives a live
    "N submitted, M done, K failed" banner via a `batchTally` scoped to that run's own card
    ids and written exclusively through React's functional setState form (a plain read/write
    would silently corrupt under the submit-loop and poll-loop writing concurrently).
  Live-verified end to end against a real project (override surviving a real shot-switch
  round trip, the empty-prompt flag firing correctly in a real batch confirm, the cost pill
  computing a real estimate for an attached shot) — not just code review. 93 Node
  (+13 new) + 554 Python tests green.
- **`<mg-generate-drawer>` gets per-model mode gating**, off the newly-completed 7-model video
  capability matrix (`private/GENERATOR_SURFACE.md`, owner screenshots): the First
  Frame / First & Last Frames / Multi-Reference mode buttons now show only what the selected
  model actually supports (Multi-Reference is exclusive to the V4.0 pair; First & Last spans
  the three V3.0-generation models; V2.7 and V3.0 Flash are First-Frame-only), auto-switching
  off an invalid mode on model change rather than allowing a submit shape PixAI's own UI never
  offers. Same pass, all sourced from the matrix: the model roster reordered to match PixAI's
  real list (V4.0 Preview now before V4.0 Lite Preview, previously backwards); frame slots
  relabeled to PixAI's exact "Start Frame" / "End Frame (Optional)" (End now renders as its
  own block — leaving it empty already submits fine, matching PixAI's own optional-end
  behavior); the "Priority" control renamed "Basic / Professional" (PixAI's real tab pair, not
  a speed setting — a wrong label, not just an imprecise one); and the Camera-movement
  dropdown now uses PixAI's real option wording (Unset / Side-to-side move / Vertical Pan /
  Zoom in or out / Camera sweep / Tilt up or down / Camera spin) instead of internal-value
  placeholders. Verified live against a running server: all three gating tiers clicked
  through, zero console errors, 554 Python + 80 Node tests green. Investigated but **not**
  shipped this pass: removing the Loom's own duplicate Mode/Duration/Prompt/audio controls
  (per the locked convergence mockup v3) — a separate "Generate all" batch path reads those
  fields directly off the shot card, bypassing the drawer entirely, and the Video tab's prompt
  textarea is the only write site for it in the whole app; deleting the controls as designed
  would have silently frozen prompts/audio settings while real paid generations kept firing
  off stale data. Needs its own pass (see `docs/STATE.md`).
- **The Loom's Video tab now mounts `<mg-generate-drawer>`** — the same shared component the
  gallery panel's full-parity build produced, replacing the hand-rolled Generate button + bare
  prompt textarea. Mode, Continuity, the raw prompt, Duration, and Camera/Lighting/Transition
  in/out stay Loom-native fields (unchanged — still feed the reel, export, and the FLF-
  continuity coupling exactly as before) sitting above the drawer as a weave strip; the
  drawer's prompt box shows `shotText()`'s live composition and auto-re-syncs on any
  weave-field change unless the owner has hand-typed in the box since (tracked via the
  component's new `mg-dirty` event), with an explicit "↺ re-sync from shot" override. The
  drawer's own `mg-pick-request` (type-filtered), `mg-submit`, `mg-result`, and `mg-error`
  events bridge into the Loom's existing `genState`/`setCardStatus` machinery via two new
  handlers threaded down from the parent component (`onVideoSubmit`/`onVideoResult`/
  `onVideoError`), so the board card's live status badge, tab-close resume (`pendingTaskId`),
  and the finished clip landing on the shot all keep working identically to every other
  generation path — the component now owns the actual network calls, the Loom still owns what
  a submit/result means for that shot. R2V's image/video banks auto-populate from the shot's
  cast and other refs via `buildShotPayload` (loom-core.js) — the same tag-sorted composition
  `shotText()`'s `@imageN` citations are written against, so a resolvable cast member lands in
  the slot position its prompt citation actually references. (An initial version of this build
  left the banks empty for hand-filling, which silently broke those citations — a hand-picked
  slot order that doesn't match the text's tag numbering binds `@image1` to the wrong image or
  to nothing at all, wrong output with no error. Caught and fixed same day.) Continuity
  "extend" adds the previous shot's clip as an extra video ref on top; unresolvable placeholder
  cast (no image ever attached) is correctly excluded from the array while staying in the
  prompt text, matching the pre-existing system's own behavior. Audio refs remain the one gap
  `buildShotPayload` never covered, before or since. Found and fixed live while wiring this: an
  out-of-range shot duration (8s, no matching `<option>` in the drawer's fixed 5/6/10/15 list)
  silently resolved to no selection and submitted `duration:0` — `prefill()` now snaps to the
  nearest valid duration, matching the server's own `_snap_video_duration`. Live-verified
  against a real project end to end (mode/duration sync incl. the snap fix, hand-edit-wins +
  re-sync, cast auto-population landing in the correct tag-matching slot, a real type-filtered
  pick landing in a slot, and the submit/result event chain correctly updating the board card's
  status/thumbnail/duration), zero console errors, 549
  Python + 80 Node tests still green. The gallery keeps its own working Video tab — that swap
  is next, live-QA'd.
- **`<mg-generate-drawer>` reaches full PixAI Multi-ref parity.** Extends the Phase 1 Video
  form (2026-07-18 earlier today) to match the owner-locked "Video Tab — Full Parity Mockup
  v1": 6 image + 3 video + 1 audio reference slot (video slots show real poster thumbnails
  with a play badge; audio uploads directly to `/api/upload`, bypassing the gallery picker
  entirely since audio isn't catalogued anywhere), a negative-prompt field, Channel
  (Normal/Enhanced — PixAI's own wording, ships defaulting Normal), and the full 7-model
  roster with capability chips (2 models ship disabled pending a `--dump-params` capture:
  V3.0 Flash, V2.7 — the previously-planned "3 need capture" reading was wrong on inspection:
  the site's "V3.0 High Consistency" is our existing `v3.0` key under its fuller real name,
  not a 6th distinct model). `mg-pick-request` now carries a `kind` hint so a host filters
  image vs. video picks; `prefill()` gained `video_refs`/`audio_ref`/`negative`/`is_private`.
  Server-side: `build_shot_video_params()` threads `negative` (i2vPro only — referenceVideo's
  captured submit shape has no such field, a genuine API gap, not an oversight) and
  `is_private` through to both builders; `/api/loom/generate` and `/api/price` both read the
  new payload keys. Live-verified end to end against the real server: real catalog image +
  video picks (each correctly type-filtered), a real audio upload round-trip (`/api/upload`
  → real media_id → chip → payload), real `/api/price` pricing for a mixed image+video+
  negative+Enhanced request (84,000 credits), and bank isolation between i2v/flf's own slot
  and r2v's separate image bank on mode switch. Zero console errors across the whole sequence.
  +6 tests (549 total). Nothing mounts the component yet — the gallery keeps its own working
  tab; the Loom mount is next.

### Fixed
- **Give-up-timer softening: a slow-but-live render was being punished identically to a real
  server failure** (2026-07-18(pm)). The 20-minute give-up timer shipped earlier the same day
  fixed a real bug (a dead generation polling forever, indistinguishable from a live one) but
  traded it for an opposite one: at 20 minutes elapsed with no result, it wrote a REAL
  terminal `status:"error"` and severed `pendingTaskId`, unrecoverable short of a fresh submit
  — even though the owner's own motivating "lost generation" turned out to be a late-surfacing
  content-moderation rejection, not an actual timeout. Elapsed time alone no longer ends a shot
  in failure in either poll loop (the Loom's own `pollShot` or `<mg-generate-drawer>`'s
  independent `_poll` — both load-bearing, tracking different submission paths). Three tiers
  instead: 20min downshifts the poll cadence and shows "Taking longer than expected"; 90min
  downshifts further and shows "Still going after Nh — unusual"; a 6h ceiling stops this tab's
  own network polling (protects against a permanently wedged/deleted task) but leaves
  `status`/`pendingTaskId` untouched — a reload, or clicking the card's own "paused" badge,
  always gives it a completely fresh budget. Only a genuine server-reported failure
  (`classifyTaskStatus`'s `"failed"` phase, unchanged) can still end a shot in real error.
  `genStartedAt` is now persisted on the card (both submission paths) so the 6h ceiling means
  something across a reload — without it, every reload would silently re-arm a full fresh
  budget regardless of true elapsed time. `batchTally` gained a `stale` outcome, tracked via an
  `outcomes: {[cardId]: "done"|"failed"|"stale"}` map rather than flat counters, so a batch
  shot that later resolves after being marked stale doesn't double-count. Designed then
  independently adversarially reviewed (Workflow tool) before implementation — the review
  caught a Critical bug in the first draft (two new callbacks referenced in a dependency array
  without being threaded through `LoomV2`'s own props, which would have thrown
  `ReferenceError` on the very first render and replaced the entire Loom UI with its error
  boundary fallback), plus the stale-batchTally double-count, a scope bug in a shared time-
  formatting helper, and the missing `genStartedAt` persistence — all fixed before shipping.
  Also flagged, not yet acted on: `/api/task-status`'s exception handler returns HTTP 200
  `{phase:"failed"}` for a transient local blip, which both poll loops currently can't
  distinguish from a genuine PixAI-reported failure — a decision for the owner on whether to
  change that endpoint's error-branch shape. 111 Node tests green (+18 new, a permanent parity
  test guarding `<mg-generate-drawer>`'s local `friendlyGenErr` copy against silent drift from
  `loom-mutations.js`'s real one). Live-verified: no console errors on load (the fix for the
  Critical threading bug), normal wip/done card badges unaffected.
- **Timeline drawer's video preview was too small and left-justified** instead of centered —
  CSS-only: `.sb-shotprev`/`.sb-shotprev-wrap`'s `max-width` raised 340px→460px with
  `margin:auto` centering, and the preview zone/drawer's "full" height grown proportionally
  (280px→362px zone, 360px→442px drawer) so the larger preview doesn't overflow into the reel
  scrubber below it. Live-verified via direct DOM measurement (both centers align, an 11px
  safety margin below the preview, zero console errors) — the `computer` tool's screenshot
  capability was unreliable this session, so exact pixel geometry was confirmed via
  `getBoundingClientRect()` instead of a visual screenshot.
- **`<mg-generate-drawer>`'s own error rendering didn't recognize a content-moderation
  rejection** ("Sensitive content." from a real submit) and showed the raw server string
  instead of a friendly message — even though the Loom's own poll path
  (`loom/src/loom-mutations.js`'s `friendlyGenErr`/`classifyTaskStatus`) already had this
  mapping. The drawer is a plain host-agnostic `<script>` with no build step and
  deliberately can't import that ES module, so the fix is a local, verbatim port of
  `friendlyGenErr` (same regex patterns, same replacement text) inside
  `static/mg-generate-drawer.js`, wired into only the two call sites that carry a genuine
  raw server string — the submit-failure branch (`_generate()`) and the poll
  task-failure branch (`_poll()`) — not the audio-upload/network/timeout call sites,
  which are already hand-written friendly text. `esc()` still runs on the mapped message
  same as before, so no XSS regression. Flagged as a duplication risk (same
  acknowledgment style as `GIVE_UP_MS` mirroring the Loom's `POLL_GIVE_UP_MS`): if
  `friendlyGenErr` in `loom-mutations.js` ever changes wording, this copy needs a matching
  hand-edit. Because the component is shared, this also fixes the Loom's own Video-tab
  mount (`onVideoError` previously showed the same raw string) for free, and will cover
  the plain gallery's own Video tab automatically once it's swapped onto
  `<mg-generate-drawer>` (still pending — see "Web components" above).
- **Five generation-lifecycle bugs in the Loom, found live-testing real generations (a "great
  shakedown session").** `<mg-generate-drawer>` is now mounted once and permanently in the
  Video tab (CSS-hidden on other tabs, never conditionally unmounted) — switching tabs
  mid-render used to kill the drawer's in-flight poll outright and strand the shot at "wip"
  forever, recoverable only by a full reload. A completion handler now routes results/errors
  via the shot id captured at submit time instead of re-reading whichever shot happens to be
  selected when the event fires — switching shots mid-render used to attribute the finished
  clip (or failure) to the wrong card. A real terminal `status:"error"` now exists on the card
  (previously only todo/wip/done — a failed render left status:"wip" forever, indistinguishable
  from one still genuinely rendering, with no cancel button anywhere in generation); both poll
  loops now give up after 20 minutes instead of retrying forever. The drawer's image/video/
  audio reference slots now explicitly clear when a newly-selected shot or draft has none,
  instead of only overwriting when there's something new to show — switching from a shot with
  cast refs to an empty draft used to leave the previous shot's images sitting in the drawer,
  unnoticed, ready to submit against the wrong generation. And `promptDirtyRef` (tracks a
  hand-edit in the drawer's prompt box since the last auto-sync) now resets on an actual shot
  change, not only via the manual "↺ re-sync" button — it used to latch true forever after the
  first hand-edit anywhere in a session, freezing every other shot's drawer on stale prompt
  text with no warning. Live-verified end to end (DOM identity checks proving the drawer
  survives tab round-trips, real shot-switch/unbind sequences proving refs and prompt both
  clear correctly); 554 Python + 80 Node tests green.
- **`/api/price`'s video branch required an image even for a video- or audio-only Multi-ref.**
  Found while wiring the ref-slot expansion above: the price-preview gate checked only
  `images`, so a valid R2V request carrying nothing but a video or audio reference silently
  failed with "pick a source image" even though the same request would have submitted fine.
  Now accepts any reference kind alone for R2V specifically; I2V/FLF still correctly require
  an image (they're frame-anchored by definition).
- **The Loom silently dropped a shot's end frame from real generations.** Continuity's
  "First→Last" chip (its own hint: "land on an exact end frame") and Mode's separate `FLF`
  chip both read as the same thing to a user, but only `mode==="FLF"` actually made the close
  frame reach PixAI — `shotPayload` and the server's `build_shot_video_params` both check mode
  alone, with no fallback to Continuity. Setting Continuity to First→Last with Mode left on
  I2V (the default) generated normally, completed normally, and silently used only the open
  frame — confirmed against a real spent generation. Mode and Continuity are now coupled in
  both directions (`setShotMode`/`setShotConnect`, `loom/src/loom-mutations.js`): selecting
  First→Last forces Mode to FLF, and moving Mode away from FLF clears a Continuity claim that
  can no longer be true. This exact bug was found in the original Loom architecture audit and
  filed as "later phase" — it never got tracked past that now-archived doc. Live-verified: the
  failure state is unreachable through the UI in either direction.

### Added
- **`<mg-generate-drawer>` Phase 1 — the shared Video generation form.** Third Option-A web
  component (`static/mg-generate-drawer.js` + standalone harness): a faithful extraction of
  the gallery drawer's Video tab, which is the locked standard — I2V/FLF/R2V modes, picker
  slots with `@imageN` badges and hover previews, the chip-prompt contenteditable, model /
  duration / camera / priority selects, the audio checkbox + 5-language picker, live
  `/api/price` cost line (free-card + V4.0-warn branches), and the submit → poll → result
  lifecycle, all self-contained. Hosts integrate through events only (`mg-pick-request`
  keeps it picker-agnostic; `mg-submit` / `mg-result` / `mg-error` report the run) plus
  `setRefs()` / `prefill()`. Verified live against the real server: exact known pricing
  (i2v 27,500; v4.0 70,000/5s), real catalog picks through `<mg-gallery-picker>` servicing
  the pick-request seam. Nothing mounts it yet — the gallery keeps its working tab, and the
  Loom mount is the next step.
- **Video generation gained audio controls, on both surfaces.** PixAI's real audio-language
  options (English/Japanese/Chinese/Korean/**SE only** — sound effects with no spoken
  dialogue, not silence) were reverse-engineered in `private/GENERATOR_SURFACE.md` well before
  today but never reached a control anywhere. The Loom's Video tab had **no audio UI at all**;
  the main gallery's Video tab had a checkbox + 4-language picker but was missing SE-only. The
  Loom now has the same checkbox + 5-option language picker, threaded through `shotPayload` →
  `/api/loom/generate` and `/api/price` (the price preview previously only read the gallery's
  `audio` key, not the Loom's `generate_audio` — fixed so both surfaces' previews reflect the
  real cost). The gallery's picker gained the missing SE-only option.

### Docs
- **A second audit found the first consolidation's own gaps.** A 27-agent pass covering every
  live doc (root, `docs/`, and the whole wiki — 23 files) for renewed drift found 23 more
  false/stale claims, most concentrated in `docs/LOOM.md` (never updated for the classic-Loom
  retirement or the two-tier export/Draft/Look/ShotPreview-toolset work that shipped after it)
  and a `docs/STANDARDS.md` merge recommended 2026-07-16 that was never executed — the two
  originals sat standalone for a day and one of them (`DESIGN_WORKFLOW.md`) visibly drifted from
  its own merged copy in the meantime. Fixed: `docs/LOOM.md` decontaminated (wrong button glyph,
  a stale frame-handoff description, a removed "open full ↗" link, the old 2-tier export claim,
  and two real content gaps — the multi-storyboard switcher and the Footage tab were entirely
  undocumented); `docs/CURATION_STANDARD.md` + `docs/DESIGN_WORKFLOW.md` merged into
  `docs/STANDARDS.md` and the two originals frozen under `docs/archive/`; five dangling
  cross-references to the archived filenames fixed (`CLAUDE.md`, `docs/STATE.md` ×3); `CLAUDE.md`'s
  documented `build_video_parameters()` submit shape corrected (no top-level `channel` field —
  that's `isPrivate`); `README.md`'s in-repo-doc and wiki-page lists brought current;
  `CONTRIBUTING.md`'s "three main files" corrected to the real five modules; a broken
  `CHANGELOG.md` cross-reference and a self-contradicting dated entry fixed; five wiki pages
  corrected (`Generating.md`'s stale classic/V2 claim, `Troubleshooting.md`'s unscoped
  `inferenceProfile` auto-fallback claim, `FAQ.md`/`Home.md`'s false "Troubleshooting covers hash
  recapture" claim, and — highest priority — `Trust-and-Safety.md`'s incorrect claim that
  `--organize` is dry-run-by-default like `--dedup`; it isn't, it runs live by default and is
  opted out via `--dry-run`). `docs/` maintained files: 6 → 5.
- **`CLAUDE.md` trimmed from 466 to 264 lines**, executing the deferred plan above: the stale
  "three-file" table, both per-function reference tables, the `Catalog / SQLite` section, and the
  GUI module-cache note moved into a new `docs/architecture.md` "Module reference" section (plus
  two invariants and an `_IMAGE_EXTS` fact that were only ever stated in `CLAUDE.md`, now added to
  `architecture.md` too so nothing was lost); the redundant `Creating` section (a compressed
  restatement of the function tables) deleted outright; `The web suite` / `Since 1.9.x` condensed
  into a new `docs/architecture.md` "The web suite" section (structure) with current
  shipped/in-flight status left to `docs/STATE.md`; `Achievements & the Trophy Hall` trimmed to a
  pointer at `docs/STATE.md` (status) + `docs/ART.md` (art direction); the one-shot `--sync` step
  list moved to `docs/architecture.md`, with the broad-except landmine warning kept in `CLAUDE.md`
  since it's exactly the kind of gotcha that file exists to carry. `CLAUDE.md` is now rules and
  protocol; facts live in one place each, per its own hierarchy rule.

### Changed
- **Classic Loom (V1) retired — the Loom is now a single surface.** With V2 at full feature parity,
  the classic render tree is gone: the `CardView`/`CardEditor` components, the whole classic header /
  reel / board JSX, the `v2` layout toggle, and the "◫ V2 layout" / "← Back to classic" buttons are
  deleted. `/loom` opens straight into the V2 shell. The shared components it relied on
  (`ProjectSwitcher`, `FrameSlot`, `ShotPreview`, `SequencePlayer`, `ImportCollection`, the
  `ExportMenu`) and the pure state/logic layer are untouched, so there is now one render tree instead
  of two hand-duplicated ones. The bundle drops ~39 KB (206 → 167 KB). This is the final step of the
  Loom architecture audit's consolidation plan; render-tree unification is complete. (Dead classic-only
  `sb-*` CSS rules remain in the `STYLES` block — harmless, prune when convenient.)

### Added
- **The Loom — ShotPreview editing toolset.** The V2 timeline preview gains **fast-forward /
  rewind** (step the playhead for framing), **Split** (cut a shot in two at the playhead — both
  halves keep the same clip with the trim range divided, so Export plays them back-to-back as a
  real cut), and **Crop** (drag a rectangle over the frame; stored per shot and applied at export
  via ffmpeg's `crop` filter). Play/pause and hover-scrub already shipped.
- **The Loom — project "Look" block.** A project-level style line (in Cast & Assets) appended to
  every shot's prompt, so the whole film reads as one visual world — the project-level analogue of
  the per-shot cast block.
- **The Loom — Draft mode.** A top-strip toggle that renders every shot at the cheaper `basic`
  quality for blocking out an animatic; turn it off and re-generate the keepers at pro. The price
  preview reflects the draft quality too, so the cost shown is the cost charged.
- **First-run wizard** — the gallery's home page now guides a fresh clone from nothing to a
  working gallery without a manual `config.json` edit: no key configured shows a paste-a-key
  form (validated live against PixAI before it's saved), and a key with an empty catalog shows
  a "Sync now" button that runs the existing `--sync` Panel job and reloads when it finishes.
  Neither banner shows once the catalog has rows, or for a LAN request — this is an owner-only
  action. Fixed a real blocker found while verifying this live: `pixai_gallery.py`'s CLI entry
  point used to exit with a console error if the (git-ignored) output folder or `catalog.db`
  didn't exist yet, so the wizard could never render on an actual fresh clone; it now creates
  the folder and an empty catalog and starts normally. Also fixed, found the same way: the new
  save-key endpoint's first draft validated a freshly-pasted key by reusing the app's normal
  session-building path, which prefers an already-loaded in-memory key over a fresh file read
  — so a garbage key was silently "verified" against the real cached one instead. It now
  builds a throwaway session from the submitted key alone and only writes `config.json` after
  that call genuinely succeeds.
- **CI** (`.github/workflows/tests.yml`) — the Python suite and the Loom's `node --test` now
  run on every push and pull request, so "all tests must pass before merging" is enforced
  rather than trusted. PySide6 and `pixeltable` are deliberately not installed in CI: no test
  imports either, and pulling in Qt just to sit unused is exactly the kind of CI flakiness
  (headless-display system deps) worth avoiding.
- **`CONTRIBUTING.md`** — setup, running the tests, the conventions that matter most to an
  outside contributor (`media_id` resolution, three-place catalog-schema changes, never
  committing `config.json`), PR expectations, and a private channel for security reports.
- **`READ_ONLY` config flag** — set `"READ_ONLY": true` in `config.json` to refuse every
  account-mutating call outright: submitting a generation, submitting a hand/face fix,
  deleting a task, or claiming a reward. Applies to the CLI *and* the web app, and
  **overrides `--confirm`/`--apply`/`--yes`** rather than just changing their default — those
  flags are for a run you already trust; `READ_ONLY` is for one you don't want to trust yet.
  Gated at the four functions every generate/edit/enhance/fix/delete/claim path funnels
  through (`submit_generation`, `submit_fixer`, `delete_task_gql`, `claim_reward`), so both
  surfaces are covered from one place. Documented on the new wiki **Trust & Safety** page,
  which also spells out precisely what this tool can and can't do to your account. Scoped to
  the PixAI account specifically — `--organize`/`--dedup` are untouched, since they're a
  different, already-covered trust concern that never touches the network.
- **The Loom's two-tier project export** — one "Export ▾" menu off `ProjectSwitcher`
  (`ExportMenu`, shared by classic and V2) replaces three flat buttons: Shot list (.txt),
  Lightweight backup (.json — project + local-only thumbs, referencing your own catalog by
  media id), and a new **Full bundle (.zip)** built server-side at `/api/loom/export-bundle` —
  the same JSON plus every media file the project actually references, so it's shareable with
  someone who doesn't share your catalog. A real PixAI media_id is globally issued, so the
  bundle keeps ids as-is end to end; a shot's video result is resolved via the catalog row's
  filename, since `find_files_for_media_id` only ever sees images by design (the same fallback
  `/api/loom/export` already uses). Restore accepts either file back and sniffs which one it
  got; a bundle's media is reconciled at `/api/loom/import-bundle` (`source='api'`, since it's
  real PixAI media just synced by transfer) — a media_id already resolvable on the receiving
  machine is skipped, so importing the same bundle twice is a no-op the second time.

### Docs
- **Documentation consolidated from 16 `docs/` files to 6, with the rest frozen.** A 42-agent audit
  verified 914 documentation claims against the code and found 158 false or stale — a quarter of them
  in one file, `ROADMAP_LOOM_ACHIEVEMENTS.md`, because it was written as an append-only journal where
  corrections piled up beside the errors they replaced. New **`docs/STATE.md`** is the now-only state
  doc (present tense; a fact that stops being true is deleted, not annotated) and replaces the roadmap
  as the post-compaction re-read target; **`docs/ART.md`** merges the four art docs into one that
  reconciles against the code and, where the code settles nothing (e.g. the banner master size), says
  so instead of inventing an answer. `REFINEMENTS.md` and `ROADMAP.md` fold into `STATE.md`;
  `DOC_MAP.md` is deleted (its artifact ledger moved to `STATE.md`, its source-of-truth hierarchy to
  `CLAUDE.md`). The roadmap, the four art docs, `MODEL_DECK`, and the three dated snapshots are frozen
  under **`docs/archive/`** with banners pointing at their live successors. `CLAUDE.md`'s checkpoint
  protocol now points at `STATE.md`. New **`tests/test_docs_dont_hardcode_counts.py`** fails the suite
  if a live doc hardcodes the test count — the fact that was wrong in every one of the 6+ files that
  stated it. Live docs now name the command (`python -m pytest`) instead.

### Added
- **Loom nav button hidden on phone** — `.head-nav .b-loom` now hides at the sub-480px breakpoint;
  the Loom is a dense multi-panel tool that isn't viable on a phone screen. Still visible on tablets.
- **Mobile filters are now a bottom sheet** — `.filters` slides up from the bottom at the sub-480px
  breakpoint with a backdrop scrim, reusing the existing `toggleFilters()`/`.open` mechanism unchanged.
- **First shared web component — `<mg-model-picker>`** (the Option-A cohesion pilot from
  `docs/SUITE_ARCHITECTURE_AUDIT.md`): a framework-neutral custom element (search + rich cover cards +
  hover preview; emits a `mg-pick` event) loaded as a plain global like `picker-core.js` — **no build
  step** — styled off the shared design tokens. The **Loom's Image tab** now mounts it (replacing a thin
  type-in model search), so the Loom and gallery move toward **one picker instead of two**. Standalone
  harness at `/static/mg-model-picker.html`. Owner-verified live. (Gallery adoption of the shared element
  is a later step.)
- **Per-criteria checklists on set masteries** — the Trophy Hall now shows *which* criterion is
  outstanding (✓/○) on the two closed-universe set achievements — **Full Toolbox** (edit / enhance /
  fix) and **Master of the Loom** (i2v / flf / r2v) — instead of a bare `2/3`. Open-ended
  distinct-counts (LoRAs, enhance workflows) stay count-only. Pure `achievement_criteria(sets)`
  threaded through `compute_achievements(…, sets=)` and rendered in the Hall tile; unit-tested.
- **Model-tuned-preset prefill in the Generate drawer** — negative prompt / steps / CFG now prefill
  from the selected base model's own tuned settings (`resolve_version_meta` already fetched this,
  it just wasn't used), with a reset-to-defaults control. Models with no tuned preset leave existing
  field values untouched.
- **Daily-claim button art** — the header's claim button now renders the owner's chosen crystal art
  (`branding/rewards/claim.png`) instead of a hardcoded gift emoji.
- **Thumbnail size slider in the shared gallery-picker** (`<mg-gallery-picker>`) — 90–240px, persisted
  to localStorage, shared by every picker instance app-wide (Loom Cast, both FrameSlots, etc.).
- **The Loom's Cast panel can add existing videos from the gallery** — the picker's Image/Video/All
  type filter (already built into `<mg-gallery-picker>` but unused there) is now enabled for Cast's
  "+ add from gallery," and a picked video is correctly tagged `kind:"video"`/`@video1...` (was
  forced to `kind:"image"` regardless of what was picked) — feeds `video_refs` for R2V/V2V shots.
- **A Loom shot can use an existing video as its finished clip, skipping generation entirely** — a
  "Use an existing video instead" button in the Video tab opens the (video-locked) gallery-picker and
  writes `resultMid`/`actualDur` directly, same shape a completed generation writes. `/api/loom/export`
  needed no changes — it was already agnostic about where a clip came from.
- **Bigger spinning-Nel mascot, head now spins** (header banner + activity tracker) — sizes bumped
  (22px→34px banner, 34px→48px tracker), and the chibi head itself rotates now (not just the loading
  ring around it), on a slower cycle than the ring for a layered look.

### Fixed
- **The Loom no longer strands a shot when the tab closes mid-render.** `pollShot` held the task id
  only in an in-memory loop that died with the page, leaving the shot stuck "wip" forever while its
  finished clip landed orphaned in the gallery. The task id is now persisted on the card
  (`pendingTaskId`) and a resume effect re-attaches the poll on load, so the clip lands where it
  belongs. Cleared on completion/failure.
- **The Loom's frame handoff is now trim-aware.** "Inherit prev close" extracted the *untrimmed*
  clip's final frame, so a trimmed previous shot handed off a frame the cut never plays — the
  continuity chain contradicted the edit. It now seeks to the previous shot's `trimOut` before
  extracting (`extract_last_frame(..., at_seconds=)`), falling back to the true last frame when the
  shot isn't trimmed.
- **`--rebuild-thumbs` repairs are now actually visible in the browser** — thumbnails were served
  `Cache-Control: immutable, max-age=31536000` on the reasoning that they're "content-addressed", but
  they're keyed by **`media_id`, which is an identity, not a content hash**: `--rebuild-thumbs`
  regenerates the poster *in place at the same URL*. Any browser that had cached a broken video poster
  would not re-fetch it **for a year**, so running the rebuild job appeared to do nothing. Worse, the
  service worker was pure cache-first (`c.match(…).then(r => r || fetch(…))`) and never consults
  `Cache-Control` at all, pinning the stale poster for the life of the cache regardless of headers.
  Thumbnails now use **stale-while-revalidate** (cached bytes still paint instantly; a `no-cache`
  refetch updates behind them, so the rebuild lands on the next view) and the route drops `immutable`
  for a short `max-age` + ETag — which is also what bounds staleness for LAN viewers, who get no
  service worker at all (secure-context only). The cache name is bumped to **`pixai-img-v3`**, so every
  client currently holding a stale poster self-heals on activate without a hard refresh. Write-once
  originals (`/img/`, `/full/`) keep the immutable cache-first path. This is the same failure shape as
  the `v1` 404-poisoning bug, one status code over. Regression-tested end-to-end.
- **`__version__` bumped to `1.11.0`** — the `v1.11.0` tag has been on `loom-v2` since the Trophy Hall
  landed, but the version string was never bumped, so the code reported `1.10.0` under a `1.11.0` tag.
- **`delete_task_gql`'s guard no longer claims a setup gate that doesn't exist** — its error told a
  maintainer that a missing `DELETE_TASK_HASH` meant "deletion can't run without an explicit setup
  step". The hash ships with a working 64-char default, so the guard is unreachable under normal
  config and deletion fires fine; `--apply` plus the typed `delete` confirm are the only real gates.
  The message (and the module comment, which named `--confirm` — a *generation* flag) now say so.
- **Loom V2 toggle tooltip** no longer calls the layout "dockable" — `c0c7399` removed the dockable
  shell in favour of the fixed 4-region layout.
- **Panoramic images no longer get cropped to near-nothing in the main gallery grid** — `.card img`
  forced every thumbnail into a square via `object-fit:cover`; an extreme-aspect source (progress-bar
  and frame textures) now gets `object-fit:contain` instead (detected via `naturalWidth`/`naturalHeight`
  on load), showing the whole image letterboxed. Normal-aspect thumbnails are unaffected.
- **Loom save/load is now crash-safe** — every storyboard used to live in one `store.json` rewritten
  *non-atomically* on each edit, so a crash mid-save could corrupt **every** board at once. Each
  storyboard (and every `window.storage` key) is now its own file written atomically (tmp +
  `os.replace`); the legacy `store.json` migrates into per-key files on first touch and is preserved as
  `store.json.migrated`. The `/api/loom/*` contract is unchanged, so the React app needs no change.
  (Thumbnails-out-of-document + import-creates-new-project are follow-ups per `SUITE_ARCHITECTURE_AUDIT.md` §7.)
- **Canonical roster thresholds reconciled to shipped code** — the canonical roster carried three
  stale hidden-feat thresholds; aligned to what the code enforces so the roster stops disagreeing
  with behavior. (The thresholds themselves now live sealed in the container, not in this changelog.)

### Fixed
- **Trophy Hall reformat reverted (`0a8da3a`, reverts `c877919`)** — the rewards-under-grid layout,
  toast-styled cards, and ladder depth-carousel landed visually wrong and are backed out; the Hall is
  back to the pre-reformat rail-rewards/plain-grid layout. Clean revert (86 deletions / 6 insertions,
  the exact inverse of the original diff) — every commit between the two touched only docs, so no
  conflicts. 478 tests still pass. **This time actually confirmed with a real rendered screenshot**
  (Summary + All tabs, rewards back in the rail, no carousel), not just computed-style assertions —
  see `docs/archive/ROADMAP_LOOM_ACHIEVEMENTS_2026-07-16.md` §2b (frozen 2026-07-16; live state is
  `docs/STATE.md`). A ground-truth audit (10-agent read-only pass over the
  whole repo) preceded this: full doc-vs-code reconciliation, a CLI command map, a PySide6 removal
  recommendation, and a Loom consolidation verdict — see that section for the follow-up plan.

### Added — 2026-07-16
- **Loom state-layer consolidated via a composed-hooks extraction** (`ee4b33a`) — a decisive
  probe found the state layer (project store, shot mutations, generation pipeline, export
  pipeline) separates cleanly into `loom/src/loom-mutations.js` + four hooks *without* first
  merging classic Loom and V2's render trees, which reduces rather than confirms the case for
  a full render-tree rebuild. **The full rebuild is parked, not cancelled** — undecided,
  awaiting its own probe if ever revisited.
- **Loom V2 shell redesign shipped for real** (`c0c7399`) — the six free-floating dockable
  panels are gone; replaced with a fixed 4-region layout: a tabbed Cast & Assets / Footage
  card (left), the Acts & Shots board (center), a Generate drawer (right), and a fixed
  Timeline drawer (top, 3-state drag: hidden/slim/full). Legend became per-field on-demand
  "+terms" popovers instead of a persistent panel.
- **Draft generation** — the Generate drawer (Image/Edit/Reference/Video) now works with no
  shot selected, mirroring the main gallery's own drawer. A `draftCard` stands in for the
  selected shot everywhere the tabs read/write, keyed into the same generation-state dicts
  real shots already use. Results route into a chosen shot (Image/Edit/Reference) or attach
  to one (Video) via a small picker; cast routing needs no target since it writes to the
  project's asset pool directly. Live-tested end-to-end with two real generations.
- **Real playback controls in both Loom layouts** — V2's Timeline/Deep-Focus preview
  (`ShotPreview`) gained a play/pause button (honors the trim range); classic Loom's
  sequence player had a missing `muted` attribute fixed (could silently block autoplay).
  Scrub/fast-forward/rewind/split/crop were banked as a modest follow-on set at the time —
  since shipped; see the "ShotPreview editing toolset" entry above.
- **Gallery search now matches task id / media id**, not just prompt text — paste an id
  from PixAI's site (or `--dump-params` output) to jump straight to that generation.
- **Play sequence wired into V2** — the first item off the V1→V2 convergence punch list.
  Reuses the exact same `playSequence()`/`SequencePlayer` classic Loom already has (no new
  logic); a "▶▶ Play" button in V2's top banner, disabled until a shot has a result.

### Fixed — 2026-07-16
- **Health page vs. Panel page image counts disagreed** (43,829 vs. 31,064) — the Health
  page's disk scan counted `_deleted/` (recoverable trash from anything ever deleted through
  the gallery UI) and `branding/` (UI art assets) as "images on disk"; both are now excluded,
  matching the Panel's already-correct catalog-row count.
- **A real, pre-existing bug: the sequence player's close/next silently did nothing once
  playing.** Found live while wiring Play sequence into V2 (above) — `useExportPipeline`'s
  `onClose` called `setSeq` directly, but the hook never actually exposed `setSeq` (only
  `seq`), so every close click threw a silent `ReferenceError`. Predates this session
  entirely. Fixed by exposing a proper `closeSequence()` closer instead.
- **Three rounds of Loom V2 shell bugs**, found and fixed same day as the shell shipped:
  side-panel scroll clipping + Detailed cast rows made genuinely editable again; Detailed
  Cast & Assets widened 2× + Simple-density cards no longer look clickable when nothing's
  selected; the Generate drawer's frame-slot header didn't fit its own drawer width (widened
  the drawer, narrowed the `@tag` input specifically there).
- **Loom's own page scrollbar fought the shell's internal panel scrolling** — the V2 overlay
  is fixed and never visibly moves, but classic Loom's page underneath (a normal tall
  document) kept a live scrollbar; a wheel scroll not captured by an internal panel bubbled
  up and scrolled that instead. Body scroll is now locked while the V2 overlay is open.

### Fixed — 2026-07-17
- **Loom export no longer silently discards audio.** `/api/loom/export`'s ffmpeg concat hardcoded
  `a=0` (video-only) since the export feature shipped — a shot generated with "Generate audio" on
  would have that audio thrown away the moment it was stitched into a multi-shot export. New
  `probe_has_audio`/`probe_duration` (ffprobe-backed, fail-soft) detect real audio per segment;
  segments with audio trim+concat it, segments without get matching-duration synthesized silence
  (`anullsrc`) so the track can't desync across a boundary; both `[vout]`/`[aout]` are mapped with
  an AAC codec. Real-ffmpeg verified (not just mocked): a genuine two-clip export (one with audio,
  one silent) produced an mp4 with both a video and an audio stream, each exactly 3.000000s, no
  drift. A genuine ffmpeg-pad-ordering bug (concat needs `[v0][a0][v1][a1]...` interleaved per
  segment, not grouped by type) survived the mocked test suite entirely and was only caught by
  actually running ffmpeg — a dedicated assertion now pins the correct interleaving so it can't
  silently return. Scoped as a correctness fix only; the tabled audio-lane/multi-track-timeline
  feature remains explicitly out of scope (a scene-builder, not an NLE).

### Added — 2026-07-17
- **The Loom V2 shell can Export.** Item 1 of the V1→V2 convergence punch list — `exportCut`
  (from `useExportPipeline`) is now threaded into `LoomV2`'s props, with an Export button beside
  V2's existing Play button (same disabled-until-a-shot-has-a-result gate). No restructuring
  needed: the export-status overlay already renders above the V2 shell automatically (`.sb-seq`
  z-index 500 vs `.lv-overlay` 400) — the identical trick that already let Play's
  `SequencePlayer` work in V2 unchanged. Verified via `npm run build` (clean esbuild bundle,
  real JSX-syntax check) and `node --test` (66/66, unaffected); full Python suite unaffected
  (JS-only change).
- **The Loom V2 shell can batch-generate.** Next punch-list item — `batching`/`batchGenerate`
  (already returned by `useGenerationPipeline` for classic's own header) are now threaded into
  `LoomV2`'s props too, with a "Generate all" button matching classic's exactly: prices every
  not-done shot first so the confirm shows real cost + free-card coverage before anything
  spends, disabled while a batch is running or the board is empty. Same verification as Export
  (clean esbuild build, `node --test` 66/66, full Python suite unaffected). Classic Loom now
  retires once the one remaining punch-list item (per-shot "other references") lands in V2.
- **Deep Focus can add/edit/remove a shot's other references.** The last item on the V1→V2
  convergence punch list — `addRef`/`setRef`/`delRef` (from `useShotMutations`) are threaded
  into `LoomV2`, and Deep Focus's modal gains the same "Other references & @tags" section
  classic Loom's `CardEditor` has, reusing its exact markup/CSS verbatim (`FrameSlot` already
  proved `.sb-*` classes render correctly inside Deep Focus). Owner call (2026-07-17): lands in
  Deep Focus rather than the Video tab, since it's already the "everything about this one shot"
  view; may end up in both once usage shows whether refs are wanted without leaving the board.
  Verified via `npm run build` (clean esbuild bundle) and `node --test` (66/66); full Python
  suite unaffected (505 passing, JS-only change). The item that originally gated classic Loom's
  retirement has now landed in V2 — whether to actually retire classic Loom, or promote the two
  remaining smaller gaps to retirement-blockers first, is an open owner call.
- **The Loom V2 shell surfaces Export shot-list, Backup, Restore, and Import Collection.** Item 2
  of the punch list the owner promoted to retirement-blockers — `exportAll`/`exportJSON`
  (`useExportPipeline`) and `importJSON` (`useProjectStore`) are now threaded into `LoomV2`'s
  props, with three new buttons in V2's top strip ("Shot list (.txt)", "Backup (.json)", and a
  file-input-in-a-label "Restore") plus an "⇄ Import collection" button beside V2's existing
  "+ add from gallery" in the Cast panel (opens the same `ImportCollection` modal classic uses).
  Caught and fixed before shipping: `.lv-top button{...}`'s CSS only targeted `<button>`, so the
  new `<label>`-wrapped Restore control would have rendered unstyled — broadened to
  `.lv-top button,.lv-top label`. `ImportCollection`'s `.sb-pick-ov` overlay shares V2's overlay
  z-index (400, not a clean 500-over-400 tier like Export's `.sb-seq`) and relies on DOM paint
  order instead — flagged for a live check, not assumed safe. Verified via `npm run build` (clean
  esbuild bundle) and `node --test` (66/66); full Python suite unaffected (JS-only change).
- **Deep Focus gains audio cue, notes, the discreet toggle, manual status-cycle, and "Copy
  shot."** Item 1 of the same punch list — the five smaller classic-only fields all live on the
  card object and now render inside Deep Focus, ported verbatim from classic's `CardEditor`/
  `CardView` markup: a Music/audio-cue field with the `AUDIO_PALETTE` quick-pick chips, a Notes
  textarea, a blur-preview checkbox, the `.sb-tick` status button (todo → wip → done) in the
  header, and a "Copy shot" button wired to the existing `copyShot` (now threaded into `LoomV2`'s
  props; Deep Focus's own `live` var already matches the `{c,a,ai,ci,code}` shape it expects, so
  no adapter was needed). Deep Focus is an IIFE inside a conditional render, not a component, so
  the new `palFor`-equivalent local state (`dfPalFor`) had to be lifted to `LoomV2`'s own top
  level rather than declared with `useState` inside it — the same rule that already governs
  `deepFocus`/`setDeepFocus` itself. Verified via `npm run build` (clean esbuild bundle) and
  `node --test` (66/66); full Python suite green (509 passing). **Both items the owner promoted
  to retirement-blockers on 2026-07-17 are now landed — V2 has full feature parity with classic
  Loom. Retiring classic Loom itself is a separate step, open for the owner to call.**

### Fixed
- **Two concurrency bugs in the new web-based account bootstrap + Users tab, found by two
  independent adversarial reviews** (2026-07-19, `pixai_gallery_backup.py`, `pixai_gallery.py`,
  `tests/test_web_auth.py`, `tests/test_panel_users.py`). Both reviews were verified against the
  current code before anything was changed; three of their five combined confirmed-real findings
  needed a fix, two were confirmed clean (no change).
  - **Lost-update race in account create/remove** (both reviews, same root cause): `_load_config()`
    → mutate → `_save_config()` in `add_or_update_web_user()`/`remove_web_user()` was unlocked, so
    two threads (`app.run(..., threaded=True)`) could each read the pre-write state and the later
    write would silently clobber the earlier one — reproduced live as two concurrent local
    bootstrap POSTs for *different* usernames that both returned a 302 "success" redirect while
    only one username actually landed in `AUTH_USERS`. Fixed with a new module-level
    `_accounts_lock` (`pixai_gallery_backup.py`) serializing every read-modify-write of
    `AUTH_USERS`. New regression test
    `test_web_auth.py::test_concurrent_add_or_update_web_user_does_not_lose_either_account` forces
    the interleaving with a real delay + real threads (not just sequential calls) and confirms
    both accounts now survive.
  - **TOCTOU on "can't remove the last account"** (Users-tab review, Finding 2): `/api/users/remove`
    read `list_web_users()` as a snapshot, then separately called `remove_web_user()` to mutate —
    with exactly 2 accounts, two concurrent removes of two *different* usernames could each pass
    the "more than one left" check off their own stale snapshot and both proceed, leaving
    `AUTH_USERS` **empty** (reproduced live against the real Flask route). Fixed with new atomic
    helpers that do the check-and-mutate under one `_accounts_lock` acquisition:
    `remove_web_user_guarded()` (returns `"removed"`/`"not_found"`/`"last_account"`, replacing
    `/api/users/remove`'s separate read+write) and `add_web_user_if_new()` (closes the same class
    of race for `/api/users/add`'s duplicate-username check, hardening it proactively — not itself
    a reviewer-confirmed finding). New regression test
    `test_panel_users.py::test_concurrent_remove_of_two_different_accounts_cannot_empty_the_list`
    confirms at least one account always survives and exactly one of the two concurrent removes is
    turned away.
  - **`/login`'s `mode=create` bypassed the IP lockout and CSRF checks** (Bootstrap-race review,
    Finding 2): the `wants_create and not bootstrap_mode` guard used to run *ahead of* both
    `_login_seconds_locked()` and the CSRF compare, so a hand-crafted `mode=create` POST from an
    already-locked-out address (or with a forged CSRF token) sailed through with neither check
    applied — reproduced live. Reordered so the lockout check and the CSRF check run first,
    identically to an ordinary credential POST; the create/bootstrap-mode gate still runs before
    any account is ever created, just after those two, not before them. New regression tests
    `test_lockout_applies_uniformly_to_mode_create_requests` and
    `test_csrf_applies_uniformly_to_mode_create_requests`.
  - **`_is_local_request()` fail-open on missing/empty `remote_addr`** (Bootstrap-race review,
    Finding 3; pre-existing, not introduced by the bootstrap diff, but now backs the bootstrap
    gate too): `ra in ("127.0.0.1", "::1", "localhost", "")` treated an empty/`None` remote address
    as local. Safe under this app's actual deployment (Werkzeug's dev server always populates a
    real TCP peer address), but a fail-open default in a function multiple security boundaries now
    depend on — changed to fail closed (dropped the trailing `""`). New regression test
    `test_bootstrap_treats_empty_or_missing_remote_addr_as_not_local`.
  - **Confirmed NOT bugs (no change made)**: the Users-tab review's CSRF-bypass question (clean —
    `_check_panel_csrf()` is independent of auth and a cross-site form can't send the required
    `application/json` body at all); its self-removal-mid-session question (clean —
    `_is_authorized_request()` re-validates against `config.json` every request, so a graceful
    401/redirect follows, never a crash); its password-hash-leak question (clean —
    `list_web_users()` never even reads `password_hash` off the config dicts); and its
    Maintenance-tab-content question (clean — confirmed via `git diff` that the tab-bar refactor
    added only two wrapper `<div>`s around the untouched section). The Bootstrap-race review's
    "critical property" verdict (a LAN device cannot create the first account, via the form or a
    direct POST) was independently re-verified against the current code and stands confirmed.
  Full suite green: **674 passed** (`python -m pytest -q`; the 5 new regression tests above, on top
  of the reviews' reported 669).

## [1.11.0] — 2026-07-13 — Achievement flair & the Trophy Hall

_On `loom-v2`, past the `v1.10.0` tag. The achievement system plus its flair layer (toast frames,
gift box, rung-scaled points) and the maximized-overlay Trophy Hall. `loom-v2` remains unmerged to
`master`; this tag sits on `loom-v2`. See git history for the full list._

### Added
- **The Trophy Hall** — the achievement window is now a **maximized full-screen overlay** (not a
  separate page): the existing modal grows to fill the screen — banner header, **Summary / All /
  Statistics** tabs, a **Summary landing** (Recent Achievements from earn-dates + Progress Overview
  bars), the bucket grid as collapsible tile sections, live **search**, and a **right rail**
  (category nav · Within Reach · Rewards Earned · mascot alcove). Instant open, gallery stays behind
  it, ESC out, animates from the 🏆 button; scoped so the contest/art modals are untouched; mobile
  stacks the rail under the grid.
- **Earn-date persistence + badge thumb-cache** (Hall infra) — `achievements.json` records
  `earned_at` per achievement (backfills existing earns; never leaks a masked entry's date), and the
  badge masters are served as lazy ~256 px thumbs via `/badge-thumb/<id>.png` so a
  full Hall doesn't pull the masters.
- **Tier flair frames on the unlock toast** — legendary + feat achievements now fire their unlock
  moment wrapped in an ornate **9-slice `border-image` frame** (LEG6 gold+emerald / FEAT13 ruby)
  that grows with the toast so the roast never overflows; common/rare/epic stay clean chrome (epic
  is a one-line flip). The reward ribbon's placeholder emoji is replaced by the **gift-box icon**.
  Frame + gift assets are machine-local in `branding/frames/` + `branding/rewards/`.
- **Achievement points** — every achievement carries a **rung-scaled score** (`tier base +
  5×(rung−1)`; common 5 / rare 10 / epic 25 / legendary 50). Points show on the unlock toast, on each grid tile, and as a Warband-style
  running total in the panel header. Rung is *derived* from the roster (ladder families grouped by
  metric, ordered by threshold), reproducing each ladder's rung sequence exactly; a fixed points
  ceiling.
- **The achievement system is live** — earn achievements as you back up, create, curate and weave;
  each carries its own line, the panel groups them into sections, and earned cards show theirs.
- **The telemetry layer** — the persisted counters behind every non-catalog metric
  (`out_dir/telemetry.json`: counters / maxima / sets / flags / distinct-days, lock-guarded and
  fail-soft everywhere). ~15 call sites now report in: edits, enhances (+ distinct workflows),
  fixes, uploads, LoRA use (first / stacked / distinct), video modes, Loom shots, "more like this",
  claims, skin + branding changes, `--organize`, `--dedup` culls, `--task-id` recoveries, free-card
  applies, day-of-use tracking, and new catalog SQL for `local_gens` / `gens_in_a_day` /
  `distinct_keywords`. Feat events ride a new `/api/ach-event` beacon plus state sweeps and a
  new-download anniversary check.
- **Per-achievement badge + mascot art** — the voted badges/mascots are served from
  `branding/badges/<id>.png` and `branding/mascots/ach/<id>.png`; the unlock moment now presents
  with **that achievement's own mascot** (falling back to the tier chibi), and the celebration
  queue/summary-toast handles the first-load burst.
- **The unlock moment IS the locked toast v2 design** (artifact `335ef4e7`): the badge medallion
  **sweeps right-to-left into a cap** with a ring pulse and glow-ding, the **mascot leaps from the
  toast's top edge** over a tier glow, "New Achievement" eyebrow, the **roast rides a read-along
  shimmer**, and a metallic rarity pill with a sheen — rarity-scaled hold + flash for
  legendary/feat, click to dismiss, queued for bursts. The >3-unlock summary uses the same frame
  (trophy in the well). Feat tier inside the toast = gunmetal band/pill + ruby glow + ruby inner
  rim on the cap.

### Fixed
- **Poster-less videos finally get thumbnails** — when PixAI supplied no poster frame, a video's
  gallery tile stayed blank forever. `build_thumbnails` now includes videos whose thumb is missing
  and extracts an early frame locally via ffmpeg (`make_video_thumbnail`, fail-soft, same
  Pillow pipeline as image thumbs so quality stays uniform). Existing video posters are never
  overwritten (they came from the network and can't be regenerated). `--sync`'s thumbnail step
  picks these up automatically.

### Added
- **`--rebuild-thumbs`** (+ Panel job "Rebuild ALL thumbnails") — re-renders every image
  thumbnail from its original at today's size/quality settings (kills years of quality drift),
  sweeps orphaned thumbs whose media left the catalog, and ffmpeg-extracts posters for
  poster-less videos. Overwrites in place, so the gallery never goes blank mid-run.

### Changed
- **Feat tier restyle: gunmetal + ruby** — the feat tier's pink is gone; feats now wear a
  **gunmetal band** (`#8a93a2`) with a **ruby glow + ruby inner rim** (`#e0355e`) across the panel
  cards, section header, tier pill, unlock moment (ruby-tinted scrim, ruby/gunmetal confetti), and
  a new feat chime. New `--gunmetal` / `--ruby` design tokens.
- **Achievement quick-wins batch** — drop-in **SFX** (`branding/sfx/ach_<tier>.ogg` plays if
  present, synth chime otherwise) · legendary/feat **fanfare restored** (screen-level star rain +
  confetti, gold vs ruby-gunmetal) · **adaptive mascot seating** (each chibi's opaque artwork is
  measured and seated so ~75% rises above the toast band regardless of source-image padding) ·
  **reward ribbon** on unlock toasts (🎁 skin / ⚑ banner) · **Skins moved to the Control Panel**
  beside Branding (swatch grid, click-to-apply; the achievements modal links there).
- **The Loom V2** — a dockable-panel storyboard workspace (Acts & Shots board, runtime reel,
  Cast / Legend / Footage panels, timeline preview, and per-shot Generate tabs with
  continuity / camera / lighting), behind a **non-breaking "V2 layout" toggle** wrapped in an error
  boundary that falls back to the classic Loom. The **Video** and **Image** generate tabs are
  live — the Image tab generates a reference still for the selected shot (model picker +
  shot-seeded prompt over `/api/generate`, free-card aware) and **routes the result into the
  shot's open/close frame or cast**, so an in-Loom gen directly feeds the video render.
- **Loom Generate: Edit + Reference tabs** — all four Generate tabs are now live. **Edit**
  instruct-edits the shot's open frame (`/api/edit`, Edit Pro) and **Reference** composes a new
  still from the cast's `@image` members (Reference Pro, up to 10 refs); both poll and **route the
  result into the shot** exactly like the Image tab, share the balance line + friendly errors, and
  ride a shared `runGen`/`routeGen` so the proven Image path stays untouched.
- **Multiple storyboards in the Loom** — the Loom is no longer single-project. Each storyboard
  is saved under its own key in the existing server-side store (`storyboard:v2:proj:<id>`), with
  a **switcher in both the classic and V2 headers** (New · Open · Duplicate · Delete,
  close-on-outside-click; Rename via the name field) and an active-project pointer. Your existing project is **migrated in automatically** as the first
  storyboard on load; the legacy single-key project is preserved untouched as a backup. Verified
  end-to-end on a copy of real store data (migrate → new → switch, content intact).
- **Loom Generate: inline balance + friendly errors** — the Generate panel shows your live credit +
  card balance (`/api/account`) with a "+N claimable" hint, and gen failures now map the raw PixAI
  GraphQL error (e.g. `INSUFFICIENT_BALANCE`) to a human message ("out of balance — claim daily
  rewards or pick a card-covered model") instead of dumping the raw payload. Task-level failures
  now surface PixAI's own reason (the endpoint returns it as `status`, which the poll previously
  dropped) — content-moderation blocks read as a clear message instead of a bare "failed".
- **Achievements art & moments** — 11 achievement-badge prompts + the Loom mark, a
  mascot-per-state activity tracker, a rarity-scaled "Nel presents" unlock pop with real badge art,
  a spinning-Nel generation loader.
- **Recover a task by ID** — a Control Panel action to import any generation/edit into the catalog
  by task id, with an "already in your gallery" check + jump link.
- **Edit card** — multi-image references (Edit Pro 4 / Reference Pro 10) and
  capability-clamped resolution/quality/aspect (fixes the 4K-on-unsupported-model bug).
- **Economy surface** — distinct credits/cards chip, claimable badge, and credit expiry/cliff warnings.
- **Mobile portrait pass** — responsive layout ≤480px across header, grid, filters, drawer, lightbox.

### Changed
- **`--sync` is now the full one-shot refresh** — pull + full-meta → fix-models → backfill →
  **build missing thumbnails → reconcile cloud-deletes**, all idempotent (previously stopped after
  backfill). Reconcile is advisory and caught with a deliberately **broad `except Exception`** so a
  transient network error during its feed scan can't sink an otherwise-successful backup. Guarded by
  `tests/test_sync.py`; documented in `CLAUDE.md → "The one-shot sync (--sync)"`.

### Docs
- **State of the Suite** — code-verified status assessment (`docs/STATE_OF_THE_SUITE_2026-07-10.md`
  + `docs/state-of-suite.html`); corrected the stale `docs/REFINEMENTS.md` "Next up" list; started
  this changelog file.

## [1.10.0] - 2026-07-05 — Consolidation release
- **Live event push** — `--watch` / `--watch-backup` (graphql-transport-ws `personalEvents`,
  auto-collect finishing gens) **plus an in-server live-mirror watcher** (gens land locally the
  instant they finish; no separate CLI process).
- **Control Panel** — live progress bar (MGPROG protocol), Stop-this-job cancel, hourly scheduler.
- **Server control** — Stop/Restart from the browser via the `Serve Gallery.pyw` supervisor
  (exit-42 relaunch, single-instance guard, `serve.txt` args, `serve.log`).
- **Branding system** — choosable banner mark + 15 animations, frosted-pill nav, Desktop launcher `.lnk`.
- **Community** — contests (`--contests` / `/api/contests`), achievements + earnable skins,
  "Your Art" views + account entitlements.
- **Fixes** — batch under-capture (saved the grid, not the images), catalog-stats thumbnail
  double-count, `USER_ID` auto-resolve in `--sync-artworks`; CSV export is a real browser download;
  balance chip caches last-known credits.

## [1.9.1] - 2026-07-03
- **Jobs tray** (tasks survive drawer close), header **balance chip**, **Suggest-prompt** button,
  **prompt snippets/favorites**, and **printing** (print-friendly detail view + contact sheets).
- Sanitized reverse-engineering mechanism detail out of the public docs/wiki.

## [1.9.0] - 2026-07-03 — The web creation suite
- **Generate / Edit / Video drawer** — dockable to any screen edge, model/LoRA flyout with hover
  preview cards, LoRAs as attachments (not model overrides), Tag Suggestions in every prompt box.
- **Picker** — 900px modal browsing the whole catalog (infinite scroll), Collection/Source/Rating/Sort
  filters, upload, copy-prompt-on-pick.
- **Gallery → create bridges** — lightbox actions, right-click menu, multi-select → Video;
  Edit tab Edit | Enhance | Fix sub-tabs; eclipse-moon status spinner; in-app quick guide + full manual.

## [1.8.3] - 2026-07-03 — Claimable rewards
- `--claims` / `--claim` via `/v2/claim` (daily credits / agent stamina; read-only list, gated claim).

## [1.8.2] - 2026-07-03 — Image-to-prompt
- `--suggest-prompt` via `/v2/tag/suggest-prompt` (image → Danbooru-style tags + description; free).

## [1.8.1] - 2026-07-03 — Real credit cost in previews
- `price_task` via `/v2/task-price` — a generation's real credit cost, computed without creating it.

## [1.8.0] - 2026-07-03 — Full create suite + free-card auto-apply
- The complete create surface on one `createGenerationTask`: `--generate`, `--edit-image`,
  `--generate-video` (i2vPro), `--reference-video` (multi image/video/audio), `--enhance`
  (panelplugin workflows: face-fix / upscale / bg-remove + art filters), `--upload`.
- Free **"kaisuuken" cards auto-apply** on `--confirm` via the `/v2/kaisuuken` REST surface;
  `--dump-params` banks a submit shape with no browser; server-authoritative cost (`paidCredit`).
- GUI Video / Ref Video / Edit tabs; gallery detail → creation bridges. Cross-machine protocol +
  pinned line endings (`.gitattributes`).

_(No v1.7.x — the series jumped from 1.6.0 to 1.8.0.)_

## [1.6.0] - 2026-06-28 — Curation + one-key setup
- **Collections** (images + videos), **select-mode + drag-paint** multi-select, scroll/selection
  persistence, detail-page keyboard nav.
- **One-key setup** — `config.json` is just `PIXAI_API_KEY`; `USER_ID` auto-resolves and the
  persisted-query hashes ship as built-in defaults.
- Fixed a JS error that killed the entire gallery script; added a `node --check` regression guard.

## [1.5.0] - 2026-06-27 — Moonglade Athenaeum 🌙
- **Rebrand** from "PixAI Gallery Backup" to a full local PixAI client (back up · browse · generate · curate).
- **`gql_adhoc()`** ad-hoc GraphQL POST — most ops need no persisted-hash capture; read-only `--account` dashboard.
- **Image generation** (`--generate` / Generate tab) with model + LoRA pickers, quality mode,
  priority, prompt-helper, aspect presets, `--task-id` recovery.
- **Manage & curate** — delete-from-PixAI (cloud + local), `--reconcile-deleted`, `--import-local`;
  Organize rebuilt into reversible `YYYY-MM/` month folders.

## [1.4.4] - 2026-06-24 — Media-type filter (All / Images / Videos).
## [1.4.3] - 2026-06-24 — 768px thumbnails (q90) for high-DPI displays.
## [1.4.2] - 2026-06-24 — Sharper thumbnails (512px / q90).
## [1.4.1] - 2026-06-24 — Video gallery fixes — posters generated during `--sync-videos`; click-to-play.
## [1.4.0] - 2026-06-23 — Image-to-video backup — `--sync-videos` downloads the real mp4 + gallery playback (`/video-file/<id>`, range support).
## [1.3.2] - 2026-06-23 — Fuller metadata (negative prompt, clip-skip), `/duplicates` review page, inline + bulk prompt editing.
## [1.3.1] - 2026-06-22 — Parallel workers (`--workers N`, default 4) for the batch jobs, not just downloads.
## [1.3.0] - 2026-06-22 — API-key auth, `--sync-artworks` (published metadata), LoRA tracking, dashboards, mobile/PWA, animated-artwork backup.
## [1.2.0] - 2026-06-22 — Duplicate audit/dedup (`--audit` / `--dedup` / `--verify-dupes`), gallery overhaul, parallel downloads + instant O(1) resume + incremental `--update`.
## [1.1.0] - 2026-06-13 — SQLite catalog (`catalog.db`, auto-migrate from CSV, `--export-csv`); SQL-backed gallery (~20× faster on large libraries); batch filter.
## [1.0.0] - 2026-06-13 — Initial release — bulk-download your own PixAI generations (backward pagination, media resolution, resume-by-media-id, catalog + prompt sidecar).

[Unreleased]: https://github.com/Nelnamara/moonglade-athenaeum/compare/v1.10.0...HEAD
