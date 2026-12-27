# Refers to: Self-Duality and Half-Duality, section 21 (order of fusion by growth class).

# Hand-built hyperbolic constellations with no competition (each ray exactly one partner):
# all at once, (A+M) then B, A then (M+B), compared on results with at most two copies of A.
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'eng_exec.py')).read())
def P(s,h,*a): return (s,(h,)+tuple(a))
def keep(res,maxout): return {c:n for c,n in res.items() if sum(r.startswith('(out') for r in c)<=maxout}
def orders(A,M,B,maxout=2,mj=6,m1=4,m2=4):
    j,_=execute(A+M+B,mj)
    r1,_=execute(A+M,m1); s1,_=execute(as_constellation(r1)+B,m2)
    r2,_=execute(M+B,m1); s2,_=execute(A+as_constellation(r2),m2)
    return keep(j,maxout),keep(s1,maxout),keep(s2,maxout)
X='X'
A=[[P('+','a',X),P('+','b',X),P(None,'out',X)]]; M=[[P('-','a',X),P('+','c',X),P('+','d',X)]]; B=[[P('-','b',X),P('-','c',X),P('-','d',X)]]
cases={'H1 variables only':(A,M,B),
       'H2 clash round the c-d loop':(A,M,[[P('-','b',X),P('-','c',X),P('-','d',('f',X))]]),
       'H3 constant on one link':([[P('+','a',('k',)),P('+','b',X),P(None,'out',X)]],M,B)}
for nm,(a,m,b) in cases.items():
    j,s1,s2=orders(a,m,b); print(nm); print('  all at once :',j); print('  (A+M) then B:',s1); print('  A then (M+B):',s2)
