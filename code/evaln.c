#include <stdio.h>
#include <stdlib.h>
#include "bidir.h"
#include "bidirnull.h"
static int n; static int eidx(int u,int v){return u*(n-1)+(v<u?v:v-1);}
int main(int argc,char**argv){
  n=atoi(argv[1]); double thr=atof(argv[2]); char fn[64]; sprintf(fn,"rows%dc.bin",n);
  FILE*f=fopen(fn,"rb"); int rs=4*n+n+4; unsigned char buf[64]; long cnt[8]; double worst=9; long nb=0, tot=0;
  while(fread(buf,1,rs,f)==rs){
    uint32_t code; memcpy(&code,buf+5*n,4);
    uint8_t A[8][8]; int d[8]={0}; memset(A,0,sizeof A);
    for(int u=0;u<n;u++)for(int v=0;v<n;v++) if(u!=v && (code>>eidx(u,v)&1)){A[u][v]=1;d[v]++;}
    int m1=0,m2=0; for(int v=0;v<n;v++){ if(d[v]>m1){m2=m1;m1=d[v];} else if(d[v]>m2) m2=d[v]; }
    if(m1+m2==0) continue; tot++;
    long T=(getenv("NULLV")?bnull_counts(n,A,cnt):bidir_counts(n,A,cnt)); double s=0; for(int v=0;v<n;v++) s+=(double)cnt[v]*d[v];
    double r=s/T/(m1+m2); if(r<worst) worst=r;
    if(r<thr-1e-12){ nb++; if(nb<=40){ printf("%.4f deg",r); for(int v=0;v<n;v++)printf(" %d",d[v]); printf(" E"); for(int u=0;u<n;u++)for(int v=0;v<n;v++) if(A[u][v]) printf(" %d%d",u,v); printf("\n");} }
  }
  printf("graphs %ld worst %.6f below_thr %ld\n",tot,worst,nb); return 0;
}
