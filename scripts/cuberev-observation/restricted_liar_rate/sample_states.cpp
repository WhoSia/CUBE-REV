#include <bits/stdc++.h>
using namespace std;int main(int c,char**v){int M=atoi(v[1]),E=atoi(v[2]);string line;
 while(getline(cin,line)){vector<vector<int>>Q;{size_t i=line.find("\"q\":[")+5;int depth=0;vector<int>cur;string num;for(;i<line.size();i++){char ch=line[i];if(ch=='['){depth++;cur.clear();}else if(isdigit(ch))num+=ch;else{if(!num.empty()){cur.push_back(stoi(num));num.clear();}if(ch==']'){if(depth==0)break;depth--;Q.push_back(cur);}}}}
  int B=E+2;long S=1;vector<long>pw(M);for(int i=0;i<M;i++)pw[i]=S,S*=B;vector<int16_t>D(S);vector<int>d(M);
  for(long st=0;st<S;st++){long t=st;int al=0;for(int i=0;i<M;i++)d[i]=t%B,t/=B,al+=d[i]>0;if(al<=1){D[st]=0;continue;}int best=30000;for(auto&q:Q){int w=0;bool same=false;for(int x:q){long u=st;bool any=false;for(int i=0;i<M;i++)if(d[i]){if(x>>i&1)any=true;else u-=pw[i];}if(!any)continue;if(u==st){same=true;break;}w=max(w,(int)D[u]);}if(!same)best=min(best,w+1);}D[st]=best;}
  printf("Q");for(auto&q:Q){printf(" ");for(size_t j=0;j<q.size();j++)printf("%s%d",j?",":"",q[j]);}printf("\n");
  for(long st=0;st<S;st+=1+S/50){long t=st;for(int i=0;i<M;i++)printf("%ld ",t%B),t/=B;printf("%d\n",D[st]);}}}
