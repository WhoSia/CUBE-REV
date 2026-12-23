#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
int hd(const string&a,const string&b){int n=0;for(size_t i=0;i<a.size();++i)n+=a[i]!=b[i];return n;}
uint32_t support(const string&a,const string&b){uint32_t m=0;for(size_t i=0;i<a.size();++i)if(a[i]!=b[i])m|=1u<<i;return m;}
int pc(uint32_t x){return __builtin_popcount(x);}
int main(){
 const vector<string> E={"UR","UF","UL","UB","DR","DF","DL","DB","FR","FL","BL","BR"};const string A="URFDLB";string base;for(auto&s:E)base+=s;
 vector<string> ball;auto gen=[&](auto&&self,int row,uint32_t used,int flip,int parity,string s,int d)->void{if(row==12){if(!flip&&!parity)ball.push_back(s);return;}for(int k=0;k<12;k++)if(!(used>>k&1))for(int o=0;o<2;o++){string t=E[k];if(o)swap(t[0],t[1]);int dd=d+(t[0]!=base[2*row])+(t[1]!=base[2*row+1]);if(dd<=4)self(self,row+1,used|(1u<<k),flip^o,parity^(pc(used>>(k+1))&1),s+t,dd);}};gen(gen,0,0,0,0,"",0);assert(!ball.empty());
 vector<string> reports{base};for(int i=0;i<24;i++)for(char a:A)if(a!=base[i]){string y=base;y[i]=a;reports.push_back(y);for(int j=i+1;j<24;j++)for(char b:A)if(b!=base[j]){string z=y;z[j]=b;reports.push_back(z);}}
 map<string,int> cases;long long weightChecks=0,pairs=0;int maxHigh=0,maxRadius2=0,nearReports=0;
 for(const auto&y:reports){vector<uint32_t> masks;uint32_t near=0;bool exact=false;for(const auto&x:ball){uint32_t d=support(x,y);int k=pc(d);if(k==0)exact=true;else if(k==1){assert(!near);near=d;}else if(k==2)masks.push_back(d);}maxRadius2=max(maxRadius2,(int)masks.size());sort(masks.begin(),masks.end());assert(adjacent_find(masks.begin(),masks.end())==masks.end());uint32_t high=0;string kind;
  if(exact){kind="legal";assert(!near&&masks.empty());}else{if(near){nearReports++;assert(masks.size()<=2);for(auto m:masks)assert(!(m&near));}
   int ids[12]={},flip=0,invalid=-1,dupa=-1,dupb=-1;for(int r=0;r<12;r++){ids[r]=-1;for(int k=0;k<12;k++)for(int o=0;o<2;o++){string t=E[k];if(o)swap(t[0],t[1]);if(t==y.substr(2*r,2)){ids[r]=k;flip^=o;}}if(ids[r]<0)invalid=r;for(int j=0;j<r;j++)if(ids[r]>=0&&ids[r]==ids[j])dupa=r,dupb=j;}
   if(invalid>=0){kind="invalid_row";high=3u<<(2*invalid);}else if(dupa>=0){kind="duplicate_label";high=(3u<<(2*dupa))|(3u<<(2*dupb));}else{int p=0;for(int i=0;i<12;i++)for(int j=i+1;j<12;j++)p^=ids[i]>ids[j];if(flip){kind="odd_flip";for(int i=0;i<12;i++)high|=1u<<(2*i);if(p)assert(masks.empty());else for(auto m:masks){bool same=false;for(int i=0;i<12;i++)same|=m==(3u<<(2*i));assert(same);}}else if(p){kind="opposite_sign";assert(!near);array<vector<int>,6> groups;for(int i=0;i<24;i++)groups[A.find(y[i^1])].push_back(i);for(int g=0;g<6;g++){assert(groups[g].size()==4);for(int j=0;j<(g==0?2:3);j++)high|=1u<<groups[g][j];}assert(masks.size()==36);for(auto m:masks){int a=__builtin_ctz(m),b=__builtin_ctz(m&(m-1));assert(y[a^1]==y[b^1]);}}else{kind="legal_no_near";assert(false);}}
  }
  cases[kind]++;maxHigh=max(maxHigh,pc(high));assert(pc(high)<=17);for(int e=1;e<=32;e++){int h=e+1,k=h/2;uint32_t use=h%2?high:0;int cost=24*k+pc(use);assert(cost<=12*h+5*(h%2));int alive=exact+(near!=0);for(auto m:masks){int d=2*k+pc(m&use);alive+=d<=e;weightChecks++;}assert(alive<=1);assert(3*k>=h);}
  pairs+=masks.size();
 }
 // General K_d phantom threshold, exact integer vectors in sorted order.
 long long cliqueVectors=0;int cliqueCases=0;
 for(int d=2;d<=8;d++)for(int h=1;h<=10;h++){int full=1000000,one=1000000;vector<int>w(d);auto visit=[&](auto&&self,int i,int lo,int sum)->void{if(i==d){int alive=0;for(int a=0;a<d;a++)for(int b=a+1;b<d;b++)alive+=w[a]+w[b]<h;if(!alive)full=min(full,sum);if(alive<=1)one=min(one,sum);cliqueVectors++;return;}for(int a=lo;a<=h;a++){w[i]=a;self(self,i+1,a,sum+a);}};visit(visit,0,0,0);int k=h/2,r=h%2;assert(full==h+(d-2)*((h+1)/2));assert(one==(d==2?0:d==3?h:d*k+(d-2)*r));cliqueCases++;}
 // A completed threshold block has one winner with h occurrences, other counts below h.
 long long blockChecks=0;for(int h=1;h<=16;h++)for(int a=0;a<h;a++)for(int b=0;b<h;b++)for(int c=0;c<h;c++){int counts[4]={h,a,b,c};int total=h+a+b+c;for(int trueColor=0;trueColor<4;trueColor++){int errors=total-counts[trueColor];int wrong=trueColor!=0;assert(errors>=h*wrong);assert(total<=h+errors-wrong);blockChecks++;}}
 cout<<"edge_ball="<<ball.size()<<"\nreports="<<reports.size()<<"\nradius_two_occurrences="<<pairs<<"\nmax_radius_two="<<maxRadius2<<"\nmax_high="<<maxHigh<<"\nweight_checks="<<weightChecks<<"\nnear_reports="<<nearReports<<"\nclique_cases="<<cliqueCases<<"\nclique_vectors="<<cliqueVectors<<"\nthreshold_block_checks="<<blockChecks<<"\n";for(auto [k,v]:cases)cout<<k<<"="<<v<<"\n";
}
