# Road distance and travel time
A small C++ utility from Motherlode for checking whether a road prototype preserves physical scale. Use `SurfaceDistanceMetres` with latitude and longitude in decimal degrees, or `TravelSeconds` with metres and metres per second. The distance assumes a spherical Earth and follows the short great-circle arc. It is not turn-by-turn routing, surveyed road distance or an ellipsoidal geodesic. Travel time assumes constant speed and returns -1 for a negative distance or a nonpositive speed.

The original project header is `Source/Motherlode/Simulation/GeographicScale.h`. The standalone test ports its applicable Unreal road-scale assertions and adds edge cases. It uses no data, art, or engine headers. Build and run from this directory:

```sh
c++ -std=c++17 geographic_scale_test.cpp -o /path/to/build/geographic_scale_test
/path/to/build/geographic_scale_test
```
