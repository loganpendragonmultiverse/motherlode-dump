"""Lossless instance-node expansion for Unreal's glTF importer; originals stay intact."""
import json,struct,pathlib

def prepare_habitat(source,destination,placements_path):
    raw=pathlib.Path(source).read_bytes();size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size]);binary=raw[28+size:]
    def accessor(index):
        a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and 'sparse' not in a
        n={'VEC3':3,'VEC4':4}[a['type']];offset=v.get('byteOffset',0)+a.get('byteOffset',0)
        return [struct.unpack_from('<'+'f'*n,binary,offset+i*v.get('byteStride',n*4)) for i in range(a['count'])]
    def matrix(node):
        if 'matrix' in node:return [[node['matrix'][c*4+r] for c in range(4)] for r in range(4)]
        x,y,z,w=node.get('rotation',[0,0,0,1]);s=node.get('scale',[1,1,1]);t=node.get('translation',[0,0,0])
        m=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),t[0]],
           [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),t[1]],
           [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),t[2]],[0,0,0,1]]
        for r in range(3):
            for c in range(3):m[r][c]*=s[c]
        return m
    def multiply(a,b):return [[sum(a[r][k]*b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]
    names=['Habitat_'+pathlib.Path(source).stem+'_Mesh_'+str(i) for i in range(len(doc['meshes']))]
    rows=[]
    def emit(mesh,m,group="",pivot=None):
        order=[0,2,1,3];ue=[[m[order[r]][order[c]] for c in range(4)] for r in range(4)]
        for r in range(3):ue[r][3]*=100
        row={'mesh':names[mesh],'matrix':[ue[c][r] for r in range(4) for c in range(4)]}
        if group and pivot:
            pp=[[pivot[order[r]][order[c]] for c in range(4)] for r in range(4)]
            for r in range(3):pp[r][3]*=100
            row.update(group=group,pivot=[pp[c][r] for r in range(4) for c in range(4)])
        rows.append(row)
    def visit(index,parent,group="",pivot=None):
        node=doc['nodes'][index];world=multiply(parent,matrix(node))
        if node.get('name','').startswith(('VehicleTrunk','VehicleWheel_')):group=node['name'];pivot=world
        if 'mesh' in node:
            ext=node.get('extensions',{}).get('EXT_mesh_gpu_instancing')
            if ext:
                values={k:accessor(v) for k,v in ext['attributes'].items()};counts={len(v) for v in values.values()};assert len(counts)==1
                for i in range(next(iter(counts))):
                    transform={field:values[key][i] for key,field in [('TRANSLATION','translation'),('ROTATION','rotation'),('SCALE','scale')] if key in values}
                    emit(node['mesh'],multiply(world,matrix(transform)),group,pivot)
            else:emit(node['mesh'],world,group,pivot)
        for child in node.get('children',[]):visit(child,world,group,pivot)
    for index in doc['scenes'][doc.get('scene',0)]['nodes']:visit(index,matrix({}))
    for i,mesh in enumerate(doc['meshes']):mesh['name']=names[i]
    doc['nodes']=[{'mesh':i,'name':name} for i,name in enumerate(names)]
    doc['scenes']=[{'nodes':list(range(len(names)))}];doc['scene']=0
    for key in ('extensionsUsed','extensionsRequired'):
        if key in doc:
            doc[key]=[x for x in doc[key] if x!='EXT_mesh_gpu_instancing']
            if not doc[key]:doc.pop(key)
    encoded=json.dumps(doc,separators=(',',':')).encode();encoded+=b' '*((-len(encoded))%4)
    destination=pathlib.Path(destination);destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_bytes(struct.pack('<IIIII',0x46546c67,2,28+len(encoded)+len(binary),len(encoded),0x4e4f534a)+encoded+struct.pack('<II',len(binary),0x004e4942)+binary)
    placements_path=pathlib.Path(placements_path);placements_path.parent.mkdir(parents=True,exist_ok=True)
    placements_path.write_text(json.dumps(rows,separators=(',',':')))
    return str(destination)

def expand_instances(source,destination):
    raw=pathlib.Path(source).read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    document=json.loads(raw[20:20+size])
    if 'EXT_mesh_gpu_instancing' not in document.get('extensionsUsed',[]):return str(source)
    binary=raw[28+size:]
    def values(index):
        accessor=document['accessors'][index];view=document['bufferViews'][accessor['bufferView']]
        if accessor['componentType']!=5126 or 'sparse' in accessor:raise ValueError('Unsupported instance accessor')
        count={'VEC3':3,'VEC4':4}[accessor['type']]
        offset=view.get('byteOffset',0)+accessor.get('byteOffset',0);stride=view.get('byteStride',count*4)
        return [list(struct.unpack_from('<'+'f'*count,binary,offset+i*stride)) for i in range(accessor['count'])]
    expanded=0
    for node in list(document['nodes']):
        extension=node.get('extensions',{}).pop('EXT_mesh_gpu_instancing',None)
        if not extension:continue
        attributes={k:values(v) for k,v in extension['attributes'].items()}
        counts={len(v) for v in attributes.values()}
        if len(counts)!=1:raise ValueError('Mismatched instance attributes')
        mesh=node.pop('mesh');children=node.setdefault('children',[])
        for i in range(next(iter(counts))):
            child={'name':node.get('name','Instance')+'_'+str(i),'mesh':mesh}
            for key,field in [('TRANSLATION','translation'),('ROTATION','rotation'),('SCALE','scale')]:
                if key in attributes:child[field]=attributes[key][i]
            children.append(len(document['nodes']));document['nodes'].append(child);expanded+=1
        if not node['extensions']:node.pop('extensions')
    for key in ('extensionsUsed','extensionsRequired'):
        if key in document:
            document[key]=[x for x in document[key] if x!='EXT_mesh_gpu_instancing']
            if not document[key]:document.pop(key)
    encoded=json.dumps(document,separators=(',',':')).encode();encoded+=b' '*((-len(encoded))%4)
    output=struct.pack('<IIIII',0x46546c67,2,28+len(encoded)+len(binary),len(encoded),0x4e4f534a)+encoded+struct.pack('<II',len(binary),0x004e4942)+binary
    destination=pathlib.Path(destination);destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(output)
    return str(destination)
