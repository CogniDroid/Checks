# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 4 ("Crossings, and when they repeat under a
# substitution": "Not covered. The grid has a third family of lines, a + b = n; the word over all three families is
# Open here").
# Written on 29 Dec 2026. Predictions written here before the first run; the exact form and the hand argument are mine.
#
# Set-up. Grid coordinates (a, b) as in section 4; a direction with 0 < s < 1 (between 0 and 60 degrees) gives the
# line b = t a + c, t = 2 s/(1 - s) > 0, with an offset c that avoids grid points (c = 0.3183...), or c just above 0
# for the characteristic word. Write 0 for a crossing of a line a = n, 1 for b = n, 2 for a + b = n, in the order met.
# Exact enough: crossings computed with 60-digit decimals (event a = n; a = (n - c)/t; a = (n - c)/(1 + t)).
#
# By hand (Proved, Claude's): along the line a and b both increase, so a + b does; each square cell
# [i, i+1] x [j, j+1] of the first two families holds one line of the third, a + b = i + j + 1, and a + b runs
# through (i + j, i + j + 2) in it, so the line crosses the third family exactly once in each cell. Hence the
# three-letter word is the two-letter word with a 2 between every two letters; its factors of length n are those of
# the two-letter word of length ceil(n/2) and floor(n/2), so p(n) = n + 2.
#
# Predictions (directions: s = sqrt(2) - 1, (sqrt(5) - 1)/2, e - 2, pi - 3; first 200,000 letters):
#  T1. Between any two consecutive crossings of the first two families there is exactly one crossing of a + b = n:
#      the letters 0 and 1 and the letter 2 alternate, so 2 has frequency exactly 1/2.
#  T2. Erasing every 2 gives the cutting sequence of slope t (the two-letter word of section 4), computed separately
#      as the mechanical word.
#  T3. Factor complexity of the three-letter word p(n) = n + 2 for n = 1..30 (and n + 1 for the two-letter word).
#  T4. Substitutions carry over: for t = sqrt(2) and t = 1 + sqrt(5), a non-trivial substitution tau with images
#      of length at most 12 fixes the characteristic two-letter word (first 100,000 letters), and tau', with
#      tau'(x) = the image of tau(x) under 0 -> 02, 1 -> 12 without its last 2 and tau'(2) = 2, fixes the
#      three-letter word. For e - 2 and pi - 3, no substitution with images of length at most 12 fixes the
#      two-letter word (a search to that length, not a proof).
#  T5. Control, a grid direction (s = 2/5, t = 4/3): the three-letter word is periodic, with p(n) constant from some n
#      on; T1 still holds.
import os
from decimal import Decimal as Dm, getcontext
getcontext().prec = 60
HERE = os.path.dirname(os.path.abspath(__file__))
out = []; ok = {k: True for k in ('T1', 'T2', 'T3', 'T4', 'T5')}
def line(s=''): out.append(s); print(s, flush=True)
def fail(k, m):
    if ok[k]: line('  FAIL %s: %s' % (k, m))
    ok[k] = False
PI = Dm('3.14159265358979323846264338327950288419716939937510582097494459')
E = Dm('2.71828182845904523536028747135266249775724709369995957496696763')
DIRS = {'sqrt(2) - 1': Dm(2).sqrt() - 1, '(sqrt(5) - 1)/2': (Dm(5).sqrt() - 1) / 2, 'e - 2': E - 2, 'pi - 3': PI - 3}
C0 = Dm('0.318309886183790671537767526745028724068919291480912897495334688')
N = 200000
def words(s, c, n_letters):
    t = 2 * s / (1 - s)
    ev = []
    na = int(n_letters // (2 + 2 * t)) + 5     # crossings of a = k up to that a
    A = Dm(na)
    for k in range(1, na + 1): ev.append((Dm(k), 0))
    k = 1
    while True:
        x = (k - c) / t
        if x > A: break
        ev.append((x, 1)); k += 1
    k = 1
    while True:
        x = (k - c) / (1 + t)
        if x > A: break
        ev.append((x, 2)); k += 1
    ev.sort()
    if any(ev[i][0] == ev[i + 1][0] for i in range(len(ev) - 1)): raise ValueError('a grid point on the line')
    w3 = ''.join(str(l) for _, l in ev)
    return t, w3
def mechanical(t, c, n):
    # cutting sequence of b = t a + c read by increasing a: before the crossing of a = k come floor(t k + c) - floor(t (k-1) + c) ones
    w = []
    k = 1; prev = int((c).__floor__())
    while len(w) < n:
        cur = int((t * k + c).__floor__())
        w.extend('1' * (cur - prev)); w.append('0'); prev = cur; k += 1
    return ''.join(w[:n])
def complexity(w, n): return len({w[i:i + n] for i in range(len(w) - n + 1)})
for name, s in DIRS.items():
    t, w3 = words(s, C0, N)
    w3 = w3[:N]
    alt = all((w3[i] == '2') != (w3[i + 1] == '2') for i in range(len(w3) - 1))
    w2 = w3.replace('2', '')
    mech = mechanical(t, C0, len(w2))
    p3 = [complexity(w3, n) for n in range(1, 31)]; p2 = [complexity(w2, n) for n in range(1, 31)]
    line('%s: t = %s; letters %d; 2 alternates with 0/1: %s (frequency of 2: %.6f); erasing 2 = mechanical word: %s; p3(n) - n for n = 1..30: %s; p2(n) - n: %s'
         % (name, str(t)[:12], len(w3), alt, w3.count('2') / len(w3), w2 == mech, sorted(set(p - n for n, p in enumerate(p3, 1))), sorted(set(p - n for n, p in enumerate(p2, 1)))))
    if not alt: fail('T1', name)
    if w2 != mech: fail('T2', name)
    if any(p != n + 2 for n, p in enumerate(p3, 1)) or any(p != n + 1 for n, p in enumerate(p2, 1)): fail('T3', name)
# T4
SIG = {'0': '02', '1': '12'}
def apply(tau, w): return ''.join(tau[x] for x in w)
def find_sub(u, L=12, check=3000):
    found = []
    a = u[0]; other = '1' if a == '0' else '0'
    for la in range(1, L + 1):
        ta = u[:la]
        # read on: tau(u[1]), tau(u[2]), ... ; the first letter equal to 'other' fixes its image's start
        pos = la; i = 1
        while i < len(u) and u[i] == a:
            if u[pos:pos + la] != ta: break
            pos += la; i += 1
        else:
            pass
        if i >= len(u) or u[i] != other: continue
        for lo in range(1, L + 1):
            tau = {a: ta, other: u[pos:pos + lo]}
            if len(tau[other]) < lo: continue
            if la == 1 and lo == 1: continue
            img = apply(tau, u[:check])
            if u.startswith(img[:min(len(img), len(u))]) and len(img) >= check:
                found.append(tau)
    return found
for name, s in DIRS.items():
    tiny = Dm(10) ** -40
    t, w3 = words(s, tiny, 2 * 100000 + 10)
    w3 = w3[:200000]; u = w3.replace('2', '')
    subs = find_sub(u)
    if name in ('sqrt(2) - 1', '(sqrt(5) - 1)/2'):
        good = None
        for tau in subs:
            tp = {x: apply(SIG, tau[x])[:-1] for x in '01'}; tp['2'] = '2'
            v = w3[:20000]; img = apply(tp, v)
            if w3.startswith(img[:len(w3)]) and len(img) >= 20000:
                good = (tau, tp); break
        line('T4. %s: substitutions with images of length <= 12 fixing the two-letter word: %d, e.g. %s; tau\' fixes the three-letter word: %s'
             % (name, len(subs), subs[0] if subs else None, good is not None and str(good[1])))
        if not subs or good is None: fail('T4', name)
    else:
        line('T4. %s: substitutions with images of length <= 12 fixing the two-letter word: %d' % (name, len(subs)))
        if subs: fail('T4', name + ' has one')
# T5
s = Dm(2) / 5
t, w3 = words(s, C0, 20000)
alt = all((w3[i] == '2') != (w3[i + 1] == '2') for i in range(len(w3) - 1))
p3 = [complexity(w3, n) for n in range(1, 41)]
line('T5. s = 2/5 (t = %s): 2 alternates: %s; p3(n) for n = 1..40: %s' % (t, alt, p3))
if not alt or p3[-1] != p3[-5]: fail('T5', 'control')
line()
for k in ok: line('%s: %s' % (k, 'held' if ok[k] else 'FAILED'))
with open(os.path.join(HERE, 'results', 'three_families.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')
