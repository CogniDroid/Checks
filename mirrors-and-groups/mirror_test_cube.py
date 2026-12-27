# Refers to: The Triangle Grid: Mirrors, Flips and Half-Turns, section 3, "Which tests tell the two readings apart" (the table).
# Mirror test for the Triangle Grid's open point (section 3, 'The totality as far as the tests reach'):
# growth of the reflection groups [4,3,3], [4,3,4], [4,3,6] of the cube with 3, 4, 6 round an edge,
# exact, with integer Cartan matrices (m = 3, 4, 6 are crystallographic).
import numpy as np
def cartan(ms):
    """Integer Cartan matrix for a linear Coxeter diagram with labels ms (between generator i and i+1)."""
    n=len(ms)+1; A=np.zeros((n,n),dtype=np.int64)
    for i in range(n): A[i,i]=2
    pair={2:(0,0),3:(-1,-1),4:(-1,-2),6:(-1,-3)}
    for i,m in enumerate(ms):
        a,b=pair[m]; A[i,i+1]=a; A[i+1,i]=b
    return A
def reflections(A):
    n=len(A); R=[]
    for i in range(n):
        M=np.eye(n,dtype=np.int64)
        for j in range(n): M[i,j]-=A[i,j]   # s_i(alpha_j) = alpha_j - A[i,j] alpha_i  (column j, row i)
        R.append(M)
    return R
def growth(ms, L):
    A=cartan(ms); R=reflections(A); n=len(A)
    # check the orders of products: (s_i s_j)^m = 1
    for i in range(n):
        for j in range(n):
            if i<j:
                P=R[i]@R[j]; m={1:ms[i]} .get(j-i, 2) if j==i+1 else 2
                Q=np.eye(n,dtype=np.int64); k=0
                while True:
                    Q=Q@P; k+=1
                    if (Q==np.eye(n,dtype=np.int64)).all() or k>20: break
                assert k==m, (ms,i,j,k,m)
    I=np.eye(n,dtype=np.int64); key=lambda M: M.tobytes()
    seen={key(I)}; frontier=[I]; sizes=[1]
    for _ in range(L):
        nxt=[]
        for M in frontier:
            for S_ in R:
                N=M@S_; k=key(N)
                if k not in seen: seen.add(k); nxt.append(N)
        frontier=nxt; sizes.append(len(nxt))
        if not nxt: break
    return sizes

for ms in ((4, 3, 3), (4, 3, 4), (4, 3, 6)):
    sz = growth(ms, 16 if ms != (4, 3, 6) else 14)
    print(ms, 'new by word length:', sz, 'total:', sum(sz))
