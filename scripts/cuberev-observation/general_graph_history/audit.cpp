#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#include <bit>
using namespace std;
using U=uint64_t;
struct Test {string name; int v; vector<string> edges;};
vector<string> complete(int n){vector<string> r;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)r.push_back(string{char('A'+i),char('A'+j)});return r;}
int main(){vector<Test> tests={{"K5",5,complete(5)},{"K6",6,complete(6)},{"K222",6,{}},{"K44",8,{}}};for(int i=0;i<6;i++)for(int j=i+1;j<6;j++)if(i/2!=j/2)tests[2].edges.push_back(string{char('A'+i),char('A'+j)});for(int i=0;i<4;i++)for(int j=4;j<8;j++)tests[3].edges.push_back(string{char('A'+i),char('A'+j)});
for(const auto& t:tests){int n=t.edges.size(),N=2*n;string base;for(auto& p:t.edges)base+=p;vector<string> ball;auto gen=[&](auto&& self,int i,U used,int flip,int parity,string s,int d)->void{if(i==n){if(!flip&&!parity)ball.push_back(s);return;}for(int k=0;k<n;k++)if(!(used>>k&1))for(int o=0;o<2;o++){string x=t.edges[k];if(o)swap(x[0],x[1]);int nd=d+(x[0]!=base[2*i])+(x[1]!=base[2*i+1]);if(nd<=4)self(self,i+1,used|(U(1)<<k),flip^o,parity^(popcount(used>>(k+1))&1),s+x,nd);}};gen(gen,0,0,0,0,"",0);
long long reports=0,supports=0,checks=0,phantoms=0;int maxHigh=0,H=2*n-t.v-1;
auto test=[&](const string& y){reports++;vector<U> pairs;int near=0;for(auto&x:ball){U m=0;int d=0;for(int i=0;i<N&&d<=2;i++)if(x[i]!=y[i]){d++;m|=U(1)<<i;}if(d<=1)near++;else if(d==2)pairs.push_back(m);}assert(near<=1);sort(pairs.begin(),pairs.end());assert(adjacent_find(pairs.begin(),pairs.end())==pairs.end());U high=0;vector<int> id(n,-1);int invalid=-1,dupa=-1,dupb=-1,flip=0;for(int r=0;r<n;r++){for(int k=0;k<n;k++)for(int o=0;o<2;o++){auto x=t.edges[k];if(o)swap(x[0],x[1]);if(x==y.substr(2*r,2)){id[r]=k;flip^=o;}}if(id[r]<0)invalid=r;for(int j=0;j<r;j++)if(id[r]>=0&&id[j]==id[r])dupa=r,dupb=j;}if(invalid>=0)high=U(3)<<(2*invalid);else if(dupa>=0)high=(U(3)<<(2*dupa))|(U(3)<<(2*dupb));else{int p=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)p^=id[i]>id[j];if(flip){for(int r=0;r<n;r++)high|=U(1)<<(2*r);}else if(p){phantoms++;vector<vector<int>> gs(t.v);for(int i=0;i<N;i++)gs[y[i^1]-'A'].push_back(i);int expected=0;for(int v=0;v<t.v;v++){int d=gs[v].size();assert(d>=4);expected+=d*(d-1)/2;for(int j=0;j<d-(v==0?2:1);j++)high|=U(1)<<gs[v][j];}assert(!near&&int(pairs.size())==expected);assert(popcount(high)==H);}else assert(near==1&&pairs.empty());}
assert(popcount(high)<=H);maxHigh=max(maxHigh,popcount(high));int left=near;for(U m:pairs){left+=!(m&high);supports++;}assert(left<=1);for(int e=1;e<=64;e++){int h=e+1,k=h/2;int alive=near;for(U m:pairs)alive+=(2*k+(h%2?popcount(m&high):0)<=e);assert(alive<=1);assert(3*k>=h);assert(N*k+(h%2?popcount(high):0)<=n*h+(h%2)*(n-t.v-1));checks++;}};
test(base);for(int i=0;i<N;i++)for(char a='A';a<'A'+t.v;a++)if(a!=base[i]){auto y=base;y[i]=a;test(y);for(int j=i+1;j<N;j++)for(char b='A';b<'A'+t.v;b++)if(b!=base[j]){auto z=y;z[j]=b;test(z);}}
cout<<t.name<<" n="<<n<<" v="<<t.v<<" ball="<<ball.size()<<" reports="<<reports<<" pairs="<<supports<<" phantom="<<phantoms<<" high="<<maxHigh<<" budget_checks="<<checks<<"\n";}}
