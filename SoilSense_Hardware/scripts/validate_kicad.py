#!/usr/bin/env python3
"""
SoilSense Hardware — KiCad S-Expression Structural & Electrical Pre-ERC Validator
Honest Disclaimer: This is a static pre-ERC verifier for environments without kicad-cli.
It checks:
  1. Balanced S-expression syntax on all .kicad_sch files.
  2. Every non-power, non-NC symbol pin touches at least one wire or no_connect endpoint.
  3. Every root sheet hierarchical pin matches a hierarchical_label in its sub-sheet.
  4. Every BOM component has a non-empty Footprint assigned.
  5. No duplicate Reference designators across sheets.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def parse_sexpr(text: str):
    tokens = re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+', text)
    stack = [[]]
    for tok in tokens:
        if tok == "(":
            lst = []
            stack[-1].append(lst)
            stack.append(lst)
        elif tok == ")":
            if len(stack) == 1:
                raise ValueError("Unmatched closing parenthesis")
            stack.pop()
        else:
            if tok.startswith('"') and tok.endswith('"'):
                stack[-1].append(tok[1:-1].replace('\\"', '"'))
            else:
                stack[-1].append(tok)
    if len(stack) != 1:
        raise ValueError("Unclosed parenthesis in S-expression")
    return stack[0][0]


def find_children(node, tag):
    return [c for c in node[1:] if isinstance(c, list) and c and c[0] == tag]


def get_prop(node, prop_name):
    for p in find_children(node, "property"):
        if len(p) >= 3 and p[1] == prop_name:
            return p[2]
    return ""


def validate_all():
    errors = []
    warnings = []
    all_refs = {}

    sch_files = sorted(ROOT.glob("*.kicad_sch"))
    parsed = {}
    for sf in sch_files:
        try:
            parsed[sf.name] = parse_sexpr(sf.read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"[SYNTAX] {sf.name}: {e}")
            return errors, warnings

    # Check each sheet
    subsheet_hlabels = {}
    for name, tree in parsed.items():
        # Extract lib symbol pin offsets
        lib_pins = {}
        lib_block = find_children(tree, "lib_symbols")
        if lib_block:
            for sym in find_children(lib_block[0], "symbol"):
                lib_id = sym[1]
                pins = {}
                for sub in find_children(sym, "symbol"):
                    for pin in find_children(sub, "pin"):
                        at = find_children(pin, "at")[0]
                        px, py = float(at[1]), float(at[2])
                        num = find_children(pin, "number")[0][1]
                        pins[num] = (px, py)
                lib_pins[lib_id] = pins

        # Collect wire segments & no_connects
        wire_segs = []
        for w in find_children(tree, "wire"):
            pts = find_children(w, "pts")[0]
            xys = find_children(pts, "xy")
            p1 = (round(float(xys[0][1]), 2), round(float(xys[0][2]), 2))
            p2 = (round(float(xys[1][1]), 2), round(float(xys[1][2]), 2))
            wire_segs.append((p1, p2))

        nc_pts = set()
        for nc in find_children(tree, "no_connect"):
            at = find_children(nc, "at")[0]
            nc_pts.add((round(float(at[1]), 2), round(float(at[2]), 2)))

        def point_on_any_wire(pt):
            px, py = pt
            for (x1, y1), (x2, y2) in wire_segs:
                if abs(x1 - x2) < 0.05 and abs(px - x1) < 0.05 and min(y1, y2) - 0.05 <= py <= max(y1, y2) + 0.05:
                    return True
                if abs(y1 - y2) < 0.05 and abs(py - y1) < 0.05 and min(x1, x2) - 0.05 <= px <= max(x1, x2) + 0.05:
                    return True
            return False

        # Collect hierarchical labels
        hlabels = set()
        for hl in find_children(tree, "hierarchical_label"):
            hlabels.add(hl[1])
        subsheet_hlabels[name] = hlabels

        # Validate placed symbols
        for sym in find_children(tree, "symbol"):
            lib_id = find_children(sym, "lib_id")[0][1]
            at = find_children(sym, "at")[0]
            sx, sy = float(at[1]), float(at[2])
            ref = get_prop(sym, "Reference")
            val = get_prop(sym, "Value")
            fp = get_prop(sym, "Footprint")

            if not ref.startswith("#"):
                if ref in all_refs:
                    errors.append(f"[DUP_REF] {ref} appears in both {all_refs[ref]} and {name}")
                all_refs[ref] = name
                if not fp:
                    errors.append(f"[NO_FOOTPRINT] {name}: {ref} ({val}) has no footprint assigned")

            for pnum, (px, py) in lib_pins.get(lib_id, {}).items():
                wx, wy = round(sx + px, 2), round(sy - py, 2)
                if not point_on_any_wire((wx, wy)) and (wx, wy) not in nc_pts:
                    errors.append(f"[UNCONNECTED_PIN] {name}: {ref} Pin {pnum} at ({wx}, {wy}) is neither wired nor NC")

    # Validate Root Sheet hierarchical pins vs sub-sheet hierarchical labels
    root_tree = parsed.get("SoilSense_Hardware.kicad_sch")
    if root_tree:
        for sh in find_children(root_tree, "sheet"):
            sfile = get_prop(sh, "Sheetfile")
            if sfile not in subsheet_hlabels:
                errors.append(f"[MISSING_SUBSHEET] Root references missing file {sfile}")
                continue
            root_pins = {p[1] for p in find_children(sh, "pin")}
            sub_hl = subsheet_hlabels[sfile]
            for missing in sorted(root_pins - sub_hl):
                errors.append(f"[HPORT_MISMATCH] Root sheet pin '{missing}' not found in {sfile}")
            for extra in sorted(sub_hl - root_pins):
                warnings.append(f"[HPORT_EXTRA] Sub-sheet {sfile} has hierarchical_label '{extra}' not exposed on root")

    return errors, warnings


if __name__ == "__main__":
    errs, warns = validate_all()
    print(f"Pre-ERC Validation Complete: {len(errs)} error(s), {len(warns)} warning(s).")
    for e in errs:
        print("  ERROR:", e)
    for w in warns:
        print("  WARN: ", w)
    sys.exit(1 if errs else 0)
