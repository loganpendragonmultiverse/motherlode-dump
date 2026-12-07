import {setGeoSnapshot} from '../geo/GeoField.js';
import {createHabitatGeometry} from './ReefGeometry.js';
import {packHabitat} from './HabitatWire.js';
self.onmessage=({data})=>{try{setGeoSnapshot(data.geo);const start=performance.now(),packed=packHabitat(createHabitatGeometry(data.habitat));self.postMessage({id:data.id,...packed.data,buildMs:performance.now()-start},packed.transfers);}catch(error){self.postMessage({id:data.id,error:String(error)});}};
