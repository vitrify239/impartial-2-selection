import lp, numpy as np, highspy, pickle, sys
from scipy.sparse import coo_matrix
from feat import adj
from mech import bidir
def base_probs(D, mech):
    n=D['n']; b=np.full(D['nv'],np.nan)
    for g,c in enumerate(D['G']):
        A=adj(n,int(c)); p=mech(A,n)
        for i in range(n):
            v=D['view'][g,i]
            if np.isnan(b[v]): b[v]=p[i]
            else: assert abs(b[v]-p[i])<1e-9
    return b
def lp_mix(D,b,lam,exact=False):
    # p = lam*b + (1-lam)*f ; maximize alpha
    n=D['n']; nv=D['nv']; G=D['G']; indeg=D['indeg']; view=D['view']
    srt=-np.sort(-indeg,axis=1); top2=srt[:,0]+srt[:,1]
    rows=[];cols=[];vals=[];lo=[];hi=[];r=0; inf=highspy.kHighsInf
    for g in range(len(G)):
        bs=sum(b[view[g,i]] for i in range(n))
        for i in range(n): rows.append(r);cols.append(view[g,i]);vals.append(1-lam)
        lo.append((2.0-lam*bs) if exact else -inf);hi.append(2.0-lam*bs);r+=1
        if top2[g]>0:
            bv=sum(indeg[g,i]*b[view[g,i]] for i in range(n))
            for i in range(n):
                if indeg[g,i]>0: rows.append(r);cols.append(view[g,i]);vals.append((1-lam)*float(indeg[g,i]))
            rows.append(r);cols.append(nv);vals.append(-float(top2[g]))
            lo.append(-lam*bv);hi.append(inf);r+=1
    A=coo_matrix((vals,(rows,cols)),shape=(r,nv+1)).tocsc()
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('solver','ipm')
    L=highspy.HighsLp();L.num_col_=nv+1;L.num_row_=r;c=np.zeros(nv+1);c[-1]=-1;L.col_cost_=c
    L.col_lower_=np.zeros(nv+1);L.col_upper_=np.ones(nv+1);L.row_lower_=np.array(lo);L.row_upper_=np.array(hi)
    L.a_matrix_.format_=highspy.MatrixFormat.kColwise;L.a_matrix_.start_=A.indptr;L.a_matrix_.index_=A.indices;L.a_matrix_.value_=A.data
    h.passModel(L);h.run(); x=np.array(h.getSolution().col_value); return x[-1],x[:-1]
if __name__=='__main__':
    for n in (3,4,5):
        D=lp.get(n)
        b=base_probs(D,bidir); np.save(f'bidir{n}.npy',b)
        for lam in (0.5,0.6,0.7,0.75,0.8,0.9):
            a,f=lp_mix(D,b,lam); print(n,lam,round(a,6),flush=True)

def get_bidir(n):
    import os
    fn=f'bidir{n}.npy'
    if not os.path.exists(fn): np.save(fn, base_probs(lp.get(n), bidir))
    return np.load(fn)
