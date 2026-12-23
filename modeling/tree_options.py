"""Orchard studies, in the same local coordinates as the hillside."""
from cottage import part,geom,ball,V,M,tau,pi,sin,cos

def sweep(col,rings):
    n=len(rings[0])
    faces=[tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
    for i in range(len(rings)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    geom(col,[p for ring in rings for p in ring],faces)

def branch(nodes,wood='8a502e'):
    # A continuous curved taper with shallow flutes near the root.
    pts=[V(p) for p in nodes]
    rings=[]
    for i in range(len(pts)-1):
        p,q=pts[i:i+2]
        a=(q-pts[max(i-1,0)])*.5
        b=(pts[min(i+2,len(pts)-1)]-p)*.5
        for k in range(9 if i==len(pts)-2 else 8):
            t=k/8
            c=p+(a+((q-p)*3-2*a-b+((p-q)*2+a+b)*t)*t)*t
            tangent=a+((q-p)*3-2*a-b)*2*t+((p-q)*2+a+b)*3*t*t
            v=tangent.xyz.normalized()
            u=V((0,1,0)).cross(v).normalized()
            w=v.cross(u)
            rings.append([c.xyz+(u*cos(s)+w*sin(s))*c.w*(1+.065*cos(7*s+c.z*.04)) for s in (j*tau/28 for j in range(28))])
    sweep(wood,rings)

def leaf(origin,angle,length,width,lift,dip,col):
    d=V((cos(angle),sin(angle),0));side=V((-d.y,d.x,0))
    rings=[]
    for j in range(19):
        t=j/18
        center=V(origin)+d*length*t+V((0,0,lift*sin(t*pi)-dip*t))
        w=.05+width*sin(t*pi)**.76
        rings.append([center+side*w*cos(a)+V((0,0,w*(.44*sin(a)-.3*abs(cos(a))))) for a in (i*tau/16 for i in range(16))])
    sweep(col,rings)

def sculpted():
    branch([(0,0,0,10),(-1,0,9,6),(-2,0,31,4.6),(0,1,48,4),(4,2,80,2)])
    for d in [-1,1]:
        branch([(-1,0,33,3),(9*d,1,45,2.5),(24*d,0,51,1.7),(33*d,-2,66,.6)])
        branch([(11*d,1,46,1.7),(15*d,-4,52,1.4),(17*d,-9,74,.5)])
        branch([(20*d,0,50,1.3),(34*d,3,54,.9),(40*d,1,65,.5)])
    # Repeat the overlapping, low ellipsoids of the Ellicott maple.
    for x,y,z,r,h,c in [
        (-27,1,64,24,12,'80912c'),(24,3,65,25,13,'94a735'),
        (0,-9,67,22,12,'788d2b'),(-15,1,81,27,15,'899b26'),
        (19,-4,82,24,13,'91a431'),(4,2,95,23,13,'a7b836')]:
        ball(c,x,y,z,r,.88*r,h,(0,.07*sin(x),0),n=44)
        ball(c,x-r*.44,y-3,z+3,r*.62,r*.68,h*.88,n=36)
    return [(-32,-23,63,.51,-.15),(-16,-22,87,.5,.12),
            (-11,-29,58,.49,-.16),(0,-35,77,1.18,0),
            (30,-21,64,.52,.14),(22,-23,86,.52,.22)]

def grow(frame,style):
    part('35 · Apple tree',frame,0)
    points=sculpted() if style=='A' else spreading()
    for i in range(7):
        a=i*tau/7
        branch([(-1,0,16,3.2),(5*cos(a),5*sin(a),6,2.3),(12*cos(a),12*sin(a),1,1.1)])
    for i,(x,y,z,size,tilt) in enumerate(points):
        if i==3:continue
        side=1 if i in (0,2,5) else -1
        tip=V((x,y,z))+M.Rotation(tilt,3,'Y')@V((-1.8*side*size,0,11.8*size))
        branch([(x*.72,y+18,z+5,1.3),(tip.x+side*2,y+5,tip.z+2,.82),(*tip,.42)])
        leaf(tip,pi+.6 if side>0 else -.6,8,3,2,-.4,'739129')
    return points

def spreading():
    branch([(0,0,0,10),(-7,0,15,7),(-5,0,28,6),(5,1,40,5),(-1,2,57,4),(7,4,80,2)])
    branch([(3,0,37,4),(-9,0,45,3.7),(-29,-2,47,2.5),(-39,-6,64,1)])
    branch([(-28,-2,47,2),(-18,-7,57,1.5),(-17,-9,76,.75)])
    branch([(-2,0,33,4),(16,0,44,3.6),(35,-3,48,2.8),(43,-7,62,1)])
    branch([(14,0,44,2.9),(26,-4,53,2.4),(24,0,77,.6)])
    branch([(6,0,41,2.2),(12,-8,53,1.6),(8,-17,69,.64)])
    colors=['779629','94ae31','698521','91a92b','a0b836','82a127']
    def cluster(x,y,z,r,phase):
        ball('738b20',x,y,z-4,r*.84,r*.75,r*.49,n=36)
        for j in range(11):
            a=phase+j*tau/11
            length=r*(1+.12*cos(j*4))
            leaf((x,y,z+2),a,length,.32*r,4,13+3*sin(j*3),colors[j%6])
        for j in range(7):
            a=phase+.21+j*tau/7
            leaf((x,y,z+4),a,.88*r,.38*r,5,6+2*cos(j*3),colors[(j+3)%6])
        for j in range(4):
            leaf((x,y,z+5),phase+j*tau/4,.62*r,.31*r,4,-3,colors[(j+1)%6])
    cluster(-33,-3,65,21,.32)
    cluster(36,0,66,21,.57)
    cluster(-17,1,79,19,1.32)
    cluster(20,3,82,20,.72)
    cluster(2,1,93,20,1.63)
    ball('809926',1,-14,76,17,15,16,n=44)
    cluster(3,-10,91,17,.36)
    return [(-35,-15,49,.54,-.2),(-20,-19,81,.56,.24),
            (7,-18,55,.52,-.12),(1,-33,74,1.15,0),
            (33,-14,51,.54,.18),(26,-20,73,.56,.13)]
