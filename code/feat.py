import lp, numpy as np, pickle, sys, highspy
from scipy.sparse import coo_matrix
def eidx(n,u,v): return u*(n-1)+(v if v<u else v-1)
def adj(n,c):
    A=np.zeros((n,n),dtype=int)
    for u in range(n):
        for v in range(n):
            if u!=v and (c>>eidx(n,u,v))&1: A[u,v]=1
    return A
def keys_for(n,G,kind):
    out=[]
    for c in G:
        A=adj(n,int(c)); d=A.sum(0)
        row=[]
        for i in range(n):
            dm=[int(d[j]-A[i,j]) for j in range(n) if j!=i]
            s=tuple(sorted(dm,reverse=True))
            if kind=='full': k=(int(d[i]),s)
            elif kind=='top2': k=(int(d[i]),s[:2])
            elif kind=='top1': k=(int(d[i]),s[:1])
            elif kind=='top3': k=(int(d[i]),s[:3])
            row.append(k)
        out.append(row)
    return out
def solve_keys(n,G,keys,exact):
    allk=sorted(set(k for r in keys for k in r)); kid={k:i for i,k in enumerate(allk)}
    nv=len(allk)
    rows=[];cols=[];vals=[];lo=[];hi=[];r=0
    for g,row in enumerate(keys):
        d=[k[0] for k in row]; t=sorted(d,reverse=True); top2=t[0]+t[1]
        for i in range(n): rows.append(r);cols.append(kid[row[i]]);vals.append(1.0)
        lo.append(2.0 if exact else -highspy.kHighsInf);hi.append(2.0);r+=1
        if top2>0:
            for i in range(n):
                if d[i]>0: rows.append(r);cols.append(kid[row[i]]);vals.append(float(d[i]))
            rows.append(r);cols.append(nv);vals.append(-float(top2));lo.append(0.0);hi.append(highspy.kHighsInf);r+=1
    A=coo_matrix((vals,(rows,cols)),shape=(r,nv+1)).tocsc()
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('solver','ipm')
    L=highspy.HighsLp();L.num_col_=nv+1;L.num_row_=r
    c=np.zeros(nv+1);c[-1]=-1;L.col_cost_=c;L.col_lower_=np.zeros(nv+1);L.col_upper_=np.ones(nv+1)
    L.row_lower_=np.array(lo);L.row_upper_=np.array(hi)
    L.a_matrix_.format_=highspy.MatrixFormat.kColwise;L.a_matrix_.start_=A.indptr;L.a_matrix_.index_=A.indices;L.a_matrix_.value_=A.data
    h.passModel(L);h.run()
    x=np.array(h.getSolution().col_value)
    return -h.getInfo().objective_function_value, allk, x
if __name__=='__main__':
    for n in (3,4,5):
        D=lp.get(n)
        for kind in ('full','top2','top1'):
            K=keys_for(n,D['G'],kind)
            for ex in (False,True):
                a,allk,x=solve_keys(n,D['G'],K,ex)
                print(n,kind,'exact' if ex else 'atmost',len(allk),round(a,6),flush=True)
