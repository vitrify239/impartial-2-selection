import numpy as np, highspy, sys, time
from scipy.sparse import csr_matrix, vstack, hstack
n=int(sys.argv[1]); exact=(len(sys.argv)>2 and sys.argv[2]=='exact')
solver=sys.argv[3] if len(sys.argv)>3 else 'ipm'
dt=np.dtype([('v','<u4',(n,)),('d','u1',(n,)),('code','<u4')])
R=np.fromfile(f'rows{n}c.bin',dtype=dt)
V=R['v'].astype(np.int64); Dg=R['d'].astype(np.float64)
nv=int(np.fromfile(f'vrep{n}.bin',dtype=np.uint32).shape[0])
m=len(R); print('rows',m,'nv',nv,flush=True)
srt=-np.sort(-Dg,axis=1); top2=srt[:,0]+srt[:,1]
ri=np.repeat(np.arange(m),n)
S=csr_matrix((np.ones(m*n),(ri,V.ravel())),shape=(m,nv+1))
keep=top2>0
Rr=csr_matrix((Dg.ravel(),(ri,V.ravel())),shape=(m,nv+1))[keep]
Rr=Rr+csr_matrix((-top2[keep],(np.arange(keep.sum()),np.full(keep.sum(),nv))),shape=(keep.sum(),nv+1))
A=vstack([S,Rr]).tocsc(); A.sum_duplicates(); A.eliminate_zeros()
inf=highspy.kHighsInf
lo=np.concatenate([np.full(m,2.0 if exact else -inf),np.zeros(keep.sum())])
hi=np.concatenate([np.full(m,2.0),np.full(keep.sum(),inf)])
h=highspy.Highs(); h.setOptionValue('solver',solver); h.setOptionValue('threads',4)
L=highspy.HighsLp(); L.num_col_=nv+1; L.num_row_=A.shape[0]
c=np.zeros(nv+1); c[-1]=-1; L.col_cost_=c; L.col_lower_=np.zeros(nv+1); L.col_upper_=np.ones(nv+1)
L.row_lower_=lo; L.row_upper_=hi
L.a_matrix_.format_=highspy.MatrixFormat.kColwise; L.a_matrix_.start_=A.indptr; L.a_matrix_.index_=A.indices; L.a_matrix_.value_=A.data
t=time.time(); h.passModel(L); h.run()
x=np.array(h.getSolution().col_value); y=np.array(h.getSolution().row_dual)
print('RESULT n',n,'exact' if exact else 'atmost', x[-1], -h.getInfo().objective_function_value, time.time()-t,flush=True)
np.save(f'x{n}{"e" if exact else "a"}.npy',x); np.save(f'y{n}{"e" if exact else "a"}.npy',y)
