# Refers to: Self-Duality and Half-Duality, section 21, "Swaps and counters together".

# Swaps and counters together (Self-Duality 21, "Counting results, not diagrams"): distinct positions reached
# within n stars. Signed counters: an integer is (int (sg U V) N): zero (sg o o), positive (sg t f), negative
# (sg f t), its size N counted in s; negating swaps the sign pair, a step is one of a few cases.
# Three places a, b, c with a + b + c = 0: s1 and s2 swap places (crossed mirror pairs); s0 swaps a and c with
# counters, (a, b, c) -> (c - k, b, a + k), one star kind per case of the signs.
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'eng_exec.py')).read())
def compatible(r1, r2):
    if r1[1][0] != r2[1][0]: return False
    if r1[0] is None and r2[0] is None: return True
    return r1[0] is not None and r2[0] is not None and r1[0] != r2[0]
def ground(t): return (not isvar(t)) and all(ground(a) for a in t[1:])
def positions_by_stars(kinds, start, nmax):
    states = set(); frontier = []
    for k, (h, rs) in enumerate(kinds):
        s = unify(h, start, {})
        if s is not None:
            st = (k, start, None); states.add(st); frontier.append((st, s))
    seen = {start}; counts = [1]
    for _ in range(1, nmax):
        nxt = []
        for (k, pos, arr), s in frontier:
            for j, r in enumerate(kinds[k][1]):
                if j == arr: continue
                ri = (r[0], subst(r[1], s))
                for k2, (h2, rs2) in enumerate(kinds):
                    for j2, r2 in enumerate(rs2):
                        if not compatible(ri, r2): continue
                        s2 = unify(ri[1], ren(r2[1], 'n'), {})
                        if s2 is None: continue
                        np_ = subst(ren(h2, 'n'), s2)
                        if not ground(np_): continue
                        st = (k2, np_, j2)
                        if st in states: continue
                        states.add(st); nxt.append((st, unify(h2, np_, {}))); seen.add(np_)
        frontier = nxt; counts.append(len(seen))
    return counts
z, o, t, f = ('z',), ('o',), ('t',), ('f',)
def S(x): return ('s', x)
def sk(k, x):
    for _ in range(k): x = S(x)
    return x
def I(sign, mag): return ('int', ('sg',) + sign, mag)
ZERO = I((o, o), z)
def mk(n): return ZERO if n == 0 else I((t, f) if n > 0 else (f, t), sk(abs(n), z))
def plus_cases(k, v):
    cs = [(ZERO, I((t, f), sk(k, z))), (I((t, f), v), I((t, f), sk(k, v)))]
    for m in range(1, k): cs.append((I((f, t), sk(m, z)), I((t, f), sk(k - m, z))))
    cs.append((I((f, t), sk(k, z)), ZERO))
    cs.append((I((f, t), sk(k, S(v))), I((f, t), S(v))))
    return cs
def flip(x): return x if isvar(x) else ('int', ('sg', x[1][2], x[1][1]), x[2])
def minus_cases(k, v): return [(flip(p), flip(r)) for p, r in plus_cases(k, v)]
def design(k, gens=('s1', 's2', 's0')):
    kinds = []
    for pa, ra in plus_cases(k, 'NA'):
        for pc, rc in minus_cases(k, 'NC'):
            A, B, C = pa, 'B', pc
            rays = []
            if 's1' in gens: rays += [(None, ('r1', ('pos', A, B, C))), (None, ('r1', ('pos', B, A, C)))]
            if 's2' in gens: rays += [(None, ('r2', ('pos', A, B, C))), (None, ('r2', ('pos', A, C, B)))]
            if 's0' in gens:
                img = ('pos', rc, B, ra)
                rays += [(None, ('r0', ('pos', A, B, C), img)), (None, ('r0', img, ('pos', A, B, C)))]
            kinds.append((('here', ('pos', A, B, C)), rays))
    return kinds
def start(a, b, c): return ('here', ('pos', mk(a), mk(b), mk(c)))
for label, k, st in (('inside a triangle, (-1, 0, 1), s0 steps 3', 3, (-1, 0, 1)),
                     ('corner, (0, 0, 0), s0 steps 1', 1, (0, 0, 0))):
    for gens in (('s1', 's2'), ('s1', 's0'), ('s2', 's0'), ('s0',), ('s1', 's2', 's0')):
        print(label, '|', ' '.join(gens), '|', positions_by_stars(design(k, gens), start(*st), 13))
