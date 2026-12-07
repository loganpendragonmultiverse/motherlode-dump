import * as THREE from 'three';
// Sample both across and along each strip: a wide quad can otherwise cut through hills.
export function surfaceStrip(a,b,offset,width,start,end,height,lift=.20,exclude=null,resolution=1){
 const dx=b[0]-a[0],dz=b[1]-a[1],len=Math.hypot(dx,dz),nx=Math.max(1,Math.ceil(width/resolution)),nz=Math.max(1,Math.ceil((end-start)/resolution)),p=[],idx=[];
 for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){const t=start+(end-start)*j/nz,s=offset-width/2+width*i/nx,x=a[0]+dx*t/len+dz*s/len,z=a[1]+dz*t/len-dx*s/len;p.push(x,height(x,z)+lift,z);}
 for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const k=j*(nx+1)+i;for(const tri of [[k,k+nx+1,k+1],[k+1,k+nx+1,k+nx+2]]){const x=tri.reduce((s,v)=>s+p[v*3],0)/3,z=tri.reduce((s,v)=>s+p[v*3+2],0)/3;if(!exclude?.(x,z))idx.push(...tri);}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(idx);g.computeVertexNormals();return g;
}
export function segmentDistance(x,z,a,b){const dx=b[0]-a[0],dz=b[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1)));return Math.hypot(x-a[0]-dx*t,z-a[1]-dz*t);}
