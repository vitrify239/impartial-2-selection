import lp, numpy as np, highspy, pickle, sys
from scipy.sparse import coo_matrix
from feat import adj
from canon import describe
def mip(D,b,lam,alpha,obj,timelimit=600):
    n=D['n']; nv=D['nv']; G=D['G']; indeg=D['indeg']; view=D['view']
    srt=-np.sort(-indeg,axis=1); top2=srt[:,0]+srt[:,1]
    rows=[];cols=[];vals=[];lo=[];hi=[];r=0; inf=highspy.kHighsInf
    for g in range(len(G)):
        bs=sum(b[view[g,i]] for i in range(n))
        for i in range(n): rows.append(r);cols.append(view[g,i]);vals.append(1.0)
        lo.append(-inf);hi.append(np.floor((2.0-lam*bs)/(1-lam)+1e-9));r+=1
        if top2[g]>0:
            bv=sum(indeg[g,i]*b[view[g,i]] for i in range(n))
            for i in range(n):
                if indeg[g,i]>0: rows.append(r);cols.append(view[g,i]);vals.append(float(indeg[g,i]))
            lo.append((alpha*top2[g]-lam*bv)/(1-lam)-1e-7);hi.append(inf);r+=1
    A=coo_matrix((vals,(rows,cols)),shape=(r,nv)).tocsc()
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('time_limit',float(timelimit))
    L=highspy.HighsLp();L.num_col_=nv;L.num_row_=r;L.col_cost_=np.array(obj,float)
    L.col_lower_=np.zeros(nv);L.col_upper_=np.ones(nv);L.row_lower_=np.array(lo);L.row_upper_=np.array(hi)
    L.integrality_=[highspy.HighsVarType.kInteger]*nv
    L.a_matrix_.format_=highspy.MatrixFormat.kColwise;L.a_matrix_.start_=A.indptr;L.a_matrix_.index_=A.indices;L.a_matrix_.value_=A.data
    h.passModel(L);h.run(); return h.getModelStatus(),np.array(h.getSolution().col_value)
if __name__=='__main__':
    n=int(sys.argv[1]); lam=float(sys.argv[2]) if len(sys.argv)>2 else 0.75
    D=lp.get(n)
    b=__import__('mix').get_bidir(n)
    st,x=mip(D,b,lam,0.75,np.ones(D['nv']))
    print(st, x.sum() if x.size else None)
    if x.size and st==highspy.HighsModelStatus.kOptimal:
        np.save(f'm2det{n}.npy',np.round(x))
        for v,c in enumerate(D['vuniq']):
            if x[v]>0.5: print('SEL bidir',round(b[v],4), describe(n,c))
