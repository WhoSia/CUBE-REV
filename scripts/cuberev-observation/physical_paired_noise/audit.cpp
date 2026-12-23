#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
int main(){
 vector<string> c={"URF","UFL","ULB","UBR","DFR","DLF","DBL","DRB"};
 vector<string> e={"UR","UF","UL","UB","DR","DF","DL","DB","FR","FL","BL","BR"};
 int corner=0, dmin=3;for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)for(int a=0;a<3;a++)for(int b=0;b<3;b++){int d=0;for(int k=0;k<3;k++)d+=c[i][(k+a)%3]!=c[j][(k+b)%3];dmin=min(dmin,d);assert(d>=2);corner++;}
 // Witness: assign UR, UF, UL cyclically to chosen rows, U at the unchanged side.
 int witnesses=0;for(int i=0;i<12;i++)for(int j=i+1;j<12;j++)for(int l=j+1;l<12;l++)for(int mask=0;mask<8;mask++){
  array<int,3> rows={i,j,l};vector<int> p(12,-1),q(12,-1),o(12),v(12);for(int a=0;a<3;a++){p[rows[a]]=a;q[rows[a]]=(a+1)%3;o[rows[a]]=v[rows[a]]=1-((mask>>a)&1);} int next=3;for(int r=0;r<12;r++)if(p[r]<0)p[r]=q[r]=next++;
  int xor1=0;for(int x:o)xor1^=x;for(int r=0;r<12;r++)if(r!=i&&r!=j&&r!=l){o[r]=v[r]=xor1;break;}
  auto parity=[](const vector<int>& p){int s=0;for(int i=0;i<(int)p.size();i++)for(int j=i+1;j<(int)p.size();j++)s^=p[i]>p[j];return s;};assert(parity(p)==parity(q));int x=0,y=0;for(int r=0;r<12;r++){x^=o[r];y^=v[r];for(int s=0;s<2;s++){bool expected=false;for(int a=0;a<3;a++)if(r==rows[a]&&s==((mask>>a)&1))expected=true;assert((e[p[r]][s^o[r]]!=e[q[r]][s^v[r]])==expected);}}assert(x==0&&y==0);witnesses++;
 }
 // Enumerate all sorted triples of edge-slot minima up to k and certify lower bound.
 long long triples=0;for(int er=1;er<=100;er++){int k=2*er+1,t=(k+2)/3,d=3*t-k;int f=2*(k+9*t);int best=1<<30;for(int a=0;a<=k;a++)for(int b=a;b<=k;b++)for(int c=b;c<=k;c++){if(a+b+c>=k){best=min(best,2*(a+b+10*c));triples++;}}assert(best==f);assert(t>=d);vector<int> ew(24,t),cw(24,t);ew[0]=ew[1]=t-d;cw[0]=cw[1]=t-d;int se=0,sc=0;for(int w:ew)se+=w;for(int w:cw)sc+=w;assert(se==f&&sc==f);
 // Enumerate abstract sufficient support families, including odd corner swaps.
 for(int i=0;i<12;i++)for(int j=i+1;j<12;j++){assert(ew[2*i]+ew[2*i+1]+ew[2*j]+ew[2*j+1]>=k);for(int l=j+1;l<12;l++)for(int m=0;m<8;m++)assert(ew[2*i+(m&1)]+ew[2*j+((m>>1)&1)]+ew[2*l+((m>>2)&1)]>=k);}
 for(int i=0;i<8;i++)for(int j=i+1;j<8;j++){for(int a=0;a<3;a++)for(int b=0;b<3;b++){int w=0;for(int s=0;s<3;s++){if(s!=a)w+=cw[3*i+s];if(s!=b)w+=cw[3*j+s];}assert(w>=k);}for(int l=j+1;l<8;l++)for(int a=0;a<3;a++)for(int b=0;b<3;b++)for(int c=0;c<3;c++)assert(cw[3*i+a]+cw[3*j+b]+cw[3*l+c]>=k);}
 if(er<=10)cout<<"errors="<<er<<" fixed_frames="<<f<<"\n";
 }cout<<"corner_distinct_oriented_pairs="<<corner<<" min_hamming="<<dmin<<"\nedge_three_cycle_witnesses="<<witnesses<<"\nweighted_sorted_triples="<<triples<<"\nerror_budgets=100 all_checks_pass\n";
}
