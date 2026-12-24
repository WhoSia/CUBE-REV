#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
long long statesD=0,statesS=0,cases=0;
struct Game{
 int n,b,N,W; vector<int> c,p,q,md,ms;
 Game(vector<int> cls,int R): n(cls.size()),b(R+1),c(cls),p(n,1),q(n,1){
  for(int i=1;i<n;i++){p[i]=p[i-1]*b;q[i]=q[i-1]*3;}
  N=p.back()*b;W=q.back()*3;md.assign(N,-1);ms.assign(N*W,-1);
 }
 bool open(const vector<int>& r){int x=-1;for(int i=0;i<n;i++)if(r[i]){if(x<0)x=c[i];else if(x!=c[i])return true;}return false;}
 vector<int> decode(int z){vector<int>r(n);for(int i=0;i<n;i++)r[i]=z/p[i]%b;return r;}
 int next(int z,const vector<int>&r,int i,int a){for(int j=0;j<n;j++)if(r[j]&&((j==i)==(a==0)))z-=p[j];return z;}
 int d(int z){int&v=md[z];if(v>=0)return v;statesD++;auto r=decode(z);if(!open(r))return v=0;
  int best=100000;for(int i=0;i<n;i++){int a=next(z,r,i,0),b=next(z,r,i,1);if(a==z||b==z)continue;best=min(best,1+max(d(a),d(b)));}assert(best<100000);return v=best;}
 int s(int z,int w){int&v=ms[z+N*w];if(v>=0)return v;statesS++;auto r=decode(z);if(!open(r))return v=0;
  int best=100000;for(int i=0;i<n;i++){int k=w/q[i]%3, worst=0;bool ok=true;for(int a=0;a<2;a++){if(k&&k!=a+1)continue;int zz=next(z,r,i,a),ww=k?w:w+(a+1)*q[i];if(zz==z&&ww==w){ok=false;break;}worst=max(worst,s(zz,ww));}if(ok)best=min(best,1+worst);}assert(best<100000);return v=best;}
 pair<int,int> formula(const vector<int>&r){
  int T=accumulate(r.begin(),r.end(),0), D=100000,S=100000;
  for(int k=0;k<=c.back();k++){
   int sum=0,m=0;vector<int>v;for(int i=0;i<n;i++)if(c[i]==k){sum+=r[i];m=max(m,r[i]);}else v.push_back(i);
   D=min(D,T-sum+m-1);
   do{auto x=r;int z=T-sum;for(int t=0;t<(int)v.size();t++){int h=0;for(int j=0;j<n;j++)if(c[j]!=c[v[t]])h=max(h,x[j]);z=max(z,t+h);x[v[t]]--;}S=min(S,z);}while(next_permutation(v.begin(),v.end()));
  }return {D,S};
 }
};
void parts(int n,int rem,int maxp,vector<int>&v,int R){
 if(!rem){if(v.size()<2)return;vector<int>c;for(int i=0;i<(int)v.size();i++)for(int j=0;j<v[i];j++)c.push_back(i);
  Game g(c,R);for(int z=0;z<g.N;z++){auto r=g.decode(z);if(*min_element(r.begin(),r.end())==0)continue;auto [D,S]=g.formula(r);assert(g.d(z)==D);assert(g.s(z,0)==S);cases++;}return;}
 for(int k=min(rem,maxp);k>=1;k--){v.push_back(k);parts(n,rem-k,k,v,R);v.pop_back();}
}
int main(){for(int n=2;n<=6;n++){vector<int>v;parts(n,n,n,v,n<=5?4:3);}cout<<"PASS n=2..5 residual=1..4; n=6 residual=1..3; cases="<<cases<<" changing_states="<<statesD<<" stationary_states="<<statesS<<"\n";}
