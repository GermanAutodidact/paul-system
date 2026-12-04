---
name: code-analyse
description: >-
  Erstellt aus lokalen Web-Apps, Apps oder Code-Repositories (sowie GitHub-URLs)
  mithilfe von Repomix ein komprimiertes, strukturiertes KI-Analyse- und
  Upgrade-Protokoll zur Übergabe an externe KIs (ChatGPT, Claude, Gemini, Grok).
  Use when analyzing a codebase, web app, or GitHub repo to generate a
  compressed architecture and upgrade protocol for multiple AIs. Don't use for
  single-file edits, pure git commits, or reviewing SKILL.md files themselves
  (use bugcheck-fix / "bugcheck&fix" for that).
metadata:
  version: 1.2-DE
  source: https://github.com/yamadashy/repomix
compatibility: Benötigt Node.js/npm (repomix CLI global oder via npx) und Python 3.10+.
---
# Code-Analyse (Repomix Multi-KI Analyse- & Upgrade-Protokoll)

Packt lokale Web-Apps, Software-Projekte oder GitHub-Repositories mit **Repomix** (`yamadashy/repomix`) standardmäßig **Tree-sitter-komprimiert ohne Kommentare** (`--compress --remove-comments`) in ein token-sparendes Übergabe-Paket inklusive eingebettetem Analyse- und Upgrade-Protokoll für andere KIs (ChatGPT, Claude, Gemini, Grok, DeepSeek) sowie einer kompakten Übergabe-Zusammenfassung (`<out-dir>/HANDOFF_SUMMARY.md`).

> [!IMPORTANT]
> **Sicherheits-Gate (Pflicht):**
> - Repomix prüft alle Dateien per integriertem **Secretlint** auf API-Keys, Tokens, Zertifikate und Passwörter. `--no-security-check` darf **niemals** ohne ausdrückliche Nutzerfreigabe verwendet werden.
> - `.env`, `.env.*` (außer `.env.example`), `node_modules/`, Build-Artefakte und Lockfiles werden standardmäßig ausgeschlossen.

---

## Workflow (Schritt für Schritt)

### 1. Ziel bestimmen
- **Lokales Projekt:** Absoluter Pfad zum Projektordner (z. B. `D:\Projekte\meine-webapp`).
- **GitHub-Repo:** Vollständige URL oder `owner/repo` (wird automatisch als `--remote` übergeben).
- **Ausgabeordner:** Standardmäßig `<PROJEKT>\_ai_handoff` bei lokalen Projekten oder `.\_ai_handoff_<NAME>` bei Remote-Repos (per `--out-dir` überschreibbar). `_ai_handoff/**` wird automatisch ignoriert, damit frühere Exports nicht doppelt eingepackt werden.

### 2. Paket & Analyseprotokoll generieren
Über [scripts/pack_for_ai.py](scripts/pack_for_ai.py) ausführen (`sys.dont_write_bytecode = True`, `--compress`, `--remove-comments`, `--token-count-tree` sowie bei Git-Repos `--include-logs` und bei lokalen Git-Repos `--include-diffs` sind immer fest aktiv):

```powershell
python "<skill-dir>/scripts/pack_for_ai.py" --target "<PROJEKTPFAD_ODER_GITHUB_URL>"
```

Optionale Parameter:
- `--style xml|markdown|json|plain` (Standard: `xml`)
- `--instruction upgrade|security|none|<pfad>` (Standard: `upgrade` -> [resources/prompts/upgrade_protocol.md](resources/prompts/upgrade_protocol.md); `security` -> [resources/prompts/security_audit.md](resources/prompts/security_audit.md))
- `--out-dir <pfad>` (Zielverzeichnis für Repomix-Paket und die Übergabe-Zusammenfassung)
- `--include "<glob1,glob2>"` / `--ignore "<glob1,glob2>"`
- `--token-tree-threshold <n>` (Mindest-Tokenzahl für den Token-Baum)

Weitere CLI-Hintergründe siehe [references/cli-reference.md](references/cli-reference.md).

### 3. Verifikation
Nach dem Lauf zwingend prüfen:
1. Exit-Code ist `0` und keine Secretlint-Warnungen wurden übergangen.
2. Die erzeugte Paketdatei (`*_repomix.xml` / `.md` / `.json`) sowie `<out-dir>/HANDOFF_SUMMARY.md` existieren und sind nicht leer.
3. Token-Gesamtzahl, Top-5 größte Token-Verbraucher und die KI-Kontextfenster-Eignung in der Übergabe-Zusammenfassung prüfen.

### 4. Übergabe an den Nutzer
- Klickbare `file://`-Links zur erzeugten Paketdatei und zur Übergabe-Zusammenfassung (`<out-dir>/HANDOFF_SUMMARY.md`) ausgeben.
- Dateianzahl, Dateigröße, Token-Schätzung, Top-5 Token-Verbraucher, KI-Eignung und erkannten Tech-Stack knapp zusammenfassen.
- Einen sofort kopierbaren 1-Zeilen-Startprompt für die anderen KIs beilegen.
