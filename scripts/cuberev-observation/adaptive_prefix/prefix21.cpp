#define main decoder_main
#include "decoder.cpp"
#undef main
struct B{A a;int spent;};
vector<B> edge21(A obs,int sign){vector<B> out;auto add=[&](int spent){array<int,6> c{};for(int i=0;i<21;i++)c[obs[i]]++;vector<int> miss;for(int k=0;k<6;k++){if(c[k]>4)return;for(int j=c[k];j<4;j++)miss.push_back(k);}assert(miss.size()==3);do{for(int j=0;j<3;j++)obs[21+j]=miss[j];if(check(obs,E,2)==sign)out.push_back({obs,spent});}while(next_permutation(miss.begin(),miss.end()));};add(0);for(int i=0;i<21;i++){int old=obs[i];for(int c=0;c<6;c++)if(c!=old){obs[i]=c;add(1);}obs[i]=old;}return out;}
vector<B> child(const vector<B>&b,int q,int y){vector<B> out;for(auto x:b){x.spent+=x.a[q]!=y;if(x.spent<=1)out.push_back(x);}return out;}
bool win1(const vector<B>&b){if(b.size()<=1)return true;for(auto x:b)if(!x.spent)return false;for(int q=0;q<24;q++){int seen=0;bool ok=true;for(auto x:b){int bit=1<<x.a[q];if(seen&bit){ok=false;break;}seen|=bit;}if(ok)return true;}return false;}
bool win2(const vector<B>&b){if(b.size()<=1)return true;for(int q=0;q<24;q++){bool ok=true;for(int y=0;y<6;y++)if(!win1(child(b,q,y))){ok=false;break;}if(ok)return true;}return false;}
string fmt(const A&a,int n=24){string s;for(int i=0;i<n;i++)s+=colors[a[i]];return s;}
int main(){mt19937_64 rng(20261209);for(int k=0;k<1000;k++){auto s=sample(rng);int sign=check(s.e,E,2);for(int i=-1;i<21;i++){for(int y=0;y<6;y++){if(i<0&&y)continue;if(i>=0&&y==s.e[i])continue;A a=s.e;if(i>=0)a[i]=y;auto b=edge21(a,sign);assert(b.size());if(!win2(b)){cout<<"FAIL prefix21="<<fmt(a,21)<<" sign="<<sign<<" sample="<<k<<" actual_error_pos="<<i<<" candidates="<<b.size()<<"\n";for(auto x:b)cout<<fmt(x.a)<<" "<<x.spent<<"\n";for(int q=0;q<24;q++){int fail=-1;for(int y=0;y<6;y++)if(!win1(child(b,q,y))){fail=y;break;}assert(fail>=0);auto ch=child(b,q,fail);cout<<"query="<<q<<" adversary="<<colors[fail]<<" survivors="<<ch.size()<<"\n";}return 0;}}}}cout<<"No failure in search\n";}
