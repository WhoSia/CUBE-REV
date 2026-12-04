#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using I=int64_t;
using H=array<int,6>;
constexpr array<pair<int,int>,12> E={{{0,1},{0,2},{0,4},{0,5},{3,1},{3,2},{3,4},{3,5},{2,1},{2,4},{5,4},{5,1}}};
// Certificate predicate from the previously independently audited cycle theorem.
int classify(unsigned mask){
 H h{};array<vector<pair<int,int>>,6> adj;int blank=-1,b=0;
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
int choose(int n,int k){if(k<0||k>n)return 0;int r=1;for(int i=1;i<=k;++i)r=r*(n-i+1)/i;return r;}
struct Action{H completed{}; int blank=0; auto operator<=>(const Action&) const=default;}; // blank=0, 1=canonical side0, 2=canonical side1, 3=both
struct Rat{I p=0,q=1;Rat()=default;Rat(I x,I y){assert(y>0);I g=gcd(x,y);p=x/g;q=y/g;}Rat operator+(Rat b) const {I g=gcd(q,b.q);return Rat(p*(b.q/g)+b.p*(q/g),q/g*b.q);}bool operator<(Rat b)const{return p*b.q<b.p*q;}};
int color(int j,int s){return s?E[j].second:E[j].first;}
// Independent conditional raw response partition: no certificate predicate or quotient.
pair<I,I> rawConditional(const H &h,const Action &a){
 vector<int> colors,query;for(int c=0;c<6;++c)for(int j=0;j<h[c];++j){if(j<a.completed[c])query.push_back(2*int(colors.size())+1);colors.push_back(c);}assert(colors.size()==11);
 for(int side=0;side<2;++side){if(a.blank>>side&1)query.push_back(22+side);}
 assert(query.size()==6);
 array<int,12> labels{},sides{};map<unsigned,I> counts;I total=0;
 auto visit=[&](auto&& self,int row,int used,int flip,int sign)->void{
  if(row==11){int j=countr_zero(unsigned(4095^used));labels[11]=j;sides[11]=flip;sign^=popcount(unsigned(used>>(j+1)))&1;unsigned key=unsigned(sign);for(int q:query)key=6*key+color(labels[q/2],sides[q/2]^(q%2));++counts[key];++total;return;}
  for(int j=0;j<12;++j)if(!(used>>j&1))for(int side=0;side<2;++side)if(color(j,side)==colors[row]){labels[row]=j;sides[row]=side;self(self,row+1,used|(1<<j),flip^side,sign^(popcount(unsigned(used>>(j+1)))&1));}
 };visit(visit,0,0,0,0);I good=0;for(auto [key,n]:counts){(void)key;good+=(n==1);}return {good,total};
}
int main(){
 map<H,I> prefix;map<H,map<Action,I>> incidence;array<I,4> cert{},pairs{};I prefixCount=0;
 // All 11-address first-touch prefixes of one solved state; orbit of the fixed prefix.
 for(int blank=0;blank<12;++blank){for(unsigned s=0;s<(1u<<12);++s)if(!(s>>blank&1)){H h{};for(int j=0;j<12;++j)if(j!=blank)++h[color(j,s>>j&1)];++prefix[h];++prefixCount;}}
 // Every pair (certificate S, first-touch P subset S). Transform P's sides to zero by
 // even flips, correcting the parity on the unobserved row; its second-block side is gauge dependent.
 for(unsigned m=0;m<(1u<<24);++m)if(popcount(m)==17){int t=classify(m);if(!t)continue;++cert[t];
  for(int blank=0;blank<12;++blank){bool ok=true;for(int j=0;j<12;++j)if(j!=blank&&!((m>>(2*j))&3))ok=false;if(!ok)continue;
   H h{},k{};auto visit=[&](auto&& self,int j,int parity)->void{if(j==12){int b=(m>>(2*blank))&3;if(b==1||b==2){if(parity)b=3-b;}++incidence[h][{k,b}];++pairs[t];return;}if(j==blank){self(self,j+1,parity);return;}unsigned z=(m>>(2*j))&3;for(int s=0;s<2;++s)if(z>>s&1){int c=color(j,s);++h[c];if(z==3)++k[c];self(self,j+1,parity^s);--h[c];if(z==3)--k[c];}};visit(visit,0,0);
  }
 }
 assert(prefixCount==24576);assert((cert==array<I,4>{0,4464,9000,1200}));
 Rat bestTotal,blindTotal,oneSideTotal;I classes=0,positiveHist=0;array<I,4> wins{};I ties=0;I sideAsym=0;array<int,4> checked{};int sideChecks=0;I rawStates=0;
 for(auto &[h,D]:prefix){auto &A=incidence[h];Rat best;int chosen=-1,nties=0;array<Rat,4> byBlank{};
  for(auto &[a,N]:A){I m=1;int sum=popcount(unsigned(a.blank));for(int c=0;c<6;++c){m*=choose(h[c],a.completed[c]);sum+=a.completed[c];}assert(m>0&&sum==6);assert(N<=D*m);Rat v(N,m);++classes;if(byBlank[a.blank]<v)byBlank[a.blank]=v;if(best<v){best=v;chosen=a.blank;nties=1;}else if(!(v<best)&&!(best<v))++nties;
   if(checked[a.blank]<3){auto [good,total]=rawConditional(h,a);assert(good*D*m==total*N);++checked[a.blank];rawStates+=total;}
   if(a.blank==1){auto b=a;b.blank=2;auto it=A.find(b);if(it==A.end()||it->second!=N){++sideAsym;if(sideChecks<8){auto [good,total]=rawConditional(h,b);assert(good*D*m==total*(it==A.end()?0:it->second));++sideChecks;rawStates+=total;}}}
  }
  if(chosen>=0){++positiveHist;++wins[chosen];if(nties>1)++ties;}bestTotal=bestTotal+best;
  // Bound on policy constrained to never touch the final blank (type II/III), and
  // best using exactly one side of that blank, as two natural action restrictions.
  blindTotal=blindTotal+byBlank[0];Rat one=byBlank[1]<byBlank[2]?byBlank[2]:byBlank[1];oneSideTotal=oneSideTotal+one;
 }
 cout<<"prefix_masks="<<prefixCount<<" histograms="<<prefix.size()<<" positive_histograms="<<positiveHist<<" positive_action_classes="<<classes<<" tied_histograms="<<ties<<" asymmetric_blank_side_classes="<<sideAsym<<'\n';
 cout<<"certificate_prefix_pairs="<<pairs[1]<<","<<pairs[2]<<","<<pairs[3]<<" total="<<pairs[1]+pairs[2]+pairs[3]<<'\n';
 cout<<"best_blank_choice_histograms="<<wins[0]<<","<<wins[1]<<","<<wins[2]<<","<<wins[3]<<'\n';
 auto report=[&](const char *name,Rat r){r=Rat(r.p,r.q*prefixCount);cout<<name<<"="<<r.p<<"/"<<r.q<<" decimal="<<double(r.p)/double(r.q)<<'\n';};report("two_block_optimum",bestTotal);report("blank_untouched_optimum",blindTotal);report("exactly_one_blank_side_optimum",oneSideTotal);
 // Independent global pair incidence sum by action blank type; compare the number
 // of compatible P for each certificate type (7*32+5*16, or 64).
 assert(pairs[1]==4464*(7*32+5*16));assert(pairs[2]==9000*64);assert(pairs[3]==1200*64);
 cout<<"raw_conditional_controls="<<accumulate(checked.begin(),checked.end(),sideChecks)<<" raw_candidate_occurrences="<<rawStates<<'\n';
 cout<<"PASS: exact two-block incidence aggregation\n";
}
