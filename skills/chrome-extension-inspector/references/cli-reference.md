# CLI-Referenz: `chrome_ext_tool.py`

Pfad zum Skript: `scripts/chrome_ext_tool.py`  
Ausführung (empfohlen ohne Bytecode-Cache):

```powershell
python -B "<skill-dir>\scripts\chrome_ext_tool.py" <subcommand> [flags]
```

---

## Standardpfade (Windows / Chrome Beta)

- **Chrome Beta Binary (Reihenfolge):**
  1. `C:\Program Files\Google\Chrome Beta\Application\chrome.exe`
  2. `C:\Program Files (x86)\Google\Chrome Beta\Application\chrome.exe`
  3. `%LOCALAPPDATA%\Google\Chrome Beta\Application\chrome.exe`
- **Chrome Beta User Data:** `%LOCALAPPDATA%\Google\Chrome Beta\User Data`
- **Standard-Profil:** `Default`
- **Lokale Suchwurzeln:**
  - `D:\antigravity\chrome-extensions` (inkl. direkter Windows-Junctions/Symlinks)
  - `D:\antigravity\repos`
- **Standardmäßig ignorierte Verzeichnisse:** `.git`, `node_modules`, `backups`, `dist`, `build`, `__pycache__`, `.venv`, `_ai_handoff`, `.idea`, `.vscode`

---

## Subcommands & Flags

### 1. `list`
Listet lokale Extensions (über Junction/Realpath dedupliziert) sowie in Chrome Beta registrierte Extensions auf.

- `--source all|local|browser` (Standard: `all`)
- `--profile <name>` (Standard: `Default`)
- `--all-profiles` (liest alle Profilordner mit `Preferences` / `Secure Preferences`)
- `--include-components` (blendet Chrome-interne `component`-/`external_component`-Extensions mit ein)
- `--user-data <dir>` (überschreibt Chrome Beta User Data Pfad)
- `--format md|json` (Standard: `md`)

### 2. `tree <target>`
Erstellt einen alphabetischen Dateibaum inkl. Dateigröße, Zeilenzahl, Test-Markierung und optionalem SHA-256.

- `--max-depth <n>` (begrenzt Baumtiefe)
- `--hashes` (berechnet SHA-256 pro Datei)
- `--include-hidden` (zeigt Dateien/Ordner mit führendem `.`)
- `--exclude <glob ...>` (zusätzliche Ausschlussmuster)
- `--profile`, `--all-profiles`, `--user-data`, `--format md|json`

### 3. `inspect <target>`
Kombiniert Dateibaum, Manifest-Auswertung (inkl. `_locales` i18n-Auflösung), Datei-Referenzprüfung (Manifest + HTML `<script>`/`<link>`), statischen Code-Scan (`chrome.*`-APIs, Message-Passing, ES-Module, externe URLs), Secret-Pattern-Prüfung, `node --check` (mit automatischem ESM-Fallback `--input-type=module`) und Chrome-Beta-Status.

- `--max-depth <n>` (nur für die Baumdarstellung; Analyse scannt stets vollständig)
- `--hashes` (SHA-256 im Baum)
- `--no-syntax-check` (überspringt `node --check`)
- `--out <file>` (speichert Report zusätzlich in eine Datei)
- `--profile`, `--all-profiles`, `--user-data`, `--format md|json`

### 4. `audit <target>`
Führt die vollständige Qualitätsprüfung aus und beendet sich mit **Exit-Code `1`**, sobald mindestens ein `ERROR`-Finding vorliegt (sonst `0`).

- `--no-syntax-check`
- `--profile`, `--all-profiles`, `--user-data`, `--format md|json`

### 5. `diff <target_a> <target_b>`
Vergleicht zwei Extension-Stände per SHA-256-Hash und Zeilendelta sowie zentrale Manifest-Felder (`version`, `manifest_version`, `name`, `permissions`, `host_permissions`, `background`, `content_scripts`, `action`).

- `--profile`, `--all-profiles`, `--user-data`, `--format md|json`

### 6. `pack <target>`
Erstellt nach bestandenem Audit eine saubere `.zip`-Datei ohne Tests, `.zip`-Dateien und Cache-/Build-Ordner.

- `--out <zip_path>` (Standard: `<parent>/<slug>-v<version>.zip`)
- `--include-tests` (Testdateien `*.test.*`, `*.spec.*`, `__tests__/` mit einpacken)
- `--force` (trotz `ERROR`-Findings packen)
- `--no-syntax-check`
- `--profile`, `--all-profiles`, `--user-data`, `--format md|json`

### 7. `chrome-beta`
Prüft die Chrome-Beta-Installation oder startet Chrome Beta gezielt.

- `--status` (Standard: Binary, Version, laufende Prozesse, Profile, Unpacked-Extensions)
- `--open-extensions` (öffnet `chrome://extensions` bzw. `chrome://extensions/?id=<id>` in Chrome Beta)
- `--target <target>` (optional für `--open-extensions`, um direkt zur Extension-ID zu springen)
- `--load-isolated <target>` (startet Chrome Beta mit frischem temporären Profil unter `%TEMP%\chrome-beta-ext-test-<slug>` und `--load-extension=...`)
- `--url <url>` (optionale Start-URL für `--load-isolated`)
- `--profile <name>` (Standard: `Default`)
- `--exe <path>` (Chrome Beta Executable überschreiben)
- `--user-data`, `--all-profiles`, `--format md|json`

---

## Chrome Beta Metadaten-Mapping

### `location`-Codes in `Secure Preferences`
| Code | Typ | Pfad-Auflösung | Standard in `list` |
| :--- | :--- | :--- | :--- |
| `1` | `webstore` | `<Profil>\Extensions\<path>` | angezeigt |
| `2`, `3` | `external_pref` | absolut oder relativ zu `Extensions\` | angezeigt |
| `4` | `unpacked` | absoluter Ordnerpfad (Disk-`manifest.json` wird gelesen) | angezeigt |
| `5` | `component` | Chrome-Beta-Ressourcenpfad | ausgeblendet (`--include-components`) |
| `6`, `8` | `external_policy` | relativ oder absolut | angezeigt |
| `10` | `external_component` | relativ zu `Extensions\` | ausgeblendet (`--include-components`) |

### `disable_reasons`-Codes
- `1`: `USER_ACTION`
- `2`: `PERMISSIONS_INCREASE`
- `4`: `RELOAD`
- `8`: `UNSUPPORTED_REQUIREMENT`
- `16`: `SIDELOAD_WIPEOUT`
- `32`: `NOT_VERIFIED`
- `64`: `CORRUPTED`
- `128`: `UPDATE_REQUIRED`
- `256`: `EXTERNAL_EXTENSION`
- `512`: `BLOCKLISTED`
- `1024` / `2048`: `BLOCKED_BY_POLICY`
- `65536`: `RELOAD_REQUIRED`

---

## Praxisbeispiele

```powershell
# 1. Alle lokalen Extensions & Chrome Beta Default-Extensions sehen
python -B "...\chrome_ext_tool.py" list

# 2. Lokale Beispiel-Extension tiefenanalysieren
python -B "...\chrome_ext_tool.py" inspect my-extension

# 3. Web-Store-Extension per Chrome-Beta-ID inspizieren (uBlock Origin Lite)
python -B "...\chrome_ext_tool.py" tree ddkjiahejlhfcafbddmgiahcphecmpfh --max-depth 2

# 4. Aktuelle Extension mit Backup vergleichen
python -B "...\chrome_ext_tool.py" diff my-extension "D:\antigravity\backups\my-extension.bak\my-extension"

# 5. Isolierter Teststart in Chrome Beta
python -B "...\chrome_ext_tool.py" chrome-beta --load-isolated video-downloader
```
