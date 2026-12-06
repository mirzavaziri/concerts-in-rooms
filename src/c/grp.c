/* For c=n-1, k rounds: enumerate all schedules; test whether some group G of size g
   (g=2 twins, g=3 triplets), all in the same class in every round, can be merged into one
   person z with vector u = intersection of their vectors (same classes), giving a valid
   (n-g+1)-person schedule. Also records whether the triplet's extra parts are "cyclic"
   ({a,b},{b,c},{c,a}) or "star" ({a},{b},{c}).                                          */
#include <stdio.h>
#include <stdlib.h>
int K,N,FULL,cur[64],len=0,cls[64]; long long nsched=0,CAP,ok2=0,ok3=0,okany=0,cyc=0,star=0;
static int comparable(int a,int b){return (a&b)==a||(a&b)==b;}
static int par[64];
static int fnd(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;}
static int alldisc(){for(int t=0;t<K;t++){int mask=FULL&~(1<<t);
  for(int i=0;i<len;i++)par[i]=i;int comps=len;
  for(int i=0;i<len;i++)for(int j=i+1;j<len;j++)
   if(comparable(cur[i]&mask,cur[j]&mask)){int a=fnd(i),b=fnd(j);if(a!=b){par[a]=b;comps--;}}
  if(comps<=1)return 0;}return 1;}
static int pairok(int vx,int cx,int vy,int cy){int same=FULL&~(cx^cy);
  return (same&(~vx)&vy)&&(same&(~vy)&vx);}
static int merged_ok(int *G,int g,int u,int m){
  for(int q=0;q<N;q++){int in=0;for(int i=0;i<g;i++)if(G[i]==q)in=1; if(in)continue;
    if(!pairok(u,m,cur[q],cls[q]))return 0;}
  for(int t=0;t<K;t++){int c0=0,c1=0;
    for(int q=0;q<N;q++){int in=0;for(int i=0;i<g;i++)if(G[i]==q)in=1; if(in)continue;
      if((cls[q]>>t)&1)c1=1;else c0=1;}
    if((m>>t)&1)c1=1;else c0=1; if(!c0||!c1)return 0;}
  return 1;}
static void check(){nsched++;int f2=0,f3=0,fc=0,fs=0;
  for(int x=0;x<N;x++)for(int y=x+1;y<N;y++){ if(cls[x]!=cls[y])continue;
    int G[3]={x,y,-1}; if(!f2 && merged_ok(G,2,cur[x]&cur[y],cls[x]))f2=1;
    for(int z=y+1;z<N;z++){ if(cls[z]!=cls[x])continue; G[2]=z;
      int u=cur[x]&cur[y]&cur[z];
      if(merged_ok(G,3,u,cls[x])){f3=1;
        int a=cur[x]&~u,b=cur[y]&~u,c=cur[z]&~u;
        if(__builtin_popcount(a)==1&&__builtin_popcount(b)==1&&__builtin_popcount(c)==1)fs=1;
        if(__builtin_popcount(a)==2&&__builtin_popcount(b)==2&&__builtin_popcount(c)==2&&
           __builtin_popcount(a|b|c)==3)fc=1;}}}
  ok2+=f2;ok3+=f3;okany+=(f2||f3);cyc+=fc;star+=fs;}
static void rec2(int x){if(nsched>=CAP)return;
  if(x==N){int o=0;for(int z=0;z<N;z++)o|=cls[z]; if(o==FULL)check();return;}
  for(int m=0;m<=FULL;m++){cls[x]=m;int ok=1;
    for(int y=0;y<x&&ok;y++)if(!pairok(cur[x],cls[x],cur[y],cls[y]))ok=0;
    if(ok)rec2(x+1);}}
static void rec(int s){if(nsched>=CAP)return;
  if(len==N){if(alldisc()){cls[0]=0;rec2(1);}return;}
  for(int e=s;e<(1<<K);e++){int ok=1;for(int i=0;i<len;i++)if(comparable(e,cur[i])){ok=0;break;}
    if(ok){cur[len++]=e;rec(e+1);len--;}}}
int main(int c,char**v){N=atoi(v[1]);K=atoi(v[2]);CAP=atoll(v[3]);FULL=(1<<K)-1;rec(0);
  printf("n=%d k=%d schedules=%lld%s | twin-merge %lld | triplet-merge %lld (star %lld, cyclic %lld) | some merge %lld | none %lld\n",
   N,K,nsched,nsched>=CAP?" (capped)":"",ok2,ok3,star,cyc,okany,nsched-okany);}
