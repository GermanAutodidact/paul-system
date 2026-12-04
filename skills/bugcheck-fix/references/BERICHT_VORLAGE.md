# bugcheck&fix Abschlussbericht: <Projekt-/Skill-Name> (v<Version>)

**Ergebnis:** <Kurzfazit in 1–2 Sätzen>. Status: **0 offene Fehler** *(oder klar benannter Blocker nach max. 3 Fix-Versuchen)*. Behoben: **<n> P1-Fehler/Bugs (`[Verifiziert]`)**, **<m> P2-Stabilitäts-/Link-/Security-Befunde** und **<k> P3-Härtungen**.

> [!IMPORTANT]
> **Sicherheits-Snapshot & Diagnose-Sicherheit:**
> - **Snapshot vor Reparatur:** `<git status --short / Backup-Pfad im Temp-Ordner>`
> - **Diagnose-Sicherheit:** Alle Befunde und Verifikationen sind als **`[Verifiziert]`** (per Compiler, AST, Testlauf, Link-Check oder Reproduktion bestätigt) bzw. **`[Heuristik / Verdacht]`** gekennzeichnet.

## Geprüfter Umfang & Baseline
- **Ziel / Modus:** `<name>` (`app-code` / `git-repo` / `skill-folder`) | **Snapshot:** `<OK>`
- **Code- & Test-Checks (`audit_code.py`):** `<checked_py> .py`, `<checked_js> .js`, `<checked_ps1> .ps1`, TS: `<✅/—>`, Tests (`--run-tests`): `<pytest / npm test / —>`
- **Security-Scan-Coverage:** `<scanned_files>` Dateien geprüft (`.py`, `.sh`/`.bash`, `.js`/`.ts`, `.ps1`, `.env`, `.toml`, `.yaml`, `.json`, `.md`), `<skipped_files>` übersprungen.

---

## 🔴 Behobene Priorität 1: Bugs, Logikfehler, Syntax, Tests & Security

| # | Fundstelle (`Datei:Zeile`) | Evidenz / Problem (inkl. Regel-ID) | Umgesetzter Fix | Verifikation nach Fix |
|---|---|---|---|---|
| F1 | [`<datei>#L<z>`](file:///…) | `<Syntax-/Logikfehler / SV-P1-05..08>` | `<minimal-invasiver Fix>` | `skill_audit.py --run-tests --fail-on p1` → `Exit 0` |

## 🟠 Behobene Priorität 2: Stabilität, Lifecycle, Spec, Links & Formatierung

| # | Fundstelle (`Datei:Zeile`) | Evidenz / Problem (inkl. Regel-ID) | Umgesetzter Fix | Verifikation nach Fix |
|---|---|---|---|---|
| P2-1 | [`<datei>#L<z>`](file:///…) | `<SV-P2-01..12 / Exception / Timeout>` | `<konkreter Fix>` | `skill_audit.py --fail-on p2` → `Exit 0` |

## 🟡/🔵 Priorität 3 & 4: Struktur, Konsistenz & Hygiene
- <SSOT-Konsistenz (`SV-P3-10`: 30 Regeln `SV-P1-01`…`SV-P3-10` inkl. `SV-P1-07`, `SV-P1-08` und `SV-P2-12`), Claim-vs.-Reality (`SV-P3-09`), `__pycache__`/`.pyc`-Freiheit, Selbsttests>

---

## Fix-Loop & Abschluss-Verifikation

```mermaid
flowchart LR
  A["Snapshot / Backup"] --> B["Scan & Logikprüfung"]
  B --> C["Fix-Loop P1 -> P2 -> P3"]
  C --> D["Re-Test (--run-tests --fail-on p2)"]
  D -->|"Fehler > 0"| C
  D -->|"0 Fehler"| E["Abschlussbericht"]
```

- **Abschließender Prüflauf:** `skill_audit.py <ziel> --run-tests --fail-on p2` → **Exit 0 (0 Fehler verbleibend)**.
- **Änderungsübersicht (`git diff --stat`):** `<falls Git-Repo; Commit/Push nur nach separater Freigabe>`.
