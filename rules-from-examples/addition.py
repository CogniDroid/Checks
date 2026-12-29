# Refers to: Finite and Infinite: Rules, Games and the Self, section 9 ("Variation and selection, made concrete",
# "Tested on addition" and its table).
# Rebuilt on 29 Dec 2026: the original script and its random draws are lost, so the counts here are those of a new
# draw (seed 2026) and are not the document's 19, 58, 78, 98, 127. Predictions are the document's pattern, written
# here before the run; the exact forms below (how examples are drawn, the stray rule, the shuffle) are mine.
#
# Set-up. Numbers are terms 0, s(0), s(s(0)), ... A rule is a pair head :- body of add(_, _, _) atoms. An example is
# a true sum with the sum one step before it: add(a+1, b, a+1+b) :- add(a, b, a+b), with a in 0..2 and b in 0..3
# drawn uniformly (my pick: the head's first number stays within the test's range 0..3). Anti-unification is
# Plotkin's least general generalisation of the k examples taken together as one term rule(head, body), so a
# variable stands for one tuple of subterms across all k examples and is shared wherever that tuple recurs.
# The test: with the base rule add(0, Y, Y) and the candidate, derive every fact whose numbers are at most 6
# (forward chaining to a fixed point); then compare the derived facts add(a, b, c) with a, b <= 3 against the true
# sums: equal = passes; any fact that is not a true sum = too general; otherwise (true sums missing) = too specific.
# Two noisy conditions: one of the k examples is replaced by a step of multiplication written the same way,
# add(a+1, b, (a+1)b) :- add(a, b, ab) ("one example from another rule"); or every example's head arguments are put
# in a random order other than their own ("arguments shuffled", a control). 300 trials per row, k = 2 to 6.
#
# Predictions:
#  A0. The anti-unification of the base facts add(0, 0, 0) and add(0, 1, 1) is add(0, Y, Y).
#  A1. Every rule that passes is exactly add(s X, Y, s Z) :- add(X, Y, Z).
#  A2. With clean examples no rule is too general, in every row.
#  A3. More examples help: the passes rise from k = 2 to k = 6, row by row; the exact chance of a pass (over every
#      draw of k examples, not sampled) rises too.
#  A4. With one example from another rule nothing passes, and the too-general count is larger at k = 6 than at k = 2.
#  A5. With the arguments shuffled nothing passes.
# First run (29 Dec 2026): A4 failed, with 9, 21, 18 and 33 passes at k = 3 to 6. The cause was my stray rule, not
# the claim: a step of multiplication with b = 1, add(a+1, 1, a+1) :- add(a, 1, a), is itself an instance of the
# addition rule's shape add(s X, Y, s Z) :- add(X, Y, Z), so it is no stray example for that rule. The stray
# examples are now drawn with b in {0, 2, 3}, none of which fits that shape; the predictions are unchanged.
import os, random, itertools, collections, math
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in range(6)}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m): ok[k] = False; line('  FAIL A%d: %s' % (k, m))
NMAX, TEST = 6, 3

def lgg(examples):
    # examples: list of rules, each a tuple of 6 numbers (head x, y, z, body x, y, z).
    # Result: 6 items, ('c', n) or ('v', m, name) for s^m(variable); one name per tuple of remainders.
    names = {}; res = []
    for pos in range(6):
        col = [e[pos] for e in examples]
        if len(set(col)) == 1: res.append(('c', col[0])); continue
        m = min(col); t = tuple(x - m for x in col)
        if t not in names: names[t] = 'V%d' % len(names)
        res.append(('v', m, names[t]))
    return tuple(res[:3]), tuple(res[3:])
def match(items, fact, env):
    env = dict(env)
    for it, v in zip(items, fact):
        if it[0] == 'c':
            if v != it[1]: return None
        else:
            if v < it[1]: return None
            if env.setdefault(it[2], v - it[1]) != v - it[1]: return None
    return env
def instantiate(items, env):
    free = sorted({it[2] for it in items if it[0] == 'v' and it[2] not in env})
    for vals in itertools.product(range(NMAX + 1), repeat=len(free)):
        e = dict(env); e.update(zip(free, vals))
        f = tuple(it[1] if it[0] == 'c' else it[1] + e[it[2]] for it in items)
        if max(f) <= NMAX: yield f
def derive(rules):
    facts = set()
    for head, body in rules:
        if body is None: facts.update(instantiate(head, {}))
    changed = True
    while changed:
        changed = False
        for head, body in rules:
            if body is None: continue
            for f in list(facts):
                env = match(body, f, {})
                if env is None: continue
                for g in instantiate(head, env):
                    if g not in facts: facts.add(g); changed = True
    return facts
TRUE = {(a, b, a + b) for a in range(TEST + 1) for b in range(TEST + 1)}
def classify(rule, base):
    d = {f for f in derive([base, rule]) if f[0] <= TEST and f[1] <= TEST}
    if d == TRUE: return 'pass'
    if d - TRUE: return 'general'
    return 'specific'
def is_addition(rule):
    head, body = rule
    if not all(it[0] == 'v' for it in head + body): return False
    X, Y, Z = (it[2] for it in body)
    return len({X, Y, Z}) == 3 and [it[1] for it in body] == [0, 0, 0] and \
        [(it[1], it[2]) for it in head] == [(1, X), (0, Y), (1, Z)]

base_head, base_body = lgg([(0, 0, 0, 0, 0, 0), (0, 1, 1, 0, 1, 1)])   # a fact as a rule whose body repeats it
base = (base_head, None)
line('A0. base rule: add%s' % (base_head,))
if base_head != (('c', 0), ('v', 0, 'V0'), ('v', 0, 'V0')): fail(0, 'base')

POOL = [(a + 1, b, a + 1 + b, a, b, a + b) for a in range(3) for b in range(4)]
STRAY = [(a + 1, b, (a + 1) * b, a, b, a * b) for a in range(3) for b in (0, 2, 3)]
PERMS = [p for p in itertools.permutations(range(3)) if p != (0, 1, 2)]
rng = random.Random(2026)
cache = {}
def verdict(exs):
    key = tuple(sorted(exs))
    if key not in cache:
        r = lgg(list(key)); cache[key] = (classify(r, base), is_addition(r))
    return cache[key]
line('A1-A5. k: clean passes / too specific / too general; exact chance of a pass; one stray example: passes / too general; shuffled: passes')
rows = {}
for k in range(2, 7):
    clean = collections.Counter(); stray = collections.Counter(); shuf = collections.Counter()
    for t in range(300):
        exs = [rng.choice(POOL) for _ in range(k)]
        v, add = verdict(exs); clean[v] += 1
        if v == 'pass' and not add: fail(1, 'a passing rule that is not addition: %s' % (lgg(exs),))
        exs2 = list(exs); exs2[rng.randrange(k)] = rng.choice(STRAY)
        v2, add2 = verdict(exs2); stray[v2] += 1
        if v2 == 'pass' and not add2: fail(1, 'a passing rule that is not addition (stray): %s' % (lgg(exs2),))
        exs3 = []
        for e in exs:
            p = rng.choice(PERMS); exs3.append(tuple(e[i] for i in p) + e[3:])
        v3, _ = verdict(exs3); shuf[v3] += 1
    # exact chance over all multisets of k examples, weighted by how many ordered draws give them
    num = 0
    for ms in itertools.combinations_with_replacement(range(len(POOL)), k):
        v, add = verdict([POOL[i] for i in ms])
        if v == 'pass':
            cnt = collections.Counter(ms); w = math.factorial(k)
            for c in cnt.values(): w //= math.factorial(c)
            num += w
    chance = num / len(POOL) ** k
    rows[k] = (clean['pass'], clean['specific'], clean['general'], chance, stray['pass'], stray['general'], shuf['pass'])
    line('    k = %d: %d / %d / %d; %.4f (%d of %d draws); %d / %d; %d' % (k, clean['pass'], clean['specific'], clean['general'],
         chance, num, len(POOL) ** k, stray['pass'], stray['general'], shuf['pass']))
if any(rows[k][2] for k in rows): fail(2, 'too general with clean examples')
if not all(rows[k][0] < rows[k + 1][0] for k in range(2, 6)): fail(3, 'passes do not rise row by row')
if not all(rows[k][3] < rows[k + 1][3] for k in range(2, 6)): fail(3, 'exact chance does not rise')
if any(rows[k][4] for k in rows) or not rows[6][5] > rows[2][5]: fail(4, 'stray example')
if any(rows[k][6] for k in rows): fail(5, 'shuffled passed')
line()
for k in range(6): line('A%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'addition.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')
