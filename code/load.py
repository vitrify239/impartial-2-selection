import numpy as np, itertools
def eidx(n,u,v): return u*(n-1)+(v if v<u else v-1)
def perm_code(n, codes, perm):
    out=np.zeros_like(codes)
    for u in range(n):
        for v in range(n):
            if u==v: continue
            out |= ((codes>>eidx(n,u,v))&1)<<eidx(n,perm[u],perm[v])
    return out
PREFIX=''
def load(n):
    dt=np.dtype([('v','<u4',(n,)),('d','u1',(n,)),('code','<u4')])
    R=np.fromfile(f'rows{n}c.bin',dtype=dt)
    vtab=np.fromfile(f'view{n}.bin',dtype=np.uint32)
    vrep=np.fromfile(f'vrep{n}.bin',dtype=np.uint32)
    codes=R['code'].astype(np.int64)
    views=np.zeros((len(R),n),dtype=np.int64); deg=np.zeros((len(R),n),dtype=np.int64)
    for i in range(n):
        perm=list(range(n)); perm[0]=i; perm[i]=0
        c=perm_code(n,codes,perm); views[:,i]=vtab[c>>(n-1)]
        for u in range(n):
            if u!=i: deg[:,i]+=(codes>>eidx(n,u,i))&1
    cnt=np.fromfile(f'bc{PREFIX}{n}.bin',dtype=np.int64).reshape(len(R),n)
    T=np.prod(np.arange(1,n+1)); bp=cnt/T
    nv=len(vrep); b=np.full(nv,-1.0)
    b[views.ravel()]=bp.ravel()
    # consistency check
    assert np.allclose(b[views],bp), 'bidir not view-consistent'
    vdeg=np.zeros(nv,dtype=np.int64); vdeg[views.ravel()]=deg.ravel()
    return dict(n=n,codes=codes,views=views,deg=deg,b=b,vdeg=vdeg,vrep=vrep,nv=nv)
