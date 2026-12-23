"""Blender modeling primitives shared by the Ellicott cottage and the portfolio."""
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix as M, Euler
from math import pi, sin, cos, atan2, hypot
random.seed(311)
R=random.uniform
tau=2*pi
from portfolio_materials import material,mats,iv,sand,siding,white,wood,dark,glass,light,red,gold,sage
house=M.Translation((1,5,0))@M.Rotation(.47,4,'Z')@M.Diagonal((.85,1.09,.91,1))
mail=M.Translation((-30,-113,0))@M.Rotation(-.51,4,'Z')@M.Scale(.95,4)
pieces={}
def part(name,frame=None,bevel=.30):
 global vs,fs,cs,X
 vs=[];fs=[];cs=[];X=frame if frame is not None else M.Identity(4)
 pieces[name]=(vs,fs,cs,bevel)
def geom(col,pts,faces):
 i=len(vs);vs.extend([X@V(pt) for pt in pts])
 for f in faces:fs.append(tuple(i+j for j in f));cs.append(col)
def prism(c,path,d,back):
 n=len(path)
 geom(c,[(x,y,z) for y in (d,back) for x,z in path],[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)])
def box(c,x,y,z,w,d,h,rot=(0,0,0)):
 r=Euler(rot).to_matrix()
 pts=[V((x,y,z))+r@V((a*w/2,b*d/2,k*h/2)) for k in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 geom(c,pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def beam(c,a,b,w,d=None):
 v=V(b)-V(a)
 box(c,*((V(a)+V(b))/2),w,d or w,v.length,v.to_track_quat('Z','Y').to_euler())
def ball(c,x,y,z,a,b=None,h=None,rot=(0,0,0),n=10):
 # Preserve the shape of each petal while rounding the silhouette.
 # Limit small leaves to keep the web model compact.
 n=10 if n==5 else max(n,16 if max(a,b or a,h or a)>6 or a<2.8 else 12)
 b=b or a;h=h or a;r=Euler(rot).to_matrix()
 k=n//2
 pts=[V((x,y,z))+r@V((a*sin(pi*i/k)*cos(tau*j/n),b*sin(pi*i/k)*sin(tau*j/n),h*cos(pi*i/k))) for i in range(1,k) for j in range(n)]
 pts.extend([V((x,y,z))+r@V((0,0,q*h)) for q in (1,-1)])
 faces=[]
 for j in range(n):
  u=(j+1)%n;last=n*(k-2)
  faces.extend([(len(pts)-2,j,u),(len(pts)-1,last+u,last+j)])
  for i in range(k-2):
   t=n*i;faces.append((t+j,t+j+n,t+u+n,t+u))
 geom(c,pts,faces)
def compile_parts(scene):
 for name,(verts,faces,cols,r) in pieces.items():
  data=bpy.data.meshes.new(name)
  data.from_pydata(verts,[],faces)
  obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj)
  palette=list(dict.fromkeys(cols))
  for c in palette:data.materials.append(material(c))
  for f,c in zip(data.polygons,cols):f.material_index=palette.index(c)
  bm=bmesh.new();bm.from_mesh(data)
  bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
  bm.to_mesh(data);bm.free();data.update()
  if r:
   bev=obj.modifiers.new('Soft edges','BEVEL');bev.width=r;bev.segments=4;bev.limit_method='ANGLE';bev.angle_limit=.7
   for f in data.polygons:f.use_smooth=True
   normal_mod=obj.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
   normal_mod.weight=65
  else:
   for f in data.polygons:f.use_smooth=not name.startswith('11 ') and len(f.vertices)<=4

def tree(name,x,y,s,orchard=False):
 frame=M.Translation((x,y,0))@M.Scale(s,4)
 part(name,frame,0)
 def branch(a,b,r,t):
  delta=V(b)-V(a);axis=delta.to_track_quat('Z','Y').to_matrix()
  n=16
  geom('754226',[V(pt)+axis@V((sz*cos(i*tau/n),sz*sin(i*tau/n),0)) for pt,sz in [(a,r),(b,t)] for i in range(n)],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
 branch((0,0,0),(-1,0,43),5,2.8)
 branch((-1,0,43),(4,0,81),3,1)
 for i,(u,v,z,r) in enumerate([(-27,1,59,14),(-17,4,71,17),(-3,5,80,16),(16,9,79,15),(22,-4,67,14),(-8,-6,66,15),(5,-3,93,15),(4,-13,76,14)]):
  joint=(u*.55,v*.4,z-22)
  branch((0,0,26+i*3),joint,2.2,1.6)
  if orchard:ball('754226',*joint,1.77,n=10)
  branch(joint,(u,v,z),1.7,.7)
  branch(joint,(u+8,v-4,z-3),1.1,.55)
  ball('5d7021',u,v,z,r,r*.89,r*.83,n=10)
  if orchard:
   # Radial sprays of broad leaves curl downwards at the canopy perimeter.
   for j in range(41):
    a=j*2.39996;h=j/40*1.72-.72;rad=r*math.sqrt(max(.01,1-h*h))
    c=random.choice(['526711','728715','80911a','687e13'] if h<.49 else ['8c9d1c','acb72c','99aa1c'])
    ball(c,u+rad*cos(a),v+rad*sin(a),z+r*h*.84,6.85,3.65,2.95,(R(-.3,.3),.55-.37*h,a),12)
   continue
  for j in range(38):
   a=j*2.39996;h=(j/38)*1.82-.72;rad=r*math.sqrt(max(.01,1-h*h))
   c=random.choice(['6f8618','809424','9ca82c'] if h<.55 else ['abb22c','a6b529','b9c233'])
   ball(c,u+rad*cos(a),v+rad*sin(a),z+r*h*.82,5.6,3.6,3.6,(0,R(-.8,.8),a),8)
