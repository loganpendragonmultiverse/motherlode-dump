#include "GeographicScale.h"
#include <cassert>
#include <cmath>
#include <iostream>
int main() {
    using namespace Motherlode;
    assert(std::abs(SurfaceDistanceMetres(0,0,0,1)-111194.92664)<.01);
    assert(SurfaceDistanceMetres(0,179.9,0,-179.9)<23000);
    assert(SurfaceDistanceMetres(42,0,42,0)==0);
    assert(std::abs(SurfaceDistanceMetres(0,0,0,180)-std::acos(-1)*EarthMetres)<.01);
    assert(std::abs(TravelSeconds(200000,100/3.6)-7200)<1e-9);
    assert(TravelSeconds(100,0)==-1);
    assert(TravelSeconds(-100,1)==-1);
    std::cout << "PASS: distance, dateline, antipodes and travel time\n";
}
