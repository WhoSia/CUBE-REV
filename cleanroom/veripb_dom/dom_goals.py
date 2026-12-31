"""Proof goals of one VeriPB 3.0 dominance (dom) step for column dominance.

Database: rows 1..R carry the row (pair) constraints  sum_{c covers A} x_c >= 1;
ID R+1 is the cardinality bound K:  sum_c ~x_c >= n - k.  The derived constraint
is C = ~x_t >= 1 (i.e. x_t = 0); its negation ~C = (x_t >= 1) gets ID R+2.

Order O(u, v):  w1*u1 + w2*u2 <= w1*v1 + w2*v2  on z = (x_t, x_t') with
w1 = 2 > w2 = 1 (linear, hence a preorder).  Objective f = sum_c x_c.
"""
import pb

W1, W2 = 2, 1


def build_db(inst, k, hood=None):
    """Core constraint database {id: (terms, deg)}; returns (db, k_id, nr)."""
    nr, nc = len(inst['rows']), len(inst['cols'])
    if hood is None:
        import hs_instance
        hood = hs_instance.row_neighbourhoods(inst)
    db = {}
    for r in range(nr):
        terms = {}
        x = hood[r]
        while x:
            low = x & -x
            terms[(low.bit_length() - 1, 1)] = 1
            x ^= low
        db[r + 1] = (terms, 1)
    db[nr + 1] = ({(c, -1): 1 for c in range(nc)}, nc - k)
    return db, nr + 1, nr


def derived_c(t):
    """C = ~x_t >= 1 and its negation ~C = x_t >= 1."""
    c = ({(t, -1): 1}, 1)
    return c, pb.negate(c)


def eval_order(z, sigma, left_is_sig, right_is_sig):
    """Constraint O(z_left, z_right) on x-variables (side given as z or z|sigma)."""
    terms, deg = {}, W1 + W2
    for slot, sign, w in ((0, -1, W1), (1, -1, W2), (2, 1, W1), (3, 1, W2)):
        i = slot if slot < 2 else slot - 2
        is_sig = left_is_sig if slot < 2 else right_is_sig
        var = z[i]
        if is_sig and var in sigma:
            true = (sigma[var] == 0) if sign == -1 else (sigma[var] == 1)
            if true:
                deg -= w
        else:
            terms[(var, sign)] = terms.get((var, sign), 0) + w
    return pb.make(terms, deg)


def objective_goal(sigma):
    """f|sigma <= f for f = sum_c x_c:  sum_{c in dom(sigma)} x_c >= sum sigma."""
    return ({(c, 1): 1 for c in sigma}, sum(sigma.values()))


def goal_for(label_id, db, z, sigma, k_id):
    """Proof goal constraint for a label ('#1', '#3' or an integer database ID)."""
    if label_id == '#1':
        return eval_order(z, sigma, True, False)
    if label_id == '#3':
        return objective_goal(sigma)
    return pb.assign_const(db[label_id], sigma)


def autoproven(d, sigma):
    """Documented autoprove rules used here: D|sigma is a tautology, or sigma
    sets every touched literal of D to true (untouched D is the vacuous case)."""
    if pb.is_tautology(pb.assign_const(d, sigma)):
        return True
    for (v, s) in d[0]:
        if v in sigma:
            if not ((sigma[v] == 1) if s == 1 else (sigma[v] == 0)):
                return False
    return True
