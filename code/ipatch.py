import numpy as np, highspy, sys, time, load
from scipy.sparse import coo_matrix
inf=highspy.kHighsInf
def describe_view(n,code):
    # view code -> full code with vertex 0 having no out-edges
    c=int(code)<<(n-1)
    E=[]; d0=0; vot=[]
    for u in range(n):
        for v in range(n):
            if u!=v and (c>>load.eidx(n,u,v))&1:
                if v==0: vot.append(u)
                else: E.append(f"{u}{v}")
    return f"voters={vot} E={E}"
def solve_patch(D,bb,P,alpha=0.75):
    n=D['n']; V=D['views']; Dg=D['deg']
    P=np.array(sorted(P)); pid=-np.ones(D['nv'],dtype=np.int64); pid[P]=np.arange(len(P))
    touch=np.where((pid[V]>=0).any(1))[0]
    m=len(P); rows=[];cols=[];vals=[];lo=[];hi=[];r=0
    top=-np.sort(-Dg,axis=1); top2=top[:,0]+top[:,1]
    for g in touch:
        fs=0.0; fv=0.0
        for i in range(n):
            v=V[g,i]
            if pid[v]>=0:
                rows.append(r);cols.append(pid[v]);vals.append(1.0)
            else: fs+=bb[v]
        lo.append(-inf);hi.append(2.0-fs);r+=1
        if top2[g]>0:
            for i in range(n):
                v=V[g,i]
                if pid[v]>=0:
                    if Dg[g,i]>0: rows.append(r);cols.append(pid[v]);vals.append(float(Dg[g,i]))
                else: fv+=bb[v]*Dg[g,i]
            lo.append(alpha*top2[g]-fv);hi.append(inf);r+=1
    for k,v in enumerate(P):
        rows+=[r,r];cols+=[m+k,k];vals+=[1.0,-1.0];lo.append(-bb[v]);hi.append(inf);r+=1
        rows+=[r,r];cols+=[m+k,k];vals+=[1.0,1.0];lo.append(bb[v]);hi.append(inf);r+=1
    A=coo_matrix((vals,(rows,cols)),shape=(r,2*m)).tocsc()
    h=highspy.Highs();h.setOptionValue('output_flag',False)
    L=highspy.HighsLp();L.num_col_=2*m;L.num_row_=r;L.col_cost_=np.concatenate([np.zeros(m),np.ones(m)])
    L.col_lower_=np.zeros(2*m);L.col_upper_=np.concatenate([np.ones(m),np.full(m,inf)]);L.row_lower_=np.array(lo);L.row_upper_=np.array(hi)
    L.a_matrix_.format_=highspy.MatrixFormat.kColwise;L.a_matrix_.start_=A.indptr;L.a_matrix_.index_=A.indices;L.a_matrix_.value_=A.data
    h.passModel(L);h.run()
    st=h.getModelStatus()
    if st!=highspy.HighsModelStatus.kOptimal: return st,None,touch
    x=np.array(h.getSolution().col_value)[:m]; f=bb.copy(); f[P]=x; return st,f,touch
if __name__=='__main__':
    n=int(sys.argv[1]); D=load.load(n)
    bb=D['b'].copy(); bb[D['vdeg']==0]=0
    vtab=np.fromfile(f'view{n}.bin',dtype=np.uint32)
    vstar=int(vtab[3]); P={vstar}
    for level in range(6):
        st,f,touch=solve_patch(D,bb,P)
        print('level',level,'|P|',len(P),'touched rows',len(touch),st,flush=True)
        if f is not None: break
        newP=set(D['views'][touch].ravel().tolist()); newP={v for v in newP if D['vdeg'][v]>0}
        P|=newP
    if f is not None:
        np.save(f'patched{n}.npy',f)
        ch=np.where(np.abs(f-bb)>1e-9)[0]; print('L1',np.abs(f-bb).sum(),'changed',len(ch))
        for v in ch: print(f'{bb[v]:.4f} -> {f[v]:.4f}', describe_view(n,D['vrep'][v]))
