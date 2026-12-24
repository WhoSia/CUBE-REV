// Exact residual-state minimax for partial Boolean functions on 3 bits.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;

struct Game {
    int n, e, base, size;
    vector<int> words, value, powb, memo;
    Game(int n_, int e_, vector<int> w, vector<int> v)
        : n(n_), e(e_), base(e+2), size(1), words(w), value(v) {
        for (int i=0;i<(int)w.size();++i) {powb.push_back(size);size*=base;}
        memo.assign(size,-1);
    }
    int solve(int st) {
        int& result=memo[st];
        if (result>=0) return result;
        vector<int> r(words.size());
        int labels=0, total=0;
        for (int i=0;i<(int)r.size();++i) {
            r[i]=(st/powb[i])%base;
            if(r[i]) { labels|=1<<value[i];total+=r[i]; }
        }
        if(labels!=3)return result=0;
        int best=total;
        for(int q=0;q<n;++q) {
            int worst=0;bool usable=true;
            for(int a=0;a<3;++a) {
                int next=st;
                for(int i=0;i<(int)r.size();++i)
                    if(r[i] && ((words[i]>>q)&1)!=a) next-=powb[i];
                if(next==st){usable=false;break;}
                if(next)worst=max(worst,solve(next));
            }
            if(usable)best=min(best,worst+1);
        }
        return result=best;
    }
    int run(){return solve(size-1);}
};
int main(){
    constexpr int n=3, N=1<<n;
    long long ncases=0, starcases=0, bounds_d1=0, bounds_d2=0;
    for(int enc=0;enc<6561;++enc) {
        vector<int> w,v;
        array<int,N> labels{};
        int t=enc, mask=0;
        for(int x=0;x<N;++x) {
            labels[x]=t%3;t/=3;
            if(labels[x]){w.push_back(x);v.push_back(labels[x]-1);mask|=1<<(labels[x]-1);}
        }
        if(mask!=3)continue;
        int d=n, k=0;
        for(int x:w) {
            int z=0;
            for(int y:w) if(labels[x]!=labels[y])d=min(d,__builtin_popcount((unsigned)(x^y)));
            for(int i=0;i<n;++i)if(labels[x^(1<<i)] && labels[x^(1<<i)]!=labels[x])++z;
            k=max(k,z);
        }
        for(int e=0;e<=2;++e) {
            int D=Game(n,e,w,v).run(), h=e+1;
            int ub=d>=2?n*h-d+1:n*h+e;
            assert(D<=ub);
            if(k)assert(D>=(k+1)*h-1);
            if(k==n){assert(D==n*h+e);++starcases;}
            ++ncases;
            if(d==1)++bounds_d1;else ++bounds_d2;
        }
    }
    cout<<"{\"status\":\"PASS\",\"function_budget_pairs\":"<<ncases
        <<",\"cross_distance_one\":"<<bounds_d1<<",\"cross_distance_at_least_two\":"<<bounds_d2
        <<",\"full_legal_star_pairs\":"<<starcases<<"}\n";
}
