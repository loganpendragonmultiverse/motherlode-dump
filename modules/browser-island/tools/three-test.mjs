import assert from 'node:assert/strict';
import {MeshBasicMaterial} from 'three';
import {ISLAND} from '../src/island/IslandField.js';
import {IslandTerrain} from '../src/island/IslandTerrain.js';
import {surfaceStrip} from '../src/geo/ConformedSurface.js';
const m=new MeshBasicMaterial(),t=new IslandTerrain({seed:713},m);assert.equal(t.tiles.length,144);const y=t.heightAt(0,ISLAND.z);assert(y>0);t.update({x:0,y:y+2,z:ISLAND.z});assert(t.fineCount>0&&t.fineCount<=2);t.update({x:0,y:2000,z:ISLAND.z});assert.equal(t.fineCount,0);t.dispose();m.dispose();
const s=surfaceStrip([0,0],[3,4],0,2,0,5,(x,z)=>x+z,.25);const p=s.attributes.position;for(let i=0;i<p.count;i++)assert(Math.abs(p.getY(i)-p.getX(i)-p.getZ(i)-.25)<1e-6);assert(s.index.count>0);s.dispose();console.log('144 terrain tiles, refinement budget, eviction, ground height and conformed strip passed.');
