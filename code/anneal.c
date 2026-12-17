// adversarial search for graphs minimizing bidir ratio, excluding 2-leaf-star-plus-isolated
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include "bidir.h"
static int n;
static int is_star(uint8_t A[8][8]){ int e=0,src=-1; for(int u=0;u<n;u++)for(int v=0;v<n;v++) if(A[u][v]){e++; if(src<0)src=u; else if(src!=u) return 0;} return e==2; }
static double ratio(uint8_t A[8][8]){ long cnt[8]; int d[8]={0}; for(int u=0;u<n;u++)for(int v=0;v<n;v++) d[v]+=A[u][v];
  int m1=0,m2=0; for(int v=0;v<n;v++){ if(d[v]>m1){m2=m1;m1=d[v];} else if(d[v]>m2) m2=d[v]; }
  if(m1+m2==0) return 9; if(is_star(A)) return 9;
  long T=bidir_counts(n,A,cnt); double s=0; for(int v=0;v<n;v++) s+=(double)cnt[v]*d[v]; return s/T/(m1+m2); }
int main(int argc,char**argv){ n=atoi(argv[1]); int iters=atoi(argv[2]); int restarts=atoi(argv[3]); srand(atoi(argv[4]));
  double gbest=9;
  for(int rs=0;rs<restarts;rs++){
    uint8_t A[8][8]; memset(A,0,sizeof A); double p=(rand()%100)/100.0*0.6;
    for(int u=0;u<n;u++)for(int v=0;v<n;v++) if(u!=v && rand()<p*RAND_MAX) A[u][v]=1;
    double cur=ratio(A), best=cur; uint8_t B[8][8]; memcpy(B,A,sizeof A);
    for(int it=0;it<iters;it++){
      double T=0.05*(1-(double)it/iters)+1e-4;
      int u=rand()%n, v=rand()%n; if(u==v) continue;
      A[u][v]^=1; int u2=-1,v2=-1; if(rand()%3==0){u2=rand()%n; v2=rand()%n; if(u2!=v2) A[u2][v2]^=1; else u2=-1;}
      double r=ratio(A);
      if(r<=cur || exp((cur-r)/T) > (double)rand()/RAND_MAX){ cur=r; if(r<best){best=r; memcpy(B,A,sizeof A);} }
      else { A[u][v]^=1; if(u2>=0) A[u2][v2]^=1; }
    }
    if(best<gbest+1e-9){ gbest=best; printf("restart %d best %.6f E:",rs,best); for(int u=0;u<n;u++)for(int v=0;v<n;v++) if(B[u][v]) printf(" %d%d",u,v); printf("\n"); fflush(stdout);} 
  }
  printf("overall best %.6f\n",gbest); return 0; }
