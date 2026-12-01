// Exhaustive ideal 49-number model for candidate audit; no real 336 result is read.
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
using namespace std;
struct Case {string id;array<int,6> z;uint32_t s{},p{},t{};uint64_t all[4]{},slot[3]{},by_repeat[6][4]{};};
int main(){
  array<Case,4> cases{{
    {"NN01",{5,10,9,3,2,7}}, // sole proposed plan: 蛇 / 狗鷄 / 兔虎羊
    {"NN02",{10,5,9,3,2,7}}, // same six, dog singleton, internal comparator
    {"MM01",{6,10,5,3,1,2}}, // prior 335 actual display hypothetically held fixed
    {"NN03",{5,10,9,6,2,7}}  // internal comparator retaining 馬 in triple
  }};
  for(auto &c:cases){c.s=1u<<c.z[0];c.p=(1u<<c.z[1])|(1u<<c.z[2]);c.t=(1u<<c.z[3])|(1u<<c.z[4])|(1u<<c.z[5]);if(__builtin_popcount(c.s|c.p|c.t)!=6)return 2;}
  array<uint32_t,50> bit{};for(int n=1;n<=49;n++)bit[n]=1u<<((127-n)%12);
  const uint32_t previous=(1u<<0)|(1u<<2)|(1u<<7)|(1u<<9)|(1u<<10); // 335 normal six: 鼠虎羊鷄狗
  uint64_t total=0,den[6]{};
  for(int a=1;a<=44;a++)for(int b=a+1;b<=45;b++)for(int c=b+1;c<=46;c++)for(int d=c+1;d<=47;d++)for(int e=d+1;e<=48;e++)for(int f=e+1;f<=49;f++){
    uint32_t m=bit[a]|bit[b]|bit[c]|bit[d]|bit[e]|bit[f];int repeat=__builtin_popcount(m&previous);total++;den[repeat]++;
    for(auto &v:cases){bool s=(m&v.s)==v.s,p=(m&v.p)==v.p,t=(m&v.t)==v.t;int n=s+p+t;v.all[n]++;v.slot[0]+=s;v.slot[1]+=p;v.slot[2]+=t;v.by_repeat[repeat][n]++;}
  }
  if(total!=13983816||den[0]!=475020)return 3;
  cout<<"{\"status\":\"PASS_EXHAUSTIVE_IDEAL_49_MODEL\",\"total\":"<<total<<",\"repeat_denominators\":[";for(int k=0;k<6;k++){if(k)cout<<",";cout<<den[k];}cout<<"],\"target_336_result_used\":false,\"cases\":[";
  for(size_t i=0;i<cases.size();i++){auto &v=cases[i];if(i)cout<<",";cout<<"{\"id\":\""<<v.id<<"\",\"indices\":[";for(int j=0;j<6;j++){if(j)cout<<",";cout<<v.z[j];}cout<<"],\"complete_0_to_3\":[";for(int j=0;j<4;j++){if(j)cout<<",";cout<<v.all[j];}cout<<"],\"slot_counts\":[";for(int j=0;j<3;j++){if(j)cout<<",";cout<<v.slot[j];}cout<<"],\"by_repeat_count\":[";for(int k=0;k<6;k++){if(k)cout<<",";cout<<"[";for(int j=0;j<4;j++){if(j)cout<<",";cout<<v.by_repeat[k][j];}cout<<"]";}cout<<"]}";}
  cout<<"]}\n";
}
