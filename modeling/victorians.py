"""Four stepped timber houses. The local origin is the street-facing wall."""
from math import pi, sin, cos, atan2, hypot
from random import Random
from gardens import shrub,tulip
from cottage import V, M, part, box, beam, prism, ball, iv, white, gold, wood, dark, light

# Centre, front setback, paint, shadow trim, door, slate, gable rise.
# Render targets from the reference siding are #cac69f, #f3c76a and
# #b7c7c8. The material colours compensate for the warm key and AgX.
ROW = [
 (1247,282,'acc69b','919d72','684631','856e57',16),
 (1296,276,'ffde7e','d39440','82452a','957359',17.5),
 (1345,268,'8ec7e2','638d9a','305561','6e7478',21.5),
 (1394,264,'f3d8aa','ba8963','7d3924','8e5542',13),
]

def build_row(frame, local, drum, point_light):
 for i,(x,y,paint,trim,door,roof,rise) in enumerate(ROW):
  name='42 · '+('Sage','Butter yellow','Powder blue','Ivory')[i]+' · '
  f=frame(x,y,2,.155)
  rng=Random(431+i)
  def group(label,bevel=.18,transform=None):
   part(name+label, f if transform is None else transform, bevel)
  group('Clapboards',.32)
  box(paint,0,17.5,25,45,35,50)
  box('c6a27e',0,17.5,2.4,45.5,35.4,4.8)
  for side in (-1,1):
   box(iv,side*21.64,-.33,26,1.65,1.84,49)
  group('Siding courses',.08)
  for j in range(22):
   z=5.5+2*j
   box(paint,0,-.1,z,43,.55,1.99,(-.10,0,0))
   for a in (-1,1):
    box(paint,22.55*a,17.5,z,.46,35,1.98,(0,a*.106,0))
  group('Gable and eaves',.24)
  prism(paint,[(-22.5,50),(22.5,50),(0,50+rise)],-.5,35)
  for z,w,d,col,h in [(26,46,3,trim,1),(27,46.8,4,iv,1.35),(48.6,46.4,3.5,iv,1.6),(50,47,4.2,trim,.84),(50.8,47.6,4.6,white,1.05)]:
   box(col,0,-.84,z,w,d,h)
  for side in (-1,1):
   a=side*atan2(rise,23.7)
   length=hypot(23.7,rise)
   box(roof,side*11.85,16.5,50.3+rise/2,length+1,40,2,(0,a,0))
   for j in range(9):
    t=(j+.5)/9
    box(roof,t*23.7*side,16.5,51.5+rise*(1-t),length/9+.3,39.6,.66,(0,a*.81,0))
   for yy,offset,col,thick in [(-3.7,0,iv,2.35),(-4.55,.78,white,.95),(-3,-1.85,trim,.73)]:
    beam(col,(0,yy,50.4+rise+offset),(side*24,yy,50.2+offset),thick)
  box(roof,0,16.4,51.64+rise,1.8,40.1,1)
  group('Attic roundel',.09)
  def disk(c,r,y0,y1):
   prism(c,[(r*cos(j*pi/20),56.4+r*sin(j*pi/20)) for j in range(40)],y0,y1)
  if i in (0,1):
   disk(trim,3.78,-1.45,-.4)
   disk(white,3.13,-1.96,-1.2)
   disk(dark,2.28,-2.12,-1.9)
   disk('91542b' if i!=1 else 'ac663a',1.84,-2.23,-2.1)
   box(iv,0,-2.34,56.4,.35,.42,3.91)
   box(iv,0,-2.34,56.4,3.91,.42,.35)
  elif i==2:
   for u in (-3.35,3.35):
    for c,r,d in [(trim,3.32,-1),(white,2.84,-1.5),('70442b',2.08,-2)]:
     prism(c,[(u-r,54),(u+r,54)]+[(u+r*cos(j*pi/16),60+r*sin(j*pi/16)) for j in range(17)],d,-.4)
    box(iv,u,-2.22,59,.38,.5,9)
    box(iv,u,-2.22,59,4.6,.5,.45)
   box(white,0,-1.4,54,15,2,1)
  else:
   for j in range(-4,5):
    box(trim,j*1.9,-1,54.6,1,1,5.4-.95*abs(j))
  drum(trim,0,-3,50+rise,1,2,.64,n=12)
  ball(gold,0,-3,52.2+rise,.82,n=8)
  if i in (1,2):
   for j in range(-7,8):box(iv,j*2.92,-2,47.1,1.19,2.16,1.7)
  else:
   for u in (-20,-9,9,20):beam(iv,(u,-.6,44.7),(u,-3,48.3),1.55)
  def window(u,z,w,h,lit,shade):
   box(trim,u,-.62,z,w+2.2,1.23,h+1.85)
   box('75543a',u,-1.26,z,w,.52,h)
   # Tall double-hung sash with a raised linen blind and a warm side reflection.
   for m in (-1,1):
    col=('df964f' if m<0 else 'ac663a') if lit else ('946e47' if m<0 else '726955')
    box(col,u,-1.6,z+m*h*.236,w-.69,.32,h*.443)
    box('ffd88a' if lit else 'ccb798',u-w*.305,-1.83,z+m*h*.23,w*.115,.16,h*.41)
    box(white,u+m*(w/2+.39),-1.45,z,.92,1.48,h+1.28)
   box(iv,u,-1.94,z,w,.81,.58)
   box('e6c394',u,-1.91,z+h/2-shade/2,w-.7,.32,shade)
   box(iv,u,-1.42,z-h/2-.5,w+3,2.55,.98)
   box(white,u,-1.45,z+h/2+.45,w+2.92,2.48,.91)
   box(trim,u,-1.22,z+h/2+1.2,w+3.62,2.66,.63)
  group('Upper sashes',.1)
  for j,u in enumerate((-10,10) if i==3 else (-13.3,0,13.3)):
   if i==0 and j>0:continue
   window(u,37.4,10 if i==3 else 6.55 if j!=1 else 7.25,13.72,(i,j) in [(0,1),(1,0),(1,1),(2,2),(3,0)],1+((i+2*j)%4)*.65)
   for side in (-1,1):
    box(iv,u+side*3.1,-1.46,29.35,1.15,1.73,1.67)
  # A shallow three-sided bay sits beside a sheltered entry, below the belt course.
  group('Bay foundation',.23)
  box(paint,8.5,-2.3,14,24.8,5.4,23)
  for j in (-1,0,1):
   bay=f@local(8.5+8.01*j,-7.2+abs(j)*1.97,0,j*.52)
   if i==0:
    group('Stacked bay '+str(j+2),.14,bay)
    box(paint,0,3.8,37.4,8.94,7.7,20)
    window(0,37.4,5.5,13.6,j!=1,1.6)
    box(iv,0,-.46,47.5,9.4,4,1.3)
    box(roof,0,2.1,48.7,9.4,10,1.1,(.12,0,0))
   group('Bay sash '+str(j+2),.11,bay)
   box(paint,0,1.3,14,8.9,2.68,23)
   window(0,16.28,5.51,12.3,(i+j)%3!=0,1.4+.47*(j+1))
   for z,col,h in [(4,iv,1.4),(6.7,trim,2.65),(9.1,iv,.92),(24,iv,1.03),(25.4,trim,1.44),(26.5,white,1.21)]:
    box(col,0,-.69,z,9.19,2.41,h)
   box(paint,0,-2,6.7,6.8,.55,1.94)
   if i==3 and j==0:
    # Countertop espresso maker with a brass group head and a little cup.
    box(wood,0,-2.36,11.2,6.6,1.85,.66)
    box('9c3627',-.35,-2.65,13.5,3.88,1.24,4.1)
    box(dark,-.35,-3.36,13,2.82,.55,2.66)
    box(gold,-.35,-3.75,14.24,1.26,.59,.54)
    box(wood,.54,-3.86,14.12,1.85,.4,.28)
    drum(white,-.35,-3.93,11.49,.62,1,.85,n=12)
  group('Entry',.2)
  box(iv,-12,-.94,15,12.3,2.5,19.5)
  box(door,-12,-2.34,14.83,10,1.18,17.8)
  box(dark,-12,-3,18.5,6.2,.48,6.26)
  box('f68b33',-12,-3.38,18.5,5.3,.41,5.53)
  box(iv,-12,-3.6,18.5,.49,.48,5.72)
  for side in (-1,1):
   box(wood,-12+side*2.06,-3,10.47,3.65,.66,6.1)
   box(door,-12+side*2.06,-3.42,10.47,2.85,.4,5.34)
  ball(gold,-8.35,-3.77,14,.7,n=8)
  box('bb9066',-12,-6,2.72,17.8,12.8,5.43)
  box(iv,-12,-6,5.61,18,13,1.14)
  box(trim,-12,-5.3,25.1,19.8,12.7,2)
  box(white,-12,-5.72,26.64,20.4,13.1,1.34)
  for j in range(5):
   h=5.38-j*1.1
   box('bf9268',-12,-13.6-j*2.55,h/2,12.9,2.68,h)
   box('f5dfb8',-12,-13.86-j*2.55,h,13.2,2.94,.61)
  group('Porch joinery',.095)
  for side in (-1,1):
   u=-12+side*7.28
   drum(iv,u,-10.4,6,.88,18.5,.72,n=14)
   for z,w,h in [(7.57,2.22,3.95),(10,2.56,.8),(22,1.94,.7),(23.56,2.56,1.42)]:
    box(white,u,-10.4,z,w,w,h)
   beam(iv,(u,-10.36,20.55),(u-side*3.36,-10.36,24.22),1.11)
   for j in range(6):
    box(iv,u,-12.4-j*2.47,8-j*1.04,.72,.71,5.82)
   beam(white,(u,-11,11.89),(u,-25.55,5.55),1.08)
   box(iv,u,-25.1,2.95,1.6,1.65,5.9)
   ball(white,u,-25.1,6.25,.96,n=8)
  box(wood,-5.01,-1.6,18.5,1.65,1.96,4.48)
  box(light,-5.01,-2.86,18.5,1.43,1.29,3)
  box(dark,-5.01,-2.6,20.25,2.26,2.02,.6)
  point_light(name+'Porch glow',f@V((-5.1,-5.1,18.3)),245,1.58,(1,.46,.12))
  if i==1:
   group('Scrolled porch',.16)
   for u in (-19,-5):
    for j in range(6):
     ball(iv,u+(-1 if u==-5 else 1)*j,-11,21+j*.5,.78,.83,1.25,n=8)
   for j in range(11):ball(white,-20+j*1.6,-11.6,24.2,.82,.73,1.4,n=8)
   box(door,-12,-11.9,25.15,19.8,1.1,.72)
  if i==0:
   group('Climbing rose',0)
   for j in range(27):
    u=-20+1.46*sin(.45*j)
    ball('698124',u,-4,4+j*1.17,1.35,.97,2,(0,.84*(-1)**j,0),n=5)
    if j%4==0:ball('e9675b',u+.54,-5,4+j*1.17,1.42,n=8)
  group('Front garden',0)
  for k,(u,v,r) in enumerate([(2,-14,5.4),(9,-16,5.9),(17,-13,4.73),(20,-7,4.05),(-21,-13,2.78)]):
   shrub(u,v,0,r,k%3)
  for j in range(2):
   tulip('Porch '+str(i)+' '+str(j),f@local(5+i*2+j*4.5,-18,4+j)@M.Scale(.65,4),i+j)
  group('Porch detail',0)
  # A different doorstep detail at every house.
  if i in (0,2):
   drum('b65736',-17,-8,6.14,1.13,2.35,1.65,n=14)
   for k in range(9):
    ball('638535',-17+cos(k),-8+sin(k),9.42,.64,.67,1.45,(0,.62,k),5)
  else:
   box('9b3826',-5,-3,12.55,3.25,1.32,3.71)
   box(gold,-5,-3.82,13,2.33,.36,.45)
