#!/usr/bin/env python3
"""Statischer Code-Syntax-, Compiler- & Test-Scanner für bugcheck-fix (v1.7-DE)."""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

IGNORED_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    ".next",
    "__pycache__",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
}

TS_ERROR_RE = re.compile(r"^(.+?)\((\d+),(\d+)\):\s+error\s+(TS\d+:\s*.+)$")
NODE_LINE_RE = re.compile(r":(\d+)\s*$")
PS1_LINE_RE = re.compile(r"^(\d+):\s*(.+)$")


def _iter_source_files(target: Path) -> list[Path]:
    """Listet relevante Quelldateien im Projekt auf und überspringt Build-/Vendor-Ordner."""
    results: list[Path] = []
    for root, dirs, files in os.walk(target):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS)
        root_path = Path(root)
        for fname in sorted(files):
            results.append(root_path / fname)
    return results


def _find_tsc_binary(target: Path) -> str | None:
    """Sucht zuerst ein lokales node_modules/.bin/tsc und fällt sonst auf PATH zurück."""
    candidates = [
        target / "node_modules" / ".bin" / "tsc.cmd",
        target / "node_modules" / ".bin" / "tsc",
    ]
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    return shutil.which("tsc")


def _has_python_tests(target: Path, files: list[Path]) -> bool:
    """Prüft, ob ein tests/-Ordner oder test_*.py / *_test.py Dateien existieren."""
    if (target / "tests").is_dir():
        return True
    for fpath in files:
        if fpath.suffix == ".py" and (fpath.name.startswith("test_") or fpath.name.endswith("_test.py")):
            return True
    return False


def _truncate_output(text: str, max_len: int = 320) -> str:
    """Kürzt Konsolenausgaben für kompakte Befundmeldungen."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    joined = " | ".join(lines[:4])
    if len(joined) > max_len:
        return joined[: max_len - 3] + "..."
    return joined


def scan_code_syntax_and_tests(target: Path, run_tests: bool = False) -> dict[str, object]:
    """Prüft Python-, JS-, TypeScript- und PowerShell-Syntax sowie optional Projekt-Tests."""
    target = target.resolve()
    files = _iter_source_files(target)

    code_syntax_issues: list[dict[str, object]] = []
    code_test_issues: list[dict[str, object]] = []
    skipped_tools: list[str] = []

    checked_py = 0
    checked_js = 0
    checked_ps1 = 0
    ts_checked = False
    tests_executed: list[str] = []

    py_files = [f for f in files if f.suffix.lower() == ".py"]
    js_files = [f for f in files if f.suffix.lower() in {".js", ".mjs", ".cjs"}]
    ps1_files = [f for f in files if f.suffix.lower() == ".ps1"]

    # 1. Python-Syntax (ast.parse)
    for fpath in py_files:
        checked_py += 1
        rel = fpath.relative_to(target).as_posix()
        try:
            src = fpath.read_text(encoding="utf-8", errors="replace")
            ast.parse(src, filename=rel)
        except SyntaxError as exc:
            lineno = exc.lineno if isinstance(exc.lineno, int) and exc.lineno > 0 else 1
            msg = exc.msg or "SyntaxError"
            code_syntax_issues.append(
                {
                    "file": rel,
                    "line": lineno,
                    "kind": "python-syntax-error",
                    "severity": "p1",
                    "confidence": "verified",
                    "message": f"Python-Syntaxfehler in `{rel}:{lineno}`: {msg}",
                }
            )

    # 2. JavaScript-Syntax (node --check)
    if js_files:
        node_bin = shutil.which("node")
        if not node_bin:
            skipped_tools.append("node (nicht im PATH)")
        else:
            for fpath in js_files:
                checked_js += 1
                rel = fpath.relative_to(target).as_posix()
                try:
                    proc = subprocess.run(
                        [node_bin, "--check", str(fpath)],
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=15,
                    )
                except subprocess.TimeoutExpired:
                    code_syntax_issues.append(
                        {
                            "file": rel,
                            "line": 1,
                            "kind": "js-syntax-error",
                            "severity": "p1",
                            "confidence": "verified",
                            "message": f"Timeout bei `node --check` für `{rel}`.",
                        }
                    )
                    continue
                if proc.returncode != 0:
                    err_text = f"{proc.stderr}\n{proc.stdout}".strip()
                    lineno: int | None = None
                    for ln in err_text.splitlines():
                        m = NODE_LINE_RE.search(ln.strip())
                        if m:
                            parsed_line = int(m.group(1))
                            if parsed_line > 0:
                                lineno = parsed_line
                                break
                    detail = _truncate_output(err_text) or "SyntaxError"
                    code_syntax_issues.append(
                        {
                            "file": rel,
                            "line": lineno or 1,
                            "kind": "js-syntax-error",
                            "severity": "p1",
                            "confidence": "verified",
                            "message": f"JavaScript-Syntaxfehler in `{rel}`: {detail}",
                        }
                    )

    # 3. TypeScript-Compiler (tsc --noEmit)
    tsconfig = target / "tsconfig.json"
    if tsconfig.is_file():
        tsc_bin = _find_tsc_binary(target)
        if not tsc_bin:
            skipped_tools.append("tsc (weder lokal noch im PATH)")
        else:
            ts_checked = True
            try:
                proc = subprocess.run(
                    [tsc_bin, "--noEmit"],
                    cwd=str(target),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=60,
                )
            except subprocess.TimeoutExpired:
                code_syntax_issues.append(
                    {
                        "file": "tsconfig.json",
                        "line": 1,
                        "kind": "ts-compile-error",
                        "severity": "p1",
                        "confidence": "verified",
                        "message": "Timeout bei `tsc --noEmit` (>60s).",
                    }
                )
                proc = None
            if proc is not None and proc.returncode != 0:
                combined = f"{proc.stdout}\n{proc.stderr}"
                matched_any = False
                for raw_ln in combined.splitlines():
                    m = TS_ERROR_RE.match(raw_ln.strip())
                    if m:
                        matched_any = True
                        err_file = m.group(1).replace("\\", "/")
                        err_line = max(1, int(m.group(2)))
                        err_msg = m.group(4).strip()
                        code_syntax_issues.append(
                            {
                                "file": err_file,
                                "line": err_line,
                                "kind": "ts-compile-error",
                                "severity": "p1",
                                "confidence": "verified",
                                "message": f"TypeScript-Compilerfehler `{err_file}:{err_line}`: {err_msg}",
                            }
                        )
                if not matched_any:
                    code_syntax_issues.append(
                        {
                            "file": "tsconfig.json",
                            "line": 1,
                            "kind": "ts-compile-error",
                            "severity": "p1",
                            "confidence": "verified",
                            "message": f"TypeScript-Compilerfehler: {_truncate_output(combined) or 'Exit != 0'}",
                        }
                    )

    # 4. PowerShell-Syntax (Parser::ParseFile über Umgebungsvariable, ohne String-Interpolation)
    if ps1_files:
        ps_bin = shutil.which("pwsh") or shutil.which("powershell")
        if not ps_bin:
            skipped_tools.append("pwsh/powershell (nicht im PATH)")
        else:
            ps_script = (
                "$e=$null; "
                "[void][System.Management.Automation.Language.Parser]::ParseFile("
                "$env:BUGCHECK_PS1_FILE, [ref]$null, [ref]$e); "
                "if ($e) { $e | ForEach-Object { \"$($_.Extent.StartLineNumber): $($_.Message)\" }; exit 1 }"
            )
            for fpath in ps1_files:
                checked_ps1 += 1
                rel = fpath.relative_to(target).as_posix()
                env = dict(os.environ)
                env["BUGCHECK_PS1_FILE"] = str(fpath)
                try:
                    proc = subprocess.run(
                        [ps_bin, "-NoProfile", "-NonInteractive", "-Command", ps_script],
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=15,
                        env=env,
                    )
                except subprocess.TimeoutExpired:
                    code_syntax_issues.append(
                        {
                            "file": rel,
                            "line": 1,
                            "kind": "ps1-syntax-error",
                            "severity": "p1",
                            "confidence": "verified",
                            "message": f"Timeout beim PowerShell-Syntaxcheck für `{rel}`.",
                        }
                    )
                    continue
                if proc.returncode != 0:
                    err_text = f"{proc.stdout}\n{proc.stderr}".strip()
                    first_line = next((ln.strip() for ln in err_text.splitlines() if ln.strip()), "")
                    m = PS1_LINE_RE.match(first_line)
                    lineno = max(1, int(m.group(1))) if m else 1
                    detail = m.group(2) if m else (_truncate_output(err_text) or "ParseError")
                    code_syntax_issues.append(
                        {
                            "file": rel,
                            "line": lineno,
                            "kind": "ps1-syntax-error",
                            "severity": "p1",
                            "confidence": "verified",
                            "message": f"PowerShell-Syntaxfehler in `{rel}:{lineno}`: {detail}",
                        }
                    )

    # 5. Projekt-Tests (nur wenn run_tests=True)
    if run_tests:
        # 5a. pytest
        if _has_python_tests(target, files):
            pytest_bin = shutil.which("pytest")
            if not pytest_bin:
                skipped_tools.append("pytest (nicht im PATH)")
            else:
                tests_executed.append("pytest")
                try:
                    proc = subprocess.run(
                        [pytest_bin, "-q"],
                        cwd=str(target),
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=120,
                    )
                    if proc.returncode not in (0, 5):
                        detail = _truncate_output(f"{proc.stdout}\n{proc.stderr}") or f"Exit {proc.returncode}"
                        code_test_issues.append(
                            {
                                "file": "tests",
                                "line": None,
                                "kind": "pytest-failed",
                                "severity": "p1",
                                "confidence": "verified",
                                "message": f"`pytest -q` fehlgeschlagen (Exit {proc.returncode}): {detail}",
                            }
                        )
                except subprocess.TimeoutExpired:
                    code_test_issues.append(
                        {
                            "file": "tests",
                            "line": None,
                            "kind": "pytest-failed",
                            "severity": "p1",
                            "confidence": "verified",
                            "message": "Timeout bei `pytest -q` (>120s).",
                        }
                    )

        # 5b. npm test
        pkg_json = target / "package.json"
        if pkg_json.is_file():
            try:
                pkg_data = json.loads(pkg_json.read_text(encoding="utf-8", errors="replace"))
            except (OSError, json.JSONDecodeError):
                pkg_data = {}
            scripts = pkg_data.get("scripts") if isinstance(pkg_data, dict) else None
            test_cmd = str(scripts.get("test", "")) if isinstance(scripts, dict) else ""
            if test_cmd.strip() and "no test specified" not in test_cmd.lower():
                npm_bin = shutil.which("npm")
                if not npm_bin:
                    skipped_tools.append("npm (nicht im PATH)")
                else:
                    tests_executed.append("npm test")
                    try:
                        proc = subprocess.run(
                            [npm_bin, "test"],
                            cwd=str(target),
                            capture_output=True,
                            text=True,
                            encoding="utf-8",
                            errors="replace",
                            timeout=120,
                        )
                        if proc.returncode != 0:
                            detail = _truncate_output(f"{proc.stdout}\n{proc.stderr}") or f"Exit {proc.returncode}"
                            code_test_issues.append(
                                {
                                    "file": "package.json",
                                    "line": None,
                                    "kind": "npm-test-failed",
                                    "severity": "p1",
                                    "confidence": "verified",
                                    "message": f"`npm test` fehlgeschlagen (Exit {proc.returncode}): {detail}",
                                }
                            )
                    except subprocess.TimeoutExpired:
                        code_test_issues.append(
                            {
                                "file": "package.json",
                                "line": None,
                                "kind": "npm-test-failed",
                                "severity": "p1",
                                "confidence": "verified",
                                "message": "Timeout bei `npm test` (>120s).",
                            }
                        )

    return {
        "code_syntax_issues": code_syntax_issues,
        "code_test_issues": code_test_issues,
        "code_checks_summary": {
            "checked_py": checked_py,
            "checked_js": checked_js,
            "checked_ps1": checked_ps1,
            "ts_checked": ts_checked,
            "tests_executed": tests_executed,
            "skipped_tools": skipped_tools,
        },
    }


def run_self_test() -> int:
    """Selbsttest: Erkennt Python-Syntaxfehler und bestätigt Exit 0 nach Behebung."""
    with tempfile.TemporaryDirectory(prefix="audit_code_test_") as tmp:
        root = Path(tmp)
        (root / "ok.py").write_text("def add(a: int, b: int) -> int:\n    return a + b\n", encoding="utf-8")
        broken_file = root / "broken.py"
        broken_file.write_text("def broken(:\n    pass\n", encoding="utf-8")

        res_bad = scan_code_syntax_and_tests(root, run_tests=False)
        issues_bad = list(res_bad["code_syntax_issues"])  # type: ignore[arg-type]
        if len(issues_bad) != 1 or issues_bad[0].get("kind") != "python-syntax-error":
            print(f"FEHLER im Selbsttest (Erwartung 1 python-syntax-error): {issues_bad}", file=sys.stderr)
            return 1

        broken_file.write_text("def fixed() -> int:\n    return 42\n", encoding="utf-8")
        res_good = scan_code_syntax_and_tests(root, run_tests=False)
        issues_good = list(res_good["code_syntax_issues"])  # type: ignore[arg-type]
        if len(issues_good) != 0:
            print(f"FEHLER im Selbsttest (Erwartung 0 Fehler nach Fix): {issues_good}", file=sys.stderr)
            return 1

    print("OK: audit_code.py Selbsttest bestanden.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Code-Syntax-, Compiler- und Test-Check fuer bugcheck-fix.")
    parser.add_argument("target", nargs="?", default=".", help="Zielverzeichnis des Projekts")
    parser.add_argument("--run-tests", action="store_true", help="Vorhandene Projekt-Tests (pytest / npm test) ausfuehren")
    parser.add_argument("--json", action="store_true", help="Ausgabe als JSON")
    parser.add_argument("--self-test", action="store_true", help="Selbsttest ausfuehren")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    target = Path(args.target)
    if not target.is_dir():
        print(f"FEHLER: Verzeichnis existiert nicht: {target}", file=sys.stderr)
        return 1

    result = scan_code_syntax_and_tests(target, run_tests=args.run_tests)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        summary = result["code_checks_summary"]
        print(
            f"Geprueft: {summary['checked_py']} .py, {summary['checked_js']} .js, "
            f"{summary['checked_ps1']} .ps1 | TS: {summary['ts_checked']} | Tests: {summary['tests_executed']}"
        )
        for item in result["code_syntax_issues"] + result["code_test_issues"]:  # type: ignore[operator]
            print(f"- [{item['severity'].upper()}] {item['message']}")

    has_issues = bool(result["code_syntax_issues"] or result["code_test_issues"])
    return 1 if has_issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
