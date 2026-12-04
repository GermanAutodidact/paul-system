# Skill-Bibliothek (Zentraler Index)

```mermaid
flowchart TD
    S["paul-system/skills/ (Kanonische Quelle)"] --> M["sync.mjs (Node-Abgleich)"]
    M --> AG["Antigravity (~/.gemini/config/skills)"]
    M --> QO["Qoder & QBot (~/.qoder/skills)"]
    M --> AG2["Codex / Universal (~/.agents/skills)"]
    M --> OC["OpenCode (~/.config/opencode/skills)"]
```

Zentrale Sammlung portabler Agent-Skills nach dem offenen `SKILL.md`-Standard. Änderungen werden ausschließlich hier in `skills/` vorgenommen und per [sync.mjs](../sync.mjs) verteilt.

## Aktive Skills

| Skill | Status | Zweck |
|---|---|---|
| [paul-system](paul-system/SKILL.md) | aktiv | Lädt `PAUL-SYSTEM.md` und den passenden System-Adapter (Antigravity, Qoder/QBot, OpenCode, Web) |
| [youtube-transcript](youtube-transcript/SKILL.md) | aktiv, getestet | YouTube-Transkripte und JS-Webseiten mit Qoders In-App-Browser zuverlässig auslesen; direkte Video-Links |

## Neuen Skill anlegen

1. `_template/SKILL.md` in einen neuen Ordner unter `skills/<skill-name>/` kopieren.
2. Ordnername und Frontmatter-Feld `name` exakt angleichen (Kleinbuchstaben mit Bindestrich).
3. Kompaktes `flowchart TD`-Diagramm direkt unter die Hauptüberschrift setzen.
4. Skill testen und in diese `INDEX.md` eintragen.
5. Mit `node sync.mjs --force` global synchronisieren.

## Globale Zielpfade (Standard auf diesem System)

| Ziel-Name | Standard-Pfad | Abgedeckte Systeme |
|---|---|---|
| `antigravity` | `~/.gemini/config/skills` | Google Antigravity |
| `qoder` | `~/.qoder/skills` | Qoder Desktop, CLI, QBot |
| `agents` | `~/.agents/skills` | Codex, universeller `.agents`-Standard |
| `opencode` | `~/.config/opencode/skills` | OpenCode |
| `claude` *(optional)* | `~/.claude/skills` | Claude Code (`--all`) |
| `cursor` *(optional)* | `~/.cursor/skills` | Cursor (`--all`) |
| `copilot` *(optional)* | `~/.copilot/skills` | GitHub Copilot (`--all`) |
