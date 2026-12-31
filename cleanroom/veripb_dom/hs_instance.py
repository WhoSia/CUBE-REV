"""Clean-room hitting-set instance for the VeriPB dominance witness study.

Rows    r_0 .. r_1191 : the frozen 1,192 source family (cube_model.basis_masks()).
Columns x_0 .. x_{n-1}: distinct coverage types of the 18^4 length-4 HTM words.
        Sep(c) = bitmask over rows separated by the observation partition of c.

The edge12 transducer, the row family and the partitions are all re-derived from
the sticker geometry in ../mstar_horizon/cube_model.py (clean room; no 0.19
table or script is read).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'mstar_horizon'))
import cube_model as cm  # noqa: E402

L_DEFAULT = 4


def partitions(L=L_DEFAULT):
    """Distinct observation partitions of the 12 flip-0 states over 18^L words."""
    moves = cm.derive_moves()
    init = tuple(2 * i for i in range(12))
    front = [(init, (0,) * 12)]
    for step in range(L):
        nxt = []
        for st, code in front:
            for m in moves:
                st2 = tuple(m[s] for s in st)
                code2 = tuple(c | ((s2 & 1) << step) for c, s2 in zip(code, st2))
                nxt.append((st2, code2))
        front = nxt
    parts = {}
    for _st, code in front:
        blocks = {}
        for p, c in enumerate(code):
            blocks[c] = blocks.get(c, 0) | (1 << p)
        key = tuple(sorted(blocks.values()))
        parts.setdefault(key, code)
    return parts


def coverage(blocks, bases_masks):
    """Rows separated by the partition: bit i set iff bases_masks[i] meets every block <= 1."""
    out = 0
    for i, m in enumerate(bases_masks):
        ok = True
        for b in blocks:
            z = b & m
            if z & (z - 1):
                ok = False
                break
        if ok:
            out |= 1 << i
    return out


def build(L=L_DEFAULT):
    """Return dict rows (1,192 masks), cols (Sep bitmasks) and col_blocks (partition)."""
    bases = cm.basis_masks()
    parts = partitions(L)
    cols, col_blocks = {}, []
    for key in sorted(parts):
        cov = coverage(key, bases)
        if cov in cols:
            continue
        cols[cov] = len(col_blocks)
        col_blocks.append(key)
    seq = [0] * len(col_blocks)
    for cov, j in cols.items():
        seq[j] = cov
    return {'rows': bases, 'cols': seq, 'col_blocks': col_blocks,
            'partitions': len(parts), 'L': L}


def row_neighbourhoods(inst):
    """Sep(p): bitmask over columns covering row p."""
    nr = len(inst['rows'])
    hood = [0] * nr
    for j, cov in enumerate(inst['cols']):
        x = cov
        while x:
            low = x & -x
            hood[low.bit_length() - 1] |= 1 << j
            x ^= low
    return hood


if __name__ == '__main__':
    import time
    t0 = time.time()
    inst = build()
    print('partitions', inst['partitions'], 'columns', len(inst['cols']),
          'rows', len(inst['rows']), 'sec', round(time.time() - t0, 1))
