import {HABITATS,connectedHabitat, floorHeight,MOTION_STEP} from './index.js';
const habitat=connectedHabitat(HABITATS[0],713,{});
console.log({habitat:habitat.name, origin:habitat.origin, seabed:floorHeight(...habitat.origin,habitat),motionStep:MOTION_STEP});
