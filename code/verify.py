# exact verification of a view-based mechanism f (rationalized) on all graph classes
import numpy as np, sys, load
from fractions import Fraction
from math import lcm
n=int(sys.argv[1]); fname=sys.argv[2]
D=load.load(n); f=np.load(fname)
bb=D['b'].copy(); bb[D['vdeg']==0]=0
T=int(np.prod(np.arange(1,n+1)))
fr=[]
for v in range(D['nv']):
    if abs(f[v]-bb[v])<1e-9:
        fr.append(Fraction(int(round(bb[v]*T)),T))
    else:
        fr.append(Fraction(f[v]).limit_denominator(20000))
L=1
for q in fr: L=lcm(L,q.denominator)
num=np.array([int(q*L) for q in fr],dtype=object)
assert all(0<=q<=1 for q in fr)
print('common denominator',L)
numi=np.array([int(x) for x in num],dtype=np.int64)  # fits?
assert L<2**40
V=D['views']; Dg=D['deg']
S=numi[V].sum(1)
print('max total selection (x L)',S.max(),'<= 2L?',S.max()<=2*L)
top=-np.sort(-Dg,axis=1); top2=top[:,0]+top[:,1]
W=(numi[V]*Dg).sum(1)
ok=top2>0
# need 4*W >= 3*L*top2
slack=4*W[ok]-3*L*top2[ok]
print('min slack',slack.min(),'violations',(slack<0).sum(),'tight',(slack==0).sum())
r=W[ok]/(L*top2[ok]); print('min ratio',r.min())
