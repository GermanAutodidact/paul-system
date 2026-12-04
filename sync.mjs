import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const repoRoot = path.dirname(fileURLToPath(import.meta.url));
const skillsRoot = path.join(repoRoot, 'skills');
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

function parseArgs(argv) {
  const opts = {
    force: false,
    dryRun: false,
    all: false,
    workspace: null,
    targets: [],
  };

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--force') opts.force = true;
    else if (arg === '--dry-run') opts.dryRun = true;
    else if (arg === '--all') opts.all = true;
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
  return opts;
}

function printHelp() {
  console.log(`Nutzung: node sync.mjs [Optionen] [Ziele...]

Optionen:
  --dry-run           Zeigt geplante Änderungen ohne Dateischreibzugriff
  --force             Aktualisiert bereits vorhandene Skill-Ordner am Ziel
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

function copyPaulSystemReferences(skillDest, dryRun) {
  const refsRoot = path.join(skillDest, 'references');
  const coreSrc = path.join(repoRoot, 'PAUL-SYSTEM.md');
  const adaptersSrc = path.join(repoRoot, 'adapters');

  if (dryRun) return;
  fs.mkdirSync(refsRoot, { recursive: true });
  if (fs.existsSync(coreSrc)) {
    fs.copyFileSync(coreSrc, path.join(refsRoot, 'PAUL-SYSTEM.md'));
  }
  if (fs.existsSync(adaptersSrc)) {
    fs.cpSync(adaptersSrc, path.join(refsRoot, 'adapters'), { recursive: true, force: true });
  }
}

function main() {
  let opts;
  try {
    opts = parseArgs(process.argv.slice(2));
  } catch (err) {
    console.error(`Fehler: ${err.message}`);
    process.exit(1);
  }

  if (!fs.existsSync(skillsRoot)) {
    console.error(`Skill-Verzeichnis fehlt: ${skillsRoot}`);
    process.exit(1);
  }

  let targetDirs;
  try {
    targetDirs = resolveTargetDirs(opts);
  } catch (err) {
    console.error(`Fehler: ${err.message}`);
    process.exit(1);
  }

  const skills = fs
    .readdirSync(skillsRoot, { withFileTypes: true })
    .filter((entry) => entry.isDirectory() && !entry.name.startsWith('_') && !entry.name.startsWith('.'))
    .map((entry) => entry.name)
    .sort();

  let copied = 0;
  let skipped = 0;
  let failed = 0;

  if (opts.dryRun) {
    console.log('[DRY-RUN] Es werden keine Dateien verändert.\n');
  }

  for (const skill of skills) {
    const source = path.join(skillsRoot, skill);
    for (const targetRoot of targetDirs) {
      const destination = path.join(targetRoot, skill);
      try {
        const exists = fs.existsSync(destination);
        if (exists && !opts.force) {
          skipped += 1;
          console.log(`= ${skill} -> ${destination} (übersprungen, --force zum Überschreiben)`);
          continue;
        }
        if (!opts.dryRun) {
          fs.mkdirSync(targetRoot, { recursive: true });
          fs.cpSync(source, destination, { recursive: true, force: true });
          if (skill === 'paul-system') {
            copyPaulSystemReferences(destination, false);
          }
        }
        copied += 1;
        console.log(`${opts.dryRun ? '~' : '+'} ${skill} -> ${destination}`);
      } catch (err) {
        failed += 1;
        console.error(`! ${skill} -> ${destination}: ${err.message}`);
      }
    }
  }

  console.log(`\nFertig: ${copied} ${opts.dryRun ? 'geplant' : 'synchronisiert'}, ${skipped} übersprungen, ${failed} Fehler.`);
  if (failed > 0) process.exitCode = 1;
}

main();
