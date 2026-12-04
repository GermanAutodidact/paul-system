import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const repoRoot = path.dirname(fileURLToPath(import.meta.url));
const privateRepoDefault = path.resolve(repoRoot, '..', 'paul-system-private');
const home = os.homedir();

const GLOBAL_TARGETS = {
  antigravity: { dir: path.join(home, '.gemini', 'config', 'skills'), defaultActive: true },
  qoder: { dir: path.join(home, '.qoder', 'skills'), defaultActive: true },
  agents: { dir: path.join(home, '.agents', 'skills'), defaultActive: true },
  codex: { dir: path.join(home, '.agents', 'skills'), defaultActive: true },
  universal: { dir: path.join(home, '.agents', 'skills'), defaultActive: true },
  opencode: { dir: path.join(home, '.config', 'opencode', 'skills'), defaultActive: true },
  claude: { dir: path.join(home, '.claude', 'skills'), defaultActive: false },
  cursor: { dir: path.join(home, '.cursor', 'skills'), defaultActive: false },
  copilot: { dir: path.join(home, '.copilot', 'skills'), defaultActive: false },
};

const WORKSPACE_REL_TARGETS = {
  antigravity: '.agents/skills',
  qoder: '.qoder/skills',
  agents: '.agents/skills',
  codex: '.agents/skills',
  universal: '.agents/skills',
  opencode: '.opencode/skills',
  claude: '.claude/skills',
  cursor: '.cursor/skills',
  copilot: '.copilot/skills',
};

const EXCLUDED_DIRS = new Set(['__pycache__', '.git', '.venv', 'venv', 'node_modules', '.pytest_cache', '.mypy_cache']);
const EXCLUDED_FILES = new Set(['.DS_Store', 'Thumbs.db']);
const EXCLUDED_EXTS = ['.pyc', '.pyo', '.tmp'];

function parseArgs(argv) {
  const opts = {
    force: false,
    dryRun: false,
    all: false,
    onlyPublic: false,
    onlyPrivate: false,
    buildIndex: false,
    workspace: null,
    targets: [],
  };

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--force') opts.force = true;
    else if (arg === '--dry-run') opts.dryRun = true;
    else if (arg === '--all') opts.all = true;
    else if (arg === '--only-public') opts.onlyPublic = true;
    else if (arg === '--only-private') opts.onlyPrivate = true;
    else if (arg === '--build-index') opts.buildIndex = true;
    else if (arg === '--workspace') {
      const next = argv[i + 1];
      if (!next || next.startsWith('--')) {
        throw new Error('Option --workspace benötigt einen Pfad.');
      }
      opts.workspace = path.resolve(next);
      i += 1;
    } else if (arg === '--help' || arg === '-h') {
      printHelp();
      process.exit(0);
    } else if (arg.startsWith('--')) {
      throw new Error(`Unbekannte Option: ${arg}`);
    } else {
      opts.targets.push(arg);
    }
  }
  if (opts.onlyPublic && opts.onlyPrivate) {
    throw new Error('--only-public und --only-private schließen sich aus.');
  }
  return opts;
}

function printHelp() {
  console.log(`Nutzung: node sync.mjs [Optionen] [Ziele...]

Optionen:
  --dry-run           Zeigt geplante Änderungen ohne Dateischreibzugriff
  --force             Aktualisiert bereits vorhandene Skill-Ordner am Ziel
  --only-public       Synchronisiert nur paul-system (Public)
  --only-private      Synchronisiert nur paul-system-private (Privat, falls vorhanden)
  --build-index       Erzeugt registry.json und skills/INDEX.md für die aktiven Repos
  --all               Bezieht auch claude, cursor und copilot ein
  --workspace <pfad>  Synchronisiert projektbezogen in <pfad> statt global (~)
  -h, --help          Hilfe anzeigen

Ziele: ${Object.keys(GLOBAL_TARGETS).join(', ')}`);
}

function resolveTargetDirs(opts) {
  const map = opts.workspace ? WORKSPACE_REL_TARGETS : GLOBAL_TARGETS;
  let names = opts.targets;

  if (!names.length) {
    names = Object.keys(GLOBAL_TARGETS).filter(
      (k) => opts.all || GLOBAL_TARGETS[k].defaultActive || fs.existsSync(GLOBAL_TARGETS[k].dir)
    );
  }

  const unknown = names.filter((n) => !Object.hasOwn(map, n));
  if (unknown.length) {
    throw new Error(`Unbekannte Ziele: ${unknown.join(', ')}. Verfügbar: ${Object.keys(map).join(', ')}`);
  }

  const resolved = names.map((n) => (opts.workspace ? path.join(opts.workspace, map[n]) : map[n].dir));
  return [...new Set(resolved)];
}

function parseFrontmatter(skillMdPath) {
  const raw = fs.readFileSync(skillMdPath, 'utf8');
  const lines = raw.split(/\r?\n/);
  if (lines[0]?.trim() !== '---') return { name: '', description: '' };
  let end = -1;
  for (let i = 1; i < lines.length; i += 1) {
    if (lines[i].trim() === '---') {
      end = i;
      break;
    }
  }
  if (end === -1) return { name: '', description: '' };

  let name = '';
  let desc = '';
  const fmLines = lines.slice(1, end);
  for (let i = 0; i < fmLines.length; i += 1) {
    const line = fmLines[i];
    if (line.startsWith('name:')) {
      name = line.slice(5).trim().replace(/^["']|["']$/g, '');
    } else if (line.startsWith('description:')) {
      const rest = line.slice(12).trim();
      if (rest === '>' || rest === '>-' || rest === '|' || rest === '|-') {
        const block = [];
        for (let j = i + 1; j < fmLines.length; j += 1) {
          if (/^\s+/.test(fmLines[j])) {
            block.push(fmLines[j].trim());
            i = j;
          } else {
            break;
          }
        }
        desc = block.join(' ');
      } else {
        desc = rest.replace(/^["']|["']$/g, '');
      }
    }
  }
  return { name, description: desc };
}

function listSkillDirs(repoDir) {
  const skillsRoot = path.join(repoDir, 'skills');
  if (!fs.existsSync(skillsRoot)) return [];
  return fs
    .readdirSync(skillsRoot, { withFileTypes: true })
    .filter((entry) => entry.isDirectory() && !entry.name.startsWith('_') && !entry.name.startsWith('.'))
    .map((entry) => entry.name)
    .sort();
}

function buildRegistryAndIndex(repoDir, isPrivate) {
  const repoSlug = isPrivate ? 'GermanAutodidact/paul-system-private' : 'GermanAutodidact/paul-system';
  const visibility = isPrivate ? 'private' : 'public';
  const skillsDir = path.join(repoDir, 'skills');
  const names = listSkillDirs(repoDir);
  const entries = [];

  for (const dirName of names) {
    const skillFolder = path.join(skillsDir, dirName);
    const skillMd = path.join(skillFolder, 'SKILL.md');
    if (!fs.existsSync(skillMd)) continue;
    const fm = parseFrontmatter(skillMd);
    const adaptersDir = path.join(skillFolder, 'adapters');
    const skillAdapters = fs.existsSync(adaptersDir)
      ? fs.readdirSync(adaptersDir).filter((f) => f.endsWith('.md')).map((f) => f.replace(/\.md$/, '')).sort()
      : [];
    const rootAdaptersDir = path.join(repoDir, 'adapters');
    const rootAdapters =
      dirName === 'paul-system' && fs.existsSync(rootAdaptersDir)
        ? fs.readdirSync(rootAdaptersDir).filter((f) => f.endsWith('.md')).map((f) => f.replace(/\.md$/, '')).sort()
        : [];
    const adapters = [...new Set([...rootAdapters, ...skillAdapters])];

    entries.push({
      id: dirName,
      name: fm.name || dirName,
      description: fm.description,
      visibility,
      path: `skills/${dirName}/SKILL.md`,
      rawUrl: `https://raw.githubusercontent.com/${repoSlug}/main/skills/${dirName}/SKILL.md`,
      adapters,
    });
  }

  const registry = {
    repo: repoSlug,
    visibility,
    updatedAt: new Date().toISOString(),
    coreUrl: isPrivate
      ? 'https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/PAUL-SYSTEM.md'
      : `https://raw.githubusercontent.com/${repoSlug}/main/PAUL-SYSTEM.md`,
    skillCount: entries.length,
    skills: entries,
  };

  fs.writeFileSync(path.join(repoDir, 'registry.json'), JSON.stringify(registry, null, 2) + '\n', 'utf8');

  const shortDesc = (txt) => {
    const clean = (txt || '').replace(/\|/g, '/').replace(/\s+/g, ' ').trim();
    return clean.length > 125 ? clean.slice(0, 122) + '...' : clean;
  };

  const rows = entries
    .map((e) => {
      const ad = e.adapters.length ? e.adapters.join(', ') : 'standard (alle)';
      const link = isPrivate
        ? `[${e.id}](${e.id}/SKILL.md)`
        : `[${e.id}](${e.id}/SKILL.md) · [Raw](${e.rawUrl})`;
      return `| ${link} | ${ad} | ${shortDesc(e.description)} |`;
    })
    .join('\n');

  const indexTitle = isPrivate ? '# Private Skill-Bibliothek (Zentraler Index)' : '# Skill-Bibliothek (Zentraler Index)';
  const mermaid = isPrivate
    ? `\`\`\`mermaid
flowchart TD
    S["paul-system-private/skills/ (Private Quelle)"] --> M["sync.mjs (Multi-Repo Abgleich)"]
    M --> LOC["Antigravity, Qoder, Codex (.agents), OpenCode"]
    S --> DRV["Google Drive: Paul_Private_Skills (Web-Connectoren)"]
\`\`\``
    : `\`\`\`mermaid
flowchart TD
    S["paul-system/skills/ (Öffentliche Quelle)"] --> M["sync.mjs (Globaler Abgleich)"]
    M --> AG["Antigravity (~/.gemini/config/skills)"]
    M --> QO["Qoder & QBot (~/.qoder/skills)"]
    M --> CO["Codex / Universal (~/.agents/skills)"]
    M --> OC["OpenCode (~/.config/opencode/skills)"]
    S -->|"Raw-URL / registry.json"| WEB["Web-Chatbots & Handy"]
\`\`\``;

  const intro = isPrivate
    ? `Zentrale Sammlung privater, persönlicher und PC-lokaler Skills (**${entries.length} Skills**). Synchronisiert lokal über [sync.mjs](../../paul-system/sync.mjs) und für Web-Chatbots über Google Drive / GitHub-Connector.`
    : `Zentrale Sammlung öffentlicher, portabler Agent-Skills (**${entries.length} Skills**). Maschinell abrufbarer Gesamtkatalog: [registry.json](../registry.json) | Raw-Index: \`https://raw.githubusercontent.com/GermanAutodidact/paul-system/main/registry.json\`.`;

  const syncSection = isPrivate
    ? `## Synchronisation\n\n\`\`\`bash\nnode ../paul-system/sync.mjs --force --only-private\n\`\`\``
    : `## Synchronisation & neuer Skill\n\n1. \`_template/SKILL.md\` nach \`skills/<skill-name>/SKILL.md\` kopieren.\n2. Bei plattformspezifischen Tools \`adapters/cross-agent.md\` ergänzen.\n3. \`node sync.mjs --build-index --force\` ausführen und pushen.`;

  const md = `${indexTitle}\n\n${mermaid}\n\n${intro}\n\n## Alle Skills (${entries.length})\n\n| Skill | System-Zusätze | Zweck |\n|---|---|---|\n${rows}\n\n${syncSection}\n`;
  fs.writeFileSync(path.join(skillsDir, 'INDEX.md'), md, 'utf8');
  console.log(`Index aktualisiert: ${repoSlug} (${entries.length} Skills)`);
}

function copyCleanDir(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (EXCLUDED_DIRS.has(entry.name)) continue;
      copyCleanDir(path.join(src, entry.name), path.join(dst, entry.name));
    } else if (entry.isFile()) {
      if (EXCLUDED_FILES.has(entry.name) || EXCLUDED_EXTS.some((ext) => entry.name.endsWith(ext))) continue;
      fs.copyFileSync(path.join(src, entry.name), path.join(dst, entry.name));
    }
  }
}

function copyPaulSystemReferences(skillDest) {
  const refsRoot = path.join(skillDest, 'references');
  const coreSrc = path.join(repoRoot, 'PAUL-SYSTEM.md');
  const adaptersSrc = path.join(repoRoot, 'adapters');

  fs.mkdirSync(refsRoot, { recursive: true });
  if (fs.existsSync(coreSrc)) {
    fs.copyFileSync(coreSrc, path.join(refsRoot, 'PAUL-SYSTEM.md'));
  }
  if (fs.existsSync(adaptersSrc)) {
    copyCleanDir(adaptersSrc, path.join(refsRoot, 'adapters'));
  }
}

function syncRepoSkills(repoDir, label, targetDirs, opts) {
  const skillsDir = path.join(repoDir, 'skills');
  const skills = listSkillDirs(repoDir);
  let copied = 0;
  let skipped = 0;
  let failed = 0;

  for (const skill of skills) {
    const source = path.join(skillsDir, skill);
    for (const targetRoot of targetDirs) {
      const destination = path.join(targetRoot, skill);
      try {
        const exists = fs.existsSync(destination);
        if (exists && !opts.force) {
          skipped += 1;
          continue;
        }
        if (!opts.dryRun) {
          fs.mkdirSync(targetRoot, { recursive: true });
          if (exists) fs.rmSync(destination, { recursive: true, force: true });
          copyCleanDir(source, destination);
          if (skill === 'paul-system') {
            copyPaulSystemReferences(destination);
          }
        }
        copied += 1;
        console.log(`${opts.dryRun ? '~' : '+'} [${label}] ${skill} -> ${destination}`);
      } catch (err) {
        failed += 1;
        console.error(`! [${label}] ${skill} -> ${destination}: ${err.message}`);
      }
    }
  }
  return { copied, skipped, failed };
}

function main() {
  let opts;
  try {
    opts = parseArgs(process.argv.slice(2));
  } catch (err) {
    console.error(`Fehler: ${err.message}`);
    process.exit(1);
  }

  const repos = [];
  if (!opts.onlyPrivate) repos.push({ dir: repoRoot, label: 'public', isPrivate: false });
  if (!opts.onlyPublic && fs.existsSync(path.join(privateRepoDefault, 'skills'))) {
    repos.push({ dir: privateRepoDefault, label: 'private', isPrivate: true });
  }

  if (opts.buildIndex && !opts.dryRun) {
    for (const r of repos) {
      buildRegistryAndIndex(r.dir, r.isPrivate);
    }
  }

  let targetDirs;
  try {
    targetDirs = resolveTargetDirs(opts);
  } catch (err) {
    console.error(`Fehler: ${err.message}`);
    process.exit(1);
  }

  if (opts.dryRun) {
    console.log('[DRY-RUN] Es werden keine Dateien verändert.\n');
  }

  let totalCopied = 0;
  let totalSkipped = 0;
  let totalFailed = 0;

  for (const r of repos) {
    const res = syncRepoSkills(r.dir, r.label, targetDirs, opts);
    totalCopied += res.copied;
    totalSkipped += res.skipped;
    totalFailed += res.failed;
  }

  console.log(`\nFertig: ${totalCopied} ${opts.dryRun ? 'geplant' : 'synchronisiert'}, ${totalSkipped} übersprungen (mit --force überschreiben), ${totalFailed} Fehler.`);
  if (totalFailed > 0) process.exitCode = 1;
}

main();
