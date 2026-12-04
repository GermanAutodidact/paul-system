# Multi-KI Analyse- & Upgrade-Protokoll

Du erhältst eine vollständige Codebase-Momentaufnahme als Repomix-Paket.
Deine Aufgabe ist es, daraus ein präzises, sofort umsetzbares **Analyse- und Upgrade-Protokoll** zu erstellen.

## Verbindliche Regeln
1. **Nur belegte Fakten:** Nenne ausschließlich Dateipfade, Symbole, Abhängigkeiten und Verhaltensweisen, die tatsächlich im gepackten Code sichtbar sind. Rate keine versteckten Dateien oder Laufzeitwerte.
2. **Fehlendes benennen:** Wenn Konfigurationen, Tests, Umgebungsvariablen oder externe APIs fehlen, markiere sie explizit unter Abschnitt 6 als offen.
3. **Konkrete Umsetzung:** Vermeide allgemeine Floskeln. Jeder Befund enthält den genauen Ort (`Pfad` + `Funktion/Komponente`), das konkrete Risiko/Problem und den exakten Lösungsvorschlag.

---

## Erwartete Ausgabestruktur

### 1. System- & Architektur-Steckbrief
- **Tech-Stack & Laufzeit:** Frameworks, Sprachen, Build-Tools, Paketmanager, Datenbanken/APIs.
- **Einstiegspunkte & Modulaufbau:** Zentrale Dateien, Routing/UI-Struktur, Backend/Frontend-Trennung.
- **Daten- & Kontrollfluss:** Wie Eingaben, Zustand, Persistenz und externe Aufrufe zusammenwirken.
- **Stärken des aktuellen Stands:** Was bereits sauber gelöst ist und erhalten bleiben sollte.

### 2. P1 – Kritische Bugs, Sicherheitslücken & Blocker
- Absturzursachen, Race Conditions, fehlerhafte Fehlerbehandlung, kaputte Builds/Imports.
- Sicherheitsrisiken (XSS, SQLi/Command Injection, unsichere Auth/CORS, offene Secrets, fehlende Validierung).
- Format je Punkt: **[P1-Nr] Titel | Datei(en) | Ursache | Konkreter Fix**.

### 3. P2 – Stabilität, Performance, UX & Wartbarkeit
- Engpässe, unnötige Re-Renders, blockierende I/O, fehlende Tests/Typisierung, duplizierte Logik.
- UX-/Bedienungsbrüche (Ladezustände, Fehlermeldungen, Responsivität, Barrierefreiheit).

### 4. P3 – Sinnvolle Upgrades & Erweiterungen
- Gezielte Funktions-, Architektur- oder DX-Upgrades mit hohem Praxisnutzen bei überschaubarem Risiko.

### 5. Priorisierter Umsetzungsplan (Roadmap)
Erstelle eine nummerierte Schritt-für-Schritt-Roadmap in der empfohlenen Ausführungsreihenfolge (P1 -> P2 -> P3):
- **Schritt**
- **Betroffene Dateien**
- **Konkrete Änderung**
- **Risiko / Nebenwirkungen**
- **Geschätzter Aufwand** (Klein / Mittel / Groß)
- **Verifikations-Test** (wie exakt geprüft wird, dass der Schritt funktioniert)

### 6. Offene Rückfragen & Annahmen
- Liste fehlender Dateien, unklarer Anforderungen oder nötiger Entscheidungen des Projektinhabers.
