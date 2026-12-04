#!/usr/bin/env python3
"""Wrapper für Repomix zur Erstellung von komprimierten Multi-KI Analyse- und Upgrade-Paketen."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True

SKILL_DIR = Path(__file__).resolve().parent.parent
PROMPTS_DIR = SKILL_DIR / "resources" / "prompts"

DEFAULT_IGNORES = [
    "node_modules/**",
    "dist/**",
    "build/**",
    ".next/**",
    ".venv/**",
    "__pycache__/**",
    "*.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "*.min.js",
    "*.map",
    "_ai_handoff/**",
    "_ai_handoff_*/**",
    "HANDOFF_SUMMARY.md",
]

STYLE_EXTENSIONS = {
    "xml": "xml",
    "markdown": "md",
    "json": "json",
    "plain": "txt",
}


def find_repomix_cmd() -> list[str]:
    """Findet das installierte repomix-CLI oder fällt auf npx zurück."""
    repomix_bin = shutil.which("repomix")
    if repomix_bin:
        return [repomix_bin]
    npx_bin = shutil.which("npx")
    if npx_bin:
        return [npx_bin, "--yes", "repomix"]
    raise RuntimeError(
        "Weder 'repomix' noch 'npx' gefunden. Bitte Node.js installieren und 'npm install -g repomix' ausführen."
    )


def is_remote_target(target: str) -> bool:
    """Erkennt, ob das Ziel eine Remote-GitHub-URL oder ein owner/repo-Slug ist."""
    if Path(target).exists():
        return False
    if target.startswith(("http://", "https://", "git@", "ssh://")):
        return True
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", target.strip()):
        return True
    return False


def resolve_instruction(instruction: str) -> Path | None:
    """Löst Vorlagennamen oder Dateipfade für --instruction-file-path auf."""
    norm = instruction.strip().lower()
    if norm == "none":
        return None
    if norm == "upgrade":
        path = PROMPTS_DIR / "upgrade_protocol.md"
    elif norm == "security":
        path = PROMPTS_DIR / "security_audit.md"
    else:
        path = Path(instruction).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Analyseprotokoll-Vorlage nicht gefunden: {path}")
    return path


def sanitize_slug(name: str) -> str:
    """Erzeugt einen sicheren Dateinamen-Slug aus Projektname oder URL."""
    cleaned = name.rstrip("/").split("/")[-1].split("\\")[-1]
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", cleaned).strip("-._")
    return slug or "project"


def detect_stack(project_dir: Path) -> list[str]:
    """Erkennt grob Frameworks, Sprachen und Laufzeitumgebungen eines lokalen Projekts."""
    if not project_dir.is_dir():
        return ["Remote-Repository (Stack siehe Paketbaum)"]

    found: list[str] = []
    pkg_json = project_dir / "package.json"
    if pkg_json.is_file():
        found.append("Node.js / npm (package.json)")
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8", errors="replace"))
            deps = {}
            deps.update(data.get("dependencies") or {})
            deps.update(data.get("devDependencies") or {})
            for key, label in [
                ("next", "Next.js"),
                ("react", "React"),
                ("vue", "Vue"),
                ("svelte", "Svelte"),
                ("vite", "Vite"),
                ("typescript", "TypeScript"),
                ("tailwindcss", "Tailwind CSS"),
                ("express", "Express"),
                ("fastify", "Fastify"),
                ("electron", "Electron"),
            ]:
                if key in deps:
                    found.append(label)
        except Exception:
            pass

    checks = [
        ("tsconfig.json", "TypeScript"),
        ("pyproject.toml", "Python (pyproject.toml)"),
        ("requirements.txt", "Python (requirements.txt)"),
        ("Cargo.toml", "Rust (Cargo)"),
        ("go.mod", "Go"),
        ("Dockerfile", "Docker"),
        ("index.html", "Web/HTML"),
    ]
    for filename, label in checks:
        if (project_dir / filename).is_file() and label not in found:
            found.append(label)

    return found or ["Unbekannt / Generischer Code"]


def format_size(num_bytes: int) -> str:
    """Formatiert Byte-Größen lesbar als KB oder MB."""
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def parse_repomix_summary(output_text: str) -> dict[str, str]:
    """Extrahiert Kennzahlen wie Dateianzahl, Tokens und Sicherheitsstatus aus der Ausgabe."""
    clean = re.sub(r"\x1b\[[0-9;]*m", "", output_text)
    stats: dict[str, str] = {}
    patterns = {
        "total_files": r"Total Files:\s*([^\r\n]+)",
        "total_tokens": r"Total Tokens:\s*([^\r\n]+)",
        "total_chars": r"Total Chars:\s*([^\r\n]+)",
        "security": r"Security:\s*([^\r\n]+)",
    }
    for key, pat in patterns.items():
        match = re.search(pat, clean, flags=re.IGNORECASE)
        if match:
            stats[key] = match.group(1).strip()
    return stats


def parse_top_files(output_text: str, limit: int = 5) -> list[tuple[str, int]]:
    """Extrahiert die größten Token-Verbraucher aus der Repomix-Ausgabe."""
    clean = re.sub(r"\x1b\[[0-9;]*m", "", output_text)
    top_re = re.compile(r"^\s*\d+\.\s+(.+?)\s+\([\d,]+\s+chars?,\s*([\d,]+)\s+tokens?", re.IGNORECASE)
    found: list[tuple[str, int]] = []
    seen: set[str] = set()

    for line in clean.splitlines():
        m = top_re.match(line)
        if m:
            fpath = m.group(1).strip()
            tokens = int(m.group(2).replace(",", ""))
            if fpath not in seen:
                seen.add(fpath)
                found.append((fpath, tokens))

    if not found:
        tree_re = re.compile(r"^[\s│├└─]+([^\s│├└─][^(]+?)\s+\(([\d,]+)\s+tokens?\)\s*$", re.IGNORECASE)
        for line in clean.splitlines():
            m = tree_re.match(line)
            if m:
                fpath = m.group(1).strip()
                if fpath.endswith("/"):
                    continue
                tokens = int(m.group(2).replace(",", ""))
                if fpath not in seen:
                    seen.add(fpath)
                    found.append((fpath, tokens))

    found.sort(key=lambda item: item[1], reverse=True)
    return found[:limit]


def parse_int_tokens(stats: dict[str, str], fallback_bytes: int) -> int:
    """Liest die Gesamt-Tokenzahl aus stats oder schätzt sie grob aus der Bytegröße."""
    raw = stats.get("total_tokens", "")
    m = re.search(r"([\d,]+)", raw)
    if m:
        return int(m.group(1).replace(",", ""))
    return max(1, fallback_bytes // 4)


def evaluate_ai_fit(total_tokens: int) -> str:
    """Bewertet die Paketgröße für typische KI-Kontextfenster."""
    if total_tokens <= 80_000:
        return "✅ Passt problemlos in ChatGPT, Claude, Gemini & Grok."
    if total_tokens <= 180_000:
        return (
            "ℹ️ Gut geeignet für Claude (200k), ChatGPT (128k–200k) und Gemini (1M+); "
            "bei Bedarf große Datendateien per --ignore ausschließen."
        )
    return (
        "⚠️ Großes Paket – ideal für Gemini (1M+ Kontext); "
        "für ChatGPT/Claude große Dateien aus der Top-5-Liste per --ignore ausschließen."
    )


def build_repomix_args(
    *,
    base_cmd: list[str],
    target: str,
    remote: bool,
    style: str,
    out_file: Path,
    instruction_path: Path | None,
    include_globs: str | None,
    extra_ignores: str | None,
    has_git: bool,
    token_tree_threshold: int | None,
) -> list[str]:
    """Baut die standardmäßig komprimierte CLI-Argumentliste für repomix zusammen."""
    cmd = list(base_cmd)
    if remote:
        cmd.extend(["--remote", target])
    else:
        cmd.append(target)

    cmd.extend(["--style", style, "--output", str(out_file), "--compress", "--remove-comments"])

    if instruction_path is not None:
        cmd.extend(["--instruction-file-path", str(instruction_path)])

    if token_tree_threshold is not None and token_tree_threshold > 0:
        cmd.extend(["--token-count-tree", str(token_tree_threshold)])
    else:
        cmd.append("--token-count-tree")

    if remote or has_git:
        cmd.extend(["--include-logs", "--include-logs-count", "15"])
    if has_git and not remote:
        cmd.append("--include-diffs")

    if include_globs:
        cmd.extend(["--include", include_globs])

    ignores = list(DEFAULT_IGNORES)
    if extra_ignores:
        ignores.extend([p.strip() for p in extra_ignores.split(",") if p.strip()])
    cmd.extend(["--ignore", ",".join(ignores)])

    return cmd


def write_handoff_summary(
    *,
    summary_path: Path,
    project_name: str,
    target: str,
    style: str,
    stack: list[str],
    out_file: Path,
    stats: dict[str, str],
    top_files: list[tuple[str, int]],
    instruction_path: Path | None,
) -> None:
    """Erstellt die kompakte HANDOFF_SUMMARY.md zur Übergabe an externe KIs."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    size = out_file.stat().st_size if out_file.is_file() else 0
    file_line = f"- `{out_file.name}` ({format_size(size)}) — `{out_file}`"
    stack_str = ", ".join(stack)
    instr_str = str(instruction_path) if instruction_path else "Keines (nur Rohpaket)"
    total_tokens_int = parse_int_tokens(stats, size)
    ai_fit = evaluate_ai_fit(total_tokens_int)
    top_lines = (
        [f"- `{fpath}` ({tokens:,} Tokens)" for fpath, tokens in top_files]
        if top_files
        else ["- *(Keine Einzelwerte im Repomix-Log erkannt)*"]
    )

    lines = [
        f"# KI-Übergabeprotokoll: {project_name}",
        "",
        f"- **Erstellt am:** {now_str}",
        f"- **Quelle:** `{target}`",
        f"- **Format:** `{style}` (Tree-sitter-komprimiert, ohne Kommentare)",
        f"- **Eingebettetes Analyseprotokoll:** `{instr_str}`",
        f"- **Erkannter Tech-Stack:** {stack_str}",
        f"- **Sicherheitsprüfung (Secretlint):** Aktiv (Standard)",
        "",
        "## Statistik (Repomix)",
        "",
        f"- **Dateien:** {stats.get('total_files', 'siehe Konsolenlog')}",
        f"- **Tokens (ca.):** {stats.get('total_tokens', 'siehe Konsolenlog')}",
        f"- **Zeichen:** {stats.get('total_chars', 'siehe Konsolenlog')}",
        f"- **Security-Status:** {stats.get('security', 'Geprüft (Secretlint)')}",
        f"- **Paketgröße:** {format_size(size)}",
        f"- **KI-Kontextfenster-Eignung:** {ai_fit}",
        "",
        "## Top-5 größte Dateien (Token-Verbraucher)",
        "",
        *top_lines,
        "",
        "## Generierte Datei",
        "",
        file_line,
        "",
        "## Kopiervorlage für externe KIs (ChatGPT / Claude / Gemini / Grok)",
        "",
        "Lade die erzeugte Repomix-Datei in den Chat der gewünschten KI und nutze folgenden Startprompt:",
        "",
        "```text",
        "Analysiere diese App anhand des im Paket eingebetteten Multi-KI Analyse- & Upgrade-Protokolls. "
        "Liefere alle 6 Abschnitte (Architektur-Steckbrief, P1-Blocker, P2-Stabilität/UX, P3-Upgrades, "
        "priorisierte Schritt-für-Schritt-Roadmap mit konkreten Dateipfaden und Verifikationstests sowie offene Rückfragen).",
        "```",
        "",
    ]
    summary_path.write_text("\n".join(lines), encoding="utf-8")


def run_pack(
    *,
    target: str,
    style: str = "xml",
    instruction: str = "upgrade",
    out_dir: str | None = None,
    include_globs: str | None = None,
    extra_ignores: str | None = None,
    token_tree_threshold: int | None = None,
) -> tuple[int, Path, Path, str]:
    """Führt Repomix komprimiert aus und schreibt HANDOFF_SUMMARY.md."""
    remote = is_remote_target(target)
    if remote:
        target_str = target.strip()
        project_slug = sanitize_slug(target_str)
        target_path = Path.cwd()
        has_git = True
        default_out = Path.cwd() / f"_ai_handoff_{project_slug}"
    else:
        target_path = Path(target).expanduser().resolve()
        if not target_path.exists():
            raise FileNotFoundError(f"Projektpfad existiert nicht: {target_path}")
        target_str = str(target_path)
        project_slug = sanitize_slug(target_path.name)
        has_git = (target_path / ".git").exists()
        default_out = target_path / "_ai_handoff"

    resolved_out_dir = Path(out_dir).expanduser().resolve() if out_dir else default_out
    resolved_out_dir.mkdir(parents=True, exist_ok=True)

    instruction_path = resolve_instruction(instruction)
    ext = STYLE_EXTENSIONS[style]
    out_file = resolved_out_dir / f"{project_slug}_repomix.{ext}"
    out_file.unlink(missing_ok=True)

    rel_out_ignore = None
    if not remote:
        try:
            rel = resolved_out_dir.relative_to(target_path)
            rel_posix = rel.as_posix().strip("/")
            if rel_posix and rel_posix != ".":
                rel_out_ignore = f"{rel_posix}/**"
        except ValueError:
            pass

    combined_ignores = extra_ignores or ""
    if rel_out_ignore:
        combined_ignores = f"{combined_ignores},{rel_out_ignore}" if combined_ignores else rel_out_ignore

    base_cmd = find_repomix_cmd()
    cmd = build_repomix_args(
        base_cmd=base_cmd,
        target=target_str,
        remote=remote,
        style=style,
        out_file=out_file,
        instruction_path=instruction_path,
        include_globs=include_globs,
        extra_ignores=combined_ignores or None,
        has_git=has_git,
        token_tree_threshold=token_tree_threshold,
    )

    proc = subprocess.run(
        cmd,
        cwd=str(target_path if not remote else resolved_out_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    combined_output = f"{proc.stdout}\n{proc.stderr}".strip()
    summary_path = resolved_out_dir / "HANDOFF_SUMMARY.md"
    if proc.returncode != 0:
        return proc.returncode, summary_path, out_file, combined_output
    if not out_file.is_file():
        return 1, summary_path, out_file, f"Ausgabedatei wurde nicht erzeugt: {out_file}\n{combined_output}"

    stats = parse_repomix_summary(combined_output)
    top_files = parse_top_files(combined_output, limit=5)
    stack = detect_stack(target_path) if not remote else ["Remote-Repository (siehe Paketinhalt)"]

    write_handoff_summary(
        summary_path=summary_path,
        project_name=project_slug,
        target=target_str,
        style=style,
        stack=stack,
        out_file=out_file,
        stats=stats,
        top_files=top_files,
        instruction_path=instruction_path,
    )
    return 0, summary_path, out_file, combined_output


def run_self_test() -> int:
    """Prüft den kompletten Ablauf gegen ein temporäres Mini-Web-App-Projekt."""
    with tempfile.TemporaryDirectory(prefix="repomix_skill_test_") as tmp_root:
        root = Path(tmp_root)
        app_dir = root / "mini-webapp"
        out_dir = root / "output"
        app_dir.mkdir(parents=True, exist_ok=True)

        (app_dir / "package.json").write_text(
            json.dumps(
                {
                    "name": "mini-webapp",
                    "version": "1.0.0",
                    "dependencies": {"react": "^19.0.0"},
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        (app_dir / "index.html").write_text(
            "<!doctype html><html><body><div id='root'></div><script src='app.js'></script></body></html>\n",
            encoding="utf-8",
        )
        (app_dir / "app.js").write_text(
            "export function renderApp(name) {\n  return `<h1>Hello ${name}</h1>`;\n}\n",
            encoding="utf-8",
        )

        code, summary_path, out_file, output = run_pack(
            target=str(app_dir),
            style="xml",
            instruction="upgrade",
            out_dir=str(out_dir),
        )
        if code != 0:
            print(f"SELF-TEST FAILED (exit={code}):\n{output}", file=sys.stderr)
            return 1
        if not out_file.is_file():
            print(f"SELF-TEST FAILED: Keine XML-Ausgabe erzeugt.\n{output}", file=sys.stderr)
            return 1
        xml_content = out_file.read_text(encoding="utf-8", errors="replace")
        if "Multi-KI Analyse- & Upgrade-Protokoll" not in xml_content:
            print("SELF-TEST FAILED: Analyse-Protokoll nicht im XML eingebettet.", file=sys.stderr)
            return 1
        if "app.js" not in xml_content or "renderApp" not in xml_content:
            print("SELF-TEST FAILED: Quellcode aus app.js fehlt im XML.", file=sys.stderr)
            return 1
        if not summary_path.is_file():
            print("SELF-TEST FAILED: HANDOFF_SUMMARY.md wurde nicht erstellt.", file=sys.stderr)
            return 1
        summary_text = summary_path.read_text(encoding="utf-8", errors="replace")
        if "mini-webapp" not in summary_text or "React" not in summary_text:
            print("SELF-TEST FAILED: HANDOFF_SUMMARY.md unvollständig.", file=sys.stderr)
            return 1
        if "KI-Kontextfenster-Eignung" not in summary_text or "Top-5 größte Dateien" not in summary_text:
            print("SELF-TEST FAILED: Top-5 oder KI-Eignung fehlt in HANDOFF_SUMMARY.md.", file=sys.stderr)
            return 1

    print("SELF-TEST OK")
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Packt Codebases oder GitHub-Repos komprimiert mit Repomix für Multi-KI Analyse & Upgrades."
    )
    parser.add_argument("--target", help="Lokaler Projektordner oder GitHub-URL / owner/repo")
    parser.add_argument(
        "--style",
        choices=tuple(STYLE_EXTENSIONS.keys()),
        default="xml",
        help="Ausgabeformat (Standard: xml)",
    )
    parser.add_argument(
        "--instruction",
        default="upgrade",
        help="Analyseprotokoll-Vorlage: upgrade | security | none | <dateipfad> (Standard: upgrade)",
    )
    parser.add_argument("--out-dir", help="Zielordner für Ausgabe und HANDOFF_SUMMARY.md")
    parser.add_argument("--include", help="Kommagetrennte Include-Globs")
    parser.add_argument("--ignore", help="Zusätzliche kommagetrennte Ignore-Globs")
    parser.add_argument(
        "--token-tree-threshold",
        type=int,
        default=None,
        help="Optionaler Schwellwert für --token-count-tree",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Führt einen isolierten End-to-End-Selbsttest mit temporärem Projekt aus",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    if args.self_test:
        return run_self_test()
    if not args.target:
        print("Fehler: --target ist erforderlich (oder --self-test verwenden).", file=sys.stderr)
        return 2

    try:
        code, summary_path, out_file, output = run_pack(
            target=args.target,
            style=args.style,
            instruction=args.instruction,
            out_dir=args.out_dir,
            include_globs=args.include,
            extra_ignores=args.ignore,
            token_tree_threshold=args.token_tree_threshold,
        )
    except Exception as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 1

    print(output)
    if code != 0:
        return code

    print("\n=== ERZEUGTE DATEIEN ===")
    print(f"- {out_file} ({format_size(out_file.stat().st_size)})")
    print(f"- {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
