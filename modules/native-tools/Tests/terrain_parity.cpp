#include "../Source/Motherlode/Simulation/Terrain.h"
#include <fstream>
#include <iomanip>
#include <iostream>
int main(int argc,char**argv){
 if(argc!=2)return 2;std::ifstream in(argv[1]);if(!in)return 3;
 uint32_t seed;double x,z,island,floor,maxError=0;size_t n=0;
 while(in>>seed>>x>>z>>island>>floor){
  const double actual=Motherlode::OceanFloor(x,z,seed);
  const double error=std::max(std::abs(actual-floor),std::abs(Motherlode::IslandHeight(x,z,seed)-island));
  if(!std::isfinite(actual)||error>1e-8){std::cerr<<"Terrain mismatch "<<seed<<" "<<x<<" "<<z<<" "<<error<<"\n";return 4;}
  maxError=std::max(maxError,error);n++;
 }
 if(n<8000)return 5;
 Motherlode::HeightGrid g{0,0,1,1,.5,2,2,{0,2,4,6}};
 if(!g.Valid()||std::abs(*g.Sample(.25,.25)-.75)>1e-9||g.Sample(-1,0))return 6;
 g.Values.clear();if(g.Sample(0,0))return 7;
 const auto p=Motherlode::GeodeticToECEF(0,0,100000);
 if(std::abs(p.X-6478137)>1e-6||std::abs(p.Y)>1e-6||std::abs(p.Z)>1e-6)return 8;
 std::cout<<n<<" legacy terrain samples match; max error="<<std::setprecision(12)<<maxError<<" m. Grid bounds and Earth coordinate checks passed.\n";
}
