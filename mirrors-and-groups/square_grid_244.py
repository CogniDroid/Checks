# Refers to: The Triangle Grid, section 3 (which tests tell the two readings apart; the square grid as a
# further case); Self-Duality and Half-Duality, section 21, "Swaps and counters together".
# The square grid (2,4,4): two places (a, b) of signed counters. s1 swaps a and b (crossed mirror pair),
# s2 negates b (swaps its sign pair), s0 sends a to k - a; one star kind per case of a and sign of b,
# each carrying every mirror.
# Start inside an alcove, (2, 1) with k = 5 (0 < b < a < k/2), so positions are group elements.
# Predicted: positions within n stars = elements of length < n, from Bott's formula
# (1+t)(1+t+t^2+t^3) / ((1-t)(1-t^3)); leaving out a mirror: 8, 8 and 4 (finite dihedral groups).
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': os.path.join(HERE, 'swaps_counters.py')}
src = open(ns['__file__']).read().split("for label, k, st in")[0]
exec(src, ns)
I, mk, plus_cases, flip, positions_by_stars = ns['I'], ns['mk'], ns['plus_cases'], ns['flip'], ns['positions_by_stars']

def design(k, gens=('s1', 's2', 's0')):
    # one star kind for each case of a (for s0) and each sign pair of b (for s2); every kind carries
    # the rays of every mirror in gens, so any mirror can follow any other
    kinds = []
    for pa, ra in plus_cases(k, 'NA'):
        A = flip(pa)                       # a = -p, so k - a = p + k = ra
        for sg in ((('o',), ('o',)), (('t',), ('f',)), (('f',), ('t',))):
            B = ('int', ('sg',) + sg, 'NB')
            Bn = ('int', ('sg', sg[1], sg[0]), 'NB')
            here = ('pos', A, B)
            rays = []
            if 's1' in gens: rays += [(None, ('r1', here)), (None, ('r1', ('pos', B, A)))]
            if 's2' in gens: rays += [(None, ('r2', here)), (None, ('r2', ('pos', A, Bn)))]
            if 's0' in gens:
                img = ('pos', ra, B)
                rays += [(None, ('r0', here, img)), (None, ('r0', img, here))]
            kinds.append((('here', here), rays))
    return kinds

def group_growth(k, start, gens, nmax):
    def act(g, p):
        a, b = p
        return {'s1': (b, a), 's2': (a, -b), 's0': (k - a, b)}[g]
    seen = {start}; frontier = [start]; counts = [1]
    for _ in range(1, nmax):
        nxt = []
        for p in frontier:
            for g in gens:
                q = act(g, p)
                if q not in seen: seen.add(q); nxt.append(q)
        frontier = nxt; counts.append(len(seen))
    return counts

def bott(nmax):
    num = [1, 2, 2, 2, 1]                       # (1+t)(1+t+t^2+t^3)
    den = [0] * nmax                            # 1/((1-t)(1-t^3)) coefficients
    for i in range(nmax):
        den[i] = sum(1 for j in range(0, i + 1, 3))
    c = [sum(num[j] * den[i - j] for j in range(len(num)) if i - j >= 0) for i in range(nmax)]
    cum = []; s = 0
    for x in c: s += x; cum.append(s)
    return cum

if __name__ == '__main__':
    N = 13; k = 5; st = (2, 1)
    start = ('here', ('pos', mk(st[0]), mk(st[1])))
    print('Bott, cumulative by word length:', bott(N))
    for gens in (('s1', 's2', 's0'), ('s1', 's2'), ('s1', 's0'), ('s2', 's0')):
        print(' '.join(gens), '| group:', group_growth(k, st, gens, N),
              '| stars:', positions_by_stars(design(k, gens), start, N))
