# Refers to: Self-Duality and Half-Duality, section 18, "Which polarity the result has".
# Which formulas C still tell the two pairs of orders apart with polarity and Laurent's structural rules, copies next to
# each other ("adjacent"), up to two extra copies; the calculus is that of polarized_orders.py, whose functions are used.
# Predictions (written before the first run).
#  D1. It reproduces polarized_orders.py: under each rule, both consensual views 1,572, both other views 1,572, 1,540 in
#      common; so 32 C for the consensual pair only and 32 for the other pair only.
#  D2. Exchanging the parts of every plain connective of C, the directed ones kept (the reading from the other side of
#      the cycle in A Cycle and a Direction), takes the twist rule's sets onto the mirror rule's sets, pair by pair. My
#      argument: it turns every twist drawing into a mirror drawing read backwards, keeps the directed test and Laurent's
#      criterion, and leaves the four contracts as they are, since their connectives are directed.
#  D3. Every C that holds for one pair only has four atoms (Z and its dual among them).
#  D4. Every such C has a positive connective (t or dt) once the shifts are in.
# Outcome (first run): D1 to D4 held.
# Added after the first run, before the second (from reading its lists):
#  D5. Every C that holds for one pair only, under either rule, has one shape: a directed par at the top; B inside a
#      tensor (plain or directed) together with one end of the Z link, the other end in the other part of the top par;
#      A in the second part of the top par for the consensual pair only, in the first part for the other pair only.
#      Not every C of that shape is among them (the two rules' lists differ inside the tensor); how many are is counted.
# Outcome (second run): D1 to D5 held. Of the 1,604 C, 64 have the shape with A after the top par and 64 with A before
# it; under each rule, 32 of each are those that hold for one pair only.
# Writes results/polarized_differ.txt.
import os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('po', os.path.join(HERE, 'polarized_orders.py'))
po = importlib.util.module_from_spec(spec); spec.loader.exec_module(po)
out = []; ok = {}
def line(s=''): out.append(s); print(s, flush=True)
def check(n, c, m=''):
    ok[n] = ok.get(n, True) and bool(c)
    if not c: line('  FAIL %s %s' % (n, m))
SYM = {'t': '⊗', 'dt': '⊗→', 'p': '⅋', 'dp': '⅋→'}
def rd(F):
    if F[0] == 'a': return {'X': 'A', 'Y': 'B', 'Z': 'Z'}[F[1]] + ('⊥' if F[2] == 2 else '')
    if F[0] in ('dn', 'up'):
        s = rd(F[1]); return ('↓' if F[0] == 'dn' else '↑') + s
    return '(%s %s %s)' % (rd(F[1]), SYM[F[0]], rd(F[2]))
def mpl(F):
    """The parts of every plain connective exchanged, directed ones kept."""
    if F[0] == 'a': return F
    if F[0] in ('dn', 'up'): return (F[0], mpl(F[1]))
    c, A, B = F
    return (c, mpl(B), mpl(A)) if c in ('t', 'p') else (c, mpl(A), mpl(B))
def has_pos(F):
    if F[0] == 'a': return False
    if F[0] in ('dn', 'up'): return has_pos(F[1])
    return F[0] in ('t', 'dt') or has_pos(F[1]) or has_pos(F[2])
def atoms(F):
    if F[0] == 'a': return 1
    if F[0] in ('dn', 'up'): return atoms(F[1])
    return atoms(F[1]) + atoms(F[2])
Cs = list(po.all_C()); PC = [po.polarize(C) for C in Cs]; keys = list(po.CONTRACTS)
both = [i for i, C in enumerate(PC) if all(po.prove([po.neg(po.CONTRACTS[k]), C]) for k in keys)]
line('C for which all four views hold without order: %d' % len(both))
RULES = ('twist', 'mirror'); M = [(r, 'adjacent') for r in RULES]
holds = {(k, r): set() for k in keys for r in RULES}; stopped = 0
for i in both:
    for k in keys:
        seq = [po.neg(po.CONTRACTS[k]), PC[i]]
        v, _ = po.verdicts(seq, 1, True, modes=M)
        for r in RULES:
            if v[(r, 'adjacent')]: holds[(k, r)].add(i); continue
            v2 = po.capped(lambda: po.verdicts(seq, 2, True, modes=[(r, 'adjacent')])[0][(r, 'adjacent')], 30)
            if v2 is None: stopped += 1
            elif v2: holds[(k, r)].add(i)
line('searches stopped after 30 s: %d' % stopped)
only = {}
for r in RULES:
    bc = holds[('c1', r)] & holds[('c2', r)]; bo = holds[('n1', r)] & holds[('n2', r)]
    only[(r, 'consensual')] = bc - bo; only[(r, 'other')] = bo - bc
    line('%s: both consensual %d, both other %d, in common %d; consensual only %d, other only %d'
         % (r, len(bc), len(bo), len(bc & bo), len(bc - bo), len(bo - bc)))
    check('D1', len(bc) == len(bo) == 1572 and len(bc & bo) == 1540, r)
    for nm in ('consensual', 'other'):
        line('  %s only:' % nm)
        for j in sorted(only[(r, nm)], key=lambda j: (atoms(Cs[j]), rd(PC[j]))):
            fails = [k for k in keys if j not in holds[(k, r)]]
            line('    %s   (fails: %s)' % (rd(PC[j]), ', '.join(fails)))
cidx = {C: j for j, C in enumerate(Cs)}
for nm in ('consensual', 'other'):
    img = {cidx.get(mpl(Cs[j])) for j in only[('twist', nm)]}
    line('%s only: plain parts exchanged, twist onto mirror %s; the same set under both rules %s'
         % (nm, img == only[('mirror', nm)], only[('twist', nm)] == only[('mirror', nm)]))
    check('D2', img == only[('mirror', nm)], nm)
allonly = set().union(*only.values())
four = sum(atoms(Cs[j]) == 4 for j in allonly); pos = sum(has_pos(PC[j]) for j in allonly)
line('of the %d C that hold for one pair only: with four atoms %d; with a positive connective %d' % (len(allonly), four, pos))
check('D3', four == len(allonly)); check('D4', pos == len(allonly))
def ats(F):
    if F[0] == 'a': return {(F[1], F[2])}
    if F[0] in ('dn', 'up'): return ats(F[1])
    return ats(F[1]) | ats(F[2])
def tensors(F):
    if F[0] == 'a': return []
    if F[0] in ('dn', 'up'): return tensors(F[1])
    return ([F] if F[0] in ('t', 'dt') else []) + tensors(F[1]) + tensors(F[2])
def shape(F, side):
    if F[0] != 'dp': return False
    parts = (ats(F[1]), ats(F[2]))
    if ('X', 0) not in parts[1 if side == 'consensual' else 0]: return False
    for T in tensors(F):
        a = ats(T)
        if ('Y', 0) in a:
            for z, z2 in ((('Z', 0), ('Z', 2)), (('Z', 2), ('Z', 0))):
                if z in a and z2 not in a:
                    pt = 0 if a <= parts[0] else 1
                    if z2 in parts[1 - pt]: return True
    return False
for r in RULES:
    for nm in ('consensual', 'other'):
        S = only[(r, nm)]; good = sum(shape(PC[j], nm) for j in S)
        allshape = sum(shape(PC[j], nm) for j in both)
        line('D5 %s, %s only: %d of %d have the shape; of the %d C holding all four views without order, %d have it'
             % (r, nm, good, len(S), len(both), allshape))
        check('D5', good == len(S) and allshape > len(S), '%s %s' % (r, nm))
line()
for n in ('D1', 'D2', 'D3', 'D4', 'D5'): line('%s: %s' % (n, 'held' if ok.get(n, True) else 'FAILED'))
with open(os.path.join(HERE, 'results', 'polarized_differ.txt'), 'w', encoding='utf-8') as fh: fh.write('\n'.join(out) + '\n')
