"""First-word and phase-length certificates for the nine- and seven-word states.

three_phase.py fixes the first answer word and answers it for 2k questions. Here the
first word w and the phase length T (a positive rational) are free, and the same LP
duality tree certifies D(k r) >= (T + G) k - 2 for every k >= 1 (and - 1 whenever k T is
an integer), by the proof of Theorem 3 of 20261224_LIE_SCALING_AND_THIRD_PHASE.md with
T in place of 2: after floor(T k) questions answered w with counts c, s = c / k has
sum s <= T, so it extends to a point of the simplex sum s = T where the certificate
applies.

The sweep scans all 16 first words and T = j/12 >= 1 (j = 12..36; only pairs where both
values stay alive), raising G in steps of 1/96 above the best total reached so far.
Pairs whose fixed-t value at the uniform t = (T/4,...,T/4) is below the target are
skipped: the value there is an upper bound for the certificate's minimum over t, so
skipping only shortens the search and cannot add a false certificate. The winner is
replayed with exact rational checks and a control one step larger is required to fail.
Standard library plus SciPy (HiGHS), as in three_phase.py.

Usage: python3 phase_length_sweep.py [nine|seven|all]  (nine ~3 min, seven ~2 min)
"""
import contextlib
import io
import itertools
import sys
import time
from fractions import Fraction as F

from three_phase import CASES, Cert

EPS = F(1, 96)
STEP = 12
MIN_J = 12
MAX_J = 36
TABLE = {"nine": [4, 9, 13, 18, 22, 27, 31, 36, 40, 45, 49, 54, 58],
         "seven": [4, 8, 13, 17, 21, 26, 30, 34, 39, 43, 47, 52, 56, 60]}
OLD = {"nine": (F(2), F(7, 3)), "seven": (F(2), F(9, 4))}


def alive_ok(words, f, r, first, T):
    c = Cert(words, f, r, first, T, F(1))
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            c.alive()
        except AssertionError:
            return False
    return True


def run(words, f, r, first, T, G):
    """('ok', (leaves, empty, low)) | ('fail', message)."""
    c = Cert(words, f, r, first, T, G)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            c.branch([], [F(T) / c.n] * c.n)
    except SystemExit as e:
        return "fail", str(e)
    return "ok", (c.leaves, c.empty, c.low)


def sweep(name):
    words, f, r, first0, T0, G0 = CASES[name]
    old = F(T0) + G0
    best = old
    rows = []
    pruned = pairs = 0
    for first in ("".join(z) for z in itertools.product("01", repeat=4)):
        for j in range(MIN_J, MAX_J + 1):
            T = F(j, STEP)
            if not alive_ok(words, f, r, first, T):
                continue
            G = best - T + EPS
            if G <= 0:
                continue
            pairs += 1
            c = Cert(words, f, r, first, T, G)
            t = [T / c.n] * c.n
            if max(c.value(t, w) for w in c.W) < float(G) - 1e-6:
                pruned += 1
                continue
            st, info = run(words, f, r, first, T, G)
            if st != "ok":
                continue
            lo = G
            while True:
                # jump to the lowest plan the tree actually reported, then try one step more
                jump = max(lo, info[2])
                st2, info2 = run(words, f, r, first, T, jump + (EPS if jump == lo else 0))
                if st2 != "ok":
                    break
                lo = jump + (EPS if jump == lo else 0)
                info = info2
            tot = T + lo
            rows.append((tot, first, T, lo, info))
            if tot > best:
                best = tot
    rows.sort(key=lambda z: (-z[0], z[1], z[2]))
    print(f"== {name}")
    print(f"  scanned 16 first words x T=j/{STEP}, j={MIN_J}..{MAX_J} (T >= 1); alive-feasible pairs: {pairs}, pruned at uniform t: {pruned}")
    print(f"  witnesses above the old total {old}: {sum(1 for z in rows if z[0] > old)}")
    for tot, first, T, G, info in rows[:3]:
        print(f"  {first} T={T} G>={G} total={tot} leaves={info[0]} empty={info[1]}")
    return best, rows


def replay(name, rows):
    words, f, r, first0, T0, G0 = CASES[name]
    tot, first, T, G, _ = rows[0]
    st, info = run(words, f, r, first, T, G)
    assert st == "ok" and info[2] >= G, (st, info)
    st2, msg = run(words, f, r, first, T, G + EPS)
    assert st2 == "fail", ("control accepted", st2)
    print(f"  replay {first} T={T} G={G}: ok leaves={info[0]} empty={info[1]} lowest_plan={info[2]}")
    print(f"  control G+1/96: {msg}")
    st3, info3 = run(words, f, r, first0, T0, G0)
    assert st3 == "ok", ("regression", st3)
    print(f"  regression first {first0} T={T0} G>={G0}: ok leaves={info3[0]} empty={info3[1]}")
    tab = TABLE[name]
    rate = T + G
    ok_even = all(tab[k - 1] >= rate * k - 1 for k in range(2, len(tab) + 1, 2))
    ok_all = all(tab[k - 1] >= rate * k - 2 for k in range(1, len(tab) + 1))
    assert ok_even and ok_all
    print(f"  exact table k=1..{len(tab)}: (T+G)k-1 holds for even k: {ok_even}; (T+G)k-2 for all k: {ok_all}")
    print(f"  rate lower bound: {rate}")


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    names = ["nine", "seven"] if which == "all" else [which]
    for name in names:
        t0 = time.time()
        best, rows = sweep(name)
        replay(name, rows)
        print(f"  elapsed {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
