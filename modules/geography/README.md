# Geography tools

I built these to load small pieces of a world instead of keeping the whole map on a VPS. You can use the tile helpers on their own or build an offline package from your own roads and buildings.

Python 3.9+, standard library only. From this folder, run `python3 -B -m unittest -v test_geography`. All test coordinates, features and files are generated locally; no downloads or credentials.

* `build_world_cells.py`: Web Mercator tile membership, date-line wrapping, regional clipping, deterministic feature IDs, SHA-256-addressed objects and package validation. Membership is bounding-box overlap, not geometry clipping. Deduplicate by feature ID across cells. Input is trusted local data; use a fresh private output directory and a single writer. See the small input example in the tests. Run `python3 build_world_cells.py --source INPUT --output NEW`, then `python3 build_world_cells.py --verify --output NEW`.
* `geometry.py`: tile bounds and feature normalization extracted from `world_geography_pipeline.py`. GeoJSON coordinates come in longitude-first; package points come out latitude-first. Pass a Counter for rejected features and your source release as the fourth argument. Courtyards are deferred, not silently filled in. No network importer is included.
* `road_metadata.py`: scoped metadata, source records, and stable geometry keys.
* `retention.py`: a read-only planner adapted from `geography_retention.py`. `plan_packages(root,limit,target,now)` looks at regional manifests under regions/14 plus shared objects. This is the worker cache layout, **not** the offline publisher’s manifest layout. The byte count is projected object storage, not bytes freed; no file is removed. The receipt/log deletion utility is intentionally excluded.

No world data, satellite imagery, service state, server configuration or bundled environments are included. Supply data you have rights to use and retain its required attribution.
