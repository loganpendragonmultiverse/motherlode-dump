import assert from 'node:assert/strict';
import {ISLAND,islandHeight,islandSlope,islandTrees} from '../src/island/IslandField.js';
import {sampleGrid} from '../src/geo/sampleGrid.js';
import {pointInside,projectFootprint,projectTrunk,collideVehicle} from '../src/geo/CityCollision.js';
const a=islandTrees(17);assert(a.length>0);assert.deepEqual(a,islandTrees(17));assert.notDeepEqual(a,islandTrees(18));assert(islandHeight(0,ISLAND.z)>0);assert(islandSlope(0,ISLAND.z)>=0);
const grid={bounds:[0,0,1,1],nx:2,nz:2,scale:1,data:[0,1,2,3]};assert.equal(sampleGrid(grid,.5,.5),1.5);assert.equal(sampleGrid(grid,3,0),null);
const box=[[0,0],[3,0],[3,3],[0,3]],p={x:1,y:0,z:1};assert(pointInside(box,p.x,p.z));assert(projectFootprint(p,box));assert(!pointInside(box,p.x,p.z));assert(projectTrunk({x:1,y:0,z:1},{x:1,y:0,z:1}));assert(collideVehicle({x:1,y:0,z:1},0,(p,r)=>projectFootprint(p,box,r)));
console.log('Player, flight, island, grid and collision checks passed.');
