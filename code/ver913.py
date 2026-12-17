import numpy as np, load, sys
from fractions import Fraction
for n in (5,6):
    load.PREFIX=''
    D=load.load(n); T=int(np.prod(np.arange(1,n+1)))
    vtab=np.fromfile(f'view{n}.bin',dtype=np.uint32); vstar=int(vtab[3])
    bnum=np.rint(D['b']*T).astype(np.int64)          # bidir prob * T
    leaf=np.zeros(D['nv'],dtype=np.int64); leaf[vstar]=1
    # p = 12/13 * b + 1/13 * leaf  -> scaled by 13T: 12*bnum + T*leaf
    num=12*bnum+T*leaf; den=13*T
    V=D['views']; Dg=D['deg']
    S=num[V].sum(1); assert S.max()<=2*den, 'too many selected'
    top=-np.sort(-Dg,axis=1); top2=top[:,0]+top[:,1]; ok=top2>0
    W=(num[V]*Dg).sum(1)
    # ratio >= 9/13  <=>  13*W >= 9*den*top2
    slack=13*W[ok]-9*den*top2[ok]
    print(n,'max selected',S.max()/den,'violations',(slack<0).sum(),'tight',(slack==0).sum(),'min ratio',(W[ok]/(den*top2[ok])).min())
