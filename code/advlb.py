# per-permutation adversarial lower bound for bidir(-null) using only x,y and their voters
import itertools, sys
from fractions import Fraction
def configs(D1,D2):
    # voters of x: Vx, of y: Vy; shared k; possibly y in Vx (y->x) and x in Vy (x->y)
    for yx in (0,1):
        for xy in (0,1):
            if yx>D1 or xy>D2: continue
            ox=D1-yx; oy=D2-xy  # ordinary voters
            for k in range(0,min(ox,oy)+1):
                yield yx,xy,k
def lb(D1,D2,yx,xy,k):
    ox=D1-yx; oy=D2-xy
    # vertices: 'x','y', shared s0..s{k-1}, x-only a.., y-only b..
    S=[f's{i}' for i in range(k)]; A=[f'a{i}' for i in range(ox-k)]; B=[f'b{i}' for i in range(oy-k)]
    W=['x','y']+S+A+B
    Vx=set(S+A)|({'y'} if yx else set()); Vy=set(S+B)|({'x'} if xy else set())
    tot=Fraction(0); cnt=0
    for perm in itertools.permutations(W):
        pos={v:i for i,v in enumerate(perm)}
        Lx=sum(1 for v in Vx if pos[v]<pos['x']); Ly=sum(1 for v in Vy if pos[v]<pos['y'])
        Rx=D1-Lx; Ry=D2-Ly
        def opts(lx,ly):
            m=max(lx,ly); o=[]
            if lx==m: o.append(('x',D1))
            if ly==m: o.append(('y',D2))
            if m<=D2: o.append(('z',m))
            return o
        best=None
        for (fv,fval) in opts(Lx,Ly):
            for (rv,rval) in opts(Rx,Ry):
                if fv==rv and fv!='z': val=fval
                else: val=fval+rval
                best=val if best is None else min(best,val)
        tot+=best; cnt+=1
    return tot/cnt
if __name__=='__main__':
    for D1 in range(1,5):
        for D2 in range(1,D1+1):
            worst=None
            for c in configs(D1,D2):
                if sum([1,1,D1,D2])>11: pass
                v=lb(D1,D2,*c)/(D1+D2)
                if worst is None or v<worst[0]: worst=(v,c)
            print(D1,D2,'worst LB ratio',float(worst[0]),worst[1],flush=True)
