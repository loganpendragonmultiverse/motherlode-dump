"""Build a small synthetic island, a verified cell package and an offline map."""
import argparse
import json
import math
import os
import tempfile
import zlib
import struct
import base64
from pathlib import Path

from build_world_cells import build, verify, digest, encode

# Latitude and longitude in degrees. Geometry is entirely synthetic.
ROAD = [[-.002, -.003], [.001, -.001], [.0003, .003]]
HUT = [[.001, .001], [.0016, .001], [.0016, .0016], [.001, .0016], [.001, .001]]
REGION = {"latitude": 0.0, "longitude": 0.0, "roads": [{"id": "trail", "points": ROAD}],
          "buildings": [{"id": "hut", "points": HUT}]}


def estimate(side, spacing):
    if not 1 <= side <= 10000 or not 1 <= spacing <= side:
        raise ValueError("Use a 1–10000 m side and a positive spacing no larger than the side.")
    pixels = math.ceil(side / spacing)
    return {"side_m": side, "spacing_m": spacing, "rows": pixels,
            "rgb_bytes": pixels ** 2 * 3, "working_estimate_bytes": pixels ** 2 * 24,
            "preset_fits": pixels <= 1024}


def row(y, n, side):
    rgb = bytearray()
    for x in range(n):
        u, v = ((a + .5) / n - .5 for a in (x, y))
        radius = math.hypot(u, v)
        h = 375 - radius * side + 25 * math.sin(19*u) * math.cos(14*v)
        rgb.extend((24, 77, 109) if h < 0 else (237, 201, 135) if h < 25
                   else (47 + int(h / 4), 132 + int(h / 5), 95))
    return bytes(rgb)


def image(data, n):
    def chunk(tag, raw):
        return struct.pack(">I", len(raw)) + tag + raw + struct.pack(">I", zlib.crc32(tag + raw))
    header = struct.pack(">IIBBBBB", n, n, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
    png += chunk(b"IDAT", zlib.compress(data)) + chunk(b"IEND", b"")
    return base64.b64encode(png).decode("ascii")


def preview(cells, manifest, data, n, side):
    features = {}
    for ref in manifest["cells"].values():
        blob = json.loads((cells / ref["path"]).read_bytes())
        for feature in blob["features"]:
            features[feature["id"]] = feature
    paths = []
    for feature in features.values():
        polygon = feature["kind"] == "buildings"
        kind = "polygon" if polygon else "polyline"
        fill = "#822f20" if polygon else "none"
        # Local equirectangular approximation around the equator.
        points = " ".join(f"{500+lon*111320000/side:.2f},{500-lat*111320000/side:.2f}"
                          for lat, lon in feature["data"]["points"])
        paths.append(f'<{kind} points="{points}" fill="{fill}" stroke="#fff5d3" stroke-width="7"/>')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Motherlode · Sample island</title>
<style>body{{margin:2rem auto;width:min(92%,46rem);background:#102332;color:#fcf9f0;font:1rem system-ui}}
svg{{width:100%;border-radius:1rem}}input:not(:checked) + svg g{{display:none}}</style>
<h1>Sample island</h1><p>{side} m square · {n} × {n} terrain samples · {len(features)} imported features · north up</p>
<label for="layer">Show trail and hut</label><input id="layer" type="checkbox" checked>
<svg viewBox="0 0 1000 1000" aria-label="Synthetic island terrain with a trail and hut">
<image width="1000" height="1000" href="data:image/png;base64,{image(data,n)}"/><g>{''.join(paths)}</g></svg></html>"""


def publish(folder, name, data):
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as file:
        file.write(data)
    os.replace(file.name, folder / name)


def generate(folder, plan, resume=False, stop_after=None):
    if not plan["preset_fits"]:
        raise ValueError("Use coarser spacing for a preview of at most 1024 rows.")
    n = plan["rows"]
    settings = {"version": 1, "plan": plan, "source": digest(encode(REGION))}
    state = folder / "progress.json"
    cells = folder / "cells"
    if not resume:
        folder.mkdir()
        source = folder / "source"
        source.mkdir()
        (source / "regions.json").write_bytes(encode(["Island"]))
        (source / "Island.json").write_bytes(encode(REGION))
        build(source, cells)
        settings["manifest"] = digest((cells / "manifest.json").read_bytes())
        settings["rows"] = []
        publish(folder, "progress.json", encode(settings))
    current = json.loads(state.read_bytes())
    if any(current[k] != v for k,v in settings.items()):
        raise ValueError("Settings differ. Use a new output directory.")
    raw = (cells / "manifest.json").read_bytes()
    if digest(raw) != current["manifest"]:
        raise ValueError("Cell manifest changed.")
    verify(cells)
    data = bytearray()
    for y in range(n):
        name = f"row-{y:04}.rgb"
        if y < len(current["rows"]):
            rgb = (folder / name).read_bytes()
            if len(rgb)!=n*3 or digest(rgb) != current["rows"][y]:
                raise ValueError("Terrain row changed.")
        else:
            rgb = row(y, n, plan["side_m"])
            publish(folder, name, rgb)
            current["rows"].append(digest(rgb))
            publish(folder, "progress.json", encode(current))
        data.extend(b"\0"+rgb)
        if y+1 == stop_after:
            return
    html = preview(cells, json.loads(raw), data, n, plan["side_m"])
    publish(folder, "index.html", html.encode("utf-8"))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--side", type=int, default=1000)
    cli.add_argument("--spacing", type=int)
    cli.add_argument("--small", action="store_true")
    cli.add_argument("--output", type=Path)
    cli.add_argument("--resume", action="store_true")
    args = cli.parse_args()
    spacing = args.spacing if args.spacing is not None else (10 if args.small else 4)
    plan = estimate(args.side, spacing)
    print(json.dumps(plan, indent=2))
    if args.output:
        generate(args.output, plan, args.resume)
