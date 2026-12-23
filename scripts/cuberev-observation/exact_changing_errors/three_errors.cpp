// Three changing errors: exhaustive adversary against the two-scan policy (bound 2N) on small codes,
// plus the same policy on the 24-frame cube code against random and targeted adversaries (bound 48).
#define main margin_main
#include "../dynamic_error_margin/cube_adversary.cpp"
#undef main
using V=vector<int>; struct L{V x;int r;}; // live word, errors left
int hd(const V&a,const V&b){int d=0;for(size_t i=0;i<a.size();i++)d+=a[i]!=b[i];return d;}
// worst number of further reads when the listed coordinates are read and then a separating tournament is played
struct Game{int N;function<int(const vector<L>&,int)> reply; // -1: explore all replies
 vector<L> upd(const vector<L>&l,int i,int a){vector<L>o;for(auto&y:l){int r=y.r-(y.x[i]!=a);if(r>=0)o.push_back({y.x,r});}return o;}
 set<int> opts(const vector<L>&l,int i){if(reply){return {reply(l,i)};}set<int>s;for(auto&y:l)s.insert(y.x[i]);for(auto&y:l)if(y.r>0){s.insert(-1);break;}return s;} // -1: a symbol shown by no live word
 template<class F>int ask(const vector<L>&l,int i,F f){int b=0;for(int a:opts(l,i)){auto o=upd(l,i,a);if(o.empty())continue;b=max(b,1+f(o,a));}return b;}
 int duel(const vector<L>&l){if(l.size()<=1)return 0;int i=0;while(l[0].x[i]==l[1].x[i])i++;return ask(l,i,[&](auto&o,int){return duel(o);});}
 int scan(const vector<L>&l,V c){if(l.size()<=1)return 0;if(c.empty()){printf("scan left %zu\n",l.size());exit(1);}int i=c.back();c.pop_back();return ask(l,i,[&](auto&o,int){return scan(o,c);});}
 // w is a codeword: read c (all but p,q and one more) while answers agree with w; at the first deviation confirm it twice, then scan the rest except p,q
 int legal(const vector<L>&l,const V&w,V c,int p,int q,int third){if(l.size()<=1)return 0;if(c.empty())exit(2);int i=c.back();c.pop_back();
  return ask(l,i,[&](auto&o,int a){if(a==w[i])return legal(o,w,c,p,q,third);if(o.size()<=1)return 0;
   return ask(o,i,[&](auto&o2,int a2){if(a2!=a){if(o2.size()>1)exit(3);return 0;}if(o2.size()<=1)return 0;
    return ask(o2,i,[&](auto&o3,int a3){if(a3!=a){if(o3.size()>1)exit(3);return 0;}V r=c;r.push_back(third);return scan(o3,r);});});});}
 int second(const vector<L>&l,const V&w){ // after the first scan w
  if(l.size()<=1)return 0;const L*x=nullptr;for(auto&y:l)if(hd(y.x,w)<=1)x=&y;V all(N);iota(all.begin(),all.end(),0);
  if(!x)return scan(l,all);
  if(x->x==w){for(int a=0;a<N;a++)for(int b=a+1;b<N;b++){bool sup=false;for(auto&y:l)if(hd(y.x,w)==3&&y.x[a]!=w[a]&&y.x[b]!=w[b])sup=true;
     if(!sup){V r;int third=-1;for(int i=0;i<N;i++)if(i!=a&&i!=b){if(third<0)third=i;else r.push_back(i);}return legal(l,w,r,a,b,third);}}return 1000;}
  int j=0;while(x->x[j]==w[j])j++;
  return ask(l,j,[&](auto&o,int a){if(a!=w[j])return duel(o);return ask(o,j,[&](auto&p,int b){if(b!=w[j])return duel(p);
    int i=-1;for(int t=0;t<N&&i<0;t++)if(t!=j){bool ok=true;for(auto&y:p)if(hd(y.x,w)==2&&y.x[t]!=w[t])ok=false;if(ok)i=t;}if(i<0)return 1000;
    V r;for(int t=0;t<N;t++)if(t!=j&&t!=i)r.push_back(t);return scan(p,r);});});}
};
int main(){mt19937 g2(33);int tests=0,skipped=0;
 for(auto cfg:vector<array<int,2>>{{6,2},{7,2},{8,2},{9,2},{6,3},{7,3},{8,3},{6,4},{6,5}})for(int t=0;t<8;t++){int n=cfg[0],q=cfg[1],T=pow(q,n)+.5;vector<V>C;vector<int>o(T);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),g2);int cap=t<2?1<<20:3+g2()%8;
  auto word=[&](int u){V x(n);for(int&c:x)c=u%q,u/=q;return x;};
  for(int v:o){V x=word(v);bool ok=true;for(auto&y:C)if(hd(x,y)<3){ok=false;break;}if(ok)C.push_back(x);if((int)C.size()>=cap)break;}
  int Lam=0,worst=0;Game G{n,nullptr};vector<vector<L>> lives;vector<V> ws;
  for(int v=0;v<T;v++){V w=word(v);vector<L>l;int nr=0,two=0;for(auto&y:C){int d=hd(y,w);nr+=d<=1;two+=d==2;if(d<=3)l.push_back({y,3-d});}if(nr)Lam=max(Lam,two);lives.push_back(l);ws.push_back(w);}
  bool pairs=true;for(auto&x:C){bool free=false;for(int a=0;a<n&&!free;a++)for(int b=a+1;b<n&&!free;b++){bool sup=false;for(auto&y:C)if(hd(x,y)==3&&x[a]!=y[a]&&x[b]!=y[b])sup=true;free=!sup;}pairs&=free;}
  if(2*Lam+2>n||!pairs){skipped++;continue;}
  for(size_t i=0;i<ws.size();i++)worst=max(worst,G.second(lives[i],ws[i]));
  printf("n%d q%d |C|%zu Lam%d second-stage worst %d bound %d %s\n",n,q,C.size(),Lam,worst,n,worst<=n?"ok":"FAIL");if(worst>n)return 1;tests++;}
 printf("small codes PASS %d (outside the hypotheses: %d)\n",tests,skipped);
 // regression: a ternary code that refutes the disjoint-pairs count used in the first written proof
 {vector<V>C={{0,0,0,0,0,0,0,0},{0,0,0,0,1,1,1,0},{0,0,0,0,1,2,0,1},{0,0,0,0,1,0,2,2}};Game G{8,nullptr};vector<L>l;for(auto&y:C)l.push_back({y,3-hd(y,C[0])});
  int v=G.second(l,C[0]);printf("ternary regression code: second-stage worst %d bound 8 %s\n",v,v<=8?"ok":"FAIL");if(v>8)return 1;}
 int mx=0;long long kinds[4]={0};for(int i=0;i<12;i++)for(int j=0;j<2;j++)el[i][j]=COL.find(EN[i][j]);for(int i=0;i<8;i++)for(int j=0;j<3;j++)cl[i][j]=COL.find(CN[i][j]);
 for(int t=0;t<900;t++){W x=legal(),w=x;int d=t%4;vector<int>p(24);iota(p.begin(),p.end(),0);shuffle(p.begin(),p.end(),g2);
  if(d==2&&t%8<4){for(int i=0;i<24;i++)for(int k=0;k<i;k++)if(i/2!=k/2&&x[i^1]/6==x[k^1]/6&&g2()%20==0){w=x;swap(w[i],w[k]);w[i]=w[i]/6*6+x[i]%6;w[k]=w[k]/6*6+x[k]%6;}}
  else for(int i=0;i<d;i++)w[p[i]]=(x[p[i]]+1+g2()%35)%36;
  vector<L>l;for(auto&y:near(w,3))l.push_back({V(y.begin(),y.end()),3-H(y,w)});V wv(w.begin(),w.end());bool nr=false;for(auto&y:l)nr|=y.r>=2;kinds[nr?0:1]++;
  for(int m=0;m<12;m++){Game G{24,[&](const vector<L>&s,int i){ if(m<4){for(auto&y:s)if(y.x[i]==wv[i])return wv[i];} return s[g2()%s.size()].x[i];}};mx=max(mx,G.second(l,wv));}}
 printf("cube: 900 first scans (%lld with a codeword within distance 1), 12 adversaries each, worst total %d bound 48 %s\n",kinds[0],24+mx,mx<=24?"PASS":"FAIL");return mx>24;}
