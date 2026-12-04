// Independent raw response partition audit. C++20; no cube quotient or JS.
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <algorithm>
using Mask = uint32_t;
constexpr int INF = 1000000;
int main() {
  unsigned long long checked = 0;
  for (int n=2;n<=12;++n) {
    const Mask targets=(Mask{1}<<n)-1, full=(Mask{1}<<(n+1))-1;
    // Targets 0..n-1, dummy n. Response n merges target q with dummy.
    auto partition = [&](Mask b,int q) {
      std::vector<Mask> p(n+1,0);
      for (int s=0;s<=n;++s) if (b&(Mask{1}<<s)) p[s==q?n:s]|=Mask{1}<<s;
      return p;
    };
    std::vector<std::vector<int>> dp(3,std::vector<int>(full+1,INF));
    for(int d=0;d<=2;++d) for(Mask b=0;b<=full;++b) {
      if(std::popcount(b)<=1) {dp[d][b]=0;continue;}
      if(!d) continue;
      for(int q=0;q<n;++q) {
        int c=std::popcount(b);
        for(Mask child:partition(b,q)) c+=dp[d-1][child];
        dp[d][b]=std::min(dp[d][b],c);
      }
    }
    assert(dp[1][full]>=INF && dp[2][full]==n+3);
    std::vector<Mask> served;
    for(int q=0;q<n;++q) {
      int c=n+1; Mask singleton=0;
      for(Mask child:partition(full,q)) {
        c+=dp[1][child];
        if(std::popcount(child)==1) singleton|=child;
      }
      if(c==dp[2][full]) served.push_back(singleton&targets);
    }
    assert(served.size()==static_cast<unsigned>(n));
    for(Mask a=0;a<=targets;++a) {
      bool compatible=std::any_of(served.begin(),served.end(),[&](Mask b){return (a&b)==a;});
      assert(compatible==(a!=targets)); ++checked;
    }
    std::cout<<"n="<<n<<" optimum="<<dp[2][full]<<" minimal forbidden size="<<n<<" subsets="<<(targets+1)<<'\n';
  }
  std::cout<<"PASS: "<<checked<<" subsets\n";
}
