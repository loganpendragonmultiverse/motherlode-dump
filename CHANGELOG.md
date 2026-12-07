# Changelog

## v0.2.0 — Browser Island

I pulled the island sampler, explorer movement, flight, and collision helpers out of the old browser prototype. The small top-down demo runs from a static server without downloading maps or models. Optional Three.js adapters build terrain tiles and strips. The movement tests and upstream notices are included.

## v0.1.0 — Geography Tools

The first Motherlode Dump release pulls out the geography code I used to build and check map cells. It includes:

- Geometry normalization and tile membership, including wraparound at the antimeridian.
- Road and building metadata helpers.
- Offline package creation and verification using content hashes.
- Read-only storage pressure planning that accounts for files shared between packages.
- Small synthetic fixtures and tests. No real-world map packs or server configuration are included.
