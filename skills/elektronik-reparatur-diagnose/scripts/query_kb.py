#!/usr/bin/env python3
"""KI- und Werkstatt-Abfragewerkzeug für `elektronik-reparatur-diagnose`.

Ermöglicht gezielte Navigation entlang der Diagnosekette:
Symptom -> Gerätearchitektur/Baugruppe -> Bauteil -> Messverfahren -> Diagnosefall -> Quelle.

Verwendung:
    PYTHONDONTWRITEBYTECODE=1 python3 scripts/query_kb.py --stats
    PYTHONDONTWRITEBYTECODE=1 python3 scripts/query_kb.py --search "Feinwaage"
    PYTHONDONTWRITEBYTECODE=1 python3 scripts/query_kb.py --architecture arch_precision_scale
    PYTHONDONTWRITEBYTECODE=1 python3 scripts/query_kb.py --procedure measurement_dc_voltage_rail_001
    PYTHONDONTWRITEBYTECODE=1 python3 scripts/query_kb.py --case scale_display_dark_001
    PYTHONDONTWRITEBYTECODE=1 python3 scripts/query_kb.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

import yaml  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def load_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def parse_md_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}
    data = yaml.safe_load(m.group(1))
    return data if isinstance(data, dict) else {}


def build_index(repo_root: Path = ROOT) -> dict[str, Any]:
    index: dict[str, Any] = {
        "sources": {},
        "procedures": {},
        "architectures": {},
        "cases": {},
        "knowledge": {},
    }

    sc_path = repo_root / "sources" / "source_catalog.yaml"
    if sc_path.exists():
        for src in (load_yaml(sc_path) or {}).get("sources", []):
            index["sources"][src["source_id"]] = src

    proc_path = repo_root / "diagnostics" / "measurement_procedures" / "procedures.yaml"
    if proc_path.exists():
        for proc in (load_yaml(proc_path) or {}).get("procedures", []):
            index["procedures"][proc["id"]] = proc

    arch_root = repo_root / "device_architectures"
    if arch_root.exists():
        for yf in sorted(arch_root.rglob("*.yaml")):
            data = load_yaml(yf) or {}
            aid = data.get("architecture_id")
            if aid:
                data["_path"] = str(yf.relative_to(repo_root))
                index["architectures"][aid] = data

    case_root = repo_root / "diagnostics" / "case_studies"
    if case_root.exists():
        for yf in sorted(case_root.glob("*.yaml")):
            data = load_yaml(yf) or {}
            cid = data.get("case_id")
            if cid:
                data["_path"] = str(yf.relative_to(repo_root))
                index["cases"][cid] = data

    for folder in (
        repo_root / "knowledge",
        repo_root / "diagnostics" / "troubleshooting_methods",
        repo_root / "diagnostics" / "fault_patterns",
        repo_root / "diagnostics" / "diagnostic_workflows",
    ):
        if not folder.exists():
            continue
        for md in sorted(folder.rglob("*.md")):
            fm = parse_md_frontmatter(md)
            eid = fm.get("id")
            if eid:
                fm["_path"] = str(md.relative_to(repo_root))
                index["knowledge"][eid] = fm

    return index


def search_index(index: dict[str, Any], term: str) -> dict[str, list[dict[str, str]]]:
    q = term.lower().strip()
    hits: dict[str, list[dict[str, str]]] = {
        "architectures": [],
        "cases": [],
        "procedures": [],
        "knowledge": [],
        "sources": [],
    }
    for section in hits:
        for item_id, item in index[section].items():
            blob = json.dumps(item, ensure_ascii=False).lower()
            if q in blob:
                hits[section].append(
                    {
                        "id": item_id,
                        "title": str(item.get("title", item_id)),
                        "path": str(item.get("_path", "")),
                    }
                )
    return hits


def run_self_test() -> int:
    idx = build_index(ROOT)
    assert len(idx["sources"]) >= 8, "Mindestens 8 Quellen erwartet"
    assert len(idx["procedures"]) >= 10, "Mindestens 10 Messverfahren erwartet"
    assert len(idx["architectures"]) >= 6, "Mindestens 6 Gerätearchitekturen erwartet"
    assert len(idx["cases"]) >= 7, "Mindestens 7 Diagnosefälle erwartet"
    assert len(idx["knowledge"]) >= 15, "Mindestens 15 Wissenseinträge erwartet"
    hits = search_index(idx, "Feinwaage")
    assert any(c["id"] == "scale_display_dark_001" for c in hits["cases"]), "Feinwaage-Fall nicht gefunden"
    print(
        f"SELF-TEST PASSED (sources={len(idx['sources'])}, procedures={len(idx['procedures'])}, "
        f"architectures={len(idx['architectures'])}, cases={len(idx['cases'])}, knowledge={len(idx['knowledge'])})"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Abfrage- und Navigations-CLI für die Elektronik-Wissensbasis.")
    parser.add_argument("--stats", action="store_true", help="Bestandsübersicht ausgeben")
    parser.add_argument("--search", type=str, help="Volltextsuche über alle Entitäten (Symptom, Bauteil, Gerät)")
    parser.add_argument("--architecture", type=str, help="Gerätearchitektur per ID anzeigen")
    parser.add_argument("--procedure", type=str, help="Messverfahren per ID anzeigen")
    parser.add_argument("--case", type=str, help="Diagnosefall per ID anzeigen")
    parser.add_argument("--source", type=str, help="Quelle per SRC-ID anzeigen")
    parser.add_argument("--self-test", action="store_true", help="Selbsttest ausführen")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    idx = build_index(ROOT)

    if args.stats:
        summary = {k: len(v) for k, v in idx.items()}
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0
    if args.search:
        print(json.dumps(search_index(idx, args.search), indent=2, ensure_ascii=False))
        return 0
    if args.architecture:
        item = idx["architectures"].get(args.architecture)
        if not item:
            print(f"Nicht gefunden: {args.architecture}", file=sys.stderr)
            return 1
        print(json.dumps(item, indent=2, ensure_ascii=False))
        return 0
    if args.procedure:
        item = idx["procedures"].get(args.procedure)
        if not item:
            print(f"Nicht gefunden: {args.procedure}", file=sys.stderr)
            return 1
        print(json.dumps(item, indent=2, ensure_ascii=False))
        return 0
    if args.case:
        item = idx["cases"].get(args.case)
        if not item:
            print(f"Nicht gefunden: {args.case}", file=sys.stderr)
            return 1
        print(json.dumps(item, indent=2, ensure_ascii=False))
        return 0
    if args.source:
        item = idx["sources"].get(args.source)
        if not item:
            print(f"Nicht gefunden: {args.source}", file=sys.stderr)
            return 1
        print(json.dumps(item, indent=2, ensure_ascii=False))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
