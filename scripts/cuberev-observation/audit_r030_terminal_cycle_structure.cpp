#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <tuple>
#include <vector>
using namespace std;
using Hist=array<int,6>;
const array<pair<int,int>,12> E={{{0,1},{0,2},{0,4},{0,5},{3,1},{3,2},{3,4},{3,5},{2,1},{2,4},{5,4},{5,1}}};
struct Rec {long long count=0;int flip=0,blank=-1;};
using Key=tuple<Hist,int,int>;
struct Stats {long long sectors=0,singles=0,b0=0,b1dup=0,b1distinct=0,raw=0,patterns=0;};
int sign(const vector<int>& a){int p=0;for(size_t i=0;i<a.size();++i)for(size_t j=i+1;j<a.size();++j)p^=(a[i]>a[j]);return p;}
// Direct raw row assignment: enumerate every permutation within equal-colour rows.
void record(const vector<int>& labels,int flip,int blank,map<Key,Rec>& rec,Stats& st){
 Hist h{}; vector<int> rows;array<vector<int>,6> buckets;
 for(size_t j=0;j<labels.size();++j)if(int(j)!=blank){auto [u,v]=E[labels[j]];int c=(flip>>j&1)?v:u; ++h[c];buckets[c].push_back(labels[j]);}
 auto visit=[&](auto&& self,int c)->void{
  if(c==6){if(blank>=0)rows.push_back(labels[blank]);int p=sign(rows),r=blank<0?popcount(unsigned(flip))%2:0;auto &v=rec[{h,r,p}];++v.count;v.flip=flip;v.blank=blank;++st.raw;if(blank>=0)rows.pop_back();return;}
  auto &a=buckets[c];sort(a.begin(),a.end());do{size_t n=rows.size();rows.insert(rows.end(),a.begin(),a.end());self(self,c+1);rows.resize(n);}while(next_permutation(a.begin(),a.end()));
 };visit(visit,0);
}
// Color graph directed from observed endpoint to its unobserved mate.
vector<unsigned> cycles(const vector<int>& labels,int flip,int blank){
 array<vector<pair<int,int>>,6> adj;
 for(size_t j=0;j<labels.size();++j)if(int(j)!=blank){auto [u,v]=E[labels[j]];if(flip>>j&1)swap(u,v);adj[u].push_back({v,int(j)});}
 set<unsigned> masks;
 for(int start=0;start<6;++start){auto dfs=[&](auto&& self,int u,unsigned vertices,unsigned edges)->void{for(auto [v,j]:adj[u]){unsigned e=edges|(1u<<j);if(v==start){masks.insert(e);continue;}if(!(vertices>>v&1))self(self,v,vertices|(1u<<v),e);}};dfs(dfs,start,1u<<start,0);}
 return {masks.begin(),masks.end()};
}
int predict(const vector<int>& labels,const Hist& h,int flip,int blank){
 int dup=0;for(int c:h){if(c>=3)return 0;dup+=(c==2);}if(dup>=2)return 0;
 auto cs=cycles(labels,flip,blank);
 if(blank<0){ // t=17, exactly one duplicated row, flip parity is the only residual obstruction.
  assert(dup==1);for(auto c:cs)if(popcount(c)%2==0)return 0;
  for(size_t i=0;i<cs.size();++i)for(size_t j=i+1;j<cs.size();++j)if(!(cs[i]&cs[j]))return 0;
  return 1;
 }
 if(!cs.empty())return 0;
 auto [u,v]=E[labels[blank]];
 if(dup)return !h[u]&&!h[v]?2:0;
 // Five distinct colors: blank joins two observed neighbors of unique missing vertex.
 if(!h[u]||!h[v])return 0;
 int missing=int(find(h.begin(),h.end(),0)-h.begin());assert(missing<6);
 bool a=false,b=false;for(size_t j=0;j<labels.size();++j)if(int(j)!=blank){auto [x,y]=E[labels[j]];if(flip>>j&1)swap(x,y);a|=(x==u&&y==missing);b|=(x==v&&y==missing);}
 return a&&b?3:0;
}
int main(){for(int t:{16,17})for(int b:{0,1}){
 int n=24-t-b;Stats st;
 for(unsigned m=0;m<(1u<<12);++m)if(popcount(m)==n){vector<int> labels;for(int j=0;j<12;++j)if(m>>j&1)labels.push_back(j);map<Key,Rec> rec;
  if(!b){for(int f=0;f<(1<<n);++f)record(labels,f,-1,rec,st);}else{for(int blank=0;blank<n;++blank)for(int f=0;f<(1<<n);++f)if(!(f>>blank&1))record(labels,f,blank,rec,st);}
  for(auto &[key,v]:rec){auto &[h,r,p]=key;(void)r;(void)p;++st.sectors;if(v.count==1)++st.singles;
   if(t==16){assert(v.count>1);continue;}
   int c=predict(labels,h,v.flip,v.blank);assert((c!=0)==(v.count==1));if(c==1)++st.b0;if(c==2)++st.b1dup;if(c==3)++st.b1distinct;
  }
 }
 cout<<"t="<<t<<" b="<<b<<" sectors="<<st.sectors<<" raw="<<st.raw<<" singleton="<<st.singles<<" b0="<<st.b0<<" b1dup="<<st.b1dup<<" b1distinct="<<st.b1distinct<<'\n';
 }cout<<"PASS: raw row assignments agree with cycle criteria\n";}
