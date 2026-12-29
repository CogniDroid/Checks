# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4, "Eng's confluence by
# colours"; Eng, Exegesis, Theorem 64.10.

# Check of Eng, Exegesis, Theorem 64.10 (confluence by colours) on the late-clash constellation.
# Uses eng_exec.py (Eng's definition: correct saturated diagrams, copies allowed), links restricted to colours C.
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'eng_exec.py')).read())
def execute_C(PHI,C,maxv=6):
    global matchable
    m0=matchable
    matchable=lambda r1,r2: r1[1][0] in C and r2[1][0] in C and m0(r1,r2)
    try: return execute([list(s) for s in PHI],maxv)
    finally: matchable=m0
A=[('-',('q','Y')),('+',('p','Y'))]; M=[('+',('q',('f','X'))),('-',('q',('a',)))]; B=[('-',('p',('a',)))]
Phi=[A,M,B]
print('Ex_{q,p}(Phi):',execute_C(Phi,{'q','p'}))
s1,_=execute_C(Phi,{'q'}); print('Ex_p(Ex_q(Phi)):',execute_C(as_constellation(s1),{'p'}))
t1,_=execute_C(Phi,{'p'}); print('Ex_q(Ex_p(Phi)):',execute_C(as_constellation(t1),{'q'}))
