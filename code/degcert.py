import lp, numpy as np, highspy
from scipy.sparse import coo_matrix
from feat import adj, keys_for
n=3; D=lp.get(n); K=keys_for(n,D['G'],'full')
allk=sorted(set(k for r in K for k in r)); kid={k:i for i,k in enumerate(allk)}; nv=len(allk)
rows=[];cols=[];vals=[];lo=[];hi=[];r=0;meta=[]
for g,row in enumerate(K):
    d=[k[0] for k in row]; t=sorted(d,reverse=True); top2=t[0]+t[1]
    for i in range(n): rows.append(r);cols.append(kid[row[i]]);vals.append(1.0)
    lo.append(-highspy.kHighsInf);hi.append(2.0);r+=1;meta.append(('sum',g))
    if top2>0:
        for i in range(n):
            if d[i]>0: rows.append(r);cols.append(kid[row[i]]);vals.append(float(d[i]))
        rows.append(r);cols.append(nv);vals.append(-float(top2));lo.append(0.0);hi.append(highspy.kHighsInf);r+=1;meta.append(('ratio',g))
A=coo_matrix((vals,(rows,cols)),shape=(r,nv+1)).tocsc()
h=highspy.Highs();h.setOptionValue('output_flag',False)
L=highspy.HighsLp();L.num_col_=nv+1;L.num_row_=r;c=np.zeros(nv+1);c[-1]=-1;L.col_cost_=c
L.col_lower_=np.zeros(nv+1);L.col_upper_=np.ones(nv+1);L.row_lower_=np.array(lo);L.row_upper_=np.array(hi)
L.a_matrix_.format_=highspy.MatrixFormat.kColwise;L.a_matrix_.start_=A.indptr;L.a_matrix_.index_=A.indices;L.a_matrix_.value_=A.data
h.passModel(L);h.run(); y=np.array(h.getSolution().row_dual); print('alpha',-h.getInfo().objective_function_value)
for j,(kind,g) in enumerate(meta):
    if abs(y[j])>1e-9:
        Ad=adj(n,int(D['G'][g])); E=[f"{u}->{v}" for u in range(n) for v in range(n) if Ad[u,v]]
        print(kind, round(y[j],4), E, 'features', K[g])
