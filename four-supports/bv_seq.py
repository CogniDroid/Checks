# Refers to: Self-Duality and Half-Duality, section 9 ("Self-dual connectives": "Whether the 'seq' of the logic BV is
# one of them is Open"), with the model and the entailment of section 8 ("Entailment as preservation of s_0").
# Written on 29 Dec 2026. Predictions written here before the first run; the exact form of the question is mine.
#
# The model (sections 8 and 9). A value is a 4-tuple of bits, the supports s_0..s_3. A connective is a rule on each
# support, "and" or "or", applied support by support. Negation moves every support two places, h one place back.
# ⊗ = (and, and, or, or), ⅋ = (or, or, and, and). A self-dual connective repeats its rules every two supports: all
# "and", all "or", (and, or, and, or), (or, and, or, and). A |- B: s_0 of B is 1 whenever s_0 of A is, for every
# value of the atoms. Every 4-tuple is the value of an atom, so a law with letters A, B, C, D holds for all formulas
# exactly when it holds for all 16^k tuples of values.
#
# BV (Guglielmi): seq, written <, is self-dual, associative, not commutative, and lies between ⊗ and ⅋; BV proves
# A ⊗ B -o A < B, A < B -o A ⅋ B, A ⊗ B -o A ⅋ B (it has Mix), and the seq medial (A < B) ⅋ (C < D) -o
# (A ⅋ C) < (B ⅋ D); it proves neither A < B -o B < A, nor A < B -o A ⊗ B, nor A ⅋ B -o A < B.
#
# Exact form of the question: is one of the four self-dual connectives a faithful reading of seq in this model?
# "A reading": every law above holds. "Faithful": none of the three non-theorems holds.
#
# Predictions:
#  B1. All four are self-dual: ~(A < B) = ~A < ~B, for all 256 pairs of values.
#  B2. All four are readings: every BV law above holds under |-, for all values (the entailment sees only s_0, where
#      ⊗ is "and", ⅋ is "or", and each self-dual connective is one of the two).
#  B3. None is faithful: for each, A < B |- B < A holds; the two with "and" on s_0 make A < B |- A ⊗ B hold (seq
#      collapses onto ⊗), the two with "or" on s_0 make A ⅋ B |- A < B hold (seq collapses onto ⅋).
#  B4. Control, the finer order (A <= B on every support): not even a model of BV, since A ⊗ B <= A ⅋ B fails (on
#      s_2 ⊗ is "or" and ⅋ "and"); and no self-dual connective satisfies both A ⊗ B <= A < B and A < B <= A ⅋ B.
# First run (29 Dec 2026): B1-B4 held. Reading Guglielmi's paper afterwards (Definition 3.2.3) showed that the law
# written above as the seq medial is the converse of his rule q-down, S<[R,T];[R',T']> / S[<R;R'>,<T;T'>], and is not
# a law of BV (with the unit it would give A par B -o A < B). B2 as written therefore tests a non-theorem, which the
# model validates. B1-B4 are left as written. Added after that reading, before their run:
#  B5. q-down, (A ⅋ C) < (B ⅋ D) |- (A < B) ⅋ (C < D), holds exactly for the two with "or" on s_0; q-up, its dual,
#      (A < B) ⊗ (C < D) |- (A ⊗ C) < (B ⊗ D), exactly for the two with "and" on s_0. So none of the four satisfies
#      both, and none is a reading of seq.
#  B6. Allowing any rule of two bits on each support (a self-dual connective repeats its rule every two supports, and
#      the entailment sees only s_0), the rules on s_0 that satisfy A ⊗ B |- A < B, A < B |- A ⅋ B, associativity,
#      q-down and q-up are exactly the two projections, keep the first and keep the second; both refute
#      A < B |- B < A, A < B |- A ⊗ B and A ⅋ B |- A < B. A projection is neither "and" nor "or". (Units are left
#      out: in this model ⊗ and ⅋ have different units, (1, 1, 0, 0) and (0, 0, 1, 1), while BV has one.)
import os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in ('B1', 'B2', 'B3', 'B4', 'B5', 'B6')}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m):
    if ok[k]: line('  FAIL %s: %s' % (k, m))
    ok[k] = False
AND, OR = 'and', 'or'
def conn(rule): return lambda x, y: tuple((a & b) if r == AND else (a | b) for r, a, b in zip(rule, x, y))
TENS, PAR = conn((AND, AND, OR, OR)), conn((OR, OR, AND, AND))
def neg(x): return tuple(x[(i - 2) % 4] for i in range(4))
V = list(itertools.product((0, 1), repeat=4))
SELF = {'all and': (AND,) * 4, 'all or': (OR,) * 4, '(and, or, and, or)': (AND, OR, AND, OR), '(or, and, or, and)': (OR, AND, OR, AND)}
def ent(f, g, k): return all((not f(*xs)[0]) or g(*xs)[0] for xs in itertools.product(V, repeat=k))
def leq(f, g, k): return all(all(a <= b for a, b in zip(f(*xs), g(*xs))) for xs in itertools.product(V, repeat=k))
for name, rule in SELF.items():
    S = conn(rule)
    b1 = all(neg(S(x, y)) == S(neg(x), neg(y)) for x in V for y in V)
    laws = {
        'A⊗B |- A<B': ent(lambda a, b: TENS(a, b), lambda a, b: S(a, b), 2),
        'A<B |- A⅋B': ent(lambda a, b: S(a, b), lambda a, b: PAR(a, b), 2),
        'A⊗B |- A⅋B': ent(lambda a, b: TENS(a, b), lambda a, b: PAR(a, b), 2),
        'assoc': ent(lambda a, b, c: S(S(a, b), c), lambda a, b, c: S(a, S(b, c)), 3) and ent(lambda a, b, c: S(a, S(b, c)), lambda a, b, c: S(S(a, b), c), 3),
        'seq medial': ent(lambda a, b, c, d: PAR(S(a, b), S(c, d)), lambda a, b, c, d: S(PAR(a, c), PAR(b, d)), 4),
    }
    non = {
        'A<B |- B<A': ent(lambda a, b: S(a, b), lambda a, b: S(b, a), 2),
        'A<B |- A⊗B': ent(lambda a, b: S(a, b), lambda a, b: TENS(a, b), 2),
        'A⅋B |- A<B': ent(lambda a, b: PAR(a, b), lambda a, b: S(a, b), 2),
    }
    fine = {'A⊗B <= A<B': leq(lambda a, b: TENS(a, b), lambda a, b: S(a, b), 2), 'A<B <= A⅋B': leq(lambda a, b: S(a, b), lambda a, b: PAR(a, b), 2)}
    line('%s: self-dual %s; laws %s; non-theorems that hold %s; finer order %s' % (
        name, b1, {k: v for k, v in laws.items()}, [k for k, v in non.items() if v], fine))
    if not b1: fail('B1', name)
    if not all(laws.values()): fail('B2', name)
    want = 'A<B |- A⊗B' if rule[0] == AND else 'A⅋B |- A<B'
    if not (non['A<B |- B<A'] and non[want]): fail('B3', name)
    if fine['A⊗B <= A<B'] and fine['A<B <= A⅋B']: fail('B4', name)
mix_fine = leq(lambda a, b: TENS(a, b), lambda a, b: PAR(a, b), 2)
line('finer order: A⊗B <= A⅋B holds: %s' % mix_fine)
if mix_fine: fail('B4', 'mix')
def qdown(S): return ent(lambda a, b, c, d: S(PAR(a, c), PAR(b, d)), lambda a, b, c, d: PAR(S(a, b), S(c, d)), 4)
def qup(S): return ent(lambda a, b, c, d: TENS(S(a, b), S(c, d)), lambda a, b, c, d: S(TENS(a, c), TENS(b, d)), 4)
for name, rule in SELF.items():
    S = conn(rule); d, u = qdown(S), qup(S)
    line('B5. %s: q-down %s, q-up %s' % (name, d, u))
    if d != (rule[0] == OR) or u != (rule[0] == AND): fail('B5', name)
# B6: every rule of two bits on s_0 (the same rule on every support; only s_0 is seen)
FUN = {}
for bits in itertools.product((0, 1), repeat=4):
    FUN[bits] = (lambda bb: lambda p, q: bb[2 * p + q])(bits)
def connf(g): return lambda x, y: tuple(g(a, b) for a, b in zip(x, y))
NAMES = {(0, 0, 0, 1): 'and', (0, 1, 1, 1): 'or', (0, 0, 1, 1): 'keep the first', (0, 1, 0, 1): 'keep the second'}
passing = []
for bits, g in FUN.items():
    S = connf(g)
    if (ent(lambda a, b: TENS(a, b), lambda a, b: S(a, b), 2) and ent(lambda a, b: S(a, b), lambda a, b: PAR(a, b), 2)
            and ent(lambda a, b, c: S(S(a, b), c), lambda a, b, c: S(a, S(b, c)), 3)
            and ent(lambda a, b, c: S(a, S(b, c)), lambda a, b, c: S(S(a, b), c), 3) and qdown(S) and qup(S)):
        refutes = not any([ent(lambda a, b: S(a, b), lambda a, b: S(b, a), 2), ent(lambda a, b: S(a, b), lambda a, b: TENS(a, b), 2),
                           ent(lambda a, b: PAR(a, b), lambda a, b: S(a, b), 2)])
        passing.append((NAMES.get(bits, str(bits)), refutes))
line('B6. rules on s_0 (of 16) satisfying the BV laws: %s (name, refutes the three non-theorems)' % passing)
if sorted(passing) != [('keep the first', True), ('keep the second', True)]: fail('B6', 'rules')
line()
for k in ok: line('%s: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'bv_seq.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')
