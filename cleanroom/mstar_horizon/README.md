# CUBE-REV clean-room M*(L) horizon verifier

Independent re-derivation and verification of the frozen 0.19 horizon profile
`M*(5)=8, M*(6)=4, M*(7)=3, M*(8)=2, M*(L>=9)=1`.

**Clean-room statement.** The 18x24 physical UR-edge transducer is derived from
scratch from standard 3x3 cube sticker geometry (`cube_model.py`); no code from
`scripts/cuberev-019/**` (or any other CUBE-REV script) is imported or copied.
The stored 0.19 certificate JSON weights/masks are treated as data only and
re-checked against the fresh census.  All finite word families are re-enumerated
by the std-only Rust core (`mstar_core.rs`).

## Files

| file | role |
|---|---|
| `cube_model.py` | sticker geometry -> 18x24 edge transducer; 1,192 frozen source masks; witness replay |
| `mstar_core.rs` | std-only Rust enumerator (L5 census, L6 census + P7 gate chain, L7/L8 residual sweeps) |
| `verify_mstar.py` | end-to-end verifier: frozen-SHA alignment, witnesses, LP certificates, Rust summaries, optional P13/P12 re-check |
| `p13_recheck.py` | re-checks P12/P13 certificate data against the independent census (imported by `verify_mstar.py`) |
| `negative_controls.py` | four required negative controls, recording verifier exit codes |

## Run

```bash
rustc -O --edition 2021 cleanroom/mstar_horizon/mstar_core.rs -o mstar_core
python3 cleanroom/mstar_horizon/verify_mstar.py --core ./mstar_core \
    --run-dir /tmp/mstar_run [--p13-zip P13_closure.zip]
python3 cleanroom/mstar_horizon/negative_controls.py --run-dir /tmp/mstar_run
```

On a host with only `rust-lld` and the musl self-contained target, build with
`rustc -O --edition 2021 --target x86_64-unknown-linux-musl -C linker=rust-lld`.

## Independently re-enumerated results (this verifier)

- **Frozen input alignment.** Rebuilding the 0.18 physical instance bytes from the
  independently derived transducer gives SHA-256
  `9f2119738f92f56485897c1894d2cb721a3d6b0498c5aa14832c71f18b20e2f1`, byte-identical
  to the frozen `original_physical.json`.
- **L=5 census.** 18^5 = 1,889,568 words -> 14,938 observation partitions,
  14,446 coverage types, 8,807 inclusion-maximal coverage masks; distinct
  original-source coverage types by partition rank: rank5 = 2,295, rank6 = 1,144,
  rank7 = 32 (no higher rank).  Eight-word witness covers 1,192/1,192 with
  individual coverage 553,553,553,465,465,553,553,553 and rank 7 each.
  Exact rational LP: primal orbit cover = 16/3 (min row coverage 1) and dual
  total 384/72 with max column mass 72/72 -> fractional optimum exactly 16/3;
  gap to integer 8 is exactly 3/2.  R5-only LP 185/39 (primal/dual re-checked).
  P0 70-row integer dual (384/72) re-checked.
- **L=6 census and P7 gate chain.** 18^6 = 34,012,224 words -> 98,186 partitions;
  rank>=5 partitions 53,528; collision-inclusion kernel 18,813; kernel rank
  histogram 5:6096, 6:9889, 7:2632, 8:152, 9:44; rank>=8 columns 196 in 16
  verified source-incidence orbits (group order 16, source/partition/kernel
  closure all true).  Gate 2 (no pair of rank>=5 words covers the 480 R5
  sources) true; Gate 6 (19,110 high pairs, none completable) true; Gate 7
  (16 high orbit reps x 18,617 low kernel columns = 297,872 cases, none
  completable) true.  Four-word witness covers 1,192/1,192.  P7 172-row integer
  dual re-checked (total 3,126,804, max low column 1,000,010, 3B < W).
- **L=7.** 114,852,864 q=3,4,5 words plus 417,792 q=6,7 words enumerated:
  maximum rank is 10, zero rank>=11 words -> no two-word cover by the verified
  collision-pair criterion; three-word witness covers 1,192/1,192.
- **L=8.** 179,830,784 q=5,6 words: rank histogram equals the published P5
  histogram exactly (rank 2..11, max rank 11, 124,928 rank-11 words), zero
  rank>=12 words; q=7,8 words (1,900,544) max rank 7.  Two-word witness covers
  1,192/1,192 with single collision pairs {0,2}, {4,6}.
- **L=9 and beyond.** Nine-move word `F B U R2 F B' U F B` gives the twelve
  codes 112,287,224,30,384,15,0,398,399,255,286,510 and prefix ranks
  [2,3,3,3,6,9,9,11,12] -> rank 12.  Together with no rank-12 word for L<=8
  this gives M*(L)=1 exactly for all L>=9 (prefix extension) and M*(L)>1 below.
- **L<=3 boundary.** All 18^3 = 5,832 words have rank <= 4 (max rank printed).

## Certificate re-checks (P12/P13 data vs independent census)

When `--p13-zip` is given, the verifier checks the P13 closure ZIP
SHA-256 `c84e020b...`, all 36 manifest hashes, and re-checks:

- P13 T0: 65 integer dual certificates (W > 6B over the 1,144+2,295 raw
  rank-5/6 masks, weight support on uncovered rows) and the 9 open cases
  (weight filter, eligible counts, plus an independent exhaustive branch search
  finding no 6-word completion).  65+9 representatives cover all 74 verified
  rank-6 orbits exactly.
- P13 T1_3: all 374 integer dual certificates (rank7-count 1/2/3; W > (7-k)B,
  support on uncovered rows) and their symmetry-orbit completeness
  (3 / 44 / 327 orbits, re-derived).
- P13 T4 / T5_7: **receipt-only** re-check.  The 14 slice receipts are
  contiguous over 0..2361 with 359,004 trials; our own re-derived orbit counts
  match (k=4: 2,361 orbits, histogram {16:2151, 8:179, 4:25, 2:6}; k=5:
  12,717; plus k=1..3: 3/44/327).  The exhaustive T4/T5_7 searches themselves
  were NOT re-executed here.
- P12 gate (R5 = 7): R5 census 3,344 types / 2,023 maximal / 1,080 rank6-only
  maximal / 70 rank6-only orbits / 66 rank6-in-maximal orbits / 1,016 rank6
  columns; P9 five-word impossibility independently re-derived (dual 1,480/312,
  396 eligible, 17,112 compatible pairs, 61,098 forbidden pairs, complete
  branch search with no cover); 70 + 70 + 371 = 511 integer dual certificates
  re-checked; 7-word R5 witness covers 480/480.  The P12 high-rank finite case
  searches (t4/t5/t6) are **receipt-only** here.

## Evidence boundary

- Not claimed: Lean/Coq/VeriPB formal proof, DRUP kernel acceptance, or human
  review.  M*(4)=34 (0.18 external DRUP) was not re-proved here.
- The verifier covers the frozen fixed-nonadaptive unit-dictionary model only.
