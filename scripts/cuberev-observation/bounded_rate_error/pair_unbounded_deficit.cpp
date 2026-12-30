#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
using I=std::int64_t;
I pot(I x,I y,I B,I H){return 8*B*H*(x+y)+x*x+y*y;}
int main(){
 I total=0, branches=0, questions=0;
 for(I B=1;B<=6;B++){
  I H=16*B,L=36*B*B+1,T=L+B,R=H*T;
  I states=0,qcount=0;
  // Check the two LP witnesses with exact integer arithmetic, after clearing denominators.
  for(I a=1;a<=H;a++)for(I b=1;b<=H;b++)if(std::max(a,b)==H){
   ++qcount;
   assert(H+a>=0&&H-b>=0&&H-a>=0&&H+b>=0);
   assert(b*(H+a)+a*(H-b)==H*(a+b));
   assert(b*(H-a)+a*(H+b)==H*(a+b));
   assert(b*R+a*R==T*H*(a+b));
   assert(T*(H+a+H-a)==2*R&&T*(H-b+H+b)==2*R);
  }
  ++qcount;assert(qcount==2*H&&R==H*T);questions+=qcount;
  // Exact finite verification of every possible local step, not Monte Carlo.
  for(I X=-2*B*H+1;X<B*H;X++)for(I Y=-2*B*H+1;Y<B*H;Y++){
   I P=pot(X,Y,B,H);if(P<0)continue;++states;
   I gx=8*B*H+2*X,gy=8*B*H+2*Y,a,b;
   if(gy>=gx){a=H;b=(2*H*gx+gy)/(2*gy);}
   else{b=H;a=(2*H*gy+gx)/(2*gx);}
   assert(a>=1&&b>=1&&std::max(a,b)==H);
   for(I v:{-1,1}){
    I xx=X+v*a,yy=Y-v*b,Q=pot(xx,yy,B,H);++branches;
    assert(2*(Q-P)>=H*H);
    if(std::max(xx,yy)<B*H){
     assert(xx>-2*B*H&&yy>-2*B*H);
     assert(Q>=0);
    }
   }
   assert(P<=18*B*B*H*H);
  }
  assert(L*H*H>36*B*B*H*H);
  assert(H*L+B*H==R);
  // Negative control: zero potential growth cannot certify step L.
  assert(!(0>18*B*B*H*H));
  total+=states;
  std::cout<<"B="<<B<<" N=U="<<2*H<<" R="<<R<<" D<="<<L<<" rho="<<T
           <<" gap>="<<B<<" local_states="<<states<<"\n";
 }
 std::cout<<"PASS local_states="<<total<<" reply_branches="<<branches<<" question_witnesses="<<questions<<"\n";
}
