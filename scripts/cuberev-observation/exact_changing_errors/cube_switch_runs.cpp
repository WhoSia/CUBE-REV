// End-to-end runs of the switched policy on the 24-frame paired cube code (edges and corners), bound L(e). S1/S2 finishes are latched.
#define main margin_main
#include "../dynamic_error_margin/cube_adversary.cpp"
#undef main
int closing(const W&w,vector<int>&order){ // reads outside a largest address set spanning at most one support
  auto v=near(w,2);int adj[24]={0};for(auto&c:v){int a=-1,b=-1;for(int i=0;i<24;i++)if(c[i]!=w[i]){if(a<0)a=i;else b=i;}if(b<0)abort();adj[a]|=1<<b;adj[b]|=1<<a;}
  function<int(int)> mis=[&](int av)->int{int b=-1,bd=0;for(int i=0;i<24;i++)if(av>>i&1){int d=__builtin_popcount(adj[i]&av);if(d>bd)bd=d,b=i;}
    if(b<0)return av;int x=mis(av&~(1<<b)),y=mis(av&~(adj[b]|1<<b))|1<<b;return __builtin_popcount(y)>=__builtin_popcount(x)?y:x;};
  int all=(1<<24)-1,U=mis(all);for(int i=0;i<24;i++)for(int j=0;j<i;j++)if(adj[i]>>j&1){int V=mis(all&~(adj[i]|adj[j]|1<<i|1<<j))|1<<i|1<<j;if(__builtin_popcount(V)>__builtin_popcount(U))U=V;}
  order.clear();for(int i=0;i<24;i++)if(!(U>>i&1))order.push_back(i);return order.size();}
map<W,vector<int>> tails;long long sw=0,maxTau=0;
int play(W x,W z,int e,int mode){ // mode 0: truth fixed, prefer z; 1: truth left open among words near z; 2: random lies; 3: z until late, then chase one coordinate
  vector<W> live=mode==1?N2(z):vector<W>{x};vector<int> le(live.size(),0);
  map<int,int> cnt[24];W w,w0{};bool init[24]={0};w.fill(0);int T=0,k=e/2,phase=0,fin=-2;size_t pos=0;vector<int> order;
  auto err=[&](const W&c){int r=0;for(int i=0;i<24;i++)for(auto&q:cnt[i])if(q.first!=c[i])r+=q.second;return r;};
  auto finish=[&](const W&c){int ok=0;for(size_t i=0;i<live.size();i++)if(le[i]<=e){ok++;if(live[i]!=c)abort();}if(!ok)abort();return T;};
  for(;;){int qy;
   if(phase){ // closing tail or full scan
     vector<W> al;for(auto&c:N2(w0))if(err(c)<=e)al.push_back(c);
     if(al.empty())abort();if(al.size()==1)return finish(al[0]);if(pos==order.size())abort();qy=order[pos++];
   }else{int B=0;vector<pair<int,int>>m;bool full=true;for(int i=0;i<24;i++){int t=0,a=init[i]?cnt[i][w[i]]:0,o=0;if(!init[i])full=false;for(auto&q:cnt[i]){t+=q.second;if(q.first!=w[i])o=max(o,q.second);}B+=t-a;m.push_back({a-o,i});}
     sort(m.begin(),m.end());int r=e-B;qy=m[0].second;
     if(fin>-2){vector<W>al;for(auto&c:N2(w0))if(err(c)<=e)al.push_back(c);if(al.empty())abort();if(al.size()==1)return finish(al[0]);
       if(fin>=0)qy=fin;else for(int i=0;i<24;i++)if(al[0][i]!=al[1][i]){qy=i;break;}}
     else if(full){auto v=N2(w);vector<W>al;bool nr=false;for(auto&c:v){if(H(c,w)<=1)nr=true;if(err(c)<=e)al.push_back(c);}
       bool s1=nr&&m[0].first+m[1].first+m[2].first>r,s2=!nr&&m[1].first+m[2].first>r;
       if(s1||s2){if(al.empty())abort();if(al.size()==1)return finish(al[0]);w0=w;fin=s1?-1:qy;if(s1)for(int i=0;i<24;i++)if(al[0][i]!=al[1][i]){qy=i;break;}}
       else if(m[0].first==k&&m[23].first==k){sw++;if(nr||B>e%2)abort();phase=1;pos=0;w0=w;
         if(e%2&&!B){order.resize(24);iota(order.begin(),order.end(),0);}else{if(!tails.count(w))closing(w,tails[w]);order=tails[w];maxTau=max(maxTau,(long long)order.size());}continue;}}}
   int a=z[qy];bool okz=false;for(size_t i=0;i<live.size();i++)okz|=le[i]+(live[i][qy]!=a)<=e;
   if(mode==2){a=g()%3?x[qy]:(int)(g()%36);okz=le[0]+(a!=x[qy])<=e;}
   if(mode==3&&T>24*k-30&&g()%3){a=(z[qy]+6)%36;okz=le[0]+(a!=x[qy])<=e;}
   if(!okz){vector<size_t>c;for(size_t i=0;i<live.size();i++)if(le[i]<=e)c.push_back(i);a=live[c[g()%c.size()]][qy];}
   for(size_t i=0;i<live.size();i++)le[i]+=live[i][qy]!=a;
   cnt[qy][a]++;T++;if(!init[qy]||cnt[qy][a]>cnt[qy][w[qy]]){w[qy]=a;init[qy]=true;}
  }}
int main(){margin_main();s1=s2=0;long long runs=0;bool bad=false;
 for(int e:{2,4,5,6,7,8,9,10,11,14,15,20,21}){int L=12*(e+1)+5*((e+1)%2);printf("switch e=%d L %d observed",e,L);
  for(int mode=0;mode<4;mode++){int mx=0;for(int t=0;t<80;t++){W x=legal(),z=x;
    vector<pair<int,int>>P;for(int i=0;i<24;i++)for(int j=i+1;j<24;j++)if(i/2!=j/2&&x[i^1]/6==x[j^1]/6)P.push_back({i,j});auto [i,j]=P[g()%P.size()];
    if(t%4){int a=z[i]/6,b=z[j]/6;z[i]=b*6+z[i]%6;z[j]=a*6+z[j]%6;}else{for(int u=0;u<2;u++)z[g()%24]=g()%36;}
    mx=max(mx,play(x,z,e,mode));runs++;}printf(" m%d:%d",mode,mx);if(mx>L)bad=true;}puts(bad?" FAIL":"");fflush(stdout);}
 printf("%s runs=%lld switches=%lld max closing tail=%lld\n",bad?"FAIL":"PASS",runs,sw,maxTau);return bad||maxTau>17;}
