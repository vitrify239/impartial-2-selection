import lp, numpy as np, pickle, sys
from feat import adj, solve_keys
def keys_for(n,G,kind):
    out=[]
    for c in G:
        A=adj(n,int(c)); d=A.sum(0); row=[]
        for i in range(n):
            if kind=='degvote':
                s=tuple(sorted(((int(d[j]-A[i,j]),int(A[j,i])) for j in range(n) if j!=i),reverse=True))
                k=(int(d[i]),s)
            elif kind=='degvote_top2':
                s=tuple(sorted(((int(d[j]-A[i,j]),int(A[j,i])) for j in range(n) if j!=i),reverse=True))
                k=(int(d[i]),s[:2])
            elif kind=='degvote_top3':
                s=tuple(sorted(((int(d[j]-A[i,j]),int(A[j,i])) for j in range(n) if j!=i),reverse=True))
                k=(int(d[i]),s[:3])
            row.append(k)
        out.append(row)
    return out
for n in (4,5):
    D=lp.get(n)
    for kind in sys.argv[1:]:
        K=keys_for(n,D['G'],kind)
        for ex in (False,True):
            a,allk,x=solve_keys(n,D['G'],K,ex)
            print(n,kind,'exact' if ex else 'atmost',len(allk),round(a,6),flush=True)
