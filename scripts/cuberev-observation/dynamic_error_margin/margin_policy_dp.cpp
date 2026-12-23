// exact worst case of read-min + common-coordinate finish in the no-near-codeword abstraction (S2)
#include <bits/stdc++.h>
using namespace std;int n;map<pair<vector<int>,int>,int>M;
int V(vector<int> m,int r){if(r<0)return -1e6;sort(m.begin(),m.end());if(m[1]+m[2]>r){int p=r-m[0]-m[1];return p<0?0:2*p+1;}
 auto k=make_pair(m,r);auto it=M.find(k);if(it!=M.end())return it->second;auto u=m;u[0]++;int b=V(u,r);if(m[0]>0){u=m;u[0]--;b=max(b,V(u,r-1));}else b=max(b,V(m,r-1));return M[k]=b+1;}
int main(int c,char**v){n=24;int bad=0;for(int e=1;e<=60;e++){M.clear();int x=V(vector<int>(n,0),e);int L=12*(e+1)+5*((e+1)%2),U=e%2?12*e+14:12*e+23;bad|=x>U;printf("%d: %d L%d (+%d) U%d%s\n",e,x,L,x-L,U,x>U?" FAIL":"");}return bad;}
