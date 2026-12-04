#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Matrix=vector<vector<int>>;
int det(const Matrix& a){if(a.empty())return 1;int s=0;for(size_t j=0;j<a.size();++j){Matrix b;for(size_t i=1;i<a.size();++i){vector<int> r;for(size_t l=0;l<a.size();++l)if(l!=j)r.push_back(a[i][l]);b.push_back(r);}s+=(j%2?-1:1)*a[0][j]*det(b);}return s;}
int main(){
 // Contract marked triangle's two tree edges. Reduced Laplacian on the three remaining colors.
 Matrix triangle={{4,-1,-1},{-1,4,-1},{-1,-1,4}};
 int marked=6*4*det(triangle);assert(marked==1200);
 // Adjacent sinks in K2,2,2. Other vertices A,B,C,D have all edges except CD.
 auto adj=[](int i,int j){return i!=j&&!(i>=2&&j>=2);};Matrix L(4,vector<int>(4));
 for(int i=0;i<4;++i)for(int j=0;j<4;++j)L[i][j]=i==j?4:adj(i,j)?-1:0;
 int forests=det(L);array<int,4> paths{};vector<int> p;
 auto walk=[&](auto&& self,int used)->void{int len=int(p.size())-1;if(len&&adj(p.front(),p.back())){Matrix m=L;for(int i=0;i<len;++i){m[p[i]]=vector<int>(4);m[p[i]][p[i]]=1;m[p[i]][p[i+1]]=-1;}paths[len]+=det(m);}if(len<3)for(int j=0;j<4;++j)if(!(used>>j&1)&&adj(p.back(),j)){p.push_back(j);self(self,used|(1<<j));p.pop_back();}};
 for(int i=0;i<4;++i){p={i};walk(walk,1<<i);}
 // Independent direct parent-map enumeration; compare rooted forests and ancestor-path incidences.
 array<int,6> part{0,1,2,0,1,2};array<int,4> V{2,3,4,5};array<int,6> par{};int raw=0;array<int,4> rawPaths{};
 auto visit=[&](auto&& self,int i)->void{if(i<4){int u=V[i];for(int v=0;v<6;++v)if(part[u]!=part[v]){par[u]=v;self(self,i+1);}return;}for(int u:V){int x=u;unsigned seen=0;while(x>=2){if(seen>>x&1)return;seen|=1u<<x;x=par[x];}}++raw;for(int u:V){int x=par[u],len=1;while(x>=2){if(part[x]!=part[u])++rawPaths[len];x=par[x];++len;}}};visit(visit,0);
 assert(raw==forests&&paths==rawPaths&&forests==160);assert(paths[1]==328&&paths[2]==80&&paths[3]==12);
 int dags=(12*forests-paths[1]-paths[2]-paths[3])/2;assert(dags==750);int duplicate=12*2*dags;assert(duplicate==18000);
 cout<<"marked_triangle_tree_count="<<marked<<" rooted_forests="<<forests<<" path_incidence="<<paths[1]<<","<<paths[2]<<","<<paths[3]<<" dags_per_sink_pair="<<dags<<" duplicate_signed_sectors="<<duplicate<<'\n';
 cout<<"PASS: determinant and raw parent-map counts agree\n";
}
