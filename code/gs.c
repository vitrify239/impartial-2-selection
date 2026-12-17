// G_S family: a=0 -> i=1, a -> c=2, plus i->S. vertices 3..n-1 others. report bidir and bidir-null totals and #V* agents
#include <stdio.h>
#include <stdlib.h>
#include "bidir.h"
#include "bidirnull.h"
int main(){
  for(int n=3;n<=8;n++){
    double minslackN=9, minslackB=9;
    for(int sa=0;sa<=1;sa++) for(int sc=0;sc<=1;sc++) for(int k=0;k<=n-3;k++){
      uint8_t A[8][8]; memset(A,0,sizeof A); A[0][1]=1; A[0][2]=1; if(sa)A[1][0]=1; if(sc)A[1][2]=1; for(int j=0;j<k;j++)A[1][3+j]=1;
      int S=sa+sc+k; int nstar=1+(S==0)+(sa && S==2);
      long cnt[8]; long T=bnull_counts(n,A,cnt); double tn=0; for(int v=0;v<n;v++) tn+=(double)cnt[v]/T;
      long T2=bidir_counts(n,A,cnt); double tb=0; for(int v=0;v<n;v++) tb+=(double)cnt[v]/T2;
      double sn=(2-tn)/nstar, sb=(2-tb)/nstar; if(sn<minslackN)minslackN=sn; if(sb<minslackB)minslackB=sb;
      if(n<=5) printf("n=%d a∈S=%d c∈S=%d k=%d  #V*=%d  total_null=%.4f total_bidir=%.4f\n",n,sa,sc,k,nstar,tn,tb);
    }
    printf("n=%d  min slack per V* agent: null %.4f  bidir %.4f\n",n,minslackN,minslackB);
  }
}
