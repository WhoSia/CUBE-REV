"""Rust-accelerated run of the three-hypothesis elimination-rate court.

The random game stream and the aggregation stay in Python (m3_rate_court.py);
each per-game court_game (cost table, T1, F1, F2, deficit) is evaluated by the
Rust binary crates/m3-rate-court-rs with exact rational arithmetic. With the
same seed and game count the receipt must equal m3_rate_receipt.json field by
field (except runtime_s).
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from m3_rate_court import GAMES, SEED, TOP, random_game  # noqa: E402

ROOT = HERE.parents[2]
BINARIES = (
    ROOT / "crates" / "m3-rate-court-rs" / "target" / "release" / "m3-rate-court-rs",
    ROOT / "crates" / "m3-rate-court-rs" / "target" / "x86_64-unknown-linux-musl" / "release" / "m3-rate-court-rs",
)


def binary():
    env = os.environ.get("CUBE_REV_M3_RS")
    if env and Path(env).is_file():
        return Path(env)
    for cand in BINARIES:
        if cand.is_file():
            return cand
    raise FileNotFoundError("m3-rate-court-rs binary not built")


def encode_game(game, N, U):
    parts = [str(N), str(U), str(len(game))]
    for q, c in game:
        parts.append(str(c))
        parts.append(str(len(q)))
        for a, b, d in q:
            parts.extend((str(a), str(b), str(d)))
    return " ".join(parts)


def _frac(text):
    return None if text == "-" else F(text)


def run(games=GAMES, top=TOP, seed=SEED, binary_path=None, log=print):
    exe = Path(binary_path) if binary_path else binary()
    rng = random.Random(seed)
    t0 = time.time()
    tot = dict(games=0, rejected=0, states=0, t1_viol=0, t1_checked=0, f1_viol=0, f1_lines=0, f2_viol=0, f2_rays=0)
    f1_worst, f2_worst, dmin, dmax, bad = F(-10**9), F(-10**9), None, None, []
    dmin_game = None
    proc = subprocess.Popen(
        [str(exe), str(top)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    try:
        while tot["games"] < games:
            game, N, U = random_game(rng)
            proc.stdin.write(encode_game(game, N, U) + "\n")
            proc.stdin.flush()
            line = proc.stdout.readline().strip()
            if line == "REJECT":
                tot["rejected"] += 1
                continue
            t = line.split()
            if not t or t[0] != "OK":
                raise RuntimeError(f"bad court reply: {line!r}")
            (t1_viol, t1_checked, f1_viol, f1_lines, f1_worst_s,
             f2_viol, f2_rays, f2_worst_s, dm, dx) = t[1:]
            r = dict(
                states=(top + 1) ** 3,
                t1_viol=int(t1_viol), t1_checked=int(t1_checked),
                f1_viol=int(f1_viol), f1_lines=int(f1_lines), f1_worst=_frac(f1_worst_s),
                f2_viol=int(f2_viol), f2_rays=int(f2_rays), f2_worst=_frac(f2_worst_s),
                def_min=_frac(dm), def_max=_frac(dx),
            )
            tot["games"] += 1
            for key in ("states", "t1_viol", "t1_checked", "f1_viol", "f1_lines", "f2_viol", "f2_rays"):
                tot[key] += r[key]
            f1_worst, f2_worst = max(f1_worst, r["f1_worst"]), max(f2_worst, r["f2_worst"])
            if r["def_min"] is not None and (dmin is None or r["def_min"] < dmin):
                dmin, dmin_game = r["def_min"], (game, N, U)
            if r["def_max"] is not None:
                dmax = r["def_max"] if dmax is None else max(dmax, r["def_max"])
            if r["f1_viol"] or r["f2_viol"] or r["t1_viol"]:
                bad.append(dict(game=game, N=N, U=U, f1=r["f1_viol"], f2=r["f2_viol"], t1=r["t1_viol"]))
    finally:
        try:
            proc.stdin.close()
        except Exception:
            pass
        proc.wait()
    tot.update(f1_worst_defect_over_C=str(f1_worst), f2_worst_gap_over_C=str(f2_worst),
               deficit_min_over_C=str(dmin), deficit_max_over_C=str(dmax),
               deficit_min_game=dmin_game, pair_note_hill_climb="-7/6",
               seed=seed, top=top, runtime_s=round(time.time() - t0, 1), violating_games=bad)
    if tot["t1_viol"]:
        tot["verdict"] = "INVALID_RUN (T1 failed)"
    elif tot["f1_viol"] or tot["f2_viol"]:
        tot["verdict"] = "FALSIFIED"
    else:
        tot["verdict"] = "SUPPORTED_AT_THIS_SCALE_OPEN"
    return tot


def compare(a, b):
    """Field-level comparison ignoring runtime_s; returns list of differing keys."""
    diff = [k for k in sorted(set(a) | set(b)) if k != "runtime_s" and a.get(k) != b.get(k)]
    return diff


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--games", type=int, default=GAMES)
    p.add_argument("--top", type=int, default=TOP)
    p.add_argument("--seed", type=int, default=SEED)
    p.add_argument("--out-json", default=str(HERE / "m3_rate_receipt_rs.json"))
    p.add_argument("--compare", action="store_true", help="compare against m3_rate_receipt.json")
    a = p.parse_args(argv)
    tot = run(games=a.games, top=a.top, seed=a.seed)
    with open(a.out_json, "w") as f:
        json.dump(tot, f, indent=1)
        f.write("\n")
    lines = [f"{k}: {v}" for k, v in tot.items() if k not in ("violating_games", "deficit_min_game")]
    lines.append(f"violating games: {len(tot['violating_games'])}")
    lines.append(f"deficit_min_game: {tot['deficit_min_game']}")
    print("\n".join(lines))
    if a.compare:
        ref = json.loads((HERE / "m3_rate_receipt.json").read_text())
        mine = json.loads(json.dumps(tot))
        diff = compare(mine, ref)
        print("PARITY_" + ("PASS" if not diff else "FAIL: " + ",".join(diff)))
        return 0 if not diff else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
