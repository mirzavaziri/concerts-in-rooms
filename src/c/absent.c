/* c=n-1 restricted model: every round = one room of n-1 people + exactly one absentee.
   Is there such a schedule with k rounds?  Also counts schedules with DISTINCT absentees. */
#include <stdio.h>
#include <stdlib.h>
int K,N,FULL,cur[64],len=0,ab[16],found=0,foundd=0,sol[64],solab[16];
static int comparable(int a,int b){return (a&b)==a||(a&b)==b;}
static int okpair(int x,int y){ /* rounds where neither absent */
  int live=FULL; for(int t=0;t<K;t++) if(ab[t]==x||ab[t]==y) live&=~(1<<t);
  return (live&~cur[x]&cur[y]) && (live&~cur[y]&cur[x]);}
static void recab(int t){
  if(found&&foundd)return;
  if(t==K){ for(int x=0;x<N;x++)for(int y=x+1;y<N;y++) if(!okpair(x,y))return;
    int dist=1; for(int a=0;a<K;a++)for(int b=a+1;b<K;b++) if(ab[a]==ab[b])dist=0;
    if(!found){found=1;for(int i=0;i<N;i++)sol[i]=cur[i];for(int i=0;i<K;i++)solab[i]=ab[i];}
    if(dist&&!foundd){foundd=1;printf("  distinct-absentee example: vec");for(int i=0;i<N;i++)printf(" %d",cur[i]);
      printf(" absent");for(int i=0;i<K;i++)printf(" %d",ab[i]);printf("\n");}
    return;}
  for(int z=0;z<N;z++){ ab[t]=z; recab(t+1); }
}
static void rec(int s){ if(found&&foundd)return;
  if(len==N){recab(0);return;}
  for(int e=s;e<(1<<K);e++){int ok=1;for(int i=0;i<len;i++)if(comparable(e,cur[i])){ok=0;break;}
    if(ok){cur[len++]=e;rec(e+1);len--;}}}
int main(int c,char**v){N=atoi(v[1]);K=atoi(v[2]);FULL=(1<<K)-1;rec(0);
  printf("n=%d k=%d one-absentee schedule: %s, with distinct absentees: %s\n",N,K,found?"YES":"no",foundd?"YES":"no");}
