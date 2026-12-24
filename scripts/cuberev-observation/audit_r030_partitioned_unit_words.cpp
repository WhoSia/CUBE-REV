#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
long long cases=0, states=0;
struct Game {
 int n,h,base; vector<int> cls,powb,memo;
 Game(vector<int> c,int H): n(c.size()),h(H),base(H+1),cls(c),powb(n,1) {
   for(int i=1;i<n;i++)powb[i]=powb[i-1]*base;
   memo.assign(powb.back()*base,-1);
 }
 int solve(int id){
  int &v=memo[id]; if(v>=0)return v; ++states;
  vector<int> r(n); int first=-1;bool mixed=false;
  for(int i=0;i<n;i++){r[i]=id/powb[i]%base;if(r[i]){if(first<0)first=cls[i];else mixed|=cls[i]!=first;}}
  if(!mixed)return v=0;
  int best=100000;
  for(int i=0;i<n;i++){
   int zero=id-(r[i]?powb[i]:0),one=id;
   for(int j=0;j<n;j++)if(j!=i&&r[j])one-=powb[j];
   if(zero==id||one==id)continue;
   best=min(best,1+max(solve(zero),solve(one)));
  }
  assert(best<100000);return v=best;
 }
};
void partitions(int rem,int mx,vector<int>& p,int n){
 if(!rem){
  if(p.size()<2)return;
  vector<int> cls;for(int i=0;i<(int)p.size();i++)for(int j=0;j<p[i];j++)cls.push_back(i);
  for(int h=1;h<=4;h++){
   Game g(cls,h);int id=g.memo.size()-1;int d=g.solve(id);
   int expected=(n-p[0]+1)*h-1;
   assert(d==expected); ++cases;
  }return;
 }
 for(int k=min(rem,mx);k>=1;k--){p.push_back(k);partitions(rem-k,k,p,n);p.pop_back();}
}
int main(){for(int n=2;n<=7;n++){vector<int> p;partitions(n,n,p,n);}cout<<"PASS partitions n=2..7 E=0..3 cases="<<cases<<" memo_states="<<states<<"\n";}
