import lp, numpy as np, highspy, pickle, sys
from scipy.sparse import coo_matrix
from feat import adj
from canon import describe
def patch_lp(D,b,alpha=0.75):
    # minimize sum |f-b| ; vars f (nv), u (nv) with u>=f-b, u>=b-f
    n=D['n']; nv=D['nv']; G=D['G']; indeg=D['indeg']; view=D['view']
    srt=-np.sort(-indeg,axis=1); top2=srt[:,0]+srt[:,1]
    rows=[];cols=[];vals=[];lo=[];hi=[];r=0; inf=highspy.kHighsInf
    for g in range(len(G)):
        for i in range(n): rows.append(r);cols.append(view[g,i]);vals.append(1.0)
        lo.append(-inf);hi.append(2.0);r+=1
        if top2[g]>0:
            for i in range(n):
                if indeg[g,i]>0: rows.append(r);cols.append(view[g,i]);vals.append(float(indeg[g,i]))
            lo.append(alpha*top2[g]);hi.append(inf);r+=1
    for v in range(nv):
        rows+= [r,r]; cols+=[nv+v,v]; vals+=[1.0,-1.0]; lo.append(-b[v]); hi.append(inf); r+=1
        rows+= [r,r]; cols+=[nv+v,v]; vals+=[1.0,1.0]; lo.append(b[v]); hi.append(inf); r+=1
    A=coo_matrix((vals,(rows,cols)),shape=(r,2*nv)).tocsc()
    h=highspy.Highs();h.setOptionValue('output_flag',False)
    L=highspy.HighsLp();L.num_col_=2*nv;L.num_row_=r;c=np.concatenate([np.zeros(nv),np.ones(nv)]);L.col_cost_=c
    L.col_lower_=np.zeros(2*nv);L.col_upper_=np.concatenate([np.ones(nv),np.full(nv,inf)]);L.row_lower_=np.array(lo);L.row_upper_=np.array(hi)
    L.a_matrix_.format_=highspy.MatrixFormat.kColwise;L.a_matrix_.start_=A.indptr;L.a_matrix_.index_=A.indices;L.a_matrix_.value_=A.data
    h.passModel(L);h.run(); x=np.array(h.getSolution().col_value); return h.getModelStatus(),x[:nv]
if __name__=='__main__':
    n=int(sys.argv[1]); D=lp.get(n)
    b=__import__('mix').get_bidir(n).copy()
    from feat import adj
    for v,c in enumerate(D['vuniq']):
        A=adj(n,int(c))
        if A[:,0].sum()==0: b[v]=0
    st,f=patch_lp(D,b)
    print(st,'L1 change',np.abs(f-b).sum())
    for v,c in enumerate(D['vuniq']):
        if abs(f[v]-b[v])>1e-7: print(f'{b[v]:.4f} -> {f[v]:.4f}', describe(n,c))
