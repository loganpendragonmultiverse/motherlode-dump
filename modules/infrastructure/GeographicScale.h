#pragma once
#include <cmath>
#include <algorithm>
namespace Motherlode {
constexpr double EarthMetres=6371000.;
inline double SurfaceDistanceMetres(double LatA,double LonA,double LatB,double LonB){
 constexpr double Rad=3.14159265358979323846/180.;
 const double A=(LatB-LatA)*Rad*.5,B=(LonB-LonA)*Rad*.5;
 const double H=std::sin(A)*std::sin(A)+std::cos(LatA*Rad)*std::cos(LatB*Rad)*std::sin(B)*std::sin(B);
 return 2*EarthMetres*std::asin(std::sqrt(std::clamp(H,0.,1.)));
}
inline double TravelSeconds(double Metres,double MetresPerSecond){return Metres>=0&&MetresPerSecond>0?Metres/MetresPerSecond:-1.;}
}
