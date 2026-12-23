"""Build one section at a time, in a common Blender coordinate system."""
import bpy,sys,math,struct,json,base64,random
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
from cottage import *
from miniatures import Kit,studio
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.world=bpy.data.worlds.new('Warm sky')
scene.render.image_settings.color_mode='RGB'
pitch=.263
s=sin(pitch)
def P(x,y,h=0):return V((x,(496-y)/s,h))
def frame(x,y,h=0,a=0):return M.Translation(P(x,y,h))@M.Rotation(a,4,'Z')
def local(x,y,h=0,a=0):return M.Translation((x,y,h))@M.Rotation(a,4,'Z')
kit=Kit(scene)
region=sys.argv[-1]
study=next((v.split('=')[1] for v in sys.argv if v.startswith('--tree=')),None)
if study:assert region=='hill' and study in ('A','B')
asset='tree-'+study if study else region
frames={'car':(1307,554,470,682,4,12),'pittsburgh':(707,650,568,268,5,2.1),'hill':(1088,490,490,536,4,4.7),'sf':(1355,190,430,320,5,1.65),'nvidia':(1300,806,368,186,4,1.25),'bridge':(430,745,432,252,4,1.65)}
cx,cy,w,h,res,k=frames[region]
from gardens import layered_tree,shrub,tulip

def buds(name,x,y,h,scale,count=3):
 for i in range(count):
  dx=(i-(count-1)/2)*6.6*scale
  f=frame(x+dx,y,h+(2.8*scale if i==1 else 0))
  tulip(name+' '+str(i),f@M.Scale(scale,4),i)

def garden(name,x,y,r,flowers=False):
 part(name,frame(x,y),0)
 shrub(0,0,0,r,int(x)%3)
 if flowers:buds(name,x,y+.15*r,.8*r,min(.78,r*.074),2)

# Shared limestone at the landing and the first courses of Lombard Street.
campus_stone=['dfc9a9','ead6bc','e5ceb2']
def pavement(name,points,width,rows=3,curbs=True):
 field,trim=(campus_stone,['efdab7','e3cbab','f4dfbc']) if region=='pittsburgh' else (['e3bb93','eac79e','e5be95'],['efd2a7','e9c09a','f2dbb0'])
 # Each adjacent pair shares a cross-section, including the approach to the deck.
 part(name,None,.23)
 pts=[P(*v) for v in points]
 sections=[]
 for j,p in enumerate(pts):
  t=pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]
  n=V((-t.y,t.x,0)).normalized()
  sections.append((p,n))
 for i,((p,n),(q,m)) in enumerate(zip(sections,sections[1:])):
  length=(q-p).length
  count=max(1,round(length/11))
  for j in range(count):
   for row in range(-1 if curbs else 0,rows+int(curbs)):
    edge=row in (-1,rows)
    a=(row/rows-.5)*width;b=a+width/rows
    if row==-1:a=b-4
    if row==rows:b=a+4
    def pt(t,d):return (p+n*d).lerp(q+m*d,t)
    slab([pt(j/count,a),pt((j+1)/count,a),pt((j+1)/count,b),pt(j/count,b)],random.choice(trim if edge else field),6 if edge else 4,1 if edge else 0)
def slab(points,c,d,lift=0):
 geom(c,[p+V((0,0,z)) for z in (lift-d,lift) for p in points],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
west=(311,799,2);east=(549,744,2)
def bridge():
 # The last row of the garden is staggered. Match its three individual ends,
 # including the cottage's own camera correction, instead of overlaying a ramp.
 tilt=atan2(167,hypot(542,10))-pitch
 cottage=frame(180,819,1)@M.Rotation(tilt,4,'X')@M.Rotation(atan2(10,542),4,'Z')
 def last_tile(j,side):
  u=-.46+17*.125+.018*(j%2)
  theta=atan2(112*sin(u),105*cos(u))
  size=hypot(112*sin(u),105*cos(u))*.124-j*1.45
  off=j*13+side*6.5
  p=V((10+105*sin(u),-8-112*cos(u),.9))
  return cottage@(p+V((cos(theta),sin(theta),0))*(size/2-.42)+V((-sin(theta),cos(theta),0))*off)
 A=P(*west);B=P(*east);v=B-A;length=v.length
 axis=M.Translation(A)@M.Rotation(atan2(v.y,v.x),4,'Z')
 tangent=v.normalized()
 normal=V((-tangent.y,tangent.x,0))
 def approach(j,side,u):
  offset=j+side*.5
  start=last_tile(j,side)
  if u>0 and abs(offset)<1:
   start=(start+last_tile(j+side,-side))*.5
  end=A+normal*(offset*44/3)
  control=start+V((-.155,.988,.033))*(29+offset*6)
  before=end-tangent*(25+offset*6)
  return start*(1-u)**3+control*(3*u*(1-u)**2)+before*(3*(1-u)*u*u)+end*u**3
 part('01 · Sandstone garden bend',None,.37)
 for j in (-1,0,1):
  for k in range(6):
   lo=k/6;hi=(k+1)/6
   slab([approach(j,-1,lo),approach(j,-1,hi),approach(j,1,hi),approach(j,1,lo)],['e8cba8','ecd1b2','eacbac'][(j+k)%3],3.2)
 part('01 · Sandstone bed',None,0)
 for k in range(6):
  lo=k/6;hi=(k+1)/6
  slab([p-V((0,0,.5)) for p in (approach(-1,-1,lo),approach(-1,-1,hi),approach(1,1,hi),approach(1,1,lo))],'c6a582',4)
 part('01 · Planted bank',None,0)
 for j in (-1,1):
  for k in range(27):
   u=k/26
   p=approach(j,j,u)+V((-j*2.7,0,-1.7))
   ball('82952d',*p,5,6,2.55,n=16)
 for i,(x,y,r) in enumerate([(316,814,5),(321,813,6),(326,811,6),(281,801,8)]):
  garden('01 · Bank boxwood '+str(i),x,y,r,i==2)
 # Painted steel, with a small diffuse fill for the shadow sides of plates.
 paint='ffd200';rim='ffe325';steel='c17d20';honey='e69a20'
 for color,power in [(paint,.32),(rim,.36),(steel,.035),(honey,.055)]:
  node=material(color).node_tree.nodes.get('Principled BSDF')
  node.inputs['Emission Color'].default_value=(1,.8,0,1)
  node.inputs['Emission Strength'].default_value=power
  node.inputs['Roughness'].default_value=.42
  if color in (paint,rim):
   node.inputs['Metallic'].default_value=.42
   node.inputs['Specular IOR Level'].default_value=.23
 def level(x):return 11*sin(pi*x/length)
 part('01 · Octagonal pylons',axis,.22)
 for x in (0,length):
  for side in (-1,1):
   y=side*23
   for z,r,h,c in [(-3,5.8,5,steel),(2,5.2,13,paint),(15,5.9,1.5,rim),(16.5,5.5,1,paint),(17.5,4.6,1,rim)]:
    drum(c,x,y,z,r,h,n=8)
   box('82541d',x,y+side*4.94,8,3.6,.45,6)
   for z in (6.4,8,9.6):box(rim,x,y+side*5.2,z,2.65,.3,.38)
 part('02 · Cottage bank',axis,.6)
 for x in (0,):
  for j in range(4):box(['a97d55','bb9164'][j%2],x,0,-19+j*4,19,59-j,3.95)
  box(sand,x,0,-5,21,59,3)
 # Two towers sit directly over their own cutwater piers.
 towers=[length*.235,length*.65]
 # Campus edge runs straight into the last deck panel, with no projecting support.
 part('02 · Flush landing',axis,.18)
 box('e6c49b',length,0,-1.8,12,48,3.5)
 # Tapered masonry courses with chamfered cutwaters and a dressed coping.
 def course(x,z,w,d,h,c):
  ends=[(-w,-d+6),(-w+6,-d),(w-6,-d),(w,-d+6),(w,d-6),(w-6,d),(-w+6,d),(-w,d-6)]
  geom(c,[(x+u,v,k) for k in (z,z+h) for u,v in ends],
       [tuple(range(8)),tuple(range(8,16))]+[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)])
 part('03 · Ashlar and cutwaters',axis,.42)
 for x in towers:
  for j in range(5):
   w=17-j*.65;d=38-j*.85
   course(x,-23+j*5,w,d,4.95,['b78d65','b99169','c69b71','cda47a','d0a87b'][j])
   for side in (-1,1):
    for k in range(-2,3):
     box('98714d',x+w*side,11*k+(j%2)*4,-20.6+j*5,.25,.39,4.72)
    box('98714d',x+(j%2-.5)*6,d*side,-20.6+j*5,.46,.25,4.65)
  course(x,2,16,36,2.7,'ebc68c')
  for y in (-23,23):
   box(steel,x,y,5.1,12,11,1.5)
   for u in (-3,0,3):ball('82551a',x+u,y,6,1.25,4,1.25,n=5)
 part('04 · Plate girders and walks',axis,.16)
 for i in range(56):
  x=i*length/56;u=(i+1)*length/56
  for a,b,c in [(-22,-14,'efd3a8'),(-14,14,'bc9668'),(14,22,'efd3a8')]:
   slab([V((x,a,level(x))),V((u,a,level(u))),V((u,b,level(u))),V((x,b,level(x)))],c,2)
  for sign in (-1,1):
   y=sign*23
   for z,wid,c in [(-4,1.4,steel),(-2,3.7,paint),(.65,1.8,rim),(8,1.04,paint),(10,1.48,rim)]:
    beam(honey if sign>0 and z>0 else c,(x,y,level(x)+z),(u,y,level(u)+z),wid)
   box(honey if sign>0 else paint,x,y,level(x)+5,.82,1.2,10)
   if i%2==0:
    box(rim,x,y+sign*2,level(x)-1.6,.78,.54,4.8)
    ball(steel,x,y+sign*2.4,level(x)-1.35,.54,n=5)
   beam(rim,(x,sign*14,level(x)+.3),(u,sign*14,level(u)+.3),1)
 # Sloped flanges, cover plates and rows of rivets on the two portals.
 rise=76
 for idx,x in enumerate(towers):
  h=level(x)+rise
  part('05 · Battered towers '+str(idx),axis,.22)
  for side in (-1,1):
   y=side*23
   prism(paint,[(x-5.4,5),(x+5.4,5),(x+3.1,h),(x-3.1,h)],y-3.6,y+3.6)
   for sign in (-1,1):
    beam(rim,(x+sign*5.3,y,5),(x+sign*3.2,y,h),1.35,8.6)
    for j in range(12):
     t=j/12
     ball(steel,x+sign*(4.7-t*2),y+side*3.81,7+t*(h-5),.45,n=5)
   for z,w,d in [(7,13,3),(level(x)+3,12,2),(h-6,9,1.6),(h,10,2.8)]:
    box(paint,x,y,z,w,10,d)
    box(rim,x,y,z+d*.5,w+.4,10.5,.7)
   ball(steel,x,y,h-1.5,3.3,5,3.3)
   ball(rim,x,y+side*5,h-1.5,1.95,.55,1.95)
  # Five open panels between the curved lower chord and the flat top.
  def arch(u):return (x,u,h-10.5-14*(u/23)**2)
  for j in range(36):beam(paint,arch(-23+46*j/36),arch(-23+46*(j+1)/36),2.65,4.1)
  box(paint,x,0,h-2.5,5,46,3.6)
  box(rim,x,0,h-.65,5.5,46,.83)
  for u in (-15,-5,5,15):beam(paint,arch(u),(x,u,h-3),1.85,3.6)
 # The chain is made of pairs of flat eyebars sharing a pin at each hanger.
 for sign in (-1,1):
  y=sign*23
  part('06 · Pinned eyebars '+str(sign),axis,.15)
  for i,(a,b) in enumerate(zip([0,*towers],[*towers,length])):
   za=level(a)+(rise-1.5 if a else 10);zb=level(b)+(rise-1.5 if b<length else 10)
   def joint(t):return V((a+t*(b-a),y,za+(zb-za)*t-4*t*(1-t)*[10,43,16][i]))
   count=[7,14,10][i]
   for j in range(count):
    p=joint(j/count);q=joint((j+1)/count)
    for offset in (-1.15,1.15):
     dy=y+offset
     prism(paint,[(p.x,p.z-1.82),(q.x,q.z-1.82),(q.x,q.z+1.82),(p.x,p.z+1.82)],dy-.76,dy+.76)
     beam(rim,(p.x,dy,p.z+1.67),(q.x,dy,q.z+1.67),.69)
    if j:
     beam(paint,(p.x,y,level(p.x)),p,1.34)
     ball(paint,*p,2.26,2.46,2.26,n=5)
     ball(steel,p.x,y+sign*2.35,p.z,1.34,.56,1.13,n=5)
     ball(rim,p.x,y+sign*2.81,p.z,.65,.22,.57,n=5)
     # Set a pearl lamp into the visible face of each suspension pin.
     if sign<0:ball('ffdfa1',p.x,y-3.25,p.z,1.35,.8,1.35,n=12)
 for i,(x,y) in enumerate([(270,808),(327,809)]):garden('07 · Riverbank '+str(i),x,y,7+i*.72,i%2==0)

 # A cut edge of opaque, matte blue-green water with only soft contact shading.
 part('08 · River',None,0)
 shore=[(292,790),(313,756),(360,742),(406,739),(456,720),(524,711),(594,717),(618,743),(591,766),(546,783),(513,798),(462,801),(417,815),(362,819),(308,813)]
 controls=[P(x,y,-15.6) for x,y in shore]
 ring=spline([controls[-1]]+controls+controls[:2],10)[10:-11]
 count=len(ring)
 geom('83c0bf',ring+[v-V((0,0,1.9)) for v in ring],[tuple(range(count)),tuple(range(count,2*count))]+[(j,(j+1)%count,(j+1)%count+count,j+count) for j in range(count)])
 water=material('83c0bf')
 nodes=water.node_tree.nodes
 surface=nodes.get('Principled BSDF')
 surface.inputs['Specular IOR Level'].default_value=0
 surface.inputs['Roughness'].default_value=1
 surface.inputs['Base Color'].default_value=(.066,.17,.18,1)
 surface.inputs['Emission Color'].default_value=(.16,.36,.38,1)
 surface.inputs['Emission Strength'].default_value=.94
 # Occlude the diffuse return only near the piers, leaving the shore opaque.
 contact=nodes.new('ShaderNodeAmbientOcclusion')
 contact.inputs['Distance'].default_value=9
 contact.samples=8
 power=nodes.new('ShaderNodeMapRange')
 power.inputs['To Min'].default_value=.25
 power.inputs['To Max'].default_value=.94
 water.node_tree.links.new(contact.outputs['AO'],power.inputs['Value'])
 water.node_tree.links.new(power.outputs['Result'],surface.inputs['Emission Strength'])

def render():
 globals()[region]()
 # Fillet groups may take every solid from a parent.
 for name in [key for key,data in pieces.items() if not data[0]]:
  del pieces[name]
 compile_parts(scene)
 if region=='pittsburgh':
  from campus_collections import organize
  organize(scene)
 if region=='sf':
  # Scale about the exact top of Lombard, including the porch lights.
  pivot=P(*crest)
  grow=M.Translation(pivot)@M.Scale(1.065,4)@M.Translation(-pivot)
  for obj in scene.objects:
   if obj.type=='LIGHT':
    # Porch lights are already stored relative to the camera.
    obj.location=grow@(obj.location+P(cx,cy))-P(cx,cy)
    obj.data.energy*=1.065**2
    obj.data.shadow_soft_size*=1.065
   else:
    obj.matrix_world=grow@obj.matrix_world
 origin=P(cx,cy)
 for obj in list(scene.objects):
  if obj.type in ('MESH','FONT'):obj.matrix_world=M.Translation(-origin)@obj.matrix_world
 studio(scene,k,P(1375 if region=='car' else cx,{'pittsburgh':725,'hill':500,'sf':269,'nvidia':850,'car':537}.get(region,cy))-origin)
 from daylight import cottage_daylight
 cottage_daylight(scene, -24 if region=='bridge' else -6)
 if region=='pittsburgh':
  # Light through the Mall and across the copper roof.
  bpy.ops.object.light_add(type='AREA',location=P(924,749,180)-origin)
  fill=bpy.context.object
  fill.name='Mall · reflected daylight'
  fill.data.energy=159000;fill.data.shape='DISK';fill.data.size=115
  fill.data.color=(1,.91,.77)
  fill.rotation_euler=(P(776,715,44)-origin-fill.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add(location=(0,-3200*cos(pitch),3200*s),rotation=(pi/2-pitch,0,0))
 cam=scene.camera=bpy.context.object
 cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h);cam.data.clip_end=7000
 scene.render.resolution_x=w*res;scene.render.resolution_y=h*res;scene.render.resolution_percentage=100
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.clip_end=7500
   area.spaces.active.region_3d.view_perspective='CAMERA'
 bpy.ops.wm.save_as_mainfile(filepath=str(base/(asset+'.blend')),compress=True)
 from web_mesh import export_parts
 parts=export_parts(scene,region,w,h,pitch)
 # Moving fruit is shaded independently, leaving clean leaves after a drop.
 if region=='hill':
  for o in scene.objects:
   if o.name.startswith('35 · Orchard fruit'):o.hide_render=True
 png=base/(asset+'.png');scene.render.filepath=str(png)
 bpy.ops.render.render(write_still=True)
 web=base.parent/'world'
 payload=[region,cx,cy,parts]
 if region=='hill' and not study:(web/'walk.js').write_text('walkShadow('+json.dumps([list(x) for x in scene['walk_centers']])+');\n')
 (web/(asset+'-parts.js')).write_text('mountBlender('+json.dumps(payload)+');\n')
 (web/(asset+'-light.js')).write_text('lightRegion('+json.dumps(region)+','+json.dumps([cx,cy,w,h])+',"data:image/png;base64,'+base64.b64encode(png.read_bytes()).decode()+'");\n')

def drum(c,x,y,z,r,h,rt=None,n=48):
 pts=[(x+a*cos(tau*i/n),y+a*sin(tau*i/n),b) for a,b in [(r,z),(rt if rt!=None else r,z+h)] for i in range(n)]
 geom(c,pts,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def sash(x,y,z,w,h,trim=iv,lamp='ac663a',arch=False):
 box(trim,x,y,z,w+1.8,1.3,h+1.6)
 box(dark,x,y-.75,z,w,1,h)
 box('81462b',x,y-1.3,z,w-1,.34,h-1)
 for side in (-1,1):
  box(lamp if lamp!='ac663a' else 'd5803c',x+side*w*.22,y-1.5,z-h*.18,w*.32,.22,h*.51)
  box('f6b356',x+side*w*.22,y-1.5,z+h*.24,w*.32,.22,h*.34)
 if arch:
  for c,d,r in [(trim,.76,w/2+.9),(dark,1.3,w/2),(lamp,1.5,w/2-.55)]:
   prism(c,[(x+r*cos(i*pi/16),z+h/2+r*sin(i*pi/16)) for i in range(17)],y-d,y)
  box(wood,x,y-1.6,z+h/2,w,.5,.72)
 box(wood,x,y-1.6,z,.56,.52,h)
 box(wood,x,y-1.6,z+1,w,.52,.68)
 box(trim,x,y-1,z-h/2-.8,w+3,2.8,1.1)
def gable(w,d,z,r,c,roof='537661',seam='709078'):
 prism(c,[(-w,z),(w,z),(0,z+r)],-d,d)
 for a in (-1,1):
  angle=a*atan2(r,w)
  box(roof,a*w/2,0,z+r/2,hypot(w,r)+5,2*d+6,3,(0,angle,0))
  for j in range(-d,d+1,4):beam(seam,(0,j,z+r+1.6),(a*(w+1),j,z+.9),.72)
  beam(iv,(0,-d-3,z+r),(a*(w+2),-d-3,z-1),2.6)
  beam(sand,(0,-d-2,z+r-4),(a*(w-3),-d-2,z-2),1)
# Split by physical radius so a thin muntin cannot clamp a stone pier's bevel.
import cottage as forms
def box(c,x,y,z,w,d,h,rot=(0,0,0)):
 if region!='pittsburgh':
  return forms.box(c,x,y,z,w,d,h,rot)
 smallest=min(dim*forms.X.col[i].to_3d().length for i,dim in enumerate((w,d,h)))
 if smallest<.7:
  return forms.box(c,x,y,z,w,d,h,rot)
 radius=.14 if smallest<1.3 else .29 if smallest<2.5 else .53 if smallest<5 else .88
 old=forms.vs,forms.fs,forms.cs
 parent=next(k for k,v in pieces.items() if v[0] is forms.vs)
 group=pieces.setdefault(parent+' · fillet '+str(radius),([],[],[],radius))
 forms.vs,forms.fs,forms.cs=group[:3]
 forms.box(c,x,y,z,w,d,h,rot)
 forms.vs,forms.fs,forms.cs=old

def campus_light(name,position,power,radius,tint):
 # Local warm sources, stored in the same camera-relative space as the meshes.
 data=bpy.data.lights.new(name,'POINT')
 data.energy=power
 data.shadow_soft_size=radius
 data.color=tint
 obj=bpy.data.objects.new(name,data)
 scene.collection.objects.link(obj)
 obj.location=position-P(cx,cy)

def campus():
 # The Mall elevation. Local Y runs from the recessed entrance to the stack.
 # A rigid rotation and an orthogonal axis system for the entire building.
 # Keep the foot of the staircase aligned with the promenade.
 hall_scale=.85
 F=frame(782.5,710.7,.77,-.375)@M.Scale(hall_scale,4)@M.Diagonal((1.16,1,1.31,1))
 amber=material('cb9017').node_tree.nodes.get('Principled BSDF')
 amber.inputs['Emission Color'].default_value=(1,.49,.16,1)
 amber.inputs['Emission Strength'].default_value=1.35
 T=F@local(2,80)@M.Diagonal((1.12,1.28,.87,1))
 brick='e9d5a9';stone='faebca';sand='d2b98f';terra='996539';patina='406955';bronze='312319'
 def arc(x,z,r,n=24):
  return [(x+r*cos(i*pi/n),z+r*sin(i*pi/n)) for i in range(n+1)]
 def molding(x,z,r,w,y,c):
  prism(c,arc(x,z,r+w)+arc(x,z,r)[::-1],y,y+1.5)
 def glass_arch(x,y,z,r):
  prism(bronze,arc(x,z,r),y,y+1)
  prism('a66b3c',arc(x,z,r-.65),y-.25,y)
  for j in (-1,1):
   dx=j*r*.34
   height=math.sqrt((r-.6)**2-dx*dx)
   box(bronze,x+dx,y-.5,z+height/2,.44,.5,height)
  box(bronze,x,y-.54,z,2*r,.7,.82)
 part('11 · Buff brick and vaulted entrance',F,.20)
 box(brick,0,10,32,92,70,64)
 for side in (-1,1):
  x=side*31
  box(brick,x,-35,32,30,20,64)
  for u in (21,39):
   box(stone,side*u,-46.7,32,8.2,4.3,57)
   for z,w,h in [(5,9,3),(58,9,2),(60,10,1)]:
    box(stone,side*u,-46,z,w,4.6,h)
  for z,w,h,c in [(2,32,4,sand),(5,32,1.6,stone),(61,31,2,stone),(63,32,1.5,bronze),(65,33,2,patina)]:
   box(c,x,-39,z,w,19,h)
 # Hollow barrel vault, concentric limestone moldings and five relief panels.
 prism(brick,[(16,43)]+arc(0,43,16)[1:]+[(-16,64),(16,64)],-45,-24)
 for r,w,y,c in [(16,1,-46,stone),(17,1,-46.5,sand),(18,.8,-47,stone)]:
  molding(0,43,r,w,y,c)
  for a in (-1,1):box(c,a*(r+w/2),y+.75,24,w,1.5,38)
 for y in (-44,-39,-34):molding(0,43,15.2,.85,y,'d7ac7e')
 molding(0,43,9,6.35,-35,terra)
 for j in range(1,8):
  t=pi*j/8
  beam('dd9965',(9*cos(t),-35.2,43+9*sin(t)),(15*cos(t),-35.2,43+15*sin(t)),.4)
 # Short front ridge transitions to a hipped roof behind the pediment.
 prism(brick,[(-47,64),(47,64),(0,86)],-46,-43)
 for side in (-1,1):
  p=V((0,-49,87));q=V((49*side,-49,64));r=V((49*side,46,64));u=V((0,-22,87))
  slab([p,q,r,u],patina,2.6)
  beam('6c9370',p,q,2.1)
  beam(stone,(0,-48,83.7),(45*side,-48,62.5),1.45)
  beam(patina,q,r,2.5)
  # Standing seams run down the pitch, stopping at the hip.
  beam('739162',u,r,1.18)
  for i in range(1,12):
   fraction=i/12
   eave=q.lerp(r,fraction)
   high=p+(u-p).normalized()*(eave.y-p.y) if eave.y<u.y else u.lerp(r,(eave.y-u.y)/(r.y-u.y))
   beam('698d74',high,eave,.53)
  beam('d5b58d',(46*side,-46,62),(46*side,45,62),2.4)
  beam('ffebc6',(0,-49,84.6),(46*side,-49,63.3),1.75)
 # The two roof planes meet the tower behind the shortened ridge.
 geom('557748',[(0,-22,87),(-49,46,64),(49,46,64),(0,-22,85),(-49,46,62),(49,46,62)],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)])
 beam('6d8a5a',(0,-49,87),(0,-22,87),1.8)
 # A continuous recessed field follows the arch and the slopes of the gable.
 def low(x):return 43+math.sqrt(max(0,20**2-x*x))
 def high(x):return 80.5-abs(x)*.47
 edge=[(i,low(i)) for i in range(-20,21)]
 prism('d5b889',edge+[(20,high(20)),(0,high(0)),(-20,high(-20))],-46.48,-45.8)
 for x in (-19,-11,-4,4,11,19):
  box(stone,x,-46.76,(low(x)+high(x))/2,.98,.92,high(x)-low(x))
 molding(0,43,18.9,1.3,-47.08,stone)
 for a in (-1,1):
  beam(stone,(0,-46.85,80.8),(20*a,-46.85,71.4),1.2)
 # Cast copper fascia, shadow line, raking cornice.
 part('11 · Folded copper and limestone eaves',F,.23)
 for side in (-1,1):
  for off,d,z,c in [(-49,2.1,85.6,'324938'),(-50,1.4,87.3,'739376'),(-48,1.2,83,'ba8856')]:
   beam(c,(0,off,z),(side*49,off,z-23),d)
  beam('7c9b7b',(49*side,-50,64.6),(49*side,46,64.6),1.36)
  for z,w1,d,c in [(60.3,32,2,'bc895a'),(61.6,33,1.35,stone),(62.9,34,1.65,'37523e'),(64,35,1.3,'779073')]:
   box(c,side*32,-46.6,z,w1,9,d)
  for u in (21,39):
   for z,w1,d,c in [(6,9.4,1.6,stone),(7.5,8.8,1.2,sand),(55,8.75,1.35,sand),(57,9.6,2.6,'e9bf8f'),(58.7,10.4,1,stone)]:
    box(c,side*u,-47.5,z,w1,5.25,d)
   for edge in (-1,1):box('eed0a6',side*u+edge*3.45,-48.82,31,1,1.05,46)
 # Individual stones around the reveal catch light at the arch spring.
 for i in range(23):
  a=pi*(i+.028)/23;b=pi*(i+.972)/23
  prism(['efcda6','f1d3ad','edcaa0'][i%3],[(r*cos(t),43+r*sin(t)) for t,r in [(a,16),(a,18.65),(b,18.65),(b,16)]],-47.48,-46.4)
 part('12 · Mosaic recess and oak doors',F@local(0,-10),.14)
 glass_arch(0,-26,43,9)
 molding(0,43,9.1,2,-27,terra)
 for a in (-1,1):
  box(terra,a*11,-26,29,8,2,25)
  box(stone,a*8,-27,29,2,3,25)
  box(bronze,a*12,-27.2,30,2.3,1,14)
  box('c6804c',a*12,-27.8,30,1,1,12)
  box(dark,a*3.3,-27,25,6.5,2,19)
  box('784631',a*3.3,-28.25,27.8,4.45,.6,10)
  box('cb9017',a*3.3,-28.6,29,3.85,.21,6.8)
  box(wood,a*3.3,-28.84,29,.43,.36,7.1)
  box(wood,a*3.3,-28.84,29,4,.36,.47)
  box('774026',a*3.3,-28.68,21,4,.45,4)
  box('513124',a*3.3,-28.88,21,3,.25,3)
  box('ac663a',a*12,-28,30,1.2,.39,9)
  box('744526',a*3.3,-28.25,19.5,4.3,.5,4.8)
  box(gold,a*.9,-28.6,22,.48,.64,3)
  ball(gold,a*.9,-29.1,22,.61,n=5)
 box(wood,0,-27,37,14,2,5)
 box('cb9017',0,-28.2,37,12,.6,2.75)
 for z in (34.5,40,42.5):box(stone,0,-27,z,19,4,1.5)
 # The doorway, landing and stairs all share the nave centerline.
 # Warm brass sconces within the sheltered entrance.
 part('12 · Sconces',F,.12)
 for side in (-1,1):
  x=side*12
  box(bronze,x,-39.15,31,1.6,1.8,5.8)
  campus_light('Mall · brass lantern',F@V((x,-42.2,31)),890*hall_scale**2,2.5*hall_scale,(1,.47,.125))
  ball(light,x,-40,31,.9,.85,2.4,n=10)
  for z in (28.7,33.3):box(gold,x,-39.7,z,2,1.7,.6)
 campus_light('Mall · recessed entry',F@V((0,-43,36)),1350*hall_scale**2,5*hall_scale,(1,.55,.21))
 part('12 · Mall steps',F,.47)
 box(sand,0,-42,7.75,35,11,15.5)
 box(stone,0,-42,15.6,35,11,1.2)
 for j in range(10):
  y=-50-5*j-(6 if j>=5 else 0)
  h=15-1.44*j
  box(['e6c395','e6be97','e6c098'][j%3],0,y,h/2,55,5,h)
  box(['f9ddb5','f3d4a8','f6d5b1'][j%3],0,y-.12,h,55.3,5.24,1.05)
 box(stone,0,-75.5,4.64,55,6.3,9.28)
 for a in (-1,1):
  x=a*29
  part('12 · Cheek wall '+str(a),F@local(x,0,0,pi/2),.63)
  prism(sand,[(-104,0),(-47,0),(-47,18),(-104,3)],-2.4,2.4)
  beam(stone,(-104,0,3),(-47,0,18),3.6,5.8)
 part('12 · Stair rail',F,.11)
 for y,z in [(-46,16),(-73,9),(-79,9),(-102,2)]:box(bronze,0,y,z+3.2,.65,.65,6.6)
 for y,z,v,h in [(-46,16,-73,9),(-73,9,-79,9),(-79,9,-102,2)]:
  beam(bronze,(0,y,z+6.4),(0,v,h+6.4),.68)
 # Simple tall windows run the length of the exposed side, above the wing.
 for side in (-1,1):
  part('13 · Nave clerestory '+str(side),F@local(side*46,0,0,side*pi/2),.2)
  # Tall green steel sashes between dressed stone piers, with one sill course.
  if side==1:
   for j in range(7):
    x=-38+9*j
    box('936b49',x,-.36,35,7.1,.96,41)
    box('4b5340',x,-.89,35,5.98,.52,39.6)
    for row in range(4):
     for col in (-1,1):
      tint=['887a4e','526c54','516658','405748'][row]
      box(tint,x+col*1.26,-1.19,20.75+9.48*row,2.01,.22,8.72)
    for z in (25.5,35,44.5):box('48523d',x,-1.4,z,5.9,.45,.68)
    for offset in (-3.94,3.94):
     box('e8c294',x+offset,-.77,35.3,1.48,2.23,43.5)
    box('d9ae80',x,-1.2,56.1,8.6,2.8,1.32)
    box(stone,x,-1.3,13.9,8.8,3,1.51)
    box('f2d3a6',x,-.5,7.88,7.85,1.64,7.8)
    box('c59665',x+4.25,-1,8,.85,1.96,8.17)
   for z,d,h1,c in [(3,2.6,2,sand),(12.5,3.5,1.55,'ba8957'),(13.25,4.1,1.1,stone),(58,3,1.6,stone),(61,3,2.2,stone)]:
    box(c,-11,-1,z,67,d,h1)
   for x in (25,34,42):
    box('e6bd8c',x,-.68,49,2,2,18)
   continue
  for j in range(4):
   x=side*(-39+j*10)
   box(stone,x,0,33,9,2,46)
   box(bronze,x,-1.1,33,6.8,1.2,43.5)
   box('875231',x,-1.8,33,5.45,.35,42)
   box('536043',x,-2,40,4.6,.28,24)
   box('cb9017',x,-2.12,20,4.7,.24,11)
   for z in (37,47):box('344636',x,-2.25,z,6,.5,.7)
   box(bronze,x,-2.3,27,6,.55,1.1)
   box(stone,x,-1,11,9.35,3,1.4)
  for j in range(4):
   x=side*(3+11*j)
   box(stone,x,-.6,50,9,1.45,18)
   box('413c2b',x,-1.45,50,6.6,1.2,16)
   box('5b6548',x,-2.12,50,5.1,.4,14)
   box('364632',x,-2.4,50,.65,.42,15)
   box('364632',x,-2.4,53,5.8,.42,.74)
   box('edc796',x,-1,41,10,3,1.45)
  box(stone,0,-.5,61,91,3,2.2)
  box(sand,0,-.45,6,91,2.2,2)
 # Set the east wing back so the long elevation stays visible.
 extent=101
 joint=46
 def wing_window(x):
  # Keep the glass behind a projecting stone reveal. Only a central
  # mullion and the spring line of the arch cross the illuminated pane.
  prism(bronze,[(x-4.25,7.6),(x+4.25,7.6)]+arc(x,20.5,4.25),-.48,.15)
  prism('48543f',[(x-3.52,8.5),(x+3.52,8.5)]+arc(x,20.5,3.52),-.65,-.4)
  box('8b643d',x,-.72,14.05,7.05,.22,11.38)
  for t in (-1,1):
   pane=['cb9017','ac663a','f68b33','cb9017'][int(abs(x)/13)%4]
   box(pane,x+t*1.75,-.87,13.85,2.67,.23,9.7)
   box('df964f' if pane!='cb9017' else 'f68b33',x+t*1.75,-.94,11.58,2.58,.17,4.6)
  box('394330',x,-1,15.8,7.1,.32,.62)
  box('764125',x,-.84,19.42,7.1,.25,1.28)
  box(bronze,x,-1.02,16.2,.55,.52,15.6)
  box(bronze,x,-1.09,20.32,8.5,.48,.74)
  molding(x,20.5,4.23,1.0,-2.23,stone)
  for a in (-1,1):
   box(stone,x+a*4.74,-1.22,14.1,1.02,2.06,12.9)
  box('c29269',x,-.76,6.8,9.9,1.85,.85)
  box(stone,x,-1.68,7.57,11,4.1,1.33)
 for side in (-1,1):
  label='West' if side<0 else 'East'
  front,back=(-3,47) if side<0 else (22,60)
  mid=(front+back)/2
  part('14 · '+label+' wing masonry',F,.32)
  for z,extra,h1,c in [(15,0,30,brick),(2,2,4,'dab08a'),(4.5,3,1.35,stone),(28.8,1,1,'b18456'),(30,3,1.7,stone),(31.1,4,1,patina)]:
   box(c,side*extent/2,mid,z,extent+extra,back-front+extra,h1)
  part('14 · '+label+' gallery',F@local(0,front),.13)
  for j in range(4):wing_window(side*(53+13.25*j))
  part('14 · '+label+' return',F@local(side*extent,mid,0,side*pi/2),.13)
  for j in (-1,0,1):wing_window(j*(14 if side<0 else 12))
  # The ridge ends at the outer hip only. At the inner end the two
  # full pitches meet the central masonry with a continuous flashing.
  part('14 · '+label+' copper roof',F,.17)
  inner=side*(joint-.4)
  end=side*(extent+2)
  ridge=side*(extent-16)
  lo=front-2;hi=back+2
  top=41.7;eave=31.7
  pts=[(inner,lo,eave),(end,lo,eave),(end,hi,eave),(inner,hi,eave),(inner,mid,top),(ridge,mid,top)]
  geom('a38369',pts,[(0,1,2,3),(0,4,5,1),(1,5,2),(2,5,4,3),(3,4,0)])
  beam('9d9f83',pts[4],pts[5],1.1)
  for j in (1,2):
   beam('c09d81',pts[5],pts[j],.95)
  for edge in (lo,hi):
   beam('586242',(side*joint,mid,top+.16),(side*joint,edge,eave+.16),1.75)
   for j in range(1,6):
    u=side*(joint+6.5*j)
    beam('c09d81',(u,mid,top),(u,edge,eave),.44)
  assert abs(inner)<joint and front<mid<45 and back>=45
 # Nested masonry courses take the stack down into the roof instead of
 # leaving a flat ledge between the two volumes.
 part('15 · Boiler house shoulders',T,.36)
 for z,r,h,c in [(0,33,61,brick),(60,34,2,sand),(62,35,1.65,stone),(63.6,32,2,brick),(65.5,30,1.4,stone),(66,28,9,brick),(74,29,1.3,sand),(75,29.5,1.5,stone),(76,22,2,brick),(78,21,1.6,stone),(79,19,2,sand),(80.5,19.8,1.5,stone)]:
  drum(c,0,0,z,r,h,n=80)
 # A continuous inner wall receives shadows from the open arcade.
 drum('482c21',0,0,81,11.9,26,n=80)
 drum('95613b',0,0,81.7,17.7,.84,n=80)
 part('15 · Crown and coping',T,.5)
 for z,r,h,c in [(106,18.6,3,brick),(108.6,19.5,.85,'a77550'),(109.4,20,1.2,stone),(110,18.6,4.5,sand),(114,19.6,1.5,stone),(115.5,19,2.4,brick),(117.8,20,1.4,'ac7a4d'),(119,21.3,1.85,stone),(120.5,9.6,5,brick),(125,10.3,1.8,stone)]:
  drum(c,0,0,z,r,h,n=80)
 for j in range(14):
  G=T@local(0,0,0,tau*j/14)
  part('15 · Arched bay '+str(j),G,.13)
  # The underside of the curved arch extends back to the drum.
  spring=103.2
  prism(brick,arc(0,spring,2.7,18)+[(-4.3,spring),(-4.3,108),(4.3,108),(4.3,spring)],-18.3,-11.6)
  molding(0,spring,2.7,.78,-19.32,'f5d4ae')
  molding(0,spring,2.51,.3,-17.4,'9a653d')
  for side in (-1,1):
   box('c7905d',side*3.47,-15,92.6,1.56,6.6,21.6)
   box('ebc299',side*3.47,-18.43,92.6,1.56,1.39,21.6)
  box('ae8054',0,-18.65,112,6.5,.38,2.8)
  box(brick,0,-18.88,112,5.9,.35,2.14)
  for x in (-2.25,2.25):box(stone,x,-19.35,116.7,1.4,1.75,2)
  part('15 · Pier '+str(j),G@local(0,0,0,pi/14),.24)
  box('eaca9e',0,-18.25,92.7,2.24,1.8,22.3)
  for z,w1 in [(82.5,3.1),(83.5,2.65),(102.9,2.73)]:
   box(stone,0,-18.3,z,w1,2.1,1)
  box('be9569',0,-27.9,72,11.7,1.35,7)
  box('e9c396',0,-28.28,71,11.6,1.05,7.5)
  box('855d3d',0,-28.8,70.1,4,1,5.2)
  for x in (-3.4,0,3.4):
   box('edcfaa',x,-33.8,59.1,1.7,2.24,2.8)
  box('ba885a',0,-32.75,56.6,14.9,1.64,1.23)
  box(stone,0,-33.18,57.6,15,1.45,1)
  box('dbb585',0,-29,74.8,12.95,1.42,.85)
  box('444133',0,-29.35,70.1,3,.32,4)
  box(stone,0,-29.5,67.6,5,1.35,1)

# Optional figures, omitted from the current campus.
def campus_pipers():
 for a in (-1,1):
  part('16 · Pipes and tartan '+str(a),frame(746+a*9,740+a*2.35,2.05,-.13-a*.43)@M.Diagonal((1.02,1,1.04+a*.048,1)),.29)
  for x in (-1.6,1.6):
   box(dark,x,0,4,1.8,2,8);ball(dark,x,-1+a*x*.36,1,1.42,2.1,1,n=8)
   box(iv,x,0,5,2,2,2)
  drum('243f38',0,0,7,4,6,3,16)
  for z in (8,10):drum(red,0,0,z,4,.48,n=16)
  ball('243432',0,0,16,3.7,2.6,5)
  ball('e5a76c' if a<0 else 'ce8b58',0,-.5,22,2.7)
  ball(dark,0,0,24,3.3,3,1.6,(0,a*.17,0))
  beam(iv,(-3,-2,19),(3,-2,13),1)
  for i in range(3):beam(dark,(2,-2,15),(4+i*2,-2,29-i*2),.87)
  ball('853824',2,-3,15,2,1,3)
  for i in range(7):
   t=i*pi/8+pi/8
   beam('c28e42',(3.98*cos(t),-3.98*sin(t),7),(3*cos(t),-3*sin(t),13),.31)
  for j in (-1,1):
   ball('553720',j*.98,-3.07,22.2,.32,.35,.38,n=5)
   beam('253932',(j*2,-1,18),(j*3.6,-2,15.7),1.7)
   beam(iv,(j*3.6,-2,15.7),(j*1.2,-4.2,15),1.33)
   ball('e9b582',j*1.15,-4.4,15,.86,n=5)
  ball(red,a*.55,0,25.7,.86,n=6)
  for i in range(3):ball(gold,4+i*2,-2,29-i*2,.57,n=5)


def storefronts():
 # Elevation coordinates from the approved five-shop study, baseline at the curb.
 origin=frame(466,684,1.64,.113)@M.Scale(.228,4)
 ink='33221c';oak='623820';mint='8eaa78';cream='ffe4ac'
 def panel(c,x,z,w,h,y=-3,d=2):
  box(c,x,y,z,w,d,h)
 def line(c,a,b,width=1,y=-12):
  beam(c,(a[0],y,a[1]),(b[0],y,b[1]),width)
 def sign(word,x,z,w,h,color=iv,font='Times New Roman Bold',y=-15,angle=0):
  # Freeze just the shaped letters into geometry so the package needs no system fonts.
  data=bpy.data.curves.new(word,'FONT')
  data.body=word;data.align_x=data.align_y='CENTER';data.size=10;data.resolution_u=5
  file=Path('/System/Library/Fonts/Supplemental')/(font+'.ttf')
  if file.exists():data.font=bpy.data.fonts.load(str(file),check_existing=True)
  obj=bpy.data.objects.new(word,data);scene.collection.objects.link(obj)
  bpy.context.view_layer.update()
  a,b,_=obj.dimensions
  mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  bpy.data.objects.remove(obj,do_unlink=True);bpy.data.curves.remove(data)
  obj=bpy.data.objects.new('Lettering · '+word,mesh);scene.collection.objects.link(obj)
  mesh.materials.append(material(color))
  obj.matrix_world=F@local(x,y,z)@M.Rotation(pi/2,4,'X')@M.Rotation(angle,4,'Z')@M.Diagonal((w/a,h/b,1,1))
 def pane(x,z,w,h,n,c=ink,y=-10):
  for j in range(n+1):panel(c,x-w/2+j*w/n,z,2.7,h,y-6 if z<105 else y,4)
  for t in (-1,1):panel(c,x,z+t*h/2,w+3,3,y-6 if z<105 else y,4)
 def door(x,w,h,base=1):
  panel(ink,x,base+h/2,w+6,h,-6,5)
  panel('bd732d',x,base+h*.61,w-5,h*.64,-9)
  pane(x,base+h*.61,w-5,h*.64,1,oak,-11)
  panel(oak,x,base+h*.59,w,3,-11)
  panel(dark,x,base+h*.15,w-5,h*.18,-10)
  panel(gold,x+w*.32,base+h*.4,2,10,-13)
  for side in (-1,1):
   panel(oak,x+side*(w/2+2),base+h/2,4,h,-12,14)
  panel(trim,x,base+1,w+8,3,-12,21)
 def pendant(x,z,c=light):
  panel(ink,x,z+8,1,16,-9)
  ball(c,x,-10,z,6,5,6,n=8)
  panel(gold,x,z+6,5,3,-10)
 def display(x,z,w,levels):
  for k in range(levels):
   panel(oak,x,z+k*14,w,2,-6)
   for j in range(int(w/7)):
    u=x-w/2+j*7+4
    col=['c88b36','8e4f24','f3ad49','e8ba6b'][j%4]
    drum(col,u,-8,z+k*14+1,2,6+j%2,1.7,n=7)
    drum(col,u,-8,z+k*14+7,1,2+j%3,n=7)
    if j%3==0:panel(cream,u,z+k*14+4,3,2,-10)
 # Distinct masonry, cornices and residential upper floors.
 for i,(name,l,r,h,c,trim,xs) in enumerate([
  ('Treat',0,163,233,'ad795b','e3bc8b',[43,119]),
  ('Crêpes',163,349,248,'9e4228','bf9168',[203,259,315]),
  ('Tina’s',349,504,182,'76815c',cream,[]),
  ('Mercurio’s',504,668,245,'69412d','ad7455',[548,621]),
  ('Kiin',668,856,250,'45352d','56463d',[])]):
  F=origin@local(0,[0,8,14,10,20][i])@local(l,0,0,[.09,.025,-.04,-.11,-.16][i])@local(-l,0)
  light_x,light_z=[(51,79),(225,91),(414,90),(568,58),(728,64)][i]
  tint=[(1,.57,.32),(1,.64,.32),(1,.32,.085),(1,.35,.085),(1,.59,.25)][i]
  campus_light('Craig Street · '+name,F@V((light_x,-23,light_z)),[430,540,355,430,415][i],2.9,tint)
  part('20 · '+name+' · cornice and reveals',F,.54)
  # Projecting wood casings leave room for the counters behind the glass.
  centre,z0,span,height=[(50,24,72,101),(231,27,97,100),(411,28,101,90),(574,29,78,61),(723,20,88,75)][i]
  for side in (-1,1):
   xx=centre+side*(span/2+3)
   panel(oak,xx,z0+height/2,6,height,-9,20)
   panel(trim,xx,z0+2,9,5,-11,23)
  panel(trim,centre,z0-1,span+13,5,-10,27)
  panel(ink,centre,z0+height,span+12,5,-10,21)
  panel(trim,(l+r)/2,h-2,r-l+5,6,-7,15)
  panel(oak,(l+r)/2,h-6,r-l+2,3,-5,10)
  part('20 · '+name,F,.175)
  x=(l+r)/2;w=r-l
  box(c,x,51,h/2,w,103,h)
  if xs:
   for k,z in enumerate(range(132,h-5,6)):
    panel('835438' if i!=1 else '763624',x,z,w,.65,-.8,1)
    for u in range(l+5+k%2*9,r,18):panel(c,u,z+3,.85,5,-1.1,1)
   for u in xs:
    sash(u,-2,182 if i!=1 else 199,27,51,ink,'ac663a')
    for dz in (-30,30):panel(trim,u,(182 if i!=1 else 199)+dz,36,6,-5,7)
    sill=159 if i!=1 else 176
    if u in (43,259):
     for t in (-1,1):
      ball('607333',u+3*t,-5,sill+5,3,2,7,(0,t*.52,0),n=6)
     panel('9b4f29',u,sill,10,6,-7)
    elif u in (621,315):
     panel(oak,u+5,sill+6,2,13,-6)
     prism('f68b33',[(u-2,sill+9),(u+12,sill+9),(u+9,sill+17),(u+1,sill+17)],-8,-5)
    else:
     for t in (-1,1):
      side=u+t*13
      prism('af6032',[(side,sill-2),(side-t*3,sill-2),(side-t*2,sill+21),(side-t*7,sill+49),(side,sill+49)],-6,-4)
   for u in range(l+9,r,24):panel(trim,u,h-10,6,8,-4,7)
  box(trim,x,49,h,w+3,114,6)
  box(ink,x,49,h+3,w-7,96,1)
  if i<3:
   for u in (l+32,r-38):
    box(c,u,59,h+6,21,18,12);box(trim,u,59,h+13,25,21,4)
  panel(trim,x,3,w,6,-4,6)
  if i==0:
   panel(oak,50,74,78,102,-4,5);panel('9a491c',50,75,66,89,-8)
   panel(red,50,129,84,6,-6,9)
   panel(sand,50,39,67,20,-10)
   for j in range(6):ball(['fff4d5','ea9373','d59754'][j%3],24+10*j,-14,39,5,4,4,n=6)
   panel(iv,50,33,67,4,-15)
   for j in range(36):
    def oval(t):return (50+21*cos(t),107+10*sin(t))
    line(iv,oval(j*tau/36),oval((j+1)*tau/36),1.25)
   sign('Treat',50,107,32,11,white,'Brush Script')
   for u in (43,57):
    for v in (-6,6):line('f68b33',(u+v,75),(u,56),1.6)
    ball('f68b33',u,-12,78,7,4,7);ball('f68b33',u,-12,85,5,3,5)
   door(134,33,81,30)
   for j in range(5):box('dab48b',134,-12-6*j,3*(5-j),48,7,6*(5-j))
   prism(ink,[(134+29*cos(j*pi/24),111+29*sin(j*pi/24)) for j in range(25)],-23,-2)
   sign('Treat',134,122,29,10,cream,'Brush Script',-24)
  elif i==1:
   panel('be712f',231,78,97,99,-4)
   panel('804633',231,43,92,22,-6)
   for j in range(3):
    panel(cream,231,55+4*j,32,2,-8)
   for u in (201,262):
    panel('f9d09a',u,63,10,17,-8)
    for dz in (60,64,68):panel(wood,u,dz,7,1,-10)
   # Short canvas canopy with scalloped hem and brass stays.
   for j in range(11):
    cloth='47665c' if j%2==0 else cream
    u=180+j*10
    box(cloth,u,-23,123,10.1,33,3,(.36,0,0))
    ball(cloth,u,-38,116,5.1,1.65,4.5,n=8)
   for u in (177,282):beam(gold,(u,-6,99),(u,-38,116),1.6)
   # Copper crêpe griddle and plates
   box(oak,231,-10,49,93,12,4)
   drum(ink,232,-11,51,12,3,n=24)
   drum('e6ad51',232,-11,54,11,1,n=24)
   for j in range(4):drum(iv,211,-9,51+1.8*j,6,1.5,n=16)
   pane(231,77,97,100,5)
   panel(oak,231,80,97,3,-16)
   for u in (207,250):pendant(u,103,'f68b33')
   panel('344633',230,131,110,8,-10,15)
   panel(cream,230,155,88,39,-6,6);panel('3b3939',230,155,84,36,-10)
   sign('Crêpes',229,160,61,22,white,'Apple Chancery')
   panel('31688b',230,143,57,9,-12)
   sign('PARISIENNES',230,143,50,6)
   panel('354331',316,91,56,122,-4,6);door(316,32,81,30)
   for j in range(5):box(sand,316,-11-6*j,3*(5-j),50,7,6*(5-j))
   for t in (-1,1):
    for j in range(6):box(ink,316+t*25,-9-6*j,42-5*j,2,2,29)
    beam(ink,(316+t*25,-9,57),(316+t*25,-39,32),2)
  elif i==2:
   panel(mint,x,156,w,35,-5)
   for z in (147,179):panel(cream,x,z,w,5,-9,10)
   for u in range(358,504,28):panel(cream,u,163,6,31,-8,9)
   panel('a65c26',411,72,103,89,-5)
   display(411,88,98,2)
   for u in (377,442):
    panel(oak,u,51,25,4,-9)
    panel('f68b33',u,58,5,10,-10)
    panel(cream,u+8,56,5,5,-9)
   panel('ad4720',411,42,96,17,-8)
   pane(411,73,101,91,3);door(483,28,112)
   for j in range(5):pendant(370+j*27,130,'cc4815' if j%2==0 else 'f68b33')
   sign('Tina’s',410,78,59,26,white,'Brush Script',-20,.2)
   line(white,(385,60),(443,72),1.6,-20)
  elif i==3:
   # Slate mansard pitches back from the dormer windows.
   geom('453837',[(u,v,z) for z,inset in [(247,0),(282,14)] for u,v in [(l+inset,0+inset),(r-inset,inset),(r-inset,98-inset),(l+inset,98-inset)]],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
   box('765c4c',x,49,282,w-26,73,3)
   for z in range(248,282,8):panel('302724',x,z,w-(z-247)*.8,1,(z-247)*.4,2)
   for u in (548,618):
    panel(red,u,263,33,36,5,29)
    sash(u,-11,263,19,26,cream,'df964f')
    prism(red,[(u-21,280),(u+21,280),(u,296)],-15,19)
    for t in (-1,1):line('d36537',(u+21*t,280),(u,296),3,-16)
   panel(red,x,242,w+6,8,-9,11)
   for u in range(510,670,24):panel(cream,u,230,7,16,-8,9)
   panel('ad6329',574,61,78,63,-4)
   ball('d69145',566,-7,45,22,3,23)
   ball('7b311a',566,-10,44,14,2,12)
   for j in range(5):ball('f68b33',556+5*j,-12,46,2.9,1,4+j%3*2,n=5)
   panel(ink,574,41,78,4,-14);pane(574,60,78,61,3,ink,-15)
   door(636,28,88)
   panel(cream,586,127,104,22,-8,7)
   sign('Mercurio’s',586,127,93,15,ink)
   for u in (553,613):pendant(u,145,'f68b33')
   for j in range(15):
    u=523+j*9;col=iv if j%2 else 'c23927'
    box(col,u,-18,103,9,32,3,(.55,0,0));panel(col,u,92,9,7,-31)
    ball(col,u,-31,89,4.5,1.4,2.9,n=7)
  else:
   panel('a36635',723,57,88,74,-3)
   display(723,38,85,4)
   for u in (692,721,749):
    panel('b57839',u,24,22,14,-8)
    for j in range(4):ball('eda33f',u-8+5*j,-8,32+j%2*2,3,3,3,n=5)
   pane(723,57,88,75,3)
   pendant(720,78)
   panel(ink,816,43,46,86,-4)
   for j in range(9):panel('cf8036',816+j*1.5,5+j*8,36-j*3,5,-8)
   panel(sand,723,98,58,19,-19,5);sign('KIIN',723,98,43,12,ink,y=-23)
   panel('d59751',761,173,166,127,-4)
   panel('91522d',761,132,162,32,-6)
   for u in range(689,842,8):panel('69452f',u,132,1.8,30,-8)
   panel(oak,761,228,166,6,-8)
   panel(ink,757,220,2,14,-10)
   ball(ink,757,-10,213,23,2,2)
   ball(ink,757,-10,212,5,2,4)
   panel('717747',761,178,110,72,-6)
   for j in range(19):
    ball(['b8ad46','dd9135','537238'][j%3],715+(j*13)%95,-7,150+(j*37)%53,4,1,11,(0,j*.72,0),n=6)
   for j in range(27):
    ball([red,'d98430','8a963f'][j%3],720+(j*19)%86,-8,156+(j*17)%43,8,1,6,n=5)
   ball('e7bf9c',762,-10,187,17,2,11);ball('ebcfaa',748,-11,187,9,2,9)
   ball(ink,745,-14,189,1.5,1,1.5)
   ball('d6a188',754,-13,188,5,1,7)
   for u in (727,796):
    panel('deb472',u,139,27,3,-14)
    panel(oak,u,124,3,27,-14)
    panel('f68b33',u,144,4,7,-14)
   for a,b in [((743,186),(737,182)),((737,182),(730,192)),((758,182),(756,173)),((771,182),(771,173))]:line(iv,a,b,4,-12)
   for u in (711,819):
    pendant(u,204,'f68b33' if u==711 else 'cc4815')
    for v in (-9,9):
     panel('478179',u+v,130,15,21,-13)
     for t in (-5,5):panel(ink,u+v+t,115,2,12,-12)
   pane(761,173,166,127,3,ink,-16)
   panel(ink,761,107,185,8,-12,11)
 part('21 · Storefront sidewalk',frame(564,684,.75,.113),.18)
 for j in range(20):
  box('eac9a3',-95+j*10,6,.43,9.94,49,.92)
  box('cd9d75',-95+j*10,-18.6,.4,9.94,1.35,.8)
 # A continuous planted verge beside Treat, set into the extended paving.
 part('21 · Craig Street verge',frame(449,684,.8),0)
 ball('80902b',0,0,0,14,29,2,n=28)
 for j in range(3):
  shrub(0,(j-1)*14,1,8,j)


foot=(923,721,2)
def campus_tree():
 part('24 · Kiin tree well',frame(668,695,.75),0)
 ball('77802e',0,0,-.3,9,14,1.7,n=24)
 x,y,_=P(668,695)
 layered_tree('24 · Kiin shade tree',x,y,.45)

def campus_cut(cx,cy,radius):
 # A circular lawn in world space, foreshortened by the shared camera.
 lawn=frame(cx,cy,.76)
 part('19 · The Cut · turf',lawn,.32)
 drum('73872d',0,0,0,radius,1.28,radius-.4,n=96)
 drum('81a93d',0,0,1.13,radius-.4,.52,radius-1.2,n=96)
 part('19 · The Cut · flush stone edging',lawn,.12)
 for i in range(48):
  a=tau*i/48
  b=a+tau/48-.001
  slab([V((r*cos(t),r*sin(t),.59)) for r,t in [(radius,a),(radius+3,a),(radius+3,b),(radius,b)]],['d6b58c','e3c69e','ddbb93'][i%3],.62)
 # Keep the middle open and the shrubs inside the stone edging.
 for i,(x,y,r) in enumerate([(-55,28,8),(-47,37,5.6),(50,31,7.3),(57,-24,8.5),(47,-36,5.8),(-25,-56,6.5)]):
  part('19 · The Cut · shrub '+str(i+1),lawn@local(x,y,1.65),0)
  shrub(0,0,0,r,i)
 # A low seat, long rear runners, wide arms and seven fanned back slats.
 for i,(x,y,angle) in enumerate([(-27,-6,1.04),(-5,25,-.2),(24,5,-1.17)]):
  part('19 · Adirondack '+str(i+1),lawn@local(x,y,1.65,angle),.105)
  scarlet='c51e27';edge='de282f';shade='971923'
  for side in (-1,1):
   u=side*5.1
   beam(shade,(u,-5,5.2),(u,9,.64),1.15,1.28)
   box(scarlet,u,-4,4.12,1.15,1.56,8.24)
   beam(scarlet,(u,3,2.8),(u,4.8,8.4),1.1)
   box(edge,u,-.78,8.33,2.45,11.8,.75)
   for z in (4.9,7.48):ball('d9b59b',side*5.7,-4,z,.19,n=5)
  for j in range(6):
   box(scarlet,0,-5.1+j*1.46,5.85-j*.39,9.4,1.38,.78,(-.26,0,0))
  for z in (4,11.2):box(shade,0,4.2+(z-4)*.36,z,10,.66,1)
  for j in range(-3,4):
   top=16.1-.28*j*j
   beam(edge,(j*1.14,3.37,3.6),(j*1.44,3.37+(top-3.6)*.36,top),1.04,.73)

def pittsburgh():
 # Plaza perimeter follows the bridge abutment, with a single bullnose curb below the steps.
 part('10 · Plaza setts',None,.18)
 rows=[(667,451,681),(670,436,707),(678,430,849),(684,430,874),(694,438,887),(704,463,896),(714,488,920),(722,519,924),(730,539,906),(741,547,885),(743,553,851)]
 for (y,l,r),(v,a,b) in zip(rows,rows[1:]):
  count=round((r-l)/18)
  for j in range(count):
   for k in range(2):
    def p(u,t):return P((1-t)*(l+u*(r-l))+t*(a+u*(b-a)),y+(v-y)*t,.75)
    slab([p(j/count,k/2),p((j+1)/count,k/2),p((j+1)/count,(k+1)/2),p(j/count,(k+1)/2)],random.choice(['d9bc97','e6cbab','e0c4a0','dcc09c']),2)
 # Keep a continuous limestone edge between the lawn and the river.
 landing=[east,(566,742,2),(594,740,2),(631,739,2),(667,739.7,2),(707,741.5,2),(752,742,2),(795,742.5,2),(836,742,2),(875,740,2),(896,736,2),(911,729,2),foot]
 pavement('10 · Riverside promenade',landing,32)
 storefronts()
 campus_tree()
 campus()
 # Planting pockets leave a passage from the bridge to the shop doors.
 for j,(x,y,rx,ry) in enumerate([(497,705,20,25),(882,695,21,27)]):
  part('18 · Lawn '+str(j),frame(x,y,.8),0)
  ball('8a912f',0,0,-.5,rx,ry,2.5,n=36)
 cx_cut,cy_cut,radius=607,712,79
 campus_cut(cx_cut,cy_cut,radius)
 buds('The Cut',548,700,1.5,.68,2)
 buds('Kiin',661,698,1.5,.68,2)
 # Swing around the lawn from the bridge to the shop sidewalk.
 path_radius=radius+13
 bend=[(cx_cut+path_radius*cos(t),cy_cut-s*path_radius*sin(t),1.02) for t in [4.03-i*.135 for i in range(16)]]
 pavement('18 · Craig Street walk',[(554,739,1.02),(556,735,1.02)]+bend+[(582,691,1.02)],17,2,False)
 u,v,_=P(882,695)
 layered_tree('18 · Maple',u,v,.69)
 garden('18 · Maple understory',882,695,13,True)
 for j,(x,y,r) in enumerate([(508,705,7),(497,705,9),(487,705,6)]):
  garden('18 · Verge '+str(j),x,y,r,j==1)
 # Leave the approach from the Cut to the steps open.
 for i,(cx1,cy1,rx,ry) in enumerate([(852,727,53,32),(893,720,19,28)]):
  part('17 · Recessed garden '+str(i),frame(cx1,cy1,.8),0)
  ball('727c25',0,0,-.2,rx,ry,2.3,n=40)
 for i,(x,y,r) in enumerate([(809,731,8),(821,728,11),(833,726,12),(846,728,12),(860,726,10),(873,726,9),(885,723,9),(893,720,7),(900,717,6),(897,723,5)]):
  part('22 · Mall hedge '+str(i),frame(x,y,1.25),0)
  shrub(0,0,0,r,i)
 buds('Mall west',822,732,8,.8)
 buds('Mall east',877,730,7,.77)

def spline(points,steps):
 result=[]
 for i,(b,c) in enumerate(zip(points,points[1:])):
  a=points[max(i-1,0)];d=points[min(i+2,len(points)-1)]
  for j in range(steps):
   t=j/steps
   result.append(b+(c-a)*(.5*t)+(a*2-b*5+c*4-d)*(.5*t*t)+(-a+b*3-c*3+d)*(.5*t**3))
 return result+[points[-1]]
crest=(1217,310,2)
def hill():
 route=[foot[:2],(940,707),(945,683),(963,664),(1002,644),(1057,619),(1077,590),(1064,572),(1019,555),(997,536),(1011,518),(1059,503),(1120,488),(1146,468),(1133,450),(1085,432),(1075,418),(1096,405),(1166,389),(1183,371),(1179,345),(1193,325),crest[:2]]
 pts=spline([V(u) for u in route],9)
 scene['walk_centers']=[list(v) for v in pts]
 bounds=[]
 for i,v in enumerate(pts):
  d=(pts[min(len(pts)-1,i+5)]-pts[max(0,i-5)]).normalized()
  n=V((d.y,-d.x*.52))
  if i<10:
   t=(P(*foot)-P(911,729,2)).normalized()
   n=V((-t.y,-t.x*s)).lerp(n,i/10)
  if i>=len(pts)-10:
   t=(P(1241,295,2)-P(*crest)).normalized()
   n=V((-t.y,-t.x*s)).lerp(n,(len(pts)-1-i)/10)
  bounds.append((v,n))
 def at(i,u):return P(*(bounds[i][0]+bounds[i][1]*u),2)
 # Both ends meet the
 # existing walk precisely, including the two narrow limestone curbs.
 def edge(t,u):
  i=min(int(t),len(pts)-2)
  return at(i,u).lerp(at(i+1,u),t-i)
 paving=random.Random(712)
 # The path narrows gently between the two limestone landings.
 def transition(i):
  u=min(1,max(0,i/32),max(0,(len(pts)-1-i)/28))
  return u*u*(3-2*u)
 def width(i):return 16-3.3*transition(i)
 # Broad, gently rounded sandstone flags. Follow every sample on the
 # turns, but expose a single transverse joint every few steps.
 def strip(first,last,offsets,paint,height,lift):
  points=[edge(i,u(i))+V((0,0,h)) for h in (lift,lift-height)
          for i in range(first,last+1) for u in offsets]
  n=2*(last-first+1)
  faces=[(0,1,n+1,n),(n-2,n-1,2*n-1,2*n-2)]
  for k in range(0,n-2,2):
   faces.extend([(k,k+1,k+3,k+2),(n+k,n+k+2,n+k+3,n+k+1),
                 (k,k+2,n+k+2,n+k),(k+1,k+3,n+k+3,n+k+1)])
  geom(paint,points,faces)
 part('30 · Sandstone walk',None,.31)
 for j,i in enumerate(range(0,len(pts)-1,5)):
  strip(i,min(i+5,len(pts)-1),(lambda t:-width(t),width),
        ['d8af87','dcb58e','d9b289'][j%3],4,0)
 # Long, softly beveled curb sections follow the same path samples.
 for side in (-1,1):
  part('30 · Cream coping '+str(side),None,.53)
  for i in range(0,len(pts)-1,4):
   strip(i,min(i+4,len(pts)-1),
         (lambda t:side*width(t),lambda t:side*(width(t)+4+1.4*transition(t))),
         'eacb9e',8,2.25)
 # Stagger the end courses across both asset boundaries. Their top is
 # one quantization step above the adjacent walk, with a buried return.
 part('30 · Interlocking landing stones',None,.20)
 for last in (False,True):
  i=len(pts)-1 if last else 0
  direction=(P(1241,295,2)-P(*crest) if last else P(911,729,2)-P(*foot)).normalized()
  def landing(u):return edge(i,u)
  for j,extension in enumerate([6,12,7]):
   a=-16+j*32/3;b=a+32/3
   off=direction*extension
   inside=direction*(-5 if j==1 else -10)
   slab([landing(a)+off,landing(b)+off,landing(b)+inside,landing(a)+inside],['e6be97','edc9a5','e7be96'][j],1.1,.19)
 # Plant the inside turns in drifts, leaving the walk and outer curbs exposed.
 # Each profile follows the street in projection, with roots buried below its edge.
 beds=[
  [(964,639,7),(980,628,14),(1004,616,18),(1028,605,17),(1044,592,12),(1031,583,5)],
  [(1023,535,6),(1041,540,10),(1058,548,8),(1072,552,3)],
  [(1046,494,5),(1064,487,11),(1084,478,17),(1105,473,16),(1119,462,8),(1108,455,4)],
  [(1096,417,6),(1109,420,9),(1129,426,10),(1142,432,4)],
  [(1104,388,5),(1125,379,11),(1143,373,14),(1157,368,12),(1152,357,6)],
  [(916,699,4),(917,685,7),(925,671,5)],
  [(1201,363,4),(1204,351,7),(1210,341,7),(1219,332,4)]]
 rng=random.Random(290)
 for j,profile in enumerate(beds):
  part('31 · Garden bank '+str(j),None,0)
  line=spline([V(p) for p in profile],6)
  for x,y,r in line[::2]:
   ball('71832e',*P(x,y,-1.65),r*1.32,r*3.65,4.45,n=12)
  part('32 · Mixed shrubs '+str(j),None,0)
  for index,(x,y,r) in enumerate(line[::4]):
   shrub(*P(x,y,1),r*.82,index)
 # Smaller flowering mounds conceal the feet of the signs.
 for j,(x,y,r) in enumerate([(1013,617,8),(983,631,6),(1031,539,6),(1078,487,8),(1113,476,7),(1098,418,5),(1125,382,7),(1152,377,6)]):
  garden('36 · Flowering edge '+str(j),x,y,r)
 # Sweeping banks grow from the inside edge of the three ascending turns.
 # Reuse the cottage palette and vary the silhouette between open and dense areas.
 for j,bank in enumerate([
  [(960,632,9,23),(979,618,24,50),(996,606,29,57),(1024,598,24,42),(1034,590,16,24)],
  [(1026,489,11,30),(1047,480,28,51),(1070,478,24,56),(1090,470,22,52)],
  [(1097,383,10,27),(1117,374,24,45),(1136,368,28,49),(1150,366,17,33)]]):
  part('34 · Sloping bank '+str(j),None,0)
  for x,y,rx,ry in bank:
   ball('6e8220',*P(x,y,-1.9),rx,ry,6.1,n=28)
 def terrace(j,x,y,r):
  garden('37 · Terrace '+str(j),x,y,r)
  if j in (1,4,6,8,9,11,13,20):
   buds('Lombard '+str(j),x,y+.19*r,.85*r,min(.84,r*.085))
 for j,p in enumerate([(914,698,10),(967,628,9),(1003,617,10),(1023,602,15),(1039,540,15),(1056,546,8),(1028,486,11),(1073,482,8),(1108,465,13),(1118,426,14),(1134,430,7),(1108,381,9),(1146,371,12),(1218,337,8)]):
  terrace(j,*p)
 # Reeds and flowering groundcover tucked between and outside the hairpins.
 def verge(j,x,y,size):
  part('38 · Fountain grass '+str(j),frame(x,y,1),0)
  ball('8b972d',0,0,.35,size*.91,size*1.86,2.1,n=8)
  for k in range(7):
   t=k*2.4;f=.22+k/8
   h=size*rng.uniform(1.75,2.37);dx=sin(t)*f*size*1.38;dy=cos(t)*f*size*1.5
   verts=[]
   for n in range(6):
    q=n/5
    center=V((dx*q*q,dy*q*q,h*q*(1-.53*f*q)))
    span=V((cos(t),-sin(t),.25))*(.1+size*.155*sin(pi*q**.71))
    verts.extend([center-span,center+V((0,0,.32)),center+span])
   geom(rng.choice(['668021','a4af2e','91a627','bec04a']),verts,[(m,m+1,m+4,m+3) for m in range(15) if m%3!=2])
 # Use the road normal to plant just outside the curb, even at a switchback.
 for j,(i,side,size,count) in enumerate([(3,-1,9,6),(16,-1,7,4),(27,1,12,7),(36,1,8,6),(52,-1,12,6),(61,-1,8,5),(78,1,9,5),(86,1,11,4),(104,1,8,5),(123,-1,8,6),(145,1,9,6),(172,1,9,5),(191,-1,8,6),(len(pts)-3,1,8,4)]):
  def plant(t,offset):
   assert 0<=t<len(bounds)
   center,normal=bounds[t]
   return center+normal*(side*(width(t)+5+offset))
  part('38 · Creeping thyme '+str(j),None,0)
  for k in range(count):
   t=i+k-count//2
   r=size*(.96-.52*abs(k-count*.5)/(count*.5))
   x,y=plant(t,r*.36)
   ball('8b972d',*P(x,y,.23),r*.93,r*2.12,2.52,n=8)
  x,y=plant(i,size*.42)
  if j in (2,6,9,13):
   verge(j,x,y,size*.85)
 # A cluster of cottage-pink blooms near each connecting path.
 for j,(x,y,r) in enumerate([(923,675,8),(1150,359,10),(1226,297,8)]):
  terrace(20+j,x,y,r)
 # Tuck the signs down into the foliage so the pavement runs past each one.
 for j,p in enumerate([(973,615,11),(986,616,9),(1000,609,9),(1013,595,15),(1039,486,8),(1053,484,10),(1069,476,9),(1092,468,13),(1117,377,9),(1133,377,10)]):
  garden('37 · Low boxwood '+str(j),*p)
 kit.marker('Microsoft',P(989,614,4.3),.15,1.28)
 kit.marker('Intel',P(1057,482,2),.14,1.13)
 # Small recessed luminaires aimed at the two enamel signs and the maple.
 for j,(x,y,z) in enumerate([(989,622,4),(1057,490,4),(1125,384,5)]):
  part('39 · Garden uplight '+str(j),frame(x,y,z),.12)
  drum('504332',0,0,-4,2.65,4.6,n=24)
  drum('af8841',0,0,.6,2.7,.48,n=24)
  ball('ffdfa1',0,0,1,2.24,2.24,1.18,n=20)
 # A spray of low shrubs behind the Intel marker and around the orchard.
 for j,p in enumerate([(1031,477,10),(1040,472,14),(1054,468,13),(1067,471,10),(1114,368,9),(1137,365,10),(1147,360,8)]):
  garden('39 · Evergreen '+str(j),*p)
 # Use the Ellicott maple's branch construction and leaf clusters.
 x,y,_=P(1125,370)
 if study:
  from tree_options import grow
  positions=grow(frame(1125,370),study)
 else:
  layered_tree('35 · Apple tree',x,y,.99)
  vs=pieces['35 · Apple tree'][0]
  for v in vs:
   v.x=x+(v.x-x)*1.15
   v.z=v.z*.96
 porcelain=material('fffdf4').node_tree.nodes.get('Principled BSDF')
 porcelain.inputs['Emission Color'].default_value=(1,.99,.96,1)
 porcelain.inputs['Emission Strength'].default_value=.18
 porcelain.inputs['Roughness'].default_value=.26
 # The grass follows the front of the existing bank under the branches.
 part('34 · Orchard lawn',None,0)
 for gx,gy in [(1096,387),(1112,386),(1127,383),(1143,379),(1155,373)]:
  ball('839627',*P(gx,gy-1,-1),13,41,5,n=32)
 def fruit(i,u,v,z,size,tilt):
  fruit_frame=frame(1125,370)@local(u,v,z)@M.Rotation(tilt,4,'Y')@M.Scale(size,4)
  if i!=3:
   from orchard import apple
   apple(i,fruit_frame)
   return
  part('35 · Apple emblem',fruit_frame,.42)
  def silhouette(nodes):
   points=[]
   p=V(nodes[0])
   for a,b,c in nodes[1:]:
    for j in range(8):
     t=j/8;u=1-t
     points.append(tuple(p*u**3+V(a)*3*u*u*t+V(b)*3*u*t*t+V(c)*t**3))
    p=V(c)
   prism('fffdf4',points,-1.6,2.1)
  silhouette([(0,6.2),((-5,9),(-10,5),(-9,.1)),((-8.7,-4),(-5,-10),(-3,-9)),((-1,-8),(1,-8),(3,-9)),((5,-10),(8,-6),(9,-3)),((5,-1.6),(4.5,2.7),(8,4.8)),((5.4,8.2),(3.5,7.6),(0,6.2))])
  silhouette([(-.3,8),((-.4,10.6),(2,12.9),(5.1,13.1)),((5,10.2),(2.6,8),(-.3,8))])
 # Leave room for the emblem in the middle of the canopy.
 if study:
  for i,args in enumerate(positions):fruit(i,*args)
 else:
  fruit(3,0,-40,82,1.18,0)


def sf():
 # Shape both edges of the walk independently, like the riverbank.
 center_x,center_y=1443,260
 controls=[crest,(1233,299,2),(1256,292,2),(1286,290,2),(1320,285,2),
           (1354,283,2),(1389,277,2),(1426,273,2),(1450,271,2),
           (1467,268,2),(1478,263,2),(1477,257,2),(1464,252,2),(1434,250,2)]
 line=spline([P(*v) for v in controls],6)
 part('40 · Hilltop walk',None,.18)
 sections=[]
 for i,p in enumerate(line):
  t=line[min(i+1,len(line)-1)]-line[max(i-1,0)]
  if 0<i<18:
   # Average the tight approach turn to keep the outside curb continuous.
   t=line[i+min(4,i)]-line[i-min(4,i)]
  n=V((-t.y,t.x,0)).normalized()
  # Widen into small bays, then draw back underneath the cypress.
  swell=min(i/10,1)*(8+5*sin(i*.29-.8)+3*sin(i*.14))
  sections.append([p+n*d for d in (-20-swell,-16-swell,-5-swell*.58,5-swell*.21,16,20)])
 for a,b in zip(sections,sections[1:]):
  for k in range(5):
   edge=k in (0,4)
   tone=random.choice(['efd2a7','e9c09a','f2dbb0'] if edge else ['e3bb93','eac79e','e5be95'])
   slab([a[k],b[k],b[k+1],a[k+1]],tone,5 if edge else 4,.8 if edge else 0)
 # A rounded turf edge ties the front of the terrace into the verge.
 part('40 · Soft verge',None,0)
 pts=[];faces=[]
 for i,section in enumerate(sections):
  n=(section[0]-section[1]).normalized()
  w=max(0,min(i/10,(63-i)/9,1))*(5+3*cos(i*.35))
  for d,h in [(-2,-1),(w*.55,-1.15),(w,-2),(w+.2,-3.2),(w*.72,-4.6),(-2,-5.1)]:
   pts.append(section[0]+n*d+V((0,0,h)))
  if i:
   for j in range(6):
    a=6*i+j;b=6*i+(j+1)%6
    faces.append((a-6,b-6,b,a))
 geom('7d8c3b',pts,faces)
 part('40 · Cypress bed',frame(center_x,center_y),.26)
 drum(sand,0,0,-3.15,17,4.1,n=64)
 drum('85913a',0,0,.91,17,.51,n=64)
 part('41 · Terraces',None,.25)
 from victorians import ROW, build_row
 for x,y,*_ in ROW:
  box(sand,*P(x,y-9,-3.3),49.4,118,6)
  box('85913a',*P(x,y-9,.54),49.5,117,1.76)
 box(sand,*P(1433,252,-3.3),52,109,6)
 box('85913a',*P(1433,252,.54),52,108,1.76)
 # Keep the lawn below the sidewalk surface to avoid coplanar faces.
 for tint,power in [('df964f',2.26),('ac663a',1.26),('ffd88a',4.6)]:
  material(tint).node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=power
 build_row(frame,local,drum,campus_light)
 # Tapered quartz-clad faces, inset horizontal ribbons, elevator wings and spire.
 part('45 · Transamerica Pyramid',frame(1418,238,0,-.36),.04)
 def taper(z):return 22.4*(1-z/147)
 def course(z,h,c,inset=0):
  points=[(x*(taper(v)-inset),y*(taper(v)-inset),v) for v in (z,z+h) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  geom(c,points,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 for j in range(22):
  z=j*5
  course(z,3.42,'eee5d6')
  course(z+3.42,1.58,'b6a691',.14)
 course(110,36.7,'fff6e2')
 for side in (-1,1):
  for v in (-1,1):
   beam('fff5de',(side*22.4,v*22.4,0),(side*5.62,v*5.62,110),1.36)
  # The vertical wing tips flank the narrower upper floors.
  prism('efe3cc',[(side*7,51),(side*14,51),(side*14,99),(side*9,105),(side*7,105)],-4.4,4.4)
  box('fff5e4',side*13.45,-4.45,77,1.1,.65,43)
  box('cbbda8',side*10,-4.52,87,.48,.48,32)
 drum('cfaa70',0,0,146,.31,2.4,.15,n=10)
 for i,(x,y,r) in enumerate([(1204,303,14),(1218,293,10),(1224,289,8),(1422,265,11),(1438,264,11),(1455,261,10),(1452,254,12),(1432,251,13),(1227,301,7)]):
  garden('46 · Pocket garden '+str(i),x,y,r,i in (1,4))
 part('47 · Windswept cypress',frame(1457,260),0)
 def limb(a,b,r,t):
  axis=(V(b)-V(a)).to_track_quat('Z','Y').to_matrix()
  geom(wood,[V(p)+axis@V((w*cos(j*tau/12),w*sin(j*tau/12),0)) for p,w in [(a,r),(b,t)] for j in range(12)],[(j,(j+1)%12,(j+1)%12+12,j+12) for j in range(12)])
 limb((0,0,0),(5,0,38),3.55,1.33)
 # Retain the windswept silhouette with low, overlapping boughs.
 for j,(x,z,r) in enumerate([(-34,39,16),(-16,48,23),(29,46,21),(4,54,23),(39,39,14),(17,57,16)]):
  joint=(x*.62,0,z-11)
  limb((2,0,15+j%3*6),joint,1.88,1.22)
  limb(joint,(x,0,z),1.28,.68)
  ball(['738723','899b26','82952d','98a631','819327','a5b525'][j],x,j%2*7-3,z,r,r*.75,r*.35,(0,.05*sin(j),0),n=30)
 x,y,_=P(1219,291)
 layered_tree('48 · Hilltop maple',x,y,.42)
 # Carry the pocket garden along the inside of the return.
 garden('49 · Cypress groundcover',1461,258,6)
 garden('49 · Cypress blossoms',1456,263,6.5,True)
 garden('49 · Back garden',1438,249,10)
 for i in (8,9,17,18,19,32,33,42,51,52,53):
  p=sections[i][0]
  x,y=p.x,496-p.y*s
  garden('49 · Verge thyme '+str(i),x,y,3.8+1.45*sin(i))

# The reference view shows the chip from slightly above, with the rear corners
# drawn in. Project all details, including the leads, onto the same footprint.
package=frame(1265,850)
def footprint(x,y,z):
 return V((x*(1-.00048*y)+.052*y,y,z))
def contact(side):
 return package@footprint(-68,-36+side*18,6)
GAUGE=16
CAR_SCALE=.70

def track():
 origin=P(1375,537)
 axis=(P(1354,590)-origin).normalized()
 for side in (-1,1):
  path=[]
  def curve(a,b,c,d):
   for j in range(80):
    t=j/80;u=1-t
    path.append(a*u**3+b*(3*u*u*t)+c*(3*u*t*t)+d*t**3)
  # Each path has its own landing on the heel of a gold lead. The car
  # sits on the common tangent, exactly one half gauge from each rail.
  seat=origin-V((-axis.y,axis.x,0))*side*GAUGE/2
  end=contact(-side)
  bend=P(1114-5*side,765-4*side)
  curve(P(1460,238+side*5,-6),P(1616-side*11,278+side*9,-4),seat-axis*507,seat-axis*100)
  curve(seat-axis*100,seat-axis*45,seat+axis*45,seat+axis*100)
  curve(seat+axis*100,seat+axis*388,P(1186-5*side,693-4*side),bend)
  curve(bend,bend+V((-50,-50/s,0)),end-V((116+7*side,0,0)),end-V((38,0,0)))
  path.append(end)
  part('50 · Ink rail '+('west' if side<0 else 'east'),None,0)
  pts=[];faces=[]
  count=16
  for i,center in enumerate(path):
   tangent=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
   n=V((-tangent.y,tangent.x,0)).normalized()
   z=tangent.cross(n)
   for j in range(count):
    angle=tau*j/count
    pts.append(center+.79*(n*cos(angle)+z*sin(angle)))
    a=i*count+j;b=i*count+(j+1)%count
    if i:faces.append((a-count,b-count,b,a))
  geom('191814',pts,faces+[tuple(reversed(range(count))),tuple(range(len(pts)-count,len(pts)))])
  assert (path[-1]-contact(-side)).length<.001
 return origin+V((0,0,.79-1.1*CAR_SCALE)),atan2(axis.x,-axis.y)

def car():
 origin,angle=track()
 kit.tram(origin,angle,CAR_SCALE,GAUGE)
 for side in (-1,1):
  campus_light('Powell · ceiling lamp',frame(1375,537,0,angle)@V((0,side*20,37)),910,4,(1,.51,.17))


def robot(tag,x,y,z,*,turn,tilt,pitch_head,sz,pose,lean,jaw):
 F=frame(x,y,z,turn)@M.Scale(sz,4)
 if pose=='sit':
  F=F@local(0,0,-151)
 dark='514b40'; alloy='c1bcb2';shell='fff5dc';orange='ec792e';yellow='ffb900'
 if tag=='Pip':yellow='ffaf12'
 kit.frame=F
 def block(c,x,y,z,w,d,h,r=4):
  kit.box(tag+' · Actuators',c,x,y,z,w,d,h,r*1.75)
 def pivot(c,x,y,z,r,d,axis='Y'):
  kit.disc(tag+' · Pivots',c,x,y,z,r,d,axis)
 def bolts(x,y,z,r):
  for i in range(4):
   a=pi*i/2+.5
   pivot('16161a',x+r*cos(a),y,z+r*sin(a),4,3)
 for side in (-1,1):
  x=side*103
  # Swing each leg around its hip. Both feet hang over the edge when seated.
  if pose=='sit':angle=-.75 if side==-1 else -1.17
  else:angle=-.93 if side==-1 else 0
  kit.frame=F@local(x,0,205)@M.Rotation(angle,4,"X")@local(-x,0,-205)
  block(yellow,x,-14,14,102,144,28,13)
  block(orange,x,-14,35,103,145,22,10)
  block(dark,x,0,80,59,71,84,9)
  for j in (-1,1):
   block(orange,x+j*36,0,54,13,69,35,6)
   pivot(orange,x+j*36,0,70,30,13,'X')
   pivot(alloy,x+j*43,0,70,18,4,'X')
   pivot(dark,x+j*46,0,70,9,4,'X')
  block(dark,x,3,172,76,90,120,13)
  block(shell,x+side*38,3,175,16,101,120,7)
  pivot(dark,x,0,206,39,89,'X')
  pivot(shell,x+side*37,0,206,44,17,'X')
  pivot(alloy,x-side*20,0,206,31,59,'X')
  kit.frame=F
  block(dark,side*37,0,202,65,90,98,9)
  pivot(alloy,side*42,-47,210,30,12)
  bolts(side*42,-54,210,21)
  block(shell,side*36,18,301,71,137,99,16)
  pivot(alloy,side*36,-22,310,23,28,'X')
 F=F@local(0,0,244)@M.Rotation(lean,4,'X')@local(0,0,-244)
 kit.frame=F
 block(dark,0,0,250,96,68,24)
 for z in [339,413]:
  block(dark,0,-25,z,59,63,73,6)
  block(alloy,0,-57,z,19,4,18,1)
  pivot(alloy,29,-25,z,25,7,'X')
  for k in range(4):
   pivot(dark,34,-25+17*sin(k*pi/2),z+17*cos(k*pi/2),4,4,'X')
 part(tag+' · Harness',F,1.5)
 for x in (-19,14):
  ps=spline([V((x,-52,331)),V((x,-75,363)),V((x,-77,398)),V((x,-54,425))],5)
  for a,b in zip(ps,ps[1:]):beam(dark,a,b,5)
 # The lower jaw is a shallow tray. The top pivots on the orange rear hinges.
 J=F@local(0,-12,428,-.1)@M.Rotation(tilt,4,'Y')@M.Rotation(pitch_head,4,'X')@M.Scale(1.39,4)
 kit.frame=J
 block(orange,0,0,0,256,204,21,9)
 block('ffa108',0,-3,11,234,178,4,2)
 block('cb4506',0,64,30,225,48,38,8)
 for side in (-1,1):
  pivot(orange,side*124,67,48,35,14,'X')
  for k in range(3):
   pivot(dark,side*132,67+20*sin(k*tau/3),48+20*cos(k*tau/3),5,5,'X')
 H=J@local(0,82,27)@M.Rotation(jaw,4,'X')@local(0,-82,0)
 kit.frame=H
 block(orange,0,0,0,257,207,15,6)
 # Arched white shell with a rolled leading edge and inset grey camera panel.
 def arch(w,h):
  return [(w*math.copysign(abs(cos(t))**.73,cos(t)),6+h*sin(t)**.73) for t in (i*pi/48 for i in range(49))]
 part(tag+' · Shell',H,3.5)
 prism(shell,arch(128,137),-85,101)
 outer=arch(128,137);inner=arch(117,126)
 pts=[(x,y,z) for y in [-104,-82] for loop in [outer,inner] for x,z in loop]
 n=len(outer);faces=[]
 for i in range(n-1):
  for a,b in [(0,n),(n,3*n),(3*n,2*n),(2*n,0)]:
   faces.append((a+i,b+i,b+i+1,a+i+1))
 for i in (0,n-1):faces.append((i,i+n,i+3*n,i+2*n))
 geom(shell,pts,faces)
 part(tag+' · Face',H,1.8)
 prism('c3b6a1',arch(118,127),-88,-84)
 for color,y,r,d in [(yellow,-98,46,22),('ffca1d',-110,37,4),(dark,-114,27,8),('10151a',-119,21,5)]:
  pivot(color,0,y,65,r,d)
 block('101216',68,-94,58,27,15,16,7)
 ball('1a222e',0,-121,65,17,6,17,n=24)
 ball(white,-5,-127,71,3.6)
 kit.frame=M.Identity(4)

def nvidia():
 ink='101115';lime='b7da2e'
 # Satin resin, ivory enamel and softly brushed gold.
 for pigment,rough,metal in [(ink,.47,.06),('090a0c',.51,.08),('fff5dc',.38,0),('ec792e',.39,0),('514b40',.43,.24),('ddb362',.42,.52)]:
  shader=material(pigment).node_tree.nodes.get('Principled BSDF')
  shader.inputs['Roughness'].default_value=rough
  shader.inputs['Metallic'].default_value=metal
 kit.frame=package
 kit.box('60 · Package','090a0c',0,0,8,129,210,13,5.2)
 kit.box('60 · Package',ink,0,0,16.5,126,207,7,3.1)
 for obj,group,color in kit.parts:
  if group=='60 · Package':
   for v in obj.data.vertices:v.co=footprint(*v.co)
 kit.frame=M.Identity(4)
 part('62 · Rolled gold leads',package,0)
 # Each lead is a single curved sweep with a radiused toe.
 def lead(x,y,dx,dy,w):
  line=spline([V(p) for p in [(0,8),(4,8),(6,7.1),(7,4.2),(8.2,1.7),(11,1.3)]],5)
  pts=[];faces=[]
  for i,p in enumerate(line):
   v=(line[min(i+1,len(line)-1)]-line[max(0,i-1)]).normalized()
   for j in range(12):
    t=j*tau/12
    r=p.x-v.y*1.4*sin(t)
    pts.append(footprint(x+dx*r-dy*w*cos(t),y+dy*r+dx*w*cos(t),p.y+v.x*1.4*sin(t)))
    if i:
     a=i*12+j;b=i*12+(j+1)%12
     faces.append((a-12,b-12,b,a))
  geom('ddb362',pts,faces+[tuple(reversed(range(12))),tuple(range(len(pts)-12,len(pts)))])
 for a in (-1,1):
  for j in range(-7,8):lead(j*8,a*102,0,a,1.9)
  for j in range(-5,6):lead(62*a,j*18,a,0,3.6)
 def print_shape(color,points,z=20.06):
  geom(color,[footprint(x+1,y-37.5,z) for x,y in points],[tuple(range(len(points)))])
 # Separate print layers by a fraction of a pixel to prevent depth fighting.
 part('64 · Printed eye',package,0)
 print_shape(lime,[(-9,-2),(26,-2),(26,77),(-9,77)])
 # Keep the eye's sharp points while drawing smooth arcs between them.
 def inlay(c,start,*segments):
  path=[V(start)]
  for seg in segments:
   if len(seg)==2:path.append(V(seg));continue
   p=path[-1];a,b,q=[V(seg[i:i+2]) for i in (0,2,4)]
   for i in range(1,13):
    t=i/12;u=1-t
    path.append(p*u**3+a*(3*u*u*t)+b*(3*u*t*t)+q*t**3)
  if (path[-1]-path[0]).length<.02:path.pop()
  print_shape(c,[(x,37+y*2.23) for x,y in path],20.13)
 inlay(lime,(-9,-15),(-9,-11),(-15,-10,-20,-5,-22,-2),(-19,4,-14,9,-9,10),(-9,15),(-18,13,-25,4,-28,-2),(-25,-8,-17,-14,-9,-15.01))
 inlay(lime,(-9,-7),(-9,-3),(-13,0),(-12,2,-10,4,-9,5),(-9,9),(-13,8,-16,3,-18,-1),(-16,-4,-12,-6,-9,-7.01))
 inlay(ink,(-9,-15),(2,-18,12,-13,20,-5),(12,3),(5,10,-4,9,-9,5),(-9,-3),(-5,-3),(0,4),(5,3),(13,-5),(5,-11,-2,-13,-9,-11))
 inlay(ink,(-9,-7),(-1,-10,5,-6,9,-3),(5,1),(0,-4,-5,-5,-9,-3))
 inlay(ink,(-9,10),(1,13,9,10,16,3),(22,7),(13,15,3,17,-9,15))


 robot('Newton',1224,839,20,turn=-.58,tilt=-.17,pitch_head=-.14,sz=.070,pose='march',lean=.03,jaw=-.21)
 robot('Pip',1315,877.2,20,turn=.25,tilt=.24,pitch_head=-.09,sz=.074,pose='sit',lean=-.05,jaw=-.06)

render()
