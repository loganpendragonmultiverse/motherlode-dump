import argparse, json, sys
import bpy
from pathlib import Path
parser = argparse.ArgumentParser(description="Generate three original modular street props in a disposable Blender scene.")
parser.add_argument("output_dir", type=Path, help="A directory that does not yet exist.")
args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
if not bpy.app.background:
    parser.error("Run Blender with --background --factory-startup.")
base = args.output_dir.resolve()
base.mkdir(parents=False, exist_ok=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
parts={}
def box(name,loc,size,color,bevel=.03):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  m=o.modifiers.new('Soft manufactured edges','BEVEL');m.width=bevel;m.segments=2;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name)
 mat=bpy.data.materials.get(color) or bpy.data.materials.new(color);mat.diffuse_color=tuple(int(color[i:i+2],16)/255 for i in (1,3,5))+(1,);o.data.materials.append(mat);return o
for k in range(5):box('bench', (0,k*.115,.46), (1.85,.09,.065),'#916946',.014)
for k in range(4):box('bench',(0,.48,.68+k*.105),(1.85,.07,.085),'#916946',.014)
for x in [-.72,.72]:
 for y in [0,.42]:box('bench',(x,y,.23),(.065,.065,.46),'#35413d',.012)
 box('bench',(x,.47,.66),(.055,.06,.83),'#35413d',.01)
for x,y,sx,sy in [(0,-.47,1,.08),(0,.47,1,.08),(-.47,0,.08,.86),(.47,0,.08,.86)]:box('planter',(x,y,.35),(sx,sy,.7),'#9b9687',.025)
box('planter',(0,0,.59),(.85,.85,.06),'#413b2e',.01)
box('lamp',(0,0,2.8),(.10,.10,5.6),'#47534f',.018)
box('lamp',(.43,0,5.6),(.96,.08,.10),'#47534f',.015)
box('lamp',(.83,0,5.5),(.55,.30,.14),'#4b5651',.04)
box('lamp',(.83,0,5.41),(.45,.22,.03),'#dcd9b8',.01)
# Portable glTF plus compact geometry for the existing worker-based renderer.
for o in list(bpy.context.scene.objects):
 if o.type!='MESH':continue
 key=o.name.split('.')[0];o.data.calc_loop_triangles();out=parts.setdefault(key,{'position':[],'normal':[],'color':[]})
 color=o.data.materials[0].diffuse_color[:3]
 for tri in o.data.loop_triangles:
  for i in tri.vertices:
   p=o.matrix_world@o.data.vertices[i].co;n=o.matrix_world.to_3x3()@tri.normal
   out['position'] += [round(p.x,5),round(p.z,5),round(-p.y,5)]
   out['normal'] += [round(n.x,5),round(n.z,5),round(-n.y,5)]
   out['color'] += [round(c**2.2,5) for c in color]
(base/'StreetKitData.js').write_text('export default '+json.dumps(parts,separators=(',',':'))+';\n')
bpy.ops.wm.save_as_mainfile(filepath=str(base/'street-kit.blend'))
bpy.ops.export_scene.gltf(filepath=str(base/'street-kit.glb'),export_format='GLB')
print('Street kit exported', {k:len(v['position'])//9 for k,v in parts.items()})
