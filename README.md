# mmm-tv-streambox

This program takes an episode from our **Maniac Mansion Mania** longplay list (on YouTube) and **re-streams it to your Twitch channel**—without opening OBS. It is built for the community: the longplays are **our** channel’s videos, and the games are **non-commercial fan works** the scene has shared for many years.

The guide below is written for **Windows** and for people who are **not** full-time developers. If you follow the steps in order, you should get from “I have the folder” to “I’m live on Twitch.”

---

## Quick start for Windows (step by step)

### What you need installed first (three free tools)

The streambox program does not replace these; it **uses** them in the background.

1. **Python 3.10 or newer**  
   - Download: [https://www.python.org/downloads/](https://www.python.org/downloads/)  
   - During setup, **turn on** the option **“Add python.exe to PATH”** (wording may vary slightly). That lets you type `python` in PowerShell.  
   - After installing, **close and reopen** PowerShell, then check:
     ```powershell
     python --version
     ```
     You should see something like `Python 3.12.x`. If Windows says it doesn’t recognize `python`, reinstall Python and make sure the PATH option is checked.

2. **FFmpeg**  
   - This handles video/audio encoding for Twitch.  
   - Easiest for many people: install with **winget** (built into Windows 10/11). In PowerShell:
     ```powershell
     winget install --id Gyan.FFmpeg
     ```
   - If that command fails, search the web for **“FFmpeg Windows download”** and use a **trusted** build (for example the official site [ffmpeg.org](https://ffmpeg.org/download.html))—the goal is that `ffmpeg` works in a new PowerShell window:
     ```powershell
     ffmpeg -version
     ```

3. **yt-dlp**  
   - This downloads the YouTube video for the episode you pick.  
   - In PowerShell:
     ```powershell
     python -m pip install -U yt-dlp
     ```
   - Check:
     ```powershell
     yt-dlp --version
     ```

---

### Step 1: Put the streambox folder on your PC

- If you received a **ZIP** of the project: extract it somewhere easy to find, for example:
  `C:\Users\YourName\Desktop\mmm-tv-streambox`
- The folder must contain at least:
  - a `source` folder with `vod_index.csv` inside it
  - the `streambox` code folder and `pyproject.toml`

Remember this path—you will open PowerShell **in this folder** later.

---

### Step 2: Find your Twitch stream key (in a normal web browser)

Use **Google Chrome, Edge, or Firefox on your computer** (not the Twitch phone app for this step).

1. Go to [https://www.twitch.tv](https://www.twitch.tv) and **log in** to the account that **owns the channel** you want to stream to.
2. Click your **profile picture** (top-right).
3. Click **Creator Dashboard**.
4. In the **left menu**, open **Settings**, then click **Stream**.
5. Find **Primary Stream key** (sometimes under “Stream key & preferences”).
6. Click **Show** (Twitch may ask you to confirm—this is normal).
7. Click **Copy** so the key is on your clipboard.

**Important in plain language:**

- The stream key is like a **password**. Anyone who has it can **send a live stream to your channel**.  
- **Do not** paste it in Discord, email, screenshots, or stream chat.  
- If you think someone saw it: on the same Twitch page, use **Reset** to get a new key, then update your `.env` file (next step).

---

### Step 3: Save the key where the tool can read it

1. Open your **streambox** folder in File Explorer.
2. Find the file named **`.env.example`**.  
3. **Copy** it and **rename the copy** to **`.env`** (exactly that name: dot, then `env`, no `.txt` on the end).  
   - If Windows hides “.txt”, see the tip below.
4. Right-click **`.env`** → **Open with** → **Notepad** (or your usual text editor).
5. Find the line that looks like:
   ```text
   TWITCH_STREAM_KEY=
   ```
6. **After** the `=` sign, **paste** your stream key **with no spaces** and **no quotes**:
   ```text
   TWITCH_STREAM_KEY=paste_your_key_here
   ```
7. Save the file (**Ctrl+S**) and close Notepad.

**If you can’t name a file `.env`:**  
Save as `env` in Notepad, then in File Explorer rename it to `.env` (confirm if Windows warns you about changing the extension).

---

### Step 4: Install the streambox program (one time per folder)

1. Open your **streambox** folder in File Explorer.
2. Click the **address bar** at the top, type `powershell`, press **Enter**.  
   A blue PowerShell window opens **already pointing at** that folder.
3. Run:
   ```powershell
   python -m pip install -e .
   ```
   Wait until it finishes without errors.

---

### Step 5: Optional quick test (does not go live to Twitch)

This checks that the episode list and commands work. **You do not need a stream key in `.env` for this.**

```powershell
python -m streambox run --random --dry-run
```

You should see text including `random pick:` and `catalog_id=…`. To test **one fixed** episode instead:

```powershell
python -m streambox run --catalog-id EP-001 --dry-run
```

If you see an error about “Catalog not found”, make sure PowerShell’s current folder is the **streambox** folder (the one that contains `source`).

---

### Step 6: Start a real stream to Twitch

1. Make sure **Step 3** is done: `.env` contains your real `TWITCH_STREAM_KEY=...`.
2. Open PowerShell **in the streambox folder** (same trick as Step 4: address bar → type `powershell`).
3. Run **one episode you choose**, for example episode 1:
   ```powershell
   python -m streambox run --catalog-id EP-001
   ```

   Or stream a **random** episode from the list (only rows that have a YouTube link are considered):
   ```powershell
   python -m streambox run --random
   ```
   The window will print a line like `random pick: catalog_id=EP-042 …` so you know which one started.

4. **Play many episodes back-to-back (optional)** — same order as your spreadsheet (“marathon”), or keep picking at random:

   Specific start, **then EP-003, EP-004, …** and after the **last** row wraps to the **first** playable row:

   ```powershell
   python -m streambox run --catalog-id EP-003 --playlist
   ```

   Random first pick, **then another random** each time a video finishes successfully:

   ```powershell
   python -m streambox run --random --playlist
   ```

   `--playlist` is ignored with `--dry-run` (dry-run stays a single preview). **Ctrl+C** stops between episodes once the current encode has ended (or interrupts the relay run like before).

**Episode numbers:** `EP-001`, `EP-002`, etc. match the **catalog_id** column in `source\vod_index.csv`. Change the id after `--catalog-id` to pick a specific episode—or use **`--random`** instead of **`--catalog-id`** (don’t pass both).

**Stopping:** With **`--playlist`**, runs continue until FFmpeg or yt‑dlp fails, or you press **Ctrl+C** between episodes (or interrupt the encode in progress). Without **`--playlist`**, the relay stops after one episode—or use **Ctrl+C** anytime.

**Interrupt:** press **Ctrl+C** in PowerShell.

---

### If something goes wrong (common cases)

| What you see | What to try |
|----------------|-------------|
| `python` is not recognized | Install Python with **Add to PATH**, then **new** PowerShell window. |
| `ffmpeg` is not recognized | Install FFmpeg, then **new** PowerShell window. |
| `Catalog not found` | Run PowerShell from **inside** the streambox folder (where `source` lives), or use your full path to the CSV (advanced). |
| `TWITCH_STREAM_KEY is required` | Open `.env`, ensure the key is on the `TWITCH_STREAM_KEY=` line with no spaces around `=`. |
| Stream is wrong video / “other episode” | This project **normalizes** YouTube links and uses **`--no-playlist`** so playlist links in the spreadsheet don’t switch videos. Update to the latest streambox if you’re on an old copy. |
| Computer too slow / stutter | Try file mode: set `RELAY_MODE=file` in `.env`, or ask a helper to lower quality (see **Configuration** later in this file). |

Still stuck? Copy the **error message text** (not your stream key) and ask in your community channel.

---

## Stream title & go-live text (from the spreadsheet)

Every time you run the tool (including `--dry-run`), it **builds two strings** from the **same episode row** in `vod_index.csv`:

1. **Stream title** — Twitch’s broadcast title field (shown on your channel browse page).
2. **Go-live promo text** — plain text meant for copying into Twitch’s **“notify followers when I go live”** style messaging (whatever your workflow uses—phone app prompt, Creator sidebar, etc.).

You will always see something like:

```text
=== Twitch stream info (from catalog) ===
stream_title=...
go_live_notification_text:
...
```

**Saved file:** By default it also saves both strings to **`%TEMP%\mmm-tv-streambox\last_twitch_promo.txt`** (full path prints in PowerShell like `wrote promo copy:`). Share that folder with collaborators if they need the wording without scrolling the console.

**Automatic title on Twitch (optional — needs extra setup):** If you want the **broadcast title alone** to sync into Twitch via the official **[Helix API](https://dev.twitch.tv/docs/api/reference#modify-channel-information)** before FFmpeg starts:

1. Log in at [dev.twitch.tv](https://dev.twitch.tv/) and register a Developer **Application**. Note the **Client ID**.
2. Create an **OAuth user token** for your broadcast account that includes **`channel:manage:broadcast`**. Twitch documents several flows—the [authentication guide](https://dev.twitch.tv/docs/authentication/) is authoritative. Tokens are sensitive; treat them almost like passwords.
3. Put in `.env`:
   ```text
   TWITCH_CLIENT_ID=your_client_id
   TWITCH_ACCESS_TOKEN=oauth_token_from_step_2
   ```

If those two are absent, streaming still works—you would **copy/paste** the printed title into Twitch manually.

**Go-live follower notification caveat:** Twitch’s **public REST API** exposes **Modify Channel Information** (`title`, category / `game_id`, etc.). It does **not** document a stable field matching the follower **custom “notification when going live”** body in all clients (that UX is partly product-side). The tool therefore **writes the intended text into the promo file / console**, and optionally **writes the broadcast title**, so you paste the follower message where Twitch allows—or pass it onward to bots later.

Customize wording via templates in `.env` (defaults are sensible if omitted). Placeholders `{catalog_id}` `{title}` `{authors}` `{category}` `{release_date}` `{wiki_url}` `{download_url}`. Twitch titles clamp to **`TWITCH_TITLE_MAX_CHARS`** (default **140**). See [`.env.example`](.env.example).

---

## Technical overview (what’s happening)

Headless relay: **YouTube (yt-dlp)** → **FFmpeg (encode)** → **Twitch (RTMP)**. No OBS window.

### Stream-through (default)

```text
youtube_longplay URL  →  yt-dlp (stdout / pipe)  →  FFmpeg (encode)  →  RTMP  →  Twitch ingest
```

### File mode (optional)

```text
youtube_longplay URL  →  yt-dlp  →  temp file  →  FFmpeg -realtime …  →  RTMP  →  Twitch ingest
```

Twitch generally expects **H.264 + AAC**. YouTube often serves other formats, so FFmpeg **re-encodes**. Long episodes can be heavy on the CPU—**wired internet** helps.

---

## Install (technical summary)

- **Python** 3.10+
- **[FFmpeg](https://ffmpeg.org/)** available as `ffmpeg` in PowerShell
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** (`python -m pip install -U yt-dlp`)

From the project folder:

```text
pip install -e ".[dev]"
```

Editable install `.` is enough for daily use; `".[dev]"` adds pytest for developers.

Prefer:

```text
python -m streambox --help
```

so you never depend on Windows finding the `Scripts` folder.

YouTube URLs in the spreadsheet that bundle a **`list=` playlist** query are stripped to **one video id**, and yt-dlp always runs **`--no-playlist`** (this is unrelated to Streambox **`--playlist` autoplay**, which chains episodes after another).

---

## Run (CLI reference)

You **either** pick an episode **`--catalog-id EP-042`** **`or`** ask for **`--random`**. Those two choices cannot be combined.

Specific episode:

```text
python -m streambox run --catalog-id EP-001
```

Random episode from all rows that have a non-empty `youtube_longplay_url`:

```text
python -m streambox run --random
```

Optional fixed seed so “random” is repeatable (automation/tests):

```text
python -m streambox run --random --random-seed 12345
```

Dry-run with a specific episode (no Twitch key needed):

```text
python -m streambox run --catalog-id EP-001 --dry-run
```

Dry-run with a random pick:

```text
python -m streambox run --random --dry-run
```

**Autoplay** (`--playlist`): after each **successful** relay, starts another episode (**Ctrl+C** stops). Stops entirely if FFmpeg or yt-dlp fails.

- **`--catalog-id` + `--playlist`:** advances in **spreadsheet order** (only rows with a YouTube URL); from the **last** playable row, wraps to the **first**.
- **`--random` + `--playlist`:** picks a **new random** playable row each time; with `--random-seed`, one RNG serves the whole marathon and picks **avoid repeating** the same episode when several exist.

```text
python -m streambox run --catalog-id EP-010 --playlist
python -m streambox run --random --playlist
```

Ignored during `--dry-run` (dry-run stays a single preview).

Relay mode:

- **`pipe` (default):** stream-through.
- **`file`:** download to `%TEMP%\mmm-tv-streambox`, then stream (often more stable pacing).

Per run:

```text
python -m streambox run --catalog-id EP-001 --relay-mode file
```

```text
python -m streambox run --random --relay-mode file
```

```text
python -m streambox run --catalog-id EP-001 --playlist --relay-mode file
```

Other CSV location:

```text
python -m streambox run --catalog-id EP-001 --catalog-path C:\path\to\vod_index.csv
```

```text
python -m streambox run --random --catalog-path C:\path\to\vod_index.csv
```

---

## Configuration (environment variables)

| Variable | Description |
|----------|-------------|
| `TWITCH_STREAM_KEY` | Required for live relay (not for `--dry-run`) |
| `TWITCH_CLIENT_ID` | Twitch Developer app Client ID (`Modify Channel`) |
| `TWITCH_ACCESS_TOKEN` | User OAuth token with `channel:manage:broadcast` (keep secret like the stream key) |
| `TWITCH_BROADCASTER_ID` | Optional numeric id—if omitted, resolved from token via `/helix/users` |
| `TWITCH_GAME_ID` | Optional category / game id sent with `PATCH /helix/channels` |
| `TWITCH_API_STRICT` | If true, relay **abort** when Helix PATCH fails (`true` / `false`) |
| `TWITCH_TITLE_TEMPLATE` | Overrides default title recipe; placeholders below |
| `TWITCH_GO_LIVE_NOTIFICATION_TEMPLATE` | Overrides default go-live promo text (file + stderr) |
| `TWITCH_TITLE_MAX_CHARS` | Title clamp length (default 140—Twitch’s limit band) |
| `TWITCH_GO_LIVE_NOTIFICATION_MAX_CHARS` | Promo text clamp (default 420) |
| `TWITCH_PROMO_OUTPUT_PATH` | Where to write `last_twitch_promo.txt` (default: temp dir) |
| `RELAY_MODE` | `pipe` (default) or `file` |
| `CATALOG_PATH` | Default `source/vod_index.csv` (relative to where you run the command unless you pass `--catalog-path`) |
| `SOURCE_URL` | If set, **overrides** the CSV URL (testing only—remove when done) |
| `TWITCH_RTMP_BASE` | Default `rtmp://live.twitch.tv/app`; full URL is base + `/` + your stream key |

See [`.env.example`](.env.example) for optional encoding tweaks (`VIDEO_BITRATE`, `STREAMBOX_MAX_HEIGHT`, etc.).

**Tuning:** If the PC cannot keep up, lower `VIDEO_BITRATE`, `OUTPUT_FPS`, or `STREAMBOX_MAX_HEIGHT`.

---

## Exit codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | Config / catalog error |
| `2` | `yt-dlp` failure |
| `3` | FFmpeg failure |

---

## Source catalog (`source/`)

**File:** `source/vod_index.csv`

| Column | Description |
|--------|-------------|
| `catalog_id` | e.g. `EP-001` (what you pass to `--catalog-id`) |
| `title` | Episode title |
| `youtube_longplay_url` | Source video for yt-dlp |
| Other columns | Wiki / downloads / authors (for humans and future features) |

---

## Tests

```text
pip install -e ".[dev]"
pytest tests/
```

---

## Security

- Never share your **stream key**, **OAuth access token**, or commit a `.env` that contains them.
- The tool avoids printing your full Twitch URL with the key visible.

---

## Platform checklist

Follow **Twitch’s** rules for your channel (title, category, unattended streams, rebroadcast policies, etc.). This software only sends video; **you** choose what goes live.

---

## Deployment notes

- **Home PC / NAS / VPS:** good for long runs and wired upload.
- **Cloud containers:** possible, but realtime encoding needs enough CPU and a stable egress path.

---

## Roadmap

- [x] CLI + CSV + `pipe` / `file`
- [x] CSV-driven **stream title** (+ optional Helix PATCH) and **go-live promo** file
- [x] **Autoplay marathon** `--playlist` (sequential CSV order or chained random picks)
- [ ] Saved cursor / scheduling windows (`PLAN.md`)
- [ ] (If Twitch publishes it) follower go-live notification REST parity
- [ ] Dockerfile / Compose
- [ ] Optional hardware encoders (NVENC / AMF / QSV)

---

## License

Add a `LICENSE` file when you settle how this repository is shared.

---

## Related links

- [FFmpeg](https://ffmpeg.org/)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
