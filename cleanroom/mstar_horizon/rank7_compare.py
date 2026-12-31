"""Mismatch lists for the structure-only and deep rank-7 receipt re-checks."""
from math import comb

T4_RESULT = 'P13_T4_ALL_2361_ORBITS_FRESH_INDEPENDENT_COMPLETE_PASS'
NO_FOUR_SAT = 'NO_FULL_SEVEN_WITH_EXACTLY_FOUR_RANK7'
T57_STATE = 'CUBE_REV_019_P13_ORIGINAL_SEVEN_RANK7_COUNT_5_6_7_ALL_EXCLUDED_INTEGER_PASS'
P12_RESULT = 'CUBE_REV_019_P12_RANK7_FOUR_FIVE_SIX_EXHAUSTIVE_AND_7WORD_WITNESS_PASS'


def _need(mism, label, got, want):
    if got != want:
        mism.append('%s: got %r, claim %r' % (label, got, want))


def structure(sets, reps4, hist4, reps5, claims13, claims12):
    """Census-derived sizes, symmetry orbits and receipt-internal consistency."""
    mism = []
    t4, meta, t57 = claims13['t4'], claims13['t4_meta'], claims13['t57']
    hi, hi5 = len(sets['hi']), len(sets['hi_r5'])
    for flag in ('low_closed', 'low5_closed', 'hi_closed', 'hi5_closed'):
        if not sets[flag]:
            mism.append('closure flag ' + flag + ' is false')
    _need(mism, 'sym group order', sets['group_order'], 16)
    _need(mism, 'partitions', sets['partitions'], meta['partitions'])
    _need(mism, 'rank5 cover types', sets['rank_sizes']['5'], meta['rank5'])
    _need(mism, 'rank6 cover types', sets['rank_sizes']['6'], meta['rank6'])
    _need(mism, 'rank7 cover types', sets['rank_sizes']['7'], meta['rank7'])
    _need(mism, 'rank7 masks', hi, meta['rank7'])
    _need(mism, 'C(hi,4)', comb(hi, 4), meta['combos4'])
    _need(mism, 'k4 orbit reps', len(reps4), meta['reps4'])
    _need(mism, 'k4 orbit hist', {str(k): v for k, v in hist4.items()}, meta['hist4'])
    _need(mism, 'T4 orbits', t4['orbits'], len(reps4))
    _need(mism, 'T4 composite result', t4['result'], T4_RESULT)
    _need(mism, 'T4 slice file results', t4['file_results'], [NO_FOUR_SAT])
    _need(mism, 'T4 slice trials sum', sum(t4['slice_trials']), t4['trials'])
    _need(mism, 'T4 slice file trials sum', sum(t4['file_trials']), t4['trials'])
    _need(mism, 'T4 slice spans', t4['slice_spans'], t4['file_spans'])
    spans = t4['slice_spans']
    if not spans or spans[0][0] != 0 or spans[-1][1] != len(reps4) or \
            any(a[1] != b[0] for a, b in zip(spans, spans[1:])):
        mism.append('T4 slice spans are not contiguous over 0..orbits')
    _need(mism, 'T5_7 state', t57['state'], T57_STATE)
    _need(mism, 'C(hi,5)', comb(hi, 5), t57['c5'])
    _need(mism, 'C(hi,6)', comb(hi, 6), t57['c6'])
    _need(mism, 'C(hi,7)', comb(hi, 7), t57['c7'])
    _need(mism, 'k5 orbit reps', len(reps5), t57['k5_reps'])
    _need(mism, 'P12 result', claims12['result'], P12_RESULT)
    _need(mism, 'R5 rank5 types', sets['r5_rank_sizes']['5'], claims12['rank5'])
    _need(mism, 'R5 rank6 types', sets['r5_rank_sizes']['6'], claims12['rank6'])
    _need(mism, 'R5 rank7 types', sets['r5_rank_sizes']['7'], claims12['rank7'])
    _need(mism, 'R5 rank7 masks', hi5, claims12['rank7'])
    _need(mism, 'P12 t4 cases', comb(hi5, 4), claims12['t4_cases'])
    _need(mism, 'P12 t5 cases', comb(hi5, 5), claims12['t5_cases'])
    _need(mism, 'P12 t6 cases', comb(hi5, 6), claims12['t6_cases'])
    return mism


def deep(computed, claims13, claims12):
    """Freshly executed search numbers against the stored receipt numbers."""
    mism = []
    t4, t5 = computed['T4'], computed['T5']
    t7, t6, p12 = computed['T7'], computed['T6'], computed['P12']
    cl, t57 = claims13['t4'], claims13['t57']
    _need(mism, 'T4 trials', t4['trials'], cl['trials'])
    if t4['sat'] is not None:
        mism.append('T4 SAT found: %r' % (t4['sat'],))
    _need(mism, 'T5 trials', t5['trials'], t57['k5_trials'])
    if t5['sat'] is not None:
        mism.append('T5 SAT found: %r' % (t5['sat'],))
    _need(mism, 'T7 cases', t7['cases'], t57['c7'])
    _need(mism, 'T7 best full', t7['best_full_covered'], t57['k7_best_full'])
    _need(mism, 'T7 best five', t7['best_five_covered'], t57['k7_best_five'])
    _need(mism, 'T6 cases', t6['cases'], t57['c6'])
    _need(mism, 'T6 R5-completable', t6['r5_completable_by_one_low'], t57['k6_r5_open'])
    if t6['full_sat'] is not None:
        mism.append('T6 full SAT found: %r' % (t6['full_sat'],))
    _need(mism, 'P12 t4 cases', p12['t4_cases'], claims12['t4_cases'])
    _need(mism, 'P12 t4 trials', p12['t4_first_low_trials'], claims12['t4_trials'])
    if p12['t4_sat'] is not None:
        mism.append('P12 t4 SAT found: %r' % (p12['t4_sat'],))
    _need(mism, 'P12 t5 cases', p12['t5_cases'], claims12['t5_cases'])
    if p12['t5_sat'] is not None:
        mism.append('P12 t5 SAT found: %r' % (p12['t5_sat'],))
    _need(mism, 'P12 t6 cases', p12['t6_cases'], claims12['t6_cases'])
    _need(mism, 'P12 t6 best covered', p12['t6_best_covered'], claims12['t6_best'])
    if p12['t6_sat'] is not None:
        mism.append('P12 t6 SAT found: %r' % (p12['t6_sat'],))
    return mism
