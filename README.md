# mmm-tv-streambox

Dieses Programm nimmt eine Folge aus unserer **Maniac-Mansion-Mania**-Longplay-Liste (auf YouTube) und **streamt sie erneut auf euren Twitch-Kanal** — ohne OBS zu öffnen. Es ist für die Community gedacht: Die Longplays sind **unsere** Kanalvideos, und die Spiele sind **nicht-kommerzielle Fan-Werke**, die die Szene seit vielen Jahren teilt.

Die Anleitung unten ist für **Windows** und für Menschen geschrieben, die **keine** Vollzeit-Entwickler sind. Wenn ihr die Schritte der Reihe nach macht, solltet ihr vom Stand „Ich habe den Ordner“ bis zu „Ich bin live auf Twitch“ kommen.

---

## Schnellstart unter Windows (Schritt für Schritt)

### Was ihr zuerst installieren müsst (drei kostenlose Tools)

Das Streambox-Programm ersetzt diese nicht; es **nutzt** sie im Hintergrund.

1. **Python 3.10 oder neuer**  
   - Download: [https://www.python.org/downloads/](https://www.python.org/downloads/)  
   - Bei der Installation die Option **„Add python.exe to PATH“** (oder ähnlich) **aktivieren**. Dann könnt ihr `python` in PowerShell eingeben.  
   - Nach der Installation PowerShell **schließen und neu öffnen**, dann prüfen:
     ```powershell
     python --version
     ```
     Es sollte etwa `Python 3.12.x` erscheinen. Wenn Windows `python` nicht erkennt: Python neu installieren und sicherstellen, dass die PATH-Option aktiv ist.

2. **FFmpeg**  
   - Kümmert sich um Video-/Audio-Encoding für Twitch.  
   - Für viele am einfachsten: Installation mit **winget** (in Windows 10/11 eingebaut). In PowerShell:
     ```powershell
     winget install --id Gyan.FFmpeg
     ```
     Wenn das nicht klappt: Im Netz nach **„FFmpeg Windows download“** suchen und einen **vertrauenswürdigen** Build nutzen (z. B. die offizielle Seite [ffmpeg.org](https://ffmpeg.org/download.html)) — Ziel ist, dass `ffmpeg` in einem **neuen** PowerShell-Fenster funktioniert:
     ```powershell
     ffmpeg -version
     ```

3. **yt-dlp**  
   - Lädt das YouTube-Video der gewählten Folge herunter.  
   - In PowerShell:
     ```powershell
     python -m pip install -U yt-dlp
     ```
   - Prüfen:
     ```powershell
     yt-dlp --version
     ```

---

### Schritt 1: Streambox-Ordner auf den PC legen

- Wenn ihr ein **ZIP** des Projekts habt: Irgendwo entpacken, wo ihr es wiederfindet, z. B.:  
  `C:\Users\EuerName\Desktop\mmm-tv-streambox`
- Der Ordner sollte mindestens enthalten:
  - einen Ordner `source` mit `vod_index.csv`
  - den Code-Ordner `streambox` und die Datei `pyproject.toml`

Merkt euch diesen Pfad — später öffnet ihr PowerShell **in genau diesem Ordner**.

---

### Schritt 2: Twitch-Streamschlüssel finden (im normalen Webbrowser)

Nutzt **Chrome, Edge oder Firefox am PC** (für diesen Schritt nicht die Twitch-App auf dem Handy).

1. Geht zu [https://www.twitch.tv](https://www.twitch.tv) und **meldet euch an** mit dem Account, der den Kanal **besitzt**, auf den ihr streamen wollt.
2. Oben rechts auf euer **Profilbild** klicken.
3. **Creator Dashboard** öffnen.
4. Im **linken Menü** unter **Einstellungen** den Punkt **Stream** wählen.
5. **Primären Stream-Schlüssel** suchen (manchmal unter „Stream key“ o. Ä.).
6. **Anzeigen** klicken (Twitch kann eine Bestätigung verlangen — normal).
7. **Kopieren**, damit der Schlüssel in der Zwischenablage liegt.

**Wichtig in einfachen Worten:**

- Der Stream-Schlüssel ist wie ein **Passwort**. Wer ihn hat, kann **einen Livestream auf euren Kanal schicken**.  
- **Nicht** in Discord, E-Mail, Screenshots oder den Chat posten.  
- Wenn jemand ihn gesehen haben könnte: Auf derselben Twitch-Seite **Zurücksetzen** für einen neuen Schlüssel, dann die `.env`-Datei anpassen (nächster Schritt).

---

### Schritt 3: Schlüssel speichern, wo das Tool ihn liest

1. Euren **Streambox**-Ordner im Explorer öffnen.
2. Die Datei **`.env.example`** suchen.  
3. **Kopieren** und die Kopie in **`.env`** **umbenennen** (genau so: Punkt, dann `env`, **kein** `.txt` am Ende).  
   - Wenn Windows „.txt“ versteckt, siehe Tipp unten.
4. Rechtsklick auf **`.env`** → **Öffnen mit** → **Editor** (oder euer üblicher Texteditor).
5. Die Zeile finden, die so aussieht:
   ```text
   TWITCH_STREAM_KEY=
   ```
6. **Hinter** dem `=` den Stream-Schlüssel **ohne Leerzeichen** und **ohne Anführungszeichen** einfügen:
   ```text
   TWITCH_STREAM_KEY=hier_euren_schluessel_einfuegen
   ```
7. Datei speichern (**Strg+S**) und Editor schließen.

**Wenn `.env` nicht als Name geht:**  
Im Editor als `env` speichern, im Explorer dann in `.env` umbenennen (Hinweis von Windows zur Dateiendung bestätigen).

---

### Schritt 4: Streambox installieren (einmal pro Ordner)

1. **Streambox**-Ordner im Explorer öffnen.
2. Oben in die **Adressleiste** klicken, `powershell` eintippen, **Enter**.  
   Ein blaues PowerShell-Fenster öffnet sich **bereits in diesem Ordner**.
3. Ausführen:
   ```powershell
   python -m pip install -e .
   ```
   Warten, bis es ohne Fehler durch ist.

---

### Schritt 5: Optionaler Kurztest (geht nicht wirklich live zu Twitch)

Prüft, ob die Episodenliste und die Befehle funktionieren. **Für diesen Test braucht ihr keinen Stream-Schlüssel in `.env`.**

```powershell
python -m streambox run --random --dry-run
```

Ihr solltet Text mit `random pick:` und `catalog_id=…` sehen. Zum Testen einer **festen** Folge:

```powershell
python -m streambox run --catalog-id EP-001 --dry-run
```

Meldung „Catalog not found“: PowerShell muss im **Streambox**-Ordner stehen (der `source` enthält), oder ihr nutzt den vollen Pfad zur CSV (fortgeschritten).

---

### Schritt 6: Echten Stream zu Twitch starten

1. **Schritt 3** erledigt: In `.env` steht euer echter `TWITCH_STREAM_KEY=...`.
2. PowerShell **im Streambox-Ordner** (wie Schritt 4: Adressleiste → `powershell`).
3. **Eine gewählte Folge**, z. B. Folge 1:
   ```powershell
   python -m streambox run --catalog-id EP-001
   ```

   Oder eine **zufällige** Folge aus der Liste (nur Zeilen mit YouTube-Link zählen):
   ```powershell
   python -m streambox run --random
   ```
   In der Ausgabe steht etwa `random pick: catalog_id=EP-042 …`, damit ihr wisst, was gestartet wurde.

4. **Viele Folgen nacheinander (optional)** — gleiche Reihenfolge wie die Tabelle („Marathon“) oder weiter zufällig:

   Fester Start, **dann EP-003, EP-004, …** und nach der **letzten** Zeile Sprung zur **ersten** spielbaren Zeile:

   ```powershell
   python -m streambox run --catalog-id EP-003 --playlist
   ```

   Erster Zufall, **danach jedes Mal ein neuer Zufall**, wenn ein Video **erfolgreich** durch ist:

   ```powershell
   python -m streambox run --random --playlist
   ```

   `--playlist` wird mit `--dry-run` ignoriert (Dry-Run bleibt eine Vorschau). **Strg+C** stoppt zwischen den Folgen, wenn das aktuelle Encoding fertig ist (oder unterbricht den Lauf wie gewohnt).

**Episodennummern:** `EP-001`, `EP-002` usw. entsprechen der Spalte **catalog_id** in `source\vod_index.csv`. `--catalog-id` anpassen für eine bestimmte Folge — oder **`--random`** statt **`--catalog-id`** (nicht beides zusammen).

**Stoppen:** Mit **`--playlist`** läuft es, bis FFmpeg oder yt-dlp scheitern oder ihr **Strg+C** zwischen Folgen drückt (oder den aktuellen Encode unterbrecht). Ohne **`--playlist`** endet der Relay nach einer Folge — **Strg+C** geht jederzeit.

**Abbrechen:** **Strg+C** in PowerShell.

---

### Wenn etwas schiefgeht (typische Fälle)

| Was ihr seht | Was ihr versucht |
|----------------|------------------|
| `python` wird nicht erkannt | Python mit **PATH** installieren, dann **neues** PowerShell-Fenster. |
| `ffmpeg` wird nicht erkannt | FFmpeg installieren, dann **neues** PowerShell-Fenster. |
| `Catalog not found` | PowerShell **im** Streambox-Ordner starten (wo `source` liegt), oder vollen CSV-Pfad nutzen (fortgeschritten). |
| `TWITCH_STREAM_KEY is required` | `.env` öffnen: Schlüssel in der Zeile `TWITCH_STREAM_KEY=` ohne Leerzeichen um `=`. |
| Falscher Stream / „andere Folge“ | Dieses Projekt **normalisiert** YouTube-Links und nutzt **`--no-playlist`**, damit Playlist-Links in der Tabelle nicht die Videos wechseln. Auf die neueste Streambox-Version aktualisieren, falls ihr eine alte Kopie habt. |
| PC zu langsam / Ruckeln | Dateimodus versuchen: `RELAY_MODE=file` in `.env`, oder Hilfe beim Qualitäts-Tuning (**Konfiguration** weiter unten). |

Immer noch fest? Die **Fehlermeldung** kopieren (**nicht** den Stream-Schlüssel) und in eurem Community-Kanal nachfragen.

---

## Streamtitel & Go-Live-Text (aus der Tabelle)

Bei jedem Lauf des Tools (auch mit `--dry-run`) werden **zwei Texte** aus der **gleichen Episodenzeile** in `vod_index.csv` gebaut:

1. **Streamtitel** — das Broadcast-Titel-Feld von Twitch (erscheint auf der Kanal-/Browse-Seite).
2. **Go-Live-Promotext** — Klartext zum Kopieren für **„Follower benachrichtigen, wenn ich live gehe“** (je nach Workflow: App-Hinweis, Creator-Seitenleiste usw.).

Es erscheint immer etwas in der Art:

```text
=== Twitch stream info (from catalog) ===
stream_title=...
go_live_notification_text:
...
```

**Gespeicherte Datei:** Standardmäßig landen beide Texte auch in **`%TEMP%\mmm-tv-streambox\last_twitch_promo.txt`** (der volle Pfad erscheint in PowerShell als `wrote promo copy:`). Den Ordner könnt ihr teilen, wenn andere den Wortlaut brauchen, ohne die Konsole zu scrollen.

**Automatischer Titel auf Twitch (optional — extra Setup):** Soll sich **nur der Broadcast-Titel** vor dem FFmpeg-Start über die offizielle **[Helix-API](https://dev.twitch.tv/docs/api/reference#modify-channel-information)** mit Twitch synchronisieren:

1. Bei [dev.twitch.tv](https://dev.twitch.tv/) anmelden und eine Developer-**Application** anlegen. Die **Client ID** notieren.
2. Einen **OAuth-User-Token** für euren Stream-Account erzeugen mit der Berechtigung **`channel:manage:broadcast`**. Twitch beschreibt mehrere Wege — die [Authentifizierungs-Doku](https://dev.twitch.tv/docs/authentication/) ist maßgeblich. Token geheim halten; fast wie ein Passwort behandeln.
3. In `.env` eintragen:
   ```text
   TWITCH_CLIENT_ID=eure_client_id
   TWITCH_ACCESS_TOKEN=oauth_token_aus_schritt_2
   ```

   Fehlen die beiden, funktioniert Streaming trotzdem — ihr **kopiert** den ausgegebenen Titel dann manuell nach Twitch.

**Hinweis Go-Live-Followerbenachrichtigung:** Die **öffentliche REST-API** von Twitch bietet **Modify Channel Information** (`title`, Kategorie / `game_id`, usw.). Ein **stabiles API-Feld** für den genauen **benutzerdefinierten Follower-„Go-Live“-Text** in allen Clients ist **nicht** überall dokumentiert (Teil Produkt/UI). Das Tool schreibt den **gewollten Text** deshalb in die Promo-Datei / Konsole und setzt optional den **Broadcast-Titel**, damit ihr die Follower-Nachricht dort einfügt, wo Twitch es erlaubt — oder sie später an Bots weitergebt.

Texte über Vorlagen in `.env` anpassen (Standard ist sinnvoll, wenn ihr nichts setzt). Platzhalter: `{catalog_id}` `{title}` `{authors}` `{category}` `{release_date}` `{wiki_url}` `{download_url}`. Titel werden auf **`TWITCH_TITLE_MAX_CHARS`** begrenzt (Standard **140**). Siehe [`.env.example`](.env.example).

---

## Technischer Überblick (was passiert)

Kopfloser Relay: **YouTube (yt-dlp)** → **FFmpeg (Encode)** → **Twitch (RTMP)**. Kein OBS-Fenster.

### Stream-Through (Standard)

```text
youtube_longplay-URL  →  yt-dlp (stdout / Pipe)  →  FFmpeg (Encode)  →  RTMP  →  Twitch-Ingest
```

### Dateimodus (optional)

```text
youtube_longplay-URL  →  yt-dlp  →  Temp-Datei  →  FFmpeg -realtime …  →  RTMP  →  Twitch-Ingest
```

Twitch erwartet in der Regel **H.264 + AAC**. YouTube liefert oft andere Formate, daher **re-encodiert** FFmpeg. Lange Folgen sind CPU-lastig — **Kabel-Internet** beim Upload hilft.

---

## Installation (technische Kurzfassung)

- **Python** 3.10+
- **[FFmpeg](https://ffmpeg.org/)** als `ffmpeg` in PowerShell verfügbar
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** (`python -m pip install -U yt-dlp`)

Im Projektordner:

```text
pip install -e ".[dev]"
```

Die editierbare Installation `.` reicht für den Alltag; `".[dev]"` ergänzt pytest für Entwickler.

Empfehlung:

```text
python -m streambox --help
```

So seid ihr nicht von Windows‘ `Scripts`-Ordner abhängig.

YouTube-URLs in der Tabelle mit **`list=`**-Playlist werden auf **eine Video-ID** gekürzt; yt-dlp läuft immer mit **`--no-playlist`** (das ist etwas anderes als Streambox-**`--playlist`**-Autoplay, das Folgen aneinanderreiht).

---

## Ausführen (CLI-Kurzreferenz)

Ihr wählt **entweder** eine Folge **`--catalog-id EP-042`** **oder** **`--random`**. Beides zusammen geht nicht.

Bestimmte Folge:

```text
python -m streambox run --catalog-id EP-001
```

Zufallsfolge aus allen Zeilen mit nicht-leerem `youtube_longplay_url`:

```text
python -m streambox run --random
```

Optional feste Seed für reproduzierbaren „Zufall“ (Tests/Automation):

```text
python -m streambox run --random --random-seed 12345
```

Dry-Run mit fester Folge (kein Twitch-Schlüssel nötig):

```text
python -m streambox run --catalog-id EP-001 --dry-run
```

Dry-Run mit Zufallswahl:

```text
python -m streambox run --random --dry-run
```

**Autoplay** (`--playlist`): Nach jedem **erfolgreichen** Relay startet die nächste Folge (**Strg+C** stoppt). Ende komplett, wenn FFmpeg oder yt-dlp fehlschlagen.

- **`--catalog-id` + `--playlist`:** Weiter in **Tabellenreihenfolge** (nur Zeilen mit YouTube-URL); von der **letzten** spielbaren Zeile zurück zur **ersten**.
- **`--random` + `--playlist`:** Jedes Mal **neuer Zufall**; mit `--random-seed` ein RNG für den ganzen Marathon, Wiederholungen der gleichen Folge werden vermieden, sobald mehrere existieren.

```text
python -m streambox run --catalog-id EP-010 --playlist
python -m streambox run --random --playlist
```

Bei `--dry-run` wird `--playlist` ignoriert (nur eine Vorschau).

Relay-Modus:

- **`pipe` (Standard):** Stream-Through.
- **`file`:** Download nach `%TEMP%\mmm-tv-streambox`, dann Stream (oft stabileres Timing).

Pro Lauf:

```text
python -m streambox run --catalog-id EP-001 --relay-mode file
```

```text
python -m streambox run --random --relay-mode file
```

```text
python -m streambox run --catalog-id EP-001 --playlist --relay-mode file
```

Andere CSV-Datei:

```text
python -m streambox run --catalog-id EP-001 --catalog-path C:\pfad\zu\vod_index.csv
```

```text
python -m streambox run --random --catalog-path C:\pfad\zu\vod_index.csv
```

**Ausgabeauflösung** (FFmpeg skaliert auf diese Höhe; Breite wird proportional berechnet):

| Preset | Höhe (px) |
|--------|-----------|
| 144p | 144 |
| 240p | 240 |
| 360p | 360 |
| 480p | 480 |
| **720p** | **720** (Standard) |
| 1080p | 1080 |

Pro Lauf (überschreibt `.env`):

```text
python -m streambox run --catalog-id EP-001 --resolution 480
python -m streambox run --random --resolution 1080
```

Dauerhaft in `.env`: `STREAMBOX_MAX_HEIGHT=480` (oder `720p` — das `p` ist optional). **`0`** oder **`off`**: keine Skalierung (Quellauflösung von YouTube, sofern FFmpeg sie verarbeiten kann).

---

## Konfiguration (Umgebungsvariablen)

| Variable | Beschreibung |
|----------|--------------|
| `TWITCH_STREAM_KEY` | Pflicht für Live-Relay (nicht bei `--dry-run`) |
| `TWITCH_CLIENT_ID` | Client-ID der Twitch-Developer-App (`Modify Channel`) |
| `TWITCH_ACCESS_TOKEN` | User-OAuth-Token mit `channel:manage:broadcast` (geheim wie der Stream-Schlüssel) |
| `TWITCH_BROADCASTER_ID` | Optional numerische ID — sonst Auflösung über Token mit `/helix/users` |
| `TWITCH_GAME_ID` | Optional Kategorie-/Spiel-ID für `PATCH /helix/channels` |
| `TWITCH_API_STRICT` | Bei `true` bricht der Relay ab, wenn Helix-PATCH fehlschlägt (`true` / `false`) |
| `TWITCH_TITLE_TEMPLATE` | Überschreibt Standard-Titelvorlage; Platzhalter siehe unten |
| `TWITCH_GO_LIVE_NOTIFICATION_TEMPLATE` | Überschreibt Standard-Promotext (Datei + stderr) |
| `TWITCH_TITLE_MAX_CHARS` | Maximale Titellänge (Standard 140 — typische Twitch-Grenze) |
| `TWITCH_GO_LIVE_NOTIFICATION_MAX_CHARS` | Maximale Promo-Länge (Standard 420) |
| `TWITCH_PROMO_OUTPUT_PATH` | Wo `last_twitch_promo.txt` landet (Standard: Temp-Ordner) |
| `RELAY_MODE` | `pipe` (Standard) oder `file` |
| `CATALOG_PATH` | Standard `source/vod_index.csv` (relativ zum Arbeitsverzeichnis, außer `--catalog-path`) |
| `SOURCE_URL` | Setzen **überschreibt** die CSV-URL (nur Tests — danach wieder entfernen) |
| `TWITCH_RTMP_BASE` | Standard `rtmp://live.twitch.tv/app`; volle URL ist Basis + `/` + Stream-Schlüssel |
| `STREAMBOX_MAX_HEIGHT` | Ausgabehöhe: `144`, `240`, `360`, `480`, `720` (Standard), `1080`; `0`/`off` = keine Skalierung |

Optionale Encoding-Parameter in [`.env.example`](.env.example) (`VIDEO_BITRATE`, `FFMPEG_PRESET`, usw.).

**Tuning:** Wenn der PC nicht mithält: niedrigere Auflösung (`STREAMBOX_MAX_HEIGHT=360` oder `--resolution 360`), `VIDEO_BITRATE` oder `OUTPUT_FPS` senken.

---

## Exit-Codes

| Code | Bedeutung |
|------|-----------|
| `0` | Erfolg |
| `1` | Konfigurations- / Katalogfehler |
| `2` | `yt-dlp`-Fehler |
| `3` | FFmpeg-Fehler |

---

## Quell-Katalog (`source/`)

**Datei:** `source/vod_index.csv`

| Spalte | Beschreibung |
|--------|--------------|
| `catalog_id` | z. B. `EP-001` (Argument für `--catalog-id`) |
| `title` | Episodentitel |
| `youtube_longplay_url` | Quellvideo für yt-dlp |
| Weitere Spalten | Wiki / Downloads / Autoren (für Menschen und spätere Features) |

---

## Tests

```text
pip install -e ".[dev]"
pytest tests/
```

---

## Sicherheit

- **Stream-Schlüssel**, **OAuth-Access-Token** und `.env` mit echten Werten **niemals** teilen oder committen.
- Das Tool gibt die vollständige Twitch-URL mit sichtbarem Schlüssel möglichst nicht aus.

---

## Plattform-Checkliste

Haltet euch an die **Twitch-Regeln** für euren Kanal (Titel, Kategorie, unbeaufsichtigte Streams, Wiederholungs-/Rebroadcast-Richtlinien usw.). Diese Software sendet nur Video; **ihr** entscheidet, was live geht.

---

## Hinweise zum Betrieb

- **Heim-PC / NAS / VPS:** gut für lange Läufe und kabelgebundenen Upload.
- **Cloud-Container:** möglich, aber Echtzeit-Encoding braucht CPU und stabile Ausgangsanbindung.

---

## Roadmap

- [x] CLI + CSV + `pipe` / `file`
- [x] CSV-gesteuerter **Streamtitel** (+ optional Helix-PATCH) und **Go-Live-Promo**-Datei
- [x] **Autoplay-Marathon** `--playlist` (CSV-Reihenfolge oder verkettete Zufallswahlen)
- [ ] Gespeicherter Cursor / Planungsfenster (`PLAN.md`)
- [ ] (Falls Twitch es anbietet) REST-Parität für Follower-Go-Live-Benachrichtigung
- [ ] Dockerfile / Compose
- [ ] Optionale Hardware-Encoder (NVENC / AMF / QSV)

---

## Lizenz

Legt eine `LICENSE`-Datei an, wenn ihr festlegt, wie dieses Repository geteilt wird.

---

## Links

- [FFmpeg](https://ffmpeg.org/)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
