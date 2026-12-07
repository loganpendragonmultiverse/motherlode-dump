export function createFlightTap(windowMs=320){let last=-Infinity;return {reset(){last=-Infinity;},press(now){if(now-last>=0&&now-last<=windowMs){last=-Infinity;return true;}last=now;return false;}};}
export function stepFlight(p,input,dt,ground,radius){
 const t=Math.min(.1,Math.max(0,dt));if(!t)return {swimming:false,speed:0,airborne:true};
 const length=Math.hypot(input.x,input.y,input.z),scale=(input.boost?120:40)/Math.max(1,length);
 p.x+=input.x*scale*t;p.y+=input.y*scale*t;p.z+=input.z*scale*t;
 const r=Math.hypot(p.x,p.z);if(r>radius){p.x*=radius/r;p.z*=radius/r;}
 p.y=Math.max(ground(p.x,p.z)+2,Math.min(1500,p.y));p.vx=p.vy=p.vz=0;
 return {swimming:false,speed:Math.min(1,length)*(input.boost?120:40),airborne:true};
}
// Release flight in place. The normal character motor supplies gravity and water entry.
export function landFlight(p){
 p.vx=p.vy=p.vz=0;p.jumpHeld=true;return true;
}
