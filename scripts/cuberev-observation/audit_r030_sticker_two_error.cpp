#define main predecessor_main
#include "audit_r030_full_cube_frame_budget.cpp"
#undef main
#include <map>
#include <set>
#include <functional>
#include <cassert>
using namespace std;
struct W{string s;int p,d;};
vector<W> ball(const vector<string>&types,int m){string base,w;for(auto&s:types)base+=s;vector<W> out;int n=types.size();function<void(int,int,int,int)> dfs=[&](int used,int p,int r,int d){int i=popcount((unsigned)used);if(i==n){if(r==0)out.push_back({w,p,d});return;}for(int l=0;l<n;l++)if(!(used>>l&1))for(int o=0;o<m;o++){int dd=d;for(int j=0;j<m;j++)dd+=types[l][(j+o)%m]!=base[i*m+j];if(dd>4)continue;for(int j=0;j<m;j++)w+=types[l][(j+o)%m];dfs(used|(1<<l),p^(popcount((unsigned)(used>>(l+1)))&1),(r+o)%m,dd);w.resize(w.size()-m);}};dfs(0,0,0,0);return out;}
struct Cand{int id,rem;};
// Remaining-budget weighted worst-child greedy. Each recursive branch strictly decreases potential.
struct Policy{const vector<string>&states; vector<vector<int>> q;int nodes=0;map<string,int> memo;Policy(const vector<string>&s,const vector<Cand>&b):states(s){set<vector<int>> seen;for(int i=0;i<24;i++)for(int j=24;j<48;j++){vector<int>a;for(auto x:b)a.push_back(6*COLORS.find(s[x.id][i])+COLORS.find(s[x.id][j]));if(seen.insert(a).second)q.push_back(move(a));}}
 int tail(const string&b){int n=0,p=0;for(char x:b){n+=x>0;p+=x;}if(n<=1)return 0;if(auto it=memo.find(b);it!=memo.end())return it->second;nodes++;pair<int,int> best={100000,100000000};set<string> chosen;for(auto&a:q){set<string> kids;int worst=0,ss=0;bool bad=false;for(int r=0;r<36;r++){string z=b;int mass=0,count=0;for(int i=0;i<(int)b.size();i++)if(b[i]){int d=(a[i]/6!=r/6)+(a[i]%6!=r%6);z[i]=max(0,b[i]-d);mass+=z[i];count+=z[i]>0;}if(count<=1)continue;if(mass==p){bad=true;break;}worst=max(worst,mass);ss+=mass*mass;kids.insert(z);}if(!bad&&pair(worst,ss)<best){best={worst,ss};chosen=move(kids);}}assert(best.first!=100000);int depth=0;for(auto&z:chosen)depth=max(depth,tail(z));return memo[b]=1+depth;}
};
int main(){auto a=ball(E,2),b=ball(C,3);string root;for(auto&s:E)root+=s;for(auto&s:C)root+=s;vector<string> states{root};map<int,int> dist;for(auto&x:a)for(auto&y:b)if(x.p==y.p&&x.d+y.d<=4&&x.d+y.d>0){states.push_back(x.s+y.s);dist[x.d+y.d]++;}assert(dist.count(1)==0&&dist.count(2)==0);map<string,vector<Cand>> histories;
 // All transcripts within 2 of root and another state: no changes outside its difference support.
 for(int id=1;id<(int)states.size();id++){auto&s=states[id];vector<int>d;for(int i=0;i<48;i++)if(s[i]!=root[i])d.push_back(i);string y=root;function<void(int,int,int)> rec=[&](int k,int dr,int ds){if(dr>2||ds>2)return;if(k==(int)d.size()){histories[y].push_back({id,2-ds});return;}int i=d[k];for(char c:COLORS){y[i]=c;rec(k+1,dr+(c!=root[i]),ds+(c!=s[i]));}y[i]=root[i];};rec(0,0,0);}
 map<int,int> sizes,tails;int worst=0,maxn=0,largest=0;long long nodes=0;int num=0;for(auto&[y,v]:histories){int d=0;for(int i=0;i<48;i++)d+=y[i]!=root[i];v.insert(v.begin(),{0,2-d});sizes[v.size()]++;maxn=max(maxn,(int)v.size());Policy p(states,v);string sig;for(auto x:v)sig+=char(x.rem+1);int t=p.tail(sig);tails[t]++;nodes+=p.nodes;if(t>worst){worst=t;largest=v.size();cout<<"new_worst="<<worst<<" candidates="<<largest<<" transcript="<<y<<"\n"<<flush;}num++;}
 cout<<"sector_ball="<<a.size()<<","<<b.size()<<" joint_ball="<<states.size()<<" distances=";for(auto[k,v]:dist)cout<<k<<":"<<v<<",";cout<<"\nambiguous_transcripts="<<num<<" total_transcripts="<<(1+48*5+48*47/2*25)<<" max_candidates="<<maxn<<" worst_tail="<<worst<<" nodes="<<nodes<<"\nsizes=";for(auto[k,v]:sizes)cout<<k<<":"<<v<<",";cout<<"\ntails=";for(auto[k,v]:tails)cout<<k<<":"<<v<<",";cout<<"\n";
}
