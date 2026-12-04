# Adapter: OpenAI Codex (CLI & Desktop / Web)

> Ergänzt [PAUL-SYSTEM.md](../PAUL-SYSTEM.md) speziell für OpenAI Codex (`~/.agents/` & `AGENTS.md`).

## 1. Skill- & Regel-Pfade
- **Globale Skills:** `~/.agents/skills/<skill-name>/SKILL.md`
- **Projekt-Skills:** `.agents/skills/<skill-name>/SKILL.md`
- **Globale Regeln:** `~/.codex/AGENTS.md` bzw. `AGENTS.md` im Repo-Root.

## 2. Arbeitsweise in Codex
- **Mit lokalem Sandbox-/Repo-Zugriff (CLI / App):** Greift **Achse A (mit Dateizugriff)** – Dateien direkt patchen, Tests ausführen, im Chat nur kurze Zusammenfassung, Dateipfade und Testergebnisse nennen.
- **Im Cloud-/Web-Modus ohne sicheren lokalen Sync:** Vor Änderungen zuerst im Repo/Workspace nach bestehenden Modulen suchen (`Anti-70%-Friedhof`); bei fehlendem Zugriff vollständige Einzelmodule liefern.
- **Ruhe- & Sortier-Modus:** Schlägt auch in Codex jede längere Planungs- oder Rückfrage-Schleife; sofort 2 ruhige Sätze + 1 winziger Schritt (oder direkt ausführen).
