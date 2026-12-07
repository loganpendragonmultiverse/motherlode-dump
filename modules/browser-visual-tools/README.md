# Browser Visual Tools

Six utility extracts from Motherlode's browser Environment Test 0.18.0. Install with `npm install` and check the package with `npm test`.

- CinematicCamera: shot framing, procedural handheld motion, focus and a browser free-fly override.
- GpuProfiler: asynchronous WebGL2 timer queries with a CPU command-submission fallback, not a GPU reading when queries are unavailable.
- ProceduralTextures, FullScreenPass and NoiseGLSL: shader-based texture baking, fullscreen rendering, render targets and reusable noise.
- VehicleCatalog: a small fictional catalog and pure functions to parse a save value and buy vehicles. No storage or real save is bundled.

The smoke checks imports and CPU behavior, not live browser input, WebGL shader compilation or GPU timer results. Use the graphics modules with a Three.js WebGL2 renderer. No compiled game, real terrain, art or player data is included.

## Provenance

The browser prototype was based on [Living Deep at ae30cdd1746e0fda2f01ccd2a4dd4cee047169a4](https://github.com/emollick/abyssal-living-deep/tree/ae30cdd1746e0fda2f01ccd2a4dd4cee047169a4). The original MIT notice is retained in LICENSE. The five camera, profiler and graphics files were copied from the local prototype's corresponding src paths; this pin identifies the prototype's upstream ancestry, not a claim that every file is identical upstream. VehicleCatalog is extracted from the prototype's geo layer with one fictional vehicle display name generalized. Three.js is installed separately and not redistributed here.
