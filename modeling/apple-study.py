"""Run blender -b --factory-startup -P modeling/apple-study.py."""
import sys,json,bpy
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
bpy.ops.wm.read_factory_settings(use_empty=True)
from cottage import pieces,compile_parts,M
from orchard import apple,positions
from web_mesh import export_parts
from math import sin
scene=bpy.context.scene
options={}
for style in ('B','C'):
    pieces.clear()
    for i,(u,v,z,size,tilt) in enumerate(positions):
        if i==3:continue
        frame=M.Translation((1125-1088+u,(490-370)/sin(.263)+v,z))@M.Rotation(tilt,4,'Y')@M.Scale(size,4)
        apple(i,frame,style)
    compile_parts(scene)
    options[style]=export_parts(scene,'hill',490,536,.263)
    for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
(base.parent/'world'/'fruit-models.js').write_text('const fruitModels='+json.dumps(options)+';\n')
