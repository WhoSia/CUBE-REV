"""Clean-room corner-piece transducer (URF corner: 8 slots x 3 twists).

Derived only from the 3x3 sticker geometry in cube_model.py; no table or
code from scripts/cuberev-019/** is used.  A state is 3*slot + twist (24
states); the readout is the twist digit (Kociemba axis convention: 0 when
the U/D colour sits on the U/D axis, 1 on the R/L axis, 2 on the F/B axis).
The 8-state corner model keeps the eight twist=0 initial states.
"""
from collections import deque
from itertools import product

import cube_model as cm

CORNER_SLOTS = list(product((-1, 1), repeat=3))
HOME = (1, 1, 1)


def _tracked_home_corner():
    solved = cm._solved_stickers()
    return tuple((solved[(HOME, n)], HOME, n) for n in cm.FACE_NORMALS.values()
                 if cm._dot(HOME, n) == 1)


def _apply(placement, token):
    face, suf = token[0], token[1:]
    quarter = 1 if suf == '' else (-1 if suf == "'" else 2)
    axis = cm.FACE_NORMALS[face]
    ang = -quarter
    out = []
    for colour, pos, normal in placement:
        if cm._dot(pos, axis) == 1:
            out.append((colour, cm._rot(pos, axis, ang), cm._rot(normal, axis, ang)))
        else:
            out.append((colour, pos, normal))
    return tuple(out)


def _slot_twist(placement):
    pos = placement[0][1]
    assert all(sticker[1] == pos for sticker in placement), 'cubie split'
    slot = CORNER_SLOTS.index(pos)
    ud = [s for s in placement if s[0] in ('U', 'D')]
    assert len(ud) == 1, 'one U/D sticker per corner'
    nx, ny, nz = ud[0][2]
    twist = 0 if ny != 0 else (1 if nx != 0 else 2)
    return slot, twist


def corner_move_maps():
    """Return the 18 actions as 24-state maps 3*slot+twist -> 3*slot'+twist'."""
    start = _tracked_home_corner()
    index = {start: 0}
    queue = deque([start])
    while queue:
        place = queue.popleft()
        for token in cm.ACTIONS:
            nxt = _apply(place, token)
            if nxt not in index:
                index[nxt] = len(index)
                queue.append(nxt)
    assert len(index) == 24, len(index)
    places = [None] * 24
    for place, i in index.items():
        places[i] = place
    labels = [_slot_twist(p) for p in places]
    maps = []
    for token in cm.ACTIONS:
        m = [0] * 24
        for i, place in enumerate(places):
            slot, twist = labels[i]
            dest_slot, dest_twist = labels[index[_apply(place, token)]]
            m[3 * slot + twist] = 3 * dest_slot + dest_twist
        assert sorted(m) == list(range(24)), 'corner move not bijective'
        maps.append(m)
    return maps


def twist0_states():
    return [3 * s for s in range(8)]
