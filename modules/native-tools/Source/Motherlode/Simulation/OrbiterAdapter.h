#pragma once
// Adapted from Orbiter Elements::EccAnomaly (Martin Schweiger, MIT).
// Pinned original and license: Source/ThirdParty/Orbiter. Stateless; bounded
// convergence and validation added. This is orbital math, not Orbiter's engine.
#include "Terrain.h"
namespace Motherlode {
inline std::optional<double> SolveEccentricAnomaly(double mean,double eccentricity){
 if(!std::isfinite(mean)||!std::isfinite(eccentricity)||eccentricity<0||eccentricity==1)return {};
 const bool closed=eccentricity<1;
 const double m=closed?std::remainder(mean,2*Pi):mean;
 double e=closed?m:std::asinh(m/eccentricity);
 for(int i=0;i<96;i++){
  const double residual=closed?m-e+eccentricity*std::sin(e):m-eccentricity*std::sinh(e)+e;
  if(std::abs(residual)<=1e-13*std::max(1.0,std::abs(m)))return e;
  const double derivative=closed?1-eccentricity*std::cos(e):eccentricity*std::cosh(e)-1;
  if(!std::isfinite(residual)||!(derivative>0))return {};
  e+=std::clamp(residual/derivative,-1.0,1.0);
 }
 return {};
}
}
