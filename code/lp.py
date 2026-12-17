import numpy as np, itertools, sys, time
import highspy
from scipy.sparse import coo_matrix

def eidx(n,u,v): return u*(n-1)+(v if v<u else v-1)

def perm_code(n, codes, perm):
    # relabel vertex u -> perm[u]
    out = np.zeros_like(codes)
    for u in range(n):
        for v in range(n):
            if u==v: continue
            b=(codes>>eidx(n,u,v))&1
            out |= b<<eidx(n,perm[u],perm[v])
    return out

def build(n):
    E=n*(n-1); N=1<<E
    codes=np.arange(N,dtype=np.int64)
    # views: graphs where vertex 0 has no out-edges => codes with low n-1 bits zero
    vcodes=np.arange(1<<((n-1)**2),dtype=np.int64)<<(n-1)
    best=vcodes.copy()
    for p in itertools.permutations(range(1,n)):
        perm=(0,)+p
        best=np.minimum(best,perm_code(n,vcodes,perm))
    vuniq,vinv=np.unique(best,return_inverse=True)
    nv=len(vuniq)
    # graph classes
    gbest=codes.copy()
    for perm in itertools.permutations(range(n)):
        gbest=np.minimum(gbest,perm_code(n,codes,perm))
    greps=np.unique(gbest)
    ng=len(greps)
    G=greps
    indeg=np.zeros((ng,n),dtype=np.int64)
    view=np.zeros((ng,n),dtype=np.int64)
    for v in range(n):
        for u in range(n):
            if u!=v: indeg[:,v]+=(G>>eidx(n,u,v))&1
    for i in range(n):
        perm=list(range(n)); perm[0]=i; perm[i]=0
        c=perm_code(n,G,perm)
        c=(c>>(n-1))
        view[:,i]=vinv[c]
    return dict(n=n,nv=nv,vuniq=vuniq,G=G,indeg=indeg,view=view)

OPTS={}
def solve(D, exact=False, extra=None, verbose=False):
    n=D['n']; nv=D['nv']; G=D['G']; indeg=D['indeg']; view=D['view']
    srt=-np.sort(-indeg,axis=1); top2=srt[:,0]+srt[:,1]
    ng=len(G)
    # vars: f_0..f_{nv-1}, alpha
    h=highspy.Highs(); h.setOptionValue("output_flag",verbose)
    for k,v in (OPTS or {}).items(): h.setOptionValue(k,v)
    inf=highspy.kHighsInf
    lp=highspy.HighsLp()
    nvar=nv+1
    lp.num_col_=nvar
    cost=np.zeros(nvar); cost[-1]=-1
    lp.col_cost_=cost
    lp.col_lower_=np.zeros(nvar); ub=np.ones(nvar); ub[-1]=1.0; lp.col_upper_=ub
    rows=[];cols=[];vals=[];lo=[];hi=[]
    r=0
    for g in range(ng):
        # sum constraint
        for i in range(n): rows.append(r);cols.append(view[g,i]);vals.append(1.0)
        lo.append(2.0 if exact else -inf); hi.append(2.0); r+=1
        if top2[g]>0:
            for i in range(n):
                if indeg[g,i]>0: rows.append(r);cols.append(view[g,i]);vals.append(float(indeg[g,i]))
            rows.append(r);cols.append(nv);vals.append(-float(top2[g]))
            lo.append(0.0); hi.append(inf); r+=1
    A=coo_matrix((vals,(rows,cols)),shape=(r,nvar)).tocsc()  # duplicates summed
    lp.num_row_=r; lp.row_lower_=np.array(lo); lp.row_upper_=np.array(hi)
    lp.a_matrix_.format_=highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_=A.indptr; lp.a_matrix_.index_=A.indices; lp.a_matrix_.value_=A.data
    h.passModel(lp); h.run()
    sol=h.getSolution(); info=h.getInfo()
    x=np.array(sol.col_value); y=np.array(sol.row_dual)
    return -info.objective_function_value, x, y, h

if __name__=='__main__':
    n=int(sys.argv[1])
    t=time.time(); D=build(n); print('n',n,'views',D['nv'],'graphs',len(D['G']),'build',time.time()-t)
    for ex in (False,True):
        a,x,y,h=solve(D,exact=ex)
        print('exact' if ex else 'atmost2', a)

def get(n):
    """Build (or load cached) LP data for n agents."""
    import os, pickle
    fn=f'D{n}.pkl'
    if os.path.exists(fn): return pickle.load(open(fn,'rb'))
    D=build(n); pickle.dump(D,open(fn,'wb')); return D
