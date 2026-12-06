#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using I=uint64_t;
constexpr array<pair<int,int>,12> E={{{0,1},{0,2},{0,4},{0,5},{3,1},{3,2},{3,4},{3,5},{2,1},{2,4},{5,4},{5,1}}};
constexpr string_view COLORS="URFDLB";
struct State{array<unsigned char,24> c{};int sign=0;};
using Prefix=array<int,11>;
vector<State> enumerate(const Prefix& p){vector<State> out;State cur;
 auto dfs=[&](auto&& self,int row,unsigned used,int flip,int sign)->void{
  if(row==12){cur.sign=sign;out.push_back(cur);return;}
  for(int j=0;j<12;j++)if(!(used>>j&1))for(int s=0;s<2;s++){
   auto [u,v]=E[j];if(s)swap(u,v);if(row<11&&u!=p[row])continue;if(row==11&&s!=flip)continue;
   cur.c[2*row]=u;cur.c[2*row+1]=v;self(self,row+1,used|(1u<<j),flip^s,sign^(popcount(used>>(j+1))&1));
  }
 };dfs(dfs,0,0,0,0);return out;
}
constexpr unsigned firstMask=0x155555u; // bits 0,2,...,20
array<int,24> order(const Prefix& p){array<int,12> rows{};iota(rows.begin(),rows.end(),0);stable_sort(rows.begin(),rows.begin()+11,[&](int a,int b){return p[a]<p[b];});array<int,24> q{};for(int i=0;i<12;i++){q[2*i]=2*rows[i];q[2*i+1]=2*rows[i]+1;}return q;}
int choose(const vector<State>& states,const vector<int>& ids,unsigned used,int t,const array<int,24>& ord){I best=~I(0),worst=~I(0);int result=-1;for(int q:ord)if(!(used>>q&1)){
 array<I,12> f{};for(int i:ids){auto& x=states[i];++f[x.c[q]+(t==13?6*x.sign:0)];}I score=0,mx=0;for(I w:f){score+=w*w;mx=max(mx,w);}if(score<best||(score==best&&mx<worst)){best=score;worst=mx;result=q;}}
 return result;
}
I fact(int n){I x=1;for(int j=2;j<=n;j++)x*=j;return x;}
struct Audit{array<I,25> hist{};I candidates=0,prefixes=0,maxCandidates=0,nodes=0;};
void walk(const vector<State>& states,const vector<int>& ids,unsigned used,int t,bool known,const array<int,24>& ord,I weight,Audit& a){if(ids.empty())return;if(t>=14&&!known){array<vector<int>,2> parts;for(int i:ids)parts[states[i].sign].push_back(i);for(auto& x:parts)walk(states,x,used,t,true,ord,weight,a);return;}if(ids.size()==1){a.hist[t]+=weight;return;}assert(t<24);++a.nodes;int q=choose(states,ids,used,t,ord);assert(q>=0);array<vector<int>,6> parts;for(int i:ids)parts[states[i].c[q]].push_back(i);for(auto& x:parts)walk(states,x,used|(1u<<q),t+1,known,ord,weight,a);}
void audit(){Audit a;Prefix p{};array<int,6> h{};auto gen=[&](auto&& self,int color,int left)->void{if(color==6){if(left)return;int i=0;I w=fact(11);for(int c=0;c<6;c++){w/=fact(h[c]);for(int j=0;j<h[c];j++)p[i++]=c;}auto st=enumerate(p);if(st.empty())return;++a.prefixes;a.candidates+=st.size();a.maxCandidates=max(a.maxCandidates,I(st.size()));vector<int> ids(st.size());iota(ids.begin(),ids.end(),0);walk(st,ids,firstMask,11,false,order(p),w,a);return;}for(int k=0;k<=min(4,left);k++){h[color]=k;self(self,color+1,left-k);}};gen(gen,0,11);I total=0,cost=0;for(int t=0;t<=24;t++){total+=a.hist[t];cost+=t*a.hist[t];if(a.hist[t])cout<<"depth="<<t<<" mass="<<a.hist[t]<<'\n';}assert(total==980995276800ULL&&a.prefixes==1362);cout<<"total="<<total<<" cost="<<cost<<" prefixes="<<a.prefixes<<" raw_candidates="<<a.candidates<<" max_prefix_candidates="<<a.maxCandidates<<" policy_nodes="<<a.nodes<<'\n';}
int color(char c){auto p=COLORS.find(c);return p==string_view::npos?-1:int(p);}
int main(int argc,char** argv){if(argc==2&&string(argv[1])=="--audit"){audit();return 0;}if(argc!=2){cerr<<"Usage: planner --audit OR planner PREFIX (11 colors in URFDLB).\nThen enter a reply color per recommended address, and 0/1 sign after read 14. Addresses are 0..23 in initial coordinates.\n";return 2;}string s=argv[1];if(s.size()!=11){cerr<<"invalid prefix\n";return 2;}Prefix p{};for(int i=0;i<11;i++){p[i]=color(s[i]);if(p[i]<0){cerr<<"invalid color\n";return 2;}}auto states=enumerate(p);vector<int> ids(states.size());iota(ids.begin(),ids.end(),0);auto ord=order(p);unsigned used=firstMask;int t=11;bool known=false;while(true){if(ids.empty()){cerr<<"INCONSISTENT observations\n";return 1;}if(t>=14&&!known){cout<<"PERMUTATION_SIGN (0 even, 1 odd): "<<flush;int a;if(!(cin>>a)||a<0||a>1)return 2;erase_if(ids,[&](int i){return states[i].sign!=a;});known=true;continue;}if(ids.size()==1){cout<<"IDENTIFIED after "<<t<<" edge reads: ";for(auto c:states[ids[0]].c)cout<<COLORS[c];cout<<'\n';return 0;}int q=choose(states,ids,used,t,ord);if(q<0){cerr<<"no separating address\n";return 1;}cout<<"candidates="<<ids.size()<<" READ address "<<q<<" (row "<<q/2<<", side "<<q%2<<"): "<<flush;char reply;if(!(cin>>reply)||color(reply)<0)return 2;erase_if(ids,[&](int i){return states[i].c[q]!=color(reply);});used|=1u<<q;++t;}}
