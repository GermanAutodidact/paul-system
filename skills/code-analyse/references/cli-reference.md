# Repomix CLI Kurzreferenz

Quelle: `https://github.com/yamadashy/repomix`

In [scripts/pack_for_ai.py](../scripts/pack_for_ai.py) sind `--compress`, `--remove-comments`, `--token-count-tree`, `--include-logs` (bei Git-Repos), `--include-diffs` (bei lokalen Git-Repos) und die Secretlint-Prüfung standardmäßig immer aktiv.

## Wichtige CLI-Optionen

| Option | Wirkung |
| :--- | :--- |
| `--style <format>` | Ausgabeformat: `xml` (Standard, optimal für viele LLMs), `markdown`, `json`, `plain` |
| `-o, --output <pfad>` | Zieldatei für die gepackte Ausgabe |
| `--instruction-file-path <pfad>` | Bettet eine Markdown-/Textdatei mit Analyse-Anweisungen direkt zu Beginn des Pakets ein |
| `--compress` | Extrahiert per Tree-sitter nur Signaturen, Klassen, Interfaces und Funktionsköpfe (~70 % weniger Tokens; im Wrapper immer aktiv) |
| `--remove-comments` | Entfernt Code-Kommentare zur Token-Reduktion (im Wrapper immer aktiv) |
| `--token-count-tree [schwelle]` | Zeigt den Dateibaum mit Token-Zahlen pro Datei/Ordner (optional ab Schwellwert) |
| `--remote <url_oder_slug>` | Packt direkt ein entferntes GitHub-Repo (`https://github.com/user/repo` oder `user/repo`) |
| `--include "<globs>"` | Kommagetrennte Einschluss-Muster (z. B. `"src/**,package.json"`) |
| `-i, --ignore "<globs>"` | Kommagetrennte Ausschluss-Muster zusätzlich zu `.gitignore` / `.repomixignore` |
| `--include-logs` | Fügt Git-Commit-Historie hinzu (nur in Git-Repositories verwenden) |
| `--include-logs-count <n>` | Anzahl der berücksichtigten Git-Commits (Standard: 50, im Wrapper: 15) |
| `--include-diffs` | Fügt aktuelle Git-Diffs (Working Tree & Staged) hinzu (im Wrapper bei lokalen Git-Repos aktiv) |
| `--remove-empty-lines` | Entfernt Leerzeilen |
| `--no-security-check` | Deaktiviert Secretlint *(nur mit ausdrücklicher Freigabe nutzen!)* |
| `--skill-generate [name]` | Erzeugt direkt eine Agent-Skill-Ordnerstruktur aus einer Codebase |
| `--mcp` | Startet Repomix als MCP-Server |

## Projekt-Konfiguration
Pro Zielprojekt kann optional eine `<projekt>/repomix.config.json` abgelegt werden, um dauerhafte `include`/`ignore`-Regeln oder Ausgabeformate zu definieren.
