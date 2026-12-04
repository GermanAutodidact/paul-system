---
name: chrome-extension-inspector
description: >-
  Liest Dateibäume, Manifeste, Permissions, Code-Architektur, Syntax-Status und
  installierte Extensions aus lokalen Chrome-Extension-Projekten (D:\antigravity\)
  sowie aus Google Chrome Beta deterministisch per Skript aus.
  Use when the user asks to inspect a Chrome extension directory tree, check
  manifest.json or permissions, list extensions installed in Chrome Beta, audit
  syntax/references, diff two extension versions, pack a clean upload ZIP, or
  launch/test an unpacked extension in Chrome Beta.
  Don't use for general web-app codebase analysis (use code-analyse) or generic
  web browsing/scraping tasks.
metadata:
  version: 1.0-DE
  browser: Google Chrome Beta
compatibility: Windows, Python 3.10+, optional Node.js für JS-Syntax-Check, Google Chrome Beta.
---

# Chrome Extension Inspector (Chrome Beta & D:\antigravity\)

Deterministisches Inspektor- und Audit-Werkzeug für lokale Chrome-Extensions (`D:\antigravity\chrome-extensions\` und `D:\antigravity\repos\`) sowie den **Google Chrome Beta Browser**. Alle Scans laufen über [scripts/chrome_ext_tool.py](scripts/chrome_ext_tool.py) (`python -B`, ohne `__pycache__` und ohne Token-Verschwendung).

> [!IMPORTANT]
> **Verbindliche Regeln:**
> - **Browser:** Immer **Google Chrome Beta** (`C:\Program Files\Google\Chrome Beta\Application\chrome.exe`, User Data unter `%LOCALAPPDATA%\Google\Chrome Beta\User Data`) ansprechen — niemals Stable Chrome voraussetzen.
> - **Speicherort:** Lokale Extensions und Repos gehören ausschließlich unter `D:\antigravity\` (`D:\antigravity\chrome-extensions\<name>` oder `D:\antigravity\repos\<repo>`).
> - **Datenschutz & Sicherheit:** Niemals Cookies, Passwörter, Tokens oder Login-Daten aus Chrome-Profilen auslesen. Bei erkannten Secret-Mustern ausschließlich Datei, Zeile und Mustername melden (niemals den Wert selbst).

---

## Schnellbefehle

Alle Befehle über Python mit `-B` ausführen (`<target>` akzeptiert Ordnerpfad, `manifest.json`-Pfad, 32-stellige Chrome-Beta-ID oder Namens-Teilstring):

| Aufgabe | Befehl |
| :--- | :--- |
| **Extensions auflisten** (lokal + Chrome Beta `Default`) | `python -B "<skill-dir>/scripts/chrome_ext_tool.py" list` |
| **Alle Profile scannen** (`json`) | `python -B "<skill-dir>/scripts/chrome_ext_tool.py" list --all-profiles --format json` |
| **Dateibaum & Token-Inventar** | `python -B "<skill-dir>/scripts/chrome_ext_tool.py" tree <target>` |
| **Vollständige Tiefenanalyse** (Manifest, Referenzen, APIs, Messages, Audit) | `python -B "<skill-dir>/scripts/chrome_ext_tool.py" inspect <target>` |
| **Nur Health-/Syntax-Audit** (`Exit 1` bei `ERROR`) | `python -B "<skill-dir>/scripts/chrome_ext_tool.py" audit <target>` |
| **Zwei Stände vergleichen** (z. B. Extension vs. Backup) | `python -B "<skill-dir>/scripts/chrome_ext_tool.py" diff <target_a> <target_b>` |
| **Saubere Upload-ZIP bauen** (mit Vorab-Audit, ohne Tests) | `python -B "<skill-dir>/scripts/chrome_ext_tool.py" pack <target>` |
| **Chrome Beta Status / Teststart** | `python -B "<skill-dir>/scripts/chrome_ext_tool.py" chrome-beta --status` |

Alle Parameter, Flags, Chrome-Beta-Codes (`location`, `disable_reasons`) und Beispiele stehen in [references/cli-reference.md](references/cli-reference.md).

---

## Arbeitsablauf

1. **Ziel finden:** Bei unklarem Namen oder ID zuerst `list` ausführen. Lokale Junctions (z. B. `D:\antigravity\chrome-extensions\my-extension`) werden automatisch mit ihrem kanonischen Repo-Pfad und der Chrome-Beta-ID dedupliziert.
2. **Struktur & Code auslesen:** Für Übersicht `tree`, für Architektur (`chrome.*`-APIs, `sendMessage`/`onMessage`, ES-Module, fehlende Dateien, Syntax-Check) `inspect <target>` nutzen.
3. **Qualität & Reload prüfen:** Mit `audit` Fehler (`ERROR`), MV3-Warnungen (`WARN`) und einen eventuellen `CHROME_BETA_RELOAD_NEEDED`-Drift zwischen Festplatten-Version und registriertem Service-Worker prüfen.
4. **In Chrome Beta testen:** Mit `chrome-beta --open-extensions --target <target>` direkt zur Extension in Chrome Beta springen oder per `--load-isolated <target>` risikofrei in einem frischen temporären Chrome-Beta-Profil testen.
