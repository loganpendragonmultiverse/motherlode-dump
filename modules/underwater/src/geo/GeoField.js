// Standalone procedural habitats use the existing synthetic seabed fallback. No geographic service or datasets required.
export const geo=null;
export const geoHeight=()=>null;
export const geoSnapshot=()=>null;
export function setGeoSnapshot(snapshot){if(snapshot!=null) throw Error('This example expects a procedural habitat, not an external geographic dataset');}
