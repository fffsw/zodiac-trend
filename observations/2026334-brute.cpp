// Independent direct enumeration of all 49-choose-6 number sets.
// 333's six normal identities condition the sample; 334 outcomes are not queried or used.
#include <iostream>
#include <cstdint>
using namespace std;
struct Stats { uint64_t dist[4]{}, single=0, pair=0, triple=0, both=0; };
struct Case { const char* name; uint16_t s,p,t; };
int main(){
 uint16_t bit[50]{}; for(int n=1;n<=49;n++) bit[n]=uint16_t(1u<<((7-n+120)%12));
 constexpr uint16_t rat=1u<<0,ox=1u<<1,tiger=1u<<2,rabbit=1u<<3,dragon=1u<<4,snake=1u<<5,horse=1u<<6,sheep=1u<<7,monkey=1u<<8,chicken=1u<<9,dog=1u<<10,pig=1u<<11,prev=rat|ox|dragon|horse|dog|pig;
 Case cs[]={{"KK00",horse,uint16_t(dog|snake),uint16_t(dragon|rabbit|pig)},
 {"KK01",horse,uint16_t(dragon|sheep),uint16_t(chicken|tiger|snake)},
 {"KK02",horse,uint16_t(dragon|tiger),uint16_t(chicken|sheep|snake)},
 {"KK03",horse,uint16_t(sheep|snake),uint16_t(dragon|chicken|tiger)},
 {"KK07",chicken,uint16_t(dragon|sheep),uint16_t(horse|tiger|snake)},
 {"KK09",horse,uint16_t(dog|sheep),uint16_t(chicken|tiger|pig)},
 {"KK10",horse,uint16_t(dog|pig),uint16_t(chicken|sheep|tiger)},
 {"KK11",horse,uint16_t(ox|dog),uint16_t(chicken|tiger|snake)},
 {"KK17",horse,uint16_t(tiger|ox),uint16_t(tiger|chicken|sheep)}};
 constexpr int N=sizeof(cs)/sizeof(cs[0]);Stats all[N],conditional[N][7];uint64_t total=0;
 auto add=[](Stats&v,bool a,bool b,bool c){v.dist[int(a)+int(b)+int(c)]++;v.single+=a;v.pair+=b;v.triple+=c;v.both+=b&&c;};
 for(int a=1;a<=44;a++)for(int b=a+1;b<=45;b++)for(int c=b+1;c<=46;c++)for(int d=c+1;d<=47;d++)for(int e=d+1;e<=48;e++)for(int f=e+1;f<=49;f++){
  uint16_t m=bit[a]|bit[b]|bit[c]|bit[d]|bit[e]|bit[f];int k=__builtin_popcount((unsigned)(m&prev));
  for(int i=0;i<N;i++){bool s=(m&cs[i].s)==cs[i].s,p=(m&cs[i].p)==cs[i].p,t=(m&cs[i].t)==cs[i].t;add(all[i],s,p,t);add(conditional[i][k],s,p,t);}total++;
 }
 auto emit=[](const Stats&v){cout<<"{\"distribution\":["<<v.dist[0]<<","<<v.dist[1]<<","<<v.dist[2]<<","<<v.dist[3]<<"],\"single\":"<<v.single<<",\"pair\":"<<v.pair<<",\"triple\":"<<v.triple<<",\"pair_and_triple\":"<<v.both<<"}";};
 cout<<"{\"denominator\":"<<total<<",\"cases\":{";for(int i=0;i<N;i++){if(i)cout<<",";cout<<"\""<<cs[i].name<<"\":{"<<"\"overall\":";emit(all[i]);cout<<",\"conditional\":[";for(int k=0;k<=6;k++){if(k)cout<<",";emit(conditional[i][k]);}cout<<"]}";}cout<<"}}\n";
}
