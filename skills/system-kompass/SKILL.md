---
name: system-kompass
description: >-
  Erzeugt per leichtgewichtigem Live-Scanner-Skript einen kompakten Echtzeit-Überblick über
  alle eigenen Antigravity-Skills (inkl. gebündelter Skripte), aktive und deaktivierte Plugins,
  MCP-Server, Hooks, Sidecars, globale Rules und lokale Workspace-Projekte sowie die wichtigsten
  Skill-Workflow-Ketten – ohne das Kontextfenster mit Volltexten zuzumüllen.
  Use when the user asks to check the system compass, inspect active skills/plugins/MCPs/hooks,
  find an existing script or capability across skills, or see how their Antigravity setup fits
  together ("System-Kompass", "Check deinen System-Kompass", "Was hast du alles", "Welche Skills
  und Plugins sind aktiv", "guck mal deine Skills an", "capability check").
  Don't use for editing plugin source code, general software development, or replacing a matching
  domain skill once identified.
metadata:
  version: 1.0-DE
compatibility: Benötigt Python 3.10+ (Standardbibliothek).
---
# System-Kompass (Live-Inventar & Workflow-Orchestrierung)

Statt dutzende Skill-Dokumente ins Kontextfenster zu laden, liefert [scan_setup.py](scripts/scan_setup.py) per **Progressive Disclosure** in Millisekunden einen kompakten Live-Überblick (~50 Zeilen). Erst danach werden gezielt die 1–2 benötigten Fach-Skills geöffnet (oder bei Tiefensuchen über viele Dateien an den `research`-Subagenten delegiert).

## Standard-Aufrufe

Immer mit `PYTHONDONTWRITEBYTECODE=1` ausführen, damit keine `__pycache__`-Reste entstehen:

```bash
# 1. Kompakter Live-Überblick (Skills, Plugins, Sidecars, MCP, Hooks, Rules, Projekte)
PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_setup.py

# 2. Gezielte Stichwort-Suche nach Fähigkeiten, Skripten oder Projekten
PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_setup.py --find "<stichwort>"

# 3. Einzelne Sektion oder JSON-Ausgabe
PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_setup.py --section plugins --json

# 4. Integrierter Selbsttest
PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_setup.py --self-test
```

## Workflow-Kompass (Skill-Kombinationen)

| Aufgabe / Ziel | Empfohlene Kette |
|---|---|
| Chrome-Extension bauen / prüfen | `chrome-extensions` + `chrome-extension-inspector` + `chrome-devtools` MCP → `bugcheck-fix` |
| Codebase-Analyse / Repo-Setup / Release | `code-analyse` / `fast-env-bootstrap` / `repo-consolidator` → `bugcheck-fix` → `gh-release-and-ci` |
| KI-Skill erstellen oder aktualisieren | `agy-customizations` → `bugcheck-fix` → `gdrive-skill-sync` (`--dry-run` zuerst) |
| Elektronik-Diagnose & Reparatur | `elektronik-reparatur-diagnose` (Handbuch + YAML-Fallstudien via Query-CLI) |
| Webseiten, Bilder & YouTube-Transkripte (100 %) | `web-media-reader` (Trafilatura / Chrome Beta MCP / MarkItDown / yt-dlp / Whisper) |
| Organische Synthese & Chemie | `organische-synthese-und-laborpraxis` + Plugin `chemistry` |
| 3D / Bildbearbeitung / Sticker / Blender | `universal-creator` + Sidecar `studio_panel` |
| Tiefensuche über viele Skill-Dateien | Delegation an den `research`-Subagenten (isoliertes Kontextfenster) |

## Verifikation & Abschluss

1. `scan_setup.py` bzw. `--self-test` endet mit Exit-Code `0`.
2. In der Ausgabe erscheinen **keine** Secret-Werte (nur `env`-Key-Namen) und es wurden **keine** `__pycache__`/`.pyc`-Dateien erzeugt.
3. Sobald der passende Fach-Skill identifiziert ist, direkt in dessen Workflow wechseln statt weitere Inventar-Dateien zu laden.
