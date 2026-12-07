import {HABITATS,connectedHabitat} from './index.js';
import {Vector3,Matrix4} from 'three';
const kind=document.querySelector('#kind'),run=document.querySelector('#run'),status=document.querySelector('#status'),map=document.querySelector('#map'),ctx=map.getContext('2d');
for(const h of HABITATS)kind.add(new Option(h.name,h.id));
run.onclick=()=>{
 const selected=HABITATS.find(h=>h.id===kind.value),habitat=connectedHabitat(selected,713,{}),worker=new Worker(new URL('./src/underwater/HabitatWorker.js',import.meta.url),{type:'module'});
 run.disabled=true;status.textContent='Building '+habitat.name+' off the main thread…';
 const finish=msg=>{status.textContent=msg;worker.terminate();run.disabled=false;};
 worker.onerror=e=>finish('Worker failed: '+e.message);
 worker.onmessage=({data})=>{try{
 if(data.error)throw Error(data.error);
 const points=[],world=new Matrix4(),instance=new Matrix4(),v=new Vector3();let vertices=0;
 for(const m of data.meshes){const a=m.attributes.position.array,n=a.length/3,k=m.matrix?m.count:1;vertices+=n*k;world.fromArray(m.transform);
 for(let j=0;j<k;j+=Math.max(1,Math.ceil(k/55))){if(m.matrix)instance.fromArray(m.matrix,j*16);
 for(let i=0;i<n;i+=Math.max(1,Math.ceil(n/240))){v.fromArray(a,i*3);if(m.matrix)v.applyMatrix4(instance);v.applyMatrix4(world);points.push([v.x,v.y,v.z]);}}}
 if(!points.length)throw Error('Empty habitat');
 const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];for(const p of points)for(let d=0;d<3;d++){lo[d]=Math.min(lo[d],p[d]);hi[d]=Math.max(hi[d],p[d]);}
 const scale=Math.min((map.width-20)/Math.max(1,hi[0]-lo[0]),(map.height-20)/Math.max(1,hi[2]-lo[2]));ctx.fillStyle='#12384b';ctx.fillRect(0,0,map.width,map.height);
 for(const [x,y,z] of points.sort((a,b)=>a[1]-b[1])){const t=(y-lo[1])/Math.max(1,hi[1]-lo[1]);ctx.fillStyle='hsl('+(192-t*145)+' 65% '+(38+t*35)+'%)';ctx.fillRect(10+(x-lo[0])*scale,10+(z-lo[2])*scale,2,2);}
 finish(data.meshes.length+' mesh groups; '+vertices.toLocaleString()+' vertices including instances; '+Math.round(data.buildMs)+' ms worker build.');
 }catch(e){finish('Inspection failed: '+e.message);}};
 worker.postMessage({id:habitat.id,habitat,geo:null});
};
