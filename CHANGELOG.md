# Changelog

## 1.3.0 — 2026-12-30

### Choose a module or make a small offline map

- List nine standalone tools and export the selected module from a Git checkout with its repository dependencies and notices.
- Estimate resources for a region, generate an island and inspect the trail and hut in a local browser without a server.
- Resume an interrupted terrain build after verifying the saved cells and rows. The small preset uses 100 rows. Preview size is limited to 1024 rows.

The planet-integration download also includes the required native-tools headers. Use Python 3.10 or newer for the island walkthrough.

## 1.2.1 - 2026-12-16

- Update the underwater module to Three.js 0.187.0 and Vite 8.4.2. Refresh the module downloads and document the archived world.

## v1.2.0 — 2026-12-07

### Browser and Blender tools

I found two more pieces in the old browser project. One is the camera, rendering timer, and texture code. The other is a Blender script that builds a bench, a planter, and a street lamp. The Blender script saves an editable scene, a GLB, and the mesh data I used in the browser. You don't need the old maps or models to run it.

## v1.1.0 — 2026-12-07

### Import and integration tools

I saved the tools I used to bring building and bridge surfaces in from CityGML, check region packages, and read frame-time captures. This also gives you the short road-distance and travel-time helpers. If you're doing planet work, there's a seeded terrain sampler and a way to switch between equatorial and galactic coordinates.

## v1.0.0 — 2026-12-07

### Native tools

I wanted to be able to check a point on a planet without booting the whole game. The coordinate, terrain, and star-system code runs on its own in C++. I also kept the Python tool I used to turn GLB instances into individual objects or export the mesh and placement data separately.

## v0.3.0 — 2026-12-07

### Underwater habitats

The reef used to be one of the heavier things to build. The worker does that work in the background, and the motion code steers animals around the bottom and obstacles. The little inspector lets you pick a habitat and look at what came back. There's a smaller seeded example if you don't want to build a whole reef.

## v0.2.0 — 2026-12-07

### Browser Island

Pick a seed and try walking into the water, swimming, and flying back to land. The little island runs without a map download. I kept the movement, flight, and collision helpers separate so you can lift them out, and the Three.js terrain adapters are optional.

## v0.1.0 — 2026-12-07

### Geography tools

This is the code I used to turn map features into cells the game could load. It handles shapes that cross the date line, cleans up road and building data, and checks the files in a finished package. There's also a read-only estimate of how much space you can actually free when packages share files.
