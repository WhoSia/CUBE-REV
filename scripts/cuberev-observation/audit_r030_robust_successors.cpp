#define main predecessor_main
#include "audit_r030_full_cube_frame_budget.cpp"
#undef main
#include <map>
#include <set>
#include <functional>
#include <cassert>
#include <cmath>
using Hist=vector<Obs>; using Dist=unordered_map<u64,u64>;
constexpr u64 LOW=(1ULL<<56)-1;
struct Word{string s;int p;u64 mask;};
struct Refined{array<array<SectorCounts,6>,24> m;SectorCounts total;vector<Word> words;};
u64 key(u64 m,int p,int r){return m|(u64(p)<<56)|(u64(r)<<57);}
int kp(u64 k){return (k>>56)&1;}int kr(u64 k){return k>>57;}
struct Option{int label,ori;u64 mask;};
Refined refine(const vector<string>& types,int mod,const Hist& obs,int budget,bool enumerate){
 int n=types.size(),N=1<<n;vector<vector<Option>> opts(n);
 for(int row=0;row<n;row++)for(int l=0;l<n;l++)for(int o=0;o<mod;o++){
  u64 m=0;for(auto h:obs)if(h.slot/mod==row&&types[l][(h.slot%mod+o)%mod]!=h.reply)m|=1ULL<<h.frame;
  if(popcount(m)<=budget)opts[row].push_back({l,o,m});
 }
 vector<Dist> f(N),b(N);f[0][0]=1;b[N-1][0]=1;
 for(int used=0;used<N-1;used++){int row=popcount((unsigned)used);for(auto op:opts[row])if(!(used>>op.label&1)){
  int v=used|(1<<op.label),p=popcount((unsigned)(used>>(op.label+1)))&1;
  for(auto [k,c]:f[used]){u64 m=(k&LOW)|op.mask;if(popcount(m)<=budget)f[v][key(m,kp(k)^p,(kr(k)+op.ori)%mod)]+=c;}
 }}
 for(int used=N-2;used>=0;used--){if(f[used].empty())continue;int row=popcount((unsigned)used);for(auto op:opts[row])if(!(used>>op.label&1)){
  int v=used|(1<<op.label),p=popcount((unsigned)(used>>(op.label+1)))&1;
  for(auto [k,c]:b[v]){u64 m=(k&LOW)|op.mask;if(popcount(m)<=budget)b[used][key(m,kp(k)^p,(kr(k)+op.ori)%mod)]+=c;}
 }}
 array<array<Dist,6>,24> raw;Dist total;
 for(auto [k,c]:f[N-1])if(kr(k)==0)total[k]=c;
 for(int used=0;used<N-1;used++){int row=popcount((unsigned)used);if(f[used].empty())continue;for(auto op:opts[row])if(!(used>>op.label&1)){
  int v=used|(1<<op.label),p=popcount((unsigned)(used>>(op.label+1)))&1;
  for(auto [a,x]:f[used])for(auto [z,y]:b[v]){u64 m=(a&LOW)|(z&LOW)|op.mask;if(popcount(m)>budget||(kr(a)+op.ori+kr(z))%mod)continue;
   u64 k=key(m,kp(a)^p^kp(z),0);for(int s=0;s<mod;s++)raw[row*mod+s][COLORS.find(types[op.label][(s+op.ori)%mod])][k]+=x*y;
  }
 }}
 auto convert=[](const Dist& d){map<u64,array<u64,2>> a;for(auto[k,v]:d)a[k&LOW][kp(k)]+=v;SectorCounts out;for(auto [m,c]:a){out.masks.push_back(m);out.counts.push_back(c);}return out;};
 Refined out;out.total=convert(total);
 for(int i=0;i<24;i++){Dist s;for(int j=0;j<6;j++){out.m[i][j]=convert(raw[i][j]);for(auto[k,c]:raw[i][j])s[k]+=c;}assert(s==total);}
 if(enumerate){string w;function<void(int,int,int,u64)> dfs=[&](int used,int p,int r,u64 m){if(used==N-1){if(r==0)out.words.push_back({w,p,m});return;}int row=popcount((unsigned)used);for(auto op:opts[row])if(!(used>>op.label&1)&&popcount(m|op.mask)<=budget){int v=used|(1<<op.label);if(b[v].empty())continue;for(int s=0;s<mod;s++)w+=types[op.label][(s+op.ori)%mod];dfs(v,p^(popcount((unsigned)(used>>(op.label+1)))&1),(r+op.ori)%mod,m|op.mask);w.resize(w.size()-mod);}};dfs(0,0,0,0);Dist actual;for(auto&v:out.words)actual[key(v.mask,v.p,0)]++;assert(actual==total);}
 return out;
}
int cost(u64 a,u64 b,bool frame){return frame?popcount(a|b):popcount(a)+popcount(b);}
u128 combine(const SectorCounts&a,const SectorCounts&b,int e,bool frame,int da=0,int db=0){u128 z=0;for(int i=0;i<(int)a.masks.size();i++)for(int j=0;j<(int)b.masks.size();j++)if(cost(a.masks[i],b.masks[j],frame)+(frame?(da||db):da+db)<=e)for(int p=0;p<2;p++)z+=(u128)a.counts[i][p]*b.counts[j][p];return z;}
struct Candidate{string e,c;int rem;};using Profile=array<u128,36>;
Profile profile(const Refined&a,const Refined&b,int i,int j,int e,bool frame){Profile res{};for(int v=0;v<6;v++)for(int w=0;w<6;w++){u128 z[3]{};for(int k=0;k<=2;k++)z[k]=combine(a.m[i][v],b.m[j][w],e-k,frame);for(int x=0;x<6;x++)for(int y=0;y<6;y++)res[x*6+y]+=z[frame?((x!=v)||(y!=w)):(x!=v)+(y!=w)];}return res;}
int delta(int pred,int r,bool frame){int x=pred/6!=r/6,y=pred%6!=r%6;return frame?(x||y):x+y;}
int pred(const Candidate&s,int q){return 6*COLORS.find(s.e[q/24])+COLORS.find(s.c[q%24]);}
vector<Candidate> joinWords(const Refined&a,const Refined&b,int e,bool frame){vector<Candidate> s;for(auto&x:a.words)for(auto&y:b.words)if(x.p==y.p&&cost(x.mask,y.mask,frame)<=e)s.push_back({x.s,y.s,e-cost(x.mask,y.mask,frame)});return s;}
struct Search{vector<Candidate> s;bool frame;vector<vector<int>> q;map<pair<string,int>,bool> memo;long long nodes=0;bool aborted=false;
 Search(vector<Candidate> v,bool f):s(move(v)),frame(f){set<vector<int>> seen;for(int i=0;i<576;i++){vector<int>a;for(auto&x:s)a.push_back(pred(x,i));if(seen.insert(a).second)q.push_back(a);}}
 string child(const string&b,const vector<int>&a,int r){string z=b;for(int i=0;i<(int)s.size();i++)if(b[i]){int d=delta(a[i],r,frame);z[i]=d>=b[i]?0:b[i]-d;}return z;}
 int count(const string&b){return count_if(b.begin(),b.end(),[](char x){return x>0;});}
 bool win(const string&b,int h){if(count(b)<=1)return true;if(h<=0)return false;if(++nodes>250000){aborted=true;return false;}auto k=make_pair(b,h);if(auto it=memo.find(k);it!=memo.end())return it->second;
  for(auto&a:q){set<string> children;bool bad=false;for(int r=0;r<36;r++){auto z=child(b,a,r);if(z==b){bad=true;break;}if(count(z)>1)children.insert(z);}if(bad)continue;vector<string> v(children.begin(),children.end());sort(v.begin(),v.end(),[&](auto&x,auto&y){return count(x)>count(y);});bool ok=true;for(auto&z:v)if(!win(z,h-1)){ok=false;break;}if(ok)return memo[k]=true;if(aborted)return false;}
  return memo[k]=false;
 }
 map<tuple<string,u64,int>,double> ememo;map<tuple<string,u64,int>,int> policy;vector<double> weight;
 double mass(u64 m){double w=0;for(int i=0;i<(int)s.size();i++)if(m>>i&1)w+=weight[i];return w;}
 double mean(const string&b,u64 truth,int h){if(count(b)<=1||!truth)return 0;auto k=make_tuple(b,truth,h);if(auto it=ememo.find(k);it!=ememo.end())return it->second;double best=1e100;
 for(int qi=0;qi<(int)q.size();qi++){auto&a=q[qi];bool ok=true;double v=mass(truth);for(int r=0;r<36;r++){auto z=child(b,a,r);if(!win(z,h-1)){ok=false;break;}u64 t=0;for(int i=0;i<(int)s.size();i++)if((truth>>i&1)&&a[i]==r)t|=1ULL<<i;if(t)v+=mean(z,t,h-1);}if(ok&&v<best){best=v;policy[k]=qi;}if(aborted)break;}return ememo[k]=best;}
 double evaluate(const string&b,u64 truth,int h){if(count(b)<=1||!truth)return 0;auto&a=q.at(policy.at(make_tuple(b,truth,h)));double v=mass(truth);for(int r=0;r<36;r++){u64 t=0;for(int i=0;i<(int)s.size();i++)if((truth>>i&1)&&a[i]==r)t|=1ULL<<i;if(t)v+=evaluate(child(b,a,r),t,h-1);}return v;}
};
int main(){string es,cs;for(auto&x:E)es+=x;for(auto&x:C)cs+=x;string alt=es;alt[1]=es[3];alt[3]=es[5];alt[5]=es[1];assert(legal(alt,E,2,0));
 vector<pair<string,pair<Hist,Hist>>> histories;auto add=[&](string name,int n,string a,string b){Hist x,y;for(int i=0;i<n;i++){x.push_back({i,i,a[i]});y.push_back({i,i,b[i]});}histories.push_back({name,{x,y}});};
 add("early4",4,es,cs);add("late20",20,es,cs);string mixed=es;mixed[3]=alt[3];mixed[5]=alt[5];add("mixed24",24,mixed,cs);string phantom=es;swap(phantom[1],phantom[3]);assert(legal(phantom,E,2,1));add("phantom24",24,phantom,cs);
 mt19937 rng(20261215);for(int z=0;z<12;z++){vector<int> ep(12),cp(8);iota(ep.begin(),ep.end(),0);iota(cp.begin(),cp.end(),0);shuffle(ep.begin(),ep.end(),rng);shuffle(cp.begin(),cp.end(),rng);if(parity(ep)!=parity(cp))swap(cp[0],cp[1]);string a,b;int residue=0;for(int i=0;i<12;i++){int o=i<11?rng()%2:residue;residue^=o;for(int j=0;j<2;j++)a+=E[ep[i]][(j+o)%2];}residue=0;for(int i=0;i<8;i++){int o=i<7?rng()%3:(3-residue)%3;residue=(residue+o)%3;for(int j=0;j<3;j++)b+=C[cp[i]][(j+o)%3];}assert(legal(a,E,2,parity(ep))&&legal(b,C,3,parity(ep)));int f=rng()%24,g=(f+1+rng()%23)%24;auto corrupt=[&](char&c){c=COLORS[(COLORS.find(c)+1+rng()%5)%6];};corrupt(a[f]);if(z%3==0)corrupt(a[g]);else if(z%3==1)corrupt(b[g]);else{corrupt(b[f]);corrupt(a[g]);corrupt(b[g]);}add("seed"+to_string(z),24,a,b);}
 // Repeated-address / conflicting-observation negative control.
 {auto h=histories[2].second;h.first.push_back({24,3,es[3]});h.second.push_back({24,3,cs[3]});histories.push_back({"repeat25",h});}
 cout<<"R030_ROBUST_SUCCESSOR_COURT\n";int profiles=0,branches=0,direct=0,baseline=0;for(auto&[name,h]:histories){bool dense=name!="early4";auto a=refine(E,2,h.first,2,dense),b=refine(C,3,h.second,2,dense);auto ae=sectorDP(E,2,h.first,h.first.size(),2),bc=sectorDP(C,3,h.second,h.second.size(),2);for(bool frame:{false,true}){u128 tot=combine(a.total,b.total,2,frame);assert(tot==combine(ae,bc,2,frame));auto s=joinWords(a,b,2,frame);if(dense)assert(tot==s.size());if(name=="phantom24"){assert(s.size()==36);set<pair<int,int>> supports;for(auto&v:s){assert(v.rem==0&&v.c==cs);vector<int>d;for(int i=0;i<24;i++)if(v.e[i]!=phantom[i])d.push_back(i);assert(d.size()==2);assert(phantom[d[0]^1]==phantom[d[1]^1]);assert(v.e[d[0]]==phantom[d[1]]&&v.e[d[1]]==phantom[d[0]]);assert(supports.insert({d[0],d[1]}).second);}for(int i=0;i<24;i++)for(int j=i+1;j<24;j++)assert(supports.count({i,j})==(phantom[i^1]==phantom[j^1]));}
 int minq=0;u128 best=~u128(0);for(int q=0;q<576;q++){auto p=profile(a,b,q/24,q%24,2,frame);profiles++;branches+=36;auto mx=*max_element(p.begin(),p.end());if(mx<best){best=mx;minq=q;}if(dense){Profile z{};for(auto&v:s)for(int r=0;r<36;r++)if(delta(pred(v,q),r,frame)<=v.rem)z[r]++;assert(z==p);direct++;}}
 int i=7,j=11;auto p=profile(a,b,i,j,2,frame);vector<SectorCounts> ax,bx;for(char c:COLORS){auto he=h.first,hc=h.second;he.push_back({(int)he.size(),i,c});hc.push_back({(int)hc.size(),j,c});ax.push_back(sectorDP(E,2,he,he.size(),2));bx.push_back(sectorDP(C,3,hc,hc.size(),2));}for(int x=0;x<6;x++)for(int y=0;y<6;y++){assert(p[x*6+y]==combine(ax[x],bx[y],2,frame));baseline++;}
 cout<<name<<" "<<(frame?"frame":"sticker")<<" belief="<<dec128(tot)<<" best_query="<<minq<<" worst_child="<<dec128(best)<<"\n"<<flush;
 if(name=="phantom24")cout<<"  exact_tail=17 (K4 proof; see separate scheduler audit)\n";
 if(dense&&s.size()>=2&&s.size()<=12){Search search(s,frame);string root;for(auto&v:s)root+=char(v.rem+1);int d=0;while(d<=8&&!search.win(root,d)&&!search.aborted)d++;if(d<=8&&!search.aborted){cout<<"  exact_tail="<<d<<" qclasses="<<search.q.size()<<" nodes="<<search.nodes;for(int prior=0;prior<2;prior++){search.weight.assign(s.size(),1.0);if(prior)search.weight[0]=9.0;search.ememo.clear();search.policy.clear();u64 all=(1ULL<<s.size())-1;double z=search.mean(root,all,d)/search.mass(all);if(!search.aborted){cout<<" mean_"<<(prior?"biased":"uniform")<<"="<<z;cout<<" root_class="<<search.policy.at(make_tuple(root,all,d));search.weight.assign(s.size(),1.0);if(!prior)search.weight[0]=9;cout<<" rival_mean="<<search.evaluate(root,all,d)/search.mass(all);}}cout<<"\n";}else cout<<"  tail_HOLD nodes="<<search.nodes<<"\n";}
 }}cout<<"profiles="<<profiles<<" branches="<<branches<<" direct_profiles="<<direct<<" baseline_branches="<<baseline<<" PASS\n";
}
