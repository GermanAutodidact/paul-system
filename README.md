# PAUL-SYSTEM — Zentrale Regel- & Skill-Bank

```mermaid
flowchart TD
    B["GitHub Bank (GermanAutodidact/paul-system)"] --> K["PAUL-SYSTEM.md (Systemneutraler Kern)"]
    B --> AD["adapters/ (Stecker pro Umgebung)"]
    B --> SK["skills/ (Portable SKILL.md-Bibliothek)"]
    K -->|"Raw-URL / Copy-Paste"| WEB["Web-Chatbots (ChatGPT, Claude, Gemini, Handy)"]
    AD --> AG["antigravity.md (D:/antigravity, ask_question, TTS)"]
    AD --> QO["qoder-qbot.md (Qoder Desktop, Mobile & QBot)"]
    AD --> OC["opencode.md (KERNEL v2.0 & AGENTS.md)"]
    SK -->|"node sync.mjs"| LOC["Globaler Sync (~/.gemini, ~/.qoder, ~/.agents, ~/.config/opencode)"]
```

Zentrale, weltweit erreichbare Quelle für Pauls universelle Arbeitsregeln, System-Adapter und portable Agent-Skills (`SKILL.md`).

## Architektur (2-Schichten-Prinzip)

1. **`PAUL-SYSTEM.md` (Universal-Kern):** 100 % werkzeug- und plattformneutral. Funktioniert in jedem Web-Chatbot, Mobil-Chat und Agentensystem ohne Ballast.
2. **`adapters/` (System-Stecker):** Übersetzen den Kern exakt auf die Besonderheiten einzelner Plattformen (Antigravity, Qoder/QBot, OpenCode, Web-Chats).
3. **`skills/` (Portable Skill-Bibliothek):** Standardisierte `SKILL.md`-Ordner nach dem offenen Agent-Skills-Standard inklusive zentralem [Skill-Index](skills/INDEX.md) und globalem Sync-Skript [sync.mjs](sync.mjs).

## Direkte Raw-URLs (für Chatbots, Mobile & Web-Fetch)

| Baustein | Direkte Raw-URL |
|---|---|
| **Universal-Kern** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/PAUL-SYSTEM.md` |
| **Adapter: Web-Chat / Mobile** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/adapters/web-chat.md` |
| **Adapter: Antigravity** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/adapters/antigravity.md` |
| **Adapter: Qoder & QBot** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/adapters/qoder-qbot.md` |
| **Adapter: OpenCode** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/adapters/opencode.md` |
| **Skill-Index** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/INDEX.md` |

## Lokaler Abgleich (Windows / macOS / Linux)

Ohne externe Pakete (reines Node.js ab v18):

```bash
# Vorschau (verändert nichts)
node sync.mjs --dry-run

# Neue Skills global in erkannte Agenten kopieren
node sync.mjs

# Bestehende Ziel-Skills aus dieser Bank überschreiben/aktualisieren
node sync.mjs --force

# Nur bestimmte Agenten synchronisieren
node sync.mjs --force antigravity qoder opencode agents
```
