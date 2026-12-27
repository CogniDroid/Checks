# Refers to: Four-Sided Calculus: First Draft, section 8 (the conjecture; schema families).

# Four-sided calculus: cut-free backward prover with schema families.
# Formulas are normalized to side 0: literal (0, atom, side); node (1, c, A, B),
# c: 0 = ⊗, 1 = ⊙, 2 = ⅋, 3 = ⊙′ read at side 0; "and" iff c < 2.  F@i  ==  rot(F, i)@0.
def lit(a, s): return (0, a, s % 4)
def node(c, A, B): return (1, c % 4, A, B)
def rot(F, k):
    if F[0] == 0: return (0, F[1], (F[2] + k) % 4)
    return (1, (F[1] + k) % 4, rot(F[2], k), rot(F[3], k))
def neg(F): return rot(F, 2)
def is_and(c): return c < 2
def tr(F):          # translation into MLL: keep literals, keep only and/or kind of nodes
    if F[0] == 0: return F
    return (1, F[1] // 2, tr(F[2]), tr(F[3]))
def atoms_sides(F, acc):
    if F[0] == 0: acc.append((F[1], F[2]))
    else: atoms_sides(F[2], acc); atoms_sides(F[3], acc)
def natoms(G):
    acc = []
    for F in G: atoms_sides(F, acc)
    return len(acc)

def turn(T, k): return tuple(sorted((s + k) % 4 for s in T))
def fusion_closure(base, smax):
    F = set(turn(base, k) for k in range(4))
    changed = True
    while changed:
        changed = False
        for T1 in list(F):
            for T2 in list(F):
                for i in set(T1):
                    j = (i + 2) % 4
                    if j in T2:
                        l1 = list(T1); l1.remove(i); l2 = list(T2); l2.remove(j)
                        T = tuple(sorted(l1 + l2))
                        if len(T) <= smax and T not in F:
                            F.add(T); changed = True
    return F

def align(F1, Fj, out):
    if F1[0] != Fj[0]: return None
    if F1[0] == 0:
        if F1[1] != Fj[1]: return None
        return (Fj[2] - F1[2]) % 4
    out.append((F1[1], Fj[1]))
    u1 = align(F1[2], Fj[2], out)
    if u1 is None: return None
    u2 = align(F1[3], Fj[3], out)
    if u2 is None or u2 != u1: return None
    return u1

def parity_vec(T):
    c = [0, 0, 0, 0]
    for s in T: c[s] += 1
    return ((c[0] - c[2]) % 2, (c[1] - c[3]) % 2)
def parity_group(shapes):
    G = {(0, 0)}
    vecs = {parity_vec(T) for T in shapes}
    changed = True
    while changed:
        changed = False
        for g in list(G):
            for v in vecs:
                w = ((g[0] + v[0]) % 2, (g[1] + v[1]) % 2)
                if w not in G: G.add(w); changed = True
    return G
def parity_ok(G, allowed={(0, 0)}):
    cnt = {}
    for F in G:
        acc = []; atoms_sides(F, acc)
        for a, s in acc:
            c = cnt.setdefault(a, [0, 0, 0, 0]); c[s] += 1
    for c in cnt.values():
        if ((c[0] - c[2]) % 2, (c[1] - c[3]) % 2) not in allowed: return False
    return True

def splits(rest):
    n = len(rest); seen = set()
    for m in range(1 << n):
        L = tuple(rest[k] for k in range(n) if m >> k & 1)
        if L in seen: continue
        seen.add(L)
        R = tuple(rest[k] for k in range(n) if not m >> k & 1)
        yield L, R

class System:
    """mode 'plain': axioms |- A@T for T in shapes, any formula A, plus identity schema.
       mode 'tc'   : closed under replacing a formula by one with the same translation.
       extra_axioms: optional predicate on sorted sequents (more zero-premise rules)."""
    def __init__(self, shapes, mode='plain', mix=False, extra=None):
        self.shapes = set(shapes); self.sizes = set(len(T) for T in shapes)
        self.mode = mode; self.mix = mix; self.extra = extra; self.memo = {}
        self.allowed = parity_group(self.shapes) if extra is None else {(0,0),(0,1),(1,0),(1,1)}
    def is_axiom(self, G):
        n = len(G)
        if n == 2:
            if self.mode == 'plain' and G[1] == neg(G[0]): return True
            if self.mode == 'tc' and tr(G[1]) == tr(neg(G[0])): return True
        if self.extra is not None and self.extra(G): return True
        if n not in self.sizes: return False
        F1 = G[0]; us = [0]; nodelists = []
        for Fj in G[1:]:
            out = []
            u = align(F1, Fj, out)
            if u is None: return False
            if self.mode == 'plain' and rot(F1, u) != Fj: return False
            us.append(u); nodelists.append(out)
        if tuple(sorted(us)) not in self.shapes: return False
        if self.mode == 'plain': return True
        npos = len(nodelists[0]) if nodelists else 0
        for k in range(npos):
            c1 = nodelists[0][k][0]
            ok = False
            for c in ((0, 1) if c1 < 2 else (2, 3)):
                if all(((c + us[j + 1]) % 4 < 2) == (nodelists[j][k][1] < 2) for j in range(len(nodelists))):
                    ok = True; break
            if not ok: return False
        return True
    def derivable(self, G):
        G = tuple(sorted(G))
        r = self.memo.get(G)
        if r is not None: return r
        res = self._der(G)
        self.memo[G] = res
        return res
    def _der(self, G):
        if not G or not parity_ok(G, self.allowed): return False
        if self.is_axiom(G): return True
        seen = set()
        for i, F in enumerate(G):
            if F[0] == 0 or F in seen: continue
            seen.add(F)
            rest = G[:i] + G[i + 1:]
            c, A, B = F[1], F[2], F[3]
            if not is_and(c):
                if self.derivable(rest + (A, B)): return True
            else:
                for L, R in splits(rest):
                    if self.derivable(L + (A,)) and self.derivable(R + (B,)): return True
        if self.mix:
            for L, R in splits(G):
                if L and R and self.derivable(L) and self.derivable(R): return True
        return False

SYM = {0: '⊗', 1: '⊙', 2: '⅋', 3: '⊙′'}
ATOM = 'pqrs'
def show(F):
    if F[0] == 0: return f"{ATOM[F[1]]}{F[2]}"
    return f"({show(F[2])} {SYM[F[1]]} {show(F[3])})"
def showseq(G): return "⊢ " + ", ".join(show(F) for F in sorted(G))
