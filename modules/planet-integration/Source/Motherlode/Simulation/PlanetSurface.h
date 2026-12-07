#pragma once
#include "Terrain.h"
#include "../../ThirdParty/FastNoiseLite/FastNoiseLite.h"
namespace Motherlode {
// Sample a unit direction, not cube-face UVs, so shared edges sample the same
// continuous field. This supplies heights; renderer LOD/collision is separate.
class PlanetSurface {
 FastNoiseLite Noise;
public:
 explicit PlanetSurface(int seed):Noise(seed){Noise.SetNoiseType(FastNoiseLite::NoiseType_OpenSimplex2);Noise.SetFractalType(FastNoiseLite::FractalType_FBm);Noise.SetFractalOctaves(5);Noise.SetFrequency(2.5f);}
 double HeightMetres(Vec3 direction)const{
  const double length=std::hypot(direction.X,direction.Y,direction.Z);
  if(!std::isfinite(length)||length<=0)return 0;
  return double(Noise.GetNoise(float(direction.X/length),float(direction.Y/length),float(direction.Z/length)))*3200;
 }
};
}
