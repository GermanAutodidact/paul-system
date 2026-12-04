---
name: gdrive-skill-sync
description: Duplikatfreier, bidirektionaler Google-Drive-Abgleich für Antigravity-Skills zwischen Cloud-VM (Handy-/Web-Browser) und Windows Desktop App – prüft automatisch nach Skill-Änderungen oder auf Zuruf ("Google Drive Skills syncen / abgleichen") per SHA-256, aktualisiert bestehende Drive-Dateien per File-ID in-place (keine Duplikate) und unterstützt Reverse-Pull/-Sync über gdrive-CLI oder Google Drive für Desktop. Use when creating/updating a skill that should stay synced, or when the user asks to sync, push, or pull Antigravity skills with Google Drive across Cloud VM and Windows PC. Don't use for general Google Drive file/folder management unrelated to skills, Google Docs/Sheets/Slides editing, or GitHub code syncing.
metadata:
    version: 1.0-DE
compatibility: Benötigt Python 3.10+ (Standardbibliothek) sowie entweder die verbundene gdrive-CLI (Cloud-VM / CLI) oder einen lokalen Google-Drive-für-Desktop-Ordner (Windows/macOS/Linux).
---
# Google Drive Skill-Sync (Cloud-VM ↔ Windows Desktop App)

Synchronisiert lokale Skill-Ordner duplikatfrei mit dem Google-Drive-Ordner `Antigravity_Skills` über [sync_skills.py](scripts/sync_skills.py) – in beide Richtungen:
- **Cloud-VM (Handy-/Web-Browser) → Google Drive (`push`):** Prüft nach dem Erstellen oder Aktualisieren eines Skills sofort, ob er bereits auf Drive existiert, lädt nur neue Dateien hoch und aktualisiert geänderte Dateien **in-place per File-ID** (`gdrive mutate update`).
- **Windows Desktop App ↔ Google Drive (`pull` / `sync`):** Arbeitet direkt mit einem lokal gemounteten *Google Drive für Desktop*-Ordner (`--backend fs`) oder mit `gdrive` (`--backend gdrive`), um Cloud-Skills auf den PC zu holen oder PC-Änderungen zurück in die Cloud zu spiegeln.

> [!IMPORTANT]
> **Pflichtregeln:**
> 1. **Erst `--dry-run`, dann schreiben:** Vor jedem Schreibzugriff (`push`, `pull`, `sync`) immer zuerst `--dry-run` ausführen und den Aktionsplan prüfen. Drive-Mutationen erst ausführen, wenn der Nutzer den Abgleich bzw. Auto-Sync angefordert oder freigegeben hat.
> 2. **Keine Duplikate:** Niemals blind ein weiteres `upload` auf denselben Dateinamen absetzen. [sync_skills.py](scripts/sync_skills.py) vergleicht Inhalte per SHA-256 + `.skill-sync-manifest.json` und nutzt für vorhandene Drive-Dateien ausschließlich `gdrive mutate update <FILE_ID>`.
> 3. **Konfliktschutz:** Bei beidseitigen Änderungen meldet `--direction sync --prefer ask` standardmäßig einen Konflikt, statt still eine Seite zu überschreiben.

---

## Auslöser (Auto-Sync & Manueller Abgleich)

- **Automatischer Check nach Skill-Arbeit:** Sobald ein neuer Skill erstellt oder ein bestehender Skill geändert wurde, sofort mit `--dry-run --skill <name> --direction push` prüfen, ob auf Google Drive bereits ein Ordner existiert oder aktualisiert werden muss (bei ausdrücklicher Auto-Sync-Freigabe direkt ausführen, sonst kurz bestätigen lassen).
- **Manueller Abgleich (Cloud-VM oder Windows-PC):** Wenn der Nutzer z. B. *„Google Drive Skills syncen“*, *„Skills vom PC/aus der Cloud abgleichen“* oder *„Reverse-Sync am PC ausführen“* sagt.

---

## Workflow (Schritt für Schritt)

### 1. Backend prüfen & `--dry-run` (Read-Only) starten

1. **Cloud-VM / CLI (`--backend gdrive` oder `auto`):** Prüfen, ob `gdrive auth status` angemeldet ist. Falls die Anmeldung fehlt oder abgelaufen ist, **kein** interaktives Login starten, sondern `<plugin-card catalog-id="gdrive"></plugin-card>` auf einer eigenen Zeile ausgeben und den Nutzer um erneute Verbindung bitten.
2. **Windows Desktop App (`--backend fs` oder `auto`):** Falls die `gdrive`-CLI am Windows-PC nicht eingerichtet ist, automatisch oder per `--drive-dir <PFAD_ZU_ANTIGRAVITY_SKILLS>` gegen den lokalen *Google Drive für Desktop*-Ordner syncen.
3. **Vorschau erzeugen (immer mit `PYTHONDONTWRITEBYTECODE=1`):**
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/sync_skills.py --direction sync --dry-run
   ```
   Optionale Parameter:
   - `--direction push|pull|sync` (`push`: Lokal → Drive, `pull`: Drive → Lokal, `sync`: 2-Wege)
   - `--skill <skill-name>` (nur einen bestimmten Skill prüfen)
   - `--local-skills <pfad>` (falls ein abweichendes Skill-Verzeichnis genutzt wird)
   - `--drive-folder Antigravity_Skills` (alternativer Zielordner-Name auf Drive)
   - `--json` (maschinenlesbare Ausgabe)

### 2. Plan, Duplikate & Konflikte prüfen

- **Duplikat-Warnungen (`duplicate_warnings`):** Zeigt der Dry-Run bereits vorhandene Doppel-Dateien oder Doppel-Ordner auf Google Drive, diese vor weiteren Mutationen bereinigen oder explizit melden.
- **Beidseitige Konflikte (`conflicts`):** Wurde dieselbe Datei auf Drive und lokal unterschiedlich geändert, zeigt `--prefer ask` beide Zeitstempel (`local_mtime`, `remote_mtime`). Nur nach klarer Nutzervorgabe mit `--prefer local`, `--prefer drive` oder `--prefer newer` auflösen.

### 3. Abgleich ausführen (ohne `--dry-run`)

- **Von der Cloud-VM nach Google Drive (nach Erstellung/Update):**
  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/sync_skills.py --direction push --skill <skill-name>
  ```
- **Auf dem Windows-PC (Reverse-Pull aus Google Drive oder 2-Wege-Sync):**
  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/sync_skills.py --backend fs --drive-dir "<GOOGLE_DRIVE_ORDNER>" --direction pull
  ```
  Für beidseitigen Abgleich am Windows-PC `--direction sync --prefer ask` (oder `--prefer newer`, wenn immer die neuere Bearbeitung gewinnen soll) verwenden.

### 4. Verifikation & Abschluss

Nach jedem Sync prüfen:
1. Exit-Code ist `0` (`2` bedeutet ungelöster Konflikt im `--prefer ask`-Modus).
2. `duplicate_warnings` ist leer und keine `__pycache__/`- oder `.pyc`-Dateien wurden erzeugt oder hochgeladen.
3. Nach einem `pull` liegt `<ziel>/<skill-name>/SKILL.md` vollständig lokal vor.
4. Bei Änderungen an [sync_skills.py](scripts/sync_skills.py) selbst zusätzlich den integrierten Selbsttest ausführen:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/sync_skills.py --self-test
   ```
   Auf Deutsch knapp berichten, welche Skills/Dateien erstellt, aktualisiert oder übersprungen wurden.