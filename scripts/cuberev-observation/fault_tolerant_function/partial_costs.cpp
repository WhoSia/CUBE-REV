// random partial functions on {0,1}^n, domain size M; exact D_E, E=0..Emax. args n M Emax count seed
#include <bits/stdc++.h>
using namespace std;int main(int c,char**v){int n=atoi(v[1]),M=atoi(v[2]),E=atoi(v[3]),cnt=atoi(v[4]);mt19937 g(atoi(v[5]));int B=E+2;long S=1;vector<long>pw(M);for(int i=0;i<M;i++)pw[i]=S,S*=B;vector<uint8_t>D(S);
 while(cnt--){vector<int>X(1<<n);iota(X.begin(),X.end(),0);shuffle(X.begin(),X.end(),g);X.resize(M);vector<int>f(M);int k=2+g()%2;bool ok=false;for(auto&x:f){x=g()%k;ok|=x!=f[0];}if(!ok){cnt++;continue;}
  vector<int>d(M);for(long s=0;s<S;s++){long t=s;int cl=-1;bool two=false;for(int i=0;i<M;i++){d[i]=t%B;t/=B;if(d[i]){if(cl<0)cl=f[i];else two|=cl!=f[i];}}if(!two){D[s]=0;continue;}int b=255;for(int q=0;q<n;q++){long u0=s,u1=s;for(int i=0;i<M;i++)if(d[i])((X[i]>>q&1)?u0:u1)-=pw[i];if(u0==s||u1==s)continue;b=min(b,1+max(D[u0],D[u1]));}D[s]=b;}
  for(int x:X)printf("%d,",x);printf(" ");for(int x:f)printf("%d,",x);for(int e=0;e<=E;e++){long s=0;for(int i=0;i<M;i++)s+=(e+1)*pw[i];printf(" %d",D[s]);}puts("");}}
