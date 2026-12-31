"""Independent checker for one VeriPB 3.0 dominance (dom) step on column dominance.

The step is (t, tp, sigma, script): script = list of (goal label, [pol lines]).
Goals are rebuilt from the instance data only.  Checked obligations (VeriPB 3.0
documentation, sec. 5.4.2, order without specification):

  (5.6a)  DB + {~C} |- C|sigma, O(z|sigma, z), {f|sigma <= f}
  (5.6b)  DB + {~C} + O(z, z|sigma) |- bottom

A block is accepted when its last derived constraint is contradictory or implies
the goal (goal + negation contradictory).  Core goals D|sigma may be skipped
only by the documented autoprove rules (dom_goals.autoproven).
"""
import dom_goals as G
import pb
import pol_run


def check_step(inst, k, t, tp, sigma, script, hood=None):
    db, k_id, nr = G.build_db(inst, k, hood)
    _c, negc = G.derived_c(t)
    z = (t, tp)
    negc_id = nr + 2
    base = dict(db)
    base[negc_id] = negc
    maxid = negc_id
    seen, explicit, failures = {}, [], []
    for label, lines in script:
        if label in seen:
            failures.append((label, 'duplicate goal block'))
            continue
        seen[label] = True
        if label == '#2':                      # negated-order goal: assumptions -> bottom
            assump, goal = G.eval_order(z, sigma, False, True), None
        elif label == '#1' or label == '#3' or label == k_id:
            goal = G.goal_for(label, db, z, sigma, k_id)
            assump = pb.negate(goal)
        elif isinstance(label, int) and label in db:
            goal = pb.assign_const(db[label], sigma)
            assump = pb.negate(goal)
        else:
            failures.append((label, 'unknown goal label'))
            continue
        maxid += 1
        cur = dict(base)
        cur[maxid] = assump
        res = None
        try:
            for line in lines:
                res = pol_run.run_pol(line, cur, maxid)
                maxid += 1
                cur[maxid] = res
        except Exception as exc:  # noqa: BLE001
            failures.append((label, 'pol error: %s' % exc))
            continue
        ok = pb.is_contradiction(res) if goal is None else (
            pb.is_contradiction(res) or pb.implies(res, goal))
        explicit.append((label, ok))
        if not ok:
            failures.append((label, 'last constraint does not yield the goal'))
    autoproven = 0
    for did in sorted(db):
        if did in seen:
            continue
        if G.autoproven(db[did], sigma):
            autoproven += 1
        else:
            failures.append((did, 'D|sigma not autoproven and no proof block'))
    for must in ('#1', '#2', '#3', k_id):
        if must not in seen:
            failures.append((must, 'goal block missing'))
    return {'ok': not failures, 'autoproven': autoproven, 'explicit': explicit,
            'n_failures': len(failures), 'failures': failures[:12]}
