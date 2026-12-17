#include <stdint.h>
#include <string.h>
// returns winner or -1 if final d==0 (no information)
static int pm_null(int n, uint8_t A[8][8], const int *ord){
  int w=ord[0], d=0;
  for(int r=1;r<n;r++){ int i=ord[r]; int s=0,t=0;
    for(int q=0;q<r;q++){int j=ord[q]; t+=A[j][i]; if(j!=w) s+=A[j][i];}
    if(s>=d){w=i;d=t;} }
  return d>0? w : -1;
}
static long bnull_counts(int n, uint8_t A[8][8], long *cnt){
  int c[8]={0}, ord[8], rev[8]; for(int i=0;i<n;i++){ord[i]=i;cnt[i]=0;}
  long tot=0; int i=0;
  for(;;){
    for(int k=0;k<n;k++) rev[k]=ord[n-1-k];
    int a=pm_null(n,A,ord), b=pm_null(n,A,rev);
    if(a>=0) cnt[a]++; if(b>=0 && b!=a) cnt[b]++; tot++;
    while(i<n && c[i]>=i){c[i]=0;i++;}
    if(i>=n) break;
    if(i%2==0){int t=ord[0];ord[0]=ord[i];ord[i]=t;} else {int t=ord[c[i]];ord[c[i]]=ord[i];ord[i]=t;}
    c[i]++; i=0;
  }
  return tot;
}
