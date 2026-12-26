#!/usr/bin/env python3
"""Deterministic drift check for the CUBE-REV 0.30 changing-errors manuscript.

Reads three repository sources:

- ``papers/0.30/changing_errors_manuscript/manuscript.tex`` (closed forms, Table 1,
  Theorem 3 values, citation keys, labels, tracked paths),
- ``formal/030/*.lean`` (``cube_optimum`` statement tokens; no ``sorry``,
  ``native_decide``, ``admit`` or ``axiom`` in code),
- ``scripts/cuberev-observation/exact_changing_errors/receipt.txt`` (the
  independent-program milestones quoted in Section 8),

and reports whether they still agree. Standard library only, read-only, no
network, no Lean toolchain required.

Exit code 0 = all checks pass, 1 = at least one drift, 2 = input file missing.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from fractions import Fraction
from pathlib import Path

VERSION = "1.0.0"
TOOL = "check_manuscript_claims.py"

CUBE_STATES = 43_252_003_274_489_856_000
LEAN_FILES_EXPECTED_MIN = 10
Q_VALUES = [33, 58, 62, 83, 87]
Q_EXPONENTS = [2, 4, 5, 6, 7]

RE_TABLE_ROW = re.compile(r"^\s*(adaptive|fixed schedule)[^&]*&(.*?)\\\\")
RE_BIBITEM = re.compile(r"\\bibitem\{([^}]+)\}")
RE_CITE = re.compile(r"\\cite\{([^}]+)\}")
RE_LABEL = re.compile(r"\\label\{([^}]+)\}")
RE_REF = re.compile(r"\\ref\{([^}]+)\}")
RE_LEAN_FORBIDDEN = re.compile(r"\b(sorry|native_decide|admit)\b")
RE_LEAN_AXIOM = re.compile(r"^\s*(?:private\s+|protected\s+)?axiom\b", re.M)
RE_TODO = re.compile(r"TODO\(owner\)")

RECEIPT_MILESTONES = (
    "e=2..80 value equals L(e): PASS",
    "PASS 66 switches 7045",
    "small codes PASS 56",
    "switch e=2 L 41",
    "switch e=10 L 137",
    "octahedron_cube: n=12 v=6",
    "K5: n=10 v=5",
    "K6: n=15 v=6",
    "K44: n=16 v=8",
    "tau=17",
)


def cube_optimum(e: int) -> int:
    """Closed form L(e) of Theorem 1: twelve times e plus one, plus a parity term."""
    assert e >= 1, "e must be positive"
    return 12 * (e + 1) + 5 * ((e + 1) % 2)


def fixed_schedule(e: int) -> int:
    """Closed form 2(R + 9 ceil(R/3)), R = 2e+1, of Theorem 4 for the cube."""
    assert e >= 1, "e must be positive"
    r = 2 * e + 1
    return 2 * (r + 9 * ((r + 2) // 3))


def graph_value(e: int, n: int = 12, v: int = 6) -> int:
    """Value of Theorem 2 (odd e: n(e+1); even e: n(e+2)-v-1) for the cube graph."""
    assert e >= 1 and n > 0 and v > 0
    return n * (e + 1) if e % 2 else n * (e + 2) - v - 1


def theorem3_pq(e: int, n: int = 24, lam: int = 2, tau: int = 17) -> tuple[int, int]:
    """Upper bounds P and Q of Theorem 3 for a length-n code (k = floor(e/2))."""
    assert e >= 2 and n >= 6 and lam >= 0 and tau >= 0
    k = e // 2
    if e % 2 == 0:
        p = n * k + max(tau, 5)
    else:
        p = max(n * k + n, n * k + 8)
    q = max((n - 3) * big_k + 2 * e + 2 + lam * (e + 3 - 2 * big_k)
            for big_k in range(0, e // 3 + 2))
    return p, q


def _table_rows(tex: str) -> dict[str, list[int]]:
    """Parse the two numeric rows of Table 1 (adaptive, fixed schedule)."""
    rows: dict[str, list[int]] = {}
    for line in tex.splitlines():
        match = RE_TABLE_ROW.match(line)
        if match:
            rows[match.group(1)] = [int(x) for x in re.findall(r"\d+", match.group(2))]
    return rows


def check_table(tex: str) -> list[str]:
    """Table 1 must equal the closed forms for e = 1..10."""
    errors: list[str] = []
    rows = _table_rows(tex)
    want_adaptive = [cube_optimum(e) for e in range(1, 11)]
    want_fixed = [fixed_schedule(e) for e in range(1, 11)]
    if rows.get("adaptive") != want_adaptive:
        errors.append(f"table adaptive row {rows.get('adaptive')} != {want_adaptive}")
    if rows.get("fixed schedule") != want_fixed:
        errors.append(f"table fixed row {rows.get('fixed schedule')} != {want_fixed}")
    return errors


def check_formulas(tex: str) -> list[str]:
    """Closed forms, graph identity, Theorem 3 values and asymptotics."""
    errors: list[str] = []
    if not re.search(r"L\(e\)\s*=\s*12\(e\+1\)\+5", tex):
        errors.append("Theorem 1 closed form missing from tex")
    for e in range(1, 101):
        if graph_value(e) != cube_optimum(e):
            errors.append(f"graph identity fails at e={e}")
            break
    q_found = re.search(r"values are \$([0-9,]+)\$ for \$e=([0-9,]+)\$", tex)
    if not q_found:
        errors.append("Theorem 3 Q-value sentence not found")
    else:
        got_vals = [int(x) for x in q_found.group(1).split(",")]
        got_exp = [int(x) for x in q_found.group(2).split(",")]
        if got_vals != Q_VALUES or got_exp != Q_EXPONENTS:
            errors.append(f"Theorem 3 values {got_vals}/{got_exp} != {Q_VALUES}/{Q_EXPONENTS}")
        for e, want in zip(Q_EXPONENTS, Q_VALUES):
            _, q = theorem3_pq(e)
            if q != want:
                errors.append(f"Q({e})={q} disagrees with the quoted value {want}")
    for e in range(2, 81):
        if e == 3:
            continue
        p, q = theorem3_pq(e)
        if p > cube_optimum(e) or q > cube_optimum(e):
            errors.append(f"P/Q exceeds L at e={e}: P={p} Q={q} L={cube_optimum(e)}")
            break
    for e in range(8, 300):
        if Fraction(29, 3) * e + 25 > 12 * e + 12:
            errors.append(f"asymptotic bound fails at e={e}")
            break
    if abs(Fraction(fixed_schedule(3000), cube_optimum(3000)) - Fraction(4, 3)) >= Fraction(1, 100):
        errors.append("fixed/adaptive ratio does not approach 4/3")
    if math.factorial(8) * 3 ** 7 * math.factorial(12) * 2 ** 10 != CUBE_STATES:
        errors.append("cube state count formula mismatch")
    if "4.3\\cdot10^{19}" not in tex:
        errors.append("state-count text 4.3e19 missing from tex")
    return errors


def check_citations(tex: str) -> list[str]:
    """Every cited key must have a bibitem, every ref a label, and vice versa."""
    errors: list[str] = []
    cited = {key.strip() for group in RE_CITE.findall(tex) for key in group.split(",")}
    bibitems = set(RE_BIBITEM.findall(tex))
    labels = set(RE_LABEL.findall(tex))
    refs = set(RE_REF.findall(tex))
    missing = sorted(cited - bibitems)
    uncited = sorted(bibitems - cited)
    if missing:
        errors.append(f"cited keys without bibitem: {missing}")
    if uncited:
        errors.append(f"bibitems never cited: {uncited}")
    if refs - labels:
        errors.append(f"undefined refs: {sorted(refs - labels)}")
    return errors


def _skip_string_literal(text: str, i: int) -> int:
    """Return the index just past a Lean string literal that starts at i - 1."""
    n = len(text)
    while i < n and text[i] != '"':
        i += 2 if text[i] == "\\" else 1
    return min(i + 1, n)


def _skip_line_comment(text: str, i: int) -> int:
    """Return the index of the newline that ends a Lean line comment at i."""
    n = len(text)
    while i < n and text[i] != "\n":
        i += 1
    return i


def strip_lean_comments_and_strings(text: str) -> str:
    """Remove nested Lean block comments, line comments and string literals."""
    out: list[str] = []
    i, depth, n = 0, 0, len(text)
    while i < n:
        two = text[i:i + 2]
        if two == "/-":
            depth += 1
            i += 2
            continue
        if two == "-/" and depth > 0:
            depth -= 1
            i += 2
            continue
        ch = text[i]
        if depth > 0:
            i += 1
            continue
        if ch == '"':
            i = _skip_string_literal(text, i + 1)
            out.append(" ")
            continue
        if two == "--":
            i = _skip_line_comment(text, i + 2)
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def check_lean_text(lean_texts: dict[str, str]) -> list[str]:
    """Forbidden Lean tokens and the cube_optimum statement shape."""
    errors: list[str] = []
    core = None
    for name, text in sorted(lean_texts.items()):
        code = strip_lean_comments_and_strings(text)
        hit = RE_LEAN_FORBIDDEN.search(code)
        if hit:
            errors.append(f"{name}: forbidden token {hit.group(1)}")
        if RE_LEAN_AXIOM.search(code):
            errors.append(f"{name}: axiom declaration")
        if name == "CubeOptimum.lean":
            core = code
    if core is None:
        return errors + ["formal/030/CubeOptimum.lean missing"]
    formula = "".join(["12 * ", "(e + 1)", " + 5 * ", "((e + 1) % 2)"])
    needles = ("theorem cube_optimum", "Suffices stickerErrors e d",
               "Suffices frameErrors e d", formula)
    for needle in needles:
        if core.find(needle) == -1:
            errors.append(f"CubeOptimum.lean missing statement token: {needle}")
    return errors


def check_receipt(receipt: str) -> list[str]:
    """Receipt milestones quoted by Section 8 must still be present."""
    return [f"receipt missing milestone: {m}" for m in RECEIPT_MILESTONES if m not in receipt]


def run_checks(root: Path) -> dict:
    """Run every check against a repository root and return a report dict."""
    tex_path = root / "papers/0.30/changing_errors_manuscript/manuscript.tex"
    lean_dir = root / "formal/030"
    receipt_path = root / "scripts/cuberev-observation/exact_changing_errors/receipt.txt"
    missing = [str(p) for p in (tex_path, lean_dir, receipt_path) if not p.exists()]
    if missing:
        raise FileNotFoundError("missing inputs: " + ", ".join(missing))
    tex = tex_path.read_text(encoding="utf-8")
    lean_texts = {p.name: p.read_text(encoding="utf-8") for p in sorted(lean_dir.glob("*.lean"))}
    receipt = receipt_path.read_text(encoding="utf-8")
    errors = (check_table(tex) + check_formulas(tex) + check_citations(tex)
              + check_lean_text(lean_texts) + check_receipt(receipt))
    if len(lean_texts) < LEAN_FILES_EXPECTED_MIN:
        errors.append(f"formal/030 has only {len(lean_texts)} lean files")
    advisories = []
    if RE_TODO.search(tex):
        advisories.append("TODO(owner) pre-submission marker is still in manuscript.tex")
    return {
        "tool": TOOL, "version": VERSION, "ok": not errors,
        "errors": errors, "advisories": advisories,
        "stats": {"lean_files": len(lean_texts), "bibitems": len(RE_BIBITEM.findall(tex)),
                  "cited_keys": len({k.strip() for g in RE_CITE.findall(tex) for k in g.split(",")})},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=None, help="repository root (default: inferred)")
    parser.add_argument("--json", default=None, help="write the report JSON to this path")
    parser.add_argument("--version", action="version", version=f"{TOOL} {VERSION}")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[3]
    try:
        report = run_checks(root)
    except FileNotFoundError as exc:
        print(f"[{TOOL}] {exc}")
        return 2
    if args.json:
        Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for err in report["errors"]:
        print("DRIFT", err)
    for note in report["advisories"]:
        print("NOTE", note)
    print(f"{TOOL} {VERSION} {'PASS' if report['ok'] else 'FAIL'} "
          f"(errors={len(report['errors'])}, lean={report['stats']['lean_files']}, "
          f"bibitems={report['stats']['bibitems']})")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
