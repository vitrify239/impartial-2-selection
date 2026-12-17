import lp, numpy as np, highspy, pickle, sys
from scipy.sparse import coo_matrix
from feat import adj
def lp_fixed(D, alpha, obj, exact=False):
    n=D['n']; nv=D['nv']; G=D['G']; indeg=D['indeg']; view=D['view']
    srt=-np.sort(-indeg,axis=1); top2=srt[:,0]+srt[:,1]
    rows=[];cols=[];vals=[];lo=[];hi=[];r=0
    for g in range(len(G)):
        for i in range(n): rows.append(r);cols.append(view[g,i]);vals.append(1.0)
        lo.append(2.0 if exact else -highspy.kHighsInf);hi.append(2.0);r+=1
        if top2[g]>0:
            for i in range(n):
                if indeg[g,i]>0: rows.append(r);cols.append(view[g,i]);vals.append(float(indeg[g,i]))
            lo.append(alpha*top2[g]-1e-9);hi.append(highspy.kHighsInf);r+=1
    A=coo_matrix((vals,(rows,cols)),shape=(r,nv)).tocsc()
    h=highspy.Highs();h.setOptionValue('output_flag',False)
    L=highspy.HighsLp();L.num_col_=nv;L.num_row_=r;L.col_cost_=np.array(obj,float)
    L.col_lower_=np.zeros(nv);L.col_upper_=np.ones(nv);L.row_lower_=np.array(lo);L.row_upper_=np.array(hi)
    L.a_matrix_.format_=highspy.MatrixFormat.kColwise;L.a_matrix_.start_=A.indptr;L.a_matrix_.index_=A.indices;L.a_matrix_.value_=A.data
    h.passModel(L);h.run(); return h.getModelStatus(), np.array(h.getSolution().col_value)
def describe(n,c):
    A=adj(n,int(c)); d=A.sum(0)
    # vertex 0 is the agent; show in-voters, and others' indegree (excluding agent's votes = A has none from 0)
    voters=[j for j in range(1,n) if A[j,0]]
    oth=[(j,int(d[j])) for j in range(1,n)]
    E=[f"{u}{w}" for u in range(1,n) for w in range(1,n) if A[u,w]]
    return f"d0={d[0]} voters={voters} others={oth} E={E}"
if __name__=='__main__':
    n=int(sys.argv[1]); D=lp.get(n)
    st,x=lp_fixed(D,0.75,np.ones(D['nv']))
    print(st, x.sum())
    for v,c in enumerate(D['vuniq']):
        if x[v]>1e-7: print(round(x[v],4), describe(n,c))
