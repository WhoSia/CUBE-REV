// Exact tables over residual vectors: D(m r) + 1 <= m (D(r) + 1), and D(r + 1) >= D(r) + 2, at all states in a box.
// scaling_audit n letters words h count seed values
#include <bits/stdc++.h>
using namespace std;typedef long long ll;
vector<unsigned char> table(const vector<vector<int>>&X,const vector<int>&f,int n,int K,int h){int M=X.size();ll B=h+1,S=1;vector<ll>w(M);for(auto&z:w)z=S,S*=B;vector<unsigned char>D(S);vector<int>d(M);
 for(ll s=1;s<S;s++){int i=0;while(d[i]==h)d[i++]=0;d[i]++;int c=-1;bool two=false;ll all=0;for(int j=0;j<M;j++)if(d[j]){all+=w[j];if(c<0)c=f[j];else two|=c!=f[j];}if(!two)continue;int b=255;
  for(int q=0;q<n;q++){vector<ll>to(K);for(int j=0;j<M;j++)if(d[j])to[X[j][q]]+=w[j];int mx=0;bool idle=false;for(ll t:to)if(t==all)idle=true;else mx=max(mx,(int)D[s-all+t]);if(!idle)b=min(b,mx+1);}assert(b<255);D[s]=b;}return D;}
int main(int,char**a){int n=atoi(a[1]),K=atoi(a[2]),M=atoi(a[3]),h=atoi(a[4]),N=atoi(a[5]),C=atoi(a[7]);mt19937 g(atoi(a[6]));int slack=99,step=99,broken=99;ll cases=0;
 for(int i=0;i<N;){set<vector<int>>s;while((int)s.size()<M){vector<int>x(n);for(auto&z:x)z=g()%K;s.insert(x);}vector<vector<int>>X(s.begin(),s.end());vector<int>f(M);for(auto&z:f)z=g()%C;if(count(f.begin(),f.end(),f[0])==M)continue;i++;auto D=table(X,f,n,K,h);ll B=h+1;
  for(ll x=0;x<(ll)D.size();x++)if(D[x]){ll t=x,p=1,y=0;int mx=0;bool ok=true;for(int k=0;k<M;k++,t/=B,p*=B){int z=t%B;mx=max(mx,z);if(z==h)ok=false;else if(z)y+=p*(z+1);}if(ok)step=min(step,D[y]-D[x]);
   for(int m=2;m*mx<=h;m++){cases++;slack=min(slack,m*(D[x]+1)-1-D[m*x]);broken=min(broken,m*D[x]-D[m*x]);}}}
 printf("n %d letters %d words %d h %d functions %d: %lld pairs (r,m), min m(D(r)+1)-1-D(mr) = %d, min D(r+1)-D(r) = %d; control mD(r)-D(mr) reaches %d\n",n,K,M,h,N,cases,slack,step,broken);assert(slack>=0&&step>=2&&broken<0);}
