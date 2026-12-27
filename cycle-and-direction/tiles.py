# Refers to: A Cycle and a Direction: Cyclic Linear Logic with Arrows, section 7, "A four-sided form" and "The four-sided form, written out" (library: the tile table, the prover with ties, τ).

from functools import lru_cache
from itertools import combinations, product
import random
TABLE = {
 't': [('and','K'),('and','R'),('or','R'),('or','K')],
 'o': [('and','K'),('or','K'),('or','R'),('and','R')],
 'p': [('or','K'),('or','R'),('and','R'),('and','K')],
 'q': [('or','R'),('and','R'),('and','K'),('or','K')],
}
NAME = {'t':'⊗','o':'⊙','p':'⅋','q':'⊙′'}
cs='topq'
def at(x,k=0): return ('a',x,k)
def show(F):
    if F[0]=='a': return ('h'*F[2])+F[1]
    return '('+show(F[1])+NAME[F[0]]+show(F[2])+')'
def canon_cyc(seq):
    n=len(seq); return min(tuple(seq[i:]+seq[:i]) for i in range(n)) if n else ()
def lit_ok(seq, ties):
    if len(seq)!=2: return False
    (F,i),(G,j)=seq
    if F[0]!='a' or G[0]!='a' or F[1]!=G[1]: return False
    n1,n2=(i+F[2])%4,(j+G[2])%4
    if (n1-n2)%4==2: return True
    return ties(F[1], {n1,n2})
def make(table, ordered, ties):
    @lru_cache(maxsize=None)
    def prove(seq):
        seq=list(seq)
        if lit_ok(seq,ties): return True
        n=len(seq)
        for r in range(n):
            if seq[r][0][0]=='a': continue
            rot = seq[r:]+seq[:r]
            (F,i), rest = rot[0], rot[1:]
            c,A,B = F; kind,order = table[c][i]
            if not ordered: order='K'
            a,b = (A,i),(B,i)
            if kind=='or':
                prem = ([a,b] if order=='K' else [b,a]) + rest
                if prove(canon_cyc(prem) if ordered else tuple(sorted(prem,key=repr))): return True
            else:
                if ordered:
                    for j in range(len(rest)+1):
                        D,G = rest[:j], rest[j:]
                        p1,p2 = (G+[a],[b]+D) if order=='K' else (G+[b],[a]+D)
                        if prove(canon_cyc(p1)) and prove(canon_cyc(p2)): return True
                else:
                    idx=range(len(rest))
                    for m in range(len(rest)+1):
                        for S in combinations(idx,m):
                            G=[rest[t] for t in S]; D=[rest[t] for t in idx if t not in S]
                            if prove(tuple(sorted(G+[a],key=repr))) and prove(tuple(sorted(D+[b],key=repr))): return True
        return False
    return lambda seq: prove(canon_cyc(list(seq)) if ordered else tuple(sorted(seq,key=repr)))
NOTIES = lambda x,s: False
OUTWARD = lambda x,s: s=={1,2}
def tau(F):
    if F[0]=='a': return ('a',F[1],(F[2]+1)%4)
    return (F[0],tau(F[1]),tau(F[2]))
def linear_formulas(n):
    def shapes(n):
        if n==0: return ['*']
        return [(c,L,R) for k in range(n) for L in shapes(k) for R in shapes(n-1-k) for c in cs]
    def name(F, it):
        if F=='*': return at(next(it))
        return (F[0], name(F[1],it), name(F[2],it))
    return [name(S, iter('XYZW')) for S in shapes(n)]
BASE = {'T':('and','K'), 'D':('and','K'), 'P':('or','K'), 'Q':('or','R')}
RING = {'T':'D', 'D':'P', 'P':'Q', 'Q':'T'}
TILE = {'t':'T','o':'D','p':'P','q':'Q'}
def derive_table(sigma):
    tab={}
    for c,b0 in TILE.items():
        row=[]; b,sw=b0,0
        for i in range(4):
            kind,ordr = BASE[b]
            if sw: ordr = 'R' if ordr=='K' else 'K'
            row.append((kind,ordr)); sw ^= sigma[b]; b = RING[b]
        tab[c]=row
    return tab
def squares_to_negation(sigma):
    need={'T':1,'D':0,'P':1,'Q':0}
    return all((sigma[b]^sigma[RING[b]])==need[b] for b in 'TDPQ')
