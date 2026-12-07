# Planet integration
Two extensions to the sibling native-tools module: sample continuous seeded terrain heights by direction, and convert between equatorial ICRS and galactic coordinates. Neither loads a real star catalog or provides a terrain renderer, collision, or navigation. Supply nonzero directions to the terrain sampler.

The project PlanetSurface wrapper depends on the bundled FastNoiseLite MIT header. OpenSpaceAdapter is an MIT-licensed adaptation; both complete additional licenses are under Source/ThirdParty. Existing Motherlode source paths are preserved. The existing integration test points to the previously published native-tools headers rather than duplicating those assets or licenses.

From this directory, with the sibling native-tools present:

```sh
c++ -std=c++17 -O2 -fwrapv -I../native-tools/Source/Motherlode/Simulation Tests/integration_core_test.cpp -o /path/to/build/planet-test
/path/to/build/planet-test
```

The vendor noise hash uses signed wrapping arithmetic; the GCC/Clang build explicitly enables it.
