// Exact D_E(f), E=0..Emax, for every nonconstant boolean function on n variables up to symmetry (args: n Emax). Prints truth table bits, then the costs.
#include <bits/stdc++.h>
using namespace std;int main(int c,char**v){int n=atoi(v[1]),E=atoi(v[2]);int M=1<<n,B=E+2;long S=1;vector<long>pw(M);for(int i=0;i<M;i++)pw[i]=S,S*=B;
 set<long>seen;vector<int>p(n);for(long f=1;f<(1l<<M)-1;f++){long best=LONG_MAX;iota(p.begin(),p.end(),0);do for(int x=0;x<M;x++)for(int o=0;o<2;o++){long g=0;for(int y=0;y<M;y++){int z=0;for(int i=0;i<n;i++)z|=(y>>i&1)<<p[i];if((f>>y&1)^o)g|=1l<<(z^x);}best=min(best,g);}while(next_permutation(p.begin(),p.end()));if(best!=f)continue;
  vector<uint8_t>D(S);vector<int>d(M);for(long s=0;s<S;s++){long t=s;int a=0,b=0;for(int i=0;i<M;i++){d[i]=t%B;t/=B;if(d[i])((f>>i&1)?a:b)++;}if(!a||!b){D[s]=0;continue;}int bst=255;for(int q=0;q<n;q++){long u0=s,u1=s;for(int i=0;i<M;i++)if(d[i])((i>>q&1)?u0:u1)-=pw[i];if(u0==s||u1==s)continue;bst=min(bst,1+max(D[u0],D[u1]));}D[s]=bst;}
  printf("%ld",f);for(int e=0;e<=E;e++){long s=0;for(int i=0;i<M;i++)s+=(e+1)*pw[i];printf(" %d",D[s]);}puts("");fflush(stdout);}}
