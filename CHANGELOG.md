# Changelog

## v1.1.0 — 2026-12-07

### Import and Integration Tools

One more pass through the native project turned up some smaller tools worth keeping: a CityGML surface importer, a region-package verifier, a CSV frame-time summary, and a helper for road distance and travel time. This release also adds continuous seeded terrain sampling and equatorial/galactic coordinate conversion. The planet integration download includes its native-tools dependency. All examples use synthetic data.

## v1.0.0 — 2026-12-07

### Native Tools

I pulled the parts of the native build that run without Unreal into this release: planetary coordinate conversion, procedural terrain and height sampling, repeatable star systems, and the GLB tool for expanding instances or exporting a mesh library and placements. The module includes the original regression tests and the MIT notices for the upstream adapters it uses. The full download includes the geography, browser island, and underwater releases too.

## v0.3.0 — 2026-12-07

### Underwater Habitats

This one is the underwater system. The worker builds the reef off the main browser thread, and the animal motion code checks the floor and obstacles. I included a small habitat inspector, a seeded command-line example, and the original worker and animal simulations. The inspector is for seeing the generated geometry, not a port of the full game.

## v0.2.0 — 2026-12-07

### Browser Island

I pulled the island sampler, explorer movement, flight, and collision helpers out of the old browser prototype. The small top-down demo runs from a static server without downloading maps or models. Optional Three.js adapters build terrain tiles and strips. The movement tests and upstream notices are included.

## v0.1.0 — 2026-12-07

### Geography Tools

The first Motherlode Dump release pulls out the geography code I used to build and check map cells. It includes:

- Geometry normalization and tile membership, including wraparound at the antimeridian.
- Road and building metadata helpers.
- Offline package creation and verification using content hashes.
- Read-only storage pressure planning that accounts for files shared between packages.
- Small synthetic fixtures and tests. No real-world map packs or server configuration are included.
