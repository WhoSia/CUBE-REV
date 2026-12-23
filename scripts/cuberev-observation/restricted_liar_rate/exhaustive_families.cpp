// queries = partitions of M hypotheses. For every antichain family (up to symmetry) that separates all pairs: exact D_e for changing lies.
#include <bits/stdc++.h>
using namespace std;int M,E;vector<vector<int>> P; // partition: list of block masks
void parts(int i,vector<int> b){if(i==M){if(b.size()>1){sort(b.begin(),b.end());P.push_back(b);}return;}for(size_t j=0;j<b.size();j++){auto c=b;c[j]|=1<<i;parts(i+1,c);}b.push_back(1<<i);parts(i+1,b);}
bool refines(const vector<int>&a,const vector<int>&b){for(int x:a){bool ok=false;for(int y:b)ok|=(x&~y)==0;if(!ok)return false;}return true;}
int main(int c,char**v){M=atoi(v[1]);E=atoi(v[2]);int cap=atoi(v[3]);parts(0,{});int n=P.size();map<vector<int>,int>id;for(int i=0;i<n;i++)id[P[i]]=i;
 vector<vector<int>> act;vector<int>p(M);iota(p.begin(),p.end(),0);do{vector<int>a(n);for(int i=0;i<n;i++){auto b=P[i];for(int&x:b){int y=0;for(int j=0;j<M;j++)if(x>>j&1)y|=1<<p[j];x=y;}sort(b.begin(),b.end());a[i]=id[b];}act.push_back(a);}while(next_permutation(p.begin(),p.end()));
 vector<unsigned long long> cmp(n);for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(i!=j&&(refines(P[i],P[j])||refines(P[j],P[i])))cmp[i]|=1ull<<j;
 set<unsigned long long> seen;vector<unsigned long long> fam;function<void(int,unsigned long long,int)> rec=[&](int i,unsigned long long s,int k){if(i==n||k==cap){if(!s)return;bool sep=true;for(int a=0;a<M;a++)for(int b=0;b<a;b++){bool ok=false;for(int q=0;q<n;q++)if(s>>q&1)for(int x:P[q])ok|=(x>>a&1)&&!(x>>b&1);sep&=ok;}if(!sep)return;
   unsigned long long best=~0ull;for(auto&a:act){unsigned long long t=0;for(int q=0;q<n;q++)if(s>>q&1)t|=1ull<<a[q];best=min(best,t);}if(seen.insert(best).second)fam.push_back(best);return;}
   rec(i+1,s,k);if(!(cmp[i]&s))rec(i+1,s|1ull<<i,k+1);};rec(0,0,0);
 int B=E+2;long S=1;vector<long> pw(M);for(int i=0;i<M;i++)pw[i]=S,S*=B; // residual+1 in 0..E+1, 0 dead
 for(auto s:fam){vector<int16_t> D(S);vector<vector<int>> Q;for(int q=0;q<n;q++)if(s>>q&1)Q.push_back(P[q]);
  vector<int> d(M);for(long st=0;st<S;st++){long t=st;int al=0;for(int i=0;i<M;i++)d[i]=t%B,t/=B,al+=d[i]>0;if(al<=1){D[st]=0;continue;}int best=30000;
   for(auto&q:Q){int w=0;bool same=false;for(int x:q){long u=st;bool any=false;for(int i=0;i<M;i++)if(d[i]){if(x>>i&1)any=true;else u-=pw[i];}if(!any)continue;if(u==st){same=true;break;}w=max(w,(int)D[u]);}if(!same)best=min(best,w+1);}D[st]=best;}
  printf("{\"q\":[");bool f=true;for(auto&q:Q){printf("%s[",f?"":",");f=false;for(size_t j=0;j<q.size();j++)printf("%s%d",j?",":"",q[j]);printf("]");}printf("],\"D\":[");
  for(int e=0;e<=E;e++){long st=0;for(int i=0;i<M;i++)st+=(e+1)*pw[i];printf("%s%d",e?",":"",D[st]);}printf("]}\n");}
}
