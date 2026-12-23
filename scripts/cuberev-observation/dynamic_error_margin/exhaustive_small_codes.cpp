// Exhaustive adversary against the common-coordinate policy on small explicit codes.
#include <bits/stdc++.h>
using namespace std; using W=vector<int>;
int n,q,e; vector<W> C; long long nodes; bool bad; int LamSeen;
struct S{vector<vector<int>> c; vector<int> w;};
map<vector<int>,int> memo;
int dist(const W&a,const W&b){int d=0;for(int i=0;i<n;i++)d+=a[i]!=b[i];return d;}
int err(const S&s,const W&x){int r=0;for(int i=0;i<n;i++)for(int a=0;a<q;a++)if(a!=x[i])r+=s.c[i][a];return r;}
int go(S&s){ // worst remaining reads
  vector<int> key;for(int i=0;i<n;i++){for(int a:s.c[i])key.push_back(a);key.push_back(s.w[i]);}
  auto it=memo.find(key);if(it!=memo.end())return it->second; nodes++;
  vector<int> al;for(int k=0;k<(int)C.size();k++)if(err(s,C[k])<=e)al.push_back(k);
  if(al.empty())return memo[key]=-1000000; if(al.size()==1)return memo[key]=0;
  vector<pair<int,int>> m;int B=0;for(int i=0;i<n;i++){int t=0,a=s.c[i][s.w[i]],o=0;for(int b=0;b<q;b++){t+=s.c[i][b];if(b!=s.w[i])o=max(o,s.c[i][b]);}B+=t-a;m.push_back({a-o,i});}
  sort(m.begin(),m.end());int r=e-B; bool near=false;for(auto&x:C)if(dist(x,s.w)<=1)near=true;
  int qy=m[0].second; bool stop=false;
  if(near&&m[0].first+m[1].first+m[2].first>r){stop=true; // charged tournament
    int cnt=0;for(int k:al){int d=dist(C[k],s.w);if(d>2)bad=true;if(d==2)cnt++;}LamSeen=max(LamSeen,cnt);
    for(int i=0;i<n;i++)if(C[al[0]][i]!=C[al[1]][i]){qy=i;break;}}
  else if(m[1].first+m[2].first>r){stop=true;set<int> z;for(int k:al){if(dist(C[k],s.w)!=2||C[k][qy]==s.w[qy]||!z.insert(C[k][qy]).second)bad=true;}}
  int best=-1000000;auto keep=s.w[qy];
  for(int a=0;a<q;a++){s.c[qy][a]++;if(s.c[qy][a]>s.c[qy][s.w[qy]])s.w[qy]=a;int v=go(s);s.c[qy][a]--;s.w[qy]=keep;if(v>-900000)best=max(best,v+1);}
  return memo[key]=best;}
int main(int argc,char**){const int dmin=argc>1?2:3; // any argument: negative control with minimum distance 2
 mt19937 g(20261223);int tests=0,mx=-99;for(auto cfg:vector<array<int,3>>{{6,2,4},{6,2,5},{7,2,4},{6,3,3},{7,3,2},{6,3,4},{8,2,3}})for(int t=0;t<6;t++){
  n=cfg[0];q=cfg[1];e=cfg[2];C.clear();int N=pow(q,n)+.5;vector<int>o(N);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),g);int cap=t<3?1000:3+g()%6;
  for(int v:o){W x(n);int u=v;for(int i=0;i<n;i++)x[i]=u%q,u/=q;bool ok=true;for(auto&y:C)if(dist(x,y)<dmin){ok=false;break;}if(ok)C.push_back(x);if((int)C.size()>=cap)break;}
  int L=0;for(int v=0;v<N;v++){W x(n);int u=v;for(int i=0;i<n;i++)x[i]=u%q,u/=q;int a=0,b=0;for(auto&y:C){int d=dist(x,y);a+=d<=1;b+=d==2;}if(a)L=max(L,b);}
  memo.clear();nodes=0;bad=false;LamSeen=0;S s{vector<vector<int>>(n,vector<int>(q,0)),W(n,0)};int v=go(s);
  int k=e/2;int b2=e%2?n*(k+1)+2:n*(k+1)-1;int b1=0;for(int K=1;K<=e/3+1;K++)b1=max(b1,(n-3-2*L)*K+2*e+2+L*(e+3));
  int bound=max(b1,b2);printf("n%d q%d e%d |C|%zu Lam%d worst %d S2bound %d bound %d nodes %lld %s\n",n,q,e,C.size(),L,v,b2,bound,nodes,(bad||v>bound)?"FAIL":"ok");fflush(stdout);if(bad||v>bound)return 1;tests++;}
 printf("PASS %d\n",tests);}
