#pragma once
// Adapted from Motherlode's existing Environment Test 0.18 source.
// ABYSSAL / Living Deep MIT attribution is retained in SourceAssets/Licenses.
// Coordinates in this portable simulation layer are metres: east, up, south.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <vector>

namespace Motherlode {
inline constexpr double Pi=3.14159265358979323846;
inline double Smooth(double a,double b,double x){double t=std::clamp((x-a)/(b-a),0.0,1.0);return t*t*(3-2*t);}
inline uint32_t CellSeed(int32_t x,int32_t z,uint32_t seed=713,uint32_t salt=0){
 uint32_t h=(uint32_t(x)^0x9e3779b9u)*0x85ebca6bu ^ (uint32_t(z)^salt)*0xc2b2ae35u ^ seed;
 h=(h^(h>>16))*0x7feb352du;h=(h^(h>>15))*0x846ca68bu;return h^(h>>16);
}
inline double Noise(double x,double z,uint32_t seed){
 const int32_t ix=int32_t(std::floor(x)),iz=int32_t(std::floor(z));
 const double tx=Smooth(0,1,x-ix),tz=Smooth(0,1,z-iz);
 auto h=[&](int dx,int dz){return CellSeed(ix+dx,iz+dz,seed)/4294967295.0;};
 return (h(0,0)*(1-tx)+h(1,0)*tx)*(1-tz)+(h(0,1)*(1-tx)+h(1,1)*tx)*tz;
}
inline double IslandHeight(double x,double z,uint32_t seed=713){
 const double dx=x,dz=z-(500+670*1.45),phase=(seed%997)*.017;
 const double angle=std::atan2(dz,dx),r=std::hypot(dx,dz);
 const double coast=1+.055*std::sin(angle*5+phase)+.035*std::cos(angle*9-phase);
 const double t=r/(790*1.45*coast);if(t>=1)return -10000;
 const double rise=1-Smooth(.05,1,t);
 const double ridge=1+.23*std::sin(dx/1.45*.009+phase)*std::cos(dz/1.45*.007)+.12*std::cos(dx/1.45*.019+dz/1.45*.012);
 const double micro=(std::sin(dx*.065)*std::cos(dz*.071)+std::sin(dx*.021+dz*.034))*1.6;
 return -34+270*rise*rise*ridge+micro*Smooth(.03,.25,rise);
}
inline double OceanFloor(double x,double z,uint32_t seed=713,double relief=1,double habitatScale=1){
 if(!(habitatScale>0))return IslandHeight(x,z,seed);
 const double phase=(seed%997)*.003,along=-z;
 const double shelf=28+Smooth(-240,220,x)*6,shelfBreak=Smooth(20,190,along),trench=Smooth(190,670,along);
 const double depth=shelf*(1-shelfBreak)+90*shelfBreak+1344*trench;
 const double xx=x+140,zz=z-140;
 const double broad=std::sin(xx*.039+phase)*std::cos(zz*.036+phase*.5)*2;
 const double dunes=std::sin(xx*.105+std::sin(zz*.075+phase)*1.3)*.72;
 const double c=(xx-std::sin(zz*.055)*5)/10,channel=std::exp(-c*c);
 const double escarpment=std::sin(x*.043+std::sin(z*.026)*2.7+phase)*std::sin(z*.062+phase)*11*std::sin(trench*Pi);
 const double shoulder=Smooth(19,77,std::abs(x-std::sin(z*.006)*7))*std::sin(trench*Pi)*340;
 const double nearest=std::min({std::hypot(x+140,z-140),std::hypot(x-150,z-110),std::hypot(x,z+170),std::hypot(x,z+760)});
 const double nx=x/habitatScale,nz=z/habitatScale,weathering=Noise(nx/140,nz/180,seed+903);
 const double ridges=std::pow(std::max(0.0,std::sin(nx*.039+std::sin(nz*.013)*2+phase)),3);
 const double wider=((1-shelfBreak)*(ridges*(3+weathering*5)-weathering*1.4)+trench*(ridges*2.8+(weathering-.5)*5))*Smooth(95,155,nearest);
 const double floor=-depth+shoulder+(broad*(1+trench*.5)+dunes+escarpment-channel*1.5*(1-trench)+wider)*relief;
 return std::max(floor,IslandHeight(x,z,seed));
}
struct HeightGrid {
 double X0=0,Z0=0,X1=0,Z1=0,Scale=.5;
 uint32_t Nx=0,Nz=0;
 std::vector<int16_t> Values;
 bool Valid()const{return Nx>=2&&Nz>=2&&X1>X0&&Z1>Z0&&Values.size()==size_t(Nx)*Nz;}
 std::optional<double> Sample(double x,double z)const{
  if(!Valid()||!std::isfinite(x)||!std::isfinite(z)||x<X0||x>X1||z<Z0||z>Z1)return {};
  const double fx=std::min(Nx-1.000001,(x-X0)/(X1-X0)*(Nx-1));
  const double fz=std::min(Nz-1.000001,(z-Z0)/(Z1-Z0)*(Nz-1));
  const uint32_t ix=uint32_t(fx),iz=uint32_t(fz);const double u=fx-ix,v=fz-iz;
  const size_t a=size_t(iz)*Nx+ix;
  const double h0=Values[a]*Scale,h1=Values[a+1]*Scale,h2=Values[a+Nx]*Scale,h3=Values[a+Nx+1]*Scale;
  if(h0==-9999||h1==-9999||h2==-9999||h3==-9999)return {};
  return u+v<=1?h0+(h1-h0)*u+(h2-h0)*v:h3+(h2-h3)*(1-u)+(h1-h3)*(1-v);
 }
};
struct Vec3{double X=0,Y=0,Z=0;};
// Earth-centred frame and local tangent conversion are independent of the
// renderer. Terrain detail remains limited to the source geography coverage.
inline Vec3 GeodeticToECEF(double longitude,double latitude,double altitude){
 const double a=6378137.0,e2=6.69437999014e-3,lon=longitude*Pi/180,lat=latitude*Pi/180;
 const double n=a/std::sqrt(1-e2*std::sin(lat)*std::sin(lat));
 return {(n+altitude)*std::cos(lat)*std::cos(lon),(n+altitude)*std::cos(lat)*std::sin(lon),(n*(1-e2)+altitude)*std::sin(lat)};
}
}
