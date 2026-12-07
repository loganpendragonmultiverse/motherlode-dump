import assert from 'node:assert/strict';
import {stepPlayer} from '../src/island/PlayerPhysics.js';
const flat=()=>0,sea=()=>-1500;
function travel(fps,input,floor=flat,start={x:0,y:0,z:0}){const p={...start};for(let i=0;i<fps*3;i++)stepPlayer(p,input,1/fps,floor);return p;}
for(const fps of [20,30,60,144])assert.ok(Math.abs(travel(fps,{x:1}).x-(7.2-2.4/13*(1-Math.exp(-39))))<1e-8);
const diagonal=travel(60,{x:1,z:1});assert.ok(Math.abs(Math.hypot(diagonal.x,diagonal.z)-(7.2-2.4/13*(1-Math.exp(-39))))<1e-8);
assert.ok(Math.abs(travel(60,{z:1,boost:true},sea,{x:0,y:-10,z:0}).z-(156-52/3.8*(1-Math.exp(-11.4))))<1e-7);
const p={x:0,y:0,z:0},shore=(x)=>-x;
for(let i=0;i<300;i++)stepPlayer(p,{x:1},1/60,shore);
assert.ok(p.y<-.7);for(let i=0;i<360;i++)stepPlayer(p,{x:-1},1/60,shore);assert.ok(p.y>=0);
const paused={x:0,y:-3,z:0};stepPlayer(paused,{x:1},0,sea);assert.deepEqual(paused,{x:0,y:-3,z:0});
const bound={x:3199,y:-10,z:0};stepPlayer(bound,{x:1,boost:true},.05,sea);assert.ok(Math.hypot(bound.x,bound.z)<=3200.0001);
const floorCollision={x:0,y:-1499,z:0};stepPlayer(floorCollision,{y:-1,boost:true},1,sea);assert.ok(floorCollision.y>=-1500);
const surface={x:0,y:-2,z:0};stepPlayer(surface,{y:1,boost:true},1,sea);assert.ok(surface.y<0);
