# Right-hand side of Conjecture B (docs/proofs.md 4.1): min over fixed outsider values z of E[LB*].
# Conjecture B is FALSE (see conjB_check.py), so ">=3/4" below proves nothing about bidir.
import itertools, sys
from fractions import Fraction
from advlb import configs
from functools import lru_cache
def dist(D1,D2,yx,xy,k):
    ox=D1-yx; oy=D2-xy
    S=[f's{i}' for i in range(k)]; A=[f'a{i}' for i in range(ox-k)]; B=[f'b{i}' for i in range(oy-k)]
    W=['x','y']+S+A+B
    Vx=set(S+A)|({'y'} if yx else set()); Vy=set(S+B)|({'x'} if xy else set())
    cnt={}
    for perm in itertools.permutations(W):
        pos={v:i for i,v in enumerate(perm)}
        Lx=sum(1 for v in Vx if pos[v]<pos['x']); Ly=sum(1 for v in Vy if pos[v]<pos['y'])
        cnt[(Lx,Ly)]=cnt.get((Lx,Ly),0)+1
    tot=sum(cnt.values()); return {k:Fraction(v,tot) for k,v in cnt.items()}
def lbval(D1,D2,Lx,Ly,zL,zR):
    Rx=D1-Lx; Ry=D2-Ly
    def opts(lx,ly,z):
        m=max(lx,ly); o=[]
        if z>m: return [('z',z)]
        if lx==m: o.append(('x',D1))
        if ly==m: o.append(('y',D2))
        if z==m: o.append(('z',z))
        return o
    best=None
    for fv,fval in opts(Lx,Ly,zL):
        for rv,rval in opts(Rx,Ry,zR):
            val=fval if (fv==rv and fv!='z') else fval+rval
            best=val if best is None else min(best,val)
    return best
for D1 in range(1,7):
    for D2 in range(1,D1+1):
        if D1+D2+2>11: continue
        worst=None
        for c in configs(D1,D2):
            P=dist(D1,D2,*c)
            for zL in range(D2+1):
                for zR in range(D2+1):
                    v=sum(p*lbval(D1,D2,Lx,Ly,zL,zR) for (Lx,Ly),p in P.items())/(D1+D2)
                    if worst is None or v<worst[0]: worst=(v,c,zL,zR)
        print(D1,D2,round(float(worst[0]),4),worst[1:],'>=3/4' if worst[0]>=Fraction(3,4) else '<3/4',flush=True)
