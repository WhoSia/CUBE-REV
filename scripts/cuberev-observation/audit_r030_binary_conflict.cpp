// Raw binary response partitions: independent of the cube and JS quotient.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using Mask = std::uint64_t;
constexpr int INF = 100000000;
struct Audit {
  int k, n;
  Mask dummy, full, favored;
  std::vector<Mask> ones;
  std::unordered_map<Mask,int> memo[7][8];
  std::unordered_map<Mask,bool> feasibleMemo[7];
  explicit Audit(int bits): k(bits), n(1<<k), dummy(Mask{1}<<n), full((dummy<<1)-1), favored((dummy-1)&~Mask{1}) {
    for(int a=1;a<n;++a) {
      Mask b=dummy;
      for(int x=0;x<n;++x) if(std::popcount(unsigned(a&x))%2) b|=Mask{1}<<x;
      ones.push_back(b);
    }
  }
  // d = exact remaining length of dummy path; -1 = unconstrained.
  int cost(Mask b,int h,int d=-1) {
    if(!(b&dummy)) d=-1;
    if(std::popcount(b)<=1) return d<=0?0:INF;
    if(h==0||d==0||d>h) return INF;
    auto &m=memo[h][d+1]; if(auto it=m.find(b);it!=m.end()) return it->second;
    int best=INF;
    for(Mask q:ones) {
      Mask yes=b&q,no=b&~q; if(!yes||!no) continue;
      int c=std::popcount(b)+cost(no,h-1)+cost(yes,h-1,d<0?-1:d-1);
      best=std::min(best,c);
    }
    return m.emplace(b,best).first->second;
  }
  bool feasible(Mask b,int t) {
    if(std::popcount(b)<=1) return !(b&favored)||t<=k;
    if(t==k+1||(t>=k&&(b&favored))) return false;
    auto &m=feasibleMemo[t]; if(auto it=m.find(b);it!=m.end()) return it->second;
    for(Mask q:ones) {
      Mask yes=b&q,no=b&~q; if(!yes||!no) continue;
      if(feasible(no,t+1)&&feasible(yes,t+1)) return m.emplace(b,true).first->second;
    }
    return m.emplace(b,false).first->second;
  }
  void basisWitness(int y) {
    std::vector<int> basis, piv(k,0);
    for(int a=1;a<n;++a) if(std::popcount(unsigned(a&y))%2) {
      int v=a;
      for(int j=k-1;j>=0;--j) if(v&(1<<j)) {
        if(piv[j]) v^=piv[j]; else {piv[j]=v;basis.push_back(a);break;}
      }
    }
    assert(int(basis.size())==k);
    std::vector<Mask> buckets(n,0);
    for(int x=0;x<=n;++x) {
      int r=0;
      for(int j=0;j<k;++j) if(x==n||std::popcount(unsigned(basis[j]&x))%2) r|=1<<j;
      buckets[r]|=Mask{1}<<x;
    }
    for(int r=0;r<n-1;++r) assert(std::popcount(buckets[r])==1);
    assert(buckets[n-1]==(dummy|(Mask{1}<<y)));
    bool split=false;for(Mask q:ones) if(std::popcount(q&buckets[n-1])==1) split=true;
    assert(split);
  }
};
int main(){
  int witnesses=0,deadlines=0;
  for(int k=2;k<=5;++k){
    Audit a(k);int base=k*(a.n+1);
    assert(a.cost(a.full,k)==INF);
    assert(a.cost(a.full,k+1)==base+2);
    assert(!a.feasible(a.full,0));
    for(int y=1;y<a.n;++y){a.basisWitness(y);++witnesses;}
    std::cout<<"k="<<k<<" states="<<a.n+1<<" forbidden="<<a.n-1<<" optimum="<<base+2<<" forced_dummy_costs=";
    assert(a.cost(a.full,k+1,1)==INF&&a.cost(a.full,k+1,2)==INF);
    for(int d=3;d<=k+1;++d){int expected=base+d-k+(1<<(k-d+1));assert(a.cost(a.full,k+1,d)==expected);++deadlines;std::cout<<d<<":"<<expected<<" ";}
    std::cout<<"\n";
  }
  std::cout<<"PASS: "<<witnesses<<" omitted-target witnesses; "<<deadlines<<" exact dummy-depth costs\n";
}
