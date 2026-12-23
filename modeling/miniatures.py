"""Shared Blender studio, editable lettering and cable car assembly. Units are artboard pixels."""
import bpy, math, json, base64, struct
from mathutils import Vector, Matrix
from math import pi

def studio(scene, scale,offset=Vector((0,0,0)),facade=None):
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world.color=(.86,.84,.78)
    for name,loc,power,width,color in [
        ('Window light',(-155,-190,300),1650000,135,(1,.82,.63)),
        ('Warm rim',(139,66,190),900000,130,(1,.85,.69)),
        ('Facade bounce',(0,-166,94),53500,95,(1,.84,.64))]:
        def position(point):
            if name=='Facade bounce' and facade is not None:
                return facade@Vector(point)
            return offset+Vector(point)*scale
        bpy.ops.object.light_add(type='AREA',location=position(loc))
        lamp=bpy.context.object
        lamp.name=name
        lamp.data.energy=power*scale**2
        lamp.data.shape='DISK'
        lamp.data.size=width*scale
        lamp.data.color=color
        lamp.rotation_euler=(position((0,-44,50) if name=="Facade bounce" else (0,0,35))-lamp.location).to_track_quat('-Z','Y').to_euler()

class Kit:
    def __init__(self,scene):
        self.scene=scene
        self.materials={}
        self.parts=[]
        self.frame=Matrix.Identity(4)
        self.groups={}

    def enamel(self,color):
        if color not in self.materials:
            # Use the same lacquer, window glow and brass as the cottage.
            from portfolio_materials import material
            mat=material(color)
            if color in ('fffbeb','fffdf5','f25022','7fba00','00a4ef','ffb900','ffbc05'):
                mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.36
            if color=='ffbc05':
                # Saturated coach enamel underneath the ivory studio bounce.
                finish=mat.node_tree.nodes.get('Principled BSDF').inputs
                finish['Base Color'].default_value=(.82,.47,.001,1)
                finish['Metallic'].default_value=.46
                finish['Specular IOR Level'].default_value=.22
            self.materials[color]=mat
        return self.materials[color]

    def add(self,obj,part,color,matrix):
        if part not in self.groups:
            coll=bpy.data.collections.new(part)
            self.scene.collection.children.link(coll)
            self.groups[part]=coll
        self.groups[part].objects.link(obj)
        obj.matrix_world=self.frame@matrix
        obj.data.materials.append(self.enamel(color))
        self.parts.append((obj,part,color))

    def box(self,part,color,x,y,z,w,d,h,r=.4):
        mesh=bpy.data.meshes.new(part)
        mesh.from_pydata([(i*w/2,j*d/2,k*h/2) for k in (-1,1) for j in (-1,1) for i in (-1,1)],[],
            [(0,2,3,1),(4,5,7,6),(0,1,5,4),(3,2,6,7),(2,0,4,6),(1,3,7,5)])
        obj=bpy.data.objects.new(part,mesh)
        self.add(obj,part,color,Matrix.Translation((x,y,z)))
        mod=obj.modifiers.new('Soft corners','BEVEL')
        mod.width=min(r,.45*min(w,d,h));mod.segments=4;mod.harden_normals=True

    def disc(self,part,color,x,y,z,r,depth,axis='Y'):
        q=Matrix.Rotation(pi/2,4,'X' if axis=='Y' else 'Y')
        mesh=bpy.data.meshes.new(part)
        n=32
        verts=[(r*math.cos(i*pi*2/n),r*math.sin(i*pi*2/n),s*depth/2) for s in (-1,1) for i in range(n)]
        mesh.from_pydata(verts,[],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
        obj=bpy.data.objects.new(part,mesh)
        self.add(obj,part,color,Matrix.Translation((x,y,z))@q)
        bevel=obj.modifiers.new('Rolled rim','BEVEL'); bevel.width=min(.35,depth*.22);bevel.segments=3

    def type(self,part,word,color,frame,width,height,relief=.2):
        font=bpy.data.curves.new(word,'FONT')
        font.body=word; font.align_x='CENTER';font.align_y='CENTER'
        font.size=10;font.extrude=relief;font.bevel_depth=.065 if relief else 0;font.bevel_resolution=2
        if word in ('Crêpes','Tina’s','Treat'):font.shear=.18
        obj=bpy.data.objects.new(word,font)
        self.add(obj,part,color,Matrix.Identity(4))
        bpy.context.view_layer.update()
        a,b,_=obj.dimensions
        obj.matrix_world=self.frame@frame@Matrix.Diagonal((width/max(.01,a),height/max(.01,b),1,1))

    def marker(self,name,center,angle,scale=1):
        self.frame=Matrix.Translation(center)@Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)
        b,d=self.box,self.disc
        width,height=(46,25) if name=='Intel' else (28,28)
        part=name+' · garden marker'
        # Freestanding enamel plaques on cedar posts. Keep the roundovers and
        # screw heads proud of the glazing even at the wide portfolio view.
        for side in (-1,1):
            x=side*(width/2-4)
            b(part,'74462b',x,0,9,3,4,19,.85)
            b(part,'eda33f',x,0,8,3.5,4.5,2)
        if name=='Intel':
            b(part,'805034',0,0,24,width+1,7,height+1,3)
            b(part,'eda33f',0,-1.7,24,width,6,height,2.6)
            b(part,'fffbeb',0,-3,24,width-2.1,5.7,height-2.1,2.5)
            self.type(part,'intel','0054ab',Matrix.Translation((0,-6.4,24))@Matrix.Rotation(pi/2,4,'X'),33.5,15.7,.79)
            for s in (-1,1):
                for k in (-1,1):
                    d(part,'eda33f',s*18.9,-5.95,24+k*8.5,.89,.82)
                    b(part,'74462b',s*18.9,-6.4,24+k*8.5,1.04,.18,.20)
        elif name=='Microsoft':
            b(part,'74462b',0,.6,22,29,6,29,3.1)
            b(part,'fffdf5',0,-.5,22,27.4,6.1,27.4,2.7)
            for i,tint in enumerate(['f25022','7fba00','00a4ef','ffb900']):
                x=6.2 if i%2 else -6.2
                z=28.2 if i<2 else 15.8
                b(part,tint,x,-3.9,z,11.1,4.6,11.1,1.48)
        for obj in self.groups[part].objects:
            obj.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.34
        self.frame=Matrix.Identity(4)

    def tram(self,center,angle,scale,gauge):
        self.frame=Matrix.Translation(center)@Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)
        b,d=self.box,self.disc
        honey='ffbc05';brass='eda33f';cream='fff1cf';brown='74462b';red='a32b21';iron='312c24'
        b('Undercarriage',iron,0,0,10,43,82,6,1.6)
        for y in (-32,32):
            b('Undercarriage',iron,0,y,6,32,9,6)
            for x in (-gauge/(2*scale),gauge/(2*scale)):
                d('Rail wheels',iron,x,y,6.1,5,4,'X')
                d('Rail wheels',brass,x*1.27,y,6.1,2.7,.7,'X')
        b('Coachwork',brown,0,0,14,56,89,3,1)
        b('Coachwork',honey,0,0,25,52,84,20,1.7)
        # Open cab with varnished bench slats and a brass grab rail.
        for s in (-1,1):
            for j in range(4):
                b('Oak benches','b57238',0,s*24,37.4+j*1.82,45,1.85,1.57,.52)
            b('Oak benches','db9647',0,s*31,36.2,45,13,1.6,.72)
            for u in (-18,18):
                b('Grab bars',brass,u,s*22,47,.98,.98,22,.44)
        b('Cab interior','ae5a24',0,0,47,48,2,23)
        for u in (-15,0,15):
            b('Amber transoms','f68b33',u,0,50,11.5,2.6,10,1.1)
        for x in (-1,1):
            b('Side panels',red,x*26,0,30,1,85,2)
            for j in range(-3,4):
                b('Side panels',brass,x*26,j*11,22,1,10,10)
                b('Side panels',honey,x*26.5,j*11,22,1,8.6,8.6)
                if abs(j)<2:b('Side glazing','ae692b',x*24,j*11,47,2,10,23)
                b('Window stiles',honey,x*25,j*11-5,47,3,1.8,25)
            b('Running boards',brown,x*28,0,10,5,80,2)
            b('Side trim',cream,x*26,0,35,2,85,1.7)
            b('Handrails',brass,x*27,0,43,1,82,1)
        for side in (-1,1):
            f=43*side
            b('Front panel',honey,0,f,25,53,3,22,1)
            for x in range(-23,24,3):
                b('Front panel','e7a127',x,f+side*1.5,24,.52,.42,17)
            for z,col in [(14,iron),(16,red),(34,red),(36,cream),(58,brown),(60,red)]:
                b('Waist trim',col,0,f+side,z,55,2.8,1.5)
            for x in (-16,0,16):
                for z in (37,57):b('Window rebates',brown,x,f, z,16,2,1.8)
                b('Glass glints','f5c57a',x-5.9,f+side*1.65,48,.72,.4,15)
                b('Glass glints',brass,x,f+side*1.8,42,13,.4,.65)
            for x in (-25,-8,8,25):
                b('Window stiles',honey,x,f+side,47,2.4,3,23)
                b('Window stiles',cream,x-.5,f+side*2.6,47,.55,.4,21)
            for z,r,col in [(2,6,iron),(3,5,brass),(4,3.7,'ffd88a')]:
                d('Headlamp',col,0,f+side*z,25,r,1.6)
            for x in (-23,23):d('Marker lights',red,x,f+side*2,18,1.4,1)
            b('Fender',iron,0,f+side*3,9,51,4,3)
            for x in (-18,18):b('Fender',brown,x,f+side*3,12,2,2,8)
        b('Roof',brown,0,0,62,61,98,4,1.8)
        b('Roof',honey,0,0,64,62,98,3,1.4)
        b('Clerestory',honey,0,0,69,41,76,9,2)
        for s in (-1,1):
            for y in range(-30,31,10):b('Clerestory',brown,s*20,y,69,2,8,4)
        b('Roof',brass,0,0,74,46,80,3,1.2)
        b('Roof',honey,0,0,75,43,77,2,1)
        for x in (-15,-10,-5,0,5,10,15):
            b('Roof ribs',brass,x,0,76,.65,72,.55)
        for y in (-24,24):
            b('Roof vents',brown,0,y,77,13,5,2)
            b('Roof vents',honey,0,y,78,15,6,1.5)
        self.frame=Matrix.Identity(4)

    def export(self,path,basis):
        # Export evaluated bevels and letter outlines to the browser, independent of scene lights.
        deps=bpy.context.evaluated_depsgraph_get()
        chunks={}
        for obj,part,color in self.parts:
            ev=obj.evaluated_get(deps)
            mesh=ev.to_mesh()
            mesh.calc_loop_triangles()
            mat=basis.inverted()@ev.matrix_world
            v,f=chunks.setdefault((part,color),([],[]))
            start=len(v)//3
            for vertex in mesh.vertices:v.extend(mat@vertex.co)
            for tri in mesh.loop_triangles:f.extend(start+i for i in tri.vertices)
            ev.to_mesh_clear()
        def pack(code,values):
            return base64.b64encode(struct.pack('<'+str(len(values))+code,*values)).decode()
        encoded=[[name,color,pack('f',v),pack('I',f)] for (name,color),(v,f) in chunks.items()]
        path.write_text('mountStudioParts('+json.dumps(path.stem.split('-')[0])+','+json.dumps(encoded)+');\n')
