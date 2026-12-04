---
name: paul-system
description: Aktiviert Pauls universelle Arbeits-, ADHS-Schutz-, Denk-, Rechen- und Stil-Regeln (PAUL-SYSTEM) inklusive dem passenden Adapter für Antigravity, Qoder/QBot, OpenCode oder Web-Chatbots. Use when starting a session without loaded system rules, when switching between code and everyday topics, or when Paul triggers Ruhe-Modus / Sortier das.
---

# PAUL-SYSTEM (Universal-Skill & Adapter-Router)

```mermaid
flowchart TD
    S["Start / Aufgabe"] --> R["Kern laden: PAUL-SYSTEM.md"]
    R --> T{"Welches System läuft?"}
    T -->|"Antigravity"| A1["Adapter: antigravity.md"]
    T -->|"Qoder / QBot"| A2["Adapter: qoder-qbot.md"]
    T -->|"Codex"| A3["Adapter: codex.md"]
    T -->|"OpenCode"| A4["Adapter: opencode.md"]
    T -->|"Web-Chat / Mobile"| A5["Adapter: web-chat.md"]
    A1 & A2 & A3 & A4 & A5 --> M["Ausführung nach Weiche (Umgebung x Thema)"]
```

## Overview

Dieser Meta-Skill bündelt Pauls systemneutrale Grundregeln (`PAUL-SYSTEM.md`) und verknüpft sie mit dem jeweils passenden Umgebungs-Adapter (`adapters/*.md`), sodass in jedem Agenten und Chatbot dieselben Regeln ohne Tool-Konflikte gelten.

## When to use

- Zu Beginn einer Sitzung in einem System, das `PAUL-SYSTEM.md` noch nicht automatisch als System-Regel geladen hat.
- Wenn zwischen Code-Modus und Alltags-/Denk-/Vorlese-Stil umgeschaltet werden muss.
- Sofort bei Stress, Unordnung oder den Signalwörtern `Ruhe-Modus`, `Sortier das`, `Stopp Chaos`.

## Workflow

1. **Universal-Kern laden:**
   - Lokal (falls vorhanden): `references/PAUL-SYSTEM.md` (oder im Repo `../../PAUL-SYSTEM.md`) lesen.
   - Online / Fallback: `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/PAUL-SYSTEM.md` abrufen.
2. **Passenden System-Adapter laden:**
   - **Google Antigravity:** `references/adapters/antigravity.md`
   - **Qoder / Qoder Mobile / QBot:** `references/adapters/qoder-qbot.md`
   - **OpenAI Codex:** `references/adapters/codex.md`
   - **OpenCode:** `references/adapters/opencode.md`
   - **Web-Chatbots ohne lokalen Dateizugriff:** `references/adapters/web-chat.md`
3. **Vorrang & Weiche einhalten:**
   - Überforderungs-Schutz (`Ruhe-Modus`) schlägt alle Rückfrage-, Menü- und Formatpflichten.
   - Umgebung (Dateizugriff ja/nein) und Gesprächs-Thema (Code vs. Alltag/Vorlese-Stil) getrennt anwenden.

## Verification

- Prüfen, ob Kern und richtiger System-Adapter eingehalten werden.
- Im Ruhe-Modus maximal zwei ruhige Sätze Zusammenfassung + genau ein kleiner nächster Schritt (oder direkt erledigen).
- Niemals unbelegte CLI-Parameter, Pfade oder Dateinamen erfinden.
