#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int S, N; int cur[64]; int len=0;
long long cnt[65], good[65];
FILE *out; int dumpN;
static int comparable(int a,int b){return (a&b)==a||(a&b)==b;}
static int par[64];
static int fnd(int a){while(par[a]!=a){par[a]=par[par[a]];a=par[a];}return a;}
static int alldisc(){
  for(int t=0;t<S;t++){
    int mask=((1<<S)-1)&~(1<<t);
    for(int i=0;i<len;i++)par[i]=i;
    int comps=len;
    for(int i=0;i<len;i++)for(int j=i+1;j<len;j++){
      if(comparable(cur[i]&mask,cur[j]&mask)){int a=fnd(i),b=fnd(j);if(a!=b){par[a]=b;comps--;}}
    }
    if(comps<=1)return 0;
  }
  return 1;
}
static void rec(int start){
  cnt[len]++;
  if(len>=2 && alldisc()){good[len]++; if(len==dumpN){for(int i=0;i<len;i++)fprintf(out,"%d ",cur[i]);fprintf(out,"\n");}}
  for(int e=start;e<(1<<S);e++){
    int ok=1; for(int i=0;i<len;i++) if(comparable(e,cur[i])){ok=0;break;}
    if(ok){cur[len++]=e;rec(e+1);len--;}
  }
}
int main(int argc,char**argv){S=atoi(argv[1]);dumpN=atoi(argv[2]);out=fopen(argv[3],"w");
  rec(0);
  for(int i=0;i<=64;i++) if(cnt[i]) printf("size %d: antichains %lld, all-rounds-splittable %lld\n",i,cnt[i],good[i]);
  fclose(out);}
