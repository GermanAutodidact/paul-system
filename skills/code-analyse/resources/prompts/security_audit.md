# Multi-KI Sicherheits- & Hygiene-Audit

Führe auf Basis des gepackten Repomix-Snapshots ein strukturiertes Sicherheitsaudit (OWASP-orientiert) durch.

## Verbindliche Regeln
- Melde nur Schwachstellen, die sich konkret an Code-Stellen im Snapshot belegen lassen.
- Bewerte nach **P1 (Kritisch)**, **P2 (Hoch)**, **P3 (Mittel)** und **P4 (Härtung)**.

## Prüfbereiche
1. **Secrets & Konfiguration:** Hartcodierte Tokens/Passwörter, unsichere Defaults, `.env`-Umgang, Debug-Flags in Produktion.
2. **Authentifizierung & Autorisierung:** Session/JWT-Handling, fehlende Zugriffsprüfungen (IDOR), Privilegieneskalation.
3. **Input-Validierung & Injection:** XSS, CSRF, SSRF, Path Traversal, SQL/Command Injection, unsichere Deserialisierung.
4. **Netzwerk, CORS & Header:** Offene CORS-Wildcards, fehlende Security-Header/CSP, unverschlüsselte Endpunkte.
5. **Abhängigkeiten & Build-Hygiene:** Veraltete/riskante Pakete, unsichere Skripte, übermäßige Rechte.

## Erwartetes Ausgabeformat
1. **Kurz-Urteil & Risiko-Matrix** (P1–P4 Zähler).
2. **Detailbefunde** (`ID | Schweregrad | Datei & Symbol | Angriffspfad | Konkreter Patch`).
3. **Sofort-Maßnahmenplan** (was zuerst gefixt werden muss + jeweiliger Sicherheitstest).
