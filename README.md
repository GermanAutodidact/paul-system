# PAUL-SYSTEM — Zentrale Regel- & Skill-Bank

```mermaid
flowchart TD
    B["GitHub Bank (GermanAutodidact/paul-system)"] --> K["PAUL-SYSTEM.md (Systemneutraler Kern)"]
    B --> AD["adapters/ (Antigravity, Qoder, Codex, OpenCode, Web)"]
    B --> SK["skills/ + registry.json (23 öffentliche Skills)"]
    PRIV["Private Bank (paul-system-private)"] --> PSK["5 private / lokale Skills"]
    K & SK -->|"Raw-URLs"| WEB["Web-Chatbots & Handy"]
    SK & PSK -->|"node sync.mjs --force"| LOC["Globaler Sync (~/.gemini, ~/.qoder, ~/.agents, ~/.config/opencode)"]
```

Zentrale, weltweit erreichbare Quelle für Pauls universelle Arbeitsregeln, System-Adapter und seine gesamte portable Skill-Bibliothek (`SKILL.md`).

## Architektur (2-Schichten-Prinzip + Public/Private-Trennung)

1. **`PAUL-SYSTEM.md` (Universal-Kern):** 100 % werkzeug- und plattformneutral. Funktioniert in jedem Web-Chatbot, Mobil-Chat und Agentensystem ohne Ballast.
2. **`adapters/` (System-Stecker):** Übersetzen den Kern exakt auf Antigravity, Qoder/QBot, OpenAI Codex, OpenCode und Web-Chats.
3. **`skills/` + `registry.json` (Gesamtkatalog):** Alle öffentlichen Technik-, Workflow- und Wissens-Skills inklusive skill-eigener `adapters/cross-agent.md`, zentralem [Skill-Index](skills/INDEX.md) und maschinellem Katalog [registry.json](registry.json).
4. **`GermanAutodidact/paul-system-private` (Privates Begleit-Repo):** Hält persönliche, NSFW- und rein PC-lokale Skills getrennt, synct lokal über dasselbe `sync.mjs` mit und spiegelt für Web-Connectoren (Gemini Web / ChatGPT / Claude) privat nach Google Drive (`Paul_Private_Skills`).

## Direkte Raw-URLs (für Chatbots, Mobile & Web-Fetch)

| Baustein | Direkte Raw-URL |
|---|---|
| **Universal-Kern** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/PAUL-SYSTEM.md` |
| **Gesamter Skill-Katalog (JSON)** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/registry.json` |
| **Skill-Index (Markdown)** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/INDEX.md` |
| **Adapter: Web-Chat / Mobile** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/adapters/web-chat.md` |
| **Adapter: Antigravity** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/adapters/antigravity.md` |
| **Adapter: Qoder & QBot** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/adapters/qoder-qbot.md` |
| **Adapter: Codex** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/adapters/codex.md` |
| **Adapter: OpenCode** | `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/adapters/opencode.md` |

## Lokaler Abgleich (Windows / macOS / Linux)

Ohne externe Pakete (reines Node.js ab v18):

```bash
# Vorschau (Public + Private, falls ../paul-system-private existiert)
node sync.mjs --dry-run

# Index & registry.json neu erzeugen und alle Skills global synchronisieren
node sync.mjs --build-index --force

# Nur Public- oder nur Private-Skills abgleichen
node sync.mjs --only-public --force
node sync.mjs --only-private --force

# Nur bestimmte Agenten synchronisieren
node sync.mjs --force antigravity qoder codex opencode
```
