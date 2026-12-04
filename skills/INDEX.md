# Skill-Bibliothek (Zentraler Index)

```mermaid
flowchart TD
    S["paul-system/skills/ (Öffentliche Quelle)"] --> M["sync.mjs (Globaler Abgleich)"]
    M --> AG["Antigravity (~/.gemini/config/skills)"]
    M --> QO["Qoder & QBot (~/.qoder/skills)"]
    M --> CO["Codex / Universal (~/.agents/skills)"]
    M --> OC["OpenCode (~/.config/opencode/skills)"]
    S -->|"Raw-URL / registry.json"| WEB["Web-Chatbots & Handy"]
```

Zentrale Sammlung öffentlicher, portabler Agent-Skills (**23 Skills**). Maschinell abrufbarer Gesamtkatalog: [registry.json](../registry.json) | Raw-Index: `https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/registry.json`.

## Alle Skills (23)

| Skill | System-Zusätze | Zweck |
|---|---|---|
| [bugcheck-fix](bugcheck-fix/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/bugcheck-fix/SKILL.md) | cross-agent | Abschließender Prüf- und Reparatur-Skill (Audit & Bugfix) für fertig programmierte Projekte, Apps, Skripte, KI-Skills und ... |
| [chrome-extension-inspector](chrome-extension-inspector/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/chrome-extension-inspector/SKILL.md) | cross-agent | Liest Dateibäume, Manifeste, Permissions, Code-Architektur, Syntax-Status und installierte Extensions aus lokalen Chrome-E... |
| [code-analyse](code-analyse/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/code-analyse/SKILL.md) | standard (alle) | Erstellt aus lokalen Web-Apps, Apps oder Code-Repositories (sowie GitHub-URLs) mithilfe von Repomix ein komprimiertes, str... |
| [debugging-strategies](debugging-strategies/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/debugging-strategies/SKILL.md) | standard (alle) | Master systematic debugging techniques, profiling tools, and root cause analysis to efficiently track down bugs across any... |
| [deep-research-skills](deep-research-skills/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/deep-research-skills/SKILL.md) | standard (alle) | Structured two-phase research workflow. Phase 1 generates a YAML research outline for human review. Phase 2 deploys parall... |
| [elektronik-reparatur-diagnose](elektronik-reparatur-diagnose/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/elektronik-reparatur-diagnose/SKILL.md) | standard (alle) | Vollständiges Regelwerk, strukturierte Geräte-/Fallstudien-Wissensbasis und Diagnose-Protokoll für Elektronik-Reparatur au... |
| [fast-env-bootstrap](fast-env-bootstrap/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/fast-env-bootstrap/SKILL.md) | standard (alle) | Bootstrap new or consolidated repositories with production-ready defaults (universal .gitignore, .editorconfig, Node.js/Ty... |
| [gdrive-skill-sync](gdrive-skill-sync/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/gdrive-skill-sync/SKILL.md) | cross-agent | Duplikatfreier, bidirektionaler Google-Drive-Abgleich für Antigravity-Skills zwischen Cloud-VM (Handy-/Web-Browser) und Wi... |
| [gh-release-and-ci](gh-release-and-ci/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/gh-release-and-ci/SKILL.md) | standard (alle) | Automatically verify GitHub Actions CI after pushing code, inspect failed job logs, fix CI/build/test errors, and create t... |
| [hf-cli](hf-cli/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/hf-cli/SKILL.md) | standard (alle) | Hugging Face Hub CLI (`hf`) for downloading, uploading, and managing models, datasets, spaces, buckets, repos, papers, job... |
| [hf-space-runner](hf-space-runner/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/hf-space-runner/SKILL.md) | standard (alle) | Sucht, inspiziert und führt beliebige Hugging Face Spaces (Gradio) aus — für Bildgenerierung, Bildbearbeitung, Audio, Vide... |
| [huggingface-spaces](huggingface-spaces/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/huggingface-spaces/SKILL.md) | standard (alle) | Build, deploy, and maintain applications on Hugging Face Spaces — Gradio / Docker / Static SDKs, ZeroGPU and dedicated har... |
| [multi-agent-orchestrator](multi-agent-orchestrator/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/multi-agent-orchestrator/SKILL.md) | cross-agent | Parallelize complex multi-repository, multi-module, or multi-step engineering tasks using Antigravity subagents (research ... |
| [organische-synthese-und-laborpraxis](organische-synthese-und-laborpraxis/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/organische-synthese-und-laborpraxis/SKILL.md) | standard (alle) | Vollständiges KI-Regelwerk für Organische Synthese, Reaktionsmechanismen, Retrosynthese, Stöchiometrie, Reagenzien-Selekti... |
| [paul-system](paul-system/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/paul-system/SKILL.md) | antigravity, codex, opencode, qoder-qbot, web-chat | Aktiviert Pauls universelle Arbeits-, ADHS-Schutz-, Denk-, Rechen- und Stil-Regeln (PAUL-SYSTEM) inklusive dem passenden A... |
| [repo-consolidator](repo-consolidator/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/repo-consolidator/SKILL.md) | standard (alle) | Consolidate multiple Git repositories or GitHub repos into a single monorepo or unified repository, preserving commit hist... |
| [session-handoff](session-handoff/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/session-handoff/SKILL.md) | standard (alle) | Serialize session state into structured handoff documents. Preserves conversation history, git status, open tasks, and cru... |
| [skill-verbesserungsanalyse](skill-verbesserungsanalyse/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/skill-verbesserungsanalyse/SKILL.md) | cross-agent | Strukturierte Verbesserungsanalyse (Audit) für KI-Skills, Wissensdatenbanken und Doku-Repos – automatische Bestandsaufnahm... |
| [system-kompass](system-kompass/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/system-kompass/SKILL.md) | cross-agent | Erzeugt per leichtgewichtigem Live-Scanner-Skript einen kompakten Echtzeit-Überblick über alle eigenen Antigravity-Skills ... |
| [telegram-bot](telegram-bot/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/telegram-bot/SKILL.md) | standard (alle) | Telegram bot development - chatbots, notifications, AI assistants, and group automation |
| [understand-anything](understand-anything/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/understand-anything/SKILL.md) | standard (alle) | Graph-based code understanding for legacy and monolith systems. Transforms codebases into interactive knowledge graphs wit... |
| [web-media-reader](web-media-reader/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/web-media-reader/SKILL.md) | cross-agent | Liest Webseiten, relevante Seitenbilder, verlinkte PDFs/Office-Dokumente sowie vollständige 100-%-YouTube-Transkripte (ink... |
| [youtube-transcript](youtube-transcript/SKILL.md) · [Raw](https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/skills/youtube-transcript/SKILL.md) | cross-agent | Reliably extract YouTube transcripts and webpage text with Qoder's in-app Browser over Node REPL. Use when WebFetch fails ... |

## Synchronisation & neuer Skill

1. `_template/SKILL.md` nach `skills/<skill-name>/SKILL.md` kopieren.
2. Bei plattformspezifischen Tools `adapters/cross-agent.md` ergänzen.
3. `node sync.mjs --build-index --force` ausführen und pushen.
