"""Low-rank coverage masks with per-row support bitsets (deep rank-7 checks).

A coverage mask lists the sources a word separates.  The low set (rank 5/6
masks) is indexed 0..n-1; support[r] is the bitset of low indices covering
source row r.  A residual source set is coverable by one low word iff the
intersection of the support bitsets over its rows is non-empty.
"""


class Universe:
    """Low-rank masks, per-row support bitsets and their sizes."""

    def __init__(self, low, full):
        self.low = low
        self.full = full
        self.support = [0] * full.bit_length()
        for j, mask in enumerate(low):
            x = mask
            while x:
                b = x & -x
                self.support[b.bit_length() - 1] |= 1 << j
                x -= b
        self.size = [s.bit_count() for s in self.support]
        self.all = (1 << len(low)) - 1

    def rarest(self, mask):
        """Support bitset of the row of mask with the fewest covering low words."""
        best, best_size = 0, 1 << 60
        x = mask
        while x:
            b = x & -x
            r = b.bit_length() - 1
            if self.size[r] < best_size:
                best_size = self.size[r]
                best = self.support[r]
            x -= b
        return best

    def one_cover(self, rem):
        """Index of a low word covering every row of rem, or None."""
        poss = self.all
        x = rem
        while x and poss:
            b = x & -x
            poss &= self.support[b.bit_length() - 1]
            x -= b
        return (poss & -poss).bit_length() - 1 if poss else None

    def pair_cover(self, rem):
        """(j, k) with low[j] | low[k] covering rem, or None."""
        first = self.rarest(rem)
        while first:
            b = first & -first
            j = b.bit_length() - 1
            first -= b
            rest = rem & ~self.low[j]
            if not rest:
                return j, 0 if j != 0 else 1
            k = self.one_cover(rest)
            if k is not None:
                return j, k
        return None
