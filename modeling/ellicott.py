"""Rebuild with blender -b --factory-startup --python modeling/ellicott.py."""
import bpy, bmesh, random, math, os, base64, json, struct
from mathutils import Vector as V, Matrix as M, Euler
from math import pi, sin, cos, atan2, hypot
from pathlib import Path
base=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.resolution_x=1200
scene.render.resolution_y=860
scene.render.resolution_percentage=100
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('Warm sky')
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.image_settings.color_depth='8'
bpy.context.preferences.filepaths.save_version=0
import sys
sys.path.insert(0,str(base))
from cottage import *
from web_mesh import paint
def win(x,y,z,w,h,shutters=False):
 box(dark,x,y,z,w+3,2,h+3)
 for j in [-1,1]:
  for i in [-1,1]:
   box('ac663a' if i==1 else 'df964f',x+j*w*.23,y-1.1,z+i*h*.23,w*.42,.6,h*.43)
   box('ffd88a',x+j*w*.23-1,y-1.5,z+i*h*.23,w*.13,.2,h*.38)
  box(iv,x+j*(w/2+.5),y-1.7,z,1.7,2,h+3)
  box(iv,x,y-1.7,z+j*h/2,w,2,1.6)
  if shutters:
   xx=x+j*(w/2+4.7);box(sage,xx,y,z,6,2,h+3)
   for k in range(7):box('9faf7c',xx,y-1.2,z-h/2+2+k*(h-3)/6,5,.65,.8)
 box(iv,x,y-1.9,z,.85,1,h)
 box(iv,x,y-1.9,z,w,1,.95)
 box(white,x,y-2,z-h/2-1,w+6,4,1.5)
 box(iv,x,y-1.7,z+h/2+1.8,w+5,3,1.3)
part('01 · Weatherboard cottage',house)
box(siding,0,0,36,120,87,72)
prism(siding,[(-60,72),(60,72),(0,112)],-43.5,43.5)
for i in range(25):
 z=11+i*4
 box('dfbf95',0,-43.7,z,min(119,3*(111-z)),.9,.58)
 if z<72:
  for s in [-1,1]:box('e5bf8d',s*60,0,z,.8,87,.7)
for s in [-1,1]:
 box(iv,s*59,-44,37,3,3,73)
 win(s*34,-45,35,14,26)
win(0,-45,83,14,17,True)
part('02 · West windows',house@M.Translation((-60,0,0))@M.Rotation(-pi/2,4,'Z'))
for x in [-19,19]:win(x,0,37,14,27,True)
part('03 · Gables and roof tiles',house,.18)
for s in [-1,1]:
 angle=s*atan2(42,65)
 box('694634',s*32.5,0,91,79,100,4,(0,angle,0))
 for i in range(14):
  u=3+i*5.5
  box(['795840','79553b','795a45'][i%3],s*(u*cos(angle)+1),0,114.5-u*abs(sin(angle)),6.2,99,1.1,(0,angle*.89,0))
 for y in [-50,50]:
  box(iv,s*32.5,y,91,81,3.8,4.5,(0,angle,0))
  box(white,s*32.5,y*1.04,92,81,1.8,1.8,(0,angle,0))
 box(iv,65*s,0,69,4,99,4)
box('79503e',0,0,115,5,102,2)
box('af7350',34,25,92,11,14,30)
for z in [103,108]:box('b88564',34,25,z,14,17,2.4)
part('04 · Front door',house)
box(iv,0,-44,31,25,5,44)
box('733022',0,-47,31,19,2,41)
for x in [-4.3,4.3]:
 for z in [23,40]:
  box('93422a',x,-48.2,z,7,.8,14)
  box('803823',x,-48.8,z,5,.6,11)
ball(gold,7,-50,30,1.45)
for x in [-16,16]:
 box(wood,x,-46,38,4,4,9)
 box(light,x,-48,38,3.6,3,6)
 box(dark,x,-48,42,5,4,1.6)
part('05 · Porch and steps',house,.23)
box(sand,0,-55,6,92,25,12)
box(iv,0,-56,12,96,28,2)
for i in range(5):
 h=12-2.4*i
 box('c6996d',0,-72-4*i,h/2,34,4,h)
 box('f3d8ab',0,-72-4*i,h,35,4.6,.9)
for side in [-1,1]:
 for v in [18,44]:
  x=side*v
  box(white,x,-66,33,2.6,3,44)
  for z,w,h in [(18,4.6,11),(24,5,1.8),(50,4.5,3),(52,6,1.2)]:
   box(iv,x,-66,z,w,w,h)
 for x in range(21,44,3):box(iv,side*x,-66,20,1.25,1.4,14)
 for z in [14,27]:box(iv,31*side,-66,z,26,2.4,1.6)
 box(iv,17*side,-92,8,3.5,3.5,16)
 box(white,17*side,-92,16,4.3,4.3,2)
 beam(white,(side*17,-92,16),(side*18,-66,28),2.2,2.2)
 for i in range(5):box(iv,side*17,-72-i*4,19-2.4*i,1.2,1.2,14)
box(iv,0,-66,53,100,8,5)
box('70503a',0,-58,58,107,34,3,(.19,0,0))
for i in range(-6,7):box('987354',8*i,-58,59.6,1,34,1,(.19,0,0))
box(white,0,-75,54.5,103,2,2.2)
part('06 · Mailbox post',mail)
box(iv,0,9,32,6,6,64)
box(sand,0,9,6,7,7,11)
for z,w,h in [(4,8,6),(58,7,6),(62,9,2),(64,7,2)]:box(iv,0,9,z,w,w,h)
box(iv,0,-7,30,12,35,3)
beam(sand,(0,9,13),(0,-10,30),4)
part('07 · Enamel shell',mail,.23)
def shell(r):
 return [(-r,32),(r,32)]+[(r*cos(i*pi/48),44+r*sin(i*pi/48)) for i in range(49)]
prism(red,shell(11),-24,6)
prism('c84a35',shell(11.7),-25,-23.7)
prism('401b17',shell(10.4),-25.5,-24.9)
prism('bc3c29',shell(11.5),3,4.5)
for y in [-22,2]:ball(gold,11.4,y,34,.8,1,1)
part('08 · Raised signal flag',mail,.42)
box('d7361d',12,-19,52,1.9,2,20)
box('ec4222',12,-14,60,2,11,6)
ball(gold,13,-19,43,1.3,2,2)
part('09 · Hinged flap',mail@M.Translation((0,-25,32))@M.Rotation(1.94,4,'X'),.19)
outline=[(x,z-32) for x,z in shell(11.4)]
prism(red,outline,-.8,.8)
prism('c14b32',[(x*.91,z*.94) for x,z in outline],.81,1)
ball(gold,0,1.2,19,1.6,.7,1.6)
card=mail@M.Translation((0,-32,37.4))@Euler((-.4,-.19,.19)).to_matrix().to_4x4()
part('10 · Postcard',card,.07)
box(iv,0,0,0,23,.65,15)
part('11 · Chesapeake Bay illustration',card,0)
box('9ac4c6',0,-.38,-.85,21,.1,10.8)
box('fcdca7',0,-.45,2.5,21,.1,3.5)
box('5c9aab',0,-.48,-3,21,.1,6)
for i in range(30):box(random.choice(['ffe2a3','a8d6cc']),R(-9.6,9.6),-.56,R(-6,-.4),R(.3,1.6),.06,.13)
for x,k in [(-4,1),(1,.53)]:
 prism(white,[(x-3*k,-2),(x,-2),(x,4*k)],-.69,-.6)
 prism(iv,[(x+.25,-2),(x+2.3*k,-2),(x+.25,3*k)],-.69,-.6)
 box(wood,x,-.72,.65, .15,.11,6*k)
 prism(wood,[(x-2*k,-3),(x+2*k,-3),(x+3*k,-2.35),(x-3*k,-2.35)],-.75,-.62)
box(white,6,-.6,1,4,.28,2)
prism(red,[(3.4,2),(8.6,2),(6,3.6)],-.82,-.56)
for x in [4.6,6,7.4]:box(wood,x,-.82,.1,.36,.12,2.8)
# Label converted to real outlines for both Blender and the web.
font=bpy.data.curves.new('Postcard lettering','FONT');font.body='M A R Y L A N D';font.align_x='CENTER';font.size=1.79;font.extrude=.016
letter=bpy.data.objects.new('Maryland',font);scene.collection.objects.link(letter)
letter.matrix_world=card@M.Translation((0,-.45,5.16))@M.Rotation(pi/2,4,'X')
letter.data.materials.append(material(wood))
bpy.context.view_layer.objects.active=letter;letter.select_set(True)
bpy.ops.object.convert(target='MESH')
part('12 · Black-eyed Susans',None,0)
for i in range(12):
 x=-91+(i%5)*9+R(-2,2);y=-73-(i//5)*12;z=R(14,22)+.29*(x+105)
 beam('7d8624',(x,y,1),(x,y,z),.8)
 for j in [-1,1]:ball('8b922f',x+j*2,y,z*.48,1.8,1.4,5,(0,j*.64,0))
 for j in range(11):
  a=j*tau/11
  ball('ffbf10' if j%2 else 'ffcd15',x+4*sin(a),y+.85*cos(a),z+3.4*cos(a),1.34,.89,3.22,(-.18,a,0),8)
 ball('422315',x,y-1.3,z,2.45,2,2.45)
from gardens import layered_tree,beds
layered_tree('14 · Maple',-71,16,1.18)
layered_tree('15 · Rear canopy',48,60,.82)
layered_tree('16 · Side garden',74,0,.69)
beds(1)
part('18 · Winding garden path',None,.45)
# Level sandstone pavers. Centreline bends from the porch to the bridge landing.
def arc(t):
 return 10+105*math.sin(t), -120+112*(1-math.cos(t))
for i in range(18):
 a=-.46+i*.125
 for j in [-1,0,1]:
  u=a+.018*(j%2)
  x,y=arc(u);angle=atan2(112*sin(u),105*cos(u))
  size=hypot(112*sin(u),105*cos(u))*.124-j*1.45
  box(random.choice(['efd2a7','e9c09a','f2dbb0']),x-j*13*sin(angle),y+j*13*cos(angle),-.1,size,12.9,2,(0,0,angle))
for x in [25,41,57]:
 for y in [-92,-79]:box('f2d1ab',x,y,-.2,15.6,12.8,2)
compile_parts(scene)
for o in scene.objects:o.select_set(True)
bpy.context.view_layer.update()
print('Exporting web assets',flush=True)
bpy.ops.export_scene.gltf(filepath=str(base/'ellicott.glb'),export_format='GLB',export_apply=True,export_yup=True)
# Pack an offline preview with millimetre-scale coordinates and per-corner normals.
deps=bpy.context.evaluated_depsgraph_get()
parts=[]
for o in scene.objects:
 if o.type!='MESH':continue
 ev=o.evaluated_get(deps);m=ev.to_mesh();m.calc_loop_triangles()
 mt=ev.matrix_world;normal=mt.to_3x3().inverted().transposed()
 buf=bytearray();idx=bytearray();keys={}
 for tri in m.loop_triangles:
  rgb=paint(m.materials[tri.material_index])
  for k in tri.loops:
   pos=mt@m.vertices[m.loops[k].vertex_index].co
   n=(normal@m.corner_normals[k].vector).normalized()
   key=struct.pack('<hhhbbb',*(round(j*128) for j in (pos.x,pos.z,-pos.y)),*(round(j*127) for j in (n.x,n.z,-n.y)))+rgb
   if key not in keys:
    keys[key]=len(keys);buf.extend(key)
   idx.extend(struct.pack('<H',keys[key]))
 parts.append([o.name,base64.b64encode(buf).decode(),base64.b64encode(idx).decode()])
 ev.to_mesh_clear()
(base.parent/'world'/'ellicott-data.js').write_text('const ellicottMeshes='+json.dumps(parts)+';\n')
print('Export completed',flush=True)
def point(o,q):o.rotation_euler=(V(q)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-550,220))
cam=scene.camera=bpy.context.object
cam.data.type='ORTHO';cam.data.ortho_scale=323;cam.data.clip_end=1500;point(cam,(10,-8,53))
from miniatures import studio
studio(scene,1,facade=house)
for x in (-16,16):
 bpy.ops.object.light_add(type='POINT',location=house@V((x,-52,38)))
 lamp=bpy.context.object
 lamp.name='Cottage · porch sconce'
 lamp.data.color=(1,.46,.12)
 lamp.data.energy=680
 lamp.data.shadow_soft_size=2.5
bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-.2))
bpy.context.object.data.materials.append(material('fffdf7'))
floor_mat=bpy.context.object.data.materials[0]
floor_shader=floor_mat.node_tree.nodes.get('Principled BSDF')
floor_shader.inputs['Emission Color'].default_value=(1,1,1,1)
floor_shader.inputs['Emission Strength'].default_value=.38
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
scene.render.filepath=str(base/'ellicott.png')
scene.render.resolution_y=840
bpy.ops.wm.save_as_mainfile(filepath=str(base/'ellicott.blend'))
bpy.ops.render.render(write_still=True)

# Keep the browser texture in sync with this camera render.
import runpy
runpy.run_path(str(base/'pack-light.py'))
