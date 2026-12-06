/* f(n,n-1) <= k ?  enumerate antichains of B_k of size n (with first element fixed up to
   nothing - plain), filter: every round splittable; then exact bipartition search. */
#include <stdio.h>
#include <stdlib.h>
int K,N,cur[64],len=0; long long tested=0; int found=0;
int Wm[64][64]; /* bitmask of rounds witnessing x hears y */
int cls[64];
static int comparable(int a,int b){return (a&b)==a||(a&b)==b;}
static int par[64];
static int fnd(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;}
static int alldisc(){
  for(int t=0;t<K;t++){int mask=((1<<K)-1)&~(1<<t);
    for(int i=0;i<len;i++)par[i]=i; int comps=len;
    for(int i=0;i<len;i++)for(int j=i+1;j<len;j++)
      if(comparable(cur[i]&mask,cur[j]&mask)){int a=fnd(i),b=fnd(j);if(a!=b){par[a]=b;comps--;}}
    if(comps<=1)return 0;}
  return 1;}
static int rec2(int x){
  int full=(1<<K)-1;
  if(x==N){int orall=0; for(int z=0;z<N;z++)orall|=cls[z]; return orall==full;}
  for(int m=0;m<=full;m++){cls[x]=m;int ok=1;
    for(int y=0;y<x&&ok;y++){int same=full&~(cls[x]^cls[y]);
      if(!(same&Wm[x][y])||!(same&Wm[y][x]))ok=0;}
    if(ok&&rec2(x+1))return 1;}
  return 0;}
static int split(){
  for(int x=0;x<N;x++)for(int y=0;y<N;y++)Wm[x][y]=(~cur[x])&cur[y]&((1<<K)-1);
  cls[0]=0; return rec2(1);}
static void rec(int start){
  if(found)return;
  if(len==N){ if(alldisc()){tested++; if(split()){found=1;
      printf("FOUND vectors:");for(int i=0;i<N;i++)printf(" %d",cur[i]);
      printf("  classes:");for(int i=0;i<N;i++)printf(" %d",cls[i]);printf("\n");}} return;}
  for(int e=start;e<(1<<K)&&!found;e++){int ok=1;
    for(int i=0;i<len;i++)if(comparable(e,cur[i])){ok=0;break;}
    if(ok){cur[len++]=e;rec(e+1);len--;}}
}
int main(int c,char**v){N=atoi(v[1]);K=atoi(v[2]);rec(0);
  printf("n=%d k=%d feasible=%d (candidates tested %lld)\n",N,K,found,tested);}
