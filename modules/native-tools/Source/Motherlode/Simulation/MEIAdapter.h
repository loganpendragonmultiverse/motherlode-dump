#pragma once
// Selected C++ adaptations of MEI (MIT, copyright 2024); originals and license
// are in Source/ThirdParty/MEI. Milky-Way-like spiral profile and hashing only.
// This is not a real star catalog or the complete MEI engine. Coordinates are
// galactocentric LY, Z up; MEI's original Y-up convention is mapped explicitly.
#include "Terrain.h"
namespace Motherlode {
inline uint64_t MeiHash(uint64_t seed,int64_t x,int64_t y,int64_t z,uint64_t extra){
 uint64_t h=seed+uint64_t(x)*0x517cc1b727220a95ULL+uint64_t(y)*0x2545F4914F6CDD1DULL+uint64_t(z)*0x9E3779B97F4A7C15ULL+extra*0xCAFEBABEULL;
 h^=h>>33;h*=0xff51afd7ed558ccdULL;h^=h>>33;h*=0xc4ceb9fe1a85ec53ULL;return h^(h>>33);
}
inline double MeiSech2(double y,double height){double r=std::abs(y)/height;if(r>=10)return 0;double c=std::cosh(r);return 1/(c*c);}
inline double GalaxyDensityLY(Vec3 p){
 const double x=p.X,y=p.Z,z=p.Y,r=std::hypot(x,z);
 if(!std::isfinite(r)||!std::isfinite(y)||r>50000||std::abs(y)>5000)return 0;
 const double br=std::hypot(r,y/.4),bulge=br<8000?std::exp(-2*std::pow(br/4000,2)):0;
 const double bx=x*std::cos(.44)+z*std::sin(.44),bz=-x*std::sin(.44)+z*std::cos(.44);
 const double bar=r<22500?.8*std::exp(-bx*bx/(15000.*15000)-bz*bz/(5000.*5000)-y*y/(600.*600)):0;
 const double disk=std::exp(-r/10000)*(MeiSech2(y,300)+.15*MeiSech2(y,1000));
 double arms=.2;
 if(r<50000){
  const double emergence=Smooth(7500,18000,r),progress=std::clamp((r-15000)/35000,0.0,1.0);
  const double angle=(.8*2*Pi/std::log(50000./15000))*std::log(std::max(r,7500.0)/15000);
  const double spacing=2*Pi/4,relative=std::atan2(z,x)-.44-angle;
  const double wrapped=std::fmod(std::fmod(relative,spacing)+spacing,spacing),distance=std::abs(wrapped-spacing/2);
  const double boost=std::exp(-distance*distance/(2*.25*.25))*std::sqrt(1-progress)*4;
  arms=1-emergence+(.3+boost)*emergence;
 }
 const double haloRadius=std::hypot(r,y),halo=haloRadius<100000?.001*std::exp(-haloRadius/20000):0;
 const double weight=std::exp(-r/7500),density=std::min(1.0,std::min(1.0,bulge+bar)*weight+disk*arms*(1-weight*.7)+halo);
 return density<.0001?0:density;
}
}
