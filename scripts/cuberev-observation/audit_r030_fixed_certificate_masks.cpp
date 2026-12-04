#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
constexpr array<pair<int,int>,12> E={{{0,1},{0,2},{0,4},{0,5},{3,1},{3,2},{3,4},{3,5},{2,1},{2,4},{5,4},{5,1}}};
int classify(unsigned mask){
 array<int,6> h{};array<vector<pair<int,int>>,6> adj;int blank=-1,b=0;
 for(int i=0;i<12;++i){auto [u,v]=E[i];unsigned z=(mask>>(2*i))&3;if(z==3)continue;if(z==0){blank=i;++b;continue;}if(z==2)swap(u,v);++h[u];adj[u].push_back({v,i});}
 if(b>=2)return 0;
 int dup=0;for(int k:h){if(k>=3)return 0;dup+=k==2;}if(dup>=2)return 0;
 set<unsigned> cs;
 for(int s=0;s<6;++s){auto dfs=[&](auto&& f,int a,unsigned seen,unsigned em)->void{for(auto [v,i]:adj[a]){unsigned x=em|(1u<<i);if(v==s){cs.insert(x);continue;}if(!(seen>>v&1))f(f,v,seen|(1u<<v),x);}};dfs(dfs,s,1u<<s,0);}
 if(!b){assert(dup==1);for(unsigned x:cs){if(popcount(x)%2==0)return 0;for(unsigned y:cs)if(!(x&y))return 0;}return 1;}
 if(!cs.empty())return 0;
 auto [u,v]=E[blank];if(dup)return !h[u]&&!h[v]?2:0;if(!h[u]||!h[v])return 0;
 int w=int(find(h.begin(),h.end(),0)-h.begin());assert(w<6);auto points=[&](int x){return adj[x].size()==1&&adj[x][0].first==w;};return points(u)&&points(v)?3:0;
}
int main(){array<int,4> total{},byType{};for(unsigned m=0;m<(1u<<24);++m)if(popcount(m)==17){int b=0;for(int i=0;i<12;++i)b+=((m>>(2*i))&3)==0;++total[b];++byType[classify(m)];}
 assert((total==array<int,4>{101376,177408,63360,3960}));assert((byType==array<int,4>{331440,4464,9000,1200}));
 cout<<"fixed_masks_by_blank="<<total[0]<<","<<total[1]<<","<<total[2]<<","<<total[3]<<'\n';cout<<"certificates_by_type="<<byType[1]<<","<<byType[2]<<","<<byType[3]<<" total="<<byType[1]+byType[2]+byType[3]<<'\n';cout<<"PASS: all 346104 masks of solved edge state checked\n";
}
