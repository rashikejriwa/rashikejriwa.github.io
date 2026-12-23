"""The same hanging points are used in the hill and the fruit study."""
from cottage import part,geom,ball,M
from math import cos,sin,pi,exp

# Keep the five vertical drops over the shelf of grass.
positions=[(-35,-34,69,.43,-.22),(-19,-29,87,.46,.14),
           (-10,-32,56,.39,-.13),(0,-40,82,1.18,0),
           (29,-27,66,.43,.26),(19,-31,92,.45,-.09)]

def spurs(frame):
    """Taper from a buried fork inside each crown to the fruit stem."""
    from gardens import limb
    from mathutils import Vector
    part('35 · Orchard branches',frame,0)
    for i,(x,y,z,size,tilt) in enumerate(positions):
        if i==3:continue
        side=1 if i in (0,2,5) else -1
        tip=Vector((x,y,z))+M.Rotation(tilt,3,'Y')@Vector((-1.8*side*size,0,11.8*size))
        d=1 if x<0 else -1
        fork=tip+Vector((d*4,4,2.7))
        limb(tip+Vector((d*11,22,1)),fork,1.45,.94)
        limb(fork,tip,.95,.48)
        # A spray of leaves folds over one shoulder. The broken outline
        # hides the stem junction even for the shorter crabapple.
        limb(fork,tip+Vector((d*2,-3,.5)),.76,.43)
        for j,(a,b,h,w,r) in enumerate([(3,-3,-1,4.6,.52),(-2,-2,1,3.7,-.42),(5,1,2,5,.16)]):
            col=['728c22','98aa35','83972c'][(j+i)%3]
            ball(col,*(tip+Vector((a*d,b,h))),w,2.35,1.4,(.35,d*r,.18*d),n=20)

def apple(i,frame,style='A'):
    part('35 · Orchard fruit '+str(i),frame,0)
    # Broad shoulders and an uneven five-lobed calyx. Each cultivar has a
    # distinct silhouette, with a softly recessed stem instead of a flat cap.
    radius,height,taper,lobes,dimple,leaf={
        'A':(9.55,8.65,.14,.034,3.5,1.),
        'B':(8.45,10.45,.21,.046,3.,.76),
        'C':(8.05,7.25,.08,.017,2.45,1.15)
    }[style]
    phase=1.71*i
    n=36
    points=[]
    for j in range(1,28):
        t=pi*j/28
        for k in range(n):
            a=2*pi*k/n
            rib=cos(5*a+phase)
            r=radius*sin(t)*(1+taper*cos(t)+lobes*rib+.025*sin(2*a+phase))
            h=height*cos(t)-dimple*exp(-6*t*t)+1.65*exp(-8*(pi-t)**2)
            h+=sin(t)*(.63*cos(2*a)+.58*rib*cos(t)+.4*sin(a+phase))
            points.append((r*cos(a),r*sin(a),h))
    points.extend([(0,0,height-dimple),(0,0,1.65-height)])
    faces=[]
    for j in range(n):
        k=(j+1)%n
        faces.extend([(len(points)-2,j,k),(len(points)-1,26*n+k,26*n+j)])
        for ring in range(26):
            a=ring*n+j;b=ring*n+k
            faces.append((a,b,b+n,a+n))
    geom('fffdf4',points,faces)
    side=1 if i in (0,2,5) else -1
    ball('684126',-.84*side,0,height-.1,.79,.79,4.25,(0,-.28*side,0),n=16)
    # A folded, tapered leaf, curling toward the branch.
    def blade(d,size,y):
        pts=[];faces=[]
        for j in range(15):
            u=j/14
            width=.05+2.52*sin(pi*u)**.82*size
            for k in range(10):
                a=2*pi*k/10
                pts.append((side*(-1+d*u*10*size),y+width*cos(a),
                  height+1+size*(u*3.9+1.85*sin(u*pi)+.62*width*sin(a)+.48*width*cos(a))))
            if j:
                for k in range(10):
                    a=10*j+k;b=10*j+(k+1)%10
                    faces.append((a-10,b-10,b,a))
        faces.extend([tuple(range(10)),tuple(range(140,150))])
        geom('779326' if d==1 else '9cae36',pts,faces)
    blade(1,leaf*(1+.13*cos(phase)),0)
    if style=='C' or i==1:blade(-1,leaf*.61,1)
