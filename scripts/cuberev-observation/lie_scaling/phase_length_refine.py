"""Exact rational refinement of the phase-length certificates for the nine- and seven-word states.

phase_length_sweep.py scans the first word (16 words) and T = j/12 (j = 12..36) with exact
LP-duality trees and certifies T + G = 53/12 for X9 (first word 1110) and 103/24 for X7
(first word 0111). This script refines T off that coarse grid around the sweep winner with
the same LP duality tree of three_phase.py (imported unchanged):

    X9   first word 1110,  T = 18/7,  G = 13/7   ->  T + G = 31/7  = 4.428571...
    X7   first word 0111,  T = 12/5,  G = 19/10  ->  T + G = 43/10 = 4.3

By Proposition 4 of 20261224_LIE_SCALING_AND_THIRD_PHASE.md, D(k r) >= (T + G) k - 2 for
every k >= 1 (and - 1 whenever k T is an integer), so the proved rate brackets become
31/7 <= rho(X9 r) <= 59/13 and 43/10 <= rho(X7 r) <= 61/14.

Replay (default, about 40 s): certifies both winners (exact rational dual multipliers),
prints the exact alive margins of both values during phase 1, rejects the control
G + 1/768 (X9) and G + 1/6144 (X7) at an explicit rational t, replays the coarse
Proposition 4 and old T = 2 (Theorem 3) certificates with their recorded leaf counts, and
checks the recorded exact table of D(k r) against the bound.
Search (--search, a few minutes per state): scans T around the sweep winner in two passes
(T = T0 + i/16, then + j/256 around the best point), takes the largest certified total and
its simplest rational approximation with denominator <= 64, then certifies that pair.

Standard library plus SciPy (HiGHS), as in three_phase.py.

Usage: python3 phase_length_refine.py [nine|seven|all]
       python3 phase_length_refine.py [nine|seven] --search
"""
import contextlib
import io
import re
import sys
from fractions import Fraction as F

from three_phase import CASES, Cert

WINNER = {
    "nine": {"first": "1110", "T": F(18, 7), "G": F(13, 7), "den": 768, "leaves": 152, "empty": 129},
    "seven": {"first": "0111", "T": F(12, 5), "G": F(19, 10), "den": 6144, "leaves": 214, "empty": 75},
}
COARSE = {
    "nine": {"first": "1110", "T": F(5, 2), "G": F(23, 12), "den": 96, "leaves": 152, "empty": 129},
    "seven": {"first": "0111", "T": F(7, 3), "G": F(47, 24), "den": 96, "leaves": 214, "empty": 75},
}
THREE = {"nine": (F(7, 3), 172, 133), "seven": (F(9, 4), 178, 69)}
TABLE = {"nine": [4, 9, 13, 18, 22, 27, 31, 36, 40, 45, 49, 54, 58],
         "seven": [4, 8, 13, 17, 21, 26, 30, 34, 39, 43, 47, 52, 56, 60]}


def run(name: str, first: str, T: F, G: F) -> tuple[bool, F, int, int, str]:
    """Run the exact duality tree at (first, T, G) -> (proved, value, leaves, empty, message).

    If proved, value is the lowest leaf bound (>= G). Otherwise the tree stops at a rational
    t where no second word reaches G, and value is the bound printed there.
    """
    words, f, r, *_ = CASES[name]
    c = Cert(words, f, r, first, T, G)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            c.branch([], [T / c.n] * c.n)
    except SystemExit as exc:
        message = str(exc)
        found = re.search(r"bound ([0-9]+(?:/[0-9]+)?)", message)
        assert found is not None, message
        return False, F(found.group(1)), c.leaves, c.empty, message
    return True, c.low, c.leaves, c.empty, ""


def alive_margins(name: str, first: str, T: F) -> list[tuple[str, F]]:
    """Exact residual margins m (k m) from Cert.alive for both values at phase length T."""
    words, f, r, *_ = CASES[name]
    c = Cert(words, f, r, first, T, F(1))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        c.alive()
    return [(m.group(1), F(m.group(2)))
            for m in re.finditer(r"value (\d): some residual stays >= ([0-9/]+) k", buf.getvalue())]


def certify(name: str) -> F:
    """Replay the recorded refined winner and its control; return the proved rate T + G."""
    w = WINNER[name]
    ok, low, leaves, empty, _ = run(name, w["first"], w["T"], w["G"])
    assert ok and low >= w["G"], ("winner not proved", name, low)
    assert (leaves, empty) == (w["leaves"], w["empty"]), ("leaf count", name, leaves, empty)
    rate = w["T"] + w["G"]
    print(f"{name}: first word {w['first']}, T={w['T']}, G={w['G']}, T+G={rate} ({float(rate):.6f})")
    print(f"  proved: leaves={leaves} empty={empty} lowest_plan={low}")
    for value, margin in alive_margins(name, w["first"], w["T"]):
        print(f"  alive: value {value} keeps a residual >= {margin} k")
    okc, bound, lv, em, message = run(name, w["first"], w["T"], w["G"] + F(1, w["den"]))
    assert not okc and bound == w["G"], ("control accepted", name, okc, bound)
    print(f"  control G+1/{w['den']}: {message}")
    return rate


def regress(name: str) -> None:
    """Replay the coarse Proposition 4 and old T = 2 certificates with their recorded leaf counts."""
    c = COARSE[name]
    old_g, old_l, old_e = THREE[name]
    cases = [("T=2", c["first"], F(2), old_g, old_l, old_e),
             ("coarse", c["first"], c["T"], c["G"], c["leaves"], c["empty"])]
    for tag, first, T, G, leaves, empty in cases:
        ok, low, lv, em, _ = run(name, first, T, G)
        assert ok and low >= G and (lv, em) == (leaves, empty), ("regression", name, tag, low, lv, em)
        print(f"  regression {tag}: first {first} T={T} G>={G}: proved leaves={lv} empty={em} lowest_plan={low}")
    okc, bound, _, _, message = run(name, c["first"], c["T"], c["G"] + F(1, c["den"]))
    assert not okc and bound == c["G"], ("coarse control accepted", name, okc, bound)
    print(f"  coarse control G+1/{c['den']}: {message}")


def check_table(name: str, rate: F) -> None:
    """Check the recorded exact table D(k r) against (T+G)k - 2 for all k and - 1 for even k."""
    table = TABLE[name]
    ok_all = all(v >= rate * k - 2 for k, v in enumerate(table, 1))
    ok_even = all(v >= rate * k - 1 for k, v in enumerate(table, 1) if k % 2 == 0)
    assert ok_all and ok_even, ("table", name, ok_all, ok_even)
    print(f"  exact table k=1..{len(table)}: (T+G)k-2 for all k: {ok_all}; (T+G)k-1 for even k: {ok_even}")


def best_G(name: str, first: str, T: F, guess: F, step: F) -> F:
    """Largest G certified at phase length T by exact accept/reject starting from the guess."""
    G = guess
    for _ in range(10):
        ok, value, _, _, _ = run(name, first, T, G)
        if not ok:
            if value <= 0:
                return F(0)
            ok, low, _, _, _ = run(name, first, T, value)
            if not ok:
                G = value
                continue
            value = max(value, low)
        else:
            value = max(G, value)
        ok_step, _, _, _, _ = run(name, first, T, value + step)
        if not ok_step:
            return value
        G = value + step
    raise AssertionError(("probe did not settle", name, T))


def scan(name: str, first: str, grid: list[F], top: F, step: F) -> tuple[F, F, F]:
    """Certify the largest G at every T in grid (from the failing guess top - T); return best (total, T, G)."""
    best = (F(0), F(0), F(0))
    for T in grid:
        G = best_G(name, first, T, top - T, step)
        if T + G > best[0]:
            best = (T + G, T, G)
    return best


def search(name: str) -> None:
    """Two-pass local scan of T around the coarse winner, then simplify and certify the best total."""
    c = COARSE[name]
    first, T0 = c["first"], c["T"]
    top = T0 + c["G"] + F(1, 16)
    step = F(1, WINNER[name]["den"])
    coarse = [T0 + F(i, 16) for i in range(0, 4)]
    tot, Tb, _ = scan(name, first, coarse, top, step)
    print(f"  pass 1 (T = {T0} + i/16): best T={Tb} total={tot} ({float(tot):.6f})")
    fine = [Tb + F(j, 256) for j in range(-8, 9)]
    tot2, Tf, _ = scan(name, first, fine, top, step)
    print(f"  pass 2 (T = {Tb} + j/256): best T={Tf} total={tot2} ({float(tot2):.6f})")
    rate_s = F(tot2).limit_denominator(64)
    T_s = F(Tf).limit_denominator(64)
    G_s = rate_s - T_s
    ok, low, lv, em, _ = run(name, first, T_s, G_s)
    assert ok and low >= G_s, ("simplified candidate failed", name, T_s, G_s, low)
    w = WINNER[name]
    assert (T_s, G_s) == (w["T"], w["G"]), ("not the recorded winner", name, T_s, G_s)
    print(f"  simplified and certified: T={T_s} G={G_s} total={rate_s} leaves={lv} empty={em}")


def main() -> None:
    """Replay (default) or search (--search) for nine, seven or all."""
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = ["nine", "seven"] if (not args or args[0] == "all") else [args[0]]
    assert all(n in WINNER for n in names), args
    do_search = "--search" in sys.argv
    for name in names:
        if do_search:
            search(name)
        else:
            rate = certify(name)
            regress(name)
            check_table(name, rate)
            print(f"  rate lower bound: {rate}")


if __name__ == "__main__":
    main()
