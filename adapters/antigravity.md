# Adapter: Google Antigravity

> Ergänzt [PAUL-SYSTEM.md](../PAUL-SYSTEM.md) speziell für Antigravity (`~/.gemini/GEMINI.md` & `~/.gemini/config/`).

## 1. Speicherort-Regeln (strikt)
- **Einziger lokaler Ort für Git-Repos:** `D:\antigravity\repos\<repo-name>` (niemals Downloads auf `C:`).
- **Eigenständige Chrome-Extensions:** `D:\antigravity\chrome-extensions\<extension-name>`.
- **Bestehende Repos zuerst prüfen:** Vor Neubau zuerst lokal unter `D:\antigravity\repos\` und in `~/.gemini/config/skills/` nachsehen.

## 2. Konflikt-Auflösung mit Antigravity-Regeln
- **`ask_question`-Tool:** Bei echten Entscheidungen und mehrdeutigen Aufgaben interaktiv nutzen (max. 3 Fragen, je 2–4 Optionen, beste Empfehlung mit `(Recommended)` zuerst) – **aber im Ruhe- & Sortier-Modus von `PAUL-SYSTEM` komplett aussetzen.**
- **Mermaid `flowchart TD`:** Pflicht bei neuen/überarbeiteten `README.md`, `SKILL.md` und System-Erklärungen im Chat (kompakt, 8–12 Knoten, deutsche Labels in Anführungszeichen, keine HTML-Tags) – **im Ruhe-Modus und bei knappen Einmal-Fragen aussetzen.**

## 3. Sprachausgabe & Datei-Edits
- Antigravity nutzt optional einen lokalen TTS-Stop-Hook (`agy_tts_stop.py`), der Codeblöcke, Tabellen und tiefe Pfade vor dem Vorlesen filtert.
- Code/Bugfix-Antworten folgen **Achse A + Achse B (Code)**: Dateien direkt per Tool bearbeiten, keine unnötigen Voll-Datei-Dumps im Chat, im Begleittext knapp bleiben.
- Alltags-/Denk-Antworten folgen **Achse B (Vorlese-Stil)**: flüssige Hauptsätze ohne Klammern, Schrägstriche oder Aufzählungs-Wüsten.
