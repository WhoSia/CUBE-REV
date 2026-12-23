#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std;
using A=array<int,24>;
const vector<string> E={"UR","UF","UL","UB","DR","DF","DL","DB","FR","FL","BL","BR"};
const vector<string> C={"URF","UFL","ULB","UBR","DFR","DLF","DBL","DRB"};
const string colors="URFDLB";
struct Cand{A a;int sign,err;};
int parity(const vector<int>&p){int s=0;for(int i=0;i<(int)p.size();i++)for(int j=i+1;j<(int)p.size();j++)s^=p[i]>p[j];return s;}
int check(const A&a,const vector<string>&labels,int w){int n=24/w,os=0;vector<int> p;int seen=0;for(int i=0;i<n;i++){int id=-1,ori=-1;for(int j=0;j<n;j++)for(int r=0;r<w;r++){bool ok=true;for(int k=0;k<w;k++)if(a[w*i+k]!=(int)colors.find(labels[j][(k+r)%w])){ok=false;break;}if(ok){id=j;ori=r;}}if(id<0||(seen>>id&1))return -1;seen|=1<<id;p.push_back(id);os+=ori;}return os%w?-1:parity(p);}
vector<Cand> channel(A a,const vector<string>&lab,int w){vector<Cand> out;auto add=[&](int err){array<int,6> count{};for(int i=0;i<22;i++)count[a[i]]++;vector<int> miss;for(int k=0;k<6;k++){if(count[k]>4)return;for(int t=count[k];t<4;t++)miss.push_back(k);}assert(miss.size()==2);a[22]=miss[0];a[23]=miss[1];int s=check(a,lab,w);if(s>=0)out.push_back({a,s,err});if(miss[0]!=miss[1]){swap(a[22],a[23]);s=check(a,lab,w);if(s>=0)out.push_back({a,s,err});}};add(-1);for(int i=0;i<22;i++){int old=a[i];for(int c=0;c<6;c++)if(c!=old){a[i]=c;add(i);}a[i]=old;}return out;}
struct State{A e,c;};
struct Pair{const Cand *e,*c;};
vector<Pair> joint(const vector<Cand>&e,const vector<Cand>&c,bool frame){vector<Pair> out;for(auto&x:e)for(auto&y:c)if(x.sign==y.sign&&(x.err<0||y.err<0||(frame&&x.err==y.err)))out.push_back({&x,&y});return out;}
struct Result{int depth,sz;};
Result recover(const State&real,const State&obs,bool frame){auto e=channel(obs.e,E,2),c=channel(obs.c,C,3);auto j=joint(e,c,frame);assert(!j.empty());int hits=0;for(auto p:j)hits+=(p.e->a==real.e&&p.c->a==real.c);assert(hits==1);int sz=j.size();if(sz==1)return {22,sz};for(auto p:j)assert(p.e->err>=0||p.c->err>=0); // all candidates spent error
 int be=22,bc=22,bmax=100000,bsq=100000000;for(int x=22;x<24;x++)for(int y=22;y<24;y++){array<int,36> cnt{};for(auto p:j)cnt[p.e->a[x]*6+p.c->a[y]]++;int mx=*max_element(cnt.begin(),cnt.end()),sq=0;for(int z:cnt)sq+=z*z;if(make_pair(mx,sq)<make_pair(bmax,bsq)){be=x;bc=y;bmax=mx;bsq=sq;}}
 vector<Pair> remain;for(auto p:j)if(p.e->a[be]==real.e[be]&&p.c->a[bc]==real.c[bc])remain.push_back(p);assert(!remain.empty());if(remain.size()==1)return {23,sz};int hits24=0;for(auto p:remain)if(p.e->a[45-be]==real.e[45-be]&&p.c->a[45-bc]==real.c[45-bc]){assert(p.e->a==real.e&&p.c->a==real.c);hits24++;}assert(hits24==1);return {24,sz};}
State sample(mt19937_64&r){vector<int> e(12),c(8);for(int i=0;i<12;i++)e[i]=i;for(int i=0;i<8;i++)c[i]=i;shuffle(e.begin(),e.end(),r);shuffle(c.begin(),c.end(),r);if(parity(e)!=parity(c))swap(c[0],c[1]);State s;auto put=[&](A&a,const vector<int>&p,const vector<string>&l,int w){int sum=0;for(int i=0;i<(int)p.size();i++){int o=(i==(int)p.size()-1)?(w-sum%w)%w:r()%w;sum+=o;for(int k=0;k<w;k++)a[i*w+k]=colors.find(l[p[i]][(k+o)%w]);}};put(s.e,e,E,2);put(s.c,c,C,3);assert(check(s.e,E,2)==check(s.c,C,3));return s;}
int main(int argc,char**argv){int n=argc>1?stoi(argv[1]):16;mt19937_64 rng(20261209);array<long long,3> hist[2]{};int maxsz[2]={};long long query[2]={};auto start=chrono::steady_clock::now();for(int k=0;k<n;k++){State s=sample(rng);for(int f=0;f<2;f++){auto record=[&](const State&o){auto z=recover(s,o,f);hist[f][z.depth-22]++;maxsz[f]=max(maxsz[f],z.sz);query[f]+=z.depth;};record(s);for(int i=0;i<22;i++)for(int a=0;a<6;a++)for(int b=0;b<6;b++){bool x=a!=s.e[i],y=b!=s.c[i];if(!x&&!y)continue;if(!f&&x&&y)continue;State o=s;o.e[i]=a;o.c[i]=b;record(o);}}}for(int f=0;f<2;f++){long long total=hist[f][0]+hist[f][1]+hist[f][2];cout<<(f?"frame":"sticker")<<" states="<<n<<" cases="<<total<<" depth22="<<hist[f][0]<<" depth23="<<hist[f][1]<<" depth24="<<hist[f][2]<<" max_candidates="<<maxsz[f]<<" mean="<<(double)query[f]/total<<"\n";}cout<<"seconds="<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";return 0;}
