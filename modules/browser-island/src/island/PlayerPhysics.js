const DOMAIN_RADIUS = 3200; // Default radius in the original player motor (metres).
// Feet position, metres and seconds. Persistent motor state lives on the position object.
export const PLAYER_SPEED={walk:2.4,run:11,swim:16,boost:52};
export const isSwimming=(p,floor)=>p.y<-.7||(floor(p.x,p.z)<-1.4&&p.y<.1);
export function stepPlayer(p,input,dt,floor,radius=DOMAIN_RADIUS,collide=()=>{}){
 if(!(dt>0))return {swimming:isSwimming(p,floor),speed:0,airborne:p.y>floor(p.x,p.z)+.12};
 dt=Math.min(dt,.1);
 const steps=Math.max(1,Math.ceil(dt*120)),h=dt/steps;let swimming=isSwimming(p,floor);
 let vx=p.vx||0,vy=p.vy||0,vz=p.vz||0;
 let jump=!!input.jump&&!p.jumpHeld;p.jumpHeld=!!input.jump;
 for(let i=0;i<steps;i++){
  const previousGround=floor(p.x,p.z),previousX=p.x,previousZ=p.z;
  const supported=p.y<=previousGround+.035&&vy<=0;
  swimming=isSwimming(p,floor);const speed=swimming?(input.boost?52:16):(input.boost?11:2.4);
  let x=input.x||0,z=input.z||0,y=swimming?(input.y||0):0,n=Math.max(1,Math.hypot(x,y,z));x=x/n*speed;z=z/n*speed;y=y/n*speed;
  const rate=swimming?3.8:13,e=Math.exp(-rate*h),integral=(1-e)/rate;
  p.x+=x*h+(vx-x)*integral;p.z+=z*h+(vz-z)*integral;vx=x+(vx-x)*e;vz=z+(vz-z)*e;
  const r=Math.hypot(p.x,p.z);if(r>radius){p.x*=radius/r;p.z*=radius/r;vx=vz=0;}
  collide(p);
  const ground=floor(p.x,p.z);
  if(swimming){p.y+=y*h+(vy-y)*integral;vy=y+(vy-y)*e;if(p.y>-.05){p.y=-.05;vy=Math.min(0,vy);}}
  else{
   const takeoff=jump&&p.y<=ground+.18;
   if(takeoff){vy=7.8;jump=false;}
   p.y+=vy*h-9.8*h*h;vy-=19.6*h;
   // Maintain contact on walkable descents. Real jumps and abrupt ledges
   // remain ballistic; terrain following must not turn a gait into a jump pose.
   const travel=Math.hypot(p.x-previousX,p.z-previousZ);
   const drop=previousGround-ground;
   if(supported&&!takeoff&&drop>=0&&drop<=Math.min(.22,.015+travel*1.25)){
    p.y=ground;vy=0;
   }
  }
  if(p.y<ground){p.y=ground;vy=Math.max(0,vy);}
 }
 p.vx=vx;p.vy=vy;p.vz=vz;swimming=isSwimming(p,floor);
 return {swimming,speed:Math.hypot(vx,vz,swimming?vy:0),airborne:!swimming&&p.y>floor(p.x,p.z)+.12};
}
