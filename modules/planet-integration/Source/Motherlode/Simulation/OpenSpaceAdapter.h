#pragma once
// Adapted from OpenSpace coordinateconversion.cpp, MIT (c) 2014-2026.
// Source/ThirdParty/OpenSpace retains the original and complete license.
// Replaces GLM with Vec3, adds input guards, clamps roundoff, normalizes RA.
#include "Terrain.h"
namespace Motherlode {
inline std::optional<Vec3> IcrsToGalactic(double ra,double dec,double distance){
 if(!std::isfinite(ra)||!std::isfinite(dec)||!std::isfinite(distance)||std::abs(dec)>90||distance<0)return {};
 const double a=ra*Pi/180,d=dec*Pi/180,A=192.8595*Pi/180,D=27.1284*Pi/180,L=122.9320*Pi/180;
 const double l=L-std::atan2(std::cos(d)*std::sin(a-A),std::sin(d)*std::cos(D)-std::cos(d)*std::sin(D)*std::cos(a-A));
 const double b=std::asin(std::clamp(std::sin(d)*std::sin(D)+std::cos(d)*std::cos(D)*std::cos(a-A),-1.0,1.0));
 return Vec3{distance*std::cos(b)*std::cos(l),distance*std::cos(b)*std::sin(l),distance*std::sin(b)};
}
// Result X=RA degrees, Y=declination degrees, Z=distance in the input unit.
inline std::optional<Vec3> GalacticToIcrs(Vec3 p){
 const double distance=std::hypot(p.X,p.Y,p.Z);if(!std::isfinite(distance)||distance<=0)return {};
 const double A=192.8595*Pi/180,D=27.1284*Pi/180,L=122.9320*Pi/180;
 const double l=std::atan2(p.Y,p.X),b=std::asin(std::clamp(p.Z/distance,-1.0,1.0));
 const double a=std::atan2(std::cos(b)*std::sin(L-l),std::sin(b)*std::cos(D)-std::cos(b)*std::sin(D)*std::cos(L-l))+A;
 const double d=std::asin(std::clamp(std::sin(b)*std::sin(D)+std::cos(b)*std::cos(D)*std::cos(L-l),-1.0,1.0));
 return Vec3{std::fmod(a*180/Pi+360,360),d*180/Pi,distance};
}
}
