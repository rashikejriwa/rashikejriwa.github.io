"""Blender -b --python modeling/garden-study.py. The production scene stays untouched."""
import sys, struct, json, base64
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from cottage import *
dest=base.parent/'world'/'garden'
dest.mkdir(exist_ok=True)
from gardens import canopy,beds
styles=map(int,sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else range(4)
for style in styles:
 bpy.ops.wm.open_mainfile(filepath=str(base/'ellicott.blend'))
 scene=bpy.context.scene
 pieces.clear();mats.clear()
 for o in list(scene.objects):
  if o.name[:2] in ('13','14','15','16','17','19','10','11') or o.name in ('Maryland','Banks') or o.name.startswith('Tulip ·'):bpy.data.objects.remove(o,do_unlink=True)
  elif o.name.startswith('09'):
   hinge=mail@M.Translation((0,-25,32))
   o.matrix_world=hinge@M.Rotation(-1.94,4,'X')@hinge.inverted()@o.matrix_world
 for i,(x,y,s) in enumerate([(-71,16,1.18),(48,60,.82),(74,0,.69)]):canopy(style,x,y,s,i)
 beds(1 if style==3 else style)
 compile_parts(scene)
 bpy.context.view_layer.update()
 parts=[]
 for o in scene.objects:
  if o.type!='MESH' or not (o.name in pieces or o.name.startswith('09')):continue
  m=o.data;m.calc_loop_triangles()
  v=bytearray();idx=bytearray()
  for vertex in m.vertices:
   x,y,z=o.matrix_world@vertex.co
   v.extend(struct.pack('<hhh',round(x*128),round(z*128),round(-y*128)))
  for tri in m.loop_triangles:idx.extend(struct.pack('<HHH',*tri.vertices))
  parts.append([o.name.replace("Tulip · ","Bud "),base64.b64encode(v).decode(),base64.b64encode(idx).decode()])
 (dest/f'{style}.js').write_text('mountGarden('+str(style)+','+json.dumps(parts)+')')
 r=scene.render;r.resolution_x=1000;r.resolution_y=700;r.resolution_percentage=100
 scene.cycles.samples=8;scene.cycles.use_denoising=True
 r.filepath=str(dest/f'{style}.png')
 bpy.ops.render.render(write_still=True)
