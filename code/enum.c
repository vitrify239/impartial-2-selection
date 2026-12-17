// enumerate all digraphs on n vertices; output unique constraint rows
// row = sorted list of (viewid, indeg) for the n vertices
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int n,E;
static int eidx(int u,int v){return u*(n-1)+(v<u?v:v-1);}
typedef struct {uint64_t key; uint32_t v[8]; uint8_t d[8]; uint32_t code;} Row;
static uint32_t *vtab;
// bit-permutation tables for swap(0,i): per i, per byte position, per byte value
static uint32_t ptab[8][4][256];
// hash set
static uint64_t HS; static Row *H; static uint8_t *used; static uint64_t cnt=0;
static uint64_t mix(uint64_t x){x^=x>>33;x*=0xff51afd7ed558ccdULL;x^=x>>33;x*=0xc4ceb9fe1a85ec53ULL;x^=x>>33;return x;}
int main(int argc,char**argv){
  n=atoi(argv[1]); E=n*(n-1); int B=(n-1)*(n-1);
  char fn[64]; sprintf(fn,"view%d.bin",n);
  FILE*f=fopen(fn,"rb"); vtab=malloc(sizeof(uint32_t)<<B); if(fread(vtab,4,(size_t)1<<B,f)!=((size_t)1<<B)){fprintf(stderr,"bad view table\n");return 1;} fclose(f);
  for(int i=0;i<n;i++){
    int perm[8]; for(int k=0;k<n;k++)perm[k]=k; perm[0]=i; perm[i]=0;
    int map[64]; for(int u=0;u<n;u++)for(int v=0;v<n;v++)if(u!=v)map[eidx(u,v)]=eidx(perm[u],perm[v]);
    for(int bp=0;bp<4;bp++)for(int b=0;b<256;b++){uint32_t o=0;for(int k=0;k<8;k++){int e=bp*8+k; if(e<E && (b>>k&1)) o|=1u<<map[e];} ptab[i][bp][b]=o;}
  }
  HS=1ULL<<23; while(HS<4000000ULL)HS<<=1; HS<<=1;
  H=calloc(HS,sizeof(Row)); used=calloc(HS,1);
  uint64_t N=1ULL<<E;
  int inmask[8]; // for each v, bits of edges into v
  for(int v=0;v<n;v++){inmask[v]=0;for(int u=0;u<n;u++)if(u!=v)inmask[v]|=1<<eidx(u,v);}
  for(uint64_t c=0;c<N;c++){
    uint32_t cc=(uint32_t)c; Row r; uint32_t vv[8]; uint8_t dd[8];
    for(int i=0;i<n;i++){
      uint32_t p = (i==0)?cc: (ptab[i][0][cc&255]|ptab[i][1][(cc>>8)&255]|ptab[i][2][(cc>>16)&255]|ptab[i][3][(cc>>24)&255]);
      vv[i]=vtab[p>>(n-1)]; dd[i]=__builtin_popcount(cc&inmask[i]);
    }
    // sort by (v,d)
    for(int a=1;a<n;a++){uint32_t x=vv[a];uint8_t y=dd[a];int b=a-1;while(b>=0&&(vv[b]>x||(vv[b]==x&&dd[b]>y))){vv[b+1]=vv[b];dd[b+1]=dd[b];b--;}vv[b+1]=x;dd[b+1]=y;}
    uint64_t h=0; for(int i=0;i<n;i++) h=mix(h*1000003ULL+vv[i]*16+dd[i]);
    uint64_t s=h&(HS-1);
    while(used[s]){ if(H[s].key==h && !memcmp(H[s].v,vv,4*n) && !memcmp(H[s].d,dd,n)) break; s=(s+1)&(HS-1);}    
    if(!used[s]){used[s]=1;H[s].key=h;memcpy(H[s].v,vv,4*n);memcpy(H[s].d,dd,n);H[s].code=cc;cnt++; if(cnt*2>HS){fprintf(stderr,"hash full\n");return 1;}}
    if((c&((1ULL<<26)-1))==0) {fprintf(stderr,"%llu/%llu rows %llu\n",(unsigned long long)c,(unsigned long long)N,(unsigned long long)cnt);}
  }
  sprintf(fn,"rows%dc.bin",n); f=fopen(fn,"wb");
  for(uint64_t s=0;s<HS;s++) if(used[s]){ for(int i=0;i<n;i++){fwrite(&H[s].v[i],4,1,f);} fwrite(H[s].d,1,n,f); fwrite(&H[s].code,4,1,f);} 
  fclose(f); fprintf(stderr,"done rows %llu\n",(unsigned long long)cnt); return 0;
}
