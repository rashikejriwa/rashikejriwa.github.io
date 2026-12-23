"""Shared Blender planting palette. Style 1 is the selected layered garden."""
from cottage import *

def layered_tree(name,x,y,size):
 canopy(1,x,y,size,0,name)

def tulip(name,transform,shade=0):
 part('Tulip · '+name,transform,0)
 beam('657928',(0,0,-3),(0,0,7),1)
 for side in [-1,1]:
  ball('799731',side*2.8,0,3,4.6,1.65,1.6,(0,-side*.6,0),n=16)
  ball(['f08777','ffad92','ed795f'][shade%3],side*1.27,0,8,2.27,2.9,4,(0,-side*.33,0),n=20)

def shrub(x,y,z,r,shade=0):
 ball(['708625','87982c','96a630'][shade%3],x,y,z+r*.35,r,r*.94,r*.83,n=26)
 ball('839627',x-r*.58,y-r*.51,z+r*.42,r*.69,r*.74,r*.59,n=24)

def limb(a,b,r,q):
 axis=(V(b)-V(a)).to_track_quat('Z','Y').to_matrix()
 n=16
 geom('784428',[V(pt)+axis@V((sz*cos(i*tau/n),sz*sin(i*tau/n),0)) for pt,sz in [(a,r),(b,q)] for i in range(n)],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
 ball('784428',*b,q,n=12)
def canopy(style,x,y,size,i,name=None):
 part(name or 'Crown '+str(i),M.Translation((x,y,0))@M.Scale(size,4),0)
 limb((0,0,0),(-2,0,36),5,3.4)
 limb((-2,0,36),(3,0,78),3.5,1.4)
 if style==3:
  ball('91a431',-1,1,76,40,35,36,n=64)
  return
 groups=[
 [(-25,1,64,20,18),(-14,5,82,22,21),(17,6,80,23,22),(26,-4,63,17,16),(1,-12,73,23,20),(4,-2,94,20,18)],
 [(-28,3,62,23,11),(20,6,68,25,13),(-11,4,80,29,14),(0,-10,64,18,10),(19,-7,83,22,11),(5,1,97,23,12)],
 [(-25,1,62,15,14),(-15,4,80,16,14),(17,5,78,17,14),(22,-4,62,14,12),(-4,-10,70,16,12),(3,1,94,16,14)]][style]
 for j,(u,v,z,r,h) in enumerate(groups):
  a=(-1,0,30+j*3);b=(u*.64,v*.6,z-17)
  limb(a,b,2.5,1.75);limb(b,(u,v,z),1.8,.85)
  if style==1:limb(b,(u+(-11 if u<0 else 11),v,z),1.25,.75)
  c=['80912c','94a735','899b26','788d2b','91a431','a7b836'][j]
  ball(c,u,v,z,r,r*.87,h,(0,.075*sin(j*4),0),n=40)
  if style==1:
   ball(c,u-r*.44,v-3,z+3,r*.62,r*.68,h*.88,n=32)
  if style==2:
   for k in range(6):
    a=k*tau/6+j
    ball(['839828','91a72a','9baa32','acb631'][(k+j)%4],u+.69*r*cos(a),v+.68*r*sin(a),z+4,13,7,6,(0,.54,a),n=24)
def beds(style):
 part('Banks',None,0)
 ball('7f9126',-6,-10,-3.5,109,113,4.5,n=36)
 ball('7b8d24',-79,-78,-2.5,34,34,4.8,n=28)
 ball('849733',-52,-89,-3.4,45,30,5,n=28)
 ball('899736',30,-68,-4.3,73,44,5.3,n=28)
 ball('899736',65,-28,-4,44,62,5,n=28)
 for j in range(3):ball(['7b9024','98a435','81972c'][j],-91+18*j,-91,2,16,12,5+j,n=24)
 for j,(x,y,r) in enumerate([(-86,-29,25),(-85,-56,17),(-58,-57,14),(-68,-72,13),(-42,-79,12),(-16,-84,13),(7,-82,12),(72,-36,23),(90,-12,17),(82,-57,17),(57,-56,15),(60,-68,10)]):
  if style==0:ball(['708625','87982c','96a630'][j%3],x,y,r*.35,r,r*.94,r*.83,n=26)
  else:shrub(x,y,0,r,j)
 locations=[(-10,-90,14),(63,-70,14),(86,-64,17)]
 for j,(x,y,z) in enumerate(locations):
  for k in range([2,3,2][style]):
   u=x+(k-(1 if style==1 else .5))*6.6
   h=z+3+(3 if k==1 else 0)
   if style==1:
    tulip(str(j*3+k),M.Translation((u,y,h-8)),j+k)
    continue
   part('Bud '+str(j*3+k),M.Translation((u,y,h-8)),0)
   beam('657928',(0,0,-3),(0,0,7),1)
   for side in [-1,1]:
    ball('799731',side*2.8,0,3,4.6,1.65,1.6,(0,-side*.6,0),n=16)
   c=['f08777','ffad92','ed795f'][(j+k)%3]
   if style==0:ball(c,0,0,8,3.7,3.4,4.5,n=24)
   else:
    for m in range(4):
     a=m*pi/2+.6
     ball(c,2*cos(a),0,8+2*sin(a),2.74,2.48,2.35,n=18)
    ball('ffd793',0,-2.25,8,1.42,n=16)
