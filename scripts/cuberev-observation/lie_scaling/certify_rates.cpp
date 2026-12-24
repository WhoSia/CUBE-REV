// Partial functions on 4 binary letters: exact D_E on the lattice, rate R* from the packing programs, and the
// certificate D_E = R*(E+1)-1 for one E, which by the scaling theorem proves that R* is the rate.
//   certify_rates all N part parts   every partial boolean function on 4 letters up to symmetry
//   certify_rates rand n N M classes count seed
#define main partial_rate_main
#include "../partial_function_rate/partial_rate_exact.cpp"
#undef main
#include "lattice.hpp"
map<int,long>at;long open_=0,tot=0;double wmax=0;map<string,long>rates;vector<Lattice*>LL;
void test(const Words&X,const vector<int>&f){vector<int>w;F r=rate(X,f,vector<int>(X.size(),1),w);tot++;char k[40];sprintf(k,"%lld/%lld",r.a,r.b);rates[k]++;double g=9;vector<int>D;
 for(auto L:LL){D=L->costs(X,f);for(size_t h=1;h<=D.size();h++){__int128 e=(__int128)(D[h-1]+1)*r.b-(__int128)r.a*h;if(e<0){puts("LOWER BOUND VIOLATED");exit(1);}if(e==0){at[h]++;return;}g=min(g,(double)e/r.b/h);}}
 open_++;wmax=max(wmax,g);printf("open: R* %s D",k);for(int z:D)printf(" %d",z);printf("  ");for(size_t j=0;j<X.size();j++){for(int z:X[j])printf("%d",z);printf(j+1<X.size()?",":" ");}for(int z:f)printf("%d",z);puts("");fflush(stdout);}
int main(int c,char**a){string m=a[1];K=2;
 if(m=="all"){n=4;int N=atoi(a[2]),part=atoi(a[3]),np=atoi(a[4]);for(int z:{8,14})if(z<N)LL.push_back(new Lattice(n,z));LL.push_back(new Lattice(n,N));vector<int>p{0,1,2,3};vector<array<int,16>>G;do for(int x=0;x<16;x++){array<int,16>g;for(int y=0;y<16;y++){int z=0;for(int i=0;i<4;i++)z|=(y>>i&1)<<p[i];g[y]=z^x;}G.push_back(g);}while(next_permutation(p.begin(),p.end()));
  int pw[17];pw[0]=1;for(int i=0;i<16;i++)pw[i+1]=3*pw[i];vector<bool>seen(pw[16]);long id=0;for(int t=0;t<pw[16];t++){if(seen[t])continue;int v[16],u=t;bool z0=0,z1=0;for(int i=0;i<16;i++)v[i]=u%3,u/=3,z0|=v[i]==1,z1|=v[i]==2;for(auto&g:G){int s=0,s2=0;for(int y=0;y<16;y++){s+=v[y]*pw[g[y]];s2+=(v[y]?3-v[y]:0)*pw[g[y]];}seen[s]=seen[s2]=1;}
   if(!z0||!z1||id++%np!=part)continue;Words X;vector<int>f;for(int y=0;y<16;y++)if(v[y])X.push_back({y&1,y>>1&1,y>>2&1,y>>3}),f.push_back(v[y]-1);test(X,f);}}
 else{n=atoi(a[2]);int N=atoi(a[3]),M=atoi(a[4]),C=atoi(a[5]),cnt=atoi(a[6]);mt19937 g(atoi(a[7]));for(int z:{8,14})if(z<N)LL.push_back(new Lattice(n,z));LL.push_back(new Lattice(n,N));for(int i=0;i<cnt;){set<vector<int>>s;while((int)s.size()<M){vector<int>x(n);for(auto&z:x)z=g()%2;s.insert(x);}Words X(s.begin(),s.end());vector<int>f(M);for(auto&z:f)z=g()%C;if(count(f.begin(),f.end(),f[0])==M)continue;i++;test(X,f);}}
 printf("functions %ld, rate proved for %ld, open %ld (largest remaining bracket %.4f)\nproved at E+1 =",tot,tot-open_,open_,wmax);for(auto&[h,k]:at)printf(" %d:%ld",h,k);printf("\nrates");for(auto&[x,k]:rates)printf(" %s:%ld",x.c_str(),k);puts("");}
