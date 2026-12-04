#!/usr/bin/env python3
"""Schnelles CLI-Abfragewerkzeug für organische-synthese-und-laborpraxis (v3.0-DE).

Durchsucht gezielt SKILL.md sowie die Referenzmodule 01, 01b, 02, 02b und 03, ohne dass ein KI-Agent
große Markdown-Dateien (>30k–60k Tokens) vollständig in den Kontext laden muss.

Unterstützte Suchmodi:
  --search "<begriff>"          Volltext- & Tabellenzeilensuche über alle Kernmodule
  --rxno "<id_oder_name>"       Direktsuche in den 658 RXNO-Klassen & 84 MOP-Prozessen (Modul 02b)
  --reaction "<namensreaktion>" Direktsuche im 5-Punkte-Namensreaktionen-Katalog (Modul 02 & 02b)
  --solvent "<lösungsmittel>"   Lösungsmittel-Daten, Azeotrope, Trocknung (Modul 01b) & NMR-Signale (Modul 03)
  --pka "<säure_oder_base>"     pKs-Werte in H2O & DMSO + Deprotonierungs-Thermodynamik (Modul 01b)
  --pg "<schutzgruppe>"         Schutzgruppen-Einführung, Stabilität & Orthogonalität (Modul 01b)
  --cooling "<temp_oder_bad>"   Kühlbäder von 0 °C bis -196 °C (Modul 03)
  --quench "<reagenz>"          Reagenz-spezifische Quench-Matrix & Nebenprodukt-Purge (SKILL.md & Modul 03)
  --nmr "<shift_oder_motiv>"    1H/13C-NMR-Shifts, Kopplungen & Restlösungsmittel (Modul 03)
  --troubleshooting "<symptom>" Labor-Troubleshooting- & Rettungs-Matrix (Modul 03 Abschnitt 5.3)
  --self-test                   Selbsttest aller 10 Abfragemodi
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

sys.dont_write_bytecode = True

ROOT = pathlib.Path(__file__).resolve().parent.parent

MODULE_FILES: dict[str, str] = {
    "SKILL": "SKILL.md",
    "01": "references/01_Reaktionsmechanismen_Reagenzien_und_Selektivitaet.md",
    "01b": "references/01b_Schutzgruppen_pKs_und_Loesungsmittel.md",
    "02": "references/02_Retrosynthese_und_Namensreaktionen_Katalog.md",
    "02b": "references/02b_Ontologie_RXNO_MOP_und_ReactionClassifier.md",
    "03": "references/03_Laborpraxis_Aufarbeitung_Trennung_und_Analytik.md",
}


def _search_files(
    query: str,
    target_keys: list[str],
    section_filter: str | None = None,
    limit: int = 15,
) -> list[dict[str, object]]:
    q_tokens = [t.lower() for t in query.strip().split() if t.strip()]
    if not q_tokens:
        return []

    hits: list[dict[str, object]] = []
    sec_filter_low = section_filter.lower() if section_filter else None

    for key in target_keys:
        rel = MODULE_FILES[key]
        path = ROOT / rel
        if not path.is_file():
            continue
        cur_h2 = ""
        cur_h3 = ""
        lines = path.read_text(encoding="utf-8").splitlines()
        for lineno, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("## "):
                cur_h2 = stripped[3:].strip()
                cur_h3 = ""
            elif stripped.startswith("### "):
                cur_h3 = stripped[4:].strip()

            sec_context = f"{cur_h2} > {cur_h3}".strip(" >")
            if sec_filter_low and sec_filter_low not in sec_context.lower():
                continue

            low = line.lower()
            if all(tok in low for tok in q_tokens):
                hits.append(
                    {
                        "file": rel,
                        "line": lineno,
                        "section": sec_context,
                        "content": stripped[:700] + (" …" if len(stripped) > 700 else ""),
                    }
                )
                if len(hits) >= limit:
                    return hits
    return hits


def run_query(mode: str, query: str, limit: int = 15) -> dict[str, object]:
    mode_map: dict[str, tuple[list[str], str | None]] = {
        "search": (["SKILL", "01", "01b", "02", "02b", "03"], None),
        "rxno": (["02b"], None),
        "reaction": (["02", "02b"], None),
        "solvent": (["01b", "03"], "Lösungsmittel"),
        "pka": (["01b"], "pK"),
        "pg": (["01b"], "Schutzgruppen"),
        "cooling": (["03"], "Kühlbäder"),
        "quench": (["SKILL", "03"], None),
        "nmr": (["03"], "NMR"),
        "troubleshooting": (["03"], "Troubleshooting"),
    }
    targets, sec_filter = mode_map.get(mode, (["SKILL", "01", "01b", "02", "02b", "03"], None))
    hits = _search_files(query, targets, section_filter=sec_filter, limit=limit)
    if not hits and sec_filter is not None:
        # Fallback ohne Abschnittsfilter in denselben Zieldateien
        hits = _search_files(query, targets, section_filter=None, limit=limit)
    return {
        "ok": True,
        "mode": mode,
        "query": query,
        "count": len(hits),
        "hits": hits,
    }


def run_self_test() -> int:
    checks = [
        ("rxno", "RXNO:0000018"),
        ("rxno", "MOP:0000003"),
        ("reaction", "Swern"),
        ("reaction", "Mitsunobu"),
        ("solvent", "THF"),
        ("pka", "LDA"),
        ("pg", "TBS"),
        ("cooling", "-84"),
        ("quench", "Fieser"),
        ("nmr", "Silikonfett"),
        ("troubleshooting", "Protodeboronierung"),
        ("search", "Diazidomethan"),
    ]
    for mode, q in checks:
        res = run_query(mode, q, limit=5)
        assert res["count"] > 0, f"Selbsttest fehlgeschlagen fuer mode={mode}, query={q}"
    print(f"OK: query_kb.py (v3.0-DE) Selbsttest bestanden ({len(checks)}/{len(checks)} Abfragemodi verifiziert).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CLI-Wissenssuche fuer organische-synthese-und-laborpraxis (v3.0-DE)")
    parser.add_argument("--self-test", action="store_true", help="Fuehrt interne Selbsttests aller Suchmodi aus")
    parser.add_argument("--search", help="Volltextsuche ueber alle Kernmodule")
    parser.add_argument("--rxno", help="Suche in 658 RXNO-Klassen und 84 MOP-Prozessen (Modul 02b)")
    parser.add_argument("--reaction", help="Suche im Namensreaktionen-Katalog (Modul 02/02b)")
    parser.add_argument("--solvent", help="Suche in der Loesungsmittel- und NMR-Referenz (Modul 01b/03)")
    parser.add_argument("--pka", help="Suche in der pKs-Referenzskala (Modul 01b)")
    parser.add_argument("--pg", help="Suche in den Schutzgruppen- und Orthogonalitaets-Tabellen (Modul 01b)")
    parser.add_argument("--cooling", help="Suche in der Kuehlbad-Referenz (Modul 03)")
    parser.add_argument("--quench", help="Suche in Quench-Matrix und Nebenprodukt-Abtrennung (SKILL.md/Modul 03)")
    parser.add_argument("--nmr", help="Suche in 1H/13C-NMR-Verschiebungen und Restloesungsmitteln (Modul 03)")
    parser.add_argument("--troubleshooting", help="Suche in der Labor-Troubleshooting-Matrix (Modul 03)")
    parser.add_argument("--limit", type=int, default=12, help="Maximale Trefferzahl (Standard: 12)")
    parser.add_argument("--json", action="store_true", help="Ausgabe als JSON")

    args = parser.parse_args()
    if args.self_test:
        return run_self_test()

    active_mode = None
    active_query = None
    for m in ("search", "rxno", "reaction", "solvent", "pka", "pg", "cooling", "quench", "nmr", "troubleshooting"):
        val = getattr(args, m, None)
        if val:
            active_mode = m
            active_query = val
            break

    if not active_mode or not active_query:
        parser.print_help()
        return 0

    res = run_query(active_mode, active_query, limit=args.limit)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"# Treffer für `--{active_mode} \"{active_query}\"` ({res['count']} Treffer)\n")
        for h in res["hits"]:  # type: ignore[union-attr]
            print(f"- **`{h['file']}:{h['line']}`** (*{h['section']}*)\n  {h['content']}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
