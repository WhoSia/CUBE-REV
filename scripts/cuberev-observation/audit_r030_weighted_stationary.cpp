#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using V=vector<int>;
struct Game{
 int n,Q,R,NR=1,NW=1;V cls,cost,p,w,a,r;vector<vector<V>> hit;vector<int> memo;long long visited=0;
 bool open(V z){int v=-1;for(int i=0;i<n;i++)if(z[i]>0){if(v<0)v=cls[i];else if(v!=cls[i])return true;}return false;}
 bool finite(){for(int mask=1;mask<(1<<n);mask++){V z(n);for(int i=0;i<n;i++)z[i]=(mask>>i)&1;if(!open(z))continue;bool ok=false;for(auto& q:hit){bool all=true;for(auto& ans:q){bool some=false;for(int y=0;y<n;y++)some|=z[y]&&ans[y]>0;all&=some;}ok|=all;}if(!ok)return false;}return true;}
 void init(){for(int i=0;i<n;i++){p.push_back(NR);NR*=R+1;}for(int k=0;k<Q;k++){w.push_back(NW);a.push_back(hit[k].size()+1);NW*=a.back();}memo.assign(NR*NW,-1);}
 int enc(V z){int id=0;for(int i=0;i<n;i++)id+=z[i]*p[i];return id;}
 V dec(int id){V z(n);for(int i=0;i<n;i++)z[i]=id/p[i]%(R+1);return z;}
 int s(int id,int word){int &v=memo[id+word*NR];if(v>=0)return v;visited++;V z=dec(id);if(!open(z))return v=0;int best=100000;
  for(int q=0;q<Q;q++){int known=word/w[q]%a[q];int worst=0;bool ok=true;for(int j=0;j<(int)hit[q].size();j++){if(known&&known!=j+1)continue;V zz=z;for(int i=0;i<n;i++)zz[i]=max(0,zz[i]-hit[q][j][i]);int ii=enc(zz),ww=known?word:word+w[q]*(j+1);if(ii==id&&ww==word){ok=false;break;}worst=max(worst,s(ii,ww));}if(ok)best=min(best,cost[q]+worst);}assert(best<100000);return v=best;
 }
 int cover(int q,V z,const V& re){if(!open(z))return 0;if(q==Q)return 100000;int best=100000;for(int k=0;k<=R;k++){best=min(best,k*cost[q]+cover(q+1,z,re));for(int i=0;i<n;i++)z[i]=max(0,z[i]-hit[q][re[q]][i]);}return best;}
 int allwords(int q,V& re){if(q==Q)return cover(0,r,re);int best=0;for(int j=0;j<(int)hit[q].size();j++){re[q]=j;best=max(best,allwords(q+1,re));}return best;}
};
int main(){mt19937 rng(221224);int cases=0,maxgap=0;long long states=0;for(int k=0;k<5000&&cases<400;k++){
 Game g;g.n=2+rng()%4;g.Q=2+rng()%3;g.R=3;for(int i=0;i<g.n;i++){g.cls.push_back(rng()%3);g.r.push_back(1+rng()%g.R);}if(!g.open(g.r))continue;
 for(int q=0;q<g.Q;q++){g.cost.push_back(1+rng()%4);vector<V> a;int m=2+rng()%2;for(int j=0;j<m;j++){V u;for(int i=0;i<g.n;i++)u.push_back(rng()%3);a.push_back(u);}g.hit.push_back(a);}if(!g.finite())continue;
 g.init();V re(g.Q);int I=g.allwords(0,re), S=g.s(g.enc(g.r),0),C=accumulate(g.cost.begin(),g.cost.end(),0),m=*min_element(g.cost.begin(),g.cost.end());assert(I<=S&&S<=I+C-m);maxgap=max(maxgap,S-I);states+=g.visited;cases++;
 }
 for(int n=2;n<=6;n++){Game g;g.n=n;g.Q=n;g.R=n-1;g.r.assign(n,1);g.r.back()=g.R;for(int i=0;i<n;i++){g.cls.push_back(i);g.cost.push_back(1);V z(n,0),o(n,1);z[i]=1;o[i]=0;g.hit.push_back({z,o});}g.init();V re(n);int I=g.allwords(0,re),S=g.s(g.enc(g.r),0);assert(I==g.R&&S==g.R+n-2);states+=g.visited;}
 cout<<"PASS random weighted games="<<cases<<" sharp examples=5 stationary_states="<<states<<" random_max_gap="<<maxgap<<"\n";assert(cases==400);
}
