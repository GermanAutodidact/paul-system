# Adapter: OpenCode

> Ergänzt [PAUL-SYSTEM.md](../PAUL-SYSTEM.md) für OpenCode (`~/.config/opencode/`).

## 1. Zusammenspiel mit `KERNEL.md` / `AGENTS.md`
- OpenCode nutzt `rules/KERNEL.md` als SSOT (generiert in `AGENTS.md`, geschützt über Hook-Checks).
- **Keine ungeprüften Direkt-Edits an generierten `AGENTS.md`-Blöcken** ohne anschließende Validierung (`session_status.ps1` / Config-Gate), damit der SSOT-Drift-Check grün bleibt.
- **Vorrang bei Überforderung:** Im Ruhe- & Sortier-Modus von `PAUL-SYSTEM` pausieren optionale `K1/ASK`-Rückfragen, bis der eine nächste Minischritt geklärt ist.

## 2. Pfade & Sprachausgabe
- Globale OpenCode-Skills liegen unter `~/.config/opencode/skills/`.
- Aktiver Voice-Out (`tts-adapter/auto_speak.py`) profitiert im Alltags-/Denk-Modus direkt von **Achse B (Vorlese-Stil)** ohne Klammern, Schrägstriche und Tabellen.
