import {stepPlayer,isSwimming} from '../src/island/PlayerPhysics.js';
import assert from 'node:assert/strict';
import {createFlightTap,stepFlight,landFlight} from '../src/island/PlayerFlight.js';
const tap=createFlightTap();assert(!tap.press(0));assert(tap.press(200));assert(!tap.press(250));tap.reset();assert(!tap.press(300));assert(!tap.press(700));assert(tap.press(950));
for(const dt of [1/30,1/60,1/120]){let p={x:0,y:10,z:0};for(let i=0;i<1/dt;i++)stepFlight(p,{x:1,y:1,z:1},dt,()=>0,6000);assert(Math.abs(Math.hypot(p.x,p.y-10,p.z)-40)<1e-6);}
let p={x:0,y:20,z:0};stepFlight(p,{x:1,y:0,z:0,boost:true},10,()=>0,6000);assert.equal(p.x,12,'Background stall capped');stepFlight(p,{x:1,y:0,z:0},0,()=>0,6000);assert.equal(p.x,12);
const before={x:p.x,y:p.y,z:p.z};assert(landFlight(p));assert.deepEqual([p.x,p.y,p.z],[before.x,before.y,before.z]);assert.equal(p.vy,0);assert(p.jumpHeld);
for(const bottom of [5,-500]){const pos={x:137,y:35,z:-241};landFlight(pos);for(let i=0;i<600;i++)stepPlayer(pos,{x:0,z:0,y:0,jump:false},1/60,()=>bottom,6000);assert.equal(pos.x,137);assert.equal(pos.z,-241);if(bottom>0)assert.equal(pos.y,bottom);else assert(isSwimming(pos,()=>bottom));}
