# Browser Island

Start with the tiny explorer: run `python3 -m http.server 8000` in this directory and open http://localhost:8000. It generates an island from a seed: no map download, account, WebGL driver or build step. Click to place the marker, then walk from sand to water. It is a top-down test harness, not the original game's art or UI.

- **IslandField:** seeded height, slope, trail and tree-placement data; tree coordinates are available without a single tree model.
- **PlayerPhysics / PlayerFlight:** acceleration, jumping, coasting, swimming, bounds, double-tap flight and in-place landing. Call the motors with elapsed seconds and supply your own ground sampler.
- **CityCollision:** polygon footprints, trunk separation, vehicle probes. **sampleGrid:** triangle interpolation with nodata fallback.
- **Optional Three.js adapters:** IslandTerrain builds skirted mesh tiles and refines nearby tiles. ConformedSurface lays strips along a height function. Install `npm install` to import either adapter from a bundler. The explorer and standard tests use no packages.
- **Regression checks:** `npm test` (Node 18+). The movement and flight assertions are retained from the prototype; the island, synthetic two-by-two grid and collision checks are packaging fixtures.

## Where it came from

These are source extracts from Motherlode's browser Environment Test 0.18.0, not the compiled native game. The island field, flight, city collisions and conformed surface retain their original source. GeoField contributes only sampleGrid: the dataset loader, geographic places and coordinates are deliberately absent. PlayerPhysics keeps the original 3,200-metre default without importing the ocean runtime. IslandTerrain uses the original field above a flat synthetic seabed instead of mapped bathymetry. The demo and synthetic fixtures are new packaging examples. No Workshop, models, textures, vendor tree generator or production assets are included.

The original environment builds on [Living Deep at ae30cdd](https://github.com/emollick/abyssal-living-deep/tree/ae30cdd1746e0fda2f01ccd2a4dd4cee047169a4) and used [Sylva at 4a0c7ec](https://github.com/Token-Gremlin/realistic-forest/tree/4a0c7ec8c81dcc5c50dadf8ffae557b3878debb8) for tree geometry, not included here. Their original MIT notices are in licenses/. Three.js is a separately installed MIT dependency; none of its distribution is bundled.

For the optional Three.js adapters, install dependencies and run `node tools/three-test.mjs` as well.
