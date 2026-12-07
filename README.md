# Motherlode Dump

I decided to retire Motherlode for now. I don't have the time or the server space for the scale of the world I wanted to build, but I learned a lot making it. It might come back in another form later. In the meantime, I'd rather share the useful parts than leave them tied to one unfinished game.

I'm putting those parts in one repo so you can grab what you need without setting up the whole project.

## Released modules

| Module | What it does | Where to start |
| --- | --- | --- |
| Geography tools | Build and verify offline map-cell packages, normalize geometry and road metadata, and see what a storage cleanup would reclaim without deleting files. | [Geography setup and examples](modules/geography/README.md) |
| Browser Island | Generate an island from a seed and try walking, swimming, and flying across it. Reuse the movement, terrain, and collision helpers separately. | [Browser Island demo](modules/browser-island/README.md) |
| Underwater | Generate habitats with a background worker. Inspect the resulting geometry or reuse the animal motion, field notes and world math. | [Underwater inspector](modules/underwater/README.md) |
| Native tools | Convert planetary coordinates, sample terrain, generate star systems, and expand or export glTF instance placements without Unreal. | [Native tools and examples](modules/native-tools/README.md) |
| Geography import and frame stats | Import CityGML surfaces, check independently supplied region packages, and summarize frame-time captures from CSV files. | [Import tools](modules/geo-import/README.md) |
| Road distance and travel time | Estimate great-circle distance and travel time without an engine or map data. | [Road scale utility](modules/infrastructure/README.md) |
| Planet integration | Sample seeded terrain by direction and convert between equatorial and galactic coordinates. Uses the native tools headers. | [Planet integration](modules/planet-integration/README.md) |

This is a series of code releases. It isn't the old Windows build or a download of its map data. The examples use synthetic fixtures, and nothing requires access to the original VPS.

- [Changelog](CHANGELOG.md)
- [Development](DEVELOPMENT.md)
- [Testing](TESTING.md)
- [License and notices](LICENSE)
