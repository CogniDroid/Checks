# Refers to: Finite and Infinite: Rules, Games and the Self, section 16 ("Copying needs a given thing and a
# surrounding": "in stellar resolution the difference comes only from partners already in the constellation; whether
# a copy can differ in a way no partner gives, as a mutation does, is Open").
# Written on 29 Dec 2026. Predictions written here before the first run; the exact form is mine.
#
# Exact form. Under Eng's execution (engine/eng_exec.py: saturated correct diagrams with copies, up to 5 occurrences),
# a copy of a star in a result is the star under a composition of most general unifiers of the rays its diagram
# joins. By hand (Proved, Claude's): a most general unifier of two terms sends each variable to a term built from
# the symbols of those two terms and variables (Robinson), so a composition of them adds no symbol; a result holds
# no function symbol that the constellation lacks. "A difference no partner gives, as a mutation does" read as: a
# new symbol. Not excluded, and the second prediction: a combination that no single star holds, built from pieces of
# several partners, as recombination is.
#
# Predictions (300 random constellations, seed 2026; 2 to 4 stars of 1 to 3 rays, polarities +, - or none, predicates
# p/1, q/1, terms of depth up to 2 over a, b, s/1, f/2 and the variables X, Y; constellations cut at the size limit
# are left out and counted):
#  N1. Every function symbol (name and arity) in every result is in the constellation: 0 exceptions.
#  N2. Recombination happens: some result holds a compound term that, with its variables erased, is a subterm of no
#      single star of the constellation (at least one constellation).
#  N3. The result does not depend on the order in which the stars are listed (the same multiset with the list
#      reversed), in every case: execution is a function of the constellation.
import os, random
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, '..', 'engine', 'eng_exec.py')).read())
out = []; ok = {k: True for k in (1, 2, 3)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m):
    if ok[k]: line('  FAIL N%d: %s' % (k, m))
    ok[k] = False
rng = random.Random(2026)
def term(d):
    if d == 0 or rng.random() < 0.35:
        return rng.choice(['X', 'Y', ('a',), ('b',)])
    f = rng.choice(['s', 'f'])
    return ('s', term(d - 1)) if f == 's' else ('f', term(d - 1), term(d - 1))
def ray():
    pol = rng.choices(['+', '-', None], weights=[4, 4, 1])[0]
    return (pol, (rng.choice(['p', 'q']), term(2)))
def constellation():
    return [[ray() for _ in range(rng.randint(1, 3))] for _ in range(rng.randint(2, 4))]
def symbols(t, acc):
    if isvar(t): return acc
    acc.add((t[0], len(t) - 1))
    for a in t[1:]: symbols(a, acc)
    return acc
def skel(t): return '_' if isvar(t) else (t[0] if len(t) == 1 else '(' + ' '.join([t[0]] + [skel(a) for a in t[1:]]) + ')')
def subterms(t, acc):
    if isvar(t): return acc
    acc.add(skel(t))
    for a in t[1:]: subterms(a, acc)
    return acc
done = cut = bad1 = recomb = bad3 = 0; example = None
for trial in range(300):
    PHI = constellation()
    res, trunc = execute(PHI, 5)
    if trunc: cut += 1; continue
    done += 1
    syms = set(); subs_by_star = []
    for st in PHI:
        ss = set()
        for p, t in st: symbols(t, syms); subterms(t, ss)
        subs_by_star.append(ss)
    allsubs = set().union(*subs_by_star) if subs_by_star else set()
    rst = as_constellation(res)
    rsyms = set()
    for st in rst:
        for p, t in st: symbols(t, rsyms)
    if not rsyms <= syms: bad1 += 1; fail(1, 'new symbol %s' % (rsyms - syms))
    found = None
    for st in rst:
        for p, t in st:
            for sk in subterms(t, set()):
                if '(' in sk and sk not in allsubs: found = (sk, st); break
            if found: break
        if found: break
    if found:
        recomb += 1
        if example is None: example = (PHI, found)
    res2, trunc2 = execute(list(reversed(PHI)), 5)
    if trunc2 or res2 != res: bad3 += 1; fail(3, 'order changes the result')
line('300 constellations: %d executed, %d cut at the size limit' % (done, cut))
line('N1. results with a symbol the constellation lacks: %d' % bad1)
line('N2. constellations with a recombined term in a result: %d; first example: %s' % (recomb, example))
line('N3. constellations whose result changes when the stars are listed in reverse: %d' % bad3)
if recomb == 0: fail(2, 'no recombination')
line()
for k in ok: line('N%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'no_mutation.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')
