#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
#include <set>
using namespace std;
// A parity-labelled permutation model, not an assumption of full physical reachability.
static bool legal(const vector<int>& s,int a) {
    int p=0,z=-1;
    for(int i=0;i<(int)s.size();++i) {
        if(!s[i]) z=i;
        for(int j=i+1;j<(int)s.size();++j) p^=s[i]>s[j];
    }
    return p==(z>=a);
}
// Independently enumerate all pairs of legal states and their inclusion-minimal difference supports.
static void supports(int a,int b) {
    int n=a+b; vector<int> p(n); iota(p.begin(),p.end(),0); vector<vector<int>> S;
    do { if(legal(p,a)) S.push_back(p); } while(next_permutation(p.begin(),p.end()));
    vector<bool> seen(1<<n,false);
    for(size_t i=0;i<S.size();++i) for(size_t j=0;j<i;++j){int m=0; for(int q=0;q<n;++q) if(S[i][q]!=S[j][q])m|=1<<q;seen[m]=true;}
    int minimal=0;int cross=0;int within3=0;
    for(int m=1;m<(1<<n);++m){
        bool min=seen[m];for(int x=(m-1)&m;x;x=(x-1)&m)if(seen[x]){min=false;break;}
        int left=__builtin_popcount((unsigned)(m&((1<<a)-1))),right=__builtin_popcount((unsigned)(m>>a));
        bool expected=(left==1&&right==1)||(left==3&&right==0)||(left==0&&right==3);
        assert(min==expected);if(min){++minimal;if(left==1&&right==1)++cross;else ++within3;}
    }
    cout<<"supports "<<a<<'+'<<b<<" states="<<S.size()<<" pairs="<<S.size()*(S.size()-1)/2<<" cross2="<<cross<<" pure3="<<within3<<" minimal="<<minimal<<'\n';
}
// Exhaust sorted weights independently of the closed form. Increasing order is sufficient by symmetry.
struct W {int first,three,sum;};
static void gen(int n,int k,int lo,vector<int>& p,vector<W>& out){
    if((int)p.size()==n){out.push_back({p[0],n>=3?p[0]+p[1]+p[2]:999999,accumulate(p.begin(),p.end(),0)});return;}
    for(int w=lo;w<=k;++w){p.push_back(w);gen(n,k,w,p,out);p.pop_back();}
}
static int exact(int a,int b,int k){vector<W>A,B;vector<int>p;gen(a,k,0,p,A);gen(b,k,0,p,B);int best=999999;for(auto x:A){if(x.three<k)continue;for(auto y:B){if(y.three<k||x.first+y.first<k)continue;best=min(best,x.sum+y.sum);}}return best;}
// Optimize given the global minimum x lies in a side of size a. k >= 3, a,b positive.
static int side(int a,int b,int k){int best=999999;for(int x=0;x<=k/2;++x){int c=a*x;if(a>=3&&3*x<k){int t=(k-x)/2,u=k-x-t;c=x+t+(a-2)*u;}best=min(best,c+b*(k-x));}return best;}
int main(){for(int n=4;n<=7;++n)for(int a=1;a<=n/2;++a)supports(a,n-a);int cases=0,balanced=0;for(int n=4;n<=10;++n)for(int a=1;a<=n/2;++a)for(int k:{3,5,7,9,11}){int b=n-a,brute=exact(a,b,k);int opt=min(side(a,b,k),side(b,a,k));assert(brute==opt);++cases;if(a>=3){int t=(k+2)/3;int closed=b*t+a*(k-t);assert(brute==closed);++balanced;}if(n==9&&a==4)cout<<"8-puzzle e="<<(k-1)/2<<" fixed="<<brute<<'\n';}cout<<"weighted cases="<<cases<<" closed-form cases="<<balanced<<" PASS\n";}
