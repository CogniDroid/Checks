# Refers to: Finite and Infinite: Rules, Games and the Self, section 17, "Where the self ends", "Dependent
# immortality".
# The reading: a part that could last for ever lasts only as long as the parts it is bundled with allow.
# Exact form (Claude's, by hand), with the machines of ../execution-order/mortality_reduction.py read as stars
# (one ray of each sign; a correct path of n stars is a run of n steps):
#  - Side by side: two parts as one constellation, no star shared. Adding stars only adds correct diagrams, so
#    a part that never runs out of correct diagrams still never does: a neighbour cannot drag it down.
#  - Bundled: every star of the bundle is one star of each part fused, [-s|u(a, c), +t|v(b, d)] for [-s(a),
#    +t(b)] and [-u(c), +v(d)], the second part's variables renamed apart. Each step then needs a step of both.
#    The equations of a bundled path split into those of its two projections, so a bundled path of n stars is
#    correct exactly when both projections are: the counts multiply, and the bundle's longest correct path is
#    the shorter of the parts'. So the bundle's correct diagrams run out as soon as one part's do, and it can
#    run for ever only if every part can. Where it stops, the stop lies in the part that cannot go on.
# Predictions, written before the run (paths of up to 8 stars by a search of their own; Eng's engine as in
# whether_runs_end.py, cut at 12 occurrences):
#  D1. M3 (comes back to itself every two steps: correct cycles, never runs out) bundled with M1 (halts within
#      three steps): correct paths 12*9 = 108, 16*14 = 224, 16*15 = 240, then none of 4 to 8 stars; no correct
#      cycle; the engine finishes with exactly these sizes. Every correct bundled path of 3 stars ends because
#      of M1: its M3 projection has a correct continuation in M3, its M1 projection none.
#  D2. M3 and M1 side by side: correct cycles of lengths 2, 4, 6, 8 (M3's) remain; the engine is cut at 12.
#  D3. M3 bundled with M2 (halts on every finite tape, but not within a bound; runs for ever on the tape of ones
#      without end): correct paths 12, 16, 16, ... of every length 1 to 8, no correct cycle, the engine cut:
#      a part that is mortal only on finite tapes does not make the bundle run out.
#  D4. M3 bundled with M7 (also comes back after two steps, in place): correct paths 36, 48, 48, ..., cycles of
#      lengths 2, 4, 6, 8: two parts that last bundle into one that lasts.
#  D5. M1 bundled with M5 (halts within two steps): correct paths 45, 42, then none: the shorter-lived part sets
#      the length when both are mortal.
# Outcome (first run): D1 to D5 held; side by side the counts add (21, 30, 31, 16, ...), bundled they multiply.
# Added after the first run, before the second: the other way (Dries's example of a horcrux, a piece kept apart
# that keeps its maker going). Side by side with no link between the parts, the longest correct path is the
# longer of the parts': the whole runs out only when every part has.
#  D6. M1 and M5 side by side (no predicate in common): correct paths 9 + 5 = 14, 14 + 3 = 17, 15 + 0 = 15, then
#      none; the engine finishes with these sizes; the longest correct path is 3, M1's, not M5's 2.
# Outcome (second run): D1 to D6 held.
# Writes results/bundled_parts.txt. Seconds.
import os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('whether_runs_end', os.path.join(HERE, '..', 'execution-order',
                                                                            'whether_runs_end.py'))
wre = importlib.util.module_from_spec(spec); spec.loader.exec_module(wre)
out = []; ok = {k: True for k in range(1, 6)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL D%d: %s' % (k, m))
E = ('e',); SYM = {0: 'z', 1: 'o'}
def R(s, h, *a): return (s, (h,) + tuple(a))
def stars(delta):   # as in ../execution-order/mortality_reduction.py
    PHI = []
    for (s, a), (b, d, t) in sorted(delta.items()):
        A, B = SYM[a], SYM[b]
        reads = [((A, 'X'), 'X')] + ([(E, E)] if a == 0 else [])
        for rpat, rest in reads:
            if d == 'N': PHI.append([R('-', s, 'L', rpat), R('+', t, 'L', (B, rest))])
            elif d == 'R': PHI.append([R('-', s, 'L', rpat), R('+', t, (B, 'L'), rest)])
            else:
                for c in ('z', 'o'):
                    PHI.append([R('-', s, (c, 'Y'), rpat), R('+', t, 'Y', (c, (B, rest)))])
                PHI.append([R('-', s, E, rpat), R('+', t, E, ('z', (B, rest)))])
    return PHI
def isv(t): return isinstance(t, str)
def wk(t, s):
    while isv(t) and t in s: t = s[t]
    return t
def occ(v, t, s):
    t = wk(t, s)
    return t == v if isv(t) else any(occ(v, x, s) for x in t[1:])
def uni(a, b, s):
    a = wk(a, s); b = wk(b, s)
    if isv(a) and isv(b) and a == b: return s
    if isv(a):
        if occ(a, b, s): return None
        s = dict(s); s[a] = b; return s
    if isv(b): return uni(b, a, s)
    if a[0] != b[0] or len(a) != len(b): return None
    for x, y in zip(a[1:], b[1:]):
        s = uni(x, y, s)
        if s is None: return None
    return s
def rn(t, k): return '%s_%s' % (t, k) if isv(t) else (t[0],) + tuple(rn(x, k) for x in t[1:])
def bundle(PA, PB):
    PHI, pairs = [], []
    for i, (ia, oa) in enumerate(PA):
        for j, (ib, ob) in enumerate(PB):
            ib2, ob2 = rn(ib[1], 'b'), rn(ob[1], 'b')
            PHI.append([('-', (ia[1][0] + '|' + ib2[0],) + ia[1][1:] + ib2[1:]),
                        ('+', (oa[1][0] + '|' + ob2[0],) + oa[1][1:] + ob2[1:])])
            pairs.append((i, j))
    return PHI, pairs
def paths(PHI, N):
    """All correct paths of 1..N stars (sequences of star indices) and the lengths at which they close."""
    found = {n: [] for n in range(1, N + 1)}; cyc = {n: 0 for n in range(1, N + 1)}
    def ext(seq, s):
        n = len(seq); found[n].append(seq)
        last_out = rn(PHI[seq[-1]][1][1], n - 1)
        if uni(last_out, rn(PHI[seq[0]][0][1], 0), s) is not None: cyc[n] += 1
        if n == N: return
        for j in range(len(PHI)):
            s2 = uni(last_out, rn(PHI[j][0][1], n), s)
            if s2 is not None: ext(seq + [j], s2)
    for i in range(len(PHI)): ext([i], {})
    return found, cyc
def correct(PHI, seq):
    s = {}
    for k in range(len(seq) - 1):
        s = uni(rn(PHI[seq[k]][1][1], k), rn(PHI[seq[k + 1]][0][1], k + 1), s)
        if s is None: return False
    return True
def extends(PHI, seq): return any(correct(PHI, seq + [j]) for j in range(len(PHI)))
M = {
  'M1': {('q0', a): (a, 'R', 'q1') for a in (0, 1)} | {('q1', a): (a, 'R', 'q2') for a in (0, 1)}
        | {('q2', a): (a, 'R', 'q3') for a in (0, 1)},
  'M5': {('q', 1): (0, 'L', 'p'), ('p', 0): (1, 'R', 'q')},
  'M2': {('q', 1): (1, 'R', 'q')},
  'M3': {('q', a): (a, 'R', 'p') for a in (0, 1)} | {('p', a): (a, 'L', 'q') for a in (0, 1)},
  'M7': {('q', 0): (1, 'N', 'p'), ('p', 1): (0, 'N', 'q')}}
S = {k: stars(v) for k, v in M.items()}
def counts(found): return [len(found[n]) for n in range(1, 9)]
def report(name, PHI, N=8, engine=True):
    found, cyc = paths(PHI, N)
    ex = wre.exact(PHI, cap=12) if engine else 'not run'
    line('%s: %d stars; correct paths %s; cycles at %s; engine %s' % (name, len(PHI), counts(found),
         [n for n in cyc if cyc[n]], 'cut' if ex is None else (ex if isinstance(ex, str) else ex[0])))
    return found, cyc, ex
# D1
B1, pr = bundle(S['M3'], S['M1'])
f, c, ex = report('M3 bundled with M1', B1)
if not (counts(f) == [108, 224, 240, 0, 0, 0, 0, 0] and not any(c.values()) and ex is not None
        and ex[0] == {1: 108, 2: 224, 3: 240}): fail(1, 'counts')
stop_in_body = all(extends(S['M3'], [pr[k][0] for k in seq]) and not extends(S['M1'], [pr[k][1] for k in seq])
                   for seq in f[3])
line('    every 3-star bundled path: M3 part goes on, M1 part cannot: %s (%d paths)' % (stop_in_body, len(f[3])))
if not stop_in_body: fail(1, 'stop')
# D2
side = S['M3'] + S['M1']
f, c, ex = report('M3 and M1 side by side', side)
if not ([n for n in c if c[n]] == [2, 4, 6, 8] and ex is None): fail(2, 'side by side')
# D3
B3, _ = bundle(S['M3'], S['M2'])
f, c, ex = report('M3 bundled with M2', B3)
if not (counts(f) == [12] + [16] * 7 and not any(c.values()) and ex is None): fail(3, 'M3 x M2')
# D4
B4, _ = bundle(S['M3'], S['M7'])
f, c, ex = report('M3 bundled with M7', B4)
if not (counts(f) == [36] + [48] * 7 and [n for n in c if c[n]] == [2, 4, 6, 8] and ex is None): fail(4, 'M3 x M7')
# D5
B5, _ = bundle(S['M1'], S['M5'])
f, c, ex = report('M1 bundled with M5', B5)
if not (counts(f) == [45, 42, 0, 0, 0, 0, 0, 0] and ex is not None and ex[0] == {1: 45, 2: 42}): fail(5, 'M1 x M5')
ok[6] = True
f, c, ex = report('M1 and M5 side by side', S['M1'] + S['M5'])
if not (counts(f) == [14, 17, 15, 0, 0, 0, 0, 0] and ex is not None and ex[0] == {1: 14, 2: 17, 3: 15}):
    fail(6, 'M1 + M5')
line()
for k in sorted(ok): line('D%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'bundled_parts.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')
