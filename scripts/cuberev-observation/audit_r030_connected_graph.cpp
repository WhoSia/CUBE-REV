#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <queue>
#include <vector>
using namespace std;
using Edge=pair<int,int>;
struct Graph { int v; vector<Edge> e; vector<vector<pair<int,int>>> a; explicit Graph(int vertices,vector<Edge> edges):v(vertices),e(std::move(edges)),a(v){for(int i=0;i<int(e.size());++i){auto [u,w]=e[i];a[u].push_back({w,i});a[w].push_back({u,i});}} };
struct Tree {vector<int> parent,pe,component; vector<bool> used; int comps=0;};
Tree spanning(const Graph& g){Tree t; t.parent.assign(g.v,-1);t.pe.assign(g.v,-1);t.component.assign(g.v,-1);t.used.assign(g.e.size(),false);for(int u=0;u<g.v;++u)if(t.component[u]<0){int c=t.comps++;queue<int> q;q.push(u);t.component[u]=c;while(!q.empty()){int x=q.front();q.pop();for(auto [y,i]:g.a[x])if(t.component[y]<0){t.component[y]=c;t.parent[y]=x;t.pe[y]=i;t.used[i]=true;q.push(y);}}}return t;}
// Mask on reference placement: bit 2*i means first endpoint read, 2*i+1 second.
// Non-tree labels are fully read. A blank edge plus a two-root forest is
// sufficient without permutation parity. In a connected cyclic graph,
// blank a non-tree edge and direct its tree path out of one interior vertex.
unsigned witness(const Graph& g,const Tree& t,bool useCycle){const int n=int(g.e.size());unsigned m=(1u<<(2*n))-1;vector<vector<pair<int,int>>> a(g.v);for(int i=0;i<n;++i)if(t.used[i]){auto [u,v]=g.e[i];a[u].push_back({v,i});a[v].push_back({u,i});}auto blankIt=find(t.used.begin(),t.used.end(),!useCycle);assert(blankIt!=t.used.end());int blank=int(blankIt-t.used.begin());m&=~(3u<<(2*blank));auto [u,v]=g.e[blank];vector<bool> seen(g.v,false);queue<int> q;
 auto orient=[&](int i,int from){auto [x,y]=g.e[i];assert(from==x||from==y);m&=~(3u<<(2*i));m|=1u<<(2*i+(from==y));};
 auto root=[&](int x){if(!seen[x]){seen[x]=true;q.push(x);}};
 if(useCycle){assert(t.comps==1);vector<int> prev(g.v,-1),pe(g.v,-1);queue<int> p;p.push(u);prev[u]=u;while(!p.empty()){int x=p.front();p.pop();for(auto [y,i]:a[x])if(prev[y]<0){prev[y]=x;pe[y]=i;p.push(y);}}vector<int> path;for(int x=v;;x=prev[x]){path.push_back(x);if(x==u)break;}reverse(path.begin(),path.end());assert(path.size()>=3);for(size_t i=1;i<path.size();++i)orient(pe[path[i]],i==1?path[i]:path[i-1]);for(int x:path)root(x);}
 else {root(u);root(v);for(int x=0;x<g.v;++x)if(t.parent[x]<0&&t.component[x]!=t.component[u])root(x);}
 while(!q.empty()){int x=q.front();q.pop();for(auto [y,i]:a[x])if(i!=blank&&!seen[y]){orient(i,y);root(y);}}assert(all_of(seen.begin(),seen.end(),[](bool z){return z;}));return m;}
struct Audit{uint64_t states=0;int kKnown=0,kUnknown=0;};
Audit audit(const Graph& g,const Tree& t){int n=int(g.e.size());unsigned full=(1u<<(2*n))-1;vector<uint8_t> any(full+1),same(full+1);vector<int> p(n);iota(p.begin(),p.end(),0);Audit a;do{int sign=0;for(int i=0;i<n;++i)for(int j=i+1;j<n;++j)sign^=(p[i]>p[j]);for(unsigned f=0;f<(1u<<n);++f)if(popcount(f)%2==0){unsigned diff=0;for(int i=0;i<n;++i){auto [x,y]=g.e[p[i]];if(f>>i&1)swap(x,y);diff|=unsigned(x!=g.e[i].first)<<(2*i);diff|=unsigned(y!=g.e[i].second)<<(2*i+1);}++a.states;if(diff){any[full^diff]=1;if(!sign)same[full^diff]=1;}}}while(next_permutation(p.begin(),p.end()));for(int bit=0;bit<2*n;++bit)for(unsigned m=0;m<=full;++m)if(!(m>>bit&1)){any[m]|=any[m|(1u<<bit)];same[m]|=same[m|(1u<<bit)];}
 a.kKnown=a.kUnknown=2*n;for(unsigned m=0;m<=full;++m){if(!same[m])a.kKnown=min(a.kKnown,popcount(m));if(!any[m])a.kUnknown=min(a.kUnknown,popcount(m));}
 bool forest=n==g.v-t.comps;if(t.comps==1||forest){int expectedU=forest?n-1:2*n-g.v;int expectedK=expectedU-int(!forest);assert(a.kKnown==expectedK&&a.kUnknown==expectedU);unsigned w=witness(g,t,false);assert(!any[w]&&!same[w]&&popcount(w)==expectedU);if(!forest){w=witness(g,t,true);assert(!same[w]&&popcount(w)==expectedK);}}
 return a;}
int main(){uint64_t states=0;int connected=0,forests=0,cyclic=0,disconnected=0,all=0;for(int v=2;v<=5;++v){vector<Edge> edges;for(int i=0;i<v;++i)for(int j=i+1;j<v;++j)edges.push_back({i,j});int cv=0,fv=0,dv=0;uint64_t sv=0;for(unsigned mask=1;mask<(1u<<edges.size());++mask){if(popcount(mask)>7)continue;vector<Edge> e;for(size_t j=0;j<edges.size();++j)if(mask>>j&1)e.push_back(edges[j]);Graph g(v,e);if(any_of(g.a.begin(),g.a.end(),[](auto& x){return x.empty();}))continue;auto t=spanning(g);bool f=int(e.size())==v-t.comps;if(t.comps!=1&&!f)continue;auto a=audit(g,t);++all;states+=a.states;sv+=a.states;if(t.comps==1){++connected;++cv;if(!f)++cyclic;}else{++disconnected;++dv;}if(f){++forests;++fv;}}
 cout<<"vertices="<<v<<" connected="<<cv<<" forests="<<fv<<" disconnected_forests="<<dv<<" raw_states="<<sv<<'\n';}
 cout<<"graphs="<<all<<" connected="<<connected<<" cyclic_connected="<<cyclic<<" forests="<<forests<<" disconnected_forests="<<disconnected<<" raw_states="<<states<<'\n';cout<<"PASS: raw signed observations and constructive masks agree\n";}
