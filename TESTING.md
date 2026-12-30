# Testing

The geography suite includes island recovery and corrupted-row rejection. In a checkout run `python3 pick_module.py planet-integration --output test-planet.zip`, then check the archive contains native-tools, the planet module, START.md and notices but no unrelated modules.

For the geography release, use Python 3.10 or newer. The test suite is local and uses synthetic fixtures:

```sh
python -m unittest discover -s modules/geography -p 'test_*.py' -v
```

The tests check geometry at the antimeridian, tile membership and boundaries, package verification and tamper rejection, road metadata, and a retention estimate that does not delete files. They do not contact a map provider or depend on the original game server.

## Browser Island

From `modules/browser-island`, run `npm test` with Node 18 or newer. Run `npm install --ignore-scripts` then `node tools/three-test.mjs` for optional adapters. Serve the demo with `python3 -m http.server 8000` and open the local URL.

## Underwater

Use Node 22. In `modules/underwater`, run `npm ci` and `npm test`. Run `npm run demo` for a deterministic seabed sample, and `npx --no-install vite build` to build the habitat inspector and worker.

## Native Tools

In `modules/native-tools`, run `./test.sh` with a C++17 compiler and Python 3. The tests run without Unreal. If the system temporary directory disallows execution, pass an executable scratch directory in `TMPDIR`.

## Import and Integration Tools

From `modules/geo-import`, run `python -m pip install -r requirements-citygml.txt` in a Python 3.11 virtual environment and then `python -m unittest -v`. The road and planet C++17 commands are in their module READMEs and in the GitHub workflow. Planet integration uses the sibling native-tools headers.

## Browser and Blender tools

Run `npm install --ignore-scripts && npm test` from `modules/browser-visual-tools`. This is a Node smoke test, not a measurement of live GPU timings or WebGL shader compilation. For the street kit, use Blender 4.x and a new output directory, as shown in its README. A Blender 4.4.3 headless test checked the editable scene, GLB and browser geometry exports.

## Document the archived world and reusable modules

The original world is archived. See [Choosing a module](MODULES.md) for separate entry points, prerequisites and reproducibility checks.
