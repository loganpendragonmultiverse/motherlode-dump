#include "Universe.h"
#include "../Source/Motherlode/Simulation/OpenSpaceAdapter.h"
#include "../Source/Motherlode/Simulation/PlanetSurface.h"
#include <cassert>
#include <iostream>
using namespace Motherlode;
int main(){
 int solutions=0;
 for(double eccentricity:{0.,.2,.8,.99,.9999,1.0001,1.2,2.,10.})for(double m:{-20.,-3.,-.01,0.,.01,3.,20.}){
  auto e=SolveEccentricAnomaly(m,eccentricity);assert(e);
  double expected=eccentricity<1?std::remainder(m,2*Pi):m;
  double actual=eccentricity<1?*e-eccentricity*std::sin(*e):eccentricity*std::sinh(*e)-*e;
  assert(std::abs(expected-actual)<1e-10);solutions++;
 }
 assert(!SolveEccentricAnomaly(1,1));assert(!SolveEccentricAnomaly(1,-1));
 auto pole=IcrsToGalactic(192.8595,27.1284,1);assert(pole&&std::abs(pole->Z-1)<1e-12);
 for(double ra:{0.,90.,192.,359.})for(double dec:{-80.,0.,60.}){
  auto gal=IcrsToGalactic(ra,dec,17.5);assert(gal);auto back=GalacticToIcrs(*gal);assert(back);
  assert(std::abs(std::remainder(back->X-ra,360))<1e-9&&std::abs(back->Y-dec)<1e-9&&std::abs(back->Z-17.5)<1e-10);
 }
 assert(!GalacticToIcrs({0,0,0}));assert(!IcrsToGalactic(0,91,1));
 assert(GalaxyDensityLY({0,0,0})==1);assert(GalaxyDensityLY({100000,0,0})==0);
 assert(GalaxyDensityLY({20000,0,0})>GalaxyDensityLY({20000,0,4000}));
 assert(MeiHash(713,-10,20,-30,4)==MeiHash(713,-10,20,-30,4));
 auto a=GenerateGalaxySector({3250,0,0}),b=GenerateGalaxySector({3250,0,0});assert(a.size()==b.size());
 for(size_t i=0;i<a.size();i++)assert(a[i].Id==b[i].Id);
 assert(GenerateGalaxySector({1000000,0,0}).empty());
 PlanetSurface surface(713),same(713),other(714);double variation=0,lo=1e9,hi=-1e9;
 for(int i=0;i<2000;i++){
  Vec3 d{std::cos(i*.31),std::sin(i*.31),std::cos(i*.17)};
  double h=surface.HeightMetres(d);assert(std::isfinite(h)&&std::abs(h)<5000);assert(h==same.HeightMetres(d));
  assert(std::abs(h-surface.HeightMetres({d.X*2,d.Y*2,d.Z*2}))<.01);
  variation+=std::abs(h-other.HeightMetres(d));lo=std::min(lo,h);hi=std::max(hi,h);
 }
 assert(variation>1000&&hi-lo>500);
 std::cout<<solutions<<" Orbiter anomaly residuals; OpenSpace coordinate fixtures/round trips; MEI density/determinism; 2000 FastNoise terrain samples passed.\n";
}
