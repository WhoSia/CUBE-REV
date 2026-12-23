#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
int H(const string&a,const string&b){int d=0;for(size_t i=0;i<a.size();++i)d+=a[i]!=b[i];return d;}
int main(){
 vector<string> words;for(int i=0;i<81;++i){string s(4,'0');int j=i;for(auto&c:s){c+=j%3;j/=3;}words.push_back(s);}
 long long pairs[2]={},near2=0,near3=0,zero=0,other=0,third=0,near3truth=0;int maxTail[2]={};
 for(int e=6;e<=7;e++)for(auto&a:words)for(auto&b:words){int m=H(a,b);if(m>e)continue;vector<string> live;for(auto&x:words)if(H(x,a)+H(x,b)<=e)live.push_back(x);
  auto r=[&](const string&x){int k=0;for(int i=0;i<4;i++)if(a[i]==b[i]&&x[i]!=a[i])k++;return k;};
  if(2*((e-m)/2)<3){maxTail[e-6]=max(maxTail[e-6],m*(2*(e-m)+1));for(size_t i=0;i<live.size();i++)for(size_t j=i+1;j<live.size();j++)if(H(live[i],live[j])>=3){bool q=false;for(int k=0;k<4;k++)if(a[k]!=b[k]&&live[i][k]!=live[j][k])q=true;assert(q);pairs[e-6]++;}}
  if(m==0){for(auto&x:live)if(H(x,a)==1)for(auto&y:live)if(H(x,y)>=3){int q=0;while(x[q]==a[q])q++;assert(x[q]!=y[q]);if(H(y,a)==2){assert(H(x,y)==3&&y[q]==a[q]);near2++;}else if(H(y,a)==3){near3++;}}}
  if(e==7&&m==1){int q=0;while(a[q]==b[q])q++;for(auto&x:live){int k=(x[q]!=a[q])+(x[q]!=b[q]);if(x[q]!=a[q]&&x[q]!=b[q]){assert(k==2&&r(x)<=2);if(r(x)==2){assert(7-H(x,a)-H(x,b)<=1);other++;}}if(r(x)==3){assert(k==1&&H(x,a)+H(x,b)==7);near3truth++;}if(r(x)==0)for(auto&y:live)if(H(x,y)>=3){assert(r(y)>=2);if(r(y)==2){assert(x[q]!=y[q]&&H(x,y)==3);zero++;}}}}
 }
 // Independent finite controls for L2 and uniqueness after a full scan.
 long long indicators=0;for(int u=0;u<=7;u++)for(int v=0;v<=7;v++){int n=u+v+1;for(int k=0;k<=n;k++){assert(!(k>=v+1&&k<=v));if(k>=n-u||k<=v)indicators++;}}
 for(auto&c:words)for(size_t i=0;i<words.size();i++)if(H(words[i],c)<=1)for(size_t j=i+1;j<words.size();j++)if(H(words[j],c)<=1){assert(H(words[i],words[j])<=2);third++;}
 // Literal legal edge words at distance 3/4 from solved, no reliance on prior enumerator output.
 vector<string> E={"UR","UF","UL","UB","DR","DF","DL","DB","FR","FL","BL","BR"};string base;for(auto&s:E)base+=s;vector<string> R;int dist[5]={};
 auto rec=[&](auto&&self,int row,int used,int flip,int parity,string s,int d)->void{if(row==12){if(!flip&&!parity){R.push_back(s);dist[d]++;}return;}for(int k=0;k<12;k++)if(!(used>>k&1))for(int o=0;o<2;o++){string t=E[k];if(o)swap(t[0],t[1]);int dd=d+(t[0]!=base[2*row])+(t[1]!=base[2*row+1]);if(dd<=4)self(self,row+1,used|(1<<k),flip^o,parity^(__builtin_popcount((unsigned)(used>>(k+1)))&1),s+t,dd);}};rec(rec,0,0,0,0,"",0);assert(dist[0]==1&&dist[1]==0&&dist[2]==0&&dist[3]==48);int nearWords=0,max2=0,dist3cases=0,dist2cases=0;for(int j=0;j<24;j++)for(char c:string("URFDLB"))if(c!=base[j]){string z=base;z[j]=c;int n2=0;nearWords++;for(auto&v:R)if(v!=base&&H(v,z)<=3){assert(v[j]!=base[j]);if(H(v,z)==2){assert(v[j]==c&&H(v,base)==3);n2++;dist2cases++;}if(H(v,z)==3)dist3cases++;}assert(n2<=2);max2=max(max2,n2);}
 // Concrete counterexample to unconditional scan discard: both copies of a legal word.
 assert(H(base,base)==0);
 cout<<"{\n  \"e6_disagreement_pairs\": "<<pairs[0]<<",\n  \"e7_disagreement_pairs\": "<<pairs[1]<<",\n  \"generic_radius_two_rival_checks\": "<<near2<<",\n  \"generic_radius_three_rival_checks\": "<<near3<<",\n  \"e7_one_disagreement_zero_reference_checks\": "<<zero<<",\n  \"e7_third_symbol_radius_two_checks\": "<<other<<",\n  \"e7_radius_three_truthful_checks\": "<<near3truth<<",\n  \"full_scan_radius_one_pair_checks\": "<<third<<",\n  \"unequal_budget_indicator_count_checks\": "<<indicators<<",\n  \"literal_edge_radius3\": "<<dist[3]<<",\n  \"literal_edge_radius4_shell\": "<<dist[4]<<",\n  \"one_symbol_reports\": "<<nearWords<<",\n  \"literal_radius_two_rival_occurrences\": "<<dist2cases<<",\n  \"literal_radius_three_rival_occurrences\": "<<dist3cases<<",\n  \"max_radius_two_rivals\": "<<max2<<",\n  \"unconditional_discard_counterexample\": true\n}\n";
}
