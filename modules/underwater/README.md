# Underwater habitats and animal motion

This is the underwater part of Motherlode I wanted to keep: the reef grows in a worker while the rest of the page can still respond, and animals steer around the floor and obstacles instead of passing through them. It isn’t the whole game or a collection of model downloads.

From this directory with Node 22: run `npm ci`, then `npm run dev`. Open the local address, pick a habitat and press **Generate habitat**. The inspector shows the actual recipe geometry as an overhead point map. It’s diagnostic, not a finished underwater scene. The reef is a substantial procedural build; try it on desktop first. No API key, geography files or texture downloads are needed.

`npm test` runs the original worker and animal simulations, including responsive worker transfer, incremental attachment, cancellation, motion, surface excursions and sightlines. `npm run demo` prints a small deterministic seabed sample without allocating the reef. To use it in another renderer, start with the exports in `index.js`; the original worker, mesh codec and shaders are under `src/underwater`. The browser inspector samples the worker output directly instead of loading the original game's scene manager. Production shaders and frame-by-frame attachment have separate integration requirements; see the small world adapter in `tools/habitat-stream-sim.mjs` for the contract.

See NOTICE.md for upstream attribution and the license.
