#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
int h(const string&a,const string&b){int d=0;for(size_t i=0;i<a.size();++i)d+=a[i]!=b[i];return d;}
struct Control{long long histories=0,pairs=0,patterns=0;int maxextra=0;};
int main(){
  vector<string> w;for(int i=0;i<81;i++){string s(4,'0');int j=i;for(char&c:s){c+=j%3;j/=3;}w.push_back(s);}
  Control C[2];for(int e=4;e<=5;e++){auto&c=C[e-4];for(auto&a:w)for(auto&b:w){int D=h(a,b);if(D<e-3||D>e)continue;++c.histories;c.maxextra=max(c.maxextra,D*(2*(e-D)+1));vector<string> live;for(auto&x:w)if(h(x,a)+h(x,b)<=e)live.push_back(x);
    for(size_t i=0;i<live.size();i++)for(size_t j=i+1;j<live.size();j++){auto&x=live[i];auto&y=live[j];if(h(x,y)<3)continue;++c.pairs;bool diff=false;for(int k=0;k<4;k++)if(a[k]!=b[k]&&x[k]!=y[k])diff=true;assert(diff);}
    int m=2*(e-D)+1;for(int k=0;k<(1<<m);k++)if(__builtin_popcount((unsigned)k)<=e-D){assert(__builtin_popcount((unsigned)k)<m-__builtin_popcount((unsigned)k));++c.patterns;}
  }}
  const vector<string>E={"UR","UF","UL","UB","DR","DF","DL","DB","FR","FL","BL","BR"};const string A="URFDLB";string base;for(auto&s:E)base+=s;vector<string> rivals;
  auto rec=[&](auto&&self,int row,int used,int flip,int parity,string s,int d)->void{if(row==12){if(flip==0&&parity==0&&d==3)rivals.push_back(s);return;}for(int k=0;k<12;k++)if(!(used>>k&1))for(int o=0;o<2;o++){string x=E[k];if(o)swap(x[0],x[1]);int dd=d+(x[0]!=base[2*row])+(x[1]!=base[2*row+1]);if(dd>3)continue;self(self,row+1,used|(1<<k),flip^o,parity^(__builtin_popcount((unsigned)(used>>(k+1)))&1),s+x,dd);}};
  rec(rec,0,0,0,0,"",0);assert(rivals.size()==48);int near=0,ambig=0,maxR=0,branches=0;
  for(int i=0;i<24;i++)for(char c:A)if(c!=base[i]){string y=base;y[i]=c;++near;vector<string> R;for(auto&v:rivals)if(h(v,y)<=2)R.push_back(v);maxR=max(maxR,(int)R.size());assert(R.size()<=2);if(R.empty())continue;++ambig;for(auto&v:R){assert(v[i]==c);assert(h(v,y)==2);++branches;}if(R.size()==2)assert(h(R[0],R[1])>=3);}
  // e=5, D=1: exhaustive ternary near-record conditions on minimum-distance-three pairs.
  long long r0pairs=0,r1pairs=0,r2checks=0;for(auto&a:w)for(auto&b:w)if(h(a,b)==1){int q=0;while(a[q]==b[q])q++;vector<string>live;for(auto&x:w)if(h(x,a)+h(x,b)<=5)live.push_back(x);auto r=[&](const string&x){int z=0;for(int j=0;j<4;j++)if(j!=q)z+=x[j]!=a[j];return z;};
    for(auto&x:live)for(auto&y:live)if(h(x,y)>=3){if(r(x)==0){assert(r(y)==2&&x[q]!=y[q]);assert(h(y,a)+h(y,b)==5);++r0pairs;}if(x[q]==y[q]&&r(x)==1){assert(r(y)==2);assert(h(y,a)+h(y,b)==5);++r1pairs;}}
    for(auto&x:live)if(r(x)==2){assert(h(x,a)+h(x,b)==5);++r2checks;}
  }
  // Worst-case binary indicators from adversarial substitutions for near-reference discrimination.
  int tests=0;for(auto spec:vector<array<int,3>>{{3,2,0},{5,3,1},{5,4,0}}){auto [m,rx,rv]=spec;for(int mask=0;mask<(1<<m);mask++){int k=__builtin_popcount((unsigned)mask);assert(!(k<=rx&&k>=m-rv));if(k<=rx||k>=m-rv)tests++;}}
  string a="000",b="100",x="010",y="001";assert(h(x,a)+h(x,b)<=4&&h(y,a)+h(y,b)<=4&&x[0]==y[0]&&h(x,y)==2);
  cout<<"{\n";for(int i=0;i<2;i++){auto c=C[i];cout<<"  \"e"<<i+4<<"_disagreement\": {\"histories\": "<<c.histories<<", \"compatible_pairs\": "<<c.pairs<<", \"majority_patterns\": "<<c.patterns<<", \"max_tail_in_length_four\": "<<c.maxextra<<"},\n";}
  cout<<"  \"normalized_distance_three_rivals\": "<<rivals.size()<<",\n  \"one_sticker_transcripts\": "<<near<<",\n  \"ambiguous_one_sticker_transcripts\": "<<ambig<<",\n  \"rival_occurrences\": "<<branches<<",\n  \"max_rivals\": "<<maxR<<",\n  \"e5_D1_r0_pair_checks\": "<<r0pairs<<",\n  \"e5_D1_r1_fixed_q_pair_checks\": "<<r1pairs<<",\n  \"e5_D1_r2_spent_checks\": "<<r2checks<<",\n  \"near_reference_binary_patterns\": "<<tests<<",\n  \"minimum_distance_two_negative_control\": true\n}\n";
}
