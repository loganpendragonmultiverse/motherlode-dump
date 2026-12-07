# Blender street kit

Generate a bench, planter and street lamp as editable Blender meshes and a portable GLB. The script also writes a JavaScript export with position, normal and color buffers grouped by prop. Those buffers use a Y-up, right-handed coordinate frame; Blender keeps its native Z-up scene. No game maps, textures, external assets or add-ons are required.

Run from the module with Blender 4.x and pick a new directory whose parent already exists:

```sh
blender --background --factory-startup --python-exit-code 1 --python build-street-kit.py -- ./generated-street-kit
```

The generator works in a fresh empty scene and refuses to overwrite an existing output folder. It writes street-kit.blend, street-kit.glb and StreetKitData.js.

Source: the Motherlode Environment Test project's original procedural street-kit builder; paths and scene initialization were made standalone.
