import numpy as np, itertools, pickle, lp
from feat import adj
def pm(A, order):
    w=order[0]; d=0
    for r in range(1,len(order)):
        i=order[r]; prev=order[:r]
        s=sum(A[j,i] for j in prev if j!=w)
        if s>=d:
            w=i; d=sum(A[j,i] for j in prev)
    return w
def bidir(A,n):
    p=np.zeros(n); perms=list(itertools.permutations(range(n)))
    for pi in perms:
        S={pm(A,pi),pm(A,pi[::-1])}
        for v in S: p[v]+=1
    return p/len(perms)
def evaluate(mech,n,D):
    worst=9; wg=None
    for c in D['G']:
        A=adj(n,int(c)); d=A.sum(0); t=sorted(d,reverse=True); top2=t[0]+t[1]
        if top2==0: continue
        p=mech(A,n); r=(p@d)/top2
        if r<worst-1e-12: worst=r; wg=(A.copy(),p.copy())
    return worst,wg
def check_imp(mech,n,trials=300,rng=np.random.default_rng(0)):
    bad=0
    for _ in range(trials):
        A=(rng.random((n,n))<rng.random()).astype(int); np.fill_diagonal(A,0)
        i=rng.integers(n); B=A.copy(); B[i]=(rng.random(n)<0.5).astype(int); B[i,i]=0
        if abs(mech(A,n)[i]-mech(B,n)[i])>1e-12: bad+=1
    return bad
if __name__=='__main__':
    for n in (3,4,5):
        D=lp.get(n)
        w,g=evaluate(bidir,n,D); print(n,'bidir worst',w,'imp violations',check_imp(bidir,n,100))
        print(g[0],g[1])
