"""Minimal VeriPB pol (reverse Polish) evaluator for the clean-room checker.

Supported operands: constraint IDs (absolute; negative -N means maxId+1-N),
literal axioms x_i / ~x_i.  Supported operations: + (add), * (scale by an
integer literal), w (weaken by removing a variable).  The final stack entry is
the constraint derived by the line.
"""
import re

import pb

_LIT = re.compile(r'^(~?)x(\d+)$')


def run_pol(line, db, maxid):
    """Execute one pol line against db {id: constraint}; return the final constraint."""
    stack = []

    def as_c(x):
        if x[0] == 'c':
            return x[1]
        if x[0] == 'x':
            return pb.lit_axiom(x[1], x[2])
        if x[0] == 'int':
            n = x[1]
            cid = n if n > 0 else maxid + 1 + n
            if cid not in db:
                raise KeyError('unknown constraint id %d' % cid)
            return db[cid]
        raise ValueError('constraint expected, got %r' % (x,))

    for tok in line.split():
        if tok == '+':
            b, a = as_c(stack.pop()), as_c(stack.pop())
            stack.append(('c', pb.add(a, b)))
        elif tok == '*':
            k = stack.pop()
            if k[0] != 'int' or k[1] <= 0:
                raise ValueError('* needs a positive integer')
            stack.append(('c', pb.scale(as_c(stack.pop()), k[1])))
        elif tok == 'w':
            v = stack.pop()
            if v[0] != 'x' or v[2] != 1:
                raise ValueError('w needs a variable name')
            stack.append(('c', pb.weaken(as_c(stack.pop()), v[1])))
        elif tok.isdigit() or (tok.startswith('-') and tok[1:].isdigit()):
            stack.append(('int', int(tok)))
        else:
            m = _LIT.match(tok)
            if not m:
                raise ValueError('bad pol token %r' % tok)
            stack.append(('x', int(m.group(2)), -1 if m.group(1) else 1))
    if len(stack) != 1:
        raise ValueError('pol line leaves %d stack entries' % len(stack))
    return as_c(stack[0])
