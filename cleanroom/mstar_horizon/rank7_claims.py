"""Receipt claims of the P13 T4 / T5_7 and P12 high-rank finite searches."""
import json
from pathlib import Path


def p13_claims(root):
    root = Path(root)
    composite = json.loads((root / 'T4/FRESH_all_2361_composite.json').read_text())
    slices = [json.loads(p.read_text()) for p in sorted((root / 'T4/SLICES').glob('*.json'))]
    slices.sort(key=lambda rec: rec['first_orbit_in_slice'])
    t57 = json.loads((root / 'T5_7/FRESH_receipt.json').read_text())
    comp_slices = composite['slices']
    meta = slices[0]
    return {
        't4': {
            'result': composite['result'],
            'orbits': composite['rechecked_orbits'],
            'trials': composite['rechecked_first_low_trials'],
            'slice_spans': [[s['begin'], s['end']] for s in comp_slices],
            'slice_trials': [s['first_low_trials'] for s in comp_slices],
            'file_spans': [[s['first_orbit_in_slice'], s['end_orbit_exclusive']] for s in slices],
            'file_trials': [s['attempted_first_low_words'] for s in slices],
            'file_results': sorted({s['result'] for s in slices}),
        },
        't4_meta': {
            'partitions': meta['physical_original_partitions'],
            'rank5': meta['physical_raw_rank5_mask_count'],
            'rank6': meta['rank6_mask_count'],
            'rank7': meta['rank7_mask_count'],
            'combos4': meta['original_rank7_four_combinations'],
            'reps4': meta['rank7_four_orbit_representatives'],
            'hist4': meta['orbit_size_histogram'],
        },
        't57': {
            'state': t57['state'],
            'c5': t57['rank7_count5_original_combinations'],
            'c6': t57['rank7_count6_original_combinations'],
            'c7': t57['rank7_count7_original_combinations'],
            'k5_reps': t57['rank7_count5_symmetry_reps'],
            'k5_trials': t57['rank7_count5_first_low_word_attempts'],
            'k7_best_full': t57['rank7_count7_best_full_original_covered'],
            'k7_best_five': t57['rank7_count7_best_original_five_covered'],
            'k6_r5_open': t57['rank7_count6_allow_R5_completion_by_one_lower'],
        },
    }


def p12_claims(p12_root):
    h = json.loads((Path(p12_root) / 'P12_high_rank_finite_receipt.json').read_text())
    return {
        'result': h['result'],
        'rank5': h['rank5_raw_cover_types'],
        'rank6': h['rank6_raw_cover_types'],
        'rank7': h['rank7_raw_cover_types'],
        't4_cases': h['four_rank7_cases_checked'],
        't4_trials': h['four_rank7_first_lower_word_trials'],
        't5_cases': h['five_rank7_cases_checked'],
        't6_cases': h['six_rank7_cases_checked'],
        't6_best': h['six_rank7_best_source_coverage'],
    }
