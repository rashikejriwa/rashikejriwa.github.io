"""Run with blender -b --python modeling/motion-light.py after rebuilding the models."""
from pathlib import Path
import base64, bpy, tempfile
base=Path(__file__).resolve().parent
dest=base.parent/'world'/'motion-light.js'
with tempfile.TemporaryDirectory() as tmp, dest.with_suffix('.tmp').open('w') as out:
 for region,prefix in [('ellicott',('09 ·','10 ·','11 ·','Maryland')),('nvidia',('Newton','Pip'))]:
  bpy.ops.wm.open_mainfile(filepath=str(base/(region+'.blend')))
  scene=bpy.context.scene
  for obj in scene.objects:
   if obj.name.startswith(prefix):
    obj.hide_render=True
  r=scene.render
  if region=='ellicott':
   r.resolution_x=3600
   r.resolution_y=2520
   r.use_border=r.use_crop_to_border=True
   r.border_min_x=.125
   r.border_max_x=.5
   r.border_min_y=0
   r.border_max_y=.5
  r.filepath=tmp+'/'+region+'.png'
  scene.cycles.samples=16
  bpy.ops.render.render(write_still=True)
  data=base64.b64encode(Path(r.filepath).read_bytes()).decode()
  out.write('const '+region+'Clean="data:image/png;base64,'+data+'";\n')
dest.with_suffix('.tmp').replace(dest)
