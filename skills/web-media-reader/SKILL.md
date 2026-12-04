---
name: web-media-reader
description: >-
  Liest Webseiten, relevante Seitenbilder, verlinkte PDFs/Office-Dokumente sowie vollständige
  100-%-YouTube-Transkripte (inkl. Zeitstempel, Kapitel & Offline-Whisper-Fallback) aus —
  kombiniert schnelles Trafilatura-HTTP, MarkItDown, youtube-transcript-api/yt-dlp/faster-whisper
  und deinen echten Google Chrome Beta (über chrome-devtools MCP, ganz ohne Extra-Browser).
  Use when the user asks to read a webpage, extract full YouTube transcripts, download page images
  for visual inspection, convert linked PDFs to Markdown, or export web content ("Seite auslesen",
  "Link lesen", "Webseite als Markdown", "Bilder von Seite laden", "YouTube Transkript komplett",
  "Video zusammenfassen", "extract webpage", "full YouTube transcript").
  Don't use for bypassing CAPTCHAs, paywalls, or login gates, or for interactive UI form-filling
  (use the browser subagent for interactive browser workflows).
metadata:
  version: 1.1-DE
compatibility: Python 3.12 uv-Runtime unter D:\antigravity\tools\web-media-reader\.venv, Google Chrome Beta (chrome-devtools MCP), ffmpeg für Whisper-Fallback.
---
# Web-, Bilder- & YouTube-Media-Reader (Chrome Beta + 100 % YouTube)

```mermaid
flowchart TD
    URL["Eingabe-URL oder offener Chrome-Beta-Tab"] --> TYPE{"Quelle / Typ"}
    TYPE -->|"YouTube / Shorts"| YT["youtube-transcript-api -> yt-dlp -> faster-whisper (100 % Transkript)"]
    TYPE -->|"PDF / Office"| DOC["Microsoft MarkItDown"]
    TYPE -->|"Offene Webseite"| W1["Trafilatura + httpx (reines HTTP)"]
    W1 -->|"JS-Seite / Login / leer"| W2["Echter Google Chrome Beta (chrome-devtools MCP)"]
    TYPE -->|"Aktiver Chrome-Beta-Tab"| W2
    W2 -->|"--html-file"| CLEAN["Trafilatura + Bild-Extraktor (Pillow >= 200x200 px)"]
    W1 --> CLEAN
    YT --> OUT["Sauberes Markdown + Bilder + Export/Clipboard"]
    DOC --> OUT
    CLEAN --> OUT
```

> [!IMPORTANT]
> **Kein Extra-Browser & kein Bypass:** Niemals Playwright/Chromium oder andere Headless-Browser herunterladen oder starten. Braucht eine Seite JavaScript oder deinen Login (`needs_chrome_beta`, Exit-Code `3`), direkt deinen laufenden **Google Chrome Beta** über `chrome-devtools` MCP (`list_pages`, `select_page`, `new_page`, `evaluate_script`, `take_screenshot`) nutzen. Keine CAPTCHA-, Bot- oder Paywall-Umgehung (`blocked_*`, Exit-Code `2` → sofort transparent melden).

## Standard-Aufrufe

Immer über die isolierte `uv`-Umgebung mit `PYTHONDONTWRITEBYTECODE=1` ausführen:

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
$py = "D:\antigravity\tools\web-media-reader\.venv\Scripts\python.exe"
$cli = "scripts/fetch_url.py"

# 1. Auto-Kaskade (Webseite, PDF oder YouTube 100 %)
& $py $cli "https://..."

# 2. Gerendertes DOM aus deinem echten Chrome-Beta-Tab verarbeiten (+ Bilder)
& $py $cli --html-file "<temp-tab.html>" --base-url "https://..." --images --export

# 3. YouTube 100-%-Transkript (optional --whisper bei Videos ohne Untertitel)
& $py $cli "https://www.youtube.com/watch?v=..." --mode youtube --lang de,en --export

# 4. Export für externe Gemini-App (+ Zwischenablage)
& $py $cli "https://..." --export --clipboard

# 5. Offline-Selbsttest
& $py $cli --self-test
```

## Kontext-Schutz & Verifikation

1. **Kontext-Schutz:** Lange Ausgaben (> 20.000 Zeichen) werden automatisch als Datei gespeichert und im Terminal gekürzt — bei Bedarf gezielt per `read_file` weiterlesen.
2. **Qualitäts-Check:** Exit-Code `0` prüfen (`2` = Block-Meldung, `3` = Chrome Beta MCP nutzen); bei YouTube-Transkripten den letzten Zeitstempel gegen die Videodauer prüfen (100 % Abdeckung).
3. **Hygiene:** Sicherstellen, dass keine `__pycache__`-Ordner entstehen.
