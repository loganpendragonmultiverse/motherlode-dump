# Portable Motherlode tools
When the game needed a local origin at the surface of a round planet, I wanted to test the numbers without starting Unreal. These headers and the tests beside them run on their own.

- **PlanetFrame.h:** convert longitude, latitude and ellipsoidal height to Earth-centred coordinates, or rebase into a local **east, south, up** frame. Distances are metres. This is not an inertial navigation model.
- **Terrain.h:** query the original procedural island and sea floor by seed and location, or sample a triangle-interpolated height grid. The bundled numeric table is a regression fixture, not measured terrain.
- **Universe.h:** generate repeatable sectors and orbits. There are small working examples for trading inventory, delivery payouts and expiry, research and diplomacy. They are foundations, not a finished space game.
- **Tools/normalize_gltf.py:** expand mesh instances into scene nodes on an existing GLB, or emit a mesh library plus placement matrices. For compatible trusted GLB files with embedded binary data and float translation/rotation/scale attributes; not a general glTF validator or a converter for arbitrary extensions, animated scene graphs or custom instance attributes. Use distinct input/output paths.

Run `./test.sh` with a C++17 compiler and Python 3. The tests create synthetic instances, compile in a temporary directory, and leave your input assets alone. To use just one header, keep its sibling includes with it. No Unreal installation, paid plugin, original world data, or art required.

## Sources and credits
The source paths in this directory mirror the original Motherlode project. PlanetFrame and Universe are original project simulation headers. Terrain is adapted from the project's Environment Test, with ABYSSAL / Living Deep attribution. Universe uses the MIT-licensed Orbiter and MEI adaptations for orbital math and the galaxy density model respectively. See the complete original notices in `SourceAssets/Licenses/ABYSSAL-LivingDeep-MIT.txt`, `Source/ThirdParty/Orbiter/LICENSE` and `Source/ThirdParty/MEI/LICENSE`. The project GLB tool and standalone tests are included separately from any game assets. No upstream engine or star catalog is bundled.
