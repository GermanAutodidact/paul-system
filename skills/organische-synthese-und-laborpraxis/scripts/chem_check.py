#!/usr/bin/env python3
"""Cheminformatik-, Mechanismus-, Stöchiometrie- & Sicherheits-Prüfskript (v3.0-DE).

Implementiert die Prüfregeln aus SKILL.md (Abschnitt 1.2, 1.3, 2.2, 2.4, 3.1–3.4 und 4.1–4.2):
- lone-pairs : Exakte Berechnung freier Elektronenpaare (N_LP) & Oktett-/Valenzgrenzen (Periode 1–5)
- sanitize   : RDKit-Valenz-, Oktett-, Chiralitäts-, Metall- und Größencheck (mit Pure-Python-Fallback)
- balance    : Massen-, implizite+explizite H- und Ladungsbilanz + automatische Fehlerdiagnose (SKILL.md 1.3.3)
- smarts     : Funktionelle-Gruppen- und Warnmotiv-Erkennung (SMILES/SMARTS)
- mechanism  : MechanismSpec-2.1-Prüfer (Atom-Mapping, 4 Pfeiltypen A–D, Ladungs-/Bindungs-Algebra, Kontinuität)
- stoich     : Labor-Stöchiometrie-, Molaritäts-, Einwaage-/Volumen- & Fieser-1:1:3-Workup-Rechner
- safety     : Smith-Azid-C/N-Regel, RDBE, Stickstoffregel, adiabatischer Temperaturanstieg & Inkompatibilitäten
- --self-test: Umfassender Selbsttest aller 7 Module
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from collections import Counter

sys.dont_write_bytecode = True

VALENCE_ELECTRONS: dict[str, int] = {
    "H": 1,
    "B": 3,
    "C": 4,
    "N": 5,
    "O": 6,
    "F": 7,
    "Si": 4,
    "P": 5,
    "S": 6,
    "Cl": 7,
    "Br": 7,
    "I": 7,
}

# Physikalisch-chemische Obergrenzen fuer Kovalenz (V_max), Valenzelektronenschale (E_max) und |Q_formal|
ELEMENT_LIMITS: dict[str, tuple[int, int, int]] = {
    "H": (1, 2, 1),
    "B": (4, 8, 2),
    "C": (4, 8, 2),
    "N": (4, 8, 2),
    "O": (3, 8, 2),
    "F": (2, 8, 1),
    "Si": (6, 12, 2),
    "P": (6, 12, 2),
    "S": (6, 12, 2),
    "Cl": (7, 14, 3),
    "Br": (7, 14, 3),
    "I": (7, 14, 3),
}

METAL_ATOMIC_NUMBERS: set[int] = (
    {3, 4}
    | set(range(11, 14))
    | set(range(19, 32))
    | set(range(37, 51))
    | set(range(55, 58))
    | set(range(72, 83))
)

CANONICAL_SMARTS: dict[str, str] = {
    "Alkohol (sp3-C)": "[OX2H1][CX4]",
    "Primaerer Alkohol (ohne MeOH)": "[CX4H2][OX2H1]",
    "Sekundaerer Alkohol": "[CX4H1][OX2H1]",
    "Tertiaerer Alkohol": "[CX4H0]([OX2H1])([#6])([#6])[#6]",
    "Phenol": "c[OX2H1]",
    "Aldehyd": "[CX3H1](=O)[#6,H]",
    "Keton": "[#6][CX3](=O)[#6]",
    "Carbonsaeure": "[CX3](=O)[OX2H1]",
    "Carboxylat": "[CX3](=O)[O-]",
    "Carbonsaeureester": "[#6,H][CX3](=O)[OX2H0][#6;!$(C=[O,N,S])]",
    "Carbonsaeureanhydrid": "[CX3](=O)[OX2H0][CX3](=O)",
    "Amid": "[#6,H][CX3](=O)[NX3;!$(N-C=[O,S])]",
    "Neutrales Amin": "[NX3;$(N-[#6]);!$(N-C=O);!$(N-S(=O)=O);!$(N-P=O);!$(N=*)]",
    "Primaeres Amin": "[NX3H2;$(N-[#6]);!$(N-C=O);!$(N-S(=O)=O);!$(N-P=O)]",
    "Ether (ohne Ester)": "[#6][OX2H0;!$(O-C=O)][#6]",
    "Alkylhalogenid": "[CX4][F,Cl,Br,I]",
    "Arylhalogenid": "c[F,Cl,Br,I]",
    "Alken": "C=C",
    "Alkin": "C#C",
    "Nitril": "C#N",
    "Boronsaeure": "[BX3]([OX2H1])[OX2H1]",
    "Nitrogruppe": "[$([NX3](=O)=O),$([NX3+](=O)[O-])]",
    "Azid": "[$([NX2]=[NX2+]=[NX1-]),$([NX1-]=[NX2+]=[NX2])]",
    "Thiol": "[#6][SX2H1]",
    "Sulfid": "[#6][SX2H0][#6]",
    "Sulfoxid": "[#6][SX3](=O)[#6]",
    "Sulfon": "[#6][SX4](=O)(=O)[#6]",
    "Alert: Saeurechlorid": "C(=O)Cl",
    "Alert: Epoxid": "C1OC1",
    "Alert: Michael-Akzeptor": "C=CC(=O)",
    "Alert: Brenzkatechin": "Oc1ccccc1O",
    "Alert: Rhodanin": "O=C1CSC(=S)N1",
}


def compute_lone_pairs(
    element: str, formal_charge: int, total_valence: int, radical_electrons: int = 0
) -> dict[str, object]:
    """Berechnet N_LP = (N_Valenzelektronen - Q_formal - V_gesamt - N_Radikale) / 2."""
    if element not in VALENCE_ELECTRONS:
        return {
            "valid": False,
            "error": f"Element '{element}' nicht in Hauptgruppen-Tabelle {sorted(VALENCE_ELECTRONS)}",
        }
    if total_valence < 0 or radical_electrons < 0:
        return {
            "valid": False,
            "element": element,
            "error": f"Negative Valenz ({total_valence}) oder Radikalzahl ({radical_electrons}) unzulaessig.",
        }
    v_max, e_max, q_max = ELEMENT_LIMITS[element]
    if abs(formal_charge) > q_max:
        return {
            "valid": False,
            "element": element,
            "error": f"Unphysikalische Formalladung Q={formal_charge} an Element '{element}' (|Q| > {q_max}).",
        }
    n_val = VALENCE_ELECTRONS[element]
    numerator = n_val - formal_charge - total_valence - radical_electrons
    if numerator < 0 or numerator % 2 != 0:
        return {
            "valid": False,
            "element": element,
            "n_lone_pairs": numerator / 2,
            "error": f"Ungueltige Valenz/Elektronenzahl (Zaehler={numerator})",
        }
    n_lp = numerator // 2
    own_electrons = 2 * total_valence + 2 * n_lp + radical_electrons

    if element == "H":
        if total_valence > 1 or own_electrons > 2:
            return {
                "valid": False,
                "element": element,
                "n_lone_pairs": n_lp,
                "error": f"Wasserstoff ueberschreitet Duplett-Grenze (V={total_valence}, Valenzelektronen={own_electrons} > 2).",
            }
    elif element in {"B", "C", "N", "O", "F"}:
        if total_valence > v_max or own_electrons > e_max:
            return {
                "valid": False,
                "element": element,
                "n_lone_pairs": n_lp,
                "error": f"Oktett-/Valenzverletzung an Periode-2-Element '{element}' (V={total_valence} > {v_max} oder e-={own_electrons} > {e_max}).",
            }
    else:
        if total_valence > v_max or own_electrons > e_max:
            return {
                "valid": False,
                "element": element,
                "n_lone_pairs": n_lp,
                "error": f"Valenz-/Schalenverletzung an Hauptgruppenelement '{element}' (V={total_valence} > {v_max} oder e-={own_electrons} > {e_max}).",
            }

    return {
        "valid": True,
        "element": element,
        "valence_electrons": n_val,
        "formal_charge": formal_charge,
        "total_valence": total_valence,
        "radical_electrons": radical_electrons,
        "n_lone_pairs": n_lp,
    }


def _load_rdkit():
    try:
        from rdkit import Chem  # type: ignore
        from rdkit.Chem import Descriptors, rdMolDescriptors  # type: ignore

        return Chem, Descriptors, rdMolDescriptors, None
    except Exception as exc:
        return None, None, None, str(exc)


def cmd_sanitize(smiles: str) -> dict[str, object]:
    Chem, Descriptors, rdMolDescriptors, err = _load_rdkit()
    if Chem is None:
        return {
            "ok": False,
            "tool_available": False,
            "error": f"RDKit nicht installiert ({err}). Installation z. B. via 'pip install rdkit'.",
        }
    mol = Chem.MolFromSmiles(smiles, sanitize=False)
    if mol is None:
        return {"ok": False, "tool_available": True, "smiles": smiles, "error": "SMILES nicht parsbar."}
    try:
        Chem.SanitizeMol(mol)
    except Exception as exc:
        return {
            "ok": False,
            "tool_available": True,
            "smiles": smiles,
            "error": f"Sanitization fehlgeschlagen: {exc}",
        }

    warnings: list[str] = []
    chiral = Chem.FindMolChiralCenters(mol, includeUnassigned=True)
    unassigned = [idx for idx, label in chiral if label == "?"]
    if unassigned:
        warnings.append(f"Unzugewiesene Stereozentren ('?') an Atom-Indizes: {unassigned}")

    dummies = [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum() == 0]
    if dummies:
        warnings.append(f"Dummy-/Wildcard-Atome (*) an Indizes: {dummies}")

    metals = [
        (a.GetIdx(), a.GetSymbol())
        for a in mol.GetAtoms()
        if a.GetAtomicNum() in METAL_ATOMIC_NUMBERS
    ]
    if metals:
        warnings.append(f"Metallatome vorhanden (Vorsicht bei Standardisierung): {metals}")

    heavy = mol.GetNumHeavyAtoms()
    if heavy > 80:
        warnings.append(f"Grosses Molekuel ({heavy} Schweratome > 80)")

    return {
        "ok": True,
        "tool_available": True,
        "canonical_smiles": Chem.MolToSmiles(mol, isomericSmiles=True),
        "formula": rdMolDescriptors.CalcMolFormula(mol),
        "exact_mass": round(Descriptors.ExactMolWt(mol), 6),
        "formal_charge": Chem.GetFormalCharge(mol),
        "heavy_atoms": heavy,
        "chiral_centers": chiral,
        "warnings": warnings,
    }


def _atom_and_charge_counts_pure_python(smiles_list: list[str]) -> tuple[Counter[str], int, list[str]]:
    """Deterministischer Pure-Python-SMILES-Bilanzzaehler (Fallback falls RDKit nicht installiert ist)."""
    counts: Counter[str] = Counter()
    total_charge = 0
    errors: list[str] = []
    std_valences: dict[str, tuple[int, ...]] = {
        "B": (3,),
        "C": (4,),
        "N": (3, 5),
        "O": (2,),
        "P": (3, 5),
        "S": (2, 4, 6),
        "F": (1,),
        "Cl": (1,),
        "Br": (1,),
        "I": (1,),
    }
    token_re = re.compile(
        r"(\[[^\]]+\]|Br|Cl|[BCNOPSFIbcnops]|%[0-9]{2}|[0-9]|[=#:\-\(\)])"
    )

    for smi in smiles_list:
        smi = smi.strip()
        if not smi:
            continue
        pos = 0
        tokens: list[str] = []
        while pos < len(smi):
            m = token_re.match(smi, pos)
            if not m:
                errors.append(f"Ungueltiger SMILES-Token in '{smi}' ab Position {pos}")
                break
            tokens.append(m.group(1))
            pos = m.end()
        if pos < len(smi):
            continue

        atoms: list[dict[str, object]] = []
        bonds: list[tuple[int, int, float]] = []
        stack: list[int] = []
        prev_atom: int | None = None
        pending_bo: float | None = None
        rings: dict[str, tuple[int, float | None]] = {}

        for tok in tokens:
            if tok == "(":
                if prev_atom is not None:
                    stack.append(prev_atom)
            elif tok == ")":
                if stack:
                    prev_atom = stack.pop()
            elif tok in ("-", "=", "#", ":"):
                pending_bo = {"-": 1.0, "=": 2.0, "#": 3.0, ":": 1.5}[tok]
            elif tok[0].isdigit() or tok.startswith("%"):
                if prev_atom is None:
                    errors.append(f"Ringnummer ohne Atom in '{smi}'")
                    break
                if tok in rings:
                    other_idx, r_bo = rings.pop(tok)
                    bo = pending_bo or r_bo
                    if bo is None:
                        bo = 1.5 if (bool(atoms[prev_atom]["arom"]) and bool(atoms[other_idx]["arom"])) else 1.0
                    bonds.append((prev_atom, other_idx, bo))
                else:
                    rings[tok] = (prev_atom, pending_bo)
                pending_bo = None
            else:
                is_bracket = tok.startswith("[")
                if is_bracket:
                    inner = tok[1:-1]
                    inner = re.sub(r":\d+$", "", inner)
                    inner = re.sub(r"^\d+", "", inner)
                    m_el = re.match(r"^([A-Za-z][a-z]?)", inner)
                    if not m_el:
                        errors.append(f"Ungueltiges Klammeratom '{tok}' in '{smi}'")
                        break
                    raw_sym = m_el.group(1)
                    rest = inner[m_el.end() :]
                    rest = rest.replace("@", "")
                    arom = raw_sym[0].islower()
                    sym = raw_sym.capitalize()
                    m_h = re.search(r"H(\d*)", rest)
                    exp_h = (int(m_h.group(1)) if m_h.group(1) else 1) if m_h else 0
                    chg = 0
                    m_chg = re.search(r"([+-]+|\+\d+|\-\d+)", rest)
                    if m_chg:
                        cs = m_chg.group(1)
                        if cs.startswith("+"):
                            chg = int(cs[1:]) if cs[1:].isdigit() else len(cs)
                        elif cs.startswith("-"):
                            chg = -(int(cs[1:]) if cs[1:].isdigit() else len(cs))
                else:
                    arom = tok[0].islower()
                    sym = tok.capitalize()
                    exp_h = 0
                    chg = 0

                cur_idx = len(atoms)
                atoms.append({"sym": sym, "arom": arom, "bracket": is_bracket, "exp_h": exp_h, "chg": chg})
                if prev_atom is not None:
                    bo = pending_bo
                    if bo is None:
                        bo = 1.5 if (arom and bool(atoms[prev_atom]["arom"])) else 1.0
                    bonds.append((prev_atom, cur_idx, bo))
                prev_atom = cur_idx
                pending_bo = None

        if rings:
            errors.append(f"Ungeoeffneter/ungeschlossener Ring in '{smi}'")
            continue

        bo_sums = [0.0] * len(atoms)
        for u, v, bo in bonds:
            bo_sums[u] += bo
            bo_sums[v] += bo

        for idx_a, a in enumerate(atoms):
            sym = str(a["sym"])
            chg = int(a["chg"])  # type: ignore[arg-type]
            exp_h = int(a["exp_h"])  # type: ignore[arg-type]
            total_charge += chg
            counts[sym] += 1
            if bool(a["bracket"]):
                counts["H"] += exp_h
            elif sym != "H" and sym in std_valences:
                b_val = int(round(bo_sums[idx_a]))
                targets = std_valences[sym]
                target_v = next((tv for tv in targets if tv >= b_val), targets[-1])
                counts["H"] += max(0, target_v - b_val)

    return counts, total_charge, errors


def _atom_and_charge_counts_rdkit(Chem, smiles_list: list[str]) -> tuple[Counter[str], int, list[str]]:
    counts: Counter[str] = Counter()
    charge = 0
    errors: list[str] = []
    for smi in smiles_list:
        smi = smi.strip()
        if not smi:
            continue
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            errors.append(f"Ungueltiger SMILES: {smi}")
            continue
        charge += Chem.GetFormalCharge(mol)
        for atom in mol.GetAtoms():
            sym = atom.GetSymbol()
            counts[sym] += 1
            if sym != "H":
                counts["H"] += atom.GetTotalNumHs()
    return counts, charge, errors


def _diagnose_unbalanced(atoms_delta: dict[str, int], charge_delta: int) -> tuple[list[str], list[str]]:
    """Erzeugt die in SKILL.md 1.3.3 geforderte chemische Ursachendiagnose bei Bilanzbruch."""
    diag: list[str] = []
    suggestions: list[str] = []
    heavy_deltas = {k: v for k, v in atoms_delta.items() if k != "H"}
    dh = atoms_delta.get("H", 0)

    if not heavy_deltas and dh != 0:
        if dh > 0:
            diag.append(
                f"Reine Wasserstoff-Differenz (Delta H = +{dh}): Gleichung impliziert Netto-Reduktion oder Protonierung — Reduktions-/Hydrid- oder Protonenquelle fehlt."
            )
            if dh == 2 and charge_delta == 0:
                suggestions.append("H2 ([H][H]) oder Hydrid + Proton ([H-] + [H+])")
            elif dh == 1 and charge_delta == 1:
                suggestions.append("Protonendonor (z. B. H3O+ / HA)")
        else:
            diag.append(
                f"Reine Wasserstoff-Differenz (Delta H = {dh}): Gleichung impliziert Netto-Oxidation oder Deprotonierung — Oxidationsmittel, Wasserstoffakzeptor oder Base fehlt."
            )
            if dh == -2 and charge_delta == 0:
                suggestions.append("Oxidationsmittel / H2-Abspaltung")
            elif dh == -1 and charge_delta == -1:
                suggestions.append("Base (Deprotonierung)")

    if heavy_deltas:
        delta_str = ", ".join(f"{k}: {v:+d}" for k, v in sorted(heavy_deltas.items()))
        diag.append(
            f"Schweratom-Differenz ({delta_str}): Abgangsgruppe, Kupplungs-Nebenprodukt (z. B. H2O, HX, O=PPh3) oder stoechiometrischer Faktor fehlt."
        )
        # Typische fehlende Kleinmolekuele auf Produktseite (negative Werte in delta = fehlen rechts)
        missing_right = {k: -v for k, v in atoms_delta.items() if v < 0}
        if missing_right == {"H": 2, "O": 1}:
            suggestions.append("H2O (Kondensations-Nebenprodukt O)")
        elif missing_right in ({"H": 1, "Cl": 1}, {"H": 1, "Br": 1}, {"H": 1, "I": 1}):
            hal = next(k for k in missing_right if k != "H")
            suggestions.append(f"H{hal} (Abgangsgruppe + Proton)")
        elif missing_right == {"C": 1, "O": 2}:
            suggestions.append("CO2 (Decarboxylierung O=C=O)")
        elif missing_right == {"N": 2}:
            suggestions.append("N2 (Stickstoff-Abspaltung N#N)")

    if charge_delta != 0:
        diag.append(
            f"Ladungs-Differenz (Delta Q = {charge_delta:+d}): Gesamtformalladung nicht erhalten — Gegenion, Proton (H+) oder Elektronentransfer fehlt."
        )

    return diag, suggestions


def cmd_balance(rxn_smiles: str) -> dict[str, object]:
    parts = rxn_smiles.split(">")
    if len(parts) != 3:
        return {
            "ok": False,
            "error": "Erwartetes Format: 'Reactants > Reagents > Products' (genau 2 '>').",
        }
    reactants = [s for s in parts[0].split(".") if s.strip()]
    reagents = [s for s in parts[1].split(".") if s.strip()]
    products = [s for s in parts[2].split(".") if s.strip()]

    Chem, _, _, _ = _load_rdkit()
    if Chem is not None:
        r_cnt, r_chg, r_err = _atom_and_charge_counts_rdkit(Chem, reactants)
        a_cnt, a_chg, a_err = _atom_and_charge_counts_rdkit(Chem, reagents)
        p_cnt, p_chg, p_err = _atom_and_charge_counts_rdkit(Chem, products)
        engine = "rdkit"
    else:
        r_cnt, r_chg, r_err = _atom_and_charge_counts_pure_python(reactants)
        a_cnt, a_chg, a_err = _atom_and_charge_counts_pure_python(reagents)
        p_cnt, p_chg, p_err = _atom_and_charge_counts_pure_python(products)
        engine = "pure-python"
    all_errs = r_err + a_err + p_err
    if all_errs:
        return {"ok": False, "tool_available": True, "engine": engine, "errors": all_errs}

    def delta(left_c: Counter[str], left_q: int) -> tuple[dict[str, int], int]:
        elems = set(left_c) | set(p_cnt)
        d = {e: p_cnt[e] - left_c[e] for e in sorted(elems) if p_cnt[e] - left_c[e] != 0}
        return d, p_chg - left_q

    d_no_reag, q_no_reag = delta(r_cnt, r_chg)
    d_with_reag, q_with_reag = delta(r_cnt + a_cnt, r_chg + a_chg)

    balanced_without = not d_no_reag and q_no_reag == 0
    balanced_with = not d_with_reag and q_with_reag == 0
    status = "balanced" if (balanced_without or balanced_with) else "unbalanced"

    active_d = d_with_reag if (reagents and len(d_with_reag) <= len(d_no_reag)) else d_no_reag
    active_q = q_with_reag if (reagents and len(d_with_reag) <= len(d_no_reag)) else q_no_reag
    diagnosis, suggestions = ([], []) if status == "balanced" else _diagnose_unbalanced(active_d, active_q)

    return {
        "ok": status == "balanced",
        "tool_available": True,
        "engine": engine,
        "status": status,
        "confidence_cap": 1.0 if status == "balanced" else 0.30,
        "balanced_without_reagents": balanced_without,
        "balanced_with_reagents": balanced_with,
        "delta_without_reagents": {"atoms": d_no_reag, "charge": q_no_reag},
        "delta_with_reagents": {"atoms": d_with_reag, "charge": q_with_reag},
        "diagnosis": diagnosis,
        "suggested_missing_species": suggestions,
    }


def cmd_smarts(smiles: str) -> dict[str, object]:
    Chem, _, _, err = _load_rdkit()
    if Chem is None:
        return {
            "ok": False,
            "tool_available": False,
            "error": f"RDKit nicht installiert ({err}). Installation z. B. via 'pip install rdkit'.",
        }
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return {"ok": False, "tool_available": True, "error": f"Ungueltiger SMILES: {smiles}"}
    matches: dict[str, int] = {}
    for label, pattern in CANONICAL_SMARTS.items():
        q = Chem.MolFromSmarts(pattern)
        if q is None:
            continue
        hits = mol.GetSubstructMatches(q)
        if hits:
            matches[label] = len(hits)
    return {"ok": True, "tool_available": True, "smiles": smiles, "matches": matches}


def _bond_key(a: int, b: int) -> tuple[int, int]:
    return (a, b) if a <= b else (b, a)


def validate_mechanism_spec(spec: dict[str, object]) -> dict[str, object]:
    """Prüft mehrstufige Reaktionsmechanismen nach MechanismSpec 2.1 (SKILL.md Abschnitt 2.2).

    Erwartetes JSON-Format:
    {
      "steps": [
        {
          "name": "SN2 concerted step",
          "starting_state": {
            "atoms": [{"map": 1, "elem": "O", "charge": -1, "radicals": 0, "implicit_h": 1}, ...],
            "bonds": [[2, 3, 1], ...]
          },
          "arrows": [
            {"kind": "lp_to_atom", "from_atom": 1, "to_atom": 2},
            {"kind": "bond_to_atom", "from_bond": [2, 3], "to_atom": 3}
          ],
          "expected_state": {
            "atoms": [...],
            "bonds": [...]
          }
        }
      ]
    }
    """
    errors: list[str] = []
    step_reports: list[dict[str, object]] = []
    steps = spec.get("steps")
    if not isinstance(steps, list) or not steps:
        return {"ok": False, "errors": ["MechanismSpec muss eine nicht-leere Liste 'steps' enthalten."]}

    prev_expected_norm: dict[str, object] | None = None

    for idx, step in enumerate(steps, 1):
        if not isinstance(step, dict):
            errors.append(f"Schritt {idx}: Ungueltiges Schritt-Objekt.")
            continue
        sname = str(step.get("name", f"step-{idx}"))
        st = step.get("starting_state")
        ex = step.get("expected_state")
        arrows = step.get("arrows", [])
        if not isinstance(st, dict) or not isinstance(ex, dict) or not isinstance(arrows, list):
            errors.append(f"Schritt {idx} ({sname}): 'starting_state', 'expected_state' oder 'arrows' fehlt/ungueltig.")
            continue

        def parse_state(raw_state: dict[str, object], label: str) -> tuple[dict[int, dict[str, int | str]], dict[tuple[int, int], int]]:
            atoms_map: dict[int, dict[str, int | str]] = {}
            for a in raw_state.get("atoms", []):  # type: ignore[union-attr]
                mid = int(a["map"])
                if mid <= 0:
                    errors.append(f"Schritt {idx} ({label}): Atom-Map-Nummer muss > 0 sein (gefunden: {mid}).")
                if mid in atoms_map:
                    errors.append(f"Schritt {idx} ({label}): Doppelte Atom-Map-Nummer {mid}.")
                elem = str(a["elem"])
                chg = int(a.get("charge", 0))
                rad = int(a.get("radicals", 0))
                imp_h = int(a.get("implicit_h", 0))
                if elem == "H" and chg == 1 and imp_h == 0:
                    # Pruefe später ob H+ eine Bindung hat; nacktes H+ im Vakuum ist verboten (SKILL.md 2.2.3)
                    pass
                atoms_map[mid] = {"elem": elem, "charge": chg, "radicals": rad, "implicit_h": imp_h}
            bonds_map: dict[tuple[int, int], int] = {}
            for b in raw_state.get("bonds", []):  # type: ignore[union-attr]
                u, v, order = int(b[0]), int(b[1]), int(b[2])
                if u == v or order <= 0:
                    errors.append(f"Schritt {idx} ({label}): Ungueltige Bindung [{u}, {v}, {order}].")
                    continue
                bonds_map[_bond_key(u, v)] = order
            # Pruefe auf verbotenes nacktes Proton [H+] ohne Bindung (SKILL.md 2.2.3)
            for mid, ad in atoms_map.items():
                if ad["elem"] == "H" and ad["charge"] == 1:
                    bonded = any(mid in bk for bk, bo in bonds_map.items() if bo > 0)
                    if not bonded:
                        errors.append(
                            f"Schritt {idx} ({label}): Verbotenes 'nacktes' Proton [H+:{mid}] im Vakuum (SKILL.md 2.2.3 — realen Protonendonor wie H3O+/HA angeben!)."
                        )
            return atoms_map, bonds_map

        st_atoms, st_bonds = parse_state(st, "starting_state")
        ex_atoms, ex_bonds = parse_state(ex, "expected_state")

        # 1. Zustandskontinuitaet zu Schritt k-1 (SKILL.md 2.2.6)
        cur_start_norm = {"atoms": st_atoms, "bonds": st_bonds}
        if prev_expected_norm is not None and cur_start_norm != prev_expected_norm:
            errors.append(
                f"Schritt {idx} ({sname}): Verletzung der Zustandskontinuitaet — 'starting_state' weicht vom 'expected_state' aus Schritt {idx - 1} ab (SKILL.md 2.2.6)."
            )

        # 2. Atom-Mapping-Erhaltung & Verbot impliziter H-Transfers (SKILL.md 2.2.1 & 2.2.2)
        if set(st_atoms.keys()) != set(ex_atoms.keys()):
            missing = sorted(set(st_atoms.keys()) - set(ex_atoms.keys()))
            added = sorted(set(ex_atoms.keys()) - set(st_atoms.keys()))
            errors.append(
                f"Schritt {idx} ({sname}): Atom-Mapping nicht erhalten (verschwunden={missing}, neu={added}; SKILL.md 2.2.1)."
            )
        for mid in set(st_atoms.keys()) & set(ex_atoms.keys()):
            if st_atoms[mid]["elem"] != ex_atoms[mid]["elem"]:
                errors.append(f"Schritt {idx} ({sname}): Atom {mid} hat Element gewechselt ({st_atoms[mid]['elem']} -> {ex_atoms[mid]['elem']}).")
            if st_atoms[mid]["implicit_h"] != ex_atoms[mid]["implicit_h"]:
                errors.append(
                    f"Schritt {idx} ({sname}): Implizite H-Anzahl an Atom [{st_atoms[mid]['elem']}:{mid}] geaendert "
                    f"({st_atoms[mid]['implicit_h']} -> {ex_atoms[mid]['implicit_h']}). Übertragene Protonen muessen als explizite gemappte [H:k]-Knoten gezeichnet werden (SKILL.md 2.2.2)!"
                )

        # Berechne Ausgangs-Valenzen und Lone Pairs
        def calc_valence(mid: int, atoms_d: dict[int, dict[str, int | str]], bonds_d: dict[tuple[int, int], int]) -> int:
            v = int(atoms_d[mid]["implicit_h"])
            for (u, w), bo in bonds_d.items():
                if u == mid or w == mid:
                    v += bo
            return v

        sim_atoms = {k: dict(v) for k, v in st_atoms.items()}
        sim_bonds = dict(st_bonds)
        homolysis_seen: dict[tuple[int, int], set[int]] = {}

        # 3. Pfeil-Algebra auf starting_state anwenden (SKILL.md 2.2.4 & 2.2.5)
        for a_idx, arr in enumerate(arrows, 1):
            if not isinstance(arr, dict):
                errors.append(f"Schritt {idx}, Pfeil {a_idx}: Ungueltiges Pfeil-Objekt.")
                continue
            kind = str(arr.get("kind", ""))
            if kind in ("lp_to_atom", "lone_pair_to_atom"):
                d = int(arr["from_atom"])
                a = int(arr["to_atom"])
                if d not in st_atoms or a not in st_atoms:
                    errors.append(f"Schritt {idx}, Pfeil {a_idx} (Typ A): Unbekanntes Atom {d} oder {a}.")
                    continue
                # Pruefe ob Donor im starting_state mindestens 1 freies Elektronenpaar besitzt
                v_d = calc_valence(d, st_atoms, st_bonds)
                lp_res = compute_lone_pairs(str(st_atoms[d]["elem"]), int(st_atoms[d]["charge"]), v_d, int(st_atoms[d]["radicals"]))
                if not lp_res.get("valid") or int(lp_res.get("n_lone_pairs", 0)) < 1:
                    errors.append(
                        f"Schritt {idx}, Pfeil {a_idx} (Typ A): Donor [{st_atoms[d]['elem']}:{d}] besitzt kein freies Elektronenpaar im Ausgangszustand."
                    )
                bk = _bond_key(d, a)
                sim_bonds[bk] = sim_bonds.get(bk, 0) + 1
                sim_atoms[d]["charge"] = int(sim_atoms[d]["charge"]) + 1
                sim_atoms[a]["charge"] = int(sim_atoms[a]["charge"]) - 1

            elif kind in ("bond_to_atom", "bond_to_endpoint"):
                fb = arr.get("from_bond", [])
                a = int(arr["to_atom"])
                if not isinstance(fb, list) or len(fb) != 2:
                    errors.append(f"Schritt {idx}, Pfeil {a_idx} (Typ B): 'from_bond' muss [u, v] sein.")
                    continue
                u, v = int(fb[0]), int(fb[1])
                if a not in (u, v):
                    errors.append(
                        f"Schritt {idx}, Pfeil {a_idx} (Typ B): Zielatom {a} ist kein Endpunkt der Bindung [{u}, {v}] (SKILL.md 2.2.5 Typ B)."
                    )
                    continue
                d = u if a == v else v
                bk = _bond_key(u, v)
                if st_bonds.get(bk, 0) < 1:
                    errors.append(f"Schritt {idx}, Pfeil {a_idx} (Typ B): Bindung [{u}, {v}] existiert nicht im Ausgangszustand.")
                    continue
                sim_bonds[bk] = sim_bonds.get(bk, 0) - 1
                if sim_bonds[bk] <= 0:
                    sim_bonds.pop(bk, None)
                sim_atoms[d]["charge"] = int(sim_atoms[d]["charge"]) + 1
                sim_atoms[a]["charge"] = int(sim_atoms[a]["charge"]) - 1

            elif kind in ("bond_to_bond", "bond_to_adjacent_bond"):
                fb = arr.get("from_bond", [])
                tb = arr.get("to_bond", [])
                if not isinstance(fb, list) or len(fb) != 2 or not isinstance(tb, list) or len(tb) != 2:
                    errors.append(f"Schritt {idx}, Pfeil {a_idx} (Typ C): 'from_bond' und 'to_bond' muessen [u, v] sein.")
                    continue
                u1, v1 = int(fb[0]), int(fb[1])
                u2, v2 = int(tb[0]), int(tb[1])
                shared = {u1, v1} & {u2, v2}
                if len(shared) != 1:
                    errors.append(
                        f"Schritt {idx}, Pfeil {a_idx} (Typ C): Bindungen [{u1}, {v1}] und [{u2}, {v2}] muessen exakt ein gemeinsames Brueckenatom teilen (SKILL.md 2.2.5 Typ C)."
                    )
                    continue
                pivot = next(iter(shared))
                a_outer = u1 if v1 == pivot else v1
                c_outer = u2 if v2 == pivot else v2
                bk_from = _bond_key(u1, v1)
                bk_to = _bond_key(u2, v2)
                if st_bonds.get(bk_from, 0) < 1:
                    errors.append(f"Schritt {idx}, Pfeil {a_idx} (Typ C): Ausgangsbindung [{u1}, {v1}] existiert nicht.")
                    continue
                sim_bonds[bk_from] = sim_bonds.get(bk_from, 0) - 1
                if sim_bonds[bk_from] <= 0:
                    sim_bonds.pop(bk_from, None)
                sim_bonds[bk_to] = sim_bonds.get(bk_to, 0) + 1
                sim_atoms[a_outer]["charge"] = int(sim_atoms[a_outer]["charge"]) + 1
                sim_atoms[c_outer]["charge"] = int(sim_atoms[c_outer]["charge"]) - 1

            elif kind in ("homolysis", "single_electron"):
                fb = arr.get("from_bond", [])
                target = int(arr["to_atom"])
                if not isinstance(fb, list) or len(fb) != 2:
                    errors.append(f"Schritt {idx}, Pfeil {a_idx} (Typ D): 'from_bond' muss [u, v] sein.")
                    continue
                u, v = int(fb[0]), int(fb[1])
                if target not in (u, v):
                    errors.append(f"Schritt {idx}, Pfeil {a_idx} (Typ D): Fischhaken-Ziel {target} muss Endatom von [{u}, {v}] sein.")
                    continue
                bk = _bond_key(u, v)
                if st_bonds.get(bk, 0) < 1:
                    errors.append(f"Schritt {idx}, Pfeil {a_idx} (Typ D): Bindung [{u}, {v}] existiert nicht.")
                    continue
                homolysis_seen.setdefault(bk, set()).add(target)
                sim_atoms[target]["radicals"] = int(sim_atoms[target]["radicals"]) + 1
            else:
                errors.append(f"Schritt {idx}, Pfeil {a_idx}: Unbekannter Pfeiltyp '{kind}'.")

        # Pruefe Homolyse-Paare (SKILL.md 2.2.5 Typ D)
        for bk, targets in homolysis_seen.items():
            if len(targets) != 2:
                errors.append(
                    f"Schritt {idx} ({sname}): Einzelner Fischhaken an Bindung {list(bk)} (Ziel={sorted(targets)}) hinterlaesst gebrochene Bindungsordnung 0.5 — Homolyse erfordert zwingend ein Fischhaken-Paar auf beide Endatome (SKILL.md 2.2.5 Typ D)!"
                )
            else:
                sim_bonds[bk] = sim_bonds.get(bk, 0) - 1
                if sim_bonds[bk] <= 0:
                    sim_bonds.pop(bk, None)

        # 4. Valenz-/Oktettpruefung auf dem resultierenden Zustand
        for mid, ad in ex_atoms.items():
            v_ex = calc_valence(mid, ex_atoms, ex_bonds)
            lp_ex = compute_lone_pairs(str(ad["elem"]), int(ad["charge"]), v_ex, int(ad["radicals"]))
            if not lp_ex.get("valid"):
                errors.append(
                    f"Schritt {idx} ({sname}): Oktett-/Valenzverletzung im Zielzustand an [{ad['elem']}:{mid}]: {lp_ex.get('error')}"
                )

        # 5. Abgleich zwischen simuliertem Pfeil-Ergebnis und angegebenem expected_state
        if sim_atoms != ex_atoms:
            errors.append(
                f"Schritt {idx} ({sname}): Formalladungs-/Radikal-Algebra der Elektronenpfeile stimmt nicht mit 'expected_state.atoms' ueberein (berechnet={sim_atoms}, angegeben={ex_atoms})."
            )
        if sim_bonds != ex_bonds:
            errors.append(
                f"Schritt {idx} ({sname}): Bindungsordnungen nach Pfeilanwendung stimmen nicht mit 'expected_state.bonds' ueberein (berechnet={sim_bonds}, angegeben={ex_bonds})."
            )

        prev_expected_norm = {"atoms": ex_atoms, "bonds": ex_bonds}
        step_reports.append({"step": idx, "name": sname, "arrows_count": len(arrows)})

    return {
        "ok": len(errors) == 0,
        "steps_validated": len(step_reports),
        "steps": step_reports,
        "errors": errors,
    }


def compute_stoichiometry(
    substrate_mmol: float,
    substrate_mw: float = 0.0,
    molarity: float = 0.2,
    reagent_specs: list[str] | None = None,
    product_mw: float = 0.0,
) -> dict[str, object]:
    """Berechnet Labor-Stoechiometrie, Einwaagen/Volumina, Loesungsmittelmenge und Fieser-Workup (SKILL.md 4.1–4.2).

    Format fuer reagent_specs: 'Name:eq:mw[:density_or_M]'
      - Wenn 4. Feld auf 'M' endet (z. B. 'n-BuLi:1.1:64.06:2.5M'), wird das Volumen einer Stammloesung berechnet.
      - Wenn 4. Feld eine Zahl ist (z. B. 'Et3N:1.5:101.19:0.726'), wird das Fluessigkeitsvolumen ueber die Dichte (g/mL) berechnet.
    """
    if substrate_mmol <= 0 or molarity <= 0:
        return {"ok": False, "error": "Stoffmenge (mmol) und Molaritaet (M) muessen > 0 sein."}

    solvent_ml = round(substrate_mmol / molarity, 2)
    rows: list[dict[str, object]] = []
    sub_mass_g = round((substrate_mmol * substrate_mw) / 1000.0, 4) if substrate_mw > 0 else None
    rows.append(
        {
            "component": "Substrat (Limitierendes Edukt)",
            "eq": 1.0,
            "mmol": round(substrate_mmol, 3),
            "mw": substrate_mw if substrate_mw > 0 else None,
            "mass_g": sub_mass_g,
            "mass_mg": round(sub_mass_g * 1000.0, 1) if sub_mass_g is not None else None,
            "volume_ml": None,
        }
    )

    fieser_workup: dict[str, object] | None = None

    for spec in reagent_specs or []:
        parts = [p.strip() for p in spec.split(":")]
        if len(parts) < 3:
            return {"ok": False, "error": f"Ungueltige Reagenz-Spezifikation '{spec}' (erwartet 'Name:eq:mw[:rho_oder_M]')."}
        name = parts[0]
        eq = float(parts[1])
        mw = float(parts[2])
        mmol = substrate_mmol * eq
        mass_g = (mmol * mw) / 1000.0
        vol_ml: float | None = None
        note = "Feststoff-Einwaage"
        if len(parts) >= 4 and parts[3]:
            p3 = parts[3]
            if p3.upper().endswith("M"):
                c_stock = float(p3[:-1])
                vol_ml = round(mmol / c_stock, 3)
                note = f"Stammloesung ({c_stock} M)"
            else:
                rho = float(p3)
                vol_ml = round(mass_g / rho, 3)
                note = f"Reine Fluessigkeit (rho={rho} g/mL)"

        rows.append(
            {
                "component": name,
                "eq": round(eq, 3),
                "mmol": round(mmol, 3),
                "mw": mw,
                "mass_g": round(mass_g, 4),
                "mass_mg": round(mass_g * 1000.0, 1),
                "volume_ml": vol_ml,
                "note": note,
            }
        )

        if any(tok in name.lower() for tok in ("lialh4", "lah", "lithiumaluminiumhydrid")):
            x = round(mass_g, 2)
            fieser_workup = {
                "reagent_mass_g": round(mass_g, 3),
                "rule": "Fieser 1:1:3 Workup bei 0 °C unter starkem Ruehren (H2-Entwicklung!)",
                "step_1_water_ml": round(mass_g * 1.0, 2),
                "step_2_naoh_15pct_ml": round(mass_g * 1.0, 2),
                "step_3_water_ml": round(mass_g * 3.0, 2),
                "summary": f"Pro {x} g LiAlH4 bei 0 °C langsam nacheinander: (1) {round(mass_g, 2)} mL H2O, (2) {round(mass_g, 2)} mL 15 % NaOH, (3) {round(mass_g * 3.0, 2)} mL H2O zugeben, 15-30 min mit MgSO4 ruehren und direkt ueber Celite abfiltrieren.",
            }

    theo_yield_g = round((substrate_mmol * product_mw) / 1000.0, 4) if product_mw > 0 else None

    md_lines = [
        "| Komponente | Äq. | n [mmol] | M [g/mol] | Einwaage [g / mg] | Volumen [mL] | Hinweis |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in rows:
        m_str = f"{r['mass_g']} g ({r['mass_mg']} mg)" if r["mass_g"] is not None else "—"
        v_str = f"{r['volume_ml']} mL" if r["volume_ml"] is not None else "—"
        mw_str = str(r["mw"]) if r["mw"] is not None else "—"
        md_lines.append(
            f"| **{r['component']}** | {r['eq']} | {r['mmol']} | {mw_str} | {m_str} | {v_str} | {r.get('note', 'Limitierendes Edukt')} |"
        )
    md_lines.append(f"| **Lösungsmittel** | — | — | — | — | **{solvent_ml} mL** | Ziel-Molarität {molarity} M |")

    return {
        "ok": True,
        "substrate_mmol": round(substrate_mmol, 3),
        "target_molarity_M": molarity,
        "recommended_solvent_volume_ml": solvent_ml,
        "theoretical_yield_g": theo_yield_g,
        "table": rows,
        "fieser_workup": fieser_workup,
        "markdown_table": "\n".join(md_lines),
    }


def _parse_formula_counts(formula: str) -> Counter[str]:
    counts: Counter[str] = Counter()
    for elem, num_s in re.findall(r"([A-Z][a-z]?)(\d*)", formula.strip()):
        counts[elem] += int(num_s) if num_s else 1
    return counts


INCOMPATIBILITY_RULES: list[tuple[set[str], set[str], str, str]] = [
    (
        {"nan3", "azid", "sodium azide", "natriumazid"},
        {"dcm", "ch2cl2", "dichlormethan", "chcl3", "chloroform"},
        "CRITICAL",
        "VERBOTEN (SKILL.md 3.3.3): NaN3 + DCM/CHCl3 bildet hochexplosives Diazidomethan CH2(N3)2! Auf DMF, DMSO oder MeCN wechseln.",
    ),
    (
        {"nan3", "azid", "tms-n3", "tmsn3"},
        {"hcl", "h2so4", "tfa", "acoh", "saeure", "acid"},
        "CRITICAL",
        "KRITISCH (SKILL.md 3.3.3): Azide + Saeure setzen hochgiftiges und schlagexplosives Stickstoffwasserstoffsaeure-Gas (HN3, bp 37 °C) frei!",
    ),
    (
        {"nacn", "kcn", "tmscn", "zn(cn)2", "cyanid", "cyanide"},
        {"hcl", "h2so4", "tfa", "acoh", "nh4cl", "saeure", "acid"},
        "CRITICAL",
        "LEBENSGEFAHR (SKILL.md 3.4): Cyanide + Saeure (pH < 8) setzen sofort hochgiftiges Blausaeure-Gas (HCN, bp 26 °C) frei! Strikt alkalisch (pH > 11 mit NaOH) aufarbeiten!",
    ),
    (
        {"nah", "kh", "natriumhydrid"},
        {"dmf", "dimethylformamid", "dmso", "dma"},
        "HIGH",
        "THERMAL RUNAWAY-GEFAHR (SKILL.md 3.1 / Modul 01b 4.2): NaH in DMF/DMSO neigt ab >40-50 °C zu autokatalytischer Zersetzung und H2-Explosion! Auf THF wechseln oder strikt <20 °C halten.",
    ),
    (
        {"dmso", "dimethylsulfoxid"},
        {"socl2", "(cocl)2", "oxalylchlorid", "pocl3", "tfaa", "accl", "px3"},
        "CRITICAL",
        "EXPLOSIONSGEFAHR (SKILL.md 3.4): DMSO reagiert mit elektrophilen Aktivatoren (SOCl2, (COCl)2, POCl3, TFAA) bei Raumtemperatur explosionsartig! Nur stark verduennt in DCM bei -78 °C (Swern)!",
    ),
    (
        {"aceton", "acetone"},
        {"h2o2", "wasserstoffperoxid", "peroxid", "mcpba"},
        "CRITICAL",
        "DETONATIONSGEFAHR (SKILL.md 3.4): Aceton/Ketone + H2O2 bilden hochexplosive cyclische Acetonperoxide (TATP)! Niemals mischen!",
    ),
    (
        {"na", "k", "li", "n-buli", "t-buli", "s-buli", "alkalimetall"},
        {"dcm", "ch2cl2", "chcl3", "ccl4", "chloroform", "dichlormethan"},
        "CRITICAL",
        "DETONATIONSGEFAHR (SKILL.md 3.4): Chlorierte Loesungsmittel (DCM, CHCl3) reagieren mit Alkalimetallen (Na, K) oder Organolithium schlagartig explosiv!",
    ),
    (
        {"hno3", "salpetersaeure"},
        {"aceton", "etoh", "ethanol", "meoh", "dcm", "isopropanol"},
        "CRITICAL",
        "EXPLOSIONS- & NOx-GEFAHR (SKILL.md 3.4): Salpetersaeure + organische Loesungsmittel (Aceton, Alkohole) fuehrt zu verzögerter autokatalytischer Explosion und NOx-Gasausbruch!",
    ),
    (
        {"hf", "hf-pyridin", "et3n-3hf", "nh4f"},
        {"glas", "glass", "rundkolben"},
        "HIGH",
        "GEFAHR (SKILL.md 3.4): Flusssaeure-Reagenzien (HF·Py, Et3N·3HF) greifen Glas unter SiF4-Bildung an und verursachen lebensbedrohliche Nekrosen/Hypokalzaemie! Nur PTFE/PP-Gefaesse + Calciumgluconat-Gel!",
    ),
]


def evaluate_safety(
    formula: str = "",
    mix_items: list[str] | None = None,
    delta_h_kj_mol: float = 0.0,
    scale_mmol: float = 0.0,
    solvent_mass_g: float = 0.0,
    cp_j_g_k: float = 1.8,
) -> dict[str, object]:
    """Prüft Smith-Azid-C/N-Regel, RDBE, Stickstoffregel, Adiabatik (Delta T_ad) und Stoff-Inkompatibilitaeten."""
    warnings: list[str] = []
    critical: list[str] = []
    result: dict[str, object] = {"ok": True}

    if formula:
        cnt = _parse_formula_counts(formula)
        n_c = cnt.get("C", 0) + cnt.get("Si", 0)
        n_h = cnt.get("H", 0)
        n_n = cnt.get("N", 0)
        n_o = cnt.get("O", 0)
        n_p = cnt.get("P", 0)
        n_hal = sum(cnt.get(x, 0) for x in ("F", "Cl", "Br", "I"))

        rdbe = n_c - ((n_h + n_hal) / 2.0) + ((n_n + n_p) / 2.0) + 1.0
        result["formula_counts"] = dict(cnt)
        result["rdbe"] = round(rdbe, 2)
        result["nitrogen_rule_nominal_mass_parity"] = "odd (ungerade Masse M)" if (n_n % 2 == 1) else "even (gerade Masse M)"

        if n_n >= 3:
            cn_ratio = round((n_c + n_o) / float(n_n), 2)
            result["smith_azide_co_to_n_ratio"] = cn_ratio
            if cn_ratio < 1.0:
                critical.append(
                    f"AKUTE DETONATIONSGEFAHR (Smith-Azid-Regel, SKILL.md 3.3.3): (N_C + N_O)/N_N = {cn_ratio} < 1.0! Niedermolekulares Azid/Polystickstoff-System niemals isolieren!"
                )
            elif cn_ratio < 3.0:
                warnings.append(
                    f"EXPLOSIONSWARNUNG (Smith-Azid-Regel, SKILL.md 3.3.3): (N_C + N_O)/N_N = {cn_ratio} < 3.0! Nur in verdünnter Lösung handhaben, nicht destillieren oder trocken kratzen!"
                )
            else:
                result["smith_azide_status"] = f"Ratio (N_C + N_O)/N_N = {cn_ratio} >= 3.0 (handhabbar unter Standard-Vorsicht)."

    if mix_items:
        norm_tokens = {m.strip().lower() for m in mix_items if m.strip()}
        for set_a, set_b, sev, msg in INCOMPATIBILITY_RULES:
            hit_a = any(any(a in tok for a in set_a) for tok in norm_tokens)
            hit_b = any(any(b in tok for b in set_b) for tok in norm_tokens)
            if hit_a and hit_b:
                if sev == "CRITICAL":
                    critical.append(msg)
                else:
                    warnings.append(msg)

    if delta_h_kj_mol != 0.0 and scale_mmol > 0 and solvent_mass_g > 0 and cp_j_g_k > 0:
        q_joule = abs(delta_h_kj_mol) * scale_mmol  # kJ/mol * mmol = J
        delta_t_ad = round(q_joule / (solvent_mass_g * cp_j_g_k), 1)
        result["heat_released_J"] = round(q_joule, 1)
        result["adiabatic_temp_rise_K"] = delta_t_ad
        if delta_t_ad >= 50.0:
            critical.append(
                f"HOHE EXOTHERMIE (Delta T_ad = +{delta_t_ad} K >= 50 K, SKILL.md 3.1): Akute Thermal-Runaway-Gefahr bei All-in-Batch! Zwingend Semi-Batch-Dosierung + Vorkühlung + Innenthermometer!"
            )
        elif delta_t_ad >= 20.0:
            warnings.append(
                f"MODERATE EXOTHERMIE (Delta T_ad = +{delta_t_ad} K): Kontrolliertes Zutropfen und Kühlbad empfohlen."
            )

    result["critical_hazards"] = critical
    result["warnings"] = warnings
    result["safety_mandatory_note"] = "SDB vorab prüfen, ausschliesslich im Abzug (Fume Hood) mit vollständiger PSA (Schutzbrille, Laborkittel, Handschuhe) arbeiten."
    result["ok"] = len(critical) == 0
    return result


def run_self_test() -> int:
    # 1. Lone-pair checks inkl. Periode-3–5 Valenz-/Ladungs-Obergrenzen (F1)
    assert compute_lone_pairs("N", 0, 3)["n_lone_pairs"] == 1
    assert compute_lone_pairs("N", 1, 4)["n_lone_pairs"] == 0
    assert compute_lone_pairs("O", -1, 1)["n_lone_pairs"] == 3
    assert compute_lone_pairs("H", -1, 0)["valid"] is True
    assert compute_lone_pairs("H", -2, 1)["valid"] is False
    assert compute_lone_pairs("C", 0, -2)["valid"] is False
    assert compute_lone_pairs("C", 0, 4, -2)["valid"] is False
    assert compute_lone_pairs("C", 0, 5)["valid"] is False
    assert compute_lone_pairs("N", 0, 5)["valid"] is False
    assert compute_lone_pairs("Cl", -10, 1)["valid"] is False  # F1 Regression
    assert compute_lone_pairs("S", -4, 6)["valid"] is False  # F1 Regression
    assert compute_lone_pairs("S", 0, 6)["valid"] is True  # Sulfon S(VI) erlaubt

    # 2. Kanonische SMARTS Regression (F2)
    assert CANONICAL_SMARTS["Boronsaeure"] == "[BX3]([OX2H1])[OX2H1]"
    assert "$(N-[#6])" in CANONICAL_SMARTS["Primaeres Amin"]
    assert "!$(C=[O,N,S])" in CANONICAL_SMARTS["Carbonsaeureester"]
    assert "Carbonsaeureanhydrid" in CANONICAL_SMARTS

    # 3. MechanismSpec 2.1 Selbsttest (SN2 + verbotenes nacktes H+ + unvollständige Homolyse)
    sn2_spec = {
        "steps": [
            {
                "name": "SN2: HO- + CH3Cl -> CH3OH + Cl-",
                "starting_state": {
                    "atoms": [
                        {"map": 1, "elem": "O", "charge": -1, "implicit_h": 1},
                        {"map": 2, "elem": "C", "charge": 0, "implicit_h": 3},
                        {"map": 3, "elem": "Cl", "charge": 0, "implicit_h": 0},
                    ],
                    "bonds": [[2, 3, 1]],
                },
                "arrows": [
                    {"kind": "lp_to_atom", "from_atom": 1, "to_atom": 2},
                    {"kind": "bond_to_atom", "from_bond": [2, 3], "to_atom": 3},
                ],
                "expected_state": {
                    "atoms": [
                        {"map": 1, "elem": "O", "charge": 0, "implicit_h": 1},
                        {"map": 2, "elem": "C", "charge": 0, "implicit_h": 3},
                        {"map": 3, "elem": "Cl", "charge": -1, "implicit_h": 0},
                    ],
                    "bonds": [[1, 2, 1]],
                },
            }
        ]
    }
    assert validate_mechanism_spec(sn2_spec)["ok"] is True

    bad_h_spec = {
        "steps": [
            {
                "name": "Naked H+ test",
                "starting_state": {
                    "atoms": [{"map": 1, "elem": "H", "charge": 1, "implicit_h": 0}],
                    "bonds": [],
                },
                "arrows": [],
                "expected_state": {
                    "atoms": [{"map": 1, "elem": "H", "charge": 1, "implicit_h": 0}],
                    "bonds": [],
                },
            }
        ]
    }
    assert validate_mechanism_spec(bad_h_spec)["ok"] is False

    # 4. Stoechiometrie- & Fieser-Workup-Selbsttest
    st_res = compute_stoichiometry(
        substrate_mmol=20.0,
        substrate_mw=150.0,
        molarity=0.2,
        reagent_specs=["LiAlH4:2.635:37.95"],
    )
    assert st_res["ok"] is True
    assert st_res["recommended_solvent_volume_ml"] == 100.0
    assert st_res["fieser_workup"] is not None
    assert abs(float(st_res["fieser_workup"]["step_1_water_ml"]) - 2.0) < 0.05

    # 5. Safety-Checker Selbsttest (Smith-Azid-Regel & NaN3+DCM)
    saf_bad_azide = evaluate_safety(formula="CH3N3", mix_items=["NaN3", "DCM"])
    assert saf_bad_azide["ok"] is False
    assert len(saf_bad_azide["critical_hazards"]) >= 2
    saf_good_azide = evaluate_safety(formula="C12H15N3O2")
    assert saf_good_azide["ok"] is True
    assert saf_good_azide["rdbe"] == 7.0

    # 5b. Bilanz-Selbsttest (laeuft sowohl mit RDKit als auch im Pure-Python-Modus!)
    unbal = cmd_balance("CC(=O)C>>CC(O)C")
    assert unbal["status"] == "unbalanced"
    assert unbal["confidence_cap"] == 0.30
    assert any("Delta H = +2" in d for d in unbal["diagnosis"])
    assert cmd_balance("CC(=O)C.[H][H]>>CC(O)C")["status"] == "balanced"
    assert cmd_balance("[OH-].CCCl>>CCO.[Cl-]")["status"] == "balanced"

    # 6. RDKit-Tests (falls installiert)
    Chem, _, _, _ = _load_rdkit()
    if Chem is not None:
        assert cmd_sanitize("CCO")["ok"] is True
        assert cmd_sanitize("C(C)(C)(C)(C)C")["ok"] is False
        assert "Aldehyd" in cmd_smarts("CC=O")["matches"]
        assert "Boronsaeure" in cmd_smarts("OB(O)c1ccccc1")["matches"]
        assert "Boronsaeure" not in cmd_smarts("COB(OC)c1ccccc1")["matches"]
        assert "Carbonsaeureanhydrid" in cmd_smarts("CC(=O)OC(=O)C")["matches"]
        assert "Carbonsaeureester" not in cmd_smarts("CC(=O)OC(=O)C")["matches"]

    print(
        "OK: chem_check.py (v3.0-DE) Selbsttest bestanden (7 Module: lone-pairs, sanitize, balance, smarts, mechanism, stoich, safety; RDKit="
        + ("aktiv" if Chem else "nicht installiert")
        + ")."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Cheminformatik-, Mechanismus-, Stoechiometrie- & Sicherheits-Validierung (SKILL.md v3.0-DE)"
    )
    parser.add_argument("--self-test", action="store_true", help="Fuehrt interne Selbsttests aller 7 Module aus")
    sub = parser.add_subparsers(dest="cmd")

    p_lp = sub.add_parser("lone-pairs", help="Berechnet freie Elektronenpaare N_LP & prueft Valenz/Oktett")
    p_lp.add_argument("--elem", required=True)
    p_lp.add_argument("--charge", type=int, default=0)
    p_lp.add_argument("--valence", type=int, required=True)
    p_lp.add_argument("--radicals", type=int, default=0)

    p_san = sub.add_parser("sanitize", help="Prueft SMILES via RDKit SanitizeMol")
    p_san.add_argument("smiles")

    p_bal = sub.add_parser("balance", help="Prueft Massen-, H- und Ladungsbilanz inkl. Fehlerdiagnose")
    p_bal.add_argument("rxn_smiles")

    p_sm = sub.add_parser("smarts", help="Erkennt funktionelle Gruppen mittels kanonischer SMARTS")
    p_sm.add_argument("smiles")

    p_mech = sub.add_parser("mechanism", help="Prueft Elementarschritte nach MechanismSpec 2.1 (JSON-String oder Datei)")
    p_mech.add_argument("spec", help="JSON-String oder Pfad zu einer .json-Datei")

    p_st = sub.add_parser("stoich", help="Berechnet Ansatz-Stoechiometrie, Loesungsmittelvolumen & Fieser-Workup")
    p_st.add_argument("--substrate-mmol", type=float, required=True)
    p_st.add_argument("--substrate-mw", type=float, default=0.0)
    p_st.add_argument("--molarity", type=float, default=0.2)
    p_st.add_argument("--product-mw", type=float, default=0.0)
    p_st.add_argument(
        "--reagent",
        action="append",
        default=[],
        help="Reagenz im Format 'Name:eq:mw[:rho_oder_M]' (mehrfach verwendbar)",
    )

    p_saf = sub.add_parser("safety", help="Prueft Smith-Azid-C/N-Regel, RDBE, Adiabatik & Stoff-Inkompatibilitaeten")
    p_saf.add_argument("--formula", default="", help="Summenformel, z. B. C4H9N3O")
    p_saf.add_argument("--mix", default="", help="Kommagetrennte Stoffliste, z. B. 'NaN3,DCM'")
    p_saf.add_argument("--delta-h-kj-mol", type=float, default=0.0)
    p_saf.add_argument("--scale-mmol", type=float, default=0.0)
    p_saf.add_argument("--solvent-mass-g", type=float, default=0.0)

    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    if args.cmd == "lone-pairs":
        res = compute_lone_pairs(args.elem, args.charge, args.valence, args.radicals)
    elif args.cmd == "sanitize":
        res = cmd_sanitize(args.smiles)
    elif args.cmd == "balance":
        res = cmd_balance(args.rxn_smiles)
    elif args.cmd == "smarts":
        res = cmd_smarts(args.smiles)
    elif args.cmd == "mechanism":
        p = pathlib.Path(args.spec)
        raw_json = p.read_text(encoding="utf-8") if p.is_file() else args.spec
        res = validate_mechanism_spec(json.loads(raw_json))
    elif args.cmd == "stoich":
        res = compute_stoichiometry(
            substrate_mmol=args.substrate_mmol,
            substrate_mw=args.substrate_mw,
            molarity=args.molarity,
            reagent_specs=args.reagent,
            product_mw=args.product_mw,
        )
    elif args.cmd == "safety":
        mix_list = [x.strip() for x in args.mix.split(",") if x.strip()] if args.mix else []
        res = evaluate_safety(
            formula=args.formula,
            mix_items=mix_list,
            delta_h_kj_mol=args.delta_h_kj_mol,
            scale_mmol=args.scale_mmol,
            solvent_mass_g=args.solvent_mass_g,
        )
    else:
        parser.print_help()
        return 0

    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok", res.get("valid", False)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
