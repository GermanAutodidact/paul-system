---
name: bugcheck-fix
description: Abschließender Prüf- und Reparatur-Skill (Audit & Bugfix) für fertig programmierte Projekte, Apps, Skripte, KI-Skills und Repositories – sichert zuerst einen Snapshot, prüft Syntax, Compiler, Tests, Security und Programmierlogik systematisch durch und repariert alle Fehler direkt im Sofort-Fix-Loop inklusive Nachkontrolle, bis 0 Fehler übrig sind (P1–P4). Use when the user asks to review, audit, debug, fix or verify finished code, apps, scripts, skills or repos ("bugcheck&fix", "Code auf Fehler prüfen", "Bugs finden und reparieren", "Logik prüfen", "Skill überprüfen"). Don't use for inventing new product features or unrequested redesigns unrelated to bugfixing and quality assurance.
metadata:
    version: 1.7-DE
---
# bugcheck&fix (Snapshot → Scan & Logikprüfung → Sofort-Fix-Loop bis 0 Fehler)

Systematisches Vorgehen für die **abschließende Code-, Logik- und Qualitätsprüfung** von fertig programmierten Projekten, Apps, Skripten, KI-Skills oder Repositories. **Standard-Ausführungsmodus ist immer der Sofort-Fix-Loop bis 0 Fehler**: Sobald das Projekt geprüft wird, sichert der Skill zuerst den aktuellen Stand, spürt alle Bugs, Logikfehler, Syntax-/Compiler- und Sicherheitsprobleme auf (**P1–P4**) und behebt sie iterativ inklusive Nachtest, bis sämtliche Prüfungen grün sind.

> [!IMPORTANT]
> **Grundregeln:**
> 1. **Sicherheits-Snapshot vor jeder Reparatur (Pflicht):** Vor dem allerersten Datei-Edit im Git-Repo `git status --short` und `git diff --stat` festhalten (fremde Änderungen niemals überschreiben); bei Nicht-Git-Ordnern die betroffenen Dateien vorab in ein zeitgestempeltes Backup-Verzeichnis im System-Temp (`%TEMP%\bugcheck_backup_<projekt>_<zeitstempel>\` bzw. `/tmp/bugcheck_backup_...`) kopieren.
> 2. **Zweck, Claim-vs.-Reality & Widersprüche klären:** Bei KI-Skills zusätzlich `name`, `description` (`Use when` / `Don't use`), Ziel-Domäne, Anspruch vs. Wirklichkeit (`SV-P3-09`) und innere Widersprüche prüfen. Bleiben Umfang oder Ziel mehrdeutig, zuerst gezielt nachfragen.
> 3. **Erst messen und belegen, dann reparieren:** Jeder Befund braucht einen harten Beleg (`Datei:Zeile`, Tool-Ausgabe, Regel-ID oder Reproduktion) sowie Diagnose-Sicherheit (`[Verifiziert]` vs. `[Heuristik / Verdacht]`).
> 4. **Immer Sofort-Fix-Loop bis 0 Fehler (Anti-Scope-Creep):** Alle bestätigten Fehler (**P1 → P2 → P3**) direkt ohne Zwischenstopp reparieren und nach jedem Fix-Block nachprüfen, bis **0 Fehler** verbleiben. **Keine** neuen Produkt-Features oder unangeforderten Redesigns einbauen!
> 5. **Sicherheitsbremse & Git-Disziplin:** Klemmt ein einzelner Fehler nach maximal **3 Reparatur-Versuchen**, Loop für diesen Punkt stoppen und exakte Ursache/Diagnose melden. Datei-Reparaturen laufen direkt durch; `git commit` und `git push` erfolgen weiterhin nur nach ausdrücklicher Freigabe (sofern nicht explizit angefordert).
> 6. **Größen-Proportionalität:** Kleine Skills/Skripte (< 15k Tokens, 1–3 Dateien) nicht unnötig splitten oder mit künstlichen TOCs überfrachten.

---

## Priorisierungs-Matrix

| Stufe | Kriterium | Beispiele |
|---|---|---|
| **🔴 P1** | Kaputter Code, Testfehler, Absturz oder kritische Sicherheitslücke | Python-/JS-/TS-/PowerShell-Syntax- und Compilerfehler (`SV-P1-07`), fehlgeschlagene Projekt-Tests (`SV-P1-08`), Logikfehler, `None`/`null`-Abstürze, `sudo`/`apt-get` in Sandbox (`SV-P1-03`), Unicode-Tag-Smuggling / Bidi-Overrides (`SV-P1-04`), AST-/Skript-Risiken (`eval`/`exec`/`shell=True`, `SV-P1-05`), Hardcoded Secrets (`SV-P1-06`) |
| **🟠 P2** | Blockiert Ausführung, Ressourcen oder Lesbarkeit/Links | Fehlende Error-Timeouts, verschluckte Exceptions, Prozess-Lifecycle-/Orphan-Schutz (`SV-P2-12`), defekte Links/`#Anker` (`SV-P2-01`), tote Verweise (`SV-P2-02`), Orphan-Files (`SV-P2-03`), Mermaid-/Format-Lint (`SV-P2-04`/`SV-P2-05`), `agentskills.io`-Spec (`SV-P2-09`), Zero-Width-Zeichen (`SV-P2-10`), unbegründete `audit-ok`-Marker (`# audit-ok: <Begründung>`, `SV-P2-11`), `__pycache__`/`.pyc`-Junk (`SV-P2-08`) |
| **🟡 P3** | Effizienz, Kontext-Budget & Plattform-Tauglichkeit | Purpose-vs.-Architektur-Drift (`SV-P3-09`), Versions-/Regel-Inkonsistenz (`SV-P3-10`), Cross-Language-Contamination (`SV-P3-06`), fehlende DE/EN-Trigger (`SV-P3-02`), hardcoded Plattform-Pfade (`SV-P3-03`), Budget-/TOC-Warnungen (`SV-P3-04`), Eval-Leakage (`SV-P3-08`) |
| **🔵 P4** | Nachhaltige Qualitätssicherung & Hygiene | `evals/cases.json` (inkl. Negative-Trigger & Adversarial-Fällen), ausgebaute Selbsttests, CI-Validator (`--fail-on`, `--sarif`), `LICENSE`/`NOTICE.md`/`CHANGELOG.md` |

---

## Phase 1 – Sicherheits-Snapshot & automatischer Scan

1. **Snapshot anlegen:**
   - **Git-Repo:** `git status --short` erfassen (Ausgangszustand dokumentieren, fremde uncommitted Änderungen unberührt lassen).
   - **Kein Git-Repo:** Vor dem ersten Bearbeiten betroffene Dateien bzw. Projektstand in ein zeitgestempeltes Backup-Verzeichnis im System-Temp sichern, damit jeder Fix rückgängig gemacht werden kann.
2. **Automatisiertes Prüf-Skript direkt im Terminal starten** (`<skill-dir>/scripts/skill_audit.py` mit `PYTHONDONTWRITEBYTECODE=1`; Skripte **nicht** zusammen mit Referenzen laden, um das 46-KB-Limit nicht zu reißen — bei Bedarf nur `references/PRUEFKATALOG.md` und `references/BERICHT_VORLAGE.md` lesen):
   ```bash
   python3 <skill-dir>/scripts/skill_audit.py <ziel-ordner> --run-tests --fail-on p2
   ```
   Weitere nützliche Optionen:
   ```bash
   python3 <skill-dir>/scripts/audit_code.py <ziel-ordner> --run-tests       # Reiner Code-Syntax-, Compiler- & Test-Check
   python3 <skill-dir>/scripts/skill_audit.py <ziel-ordner> --sections       # inkl. Abschnittsgrößen aller Markdown-Dateien
   python3 <skill-dir>/scripts/skill_audit.py <ziel-ordner> --report-draft   # Vorbefüllter Abschlussbericht nach BERICHT_VORLAGE.md
   python3 <skill-dir>/scripts/skill_audit.py <ziel-ordner> --sarif          # SARIF 2.1.0 für GitHub Code Scanning
   python3 <skill-dir>/scripts/skill_audit.py <ziel-ordner> --json           # Maschinenlesbar inkl. Regel-IDs
   python3 <skill-dir>/scripts/skill_audit.py --rules                        # Alle 30 stabilen Regel-IDs (SV-P1-01…SV-P3-10)
   ```
   Prüft deterministisch über `skill_audit.py` und die Module `audit_code.py`, `audit_security.py`, `audit_quality.py` sowie `audit_sarif.py`: Python-/JS-/TS-/PowerShell-Syntax (`SV-P1-07`), Projekt-Tests (`pytest` / `npm test`, `SV-P1-08`), Security & Secrets (`.py`, `.sh`, `.js`/`.ts`, `.ps1`, `.env`, `.toml`, `.yaml`, `.json`, `.md`), Unicode-/Bidi-Smuggling, Prozess-Lifecycle (`SV-P2-12`), Links/Anker, Orphans, Spec-Konformität sowie `SV-P3-09`/`SV-P3-10`.

## Phase 2 – Code-, Logik- & Tiefenprüfung

1. **Systematischer Durchlauf entlang `references/PRUEFKATALOG.md`:**
   - **Für Programm-Code / Apps / Skripte (Standard):** Insbesondere Sektion **H (Programmierlogik, Datenfluss & Laufzeit-Bugs)** sowie **A–C** abarbeiten (Kontrollfluss, Bedingungen, Randfälle, Null-/Typ-Sicherheit, Async/`await`, Error-Handling, API-/Import-Schnittstellen, Windows-Pfad-/Encoding-Fallen).
   - **Für KI-Skills / Doku-Repos (Spezialmodus bei vorhandener `SKILL.md`):** Zusätzlich Gate **0** und **D–G** prüfen (`name`, `description`, `Claim-vs.-Reality`, `evals/cases.json`, TOC/Budget).
2. Jeden Verdacht vor dem Eingriff per Suche/`read_file` am Code belegen (`Datei:Zeile`, exakter Nachweis) und alle betroffenen Kopien notieren.

## Phase 3 – Sofort-Fix-Loop bis 0 Fehler (verpflichtend)

1. **Gezielte Reparatur in Reihenfolge P1 → P2 → P3:**
   - **Code & Logik (P1/P2):** Syntax-, Compiler-, Test- und Logikfehler minimal-invasiv beheben; `except: pass` / fehlende Timeouts / kaputte Randfälle schließen; Sicherheits-/Unicode-/AST-Befunde bereinigen (Ausnahmen nur mit `# audit-ok: <Begründung>` bzw. `// audit-ok: <Begründung>`).
   - **Prozess-Lifecycle (`SV-P2-12`):** Fehlenden Schutz gegen verwaiste/doppelte Prozesse direkt nachrüsten (`atexit`/`signal`-Cleanup, Parent-PID-Watchdog, `daemon_threads = True`, Timeout-geschütztes `.terminate()`/`.wait(timeout)`).
   - **Struktur & Hygiene (P2/P3/P4):** Tote Verweise reparieren, Orphan-Files verlinken oder bereinigen, große Markdown-Module bei Bedarf mit `<skill-dir>/scripts/add_toc.py <datei>` (`--check`) strukturieren, Version & Regel-Zählung (`SV-P3-10`) synchron halten und `__pycache__`/`.pyc`-Reste entfernen (`PYTHONDONTWRITEBYTECODE=1` / `sys.dont_write_bytecode = True`).
2. **Sofortige Verifikation nach jedem Fix-Block (Schleife bis 0 Fehler):**
   - Nach jeder Änderung erneut `skill_audit.py <ziel-ordner> --run-tests --fail-on p2` sowie vorhandene Projekt-Tests, Builds und Skript-Selbsttests (`audit_code.py --self-test`, `audit_sarif.py --self-test`, `skill_audit.py --self-test`) ausführen.
   - Werden noch Fehler oder neu entstandene Regressionen gemeldet, direkt zurück in Schritt 1 — **so lange wiederholen, bis 0 Fehler übrig sind** (Sicherheitsbremse: max. **3 Fix-Versuche** für denselben hartnäckigen Fehler, danach exakten Blocker mit Diagnose melden).

## Phase 4 – Abschlussbericht & Git-Checkpoints

1. **Abschlussbericht ausgeben:** Zusammenfassung nach `references/BERICHT_VORLAGE.md` mit Snapshot-/Backup-Pfad, Tabelle aller behobenen Fehler (`Datei:Zeile`, Problem/Regel-ID, umgesetzter Fix, Testergebnis), Bestätigung **`0 offene Fehler`** sowie `git diff --stat` (bei Git-Repos).
2. **Git-Checkpoints (falls Git-Repo):** Datei-Änderungen wurden im Fix-Loop direkt abgeschlossen; für `git add <datei1> <datei2>` → `git commit` → `git push` (plus `gh run watch <id> --exit-status`) vorab explizite Freigabe einholen, sofern nicht bereits im Auftrag enthalten.
