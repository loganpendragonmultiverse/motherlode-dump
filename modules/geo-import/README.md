# Geographic import tools and frame capture summary

Three standalone tools extracted from Motherlode's native project, without its datasets, cook pipeline or game.

- `citygml_surfaces.py`: reads a trusted local ZIP of CityGML building or bridge surfaces. Prefers LOD2, avoids repeated shells, projects to local east/south/up coordinates and keeps openings in roof and wall surfaces. Supply your own data, coordinate system, site and attribution; the importer is not a general schema validator. Use Python 3.11+ and install the optional packages from requirements-citygml.txt (the pinned wheels may require newer Python). See the synthetic fixture for the Python call.
- `region_package.py`: validates archives for the original v1 release schema and installs only after checking manifest bounds, allowed names and SHA-256. Verify packages before use; hashes check internal integrity, not publisher identity. Use a fresh Saved directory for evaluation. Optional download requires an explicit `--base-url` for your compatible data host; no production endpoint is configured or required. This is not the v0.1 offline publisher's manifest layout.
- `summarize_frame_times.py`: reports per-column median, p95, p99 and max timings from Unreal-style CSV or gzipped CSV captures. It does not infer CPU or GPU bottlenecks.

Run offline regression checks from this directory with `python3 -B -m unittest -v test_region_package test_frame_times`. To add the CityGML tests after installing its dependencies, run `python3 -B -m unittest -v test_citygml_surfaces`. All tests construct their own data in temporary directories.
