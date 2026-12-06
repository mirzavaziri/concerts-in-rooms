/* For c=n-1 and k rounds: enumerate ALL schedules (antichain + two-class split of every round;
   class of person 0 fixed to 0 in each round to kill swap symmetry) and test whether each
   schedule contains a "twin pair" x,y (v_x=w+a, v_y=w+b) that can be merged back into a valid
   (n-1)-person schedule with the same k rounds.
   strict : x,y in the same class every round, merged z keeps that class
   relaxed: z = w with ANY class pattern                                                  */
#include <stdio.h>
#include <stdlib.h>
int K,N,FULL,cur[64],len=0,cls[64];
long long nsched=0, nopair=0, nostrict=0, norelax=0, CAP;
int example_printed=0;
static int comparable(int a,int b){return (a&b)==a||(a&b)==b;}
static int par[64];
static int fnd(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;}
static int alldisc(){
  for(int t=0;t<K;t++){int mask=FULL&~(1<<t);
    for(int i=0;i<len;i++)par[i]=i;int comps=len;
    for(int i=0;i<len;i++)for(int j=i+1;j<len;j++)
      if(comparable(cur[i]&mask,cur[j]&mask)){int a=fnd(i),b=fnd(j);if(a!=b){par[a]=b;comps--;}}
    if(comps<=1)return 0;}
  return 1;}
static int pairok(int vx,int cx,int vy,int cy){int same=FULL&~(cx^cy);
  return (same&(~vx)&vy) && (same&(~vy)&vx);}
/* is the (n-1)-schedule obtained by replacing x,y by (w,m) valid? */
static int merged_ok(int x,int y,int w,int m){
  for(int u=0;u<N;u++){ if(u==x||u==y)continue; if(!pairok(w,m,cur[u],cls[u]))return 0; }
  for(int t=0;t<K;t++){int c0=0,c1=0;
    for(int u=0;u<N;u++){if(u==x||u==y)continue; if((cls[u]>>t)&1)c1=1;else c0=1;}
    if((m>>t)&1)c1=1;else c0=1;
    if(!c0||!c1)return 0;}
  return 1;}
static void check(){
  nsched++;
  int anypair=0,strict=0,relax=0;
  for(int x=0;x<N;x++)for(int y=x+1;y<N;y++){
    int d=cur[x]^cur[y]; if(__builtin_popcount(d)!=2)continue;
    if(__builtin_popcount(cur[x]&d)!=1)continue;   /* one extra bit each */
    anypair=1; int w=cur[x]&cur[y];
    if(cls[x]==cls[y] && merged_ok(x,y,w,cls[x])) strict=1;
    if(!relax) for(int m=0;m<=FULL&&!relax;m++) if(merged_ok(x,y,w,m)) relax=1;
  }
  if(!anypair)nopair++; if(!strict)nostrict++; if(!relax){norelax++;
    if(example_printed<2){example_printed++;printf("  no relaxed merge: vec");
      for(int i=0;i<N;i++)printf(" %d",cur[i]);printf(" cls");for(int i=0;i<N;i++)printf(" %d",cls[i]);printf("\n");}}
}
static void rec2(int x){
  if(nsched>=CAP)return;
  if(x==N){int orall=0;for(int z=0;z<N;z++)orall|=cls[z]; if(orall==FULL)check(); return;}
  for(int m=0;m<=FULL;m++){cls[x]=m;int ok=1;
    for(int y=0;y<x&&ok;y++) if(!pairok(cur[x],cls[x],cur[y],cls[y]))ok=0;
    if(ok)rec2(x+1);}
}
static void rec(int start){
  if(nsched>=CAP)return;
  if(len==N){ if(alldisc()){cls[0]=0;rec2(1);} return;}
  for(int e=start;e<(1<<K);e++){int ok=1;
    for(int i=0;i<len;i++)if(comparable(e,cur[i])){ok=0;break;}
    if(ok){cur[len++]=e;rec(e+1);len--;}}
}
int main(int c,char**v){N=atoi(v[1]);K=atoi(v[2]);CAP=atoll(v[3]);FULL=(1<<K)-1;rec(0);
  printf("n=%d k=%d schedules=%lld%s | no twin pair: %lld | no strict merge: %lld | no relaxed merge: %lld\n",
    N,K,nsched,nsched>=CAP?" (capped)":"",nopair,nostrict,norelax);}
