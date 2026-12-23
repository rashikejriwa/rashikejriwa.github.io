"""Build the fixed-camera Cycles lighting from the same geometry as the web preview."""
import bpy, json, sys, subprocess, base64
from pathlib import Path
from mathutils import Matrix, Vector
from math import sin, cos, pi

base = Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from miniatures import Kit, studio
data = json.loads(subprocess.check_output(['node',str(base/'geometry.cjs')]))
pitch = .263
frames = dict(car=(1375,505,156,160,5),pittsburgh=(640,667,720,340,3),hill=(1080,498,500,510,3),
              sf=(1340,200,420,260,3),nvidia=(1316,816,320,180,4))
bpy.context.preferences.filepaths.save_version=0

def topology(g):
    vertices, faces, lookup, ids = [], [], {}, []
    v=g['v']
    for i in range(0,len(v),3):
        key=tuple(round(x,5) for x in v[i:i+3])
        if key not in lookup:
            lookup[key]=len(vertices)
            vertices.append(Vector(key))
        ids.append(lookup[key])
    f=g['f'] or range(len(ids))
    for i in range(0,len(f),3):
        tri=tuple(ids[j] for j in f[i:i+3])
        if len(set(tri))==3:
            faces.append(tri)
    return vertices,faces

def render(area):
    cx,cy,w,h,scale=frames[area]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=16
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=4
    scene.render.resolution_x=w*scale
    scene.render.resolution_y=h*scale
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('Warm sky')
    scene.world.color=(.53,.53,.48)
    scene.render.image_settings.color_mode='RGB'
    origin=(cy-496)/sin(pitch)
    basis=Matrix(((1,0,0,-cx),(0,0,-1,origin),(0,1,0,0),(0,0,0,1)))
    kit=Kit(scene)
    if area=='car':
        x,y,z,angle=data['carPose']
        kit.tram(basis@Vector((x,y,z)),angle)
    if area=='hill':
        for name,x,y,angle in [('Intel',1091,497,-.075),('Microsoft',989,626,.1)]:
            kit.marker(name,basis@Vector((x,15 if name=='Microsoft' else 2,(y-496)/sin(pitch))),angle)
    blocks,cache,mats={},{},{}
    for item in data['objects']:
        if item['region']!=area: continue
        m=item['matrix']
        transform=basis@Matrix([m[i:i+4] for i in range(0,16,4)]).transposed()
        if item.get('text'):
            word=item['text']
            if word=='NVIDIA' and item['ink']!='ffffff':continue
            scale=transform.to_scale()
            placement=transform.normalized()
            wfactor,hfactor={'intel':(.64,.72),'NVIDIA':(.79,.68),'KIIN':(.52,.65)}.get(word,(.86,.65))
            kit.type(item['assembly']+' lettering',word,item['ink'],placement,scale.x*wfactor,scale.y*hfactor,.6 if word in ('NVIDIA','intel') else .2)
            continue
        key=str(item['id'])
        kind=data['geos'][key]['kind']
        if key not in cache: cache[key]=topology(data['geos'][key])
        verts,faces=cache[key]
        tint=item['color']
        pane=item.get('pane')
        if (tint,pane) not in mats:
            mat=bpy.data.materials.new(tint)
            mat.use_nodes=True
            shader=mat.node_tree.nodes.get('Principled BSDF').inputs
            shader['Base Color'].default_value=tuple((v/255)**2.2 for v in bytes.fromhex(tint))+(1,)
            shader['Roughness'].default_value=.68
            if tint=='ffb71d':
                shader['Metallic'].default_value=.44 if area=='pittsburgh' else .66
                shader['Base Color'].default_value=(1,.63,.001,1)
                if area=='pittsburgh':
                    shader['Emission Color'].default_value=(1,.49,.003,1)
                    shader['Emission Strength'].default_value=.24
            if pane is not None:
                shader['Base Color'].default_value=(.06,.025,.008,1)
                shader['Emission Color'].default_value=(1,.39,.045,1)
                shader['Emission Strength'].default_value=.06+pane*(.95 if area=='sf' else 2.3)
                nodes=mat.node_tree.nodes
                link=mat.node_tree.links.new
                coord=nodes.new('ShaderNodeTexCoord')
                sep=nodes.new('ShaderNodeSeparateXYZ')
                ramp=nodes.new('ShaderNodeValToRGB')
                link(coord.outputs['UV'],sep.inputs[0])
                link(sep.outputs['Y'],ramp.inputs['Fac'])
                stops=ramp.color_ramp.elements
                stops[0].color=(.21,.047,.005,1)
                stops[1].color=(.055,.011,.003,1)
                stops.new(.34).color=(1,.48,.045,1)
                stops.new(.68).color=(.48,.12,.01,1)
                link(ramp.outputs[0],shader['Emission Color'])
                if area=='sf' and not pane:
                    shader['Base Color'].default_value=(.014,.026,.032,1)
                    shader['Emission Strength'].default_value=.24
                    for stop in stops:
                        stop.color=(.1+.3*stop.position,.14+.4*stop.position,.16+.46*stop.position,1)
                    shader['Roughness'].default_value=.24
            mats[tint,pane]=mat
        radius=0
        if kind=='BoxGeometry':
            radius=min(.85,.26*min(transform.to_scale()))
            radius=round(radius,2)
        bucket=(item['assembly'],kind,radius)
        vs,fs,colors,slots=blocks.setdefault(bucket,([],[],[],{}))
        idx=slots.setdefault(mats[tint,pane],len(slots))
        n=len(vs)
        vs.extend(transform@v for v in verts)
        fs.extend((a+n,b+n,c+n) for a,b,c in faces)
        colors.extend([idx]*len(faces))
    for (name,kind,radius),(vs,fs,colors,slots) in blocks.items():
        mesh=bpy.data.meshes.new(kind)
        mesh.from_pydata(vs,[],fs)
        for mat in slots: mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',colors)
        if kind=='PlaneGeometry':
            uv=mesh.uv_layers.new(name='Window')
            for loop in mesh.loops:
                i=loop.vertex_index%4
                uv.data[loop.index].uv=(i%2,1-i//2)
        if kind in ('SphereGeometry','TubeGeometry','TorusGeometry'):
            mesh.polygons.foreach_set('use_smooth',[True]*len(fs))
        obj=bpy.data.objects.new(name,mesh)
        scene.collection.objects.link(obj)
        if radius:
            mod=obj.modifiers.new('Soft edges','BEVEL')
            mod.width=radius
            mod.segments=3
            mod.use_clamp_overlap=False
            mod.harden_normals=True
    # Keep lights relative to the model facades, independent of the crop center.
    anchors={'sf':(1350,269),'pittsburgh':(640,742),'hill':(1080,563),'nvidia':(1316,850)}
    if area=='car':
        offset=basis@Vector(data['carPose'][:3])
    else:
        x,y=anchors[area]
        offset=basis@Vector((x,0,(y-496)/sin(pitch)))
    studio(scene,{'sf':1.55,'nvidia':1.35,'hill':4.7,'pittsburgh':2.4,'car':.87}[area],offset)
    if area!='car':
        # Broad daylight reaches the long switchbacks and the bridge piers.
        bpy.ops.object.light_add(type='SUN')
        sky=bpy.context.object
        sky.name='Open sky fill'
        sky.data.energy=1.42 if area in ('hill','pittsburgh') else .93
        sky.data.color=(1,.94,.84)
        sky.data.angle=.72
        sky.rotation_euler=Vector((-.28,1,-.52)).to_track_quat('-Z','Y').to_euler()
    if area=='car':
        bpy.ops.object.light_add(type='AREA', location=(30,-285,40))
        fill=bpy.context.object
        fill.data.energy=138000
        fill.data.size=100
        fill.data.color=(1,.9,.68)
        fill.rotation_euler=(Vector((0,-123,32))-fill.location).to_track_quat('-Z','Y').to_euler()
    kit.export(base.parent/'world'/(area+'-parts.js'),basis)
    bpy.ops.object.camera_add(location=(0,-3200*cos(pitch),3200*sin(pitch)),rotation=(pi/2-pitch,0,0))
    cam=scene.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(w,h)
    cam.data.clip_end=6000
    png=base/(area+'.png')
    scene.render.filepath=str(png)
    bpy.ops.wm.save_as_mainfile(filepath=str(base/(area+'.blend')),compress=True)
    bpy.ops.render.render(write_still=True)
    encoded=base64.b64encode(png.read_bytes()).decode()
    (base.parent/'world'/(area+'-light.js')).write_text(
        f'lightRegion("{area}",[{cx},{cy},{w},{h}],"data:image/png;base64,{encoded}");\n')

for region in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else frames):
    render(region)
