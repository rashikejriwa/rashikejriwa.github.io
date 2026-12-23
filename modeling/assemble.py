"""Assemble linked Blender models in their portfolio positions. Keep the .blend files together."""
import bpy, json, math, re, sys
from pathlib import Path
from mathutils import Matrix, Vector
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from miniatures import studio
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Warm sky')
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.film_transparent=True
scene.view_settings.look='AgX - Medium High Contrast'
pitch=.263
def place(x,y,z=0):
    return Matrix.Translation((x-793,(496-y)/math.sin(pitch),z))
for name in ('ellicott','bridge','pittsburgh','hill','sf','car','nvidia'):
    with bpy.data.libraries.load(str(base/(name+'.blend')),link=True) as (source,target):
        target.objects=list(source.objects)
    source_group=bpy.data.collections.new(name.title()+' source')
    for obj in target.objects:
        # Preserve fixtures that belong to the miniature. Each region's
        # photographic area lights are replaced by the common studio below.
        if obj and ((obj.type in {'MESH','FONT','CURVE'} and obj.name!='Plane')
                    or (obj.type=='LIGHT' and obj.data.type=='POINT')):
            source_group.objects.link(obj)
    assert len(source_group.objects)>0
    obj=bpy.data.objects.new(name.title(),None)
    obj.instance_type='COLLECTION'
    obj.instance_collection=source_group
    scene.collection.objects.link(obj)
    if name=='ellicott':
        tilt=math.atan2(167,math.hypot(542,10))-pitch
        obj.matrix_world=place(180,819,1)@Matrix.Rotation(tilt,4,'X')@Matrix.Rotation(math.atan2(10,542),4,'Z')
    else:
        source=(base.parent/'world'/(name+'-light.js')).read_text()
        cx,cy,_,_=json.loads(re.search(r'\[.*?\]',source)[0])
        obj.matrix_world=place(cx,cy)
studio(scene,7.2)
from daylight import cottage_daylight
cottage_daylight(scene, floor_z=-24)
bpy.ops.object.camera_add(location=(0,-4300*math.cos(pitch),4300*math.sin(pitch)),rotation=(math.pi/2-pitch,0,0))
cam=scene.camera=bpy.context.object
cam.data.type='ORTHO';cam.data.ortho_scale=1586;cam.data.clip_end=9000
scene.render.resolution_x=1586;scene.render.resolution_y=992;scene.render.resolution_percentage=100
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.clip_end=10000
for lib in bpy.data.libraries:lib.filepath='//'+Path(lib.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(base/'portfolio.blend'),relative_remap=False)
