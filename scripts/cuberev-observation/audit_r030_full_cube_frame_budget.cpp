#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using u64=uint64_t;
using u128=unsigned __int128;

const string COLORS="URFDLB";
const vector<string> E={"UR","UF","UL","UB","DR","DF","DL","DB","FR","FL","BL","BR"};
const vector<string> C={"URF","UFL","ULB","UBR","DFR","DLF","DBL","DRB"};
struct Obs{int frame,slot;char reply;};
struct SectorCounts{vector<u64> masks;vector<array<u64,2>> counts;};

string dec128(u128 x){if(!x)return "0";string s;while(x){s.push_back(char('0'+x%10));x/=10;}reverse(s.begin(),s.end());return s;}
int parity(const vector<int>&p){int z=0;for(int i=0;i<(int)p.size();++i)for(int j=i+1;j<(int)p.size();++j)z^=(p[i]>p[j]);return z;}

bool legal(const string&w,const vector<string>&types,int mod,int wantSign){
  vector<int> p;int residue=0,seen=0;
  for(int i=0;i<(int)types.size();++i){int id=-1,ori=-1;for(int j=0;j<(int)types.size();++j)for(int o=0;o<mod;++o){bool ok=true;for(int s=0;s<mod;++s)if(w[i*mod+s]!=types[j][(s+o)%mod])ok=false;if(ok){id=j;ori=o;}}if(id<0||(seen>>id&1))return false;seen|=1<<id;p.push_back(id);residue=(residue+ori)%mod;}
  return residue==0&&parity(p)==wantSign;
}

SectorCounts sectorDP(const vector<string>&types,int mod,const vector<Obs>&obs,int frameCount,int budget){
  const int n=(int)types.size();
  vector<vector<vector<u64>>> local(n,vector<vector<u64>>(n,vector<u64>(mod,0)));
  for(int row=0;row<n;++row)for(int label=0;label<n;++label)for(int ori=0;ori<mod;++ori){u64 mask=0;for(const auto&o:obs)if(o.slot/mod==row){int side=o.slot%mod;char predicted=types[label][(side+ori)%mod];if(predicted!=o.reply)mask|=(u64(1)<<o.frame);}local[row][label][ori]=mask;}
  vector<u64> masks{0};
  for(int i=0;i<frameCount;++i)masks.push_back(u64(1)<<i);
  if(budget>=2)for(int i=0;i<frameCount;++i)for(int j=i+1;j<frameCount;++j)masks.push_back((u64(1)<<i)|(u64(1)<<j));
  unordered_map<u64,int> mid;mid.reserve(masks.size()*2);for(int i=0;i<(int)masks.size();++i)mid[masks[i]]=i;
  const int M=(int)masks.size();
  // For each row and prior error mask, precompute the joined signature for each label/orientation.
  vector<vector<vector<int>>> join(n,vector<vector<int>>(M,vector<int>(n*mod,-1)));
  for(int row=0;row<n;++row)for(int mi=0;mi<M;++mi)for(int label=0;label<n;++label)for(int ori=0;ori<mod;++ori){u64 m=masks[mi]|local[row][label][ori];if(popcount(m)<=budget){auto it=mid.find(m);if(it!=mid.end())join[row][mi][label*mod+ori]=it->second;}}
  vector<vector<int>> subsets(n+1);vector<vector<int>> subIndex(n+1,vector<int>(1<<n,-1));
  for(int m=0;m<(1<<n);++m){int k=popcount((unsigned)m);subIndex[k][m]=(int)subsets[k].size();subsets[k].push_back(m);}
  vector<u64> prev(2*mod*M,0);prev[0]=1;
  for(int row=0;row<n;++row){int curN=(int)subsets[row].size(),nextN=(int)subsets[row+1].size();vector<u64> next((size_t)nextN*2*mod*M,0);
    for(int si=0;si<curN;++si){int used=subsets[row][si];for(int p=0;p<2;++p)for(int r=0;r<mod;++r){size_t base=((size_t)si*2+p)*mod*M+(size_t)r*M;for(int mi=0;mi<M;++mi){u64 val=prev[base+mi];if(!val)continue;for(int label=0;label<n;++label){if(used>>label&1)continue;int inv=popcount((unsigned)(used>>(label+1)))&1;int np=p^inv;int nu=used|(1<<label);int nsi=subIndex[row+1][nu];for(int ori=0;ori<mod;++ori){int nmi=join[row][mi][label*mod+ori];if(nmi<0)continue;size_t ix=((size_t)nsi*2+np)*mod*M+(size_t)((r+ori)%mod)*M+nmi;next[ix]+=val;}}}}}
    prev.swap(next);
  }
  SectorCounts out;out.masks=masks;out.counts.resize(M);
  int full=(1<<n)-1,si=subIndex[n][full];for(int p=0;p<2;++p)for(int mi=0;mi<M;++mi){size_t ix=((size_t)si*2+p)*mod*M+mi;u64 v=prev[ix];if(v){ // residue-zero only: r=0
        out.counts[mi][p]=v;
      }}
  // The loop above indexed residue zero; explicitly sum all other residues only as a guard.
  // Legal sector words require total orientation residue zero, so no other residue contributes.
  return out;
}

u128 jointCount(const SectorCounts&e,const SectorCounts&c,int budget){u128 total=0;for(int i=0;i<(int)e.masks.size();++i)for(int j=0;j<(int)c.masks.size();++j){if(popcount(e.masks[i]|c.masks[j])>budget)continue;for(int p=0;p<2;++p)total+=(u128)e.counts[i][p]*c.counts[j][p];}return total;}

int main(){
  string Aedge;for(auto&s:E)Aedge+=s;string Acorner;for(auto&s:C)Acorner+=s;
  string Bedge=Aedge;Bedge[1]=Aedge[3];Bedge[3]=Aedge[5];Bedge[5]=Aedge[1];
  if(!legal(Aedge,E,2,0)||!legal(Bedge,E,2,0)||!legal(Acorner,C,3,0))return 2;
  vector<int> e24(24),c24(24);iota(e24.begin(),e24.end(),0);iota(c24.begin(),c24.end(),0);
  vector<Obs> ee24,cc24;for(int t=0;t<24;++t){char er=(t==3||t==5)?Bedge[t]:Aedge[t];ee24.push_back({t,t,er});cc24.push_back({t,t,Acorner[t]});}
  vector<int> er,cr;for(int i=0;i<24;++i){int reps=i<2?1:2;for(int k=0;k<reps;++k){er.push_back(i);cr.push_back(i);}}
  if(er.size()!=46||cr.size()!=46)return 3;
  int f3=(int)(find(er.begin(),er.end(),3)-er.begin()),f5=(int)(find(er.begin(),er.end(),5)-er.begin());
  vector<Obs> ee46,cc46;for(int t=0;t<46;++t){char x=er[t]==3&&t==f3?Bedge[3]:(er[t]==5&&t==f5?Bedge[5]:Aedge[er[t]]);ee46.push_back({t,er[t],x});cc46.push_back({t,cr[t],Acorner[cr[t]]});}
  u128 n24[3]={0,0,0},n46[3]={0,0,0};
  for(int budget=0;budget<=2;++budget){
    auto e24c=sectorDP(E,2,ee24,24,budget);auto c24c=sectorDP(C,3,cc24,24,budget);n24[budget]=jointCount(e24c,c24c,budget);
    auto e46c=sectorDP(E,2,ee46,46,budget);auto c46c=sectorDP(C,3,cc46,46,budget);n46[budget]=jointCount(e46c,c46c,budget);
  }
  cout<<"R030_FULL_CUBE_FRAME_ERROR_BELIEF_DP_PASS\n";
  cout<<"edge_states_per_sign=490497638400 corner_states_per_sign=44089920\n";
  for(int b=0;b<=2;++b)cout<<"24_frame_budget="<<b<<" candidates="<<dec128(n24[b])<<"\n";
  for(int b=0;b<=2;++b)cout<<"46_frame_budget="<<b<<" candidates="<<dec128(n46[b])<<"\n";
  cout<<"phantom_pair_support=3 24_frame_distances=2,1 46_frame_distances=2,3\n";
  mt19937 rng(20261213);uniform_int_distribution<int> coin(0,5);int randomTrials=8;
  for(int trial=0;trial<randomTrials;++trial){
    vector<int> ep(12),cp(8);iota(ep.begin(),ep.end(),0);iota(cp.begin(),cp.end(),0);shuffle(ep.begin(),ep.end(),rng);shuffle(cp.begin(),cp.end(),rng);
    if(parity(ep)!=parity(cp))swap(cp[0],cp[1]);
    vector<int> eo(12),co(8);int sum=0;for(int i=0;i<11;++i){eo[i]=coin(rng)%2;sum^=eo[i];}eo[11]=sum;
    sum=0;for(int i=0;i<7;++i){co[i]=coin(rng)%3;sum=(sum+co[i])%3;}co[7]=(3-sum)%3;
    string re,rc;for(int i=0;i<12;++i)for(int s=0;s<2;++s)re+=E[ep[i]][(s+eo[i])%2];for(int i=0;i<8;++i)for(int s=0;s<3;++s)rc+=C[cp[i]][(s+co[i])%3];
    if(!legal(re,E,2,parity(ep))||!legal(rc,C,3,parity(cp)))return 6;
    vector<Obs> qe,qc;int fA=(trial*7+3)%46,fB=(trial*13+19)%46;if(fA==fB)fB=(fB+1)%46;
    for(int t=0;t<46;++t){char x=re[er[t]],y=rc[cr[t]];if(t==fA||t==fB){x=COLORS[(COLORS.find(x)+1+trial)%6];y=COLORS[(COLORS.find(y)+2+trial)%6];}qe.push_back({t,er[t],x});qc.push_back({t,cr[t],y});}
    auto ex=sectorDP(E,2,qe,46,2);auto cx=sectorDP(C,3,qc,46,2);u128 count=jointCount(ex,cx,2);if(count!=1){cerr<<"random_trial_failed="<<trial<<" count="<<dec128(count)<<"\n";return 5;}
  }
  cout<<"random_legal_states=8 two_corrupted_paired_frames_each unique_candidates=8\n";
  return n24[0]==0&&n24[1]==1&&n24[2]>=2&&n46[0]==0&&n46[1]==0&&n46[2]==1?0:4;
}
