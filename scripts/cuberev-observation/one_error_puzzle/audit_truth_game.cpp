#include <array>
#include <algorithm>
#include <iostream>
#include <vector>
#include <set>
#include <map>
using S=std::array<int,9>;
struct C{const S* s; int e;};
int color(int i){return (i/3+i%3)%2;}
bool legal(const S&s){int p=0,b=0; for(int i=0;i<9;i++){if(s[i]==0)b=i;for(int j=i+1;j<9;j++)p^=(s[i]>s[j]);}return p==color(b);}
std::vector<C> child(const std::vector<C>&b,int q,int y){std::vector<C>ch;for(auto c:b){int e=c.e+((*c.s)[q]!=y);if(e<=1)ch.push_back({c.s,e});}return ch;}
bool last(const std::vector<C>&b){if(b.size()<=1)return true;for(auto c:b)if(!c.e)return false;for(int q=0;q<9;q++){int mask=0;bool ok=true;for(auto c:b){int bit=1<<(*c.s)[q];if(mask&bit){ok=false;break;}mask|=bit;}if(ok)return true;}return false;}
long long calls[10]{};
bool solve(const std::vector<C>&b,int rem,int used,bool fresh){calls[rem]++;if(b.size()<=1)return true;if(rem==1)return last(b);if(rem==0)return false;for(int q=0;q<9;q++){if(fresh&&rem>2&&(used>>q&1))continue;bool good=true; // true replies first to reject difficult branches early
int cnt[9]{};for(auto c:b)cnt[(*c.s)[q]]+=c.e?1:10;std::array<int,9>ys{0,1,2,3,4,5,6,7,8};std::sort(ys.begin(),ys.end(),[&](int a,int z){return cnt[a]>cnt[z];});for(int y:ys){auto ch=child(b,q,y);if(!solve(ch,rem-1,used|(1<<q),fresh)){good=false;break;}}if(good)return true;}return false;}
void patterns(std::vector<std::vector<int>>&out,std::vector<int>&p,int i,int next){if(i==(int)p.size()){std::set<int>d(p.begin(),p.end());if(d.size()+1<p.size())return;out.push_back(p);if(next==8){auto t=p;for(int&x:t){if(x==1)x=2;else if(x==2)x=1;}out.push_back(t);}return;}for(int x=0;x<=next;x++){if(x>8)continue;p[i]=x;patterns(out,p,i+1,next+(x==next));}}

std::vector<S> states;
std::map<std::array<int,3>,bool> memo;
bool truth_game(int a,int b,int bc){ // a majority queried, b minority; bc=-1 if blank not yet returned
 std::array<int,3> key{a,b,bc};if(memo.count(key))return memo[key];
 if(a+b==5){std::vector<int>qs;for(int c=0;c<2;c++){int n=c?b:a;for(int i=0;i<9&&n;i++)if(color(i)==c){qs.push_back(i);n--;}}
 std::vector<int>h;int label=1;bool used=false;int mask=0;for(int q:qs){mask|=1<<q;if(!used&&color(q)==bc){h.push_back(0);used=true;}else h.push_back(label++);}
 std::vector<C>B;for(auto&x:states){int e=0;for(int i=0;i<5&&e<=1;i++)e+=(x[qs[i]]!=h[i]);if(e<=1)B.push_back({&x,e});}bool w=solve(B,4,mask,false);std::cout<<"leaf "<<a<<","<<b<<","<<bc<<" pool "<<B.size()<<" win "<<w<<"\n";return memo[key]=w;}
 bool w=false;for(int c=0;c<2;c++){if((c==0&&a==5)||(c==1&&b==4))continue;int na=a+(c==0),nb=b+(c==1);bool ok=truth_game(na,nb,bc);if(bc==-1)ok=truth_game(na,nb,c)&&ok;if(ok)w=true;}std::cout<<"node "<<a<<","<<b<<","<<bc<<" win "<<w<<"\n";return memo[key]=w;
}
int main(){S s{0,1,2,3,4,5,6,7,8};do{if(legal(s))states.push_back(s);}while(std::next_permutation(s.begin(),s.end()));bool w=truth_game(0,0,-1);std::cout<<"root "<<w<<" states "<<states.size()<<" classes "<<memo.size()<<"\n";return 0;}
