// Independent 49-choose-6 enumeration. No historical records or target result are read.
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
using namespace std;
struct Case { string id; array<int,6> z; uint32_t s{},p{},t{}; uint64_t all[4]{}, conditional[4]{}, slot[3]{}, condslot[3]{}; };
int main(){
  array<Case,10> cases{{
    {"MM00",{6,10,5,3,0,1}}, {"MM01",{6,10,5,3,1,2}},
    {"MM02",{6,10,5,3,2,11}}, {"MM03",{6,10,5,3,1,11}},
    {"MM04",{6,10,5,0,1,2}}, {"MM05",{6,0,1,10,5,2}},
    {"MM06",{6,10,5,0,2,11}}, {"MM07",{6,10,5,3,1,4}},
    {"MM08",{6,3,1,10,5,2}}, {"MM09",{2,10,5,6,3,1}}
  }};
  for(auto &c: cases){c.s=1u<<c.z[0]; c.p=(1u<<c.z[1])|(1u<<c.z[2]); c.t=(1u<<c.z[3])|(1u<<c.z[4])|(1u<<c.z[5]); if(__builtin_popcount(c.s|c.p|c.t)!=6) return 2;}
  array<uint32_t,50> bit{}; for(int n=1;n<=49;n++) bit[n]=1u<<((127-n)%12);
  const uint32_t prior=(1u<<2)|(1u<<3)|(1u<<5)|(1u<<10)|(1u<<11); // 334 user-scenario normal signs
  uint64_t total=0, conditional_total=0;
  for(int a=1;a<=44;a++) for(int b=a+1;b<=45;b++) for(int d=b+1;d<=46;d++) for(int e=d+1;e<=47;e++) for(int f=e+1;f<=48;f++) for(int g=f+1;g<=49;g++) {
    uint32_t mask=bit[a]|bit[b]|bit[d]|bit[e]|bit[f]|bit[g];
    bool cond=(mask&prior)==0; total++; conditional_total+=cond;
    for(auto &c: cases){bool s=(mask&c.s)==c.s,p=(mask&c.p)==c.p,t=(mask&c.t)==c.t; int n=s+p+t; c.all[n]++; c.slot[0]+=s;c.slot[1]+=p;c.slot[2]+=t; if(cond){c.conditional[n]++;c.condslot[0]+=s;c.condslot[1]+=p;c.condslot[2]+=t;}}
  }
  if(total!=13983816 || conditional_total!=475020) return 3;
  cout<<"{\"status\":\"PASS_INDEPENDENT_NUMBER_COMBINATIONS\",\"total\":"<<total<<",\"zero_overlap_total\":"<<conditional_total<<",\"target_335_result_read\":false,\"cases\":[";
  for(size_t i=0;i<cases.size();i++){auto &c=cases[i]; if(i) cout<<",";cout<<"{\"id\":\""<<c.id<<"\",\"indices\":[";for(int j=0;j<6;j++){if(j)cout<<",";cout<<c.z[j];}cout<<"],\"complete_0_to_3\":[";for(int j=0;j<4;j++){if(j)cout<<",";cout<<c.all[j];}cout<<"],\"slot_counts\":[";for(int j=0;j<3;j++){if(j)cout<<",";cout<<c.slot[j];}cout<<"],\"conditional_0_to_3\":[";for(int j=0;j<4;j++){if(j)cout<<",";cout<<c.conditional[j];}cout<<"],\"conditional_slot_counts\":[";for(int j=0;j<3;j++){if(j)cout<<",";cout<<c.condslot[j];}cout<<"]}";}
  cout<<"]}\n";
}
