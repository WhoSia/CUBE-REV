// Structural check and end-to-end adversarial runs on the 24-frame paired cube code.
#include <bits/stdc++.h>
using namespace std; using W=array<int,24>;
const char*EN[12]={"UF","UR","UB","UL","DF","DR","DB","DL","FR","FL","BR","BL"};
const char*CN[8]={"UFR","URB","ULF","UBL","DRF","DBR","DFL","DLB"};
const string COL="URFDLB"; int el[12][2],cl[8][3];
struct Half{array<int,24> s;int sign,mask;};
int cost(const W&w,int mask){return __builtin_popcount(mask);}
// words of one sector within radius rad of report y; branch-and-bound over rows
void rec(bool edge,const int*y,int rad,int row,int used,int par,int ori,int mask,array<int,24>&cur,vector<Half>&out){
 int R=edge?12:8,K=edge?2:3; if(row==R){if(ori==0)out.push_back({cur,par,mask});return;}
 for(int l=0;l<R;l++)if(!(used>>l&1)){int inv=__builtin_popcount(used>>(l+1))&1;for(int o=0;o<K;o++){int m=mask;for(int j=0;j<K;j++){int c=edge?el[l][(j+o)%K]:cl[l][(j+o)%K];cur[row*K+j]=c;if(c!=y[row*K+j])m|=1<<(row*K+j);}
  if(__builtin_popcount(m)<=rad)rec(edge,y,rad,row+1,used|1<<l,par^inv,(ori+o)%K,m,cur,out);}}}
vector<W> near(const W&w,int rad){int ye[24],yc[24];for(int i=0;i<24;i++)ye[i]=w[i]/6,yc[i]=w[i]%6;vector<Half>E,C;array<int,24>t;rec(1,ye,rad,0,0,0,0,0,t,E);rec(0,yc,rad,0,0,0,0,0,t,C);
 vector<W>r;for(auto&a:E)for(auto&b:C)if(a.sign==b.sign&&__builtin_popcount(a.mask|b.mask)<=rad){W x;for(int i=0;i<24;i++)x[i]=a.s[i]*6+b.s[i];r.push_back(x);}return r;}
int H(const W&a,const W&b){int d=0;for(int i=0;i<24;i++)d+=a[i]!=b[i];return d;}
mt19937 g(1223);
W legal(){int p[12],c[8];iota(p,p+12,0);iota(c,c+8,0);shuffle(p,p+12,g);shuffle(c,c+8,g);auto inv=[](int*a,int n){int s=0;for(int i=0;i<n;i++)for(int j=0;j<i;j++)s^=a[j]>a[i];return s;};if(inv(p,12)!=inv(c,8))swap(c[0],c[1]);
 W w;int s=0,u;int e[24],k[24];for(int i=0;i<12;i++){u=i<11?g()%2:s%2;s+=u;for(int j=0;j<2;j++)e[2*i+j]=el[p[i]][(j+u)%2];}s=0;for(int i=0;i<8;i++){u=i<7?g()%3:(3-s%3)%3;s+=u;for(int j=0;j<3;j++)k[3*i+j]=cl[c[i]][(j+u)%3];}for(int i=0;i<24;i++)w[i]=e[i]*6+k[i];return w;}
map<W,vector<W>> cache; const vector<W>&N2(const W&w){auto it=cache.find(w);if(it!=cache.end())return it->second;if(cache.size()>20000)cache.clear();return cache[w]=near(w,2);}
long long s1=0,s2=0; int maxriv=0;
// strategy: target report z; the adversary answers z where some surviving candidate still permits it, else truth
int run(const W&x,int e,int mode){
 map<int,int> cnt[24];W w;bool init[24]={0};w.fill(0);int spent=0,T=0;W z=x;
 // planned lies: replace edge symbols so that z is an opposite-sign phantom / near-reference / noise
 if(mode==0){ // swap two edge labels sharing a color => opposite sign report, 2 changes
  vector<pair<int,int>>P;for(int i=0;i<24;i++)for(int j=i+1;j<24;j++)if(i/2!=j/2&&x[i^1]/6==x[j^1]/6)P.push_back({i,j});auto [i,j]=P[g()%P.size()];int a=z[i]/6,b=z[j]/6;z[i]=b*6+z[i]%6;z[j]=a*6+z[j]%6;}
 else if(mode==1){int i=g()%24;z[i]=(g()%6)*6+z[i]%6;}
 else if(mode==2){for(int t=0;t<3;t++){int i=g()%24;z[i]=g()%36;}}
 auto err=[&](const W&c){int r=0;for(int i=0;i<24;i++)for(auto&k:cnt[i])if(k.first!=c[i])r+=k.second;return r;};
 for(;;){int B=0;vector<pair<int,int>>m;bool full=true;for(int i=0;i<24;i++){int t=0,a=init[i]?cnt[i][w[i]]:0,o=0;if(!init[i])full=false;for(auto&k:cnt[i]){t+=k.second;if(k.first!=w[i])o=max(o,k.second);}B+=t-a;m.push_back({a-o,i});}
  sort(m.begin(),m.end());int r=e-B,qy=m[0].second;
  if(full){auto&v=N2(w);vector<W>al;bool nr=false;for(auto&c:v){if(H(c,w)<=1)nr=true;if(err(c)<=e)al.push_back(c);}
   if(nr&&m[0].first+m[1].first+m[2].first>r){s1++;int far=0;for(auto&c:v)far+=H(c,w)==2;maxriv=max(maxriv,far);if(al.size()==1){assert(al[0]==x);return T;}if(al.empty())abort();for(int i=0;i<24;i++)if(al[0][i]!=al[1][i]){qy=i;break;}}
   else if(m[1].first+m[2].first>r){s2++;for(auto&c:al)if(c[qy]==w[qy])abort();if(al.size()==1){assert(al[0]==x);return T;}if(al.empty())abort();}
  }
  int a=x[qy];int left=e-spent;if(left>0){bool lie=false;int alt=z[qy];if(mode<=1){lie=alt!=a;}else lie=alt!=a&&g()%2;
    if(mode==3){alt=g()%36;lie=g()%4==0;} if(mode==4){ // late chase at the minimum-margin coordinate
      if(init[qy]&&m[0].first>=e/2-1){alt=(a+6)%36;lie=true;}}
    if(mode==1&&init[qy]&&g()%5==0){alt=(a+6)%36;lie=true;}
    if(lie&&alt!=a){a=alt;spent++;}}
  cnt[qy][a]++;T++;if(!init[qy]||cnt[qy][a]>cnt[qy][w[qy]]){w[qy]=a;init[qy]=true;}
 }}
int main(){for(int i=0;i<12;i++)for(int j=0;j<2;j++)el[i][j]=COL.find(EN[i][j]);for(int i=0;i<8;i++)for(int j=0;j<3;j++)cl[i][j]=COL.find(CN[i][j]);
 W x=legal();auto v=near(x,3);map<int,int>hd;map<pair<int,int>,int>mult;for(auto&y:v){int d=H(x,y);hd[d]++;if(d==3)for(int i=0;i<24;i++)if(x[i]!=y[i])mult[{i,y[i]}]++;}int L=0;for(auto&k:mult)L=max(L,k.second);
 printf("ball3:");for(auto&k:hd)printf(" d%d=%d",k.first,k.second);printf("  max distance-3 neighbours per (address,symbol)=%d\n",L);if(L>2||hd[1]||hd[2])return 1;
 for(int e:{4,5,6,7,8,9,10,11,16,17}){int U=e%2?12*e+14:12*e+23,LB=12*(e+1)+5*((e+1)%2);printf("e=%d lower %d upper %d observed",e,LB,U);for(int mode=0;mode<5;mode++){int mx=0;for(int t=0;t<60;t++)mx=max(mx,run(legal(),e,mode));printf(" m%d:%d",mode,mx);if(mx>U){puts(" FAIL");return 1;}}puts("");fflush(stdout);}
 printf("PASS runs=3000 finishS1=%lld finishS2=%lld maxRivals=%d\n",s1,s2,maxriv);return maxriv>2;}
