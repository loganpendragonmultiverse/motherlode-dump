#include "../Source/Motherlode/Simulation/PlanetFrame.h"
#include <cassert>
#include <iostream>
#include <limits>
using namespace Motherlode;
int main(){
 // Independent WGS84 landmarks, then round trips across poles, date line and orbit.
 auto equator=GeodeticToECEF(0,0,0);assert(std::abs(equator.X-6378137)<1e-8&&equator.Y==0&&equator.Z==0);
 auto north=ECEFToGeodetic({0,0,6356752.314245});assert(north&&north->Latitude==90&&std::abs(north->Altitude)<1e-5);
 size_t count=0;double worst=0;
 for(double lon:{-180.,-157.74,-90.,0.,90.,179.999})for(double lat:{-90.,-80.,-21.,0.,21.4,80.,90.})for(double h:{-1400.,0.,1000.,100000.,400000.,35786000.}){
  auto original=GeodeticToECEF(lon,lat,h);auto g=ECEFToGeodetic(original);assert(g);
  auto restored=GeodeticToECEF(g->Longitude,g->Latitude,g->Altitude);
  auto d=Subtract(original,restored);double error=std::sqrt(Dot(d,d));worst=std::max(worst,error);assert(error<1e-5);count++;
 }
 TangentFrame hawaii({-157.74,21.4,0});
 for(Vec3 local: {Vec3{0,0,0},Vec3{3000,-2500,-1400},Vec3{1,2,400000}}){
  auto delta=Subtract(local,hawaii.ToLocal(hawaii.ToECEF(local)));assert(std::sqrt(Dot(delta,delta))<1e-6);
 }
 // Rebasing changes local coordinates while preserving absolute physical position.
 auto absolute=hawaii.ToECEF({500,250,400000});auto geo=ECEFToGeodetic(absolute);assert(geo);
 TangentFrame orbital(*geo);auto nearOrigin=orbital.ToLocal(absolute);assert(std::sqrt(Dot(nearOrigin,nearOrigin))<1e-5);
 TangentFrame equatorial({0,0,0});auto east=equatorial.ToLocal({6378137,1,0});auto south=equatorial.ToLocal({6378137,0,-1});
 assert(east.X==1&&east.Y==0&&east.Z==0);assert(south.X==0&&south.Y==1&&south.Z==0);
 assert(!ECEFToGeodetic({0,0,0}));assert(!ECEFToGeodetic({std::numeric_limits<double>::quiet_NaN(),0,0}));
 std::cout<<count<<" geodetic round trips, axis conventions and origin rebasing passed; worst error "<<worst<<" m.\n";
}
