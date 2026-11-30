// Independent enumeration: 49 distinct codes choose six, assumed 2026 mapping.
// This is a hypothetical uniform model only; no 334 outcome is queried or used.
#include <cstdint>
#include <iostream>
using namespace std;
struct Stats { uint64_t dist[4]{},single=0,pair=0,triple=0,pair_and_triple=0; };
struct Case { const char* name; uint16_t single,pair,triple; };
int main(){
 uint16_t z[50]{};for(int n=1;n<=49;n++)z[n]=uint16_t(1u<<((7-n+120)%12));
 constexpr uint16_t rat=1u<<0,ox=1u<<1,tiger=1u<<2,rabbit=1u<<3,dragon=1u<<4,snake=1u<<5,horse=1u<<6,sheep=1u<<7,chicken=1u<<9,dog=1u<<10,pig=1u<<11,prev=rat|ox|dragon|horse|dog|pig;
 Case cs[]={
  {"LL00",horse,uint16_t(dog|snake),uint16_t(dragon|rabbit|pig)},
  {"LL01",horse,uint16_t(dog|snake),uint16_t(rabbit|rat|ox)},
  {"LL02",horse,uint16_t(snake|rabbit),uint16_t(dog|rat|ox)},
  {"LL03",horse,uint16_t(rat|ox),uint16_t(dog|snake|rabbit)},
  {"LL04",horse,uint16_t(dog|snake),uint16_t(dragon|rat|ox)},
  {"LL05",horse,uint16_t(dog|ox),uint16_t(dragon|rabbit|pig)},
  {"LL06",horse,uint16_t(dog|rat),uint16_t(dragon|rabbit|pig)},
  {"LL07",horse,uint16_t(dog|snake),uint16_t(dragon|rabbit|ox)},
  {"LL08",horse,uint16_t(dog|rat),uint16_t(dragon|rabbit|ox)},
  {"LL09",horse,uint16_t(dog|snake),uint16_t(dragon|ox|chicken)},
  {"LL10",horse,uint16_t(dragon|sheep),uint16_t(chicken|tiger|snake)},
  {"LL11",horse,uint16_t(dog|dragon),uint16_t(rat|ox|pig)},
  {"LL12",horse,uint16_t(snake|rat),uint16_t(dragon|rabbit|ox)},
  {"LL13",horse,uint16_t(snake|rabbit),uint16_t(dragon|rat|ox)}
 };
 constexpr int N=sizeof(cs)/sizeof(cs[0]); Stats all[N],conditional[N][7];uint64_t total=0;
 auto add=[](Stats&v,bool a,bool b,bool c){v.dist[int(a)+int(b)+int(c)]++;v.single+=a;v.pair+=b;v.triple+=c;v.pair_and_triple+=b&&c;};
 for(int a=1;a<=44;a++)for(int b=a+1;b<=45;b++)for(int c=b+1;c<=46;c++)for(int d=c+1;d<=47;d++)for(int e=d+1;e<=48;e++)for(int f=e+1;f<=49;f++){
  uint16_t m=z[a]|z[b]|z[c]|z[d]|z[e]|z[f];int k=__builtin_popcount((unsigned)(m&prev));
  for(int i=0;i<N;i++){
   bool s=(m&cs[i].single)==cs[i].single,p=(m&cs[i].pair)==cs[i].pair,t=(m&cs[i].triple)==cs[i].triple;
   add(all[i],s,p,t);add(conditional[i][k],s,p,t);
  }total++;
 }
 auto emit=[](const Stats&v){cout<<"{\"distribution\":["<<v.dist[0]<<","<<v.dist[1]<<","<<v.dist[2]<<","<<v.dist[3]<<"],\"single\":"<<v.single<<",\"pair\":"<<v.pair<<",\"triple\":"<<v.triple<<",\"pair_and_triple\":"<<v.pair_and_triple<<"}";};
 cout<<"{\"denominator\":"<<total<<",\"cases\":{";for(int i=0;i<N;i++){if(i)cout<<",";cout<<"\""<<cs[i].name<<"\":{\"overall\":";emit(all[i]);cout<<",\"conditional\":[";for(int k=0;k<=6;k++){if(k)cout<<",";emit(conditional[i][k]);}cout<<"]}";}cout<<"}}\n";
}
