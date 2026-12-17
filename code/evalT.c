#include <stdio.h>
#include <stdlib.h>
#include "bidir.h"
#include "bidirnull.h"
int main(int argc,char**argv){
  double thr=atof(argv[1]); int usenull=atoi(argv[2]); int n,m; double worst=9; long tot=0,nb=0;
  while(scanf("%d %d",&n,&m)==2){
    uint8_t A[8][8]; memset(A,0,sizeof A); int d[8]={0};
    for(int k=0;k<m;k++){int u,v; if(scanf("%d %d",&u,&v)!=2) return 1; A[u][v]=1; d[v]++;}
    int src=-1,star=(m==2); for(int u=0;u<n;u++)for(int v=0;v<n;v++) if(A[u][v]){ if(src<0)src=u; else if(src!=u) star=0; }
    int m1=0,m2=0; for(int v=0;v<n;v++){ if(d[v]>m1){m2=m1;m1=d[v];} else if(d[v]>m2) m2=d[v]; }
    if(m1+m2==0||star) continue; tot++;
    long cnt[8]; long T= usenull? bnull_counts(n,A,cnt): bidir_counts(n,A,cnt);
    double s=0; for(int v=0;v<n;v++) s+=(double)cnt[v]*d[v]; double r=s/T/(m1+m2);
    if(r<worst) worst=r;
    if(r<thr-1e-12){ nb++; if(nb<=30){ printf("%.5f n=%d E",r,n); for(int u=0;u<n;u++)for(int v=0;v<n;v++) if(A[u][v]) printf(" %d%d",u,v); printf("\n"); } }
  }
  printf("graphs %ld worst %.6f below %ld\n",tot,worst,nb); return 0; }
