export function pointInside(points,x,z){let yes=false;for(let i=0,j=points.length-1;i<points.length;j=i++){const a=points[i],b=points[j];if((a[1]>z)!=(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])yes=!yes;}return yes;}
export function projectFootprint(p,points,radius=.4){
 let best=null;for(let i=0,j=points.length-1;i<points.length;j=i++){const a=points[j],b=points[i],dx=b[0]-a[0],dz=b[1]-a[1],len=dx*dx+dz*dz;if(len<1e-8)continue;const q=Math.max(0,Math.min(1,((p.x-a[0])*dx+(p.z-a[1])*dz)/len)),x=a[0]+q*dx,z=a[1]+q*dz,d=Math.hypot(p.x-x,p.z-z);if(!best||d<best.d)best={x,z,d,dx,dz};}
 if(!best)return false;const within=pointInside(points,p.x,p.z);if(!within&&best.d>=radius)return false;
 let nx=p.x-best.x,nz=p.z-best.z;if(best.d<1e-8){const l=Math.hypot(best.dx,best.dz);nx=best.dz/l;nz=-best.dx/l;if(pointInside(points,best.x+nx*.01,best.z+nz*.01)){nx=-nx;nz=-nz;}}else{const sign=within?-1:1;nx=nx/best.d*sign;nz=nz/best.d*sign;}
 p.x=best.x+nx*(radius+.002);p.z=best.z+nz*(radius+.002);return true;
}
export function projectTrunk(p,t,radius=.4){const dx=p.x-t.x,dz=p.z-t.z,d=Math.hypot(dx,dz),r=radius+(t.radius??.35);if(p.y>t.y+(t.height??15)||p.y+1.8<t.y||d>=r)return false;p.x=t.x+(d>1e-7?dx/d:1)*(r+.002);p.z=t.z+(d>1e-7?dz/d:0)*(r+.002);return true;}

export function collideVehicle(p,yaw,collide){for(const offset of [-1.2,0,1.2]){const probe={x:p.x+Math.sin(yaw)*offset,y:p.y,z:p.z+Math.cos(yaw)*offset},ox=probe.x,oz=probe.z;collide(probe,1.05);if(Math.hypot(probe.x-ox,probe.z-oz)>.001){p.x+=probe.x-ox;p.z+=probe.z-oz;return true;}}return false;}
