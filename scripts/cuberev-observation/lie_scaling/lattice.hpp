// Exact D(r) for binary letters. State: p_q = (#answers 1) - (#answers 0) to question q. After T questions word y has
// (T - <p,y>)/2 errors (y read as +-1). g(p) = second largest over the values of f of max <p,y>; a budget h - 1 is resolved
// after T questions iff g(p) <= T - 2h. u_0 = g, u_{k+1}(p) = min_q max u_k(p +- e_q). Cost O(n T^(n+1)), whatever |X| is.
#pragma once
#include <bits/stdc++.h>
struct Lattice{typedef std::vector<std::vector<int>> Words;int n,N,W,par;std::vector<long>st;std::vector<signed char>u;std::vector<int>p;long c0=0;
 Lattice(int n,int N):n(n),N(N),W(2*N+3),st(n),p(n){long s=1;for(int i=n-1;i>=0;i--)st[i]=s,s*=W;u.assign(s,0);for(long z:st)c0+=z*(N+1);}
 template<class F>void each(int d,int left,int sum,long id,F&&fn){if(d==n-1){int l=left;if((l+sum-par)&1)l--;for(int x=-l;x<=l;x+=2)p[d]=x,fn(id+x);return;}
  for(int x=-left;x<=left;x++)p[d]=x,each(d+1,left-std::abs(x),sum+std::abs(x),id+x*st[d],fn);}
 // u_k(at) for k = 0..N, one sweep for each parity
 std::vector<int> sweep(const Words&X,const std::vector<int>&f,const std::vector<int>&at){std::vector<int>o(N+1,999);int C=*std::max_element(f.begin(),f.end())+1;std::vector<int>m(C);signed char*U=u.data();
  for(int P=0;P<2;P++){int L=N;if((L-P)&1)L--;par=P;each(0,L,0,c0,[&](long id){std::fill(m.begin(),m.end(),-999);for(size_t y=0;y<X.size();y++){int s=0;for(int i=0;i<n;i++)s+=X[y][i]?p[i]+at[i]:-p[i]-at[i];if(s>m[f[y]])m[f[y]]=s;}int a=-999,b=-999;for(int z:m)if(z>a)b=a,a=z;else if(z>b)b=z;if(std::abs(b)>125)abort();U[id]=b;});if(!P)o[0]=U[c0];
   for(int k=1;k<=L;k++){par=(P+k)&1;each(0,L-k,0,c0,[&](long id){int b=127;for(int i=0;i<n;i++){int v=std::max(U[id+st[i]],U[id-st[i]]);if(v<b)b=v;}U[id]=b;});if(!par)o[k]=U[c0];}}return o;}
 // questions still needed from the state h - (errors at 'at'), or -1 if more than N
 static int need(const std::vector<int>&o,int spent,int h){for(size_t k=0;k<o.size();k++)if(o[k]<=spent+(int)k-2*h)return k;return -1;}
 std::vector<int> costs(const Words&X,const std::vector<int>&f){auto o=sweep(X,f,std::vector<int>(n));std::vector<int>d;for(int h=1,t;(t=need(o,0,h))>=0;h++)d.push_back(t);return d;}};
inline std::vector<std::vector<int>> words(const std::string&s){std::vector<std::vector<int>>X;std::stringstream q(s);std::string t;while(getline(q,t,',')){X.emplace_back();for(char z:t)X.back().push_back(z-'0');}return X;}
inline std::vector<int> digits(const std::string&s){std::vector<int>f;for(char z:s)f.push_back(z-'0');return f;}
