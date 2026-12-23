// Every adversarial reply sequence against the switched policy on small explicit codes.
// S1 and S2 are latched: once one fires, its finish runs to the end. "reevaluate" repeats the test after each finishing read instead.
// argv[1]: "reevaluate" | none | "distance2" (code with minimum distance 2) | "shorttail" (closing tail one read too short). The last two must fail.
#include <bits/stdc++.h>
using namespace std; using W=vector<int>;
int n,q,e,k,shortTail=0,latched=1; vector<W> C; long long nodes,sw; bool bad; int tauMax;
struct S{vector<vector<int>> c; vector<int> w;}; map<vector<int>,int> memo;
int dist(const W&a,const W&b){int d=0;for(int i=0;i<n;i++)d+=a[i]!=b[i];return d;}
int err(const S&s,const W&x){int r=0;for(int i=0;i<n;i++)for(int a=0;a<q;a++)if(a!=x[i])r+=s.c[i][a];return r;}
int tau(const vector<int>&sup,int&U){int best=-1;for(int u=0;u<1<<n;u++){int c=0;for(int s:sup)c+=(s&~u)==0;if(c<=1&&__builtin_popcount(u)>best)best=__builtin_popcount(u),U=u;}return n-best;}
// zero-residual tail: read outside U; truthful replies, every live word tried as the truth
int zeroTail(const S&s,const vector<int>&al){vector<int> sup;for(int i:al){int m=0;for(int j=0;j<n;j++)if(C[i][j]!=s.w[j])m|=1<<j;if(__builtin_popcount(m)!=2)bad=true;sup.push_back(m);}
 int U=0,t=tau(sup,U);if(shortTail&&t>0){for(int j=0;j<n;j++)if(!(U>>j&1)){U|=1<<j;t--;break;}}
 for(size_t a=0;a<al.size();a++){vector<int> L=al;for(int j=0;j<n&&L.size()>1;j++)if(!(U>>j&1)){vector<int>M;for(int i:L)if(C[i][j]==C[al[a]][j])M.push_back(i);L=M;}if(L.size()!=1)bad=true;}
 tauMax=max(tauMax,t);return t;}
// phase -2: margin rule; -1: latched S1 finish; c>=0: latched S2 finish at coordinate c
int go(S&s,int phase=-2){vector<int> key{phase};for(int i=0;i<n;i++){for(int a:s.c[i])key.push_back(a);key.push_back(s.w[i]);}
  auto it=memo.find(key);if(it!=memo.end())return it->second; nodes++;
  vector<int> al;for(int j=0;j<(int)C.size();j++)if(err(s,C[j])<=e)al.push_back(j);
  if(al.empty())return memo[key]=-1000000;
  if(al.size()==1)return memo[key]=0;
  vector<pair<int,int>> m;int B=0;for(int i=0;i<n;i++){int t=0,a=s.c[i][s.w[i]],o=0;for(int b=0;b<q;b++){t+=s.c[i][b];if(b!=s.w[i])o=max(o,s.c[i][b]);}B+=t-a;m.push_back({a-o,i});}
  sort(m.begin(),m.end());int r=e-B; bool near=false;for(auto&x:C)if(dist(x,s.w)<=1)near=true; int qy=m[0].second;
  if(phase>=0)qy=phase;
  else if(phase==-1){for(int i=0;i<n;i++)if(C[al[0]][i]!=C[al[1]][i]){qy=i;break;}}
  else if(near&&m[0].first+m[1].first+m[2].first>r){if(latched)phase=-1;for(int i=0;i<n;i++)if(C[al[0]][i]!=C[al[1]][i]){qy=i;break;}}
  else if(m[1].first+m[2].first>r){if(latched)phase=qy;set<int> z;for(int j:al)if(dist(C[j],s.w)!=2||C[j][qy]==s.w[qy]||!z.insert(C[j][qy]).second)bad=true;}
  else if(m[0].first==k&&m[n-1].first==k){sw++;if(near||B>e%2)bad=true;
    if(e%2&&B==0){for(int a:al)for(int b:al)if(a<b&&dist(C[a],C[b])<=(e-err(s,C[a]))+(e-err(s,C[b])))bad=true;return memo[key]=n;}
    for(int a:al)if(err(s,C[a])!=e)bad=true;
    return memo[key]=zeroTail(s,al);}
  int best=-1000000;auto keep=s.w[qy];
  for(int a=0;a<q;a++){s.c[qy][a]++;if(s.c[qy][a]>s.c[qy][s.w[qy]])s.w[qy]=a;int v=go(s,phase);s.c[qy][a]--;s.w[qy]=keep;if(v>-900000)best=max(best,v+1);}
  return memo[key]=best;}
int main(int argc,char**argv){string mode=argc>1?argv[1]:"";const int dmin=mode=="distance2"?2:3;shortTail=mode=="shorttail";latched=mode!="reevaluate";
 mt19937 g(20261224);int tests=0;long long tsw=0;for(auto cfg:vector<array<int,3>>{{6,2,2},{8,2,2},{6,3,2},{7,3,2},{6,2,4},{7,2,4},{8,2,4},{6,3,4},{6,2,5},{7,2,5},{6,2,6}})for(int t=0;t<6;t++){
  n=cfg[0];q=cfg[1];e=cfg[2];k=e/2;C.clear();int N=pow(q,n)+.5;vector<int>o(N);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),g);int cap=t<2?1000:3+g()%6;
  for(int v:o){W x(n);int u=v;for(int i=0;i<n;i++)x[i]=u%q,u/=q;bool ok=true;for(auto&y:C)if(dist(x,y)<dmin){ok=false;break;}if(ok)C.push_back(x);if((int)C.size()>=cap)break;}
  int L=0,tw=0;for(int v=0;v<N;v++){W x(n);int u=v;for(int i=0;i<n;i++)x[i]=u%q,u/=q;int a=0,b=0;vector<int>sup;for(auto&y:C){int d=dist(x,y);a+=d<=1;b+=d==2;if(d==2){int m=0;for(int i=0;i<n;i++)if(x[i]!=y[i])m|=1<<i;sup.push_back(m);}}if(a)L=max(L,b);else if(sup.size()>1){int U;tw=max(tw,tau(sup,U));}}
  memo.clear();nodes=sw=0;tauMax=0;bad=false;S s{vector<vector<int>>(n,vector<int>(q,0)),W(n,0)};int v=go(s);
  int main_=e%2?max(n*(k+1),n*k+8):n*k+max(tw,5),near=0;for(int K=1;K<=e/3+1;K++)near=max(near,(n-3-2*L)*K+2*e+2+L*(e-2*K+3)+2*L*K);
  int bound=max(main_,near);tsw+=sw;printf("n%d q%d e%d |C|%zu Lam%d tau%d worst %d main %d bound %d switches %lld %s\n",n,q,e,C.size(),L,tw,v,main_,bound,sw,(bad||v>bound)?"FAIL":"ok");fflush(stdout);if(bad||v>bound)return 1;tests++;}
 printf("PASS %d switches %lld\n",tests,tsw);}
