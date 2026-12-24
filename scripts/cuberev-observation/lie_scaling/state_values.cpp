// state_values N words values p H : D(j r), j = 1, 2, ..., for the state r_y = H - (errors of y after p_q net answers 1 to q)
#include "lattice.hpp"
using namespace std;
int main(int,char**a){int N=atoi(a[1]),H=atoi(a[5]);auto X=words(a[2]);auto f=digits(a[3]);vector<int>p;stringstream s(a[4]);string t;while(getline(s,t,','))p.push_back(stoi(t));int n=p.size(),S=0;for(int z:p)S+=abs(z);
 printf("r =");for(auto&x:X){int r=H;for(int i=0;i<n;i++)if((p[i]>0)!=(x[i]>0))r-=abs(p[i]);printf(" %d",max(r,0));}printf("\nD(j r) =");
 for(int j=1;;j++){vector<int>q(p);for(int&z:q)z*=j;int k=-1;for(int M=min(8,N);;M=min(N,2*M)){Lattice L(n,M);k=L.need(L.sweep(X,f,q),j*S,j*H);if(k>=0||M==N)break;}if(k<0)break;printf(" %d",k);fflush(stdout);}puts("");}
