// Exact worst case of the switched margin policy in the no-near-codeword abstraction, N=24, with cube tail 17.
// Switch: when every margin equals k=floor(e/2), leave the margin rule and run the closing tail.
#include <bits/stdc++.h>
using namespace std;int k,odd,E;map<pair<vector<int>,int>,int>M;const int N=24,TAU=17;
int V(vector<int> m,int r){if(r<0)return -1e6;sort(m.begin(),m.end());if(m[1]+m[2]>r){int p=r-m[0]-m[1];return p<0?0:2*p+1;}
 if(m[0]==k&&m[N-1]==k){int B=E-r;if(B==0)return odd?N:TAU;if(B==1&&odd)return TAU;abort();}
 if(m[N-1]>k)abort(); // proof: margin k+1 is never reached before the switch
 auto key=make_pair(m,r);auto it=M.find(key);if(it!=M.end())return it->second;auto u=m;u[0]++;int b=V(u,r);if(m[0]>0){u=m;u[0]--;b=max(b,V(u,r-1));}else b=max(b,V(m,r-1));return M[key]=b+1;}
int main(){int bad=0;for(E=2;E<=80;E++){k=E/2;odd=E%2;M.clear();int x=V(vector<int>(N,0),E),L=12*(E+1)+5*((E+1)%2);if(x!=L){bad++;printf("e=%d value %d L %d FAIL\n",E,x,L);}}
 printf("e=2..80 value equals L(e): %s\n",bad?"FAIL":"PASS");return bad;}
