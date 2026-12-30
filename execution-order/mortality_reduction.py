# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "Whether a run ends".
# Whether all the correct diagrams of a constellation run out cannot be decided in general. Reduction (Claude's,
# by hand) from the mortality problem of Turing machines (Hooper 1966: whether a machine halts from every
# configuration, the tape's contents arbitrary, cannot be decided):
#   a configuration is s(L, R): state s, L the cells left of the head, nearest first, R the scanned cell and
#   those to its right, each a nest of one-argument symbols (z for 0, o for 1) ending in the constant e, which
#   stands for blanks without end (0 is the blank). A transition (s, a) -> (b, d, t) becomes the stars
#   [-s(L, a(X)), +t(b(L), X)] when it moves right, and [-s(c(Y), a(X)), +t(Y, c(b(X)))] for each symbol c and
#   [-s(e, a(X)), +t(e, z(b(X)))] when it moves left; a transition reading the blank also reads it from e
#   (X replaced by e).
#   Every star has one ray of each sign, so a connected diagram is a path or a cycle. A path of n stars is
#   correct exactly when some finite configuration runs n steps through those transitions (a solution's
#   remaining variables set to e; the machine is deterministic and the read patterns are disjoint). A correct
#   cycle repeated k times and cut once is a correct path, so cycles need unbounded paths. So the correct
#   diagrams run out exactly when the running time over finite configurations is bounded, which holds exactly
#   when the machine is mortal: a bound for finite configurations bounds all (within n steps only 2n + 1 cells
#   are read), and if no bound exists, Konig's lemma on the windows that run at least n steps gives a
#   configuration that runs for ever.
# Predictions, written before the run (paths of up to 8 stars by a search of their own; Eng's engine, the exact
# runs of whether_runs_end.py, cut at 12 occurrences; the machines simulated on every finite tape of up to 8
# cells, head on any cell, any state, cut at 60 steps):
#  T1. M1: q0, q1, q2 each move right writing what they read, into q1, q2, q3; q3 halts. Mortal, at most 3
#      steps. Longest correct path 3 stars, none of 4 to 8, no correct cycle; the engine finishes (finitely many
#      correct diagrams, the largest of 3 occurrences); simulation: at most 3 steps on every tape.
#  T2. M5: q reads 1, writes 0, moves left into p; p reads 0, writes 1, moves right into q; nothing else. A loop
#      in the states, yet mortal, at most 2 steps. Longest correct path 2, none of 3 to 8, no cycle; the engine
#      finishes, largest 2; simulation at most 2.
#  T3. M2: q reads 1, writes 1, moves right, stays q; on 0 it halts. Every finite configuration halts, but not
#      within a bound (a tape of n ones takes n steps), and the tape of ones without end runs for ever. Correct
#      paths of every length 1 to 8, no correct cycle (it would need L = o(L)); the engine is cut at 12;
#      simulation: on tapes of n cells at most n steps, reached (n = 1..8).
#  T4. M3: q moves right into p, p moves left into q, both writing what they read. Every configuration comes
#      back after two steps. Correct paths of every length 1 to 8, correct cycles of lengths 2, 4, 6, 8 and none
#      of odd length; the engine is cut at 12; simulation: some configuration runs past 60 steps.
#  T5. In T1 and T2 the longest correct path equals the longest simulated run (3 and 2); in T3 both grow with
#      the size allowed.
# Outcome (first run): T1 to T5 held; the search's path counts equal the engine's sizes (M1 9, 14, 15; M5 5, 3).
# Added after the first run, before the second: pieces. Doubling the states (s0, s1, every step into the other
# parity) keeps mortality. Let P hold the stars that read a state of parity 0 and Q the others: inside P no
# star's output meets another's input, so each piece alone has only its single stars, and together they are
# the doubled machine. So whether two pieces that each run out stay finite together cannot be decided either.
#  T6. M5 and M2 doubled: each piece alone, the engine finishes with only single stars; together, M5 doubled
#      finishes with largest 2 and its longest correct path is 2; M2 doubled is cut at 12 and has correct paths
#      of every length 1 to 8.
# Outcome (second run): T1 to T6 held.
# Added after the second run, before the third: Hooper's machines may also leave the head in place (N). Such a
# transition becomes [-s(L, a(X)), +t(L, b(X))] (and from e when it reads the blank); nothing else changes.
#  T7. M6: q on 0 writes 1, stays, into p; p on 1 moves right into q: runs for ever on the blank tape. Paths of
#      every length 1 to 8, no cycle, engine cut, simulation past 60. M7: q on 0 writes 1, stays, into p; p on
#      1 writes 0, stays, into q: comes back after two steps; cycles of lengths 2, 4, 6, 8 only, engine cut,
#      simulation past 60. M8: q on 0 writes 1, stays, into p; p on 0 moves right into q: mortal, at most 2
#      steps; longest correct path 2, no cycle, engine finite with largest 2, simulation at most 2 on every tape.
# Outcome (third run): T1 to T7 held.
# Writes results/mortality_reduction.txt. Seconds.
import os, itertools, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('whether_runs_end', os.path.join(HERE, 'whether_runs_end.py'))
wre = importlib.util.module_from_spec(spec); spec.loader.exec_module(wre)
out = []; ok = {k: True for k in range(1, 6)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL T%d: %s' % (k, m))
E = ('e',); SYM = {0: 'z', 1: 'o'}
def R(s, h, *a): return (s, (h,) + tuple(a))
def stars(delta):
    """delta: {(state, read): (write, 'L' or 'R', next)}; returns the constellation."""
    PHI = []
    for (s, a), (b, d, t) in sorted(delta.items()):
        A, B = SYM[a], SYM[b]
        reads = [(A, (A, 'X'), 'X')] + ([('e', E, E)] if a == 0 else [])
        for _, rpat, rest in reads:
            if d == 'N':
                PHI.append([R('-', s, 'L', rpat), R('+', t, 'L', (B, rest))])
            elif d == 'R':
                PHI.append([R('-', s, 'L', rpat), R('+', t, (B, 'L'), rest)])
            else:
                for c in ('z', 'o'):
                    PHI.append([R('-', s, (c, 'Y'), rpat), R('+', t, 'Y', (c, (B, rest)))])
                PHI.append([R('-', s, E, rpat), R('+', t, E, ('z', (B, rest)))])
    return PHI
# a unifier of its own, with the occur-check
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
def rn(t, k): return '%s_%d' % (t, k) if isv(t) else (t[0],) + tuple(rn(x, k) for x in t[1:])
def paths_and_cycles(PHI, N):
    paths = {n: 0 for n in range(1, N + 1)}; cycles = {n: 0 for n in range(1, N + 1)}
    def ext(seq, s):
        n = len(seq); paths[n] += 1
        first_in = rn(PHI[seq[0]][0][1], 0); last_out = rn(PHI[seq[-1]][1][1], n - 1)
        if uni(last_out, first_in, s) is not None: cycles[n] += 1
        if n == N: return
        for j in range(len(PHI)):
            s2 = uni(last_out, rn(PHI[j][0][1], n), s)
            if s2 is not None: ext(seq + [j], s2)
    for i in range(len(PHI)): ext([i], {})
    return paths, cycles   # cycles counted once per starting star and direction of reading
def simulate(delta, states, n, cap=60):
    best = 0
    for tape in itertools.product((0, 1), repeat=n):
        for h in range(n):
            for q in states:
                T = dict(enumerate(tape)); pos, st, k = h, q, 0
                while k <= cap and (st, T.get(pos, 0)) in delta:
                    b, d, t = delta[(st, T.get(pos, 0))]; T[pos] = b
                    pos += {'R': 1, 'L': -1, 'N': 0}[d]; st = t; k += 1
                best = max(best, k)
    return best
M = {
  'M1': ({('q0', a): (a, 'R', 'q1') for a in (0, 1)} | {('q1', a): (a, 'R', 'q2') for a in (0, 1)}
         | {('q2', a): (a, 'R', 'q3') for a in (0, 1)}, ['q0', 'q1', 'q2', 'q3']),
  'M5': ({('q', 1): (0, 'L', 'p'), ('p', 0): (1, 'R', 'q')}, ['q', 'p']),
  'M2': ({('q', 1): (1, 'R', 'q')}, ['q']),
  'M3': ({('q', a): (a, 'R', 'p') for a in (0, 1)} | {('p', a): (a, 'L', 'q') for a in (0, 1)}, ['q', 'p'])}
res = {}
for name, (delta, states) in M.items():
    PHI = stars(delta)
    paths, cycles = paths_and_cycles(PHI, 8)
    ex = wre.exact(PHI, cap=12)
    sim = [simulate(delta, states, n) for n in range(1, 9)]
    longest = max([n for n in paths if paths[n]], default=0)
    res[name] = (paths, cycles, ex, sim, longest)
    line('%s: %d stars; correct paths by length %s; closing into cycles %s' % (name, len(PHI), paths, cycles))
    line('    engine (exact, cut at 12): %s' % ('cut' if ex is None else 'finite, sizes %s' % ex[0]))
    line('    simulation, tapes of 1..8 cells: longest run %s' % sim)
def finite_with(r, L):
    paths, cycles, ex, sim, longest = r
    return (longest == L and not any(cycles.values()) and ex is not None and max(ex[0]) == L
            and all(x == L for x in sim[L - 1:]) and max(sim) == L)
if not finite_with(res['M1'], 3): fail(1, 'M1')
if not finite_with(res['M5'], 2): fail(2, 'M5')
p, c, ex, sim, lg = res['M2']
if not (all(p[n] for n in range(1, 9)) and not any(c.values()) and ex is None and sim == list(range(1, 9))):
    fail(3, 'M2')
p, c, ex, sim, lg = res['M3']
if not (all(p[n] for n in range(1, 9)) and all(bool(c[n]) == (n % 2 == 0) for n in range(1, 9)) and ex is None
        and max(sim) > 60): fail(4, 'M3')
if not (res['M1'][4] == max(res['M1'][3]) == 3 and res['M5'][4] == max(res['M5'][3]) == 2
        and res['M2'][4] == 8 and res['M2'][3][-1] == 8): fail(5, 'T5')
ok[6] = True
def doubled(delta):
    return {((s + '0') if i == 0 else (s + '1'), a): (b, d, (t + '1') if i == 0 else (t + '0'))
            for (s, a), (b, d, t) in delta.items() for i in (0, 1)}
for name, want in (('M5', 2), ('M2', None)):
    D = doubled(M[name][0])
    P = stars({k: v for k, v in D.items() if k[0].endswith('0')})
    Q = stars({k: v for k, v in D.items() if k[0].endswith('1')})
    eP, eQ, eW = wre.exact(P, cap=12), wre.exact(Q, cap=12), wre.exact(P + Q, cap=12)
    paths, cycles = paths_and_cycles(P + Q, 8)
    line('%s doubled: pieces of %d and %d stars, alone %s and %s; together %s; correct paths %s'
         % (name, len(P), len(Q), eP and eP[0], eQ and eQ[0], 'cut' if eW is None else eW[0], paths))
    alone = eP is not None and eQ is not None and eP[0] == {1: len(P)} and eQ[0] == {1: len(Q)}
    if want is None: good = alone and eW is None and all(paths[n] for n in range(1, 9))
    else: good = alone and eW is not None and max(eW[0]) == want and max(n for n in paths if paths[n]) == want
    if not good: fail(6, name)
ok[7] = True
M7s = {'M6': ({('q', 0): (1, 'N', 'p'), ('p', 1): (1, 'R', 'q')}, ['q', 'p']),
       'M7': ({('q', 0): (1, 'N', 'p'), ('p', 1): (0, 'N', 'q')}, ['q', 'p']),
       'M8': ({('q', 0): (1, 'N', 'p'), ('p', 0): (0, 'R', 'q')}, ['q', 'p'])}
for name, (delta, states) in M7s.items():
    PHI = stars(delta)
    paths, cycles = paths_and_cycles(PHI, 8)
    ex = wre.exact(PHI, cap=12)
    sim = [simulate(delta, states, n) for n in range(1, 9)]
    res[name] = (paths, cycles, ex, sim, max([n for n in paths if paths[n]], default=0))
    line('%s: %d stars; correct paths by length %s; closing into cycles %s' % (name, len(PHI), paths, cycles))
    line('    engine (exact, cut at 12): %s' % ('cut' if ex is None else 'finite, sizes %s' % ex[0]))
    line('    simulation, tapes of 1..8 cells: longest run %s' % sim)
p, c, ex, sim, lg = res['M6']
if not (all(p[n] for n in range(1, 9)) and not any(c.values()) and ex is None and max(sim) > 60): fail(7, 'M6')
p, c, ex, sim, lg = res['M7']
if not (all(p[n] for n in range(1, 9)) and all(bool(c[n]) == (n % 2 == 0) for n in range(1, 9)) and ex is None
        and max(sim) > 60): fail(7, 'M7')
if not finite_with(res['M8'], 2): fail(7, 'M8')
line()
for k in sorted(ok): line('T%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'mortality_reduction.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')
