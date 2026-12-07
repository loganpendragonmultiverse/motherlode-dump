// Environment Test: deterministic landform shared by rendering and collision.
export const ISLAND_SCALE = 1.45;
// Scale horizontally about the southern approach, leaving the reef and sea caves clear.
export const ISLAND = { x: 0, z: 500+(1170-500)*ISLAND_SCALE, radius: 790*ISLAND_SCALE };
export const trailX = z => 60*ISLAND_SCALE*Math.sin(((z-500)/ISLAND_SCALE-20)*.004);
const clamp = (x,a,b) => Math.max(a,Math.min(b,x));
const smooth = (a,b,x) => { const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); };
export function islandHeight(x,z,seed=713) {
  const dx=x-ISLAND.x,dz=z-ISLAND.z,phase=(seed%997)*.017;
  const angle=Math.atan2(dz,dx),r=Math.hypot(dx,dz);
  const coast=1+.055*Math.sin(angle*5+phase)+.035*Math.cos(angle*9-phase);
  const t=r/(ISLAND.radius*coast);
  if(t>=1)return -10000;
  const rise=1-smooth(.05,1,t);
  const ridge=1+.23*Math.sin(dx/ISLAND_SCALE*.009+phase)*Math.cos(dz/ISLAND_SCALE*.007)+.12*Math.cos(dx/ISLAND_SCALE*.019+dz/ISLAND_SCALE*.012);
  const micro=(Math.sin(dx*.065)*Math.cos(dz*.071)+Math.sin(dx*.021+dz*.034))*1.6;
  return -34+270*rise*rise*ridge+micro*smooth(.03,.25,rise);
}
export function islandSlope(x,z,seed=713) {
  return Math.hypot(islandHeight(x+1,z,seed)-islandHeight(x-1,z,seed),islandHeight(x,z+1,seed)-islandHeight(x,z-1,seed))*.5;
}
export function islandTrees(seed=713) {
  let state=seed>>>0; const random=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296;};
  const trees=[];
  for(let z=ISLAND.z-ISLAND.radius;z<ISLAND.z+ISLAND.radius;z+=15)for(let x=-ISLAND.radius;x<ISLAND.radius;x+=15){
    const px=x+random()*10,pz=z+random()*10,y=islandHeight(px,pz,seed),slope=islandSlope(px,pz,seed);
    const path=Math.abs(px-trailX(pz));
    if(y<5||y>225||slope>.9||path<7||random()<.16)continue;
    trees.push({x:px,y,z:pz,variant:Math.floor(random()*6),scale:.68+random()*.65,angle:random()*Math.PI*2});
  }
  return trees;
}
