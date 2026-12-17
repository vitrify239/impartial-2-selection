// output bidir probabilities per view: reads rowsNc.bin, writes bview{n}.bin (double per view id, -1 if unseen)
#include <stdio.h>
#include <stdlib.h>
#include "bidir.h"
#include "bidirnull.h"
static int n; static int eidx(int u,int v){return u*(n-1)+(v<u?v:v-1);}
int main(int argc,char**argv){
  n=atoi(argv[1]); int nv=atoi(argv[2]); char fn[64]; sprintf(fn,"rows%dc.bin",n);
  FILE*f=fopen(fn,"rb"); int rs=4*n+n+4; unsigned char buf[64]; long cnt[8];
  double *bv=malloc(sizeof(double)*nv); for(int i=0;i<nv;i++)bv[i]=-1; long bad=0;
  while(fread(buf,1,rs,f)==rs){
    uint32_t code; memcpy(&code,buf+5*n,4); uint32_t vid[8]; memcpy(vid,buf,4*n);
    uint8_t A[8][8]; memset(A,0,sizeof A);
    for(int u=0;u<n;u++)for(int v=0;v<n;v++) if(u!=v && (code>>eidx(u,v)&1)) A[u][v]=1;
    long T=bnull_counts(n,A,cnt);
    // rows' vertex order is sorted, so recompute views per vertex is needed: instead match by multiset -> recompute view ids here is complex;
    // we rely on python to map; output per-row counts in vertex order of 'code'
    fwrite(cnt,8,n,stdout);
  }
  return 0;
}
