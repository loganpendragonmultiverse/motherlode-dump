"""Select an independent module with its repository dependencies and notices."""
import argparse
import io
import subprocess
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
MODULES = {
    "geography": ("Python 3.10+", "python3 -B -m unittest -v test_geography"),
    "browser-island": ("Python HTTP server", "python3 -m http.server 8000"),
    "underwater": ("Node 22", "npm ci && npm run demo"),
    "native-tools": ("C++17 and Python 3", "./test.sh"),
    "geo-import": ("Python 3.10+", "python3 -B -m unittest -v test_frame_times"),
    "browser-visual-tools": ("Node 22", "npm install --ignore-scripts && npm test"),
    "blender-street-kit": ("Blender 4.x", "blender --background --factory-startup --python-exit-code 1 --python build-street-kit.py -- ./generated-street-kit"),
    "infrastructure": ("C++17", "c++ -std=c++17 geographic_scale_test.cpp -o check && ./check"),
    "planet-integration": ("C++17", "c++ -std=c++17 -O2 -fwrapv -I../native-tools/Source/Motherlode/Simulation Tests/integration_core_test.cpp -o check && ./check"),
}


def package(name, destination):
    runtime, example = MODULES[name]
    include = [name]
    if name == "planet-integration":
        include.append("native-tools")
    paths = ["LICENSE", "MODULES.md", "README.md", *("modules/" + slug for slug in include)]
    source = subprocess.check_output(
        ["git", "archive", "--format=zip", "HEAD", "--", *paths], cwd=ROOT
    )
    buffer = io.BytesIO(source)
    with ZipFile(buffer, "a") as archive:
        revision = archive.comment.decode("ascii")
        archive.writestr("START.md", f"""# {name}

From revision `{revision}`. Bundled modules: {', '.join(include)}.
Install {runtime} separately. The source archive includes the project's
dependency declarations and notices. See modules/{name}/README.md.

```sh
cd modules/{name}
{example}
```
""")
    with destination.open("xb") as out:
        out.write(buffer.getbuffer())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module", nargs="?", choices=MODULES)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.module:
        package(args.module, args.output or Path(args.module + ".zip"))
    else:
        for slug, (runtime, _) in MODULES.items():
            print(f"{slug:24} {runtime}")
