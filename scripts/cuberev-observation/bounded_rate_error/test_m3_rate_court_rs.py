"""Parity test: Rust-accelerated m3 rate court vs the committed Python receipt.

Runs the full 240-game court with the same seed through crates/m3-rate-court-rs
and requires every field of m3_rate_receipt.json (except runtime_s) to match.
Skips (HOLD) when no binary is built and cargo is unavailable.
"""
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m3_rate_court_rs as rs  # noqa: E402

ROOT = HERE.parents[2]
CRATE = ROOT / "crates" / "m3-rate-court-rs"


def _find_binary():
    env = os.environ.get("CUBE_REV_M3_RS")
    if env and Path(env).is_file():
        return Path(env)
    for cand in rs.BINARIES:
        if cand.is_file():
            return cand
    cargo = shutil.which("cargo")
    if cargo is None:
        return None
    env2 = dict(os.environ)
    for extra in ([], ["--target", "x86_64-unknown-linux-musl"]):
        if extra:
            env2["CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_LINKER"] = "rust-lld"
        try:
            subprocess.run(
                [cargo, "build", "--release", "--offline", "-p", "m3-rate-court-rs", *extra],
                cwd=ROOT, check=True, capture_output=True, text=True, env=env2, timeout=300,
            )
        except (subprocess.SubprocessError, OSError):
            continue
        for cand in rs.BINARIES:
            if cand.is_file():
                return cand
    return None


class M3RateCourtRsParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bin = _find_binary()
        if cls.bin is None:
            raise unittest.SkipTest("HOLD: m3-rate-court-rs binary not built and cargo unavailable")

    def test_full_receipt_matches_python(self):
        ref = json.loads((HERE / "m3_rate_receipt.json").read_text())
        got = rs.run(games=ref["games"], top=ref["top"], seed=ref["seed"],
                     binary_path=self.bin, log=lambda *a: None)
        mine = json.loads(json.dumps(got))
        diff = rs.compare(mine, ref)
        self.assertEqual(diff, [], f"fields differ: {diff}")
        self.assertEqual(mine["verdict"], ref["verdict"])
        self.assertEqual(len(mine["violating_games"]), 116)


if __name__ == "__main__":
    unittest.main()
