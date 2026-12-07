#pragma once
// Original renderer-independent WGS84 coordinate utilities. All distances are metres.
// Unreal receives only local east/south/up offsets, converted to centimetres.
#include "Terrain.h"

namespace Motherlode {
inline Vec3 Add(Vec3 a,Vec3 b){return {a.X+b.X,a.Y+b.Y,a.Z+b.Z};}
inline Vec3 Subtract(Vec3 a,Vec3 b){return {a.X-b.X,a.Y-b.Y,a.Z-b.Z};}
inline Vec3 Scale(Vec3 a,double s){return {a.X*s,a.Y*s,a.Z*s};}
inline double Dot(Vec3 a,Vec3 b){return a.X*b.X+a.Y*b.Y+a.Z*b.Z;}
inline bool Finite(Vec3 a){return std::isfinite(a.X)&&std::isfinite(a.Y)&&std::isfinite(a.Z);}
struct Geodetic {double Longitude=0,Latitude=0,Altitude=0;};
inline std::optional<Geodetic> ECEFToGeodetic(Vec3 p){
 if(!Finite(p))return {};
 constexpr double a=6378137.0,e2=6.69437999014e-3;
 const double b=a*std::sqrt(1-e2),r=std::hypot(p.X,p.Y);
 // The centre has no unique surface normal or geodetic latitude.
 if(r<1e-9&&std::abs(p.Z)<1e-9)return {};
 if(r<1e-9)return Geodetic{0,std::copysign(90.0,p.Z),std::abs(p.Z)-b};
 double latitude=std::atan2(p.Z,r*(1-e2));
 for(int i=0;i<20;i++){
  const double s=std::sin(latitude),n=a/std::sqrt(1-e2*s*s);
  const double next=std::atan2(p.Z+e2*n*s,r);
  if(std::abs(next-latitude)<1e-15){latitude=next;break;}
  latitude=next;
 }
 const double s=std::sin(latitude),c=std::cos(latitude),n=a/std::sqrt(1-e2*s*s);
 const double altitude=std::abs(c)>.5?r/c-n:p.Z/s-n*(1-e2);
 return Geodetic{std::atan2(p.Y,p.X)*180/Pi,latitude*180/Pi,altitude};
}
class TangentFrame {
 Vec3 Origin,East,South,Up;
public:
 explicit TangentFrame(Geodetic g){
  if(!std::isfinite(g.Longitude)||!std::isfinite(g.Latitude)||!std::isfinite(g.Altitude)||std::abs(g.Latitude)>90)
   throw std::invalid_argument("Invalid tangent frame origin");
  const double lon=g.Longitude*Pi/180,lat=g.Latitude*Pi/180;
  Origin=GeodeticToECEF(g.Longitude,g.Latitude,g.Altitude);
  East={-std::sin(lon),std::cos(lon),0};
  South={std::sin(lat)*std::cos(lon),std::sin(lat)*std::sin(lon),-std::cos(lat)};
  Up={std::cos(lat)*std::cos(lon),std::cos(lat)*std::sin(lon),std::sin(lat)};
 }
 Vec3 ToLocal(Vec3 ecef)const{auto d=Subtract(ecef,Origin);return {Dot(d,East),Dot(d,South),Dot(d,Up)};}
 Vec3 ToECEF(Vec3 local)const{return Add(Origin,Add(Scale(East,local.X),Add(Scale(South,local.Y),Scale(Up,local.Z))));}
};
}
