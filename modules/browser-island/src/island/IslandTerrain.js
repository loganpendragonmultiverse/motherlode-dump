import * as THREE from 'three';
import { islandHeight } from './IslandField.js';
const oceanFloor = (x,z,recipe) => Math.max(-40,islandHeight(x,z,recipe.seed));
import { ISLAND } from './IslandField.js';

// Shared coarse tiles cover the whole island; only nearby tiles gain fine geometry.
export class IslandTerrain {
 constructor(recipe,material){
  this.recipe=recipe;this.revision=0;this.group=new THREE.Group();this.tiles=[];
  for(let z=0;z<12;z++)for(let x=0;x<12;x++){
   const cx=-1290+(x+.5)*215,cz=ISLAND.z-1290+(z+.5)*215;
   const coarse=this.geometry(cx,cz,8),mesh=new THREE.Mesh(coarse,material);
   mesh.name=`Island terrain ${x},${z}`;this.group.add(mesh);
   this.tiles.push({cx,cz,coarse,fine:null,mesh});
  }
 }
 geometry(cx,cz,segments){
  const g=new THREE.PlaneGeometry(215,215,segments,segments);g.rotateX(-Math.PI/2);
  const p=g.attributes.position,n=g.attributes.normal;
  for(let i=0;i<p.count;i++){
   const x=cx+p.getX(i),z=cz+p.getZ(i),y=oceanFloor(x,z,this.recipe);
   p.setXYZ(i,x,y,z);
   const dx=oceanFloor(x+1,z,this.recipe)-oceanFloor(x-1,z,this.recipe),dz=oceanFloor(x,z+1,this.recipe)-oceanFloor(x,z-1,this.recipe);
   const normal=new THREE.Vector3(-dx,2,-dz).normalize();n.setXYZ(i,normal.x,normal.y,normal.z);
  }
  // Vertical skirts cover the cracks between adjacent resolutions.
  const positions=Array.from(p.array),normals=Array.from(n.array),indices=Array.from(g.index.array);
  const edge=[];for(let x=0;x<=segments;x++)edge.push(x);
  for(let z=1;z<=segments;z++)edge.push(z*(segments+1)+segments);
  for(let x=segments-1;x>=0;x--)edge.push(segments*(segments+1)+x);
  for(let z=segments-1;z>0;z--)edge.push(z*(segments+1));
  const start=p.count;
  for(const i of edge){positions.push(p.getX(i),p.getY(i)-16,p.getZ(i));normals.push(n.getX(i),n.getY(i),n.getZ(i));}
  for(let i=0;i<edge.length;i++){const j=(i+1)%edge.length;indices.push(edge[i],start+i,edge[j],edge[j],start+i,start+j);}
  g.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(normals,3));g.deleteAttribute('uv');g.setIndex(indices);g.computeBoundingSphere();return g;
 }
 heightAt(x,z){
  const tx=Math.floor((x+1290)/215),tz=Math.floor((z-ISLAND.z+1290)/215);
  const t=tx>=0&&tx<12&&tz>=0&&tz<12?this.tiles[tz*12+tx]:null;
  if(!t)return oceanFloor(x,z,this.recipe);
  const g=t.mesh.geometry,n=t.fine?43:8,p=g.attributes.position;
  const fx=Math.max(0,Math.min(n-1e-7,(x-t.cx+107.5)/215*n)),fz=Math.max(0,Math.min(n-1e-7,(z-t.cz+107.5)/215*n));
  const ix=Math.floor(fx),iz=Math.floor(fz),u=fx-ix,v=fz-iz,a=iz*(n+1)+ix;
  const h=p.getY(a),right=p.getY(a+1),down=p.getY(a+n+1),diag=p.getY(a+n+2);
  return u+v<=1?h+(right-h)*u+(down-h)*v:diag+(down-diag)*(1-u)+(right-diag)*(1-v);
 }
 update(position){
  const near=position.y-oceanFloor(position.x,position.z,this.recipe)<160;
  const wanted=new Set(near?this.tiles.map(t=>({t,d:Math.hypot(t.cx-position.x,t.cz-position.z)})).filter(v=>v.d<350).sort((a,b)=>a.d-b.d).slice(0,9).map(v=>v.t):[]);
  let budget=2;
  for(const t of this.tiles)if(!wanted.has(t)&&t.fine){t.mesh.geometry=t.coarse;t.fine.dispose();t.fine=null;this.revision++;}
  for(const t of wanted)if(!t.fine&&budget-->0){t.fine=this.geometry(t.cx,t.cz,43);t.mesh.geometry=t.fine;this.revision++;}
  this.fineCount=this.tiles.filter(t=>t.fine).length;
 }
 dispose(){for(const t of this.tiles){t.coarse.dispose();t.fine?.dispose();}}
}
