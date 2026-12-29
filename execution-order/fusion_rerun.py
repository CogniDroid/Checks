# Refers to: Before and Together: Execution Order in Stellar Resolution, section 3 (the fusion-order
# tables).
import os

import random, signal, time, json
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'eng_exec.py')).read()

def make_ns(neutral):
    ns = {}
    exec(SRC, ns)
    if neutral:
        unify, ren = ns['unify'], ns['ren']
        def matchable(r1, r2):
            if r1[0] is None and r2[0] is None:
                return unify(ren(r1[1], 'L'), ren(r2[1], 'R'), {}) is not None
            if r1[0] is None or r2[0] is None or r1[0] == r2[0]:
                return False
            return unify(ren(r1[1], 'L'), ren(r2[1], 'R'), {}) is not None
        ns['matchable'] = matchable
    return ns

NS = {False: make_ns(False), True: make_ns(True)}

def closed(res):
    return frozenset(c for c in res if not any(r[:1] in ('+', '-') for r in c))

def run3(ns, parts, maxv):
    """All at once, (A+M) then B, A then (M+B). Returns results, truncation, failed diagrams."""
    A, M, B = parts
    ex, asc = ns['execute'], ns['as_constellation']
    out = []
    r, t = ex(A + M + B, maxv); out.append((r, t, ex.fails))
    r1, t1 = ex(A + M, maxv); f1 = ex.fails
    r, t = ex(asc(r1) + B, maxv); out.append((r, t or t1, f1 + ex.fails))
    r2, t2 = ex(M + B, maxv); f2 = ex.fails
    r, t = ex(A + asc(r2), maxv); out.append((r, t or t2, f2 + ex.fails))
    return out

def competition(ns, parts):
    rays = [(k, st, j, ray) for k, C in enumerate(parts) for st in C for j, ray in enumerate(st)]
    m = ns['matchable']
    kinds = set()
    for (k, st, j, ray) in rays:
        partners = [k2 for (k2, st2, j2, ray2) in rays if m(ray, ray2)]
        sides = set(partners)
        others = sides - {k}
        if len(others) == 2:
            kinds.add('across')
        elif k in sides and others:
            kinds.add('with own copies only')
        elif len(partners) >= 2:
            kinds.add('other ray with two partners')
    for name in ('across', 'with own copies only', 'other ray with two partners'):
        if name in kinds:
            return name
    return 'none'

class Slow(Exception):
    pass

def _alarm(s, f):
    raise Slow()

def with_limit(fn, limit, *a):
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(limit)
    try:
        return fn(*a)
    except Slow:
        return 'too slow'
    finally:
        signal.alarm(0)

def gen_case(rng, p_neutral=1/3):
    pol_args = ['X', 'Y', ('f', 'X'), ('a',), ('b',)]
    neu_args = ['X', 'Y', ('a',)]
    parts = []
    for _ in range(3):
        st = []
        for _ in range(rng.choice([1, 2, 3])):
            if rng.random() < p_neutral:
                st.append((None, ('out', rng.choice(neu_args))))
            else:
                st.append((rng.choice(['+', '-']), (rng.choice(['p', 'q']), rng.choice(pol_args))))
        parts.append([st])
    return parts


def _settle_core(parts, neutral):
    ns = NS[neutral]
    by = {}
    for mv in (4, 5, 6):
        by[mv] = run3(ns, parts, mv)
    return by

def settle(args):
    parts, neutral, limit = args
    t0 = time.time()
    by = with_limit(_settle_core, limit, parts, neutral)
    if by == 'too slow':
        return {'status': 'too slow', 'secs': time.time() - t0}
    settled = all(set(by[4][o][0]) == set(by[5][o][0]) == set(by[6][o][0]) for o in range(3))
    res6 = [by[6][o][0] for o in range(3)]
    return {
        'status': 'settled' if settled else 'not settled',
        'fails6': [by[6][o][2] for o in range(3)],
        'fails_any': any(by[mv][o][2] > 0 for mv in (4, 5, 6) for o in range(3)),
        'plain_dict_same': res6[0] == res6[1] == res6[2],
        'plain_keys_same': set(res6[0]) == set(res6[1]) == set(res6[2]),
        'verdict_same': closed(res6[0]) == closed(res6[1]) == closed(res6[2]),
        'secs': time.time() - t0,
    }

def judge4(args):
    """Run the three orders at four stars only."""
    parts, neutral, limit = args
    t0 = time.time()
    out = with_limit(run3, limit, NS[neutral], parts, 4)
    if out == 'too slow':
        return {'status': 'too slow', 'secs': time.time() - t0}
    trunc = any(o[1] for o in out)
    res = [o[0] for o in out]
    return {
        'status': 'grows' if trunc else 'judged',
        'fails': [o[2] for o in out],
        'plain_dict_same': res[0] == res[1] == res[2],
        'plain_keys_same': set(res[0]) == set(res[1]) == set(res[2]),
        'verdict_same': closed(res[0]) == closed(res[1]) == closed(res[2]),
        'closed_exists': len(closed(res[0])) > 0,
        'secs': time.time() - t0,
    }
