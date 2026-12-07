import {geoSnapshot} from '../geo/GeoField.js';
import * as THREE from 'three';
import {unpackMesh} from './HabitatWire.js';
// One worker, one habitat in flight, one geometry attachment per frame. Stale recipes are cancelled.
export class HabitatStream {
 constructor(world){this.world=world;this.reset();}
 reset(){for(const site of this.world.sites?.values()||[]){if(!site.loaded){site.group.traverse(o=>{o.geometry?.dispose();o.material?.dispose();});site.group.clear();}}this.worker?.terminate();this.worker=null;this.busy=null;this.ready=null;this.uploading=false;this.status='Ready';this.failed=false;this.maxAttachMs=0;}
 request(site){
  if(this.busy||this.ready||site.loaded||this.failed)return;
  if(!this.worker){this.worker=new Worker(new URL('./HabitatWorker.js',import.meta.url),{type:'module'});const worker=this.worker;this.worker.onmessage=({data})=>{if(worker!==this.worker)return;if(data.id!==this.busy?.habitat.id)return;if(data.error){this.fail(data.error);return;}this.ready={site:this.busy,data,index:0};this.status='Preparing '+this.busy.habitat.name;};this.worker.onerror=e=>{e.preventDefault();this.fail(e.message);};}
  this.busy=site;this.status='Growing '+site.habitat.name+' in background';this.worker.postMessage({id:site.habitat.id,habitat:site.habitat,geo:geoSnapshot()});
 }
 fail(error){console.error('Habitat stream:',error);this.failed=true;this.status='Habitat loading paused — retry in Expedition';this.busy=null;this.ready=null;}
 tick(camera){
  if(this.failed)return;
  if(this.ready&&!this.uploading){const task=this.ready,{site,data}=task;
   if(task.index<data.meshes.length){const start=performance.now(),mesh=unpackMesh(data.meshes[task.index++]);this.maxAttachMs=Math.max(this.maxAttachMs,performance.now()-start);const scene=new THREE.Scene();scene.add(mesh);mesh.frustumCulled=false;this.uploading=true;
    this.world.app.renderer.compileAsync(scene,camera).then(()=>{if(this.ready!==task){mesh.geometry.dispose();mesh.material.dispose();return;}const r=this.world.app.renderer;
      if(r.render){this.uploadTarget??=new THREE.WebGLRenderTarget(2,2,{count:2});const previous=r.getRenderTarget();r.setRenderTarget(this.uploadTarget);r.render(scene,camera);r.setRenderTarget(previous);}
      mesh.frustumCulled=true;site.group.add(mesh);this.uploading=false;}).catch(error=>{mesh.geometry.dispose();mesh.material.dispose();if(this.ready!==task)return;this.uploading=false;this.fail(error);});
   }else{this.world.finishHabitat(site,data);this.status='Ready';this.ready=null;this.busy=null;}
  }
  if(!this.busy&&!this.ready){const sites=[...this.world.sites.values()].filter(s=>!s.loaded&&Math.abs(camera.position.y-s.habitat.eye[1])<600).sort((a,b)=>Math.hypot(camera.position.x-a.habitat.origin[0],camera.position.z-a.habitat.origin[1])-Math.hypot(camera.position.x-b.habitat.origin[0],camera.position.z-b.habitat.origin[1]));const site=sites[0];if(site&&Math.hypot(camera.position.x-site.habitat.origin[0],camera.position.z-site.habitat.origin[1])<1000)this.request(site);}
 }
}
