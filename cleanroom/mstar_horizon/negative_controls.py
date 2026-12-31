#!/usr/bin/env python3
"""Four required negative controls for the clean-room M*(L) verifier.

Each control feeds a tampered artifact to the actual verifier subcommand and
records its exit code.  A control passes only when the verifier rejects it
(nonzero exit code).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
VERIFIER = HERE / 'verify_mstar.py'


def run_verifier(args):
    p = subprocess.run([sys.executable, str(VERIFIER)] + args,
                       capture_output=True, text=True)
    return p.returncode, p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run-dir', required=True)
    ap.add_argument('--p13-zip', default=None)
    ap.add_argument('--json-out', default=None)
    args = ap.parse_args()
    run_dir = Path(args.run_dir)
    tamper_dir = run_dir / 'negative_controls'
    tamper_dir.mkdir(parents=True, exist_ok=True)
    controls = []

    # ---- A. corrupted / tampered dual certificate ----
    cert_path = REPO / 'docs/0.19/P0_L5_INTEGER_LOWER6_DUAL.json'
    cert = json.loads(cert_path.read_text())
    w = {int(k): int(v) for k, v in cert['row_index_weight_numerator'].items()}
    # load census coverage masks
    covs = []
    for line in (run_dir / 'l5_census.tsv').read_text().splitlines():
        _, _, c = line.split('\t')
        covs.append(int(c, 16))
    den = int(cert['denominator'])

    def col_mass(C):
        return sum(v for k, v in w.items() if (C >> k) & 1)

    tight = max(covs, key=col_mass)
    assert col_mass(tight) == den, 'expected a tight column for the tamper'
    a = next(k for k in w if ((tight >> k) & 1))
    b = next(k for k in w if not ((tight >> k) & 1) and w[k] >= 1)
    tampered = dict(cert)
    w2 = dict(w)
    w2[a] += 1
    w2[b] -= 1  # total preserved (384); tight column now has mass 73 > 72
    tampered['row_index_weight_numerator'] = {str(k): v for k, v in w2.items()}
    tpath = tamper_dir / 'P0_dual_tampered.json'
    tpath.write_text(json.dumps(tampered))
    base_rc, base_out = run_verifier(['check-dual', str(run_dir), str(cert_path)])
    bad_rc, bad_out = run_verifier(['check-dual', str(run_dir), str(tpath)])
    controls.append({
        'name': 'A_corrupted_dual_certificate',
        'tamper': f'moved 1 weight unit {b}->{a}; total stays 384; tight column mass 72->73 > denom 72',
        'tampered_exit_code': bad_rc,
        'baseline_exit_code': base_rc,
        'rejected': bad_rc != 0 and base_rc == 0,
        'tampered_output': bad_out,
    })

    # ---- B. missing orbit slice ----
    l6 = json.loads((run_dir / 'l6.json').read_text())
    t_l6 = json.loads(json.dumps(l6))
    removed = t_l6['gate7_orbit_reps'].pop()
    l6_path = tamper_dir / 'l6_missing_orbit_slice.json'
    l6_path.write_text(json.dumps(t_l6))
    base_rc, base_out = run_verifier(['check-orbit-slice', str(run_dir / 'l6.json')])
    bad_rc, bad_out = run_verifier(['check-orbit-slice', str(l6_path)])
    controls.append({
        'name': 'B_missing_orbit_slice',
        'tamper': f'removed one of 16 high-rank orbit representatives (kernel_index={removed["kernel_index"]})',
        'tampered_exit_code': bad_rc,
        'baseline_exit_code': base_rc,
        'rejected': bad_rc != 0 and base_rc == 0,
        'tampered_output': bad_out,
    })

    # ---- C. bogus / illegal word ----
    base_rc, base_out = run_verifier(['check-word', "F B U R2 F B' U F B"])
    bad_rc, bad_out = run_verifier(['check-word', 'F B X F B'])
    controls.append({
        'name': 'C_illegal_word',
        'tamper': "illegal token 'X' in word 'F B X F B' (not in the 18-token HTM alphabet)",
        'tampered_exit_code': bad_rc,
        'baseline_exit_code': base_rc,
        'rejected': bad_rc != 0 and base_rc == 0,
        'tampered_output': bad_out,
    })

    # ---- D. fake k=7 cover claim ----
    fake7 = ["F' B' L F B", "F' B' R F B", "F' B' D F B", "F L2 B' D2 F",
             "F U2 B R2 F", "F' B' U F B", "F B L F B"]
    bad_rc, bad_out = run_verifier(['check-k7-cover', str(run_dir)] + fake7)
    controls.append({
        'name': 'D_fake_k7_cover_claim',
        'tamper': 'seven legal L5 words (first 7 of the 8-word witness) claimed to cover all 1,192 sources',
        'tampered_exit_code': bad_rc,
        'baseline_exit_code': None,
        'rejected': bad_rc != 0,
        'tampered_output': bad_out,
    })

    # ---- E-H. deep rank-7 structure check vs tampered receipts / census ----
    if args.p13_zip:
        import shutil
        import zipfile
        root = tamper_dir / 'p13_original'
        with zipfile.ZipFile(args.p13_zip) as z:
            z.extractall(root)
        p12_root = tamper_dir / 'p12_original'
        with zipfile.ZipFile(root / 'PRIOR/P12_exact_R5_seven_complete_reproducibility.zip') as z:
            z.extractall(p12_root)
        census = run_dir / 'l5_census.tsv'
        base_rc, _ = run_verifier(['check-deep-structure', str(census), str(root), str(p12_root)])

        def edit_json(path, key, fn):
            d = json.loads(path.read_text())
            d[key] = fn(d[key])
            path.write_text(json.dumps(d))

        def deep_control(name, tamper, root_fn=None, census_fn=None):
            if census_fn is not None:
                cpath = tamper_dir / f'{name}_census.tsv'
                cpath.write_text(census_fn(census.read_text()))
                rc, out = run_verifier(['check-deep-structure', str(cpath), str(root), str(p12_root)])
            else:
                troot = tamper_dir / f'{name}_p13'
                if troot.exists():
                    shutil.rmtree(troot)
                shutil.copytree(root, troot)
                root_fn(troot)
                rc, out = run_verifier(['check-deep-structure', str(census), str(troot), str(p12_root)])
            controls.append({'name': name, 'tamper': tamper, 'tampered_exit_code': rc,
                             'baseline_exit_code': base_rc,
                             'rejected': rc != 0 and base_rc == 0, 'tampered_output': out})

        deep_control('E_tampered_t4_slice_trials', 'T4 slice 0..180 fresh_low trials 27,417 -> 27,418',
                     root_fn=lambda r: edit_json(r / 'T4/SLICES/P13_T4_FRESH_0_180.json',
                                                 'attempted_first_low_words', lambda v: v + 1))
        deep_control('F_tampered_t57_k5_reps', 'T5_7 receipt k5 symmetry reps 12,717 -> 12,716',
                     root_fn=lambda r: edit_json(r / 'T5_7/FRESH_receipt.json',
                                                 'rank7_count5_symmetry_reps', lambda v: v - 1))
        deep_control('G_tampered_t4_result_claim', 'T4 composite result changed to a SAT claim',
                     root_fn=lambda r: edit_json(r / 'T4/FRESH_all_2361_composite.json',
                                                 'result', lambda v: 'PHYSICAL_SEVEN_FULL_SAT'))

        def drop_one_rank7(text):
            lines = text.splitlines()
            i = max(j for j, line in enumerate(lines) if line.startswith('7\t'))
            return '\n'.join(lines[:i] + lines[i + 1:]) + '\n'

        deep_control('H_tampered_census_missing_rank7', 'one rank-7 partition row removed from the census (31 masks)',
                     census_fn=drop_one_rank7)

        # ---- I. tampered frozen 1,192-source family for the R(T) verifier ----
        sys.path.insert(0, str(HERE))
        import cube_model as cm
        bpath = tamper_dir / 'bases_missing_one.hex'
        bpath.write_text('\n'.join(format(m, 'x') for m in cm.basis_masks()[:-1]) + '\n')
        fam_rc, _ = run_verifier(['check-rfamily'])
        bad_rc, bad_out = run_verifier(['check-rfamily', str(bpath)])
        controls.append({'name': 'I_tampered_frozen_family',
                         'tamper': 'frozen 1,192-source family with one mask removed (1,191) fed to R(T) check',
                         'tampered_exit_code': bad_rc, 'baseline_exit_code': fam_rc,
                         'rejected': bad_rc != 0 and fam_rc == 0, 'tampered_output': bad_out})

    result = {'controls': controls, 'all_rejected': all(c['rejected'] for c in controls)}
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    print('CUBE_REV_MSTAR_NEGATIVE_CONTROLS_ALL_REJECTED' if result['all_rejected']
          else 'CUBE_REV_MSTAR_NEGATIVE_CONTROLS_FAIL')
    sys.exit(0 if result['all_rejected'] else 1)


if __name__ == '__main__':
    main()
