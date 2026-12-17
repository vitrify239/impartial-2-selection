import load, ipatch, numpy as np, sys
load.PREFIX='n'
n=int(sys.argv[1]); D=load.load(n)
bb=D['b'].copy(); bb[D['vdeg']==0]=0
vtab=np.fromfile(f'view{n}.bin',dtype=np.uint32)
vstar=int(vtab[3]); P={vstar}
for level in range(6):
    st,f,touch=ipatch.solve_patch(D,bb,P)
    print('level',level,'|P|',len(P),'touched rows',len(touch),st,flush=True)
    if f is not None: break
    newP=set(D['views'][touch].ravel().tolist()); newP={v for v in newP if D['vdeg'][v]>0}
    P|=newP
ch=np.where(np.abs(f-bb)>1e-9)[0]; print('L1',np.abs(f-bb).sum(),'changed',len(ch))
for v in ch: print(f'{bb[v]:.4f} -> {f[v]:.4f}', ipatch.describe_view(n,D['vrep'][v]))
np.save(f'npatched{n}.npy',f)
