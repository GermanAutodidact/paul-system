#!/usr/bin/env python3
"""Read-only live inventory scanner for Antigravity skills, plugins, MCPs, hooks, rules, and workspace."""

import sys

sys.dont_write_bytecode = True

import argparse
import json
import os
import pathlib
import re
import tempfile
import unittest
from pathlib import Path


SENSITIVE_ARG_RE = re.compile(
    r"^(--?(?:token|api[-_]?key|secret|password|auth|bearer)=)(.+)$", re.IGNORECASE
)
SENSITIVE_FLAG_NAMES = {
    "--token",
    "--api-key",
    "--apikey",
    "--secret",
    "--password",
    "--auth",
    "--bearer",
    "-p",
}


def resolve_gemini_home(override: str | None = None) -> Path:
    if override:
        return Path(override).expanduser()
    env_home = os.environ.get("AGY_GEMINI_HOME")
    if env_home:
        return Path(env_home).expanduser()
    return Path.home() / ".gemini"


def _shorten_home(path_str: str, home_dir: Path | None = None) -> str:
    home = str(home_dir or Path.home())
    if path_str.startswith(home):
        return "~" + path_str[len(home) :]
    return path_str


def detect_projects_root(gemini_home: Path, override: str | None = None) -> Path | None:
    if override:
        p = Path(override).expanduser()
        return p if p.exists() else None
    env_ws = os.environ.get("AGY_WORKSPACE_ROOT")
    if env_ws:
        p = Path(env_ws).expanduser()
        return p if p.exists() else None

    for candidate in (gemini_home / "GEMINI.md", gemini_home / "config" / "GEMINI.md"):
        if not candidate.is_file():
            continue
        text = candidate.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r"`([^`\r\n]+)`", text):
            raw = match.group(1).strip()
            if len(raw) < 3:
                continue
            p = Path(raw).expanduser()
            if p.is_dir():
                return p
    return None


def _parse_frontmatter(skill_md: Path) -> dict[str, str]:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return {"name": skill_md.parent.name, "version": "-", "description": ""}

    lines = m.group(1).splitlines()
    data: dict[str, str] = {}
    i = 0
    in_metadata = False
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        if re.match(r"^\s+", line):
            if in_metadata and ":" in stripped:
                mk, mv = stripped.split(":", 1)
                if mk.strip() == "version" and mv.strip():
                    data["version"] = mv.strip().strip("\"'")
            i += 1
            continue

        in_metadata = False
        if ":" not in line:
            i += 1
            continue

        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()

        if key == "metadata" and not val:
            in_metadata = True
            i += 1
            continue

        if val in (">", ">-", "|", "|-"):
            block_lines: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith(" ") or lines[i].startswith("\t") or not lines[i].strip()):
                if lines[i].strip():
                    block_lines.append(lines[i].strip())
                i += 1
            data[key] = " ".join(block_lines).strip()
            continue

        data[key] = val.strip("\"'")
        i += 1

    return {
        "name": data.get("name") or skill_md.parent.name,
        "version": data.get("version") or "-",
        "description": data.get("description") or "",
    }


def _short_desc(desc: str, limit: int = 95) -> str:
    if not desc:
        return "-"
    clean = re.sub(r"\s+", " ", desc).strip()
    first = re.split(r"(?<=[.!?])\s+", clean, maxsplit=1)[0]
    if len(first) <= limit:
        return first
    return first[: limit - 1].rstrip() + "…"


def scan_skills(config_dir: Path) -> list[dict]:
    skills_dir = config_dir / "skills"
    if not skills_dir.is_dir():
        return []

    results: list[dict] = []
    for sdir in sorted(skills_dir.iterdir(), key=lambda p: p.name.lower()):
        if not sdir.is_dir() or sdir.name.startswith("."):
            continue
        sk_md = sdir / "SKILL.md"
        meta = _parse_frontmatter(sk_md) if sk_md.is_file() else {"name": sdir.name, "version": "-", "description": ""}
        scripts_dir = sdir / "scripts"
        scripts = (
            sorted(
                p.name
                for p in scripts_dir.iterdir()
                if p.is_file() and p.name != "__pycache__" and not p.name.endswith(".pyc")
            )
            if scripts_dir.is_dir()
            else []
        )
        refs_dir = sdir / "references"
        refs_count = sum(1 for p in refs_dir.iterdir() if p.is_file()) if refs_dir.is_dir() else 0
        evals_count = 1 if (sdir / "evals" / "cases.json").is_file() else 0

        results.append(
            {
                "dir": sdir.name,
                "name": meta["name"],
                "version": meta["version"],
                "short_description": _short_desc(meta["description"]),
                "description": meta["description"],
                "scripts": scripts,
                "references_count": refs_count,
                "has_evals": bool(evals_count),
            }
        )
    return results


def _load_json_safe(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def scan_plugins(config_dir: Path, cfg_data: dict) -> list[dict]:
    plugins_dir = config_dir / "plugins"
    cfg_plugins = cfg_data.get("plugins", {}) if isinstance(cfg_data.get("plugins"), dict) else {}
    disk_dirs = (
        {p.name: p for p in plugins_dir.iterdir() if p.is_dir() and not p.name.startswith(".")}
        if plugins_dir.is_dir()
        else {}
    )

    all_names = sorted(set(cfg_plugins.keys()) | set(disk_dirs.keys()), key=str.lower)
    results: list[dict] = []
    for name in all_names:
        pdir = disk_dirs.get(name)
        in_cfg = name in cfg_plugins
        if in_cfg:
            entry = cfg_plugins[name] if isinstance(cfg_plugins[name], dict) else {}
            status = "active" if entry.get("enabled", True) else "disabled"
        else:
            status = "unlisted"

        skills_count = 0
        rules_count = 0
        sidecars_count = 0
        has_mcp = False
        description = ""
        version = ""

        if pdir is not None:
            if (pdir / "skills").is_dir():
                skills_count = sum(1 for d in (pdir / "skills").iterdir() if d.is_dir())
            if (pdir / "rules").is_dir():
                rules_count = sum(
                    1 for f in (pdir / "rules").iterdir() if f.is_file() and ".bak" not in f.name
                )
            if (pdir / "sidecars").is_dir():
                sidecars_count = sum(1 for d in (pdir / "sidecars").iterdir() if d.is_dir())
            has_mcp = (pdir / "mcp_config.json").is_file() or (pdir / ".mcp.json").is_file()

            pjson = _load_json_safe(pdir / "plugin.json") or _load_json_safe(pdir / ".gemini-plugin" / "plugin.json")
            description = str(pjson.get("description") or "")
            version = str(pjson.get("version") or "")

        results.append(
            {
                "name": name,
                "status": status,
                "version": version,
                "description": description,
                "skills_count": skills_count,
                "rules_count": rules_count,
                "sidecars_count": sidecars_count,
                "has_mcp": has_mcp,
            }
        )
    return results


def scan_sidecars(cfg_data: dict) -> list[dict]:
    sidecars = cfg_data.get("sidecars", {})
    if not isinstance(sidecars, dict):
        return []
    results: list[dict] = []
    for name in sorted(sidecars.keys(), key=str.lower):
        entry = sidecars[name] if isinstance(sidecars[name], dict) else {}
        if "enabled" in entry:
            state = "enabled" if entry["enabled"] else "disabled"
        else:
            state = "configured"
        results.append({"name": name, "state": state})
    return results


def _redact_args(args: list) -> list[str]:
    safe: list[str] = []
    hide_next = False
    for item in args:
        s = str(item)
        if hide_next:
            safe.append("***")
            hide_next = False
            continue
        m = SENSITIVE_ARG_RE.match(s)
        if m:
            safe.append(f"{m.group(1)}***")
            continue
        if s.lower() in SENSITIVE_FLAG_NAMES:
            safe.append(s)
            hide_next = True
            continue
        safe.append(s)
    return safe


def scan_mcp(config_dir: Path) -> list[dict]:
    mcp_data = _load_json_safe(config_dir / "mcp_config.json")
    servers = mcp_data.get("mcpServers", {})
    if not isinstance(servers, dict):
        return []

    results: list[dict] = []
    for name in sorted(servers.keys(), key=str.lower):
        entry = servers[name] if isinstance(servers[name], dict) else {}
        env_dict = entry.get("env") if isinstance(entry.get("env"), dict) else {}
        raw_args = entry.get("args") if isinstance(entry.get("args"), list) else []
        results.append(
            {
                "name": name,
                "command": entry.get("command"),
                "url": entry.get("serverUrl") or entry.get("url"),
                "args": _redact_args(raw_args),
                "disabled": bool(entry.get("disabled", False)),
                "env_keys": sorted(str(k) for k in env_dict.keys()),
            }
        )
    return results


def scan_hooks(config_dir: Path, home_dir: Path | None = None) -> list[dict]:
    hooks_data = _load_json_safe(config_dir / "hooks.json")
    results: list[dict] = []
    for group_name in sorted(hooks_data.keys(), key=str.lower):
        events = hooks_data[group_name]
        if not isinstance(events, dict):
            continue
        for event_name, handlers in events.items():
            if not isinstance(handlers, list):
                continue
            for h in handlers:
                if not isinstance(h, dict):
                    continue
                cmd = str(h.get("command") or "")
                parts = cmd.strip().split()
                script_hint = _shorten_home(parts[-1], home_dir) if parts else "-"
                results.append(
                    {
                        "group": group_name,
                        "event": event_name,
                        "type": h.get("type", "command"),
                        "target": script_hint,
                        "timeout": h.get("timeout"),
                    }
                )
    return results


def scan_rules(gemini_home: Path, home_dir: Path | None = None) -> list[dict]:
    candidates = [
        gemini_home / "GEMINI.md",
        gemini_home / "config" / "GEMINI.md",
        gemini_home / "config" / "AGENTS.md",
    ]
    rules_dir = gemini_home / "config" / "rules"
    if rules_dir.is_dir():
        candidates.extend(sorted(p for p in rules_dir.glob("*.md") if p.is_file()))

    results: list[dict] = []
    for fp in candidates:
        if not fp.is_file():
            continue
        text = fp.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        heading = next((ln.lstrip("# ").strip() for ln in lines if ln.strip().startswith("#")), "-")
        results.append(
            {
                "path": _shorten_home(str(fp), home_dir),
                "lines": len(lines),
                "bytes": fp.stat().st_size,
                "heading": heading,
            }
        )
    return results


def scan_projects(projects_root: Path | None, home_dir: Path | None = None) -> dict:
    if not projects_root or not projects_root.is_dir():
        return {"root": None, "buckets": {}}

    buckets: dict[str, list[str]] = {}
    standard = ("repos", "chrome-extensions", "tools")
    for bucket in standard:
        bdir = projects_root / bucket
        if bdir.is_dir():
            buckets[bucket] = sorted(p.name for p in bdir.iterdir() if p.is_dir() and not p.name.startswith("."))

    others = sorted(
        p.name
        for p in projects_root.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name not in standard
    )
    if others:
        buckets["other"] = others

    return {"root": _shorten_home(str(projects_root), home_dir), "buckets": buckets}


def collect_inventory(gemini_home: Path, projects_root: Path | None = None, home_dir: Path | None = None) -> dict:
    config_dir = gemini_home / "config"
    cfg_data = _load_json_safe(config_dir / "config.json")
    return {
        "skills": scan_skills(config_dir),
        "plugins": scan_plugins(config_dir, cfg_data),
        "sidecars": scan_sidecars(cfg_data),
        "mcp": scan_mcp(config_dir),
        "hooks": scan_hooks(config_dir, home_dir=home_dir),
        "rules": scan_rules(gemini_home, home_dir=home_dir),
        "projects": scan_projects(projects_root, home_dir=home_dir),
    }


def search_inventory(inv: dict, query: str) -> dict:
    q = query.strip().lower()
    hits: dict[str, list] = {
        "skills": [],
        "plugins": [],
        "sidecars": [],
        "mcp": [],
        "hooks": [],
        "rules": [],
        "projects": [],
    }
    for s in inv["skills"]:
        hay = " ".join([s["name"], s["description"], " ".join(s["scripts"])]).lower()
        if q in hay:
            hits["skills"].append(s)
    for p in inv["plugins"]:
        hay = " ".join([p["name"], p["description"], p["status"]]).lower()
        if q in hay:
            hits["plugins"].append(p)
    for sc in inv["sidecars"]:
        if q in sc["name"].lower():
            hits["sidecars"].append(sc)
    for m in inv["mcp"]:
        hay = " ".join([m["name"], str(m["command"] or ""), " ".join(m["args"])]).lower()
        if q in hay:
            hits["mcp"].append(m)
    for h in inv["hooks"]:
        if q in f"{h['group']} {h['event']} {h['target']}".lower():
            hits["hooks"].append(h)
    for r in inv["rules"]:
        if q in f"{r['path']} {r['heading']}".lower():
            hits["rules"].append(r)
    for bucket, names in inv["projects"].get("buckets", {}).items():
        matched = [n for n in names if q in n.lower() or q in bucket.lower()]
        if matched:
            hits["projects"].append({"bucket": bucket, "matches": matched})
    return hits


def format_markdown(inv: dict, section: str = "all") -> str:
    lines: list[str] = []
    active_p = [p for p in inv["plugins"] if p["status"] == "active"]
    disabled_p = [p for p in inv["plugins"] if p["status"] == "disabled"]
    unlisted_p = [p for p in inv["plugins"] if p["status"] == "unlisted"]

    if section == "all":
        lines.append(
            f"# System-Kompass | Skills: {len(inv['skills'])} | "
            f"Plugins: {len(active_p)} aktiv / {len(disabled_p)} aus / {len(unlisted_p)} ungelistet | "
            f"MCP: {len(inv['mcp'])} | Hooks: {len(inv['hooks'])} | Rules: {len(inv['rules'])}"
        )
        lines.append("")

    if section in ("all", "skills"):
        lines.append("## Eigene Skills")
        lines.append("| Skill | Ver | Skripte | Kurzbeschreibung |")
        lines.append("|---|---|---|---|")
        for s in inv["skills"]:
            scr = ", ".join(s["scripts"]) if s["scripts"] else "-"
            lines.append(f"| `{s['name']}` | {s['version']} | {scr} | {s['short_description']} |")
        lines.append("")

    if section in ("all", "plugins"):
        lines.append("## Plugins")
        active_str = ", ".join(
            f"`{p['name']}` ({p['skills_count']}S/{p['rules_count']}R{'/MCP' if p['has_mcp'] else ''})"
            for p in active_p
        ) or "-"
        lines.append(f"- **Aktiv ({len(active_p)}):** {active_str}")
        if disabled_p:
            lines.append(f"- **Deaktiviert ({len(disabled_p)}):** " + ", ".join(f"`{p['name']}`" for p in disabled_p))
        if unlisted_p:
            lines.append(f"- **Ungelistet ({len(unlisted_p)}):** " + ", ".join(f"`{p['name']}`" for p in unlisted_p))
        lines.append("")

    if section in ("all", "sidecars") and inv["sidecars"]:
        lines.append("## Sidecars")
        lines.append("- " + ", ".join(f"`{s['name']}` ({s['state']})" for s in inv["sidecars"]))
        lines.append("")

    if section in ("all", "mcp") and inv["mcp"]:
        lines.append("## MCP-Server")
        for m in inv["mcp"]:
            status = "disabled" if m["disabled"] else "active"
            target = m["url"] or f"{m['command']} {' '.join(m['args'])}".strip()
            env_info = f" | env-keys: {', '.join(m['env_keys'])}" if m["env_keys"] else ""
            lines.append(f"- `{m['name']}` ({status}): `{target}`{env_info}")
        lines.append("")

    if section in ("all", "hooks") and inv["hooks"]:
        lines.append("## Hooks")
        for h in inv["hooks"]:
            lines.append(f"- `{h['group']}` [{h['event']}]: `{h['target']}` (timeout={h['timeout']}s)")
        lines.append("")

    if section in ("all", "rules") and inv["rules"]:
        lines.append("## Globale Rules")
        for r in inv["rules"]:
            lines.append(f"- `{r['path']}` ({r['lines']} Z.): {r['heading']}")
        lines.append("")

    if section in ("all", "projects") and inv["projects"].get("root"):
        lines.append(f"## Workspace-Projekte (`{inv['projects']['root']}`)")
        for bucket, names in inv["projects"]["buckets"].items():
            lines.append(f"- **{bucket}:** " + (", ".join(f"`{n}`" for n in names) if names else "-"))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def format_search_markdown(hits: dict, query: str) -> str:
    lines = [f"# System-Kompass Suche: `{query}`", ""]
    total = 0
    for s in hits["skills"]:
        total += 1
        scr = f" | Skripte: {', '.join(s['scripts'])}" if s["scripts"] else ""
        lines.append(f"- **Skill** `{s['name']}` ({s['version']}){scr} — {s['short_description']}")
    for p in hits["plugins"]:
        total += 1
        lines.append(f"- **Plugin** `{p['name']}` [{p['status']}] ({p['skills_count']} Skills)")
    for sc in hits["sidecars"]:
        total += 1
        lines.append(f"- **Sidecar** `{sc['name']}` ({sc['state']})")
    for m in hits["mcp"]:
        total += 1
        lines.append(f"- **MCP** `{m['name']}` ({'disabled' if m['disabled'] else 'active'})")
    for h in hits["hooks"]:
        total += 1
        lines.append(f"- **Hook** `{h['group']}` [{h['event']}] -> `{h['target']}`")
    for r in hits["rules"]:
        total += 1
        lines.append(f"- **Rule** `{r['path']}` — {r['heading']}")
    for pr in hits["projects"]:
        total += len(pr["matches"])
        lines.append(f"- **Projekt ({pr['bucket']})**: " + ", ".join(f"`{n}`" for n in pr["matches"]))
    if total == 0:
        lines.append("_Keine Treffer gefunden._")
    return "\n".join(lines) + "\n"


class TestScanSetup(unittest.TestCase):
    def _build_fixture(self, tmp: Path) -> tuple[Path, Path]:
        gem = tmp / ".gemini"
        cfg = gem / "config"
        ws = tmp / "workspace"
        (ws / "repos" / "demo-repo").mkdir(parents=True)
        (ws / "chrome-extensions" / "demo-ext").mkdir(parents=True)
        (cfg / "skills" / "alpha-skill" / "scripts").mkdir(parents=True)
        (cfg / "skills" / "alpha-skill" / "scripts" / "run.py").write_text("print('ok')\n", encoding="utf-8")
        (cfg / "skills" / "alpha-skill" / "scripts" / "__pycache__").mkdir()
        (cfg / "skills" / "alpha-skill" / "SKILL.md").write_text(
            "---\nname: alpha-skill\ndescription: >-\n  Erster Satz.\n  Zweiter Satz.\nmetadata:\n  version: 2.1-DE\n---\n# Alpha\n",
            encoding="utf-8",
        )
        (cfg / "plugins" / "plug-on" / "skills" / "s1").mkdir(parents=True)
        (cfg / "plugins" / "plug-off").mkdir(parents=True)
        (cfg / "plugins" / "plug-unlisted").mkdir(parents=True)
        (cfg / "config.json").write_text(
            json.dumps(
                {
                    "plugins": {"plug-on": {}, "plug-off": {"enabled": False}},
                    "sidecars": {"panel-a": {"enabled": True}},
                }
            ),
            encoding="utf-8",
        )
        (cfg / "mcp_config.json").write_text(
            json.dumps(
                {
                    "mcpServers": {
                        "gh": {
                            "command": "npx",
                            "args": ["-y", "pkg", "--token=SUPER_SECRET_123"],
                            "env": {"GITHUB_TOKEN": "GH_SECRET_456"},
                        }
                    }
                }
            ),
            encoding="utf-8",
        )
        (cfg / "hooks.json").write_text(
            json.dumps({"voice": {"Stop": [{"type": "command", "command": "python hook.py", "timeout": 10}]}}),
            encoding="utf-8",
        )
        (gem / "GEMINI.md").write_text(f"# Global Rule\nRoot: `{ws}`\n", encoding="utf-8")
        return gem, ws

    def test_inventory_and_redaction(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            gem, _ws = self._build_fixture(tmp)
            detected = detect_projects_root(gem)
            self.assertIsNotNone(detected)
            inv = collect_inventory(gem, detected, home_dir=tmp)

            self.assertEqual(len(inv["skills"]), 1)
            self.assertEqual(inv["skills"][0]["version"], "2.1-DE")
            self.assertEqual(inv["skills"][0]["scripts"], ["run.py"])

            statuses = {p["name"]: p["status"] for p in inv["plugins"]}
            self.assertEqual(statuses, {"plug-off": "disabled", "plug-on": "active", "plug-unlisted": "unlisted"})

            md = format_markdown(inv)
            js = json.dumps(inv)
            self.assertNotIn("SUPER_SECRET_123", md)
            self.assertNotIn("GH_SECRET_456", md)
            self.assertNotIn("SUPER_SECRET_123", js)
            self.assertNotIn("GH_SECRET_456", js)
            self.assertIn("GITHUB_TOKEN", md)

            hits = search_inventory(inv, "alpha")
            self.assertEqual(len(hits["skills"]), 1)


def main() -> int:
    parser = argparse.ArgumentParser(description="Live Antigravity System-Kompass scanner")
    parser.add_argument(
        "--section",
        choices=["all", "skills", "plugins", "sidecars", "mcp", "hooks", "rules", "projects"],
        default="all",
        help="Section to display",
    )
    parser.add_argument("--find", help="Case-insensitive keyword search across all inventory sections")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    parser.add_argument("--gemini-home", help="Override ~/.gemini path")
    parser.add_argument("--projects-root", help="Override workspace projects root")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    args = parser.parse_args()

    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestScanSetup)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    gemini_home = resolve_gemini_home(args.gemini_home)
    projects_root = detect_projects_root(gemini_home, args.projects_root)
    inv = collect_inventory(gemini_home, projects_root)

    if args.find:
        hits = search_inventory(inv, args.find)
        if args.json:
            print(json.dumps(hits, indent=2, ensure_ascii=False))
        else:
            print(format_search_markdown(hits, args.find), end="")
        return 0

    if args.json:
        payload = inv if args.section == "all" else {args.section: inv[args.section]}
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print(format_markdown(inv, section=args.section), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
