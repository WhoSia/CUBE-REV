#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
constexpr int n=6;
bool edge(int a,int b){return a%3!=b%3;}
using Mat=vector<vector<int>>;
int det(const Mat &a){if(a.empty())return 1;int z=0;for(size_t j=0;j<a.size();++j){Mat m;for(size_t i=1;i<a.size();++i){vector<int> r;for(size_t l=0;l<a.size();++l)if(l!=j)r.push_back(a[i][l]);m.push_back(r);}z+=(j%2?-1:1)*a[0][j]*det(m);}return z;}
struct Count{long long cycles=0,forests=0,baseA=0,excludeA=0,goodB=0,rawA=0,rawB=0;};
int main(){array<Count,6> totals{};
for(int len:{3,5}){
 vector<int> c(len);for(int i=0;i<len;++i)c[i]=i;
 // all ordered directed cycles, canonical rotation via smallest vertex first
 auto cyc=[&](auto&& self,int used,int i)->void{
 if(i<len){for(int v=0;v<n;++v)if(!(used>>v&1)&&(!i||(v>c[0]&&edge(c[i-1],v)))){c[i]=v;self(self,used|(1<<v),i+1);}return;}
 if(!edge(c.back(),c.front()))return;
 auto& s=totals[len];++s.cycles;vector<int> u;array<int,n> ix{},ci{};ix.fill(-1);ci.fill(-1);for(int j=0;j<len;++j)ci[c[j]]=j;for(int v=0;v<n;++v)if(!(used>>v&1)){ix[v]=int(u.size());u.push_back(v);}
 int k=int(u.size());Mat L(k,vector<int>(k));for(int j=0;j<k;++j)for(int l=0;l<k;++l)L[j][l]=j==l?4:edge(u[j],u[l])?-1:0;
 int F=det(L);s.forests+=F;s.baseA+=F*3*k;
 auto force=[&](const vector<int>& p){Mat M=L;for(size_t j=0;j+1<p.size();++j){int a=ix[p[j]],b=ix[p[j+1]];assert(a>=0);M[a]=vector<int>(k);M[a][a]=1;if(b>=0)M[a][b]=-1;}return det(M);};
 // A: forbidden adjacent-descendant paths v -> ... -> d, entirely outside cycle.
 for(int v:u){vector<int> p{v};auto path=[&](auto&& me,int seen)->void{int d=p.back();if(p.size()>1&&edge(v,d))s.excludeA+=force(p);for(int w:u)if(!(seen>>w&1)&&edge(d,w)){p.push_back(w);me(me,seen|(1<<w));p.pop_back();}};path(path,1<<v);}
 // B: d on cycle, candidate d->v shares old cycle edge and makes odd cycle.
 for(int d:c)for(int v=0;v<n;++v)if(edge(d,v)&&v!=c[(ci[d]+1)%len]){
  auto accept=[&](int r,int pathlen){int dist=(ci[d]-ci[r]+len)%len;return r!=d&&(pathlen+dist)%2==0;};
  if(ci[v]>=0){if(accept(v,0))s.goodB+=F;continue;}
  vector<int> p{v};auto path=[&](auto&& me,int seen)->void{int a=p.back();for(int r:c)if(edge(a,r)&&accept(r,int(p.size()))){p.push_back(r);s.goodB+=force(p);p.pop_back();}for(int w:u)if(!(seen>>w&1)&&edge(a,w)){p.push_back(w);me(me,seen|(1<<w));p.pop_back();}};path(path,1<<v);
 }
 // independent direct enumeration of all forest parent maps and actual extra-edge graph cycle sets.
 array<int,n> parent{};for(int j=0;j<len;++j)parent[c[j]]=c[(j+1)%len];int rawF=0;
 auto forest=[&](auto&& me,int i)->void{if(i<k){for(int v=0;v<n;++v)if(edge(u[i],v)){parent[u[i]]=v;me(me,i+1);}return;}for(int v:u){int a=v,seen=0;while(ci[a]<0){if(seen>>a&1)return;seen|=1<<a;a=parent[a];}}++rawF;
 for(int d=0;d<n;++d)for(int v=0;v<n;++v)if(edge(d,v)&&v!=parent[d]&&parent[v]!=d){
  vector<unsigned long long> cycles;for(int start=0;start<n;++start){auto dfs=[&](auto&& f,int a,int seen,unsigned long long mask)->void{array<int,2> next{parent[a],a==d?v:-1};for(int b:next)if(b>=0){auto m=mask|(1ULL<<(6*a+b));if(b==start){cycles.push_back(m);continue;}if(b>start&&!(seen>>b&1))f(f,b,seen|(1<<b),m);}};dfs(dfs,start,1<<start,0);}
  bool good=true;for(auto x:cycles)if(__builtin_popcountll(x)%2==0)good=false;for(size_t j=0;j<cycles.size();++j)for(size_t l=j+1;l<cycles.size();++l)if(!(cycles[j]&cycles[l]))good=false;if(good){if(ci[d]<0)++s.rawA;else ++s.rawB;}
 }
 };forest(forest,0);assert(rawF==F);
 };cyc(cyc,0,0);
 auto s=totals[len];assert(s.baseA-s.excludeA==s.rawA&&s.goodB==s.rawB);cout<<"cycle_length="<<len<<" directed_cycles="<<s.cycles<<" rooted_forests="<<s.forests<<" A_base="<<s.baseA<<" A_excluded="<<s.excludeA<<" A_good="<<s.rawA<<" B_good="<<s.goodB<<'\n';
}
long long A=0,B=0;for(int l:{3,5}){A+=totals[l].rawA;B+=totals[l].rawB;}assert((A+B)%2==0);assert(A+B==8928);cout<<"deletion_pairs_A="<<A<<" deletion_pairs_B="<<B<<" orientations="<<(A+B)/2<<" signed_sectors="<<A+B<<'\n';cout<<"PASS: determinant/path counts agree with raw cycle tests\n";
}
