// Monte Carlo bidir on larger graphs + hill-climb adversarial search (excluding pure 2-star)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define MAXN 48
static int n; static unsigned char A[MAXN][MAXN];
static uint64_t rs=88172645463325252ULL; static inline uint64_t xr(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static int pm(const int*ord,int dir){ // dir=+1 forward, -1 reverse
  int w=-1,d=0; int idx0= dir>0?0:n-1; w=ord[idx0];
  static int seen[MAXN]; int ns=0; seen[ns++]=w;
  for(int t=1;t<n;t++){ int i= dir>0?ord[t]:ord[n-1-t]; int s=0,tt=0;
    for(int q=0;q<ns;q++){int j=seen[q]; if(A[j][i]){tt++; if(j!=w) s++;}}
    if(s>=d){w=i;d=tt;} seen[ns++]=i; }
  return d>0?w:-1; }
static double ratio(int samples){
  int deg[MAXN]={0}; for(int u=0;u<n;u++)for(int v=0;v<n;v++) deg[v]+=A[u][v];
  int m1=0,m2=0; for(int v=0;v<n;v++){ if(deg[v]>m1){m2=m1;m1=deg[v];} else if(deg[v]>m2) m2=deg[v]; }
  if(m1+m2==0) return 9;
  int ord[MAXN]; for(int i=0;i<n;i++)ord[i]=i; double tot=0;
  for(int s=0;s<samples;s++){ for(int i=n-1;i>0;i--){int j=xr()%(i+1);int t=ord[i];ord[i]=ord[j];ord[j]=t;}
    int f=pm(ord,1), r=pm(ord,-1); double v=0; if(f>=0)v+=deg[f]; if(r>=0&&r!=f)v+=deg[r]; tot+=v; }
  return tot/samples/(m1+m2); }
int main(int argc,char**argv){ n=atoi(argv[1]); int iters=atoi(argv[2]); int samp=atoi(argv[3]); rs^=atoi(argv[4])*2654435761ULL; double p=atof(argv[5]);
  memset(A,0,sizeof A); for(int u=0;u<n;u++)for(int v=0;v<n;v++) if(u!=v && (xr()%10000)<p*10000) A[u][v]=1;
  double cur=ratio(samp);
  for(int it=0;it<iters;it++){
    int k=1+xr()%3; int us[3],vs[3];
    for(int q=0;q<k;q++){ do{us[q]=xr()%n; vs[q]=xr()%n;}while(us[q]==vs[q]); A[us[q]][vs[q]]^=1; }
    double r=ratio(samp);
    if(r<=cur+0.002){cur=r;} else for(int q=k-1;q>=0;q--) A[us[q]][vs[q]]^=1;
    if(it%200==0){ int deg[MAXN]={0},m1=0,m2=0,E=0; for(int u=0;u<n;u++)for(int v=0;v<n;v++){deg[v]+=A[u][v];E+=A[u][v];} for(int v=0;v<n;v++){ if(deg[v]>m1){m2=m1;m1=deg[v];} else if(deg[v]>m2) m2=deg[v]; }
      printf("it %d ratio %.4f D1=%d D2=%d edges=%d\n",it,cur,m1,m2,E); fflush(stdout);} }
  // final accurate
  printf("final accurate ratio %.5f\n",ratio(200000));
  return 0; }
