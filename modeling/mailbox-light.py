"""High resolution detail of the original camera for the postcard close-up."""
from pathlib import Path
import base64
import bpy
root=Path(__file__).resolve().parent
scene=bpy.context.scene
r=scene.render
r.resolution_x=3600
r.resolution_y=2520
r.use_border=True
r.use_crop_to_border=True
r.border_min_x=.125
r.border_max_x=.5
r.border_min_y=0
r.border_max_y=.5
r.filepath=str(root/'mailbox-light.png')
scene.cycles.samples=12
bpy.ops.render.render(write_still=True)
data=base64.b64encode(Path(r.filepath).read_bytes()).decode()
(root.parent/'world'/'mailbox-light.js').write_text('const mailboxLight="data:image/png;base64,'+data+'";\n')
