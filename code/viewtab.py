import numpy as np, itertools, sys, time
n=int(sys.argv[1])
def eidx(u,v): return u*(n-1)+(v if v<u else v-1)
B=(n-1)**2
t=time.time()
codes=np.arange(1<<B,dtype=np.uint32)
# view code: bits of full graph code >> (n-1), i.e. full-code bit e maps to view bit e-(n-1)
best=codes.copy()
for p in itertools.permutations(range(1,n)):
    perm=(0,)+p
    if perm==tuple(range(n)): continue
    out=np.zeros_like(codes)
    for u in range(1,n):
        for v in range(n):
            if u==v: continue
            b=eidx(u,v)-(n-1); nb=eidx(perm[u],perm[v])-(n-1)
            out|=((codes>>np.uint32(b))&np.uint32(1))<<np.uint32(nb)
    np.minimum(best,out,out=best)
print('canon done',time.time()-t,flush=True)
u,inv=np.unique(best,return_inverse=True)
print('nviews',len(u),flush=True)
inv.astype(np.uint32).tofile(f'view{n}.bin'); u.astype(np.uint32).tofile(f'vrep{n}.bin')
