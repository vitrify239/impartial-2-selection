from advlb import configs, lb
import sys
for D1 in range(1,8):
    for D2 in range(1,D1+1):
        if D1+D2+2>10: continue
        w=min((float(lb(D1,D2,*c)/(D1+D2)),c) for c in configs(D1,D2))
        print(D1,D2,round(w[0],4),w[1],'OK' if w[0]>=0.75 else 'FAIL',flush=True)
