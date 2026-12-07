import pathlib,tempfile,json,struct,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'Tools'))
from normalize_gltf import expand_instances,prepare_habitat

# A nonzero accessor offset and interleaved stride guard against silently moving
# every instance to the origin when translating the source extension.
binary=struct.pack('<8f',999,1,2,3,888,4,5,6)
doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(binary)}],
     'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':32,'byteStride':16}],
     'accessors':[{'bufferView':0,'byteOffset':4,'componentType':5126,'count':2,'type':'VEC3'}],
     'meshes':[{'primitives':[]}], 'nodes':[{'name':'grit','mesh':0,'translation':[10,20,30],
     'extensions':{'EXT_mesh_gpu_instancing':{'attributes':{'TRANSLATION':0}}}}],
     'scenes':[{'nodes':[0]}],'scene':0,'extensionsUsed':['EXT_mesh_gpu_instancing'],
     'extensionsRequired':['EXT_mesh_gpu_instancing']}
text=json.dumps(doc).encode();text+=b' '*((-len(text))%4)
raw=struct.pack('<IIIII',0x46546c67,2,28+len(text)+len(binary),len(text),0x4e4f534a)+text+struct.pack('<II',len(binary),0x004e4942)+binary
with tempfile.TemporaryDirectory() as tmp:
    source=pathlib.Path(tmp)/'source.glb';output=pathlib.Path(tmp)/'converted.glb';source.write_bytes(raw)
    expand_instances(source,output);result=output.read_bytes();length=struct.unpack_from('<I',result,12)[0]
    converted=json.loads(result[20:20+length])
    assert source.read_bytes()==raw
    assert len(result)==struct.unpack_from('<I',result,8)[0]
    assert result[28+length:]==binary
    assert converted['nodes'][0]['translation']==[10,20,30]
    assert converted['nodes'][0]['children']==[1,2] and 'mesh' not in converted['nodes'][0]
    assert converted['nodes'][1]['translation']==[1,2,3]
    assert converted['nodes'][2]['translation']==[4,5,6]
    assert 'extensionsRequired' not in converted
    placements=pathlib.Path(tmp)/'placements.json'
    prepare_habitat(source,output,placements)
    rows=json.loads(placements.read_text())
    assert len(rows)==2 and rows[0]['mesh']=='Habitat_source_Mesh_0'
    assert rows[0]['matrix'][12:15]==[1100,3300,2200]
    assert rows[1]['matrix'][12:15]==[1400,3600,2500]
    result=output.read_bytes();length=struct.unpack_from('<I',result,12)[0]
    converted=json.loads(result[20:20+length])
    assert len(converted['nodes'])==1 and result[28+length:]==binary
    assert source.read_bytes()==raw
print('PASS: glTF instance expansion preserves parent, transforms, binary and original source.')
