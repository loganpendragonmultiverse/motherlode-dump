# Motherlode Dump

I started Motherlode because I wanted to build a world you could explore on foot, underwater, and eventually off the planet. I don't have the time or the server space to finish it the way I wanted. So I pulled out the parts I'd actually use again and put them here.

You can download everything or just take the piece you're after. If you want to see something running first, start with Browser Island. Unzip it, open that module's folder, run `python3 -m http.server 8000`, and open `http://localhost:8000`.

## Pick one tool or build a tiny map

From a Git checkout, `python3 pick_module.py` lists all nine modules. Run `python3 pick_module.py planet-integration --output planet.zip` to take that module with the native headers, notices and START.md. Archives use tracked HEAD files only. External runtimes and packages are listed separately.

To explore a synthetic island offline, use Python 3.10+ from the repository root.

```sh
python3 modules/geography/sample_island.py --side 1000 --spacing 4
python3 modules/geography/sample_island.py --small --output island
```

The first command estimates a square region in metres, raw RGB storage and approximate working memory. It excludes file-system overhead and cell data. The second imports a trail and hut, verifies their world cells, builds 100 terrain rows and draws both features in `island/index.html`. Open that file directly and toggle the layer. Add `--resume` with the same settings to recover after an interruption during terrain generation. Use only your own private output directory and one writer. A changed row or cell fails verification. The synthetic coast and local projection near the equator are illustrative. The preview is limited to 1024 rows.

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
| Browser visual tools | Frame a shot, time rendering passes, or bake a texture in Three.js. | [Browser visual tools](modules/browser-visual-tools/README.md) |
| Blender street kit | Make an editable bench, planter, and street lamp and export them as a GLB. | [Blender street kit](modules/blender-street-kit/README.md) |

The original Windows game and its map packs aren't included. The examples use made-up data and don't need my server. Each folder tells you what to install. Most are Python, browser JavaScript, or C++; the street kit needs Blender 4.x.

- [Changelog](CHANGELOG.md)
- [Development](DEVELOPMENT.md)
- [Testing](TESTING.md)
- [License and notices](LICENSE)

## Document the archived world and reusable modules

The original world is archived. See [Choosing a module](MODULES.md) for separate entry points, prerequisites and reproducibility checks.

## Release 1.3.0

Download the full archive to build the offline island, or choose a module ZIP. Planet integration includes its native headers. To make a custom module bundle with the picker, use a Git checkout.
