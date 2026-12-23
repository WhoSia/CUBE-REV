// Partial functions on words of n letters over {0..k-1}: exact D_E by dynamic programming against
// rate = max over answer words w of min over (class A, v outside A) of the packing LP of the note.
// Arithmetic of the LP is exact (rationals). Modes:
//   all            every partial boolean function on 3 letters up to symmetry
//   rand n k M E count seed classes
//   one n k E words values      one function in detail
//   states n k E words values   D(r) against the formula at every state with residuals <= E+1
//   mixed                       a word where mixing two answers beats both ends
//   last n k E words values     like states, for the old formula and the last-rival formula, with monotonicity
//   multiples n k words values r K   D(j r) for j <= K against both formulas
//   lastrand n k M E count seed classes   last on random functions, and both formulas at the start
#include <bits/stdc++.h>
using namespace std;typedef long long ll;
struct F{ll a,b;F(ll x=0,ll y=1){if(y<0)x=-x,y=-y;ll g=__gcd(x<0?-x:x,y);a=x/g;b=y/g;}};
static ll ck(__int128 x){assert(x<(__int128)1<<62&&x>-((__int128)1<<62));return(ll)x;}
F operator*(F x,F y){ll g=__gcd(llabs(x.a),y.b),h=__gcd(llabs(y.a),x.b);return F(ck((__int128)(x.a/g)*(y.a/h)),ck((__int128)(x.b/h)*(y.b/g)));}
F operator/(F x,F y){return x*F(y.b,y.a);}
F operator-(F x,F y){return F(ck((__int128)x.a*y.b-(__int128)y.a*x.b),ck((__int128)x.b*y.b));}
bool operator<(F x,F y){return(__int128)x.a*y.b<(__int128)y.a*x.b;}
const F INF(1000000);
int n,K;bool last=false; // last: the rival v outlives the other hypotheses outside A, so x_v may be negative
typedef vector<vector<int>> Words;
// max r.x subject to G x <= 1, x >= 0, Bland's rule
F lp(const vector<vector<F>>&G,int N,const vector<int>&r){int m=G.size();vector<vector<F>>T(m+1,vector<F>(N+m+1));vector<int>B(m);
 for(int i=0;i<m;i++){for(int j=0;j<N;j++)T[i][j]=G[i][j];T[i][N+i]=F(1);T[i][N+m]=F(1);B[i]=N+i;}for(int j=0;j<N;j++)T[m][j]=F(-r[j]);
 for(;;){int e=-1;for(int j=0;j<N+m;j++)if(T[m][j].a<0){e=j;break;}if(e<0)return T[m][N+m];int l=-1;F br;
  for(int i=0;i<m;i++)if(T[i][e].a>0){F r=T[i][N+m]/T[i][e];if(l<0||r<br||(!(br<r)&&B[i]<B[l]))l=i,br=r;}if(l<0)return INF;
  F p=T[l][e];for(auto&z:T[l])if(z.a)z=z/p;for(int i=0;i<=m;i++)if(i!=l&&T[i][e].a){F c=T[i][e];for(int j=0;j<=N+m;j++)if(T[l][j].a)T[i][j]=T[i][j]-c*T[l][j];}B[l]=e;}}
// miss[q][y]: share of the answers to q that are wrong for y. Dead hypotheses (r = 0) are ignored.
F value(const Words&X,const vector<int>&f,const vector<vector<F>>&miss,const vector<int>&r,F cut){int M=X.size();F best=INF;set<int>C;for(int y=0;y<M;y++)if(r[y])C.insert(f[y]);
 for(int A:C)for(int v=0;v<M;v++)if(r[v]&&f[v]!=A){vector<vector<F>>G(miss);G.resize(2*n,vector<F>(M));vector<int>c(r);
  for(int q=0;q<n;q++)for(int y=0;y<M;y++)G[n+q][y]=F(f[y]==A&&X[y][q]!=X[v][q]);
  if(last){for(auto&g:G)g.push_back(F(0)-g[v]);c.push_back(-r[v]);}
  F z=lp(G,c.size(),c);if(z<best)best=z;if(!(cut<best))return best;}return best;}
vector<vector<F>> pure(const Words&X,const vector<int>&w){vector<vector<F>>G(n,vector<F>(X.size()));for(int q=0;q<n;q++)for(size_t y=0;y<X.size();y++)G[q][y]=F(X[y][q]!=w[q]);return G;}
F rate(const Words&X,const vector<int>&f,const vector<int>&r,vector<int>&arg){F b(0);long W=1;for(int i=0;i<n;i++)W*=K;for(long u=0;u<W;u++){vector<int>w(n);long t=u;for(auto&z:w)z=t%K,t/=K;F z=value(X,f,pure(X,w),r,b);if(b<z&&z<INF)b=z,arg=w;}return b;}
F fc1(const Words&X,const vector<int>&f){F b(0);int M=X.size();for(int x=0;x<M;x++){vector<vector<F>>G(n);vector<int>Y;for(int y=0;y<M;y++)if(f[y]!=f[x])Y.push_back(y);for(int q=0;q<n;q++){G[q].assign(Y.size(),F(0));for(size_t j=0;j<Y.size();j++)G[q][j]=F(X[Y[j]][q]!=X[x][q]);}F r=lp(G,Y.size(),vector<int>(Y.size(),1));if(b<r)b=r;}return b-F(-1);}
vector<uint8_t> table(const Words&X,const vector<int>&f,int E){int M=X.size(),B=E+2;long S=1;vector<long>pw(M);for(int i=0;i<M;i++)pw[i]=S,S*=B;vector<uint8_t>D(S);vector<int>d(M);vector<long>to(K);
 for(long s=0;s<S;s++){long t=s;int c=-1;bool two=0;for(int i=0;i<M;i++){d[i]=t%B;t/=B;if(d[i]){if(c<0)c=f[i];else two|=c!=f[i];}}if(!two)continue;int b=255;
  for(int q=0;q<n;q++){long all=0;for(int i=0;i<M;i++)if(d[i])all+=pw[i];fill(to.begin(),to.end(),s-all);for(int i=0;i<M;i++)if(d[i])to[X[i][q]]+=pw[i];int mx=0;bool bad=0;for(long u:to){if(u==s)bad=1;else mx=max(mx,(int)D[u]);}if(!bad)b=min(b,mx+1);}assert(b<255);D[s]=b;}return D;}
vector<int> exact(const Words&X,const vector<int>&f,int E){auto D=table(X,f,E);long k=0,p=1;for(size_t i=0;i<X.size();i++)k+=p,p*=E+2;vector<int>o;for(int e=0;e<=E;e++)o.push_back(D[(e+1)*k]);return o;}
// D(r) against both formulas at every state with residuals <= E+1
struct Cmp{F lo[2]={F(1000),F(1000)},hi[2]={F(-1000),F(-1000)};long states=0,differ=0,drop[2]={0,0};};
void compare(const Words&X,const vector<int>&f,int E,Cmp&c){auto D=table(X,f,E);int M=X.size();vector<int>w,r(M);vector<F>val[2];for(auto&z:val)z.assign(D.size(),F(0));
 for(size_t s=0;s<D.size();s++)if(D[s]){size_t t=s;for(auto&z:r)z=t%(E+2),t/=E+2;c.states++;for(int m=0;m<2;m++){last=m;F v=rate(X,f,r,w),g=F(D[s])-v;val[m][s]=v;if(g<c.lo[m])c.lo[m]=g;if(c.hi[m]<g)c.hi[m]=g;}
  assert(!(val[1][s]<val[0][s]));c.differ+=val[0][s]<val[1][s];size_t p=1;for(int i=0;i<M;i++,p*=E+2)if(r[i]&&D[s-p])for(int m=0;m<2;m++)c.drop[m]+=val[m][s]<val[m][s-p];}last=false;}
void show(const Cmp&c){printf("states %ld, formulas differ at %ld\n",c.states,c.differ);for(int m=0;m<2;m++)printf("  %s: D - value in [%lld/%lld, %lld/%lld], pairs where one more residual lowers the value: %ld\n",m?"last rival":"old       ",c.lo[m].a,c.lo[m].b,c.hi[m].a,c.hi[m].b,c.drop[m]);}
map<string,int>H;double lo=1e9,hi=-1e9;int bad=0,above=0,total=0;
void check(const Words&X,const vector<int>&f,int E,bool show){vector<int>w,D=exact(X,f,E);F r=rate(X,f,vector<int>(X.size(),1),w),c=fc1(X,f);total++;above+=c<r;assert(!(r<c));
 int h=E-1-(E-1)%r.b;assert(h>0);F s(D[E]-D[E-h],h);bool eq=s.a*r.b==r.a*s.b;double R=(double)r.a/r.b;for(int e=0;e<=E;e++){double g=D[e]-R*(e+1);lo=min(lo,g);hi=max(hi,g);assert((ll)(D[e]+1)*r.b>=(ll)r.a*(e+1));}
 char key[40];sprintf(key,"%lld/%lld",r.a,r.b);H[key]++;if(!eq)bad++;
 if(show||!eq){printf("%s words",eq?"ok ":"DIFF");for(auto&x:X){printf(" ");for(int z:x)printf("%d",z);}printf(" values ");for(int z:f)printf("%d",z);printf(" word ");for(int z:w)printf("%d",z);printf(" rate %s FC+1 %lld/%lld D",key,c.a,c.b);for(int z:D)printf(" %d",z);puts("");}}
void report(){printf("functions %d, rate > FC+1 in %d, last slope differs from rate in %d, D_E - rate (E+1) in [%.3f, %.3f]\nrates:",total,above,bad,lo,hi);for(auto&[k,v]:H)printf(" %s x%d",k.c_str(),v);puts("");}
int main(int c,char**a){string m=a[1];
 if(m=="all"){n=3;K=2;set<vector<int>>seen;int per[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};int cap[9]={0,0,12,12,12,12,10,8,5};
  for(int t=0;t<6561;t++){vector<int>g(8);int u=t;for(auto&z:g)z=u%3,u/=3;if(!count(g.begin(),g.end(),0)||!count(g.begin(),g.end(),1))continue;vector<int>b=g;for(auto&p:per)for(int x=0;x<8;x++)for(int s=0;s<2;s++){vector<int>h(8);for(int y=0;y<8;y++){int z=0;for(int i=0;i<3;i++)z|=(y>>i&1)<<p[i];h[z^x]=g[y]==2?2:g[y]^s;}b=min(b,h);}
   if(!seen.insert(b).second)continue;Words X;vector<int>f;for(int y=0;y<8;y++)if(b[y]<2)X.push_back({y&1,y>>1&1,y>>2}),f.push_back(b[y]);check(X,f,cap[X.size()],false);}report();}
 else if(m=="rand"){n=atoi(a[2]);K=atoi(a[3]);int M=atoi(a[4]),E=atoi(a[5]),N=atoi(a[6]);mt19937 g(atoi(a[7]));int C=atoi(a[8]);while(N){set<vector<int>>s;while((int)s.size()<M){vector<int>x(n);for(auto&z:x)z=g()%K;s.insert(x);}Words X(s.begin(),s.end());vector<int>f(M);for(auto&z:f)z=g()%C;if(count(f.begin(),f.end(),f[0])==M)continue;N--;check(X,f,E,false);}report();}
 else if(m=="lastrand"){n=atoi(a[2]);K=atoi(a[3]);int M=atoi(a[4]),E=atoi(a[5]),N=atoi(a[6]);mt19937 g(atoi(a[7]));int C=atoi(a[8]),same=0;Cmp c;for(int i=0;i<N;){set<vector<int>>s;while((int)s.size()<M){vector<int>x(n);for(auto&z:x)z=g()%K;s.insert(x);}Words X(s.begin(),s.end());vector<int>f(M),w;for(auto&z:f)z=g()%C;if(count(f.begin(),f.end(),f[0])==M)continue;i++;vector<int>one(M,1);last=false;F p=rate(X,f,one,w);last=true;F q=rate(X,f,one,w);last=false;same+=!(p<q);if(E>=0)compare(X,f,E,c);}
  printf("functions %d, equal rates at the start in %d\n",N,same);if(E>=0)show(c);}
 else if(m=="mixed"){n=4;K=3;Words X={{0,2,1,0},{0,2,1,1},{1,0,0,2},{1,1,0,2},{0,0,0,1},{1,1,1,0}};vector<int>f={0,1,0,1,0,0},r(6,1);
  for(int d=2;d<=4;d++)for(int k=0;k<=d;k++){auto G=pure(X,{1,0,1,0});for(int y=0;y<6;y++)G[0][y]=X[y][0]==0?F(d-k,d):F(k,d);F z=value(X,f,G,r,F(-1));printf("share of answer 0 to the first question %d/%d: value %lld/%lld\n",k,d,z.a,z.b);}}
 else if(m=="multiples"){n=atoi(a[2]);K=atoi(a[3]);Words X;string s;stringstream q(a[4]),h(a[6]);while(getline(q,s,',')){vector<int>x;for(char z:s)x.push_back(z-'0');X.push_back(x);}vector<int>f,r,w,z;for(char y:string(a[5]))f.push_back(y-'0');while(getline(h,s,','))r.push_back(stoi(s));int k=atoi(a[7]),top=*max_element(r.begin(),r.end());auto D=table(X,f,k*top-1);
  F o=rate(X,f,r,w);last=true;F l=rate(X,f,r,z);last=false;printf("old %lld/%lld, last rival %lld/%lld with word ",o.a,o.b,l.a,l.b);for(int y:z)printf("%d",y);printf(", D(j r):");for(int j=1;j<=k;j++){size_t t=0,p=1;for(int y:r)t+=p*y*j,p*=k*top+1;printf(" %d",D[t]);}puts("");}
 else{n=atoi(a[2]);K=atoi(a[3]);int E=atoi(a[4]);Words X;string s;stringstream q(a[5]);while(getline(q,s,',')){vector<int>x;for(char z:s)x.push_back(z-'0');X.push_back(x);}vector<int>f;for(char z:string(a[6]))f.push_back(z-'0');if(m=="one")check(X,f,E,true);
  else if(m=="last"){Cmp c;compare(X,f,E,c);show(c);}
  else{auto D=table(X,f,E);int M=X.size();F lo(1000),hi(-1000);long cnt=0;vector<int>w;for(size_t s=0;s<D.size();s++)if(D[s]){vector<int>r(M);size_t t=s;for(auto&z:r)z=t%(E+2),t/=E+2;F g=F(D[s])-rate(X,f,r,w);if(g<lo)lo=g;if(hi<g)hi=g;cnt++;}
   printf("states %ld with residuals <= %d: D(r) - rate(r) in [%lld/%lld, %lld/%lld]\n",cnt,E+1,lo.a,lo.b,hi.a,hi.b);}}}
