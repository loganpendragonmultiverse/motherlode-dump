import {ISLAND,islandHeight} from './src/island/IslandField.js';
import {stepPlayer} from './src/island/PlayerPhysics.js';
const c=document.querySelector('canvas'),ctx=c.getContext('2d'),map=document.createElement('canvas'),keys=new Set(),n=600,span=2700;map.width=map.height=n;
let seed=713,player,last=0;const floor=(x,z)=>Math.max(-40,islandHeight(x,z,seed)),world=(u,v)=>[(u-.5)*span,ISLAND.z+(v-.5)*span];
function reset(){player={x:0,z:ISLAND.z,y:floor(0,ISLAND.z)};const m=map.getContext('2d');for(let v=0;v<n;v+=3)for(let u=0;u<n;u+=3){const h=floor(...world(u/n,v/n));m.fillStyle=h<0?'#28597c':h<6?'#d7c48c':'hsl(102 33% '+(30+h*.13)+'%)';m.fillRect(u,v,3,3)}}
c.onclick=e=>{const b=c.getBoundingClientRect(),[x,z]=world((e.clientX-b.left)/b.width,(e.clientY-b.top)/b.height);player={x,z,y:Math.max(-.1,floor(x,z))};c.focus()};
document.querySelector('button').onclick=()=>{seed++;reset();c.focus()};
c.onkeydown=e=>{if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Space','ShiftLeft','ShiftRight'].includes(e.code)){e.preventDefault();keys.add(e.code)}};c.onkeyup=e=>keys.delete(e.code);c.onblur=()=>keys.clear();
function tick(t){const k=s=>Number(keys.has(s));stepPlayer(player,{x:k('ArrowRight')-k('ArrowLeft'),z:k('ArrowDown')-k('ArrowUp'),jump:k('Space'),boost:k('ShiftLeft')||k('ShiftRight')},(t-last)/1000,floor,3000);last=t;ctx.drawImage(map,0,0);ctx.fillStyle='#ffdf53';ctx.beginPath();ctx.arc((player.x/span+.5)*n,((player.z-ISLAND.z)/span+.5)*n,4,0,Math.PI*2);ctx.fill();document.querySelector('output').textContent='Seed '+seed+' | elevation '+player.y.toFixed(1)+' m';requestAnimationFrame(tick)}
reset();requestAnimationFrame(tick);
