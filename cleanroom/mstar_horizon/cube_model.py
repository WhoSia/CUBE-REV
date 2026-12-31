"""Clean-room CUBE-REV mstar horizon: physical UR-edge transducer and frozen source family.

Independent implementation from standard 3x3 cube geometry only (no code copied
from scripts/cuberev-019/**). State = (edge slot p in 0..11, intrinsic flip b in 0..1).

Slot labels follow the physical facelet geometry:
  0 UR  1 UF  2 UL  3 UB  4 DR  5 DF  6 DL  7 DB  8 FR  9 FL 10 BL 11 BR
Face-turn alphabet (HTM, 18 tokens): U,U',U2,R,R',R2,F,F',F2,D,D',D2,L,L',L2,B,B',B2.
"""

FACE_NORMALS = {
    'U': (0, 1, 0), 'D': (0, -1, 0), 'R': (1, 0, 0),
    'L': (-1, 0, 0), 'F': (0, 0, 1), 'B': (0, 0, -1),
}
FACES = 'URFDLB'
SUFFIX = ['', "'", '2']
ACTIONS = [f + s for f in FACES for s in SUFFIX]

# Kociemba-order edge slot coordinates (x right, y up, z front).
EDGE_SLOTS = [
    (1, 1, 0), (0, 1, 1), (-1, 1, 0), (0, 1, -1),
    (1, -1, 0), (0, -1, 1), (-1, -1, 0), (0, -1, -1),
    (1, 0, 1), (-1, 0, 1), (-1, 0, -1), (1, 0, -1),
]


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _rot(v, axis, quarter):
    """Rotate integer vector v about unit axis by quarter*90 degrees (right-hand)."""
    q = quarter % 4
    if q == 0:
        return v
    if q == 2:
        d = _dot(axis, v)
        return (2 * axis[0] * d - v[0], 2 * axis[1] * d - v[1], 2 * axis[2] * d - v[2])
    c = _cross(axis, v)
    d = _dot(axis, v)
    if q == 1:   # +90: v' = axis x v + axis*(axis.v)
        return (c[0] + axis[0] * d, c[1] + axis[1] * d, c[2] + axis[2] * d)
    return (-c[0] + axis[0] * d, -c[1] + axis[1] * d, -c[2] + axis[2] * d)  # -90


def _solved_stickers():
    """Return dict {(pos, normal): color} for a solved cube's 54 stickers."""
    st = {}
    for f, n in FACE_NORMALS.items():
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    p = (x, y, z)
                    # sticker lies on face f if position is on that layer and the
                    # other two coordinates vary over the face grid.
                    if _dot(p, n) == 1 and sum(abs(c) for c in p) >= 1:
                        # exclude positions not on the 3x3 face: dot==1 with
                        # unit-normal means the coordinate along n is 1 and the
                        # remaining two are in {-1,0,1}; cubie positions need
                        # at least one other nonzero coordinate for stickers.
                        if p == n:
                            continue  # face center cubie has this sticker only
                        st[(p, n)] = f
    return st


def _turn(st, face, quarter):
    """Apply a clockwise(quarter=-1 from outside)/counterclockwise layer turn."""
    n = FACE_NORMALS[face]
    # right-hand positive angle is counterclockwise seen from outside, so a
    # clockwise-notation quarter turn is -90 degrees about n.
    ang = -quarter
    out = {}
    for (p, sn), col in st.items():
        if _dot(p, n) == 1:  # cubie on the face layer
            np = _rot(p, n, ang)
            nn = _rot(sn, n, ang)
            out[(np, nn)] = col
        else:
            out[(p, sn)] = col
    return out


_HOME_COLS = None


def _home_colour_pairs():
    global _HOME_COLS
    if _HOME_COLS is None:
        solved = _solved_stickers()
        _HOME_COLS = [
            tuple(sorted(solved[(p, n)] for n in FACE_NORMALS.values() if _dot(p, n) == 1))
            for p in EDGE_SLOTS
        ]
    return _HOME_COLS


def _cubie_edges(st):
    """Extract (ep, eo) in Kociemba convention from a sticker state."""
    col_to_slot = {c: i for i, c in enumerate(_home_colour_pairs())}
    ep = [0] * 12
    eo = [0] * 12
    for dest, p in enumerate(EDGE_SLOTS):
        stickers = []
        for n in FACE_NORMALS.values():
            if _dot(p, n) == 1:
                stickers.append((st[(p, n)], n))  # (colour, current normal)
        key = tuple(sorted(c for c, _ in stickers))
        slot = col_to_slot[key]
        ep[dest] = slot
        # Kociemba edge orientation: the cubie's reference colour (U/D for a
        # U/D-type cubie, F/B for a middle cubie) must sit on the position's
        # reference axis (y for the eight U/D-layer slots, z for FR/FL/BL/BR).
        ud = [(c, n) for c, n in stickers if c in ('U', 'D')]
        axis = 1 if dest < 8 else 2
        ref_normal = ud[0][1] if ud else [n for c, n in stickers if c in ('F', 'B')][0]
        eo[dest] = 0 if ref_normal[axis] != 0 else 1
    return ep, eo


def derive_moves():
    """Derive the 18 physical 24-state UR-edge transition maps from geometry."""
    moves = []
    for token in ACTIONS:
        face, suf = token[0], token[1:]
        turn = 1 if suf == '' else (-1 if suf == "'" else 2)
        st = _solved_stickers()
        st = _turn(st, face, turn)
        ep, eo = _cubie_edges(st)
        q = [0] * 24
        for slot in range(12):
            dest = ep.index(slot)
            for bit in (0, 1):
                q[2 * slot + bit] = 2 * dest + (bit ^ eo[dest])
        if len(set(q)) != 24:
            raise AssertionError('non-bijective move map')
        moves.append(tuple(q))
    return moves


def apply_word(word, moves=None):
    """Return the 12 observed orientation histories (LSB = first observation)."""
    moves = moves or derive_moves()
    acts = [ACTIONS.index(tok) for tok in word.split()]
    state = [2 * i for i in range(12)]
    code = [0] * 12
    for i, a in enumerate(acts):
        m = moves[a]
        for p in range(12):
            state[p] = m[state[p]]
            code[p] |= (state[p] & 1) << i
    return code, acts


def basis_masks():
    """The frozen 1,192 source family in the canonical enumeration order."""
    groups = [{1, 5, 8, 9}, {3, 7, 10, 11}, {0, 2, 4, 6}]
    templates = [(0, 2, 3), (2, 0, 3), (1, 2, 2), (2, 1, 2), (2, 2, 1)]
    bases = []

    def visit(k, start=0, mask=0):
        if k == 0:
            counts = [sum(1 for x in g if mask & (1 << x)) for g in groups]
            n = sum(counts)
            ok = (n == 3 or (n == 4 and sum(1 for c in counts if c) >= 2) or
                  (n == 5 and any(all(counts[i] >= t[i] for i in range(3)) for t in templates)))
            if ok:
                bases.append(mask)
            return
        for i in range(start, 13 - k):
            visit(k - 1, i + 1, mask | (1 << i))

    for k in (3, 4, 5):
        visit(k)
    return bases


def coverage_mask(codes, bases):
    """Bit i set iff the word separates source bases[i]."""
    blocks = {}
    for p, c in enumerate(codes):
        blocks[c] = blocks.get(c, 0) | (1 << p)
    blist = list(blocks.values())
    out = 0
    for i, m in enumerate(bases):
        ok = True
        for b in blist:
            z = b & m
            if z & (z - 1):
                ok = False
                break
        if ok:
            out |= 1 << i
    return out


def incidence_symmetries():
    """The 16 signed-coordinate source-incidence automorphisms on the 12 slots."""
    perms = []
    for swap in (0, 1):
        for s1 in (1, -1):
            for s2 in (1, -1):
                for s3 in (1, -1):
                    p = []
                    for (x, y, z) in EDGE_SLOTS:
                        q = (s1 * x, s2 * y, s3 * z) if swap == 0 else (s1 * y, s2 * x, s3 * z)
                        p.append(EDGE_SLOTS.index(q))
                    perms.append(p)
    return perms


def pair_bit(i, j):
    a, b = (i, j) if i < j else (j, i)
    start = 0 if a == 0 else 11 * a - (a * (a - 1)) // 2
    return 1 << (start + (b - a - 1))


def permute_pair_mask(b, perm):
    out = 0
    for i in range(12):
        for j in range(i + 1, 12):
            if b & pair_bit(i, j):
                out |= pair_bit(perm[i], perm[j])
    return out


def blocks_from_pair_mask(b):
    """Partition blocks (12-bit masks) from a 66-bit collision-pair mask."""
    parent = list(range(12))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(12):
        for j in range(i + 1, 12):
            if b & pair_bit(i, j):
                a, c = find(i), find(j)
                if a != c:
                    parent[a] = c
    comp = {}
    for i in range(12):
        r = find(i)
        comp[r] = comp.get(r, 0) | (1 << i)
    return sorted(comp.values())


def coverage_from_blocks(blocks, bases):
    out = 0
    for i, m in enumerate(bases):
        ok = True
        for blk in blocks:
            z = blk & m
            if z & (z - 1):
                ok = False
                break
        if ok:
            out |= 1 << i
    return out


if __name__ == '__main__':
    mv = derive_moves()
    print('moves', len(mv))
    for i, tok in enumerate(ACTIONS):
        flips = [p for p in range(12) if (mv[i][2 * p] & 1)]
        print(tok, 'flip-slots', flips)
    b = basis_masks()
    print('bases', len(b), {k: sum(1 for m in b if m.bit_count() == k) for k in (3, 4, 5)})
