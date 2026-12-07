import * as THREE from 'three';
import {waterMaterial} from './UnderwaterMaterial.js';
export function packHabitat(result){
 const meshes=[],transfers=[];
 result.group.updateMatrixWorld(true);
 result.group.traverse(o=>{if(!o.isMesh)return;
  const attributes={};for(const [k,a] of Object.entries(o.geometry.attributes)){attributes[k]={array:a.array,itemSize:a.itemSize,normalized:a.normalized};transfers.push(a.array.buffer);}
  const index=o.geometry.index?.array;if(index)transfers.push(index.buffer);
  const numbers={};for(const [k,u] of Object.entries(o.material.uniforms))if(typeof u.value==='number'&&['uKind','uPattern','uMotion','uGlow','uOpacity','uAnchored','uSkinKind'].includes(k))numbers[k]=u.value;
  const matrix=o.isInstancedMesh?o.instanceMatrix.array:null,color=o.instanceColor?.array;if(matrix)transfers.push(matrix.buffer);if(color)transfers.push(color.buffer);
  meshes.push({name:o.name,attributes,index,numbers,defines:o.material.defines,matrix,color,count:o.count,transform:o.matrixWorld.toArray()});
 });return {data:{meshes,rocks:result.rocks,ventPositions:result.ventPositions},transfers:[...new Set(transfers)]};
}
export function unpackMesh(data){
 const g=new THREE.BufferGeometry();for(const [k,a] of Object.entries(data.attributes))g.setAttribute(k,new THREE.BufferAttribute(a.array,a.itemSize,a.normalized));if(data.index)g.setIndex(new THREE.BufferAttribute(data.index,1));g.computeBoundingSphere();
 const m=waterMaterial(data.numbers.uKind,{name:data.name});Object.assign(m.defines,data.defines);for(const [k,v] of Object.entries(data.numbers))m.uniforms[k].value=v;
 const mesh=data.matrix?new THREE.InstancedMesh(g,m,data.count):new THREE.Mesh(g,m);if(data.matrix)mesh.instanceMatrix.array.set(data.matrix);if(data.color)mesh.instanceColor=new THREE.InstancedBufferAttribute(data.color,3);
 mesh.name=data.name;mesh.matrix.fromArray(data.transform);mesh.matrix.decompose(mesh.position,mesh.quaternion,mesh.scale);if(mesh.isInstancedMesh)mesh.computeBoundingSphere();return mesh;
}
