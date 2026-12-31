"""VeriPB 3.0 dominance (dom) step generator for Sep(t) subset Sep(t').

The legal witness is sigma = {x_t -> 0, x_t' -> 1}: it keeps every row of
Sep(t) covered (t' also covers them), so C_A|sigma is a tautology for those
rows; the witness x_t -> 0 alone is NOT legal (rows of Sep(t) lose their only
true literal).  Order O(u, v) = 2*u1 + u2 <= 2*v1 + v2 on z = (x_t, x_t');
objective f = sum_c x_c.

ID layout: rows 1..R, cardinality K = R+1, ~C = R+2 (C = ~x_t >= 1).  Every
proof-goal block then takes one assumption ID and one ID per pol line; blocks
are #1 order, #2 negated order (bottom), #3 f|sigma <= f, R+1 K|sigma.
"""
import dom_goals as G

W1, W2 = G.W1, G.W2


def sigma_full(t, tp):
    return {t: 0, tp: 1}


def sigma_weak(t):
    """The rejected control witness: x_t -> 0 only."""
    return {t: 0}


def script(inst, t, tp, sigma):
    """[(goal label, [pol lines])] for the four non-autoproven goals."""
    nr = len(inst['rows'])
    k_id, negc = nr + 1, nr + 2
    blocks = ['#1', '#2', '#3', k_id]
    out = []
    for i, lab in enumerate(blocks):
        assump = negc + 1 + 2 * i
        if lab == '#1':
            lines = ['%d %d *' % (negc, W1)]
        elif lab == '#2':
            lines = ['%d %d %d * +' % (assump, negc, W1)]
        elif lab == '#3':
            lines = ['%d x%d +' % (negc, tp)]
        else:
            lines = ['%d %d + x%d w' % (k_id, negc, tp)]
        out.append((lab, lines))
    return out


def generate_col_dom_pbp(inst, t, tp, sigma=None):
    """Legal dominance witness step for Sep(t) subset Sep(t'): sigma, script, PBP text."""
    sigma = sigma_full(t, tp) if sigma is None else sigma
    return {'sigma': sigma, 'script': script(inst, t, tp, sigma),
            'text': pbp_text(inst, t, tp, sigma)}


def pbp_text(inst, t, tp, sigma, name=None):
    """PBP fragment (def_order, load_order, dom step with explicit subproof)."""
    name = name or ('dom_w_x%d_x%d' % (t, tp))
    sub = ' '.join('x%d -> %d' % (v, sigma[v]) for v in sorted(sigma))
    L = ['pseudo-Boolean proof version 3.0',
         'def_order %s' % name, 'vars', 'left u1 u2;', 'right v1 v2;', 'end;',
         'def', '-%d u1 %d v1 -%d u2 %d v2 >= 0 ;' % (W1, W1, W2, W2), 'end;',
         'transitivity', 'vars', 'fresh_right w1 w2;', 'end;', 'proof',
         'proofgoal #1;', 'pol 1 2 +;', 'qed : -1;', 'qed;', 'end;',
         'reflexivity', 'proof', 'proofgoal #1;', 'pol -1 1 *;', 'qed : -1;', 'qed;', 'end;',
         'end;',
         'load_order %s x%d x%d;' % (name, t, tp),
         'dom +1 ~x%d >= 1 : %s : subproof' % (t, sub)]
    for lab, lines in script(inst, t, tp, sigma):
        L.append('proofgoal %s' % lab)
        L.extend('pol %s;' % ln for ln in lines)
        L.append('qed %s : -1;' % lab)
    L += ['qed [dom];', 'end pseudo-Boolean proof;']
    return '\n'.join(L) + '\n'
