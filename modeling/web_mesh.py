"""Pack evaluated Blender geometry with run-length encoded sRGB paint."""
import base64, math, struct
from itertools import groupby
import bpy

def paint(mat):
    # Read the final node value, including local enamel overrides.
    node=mat.node_tree.nodes.get('Principled BSDF') if mat.node_tree else None
    rgb=node.inputs['Base Color'].default_value if node else mat.diffuse_color
    return bytes(round(255*min(1,max(0,v))**(1/2.2)) for v in rgb[:3])

def export_parts(scene, region, w, h, pitch):
    deps=bpy.context.evaluated_depsgraph_get()
    parts=[]
    for obj in scene.objects:
        if obj.type not in ('MESH','FONT','CURVE') or obj.name=='Plane': continue
        ev=obj.evaluated_get(deps)
        m=ev.to_mesh()
        try:
            m.calc_loop_triangles()
            palette=[int.from_bytes(paint(mat),'big') for mat in m.materials]
            v=bytearray()
            for vert in m.vertices:
                x,y,z=ev.matrix_world@vert.co
                assert abs(x)<w/2 and abs(y*math.sin(pitch)+z*math.cos(pitch))<h/2,(obj.name,x,y,z)
                v.extend(struct.pack('<hhh',round(x*32),round(z*32),round(-y*(16 if region=='car' else 32))))
            colors=[None]*len(m.vertices)
            splits={}
            indices=[]
            for tri in m.loop_triangles:
                color=palette[tri.material_index]
                for i in tri.vertices:
                    if colors[i] is None: colors[i]=color
                    elif colors[i]!=color:
                        # Keep the original vertex order for the rail and joint rigs.
                        key=(i,color)
                        if key not in splits:
                            splits[key]=len(colors)
                            colors.append(color)
                            v.extend(v[6*i:6*i+6])
                        i=splits[key]
                    indices.append(i)
            runs=[]
            for color,group in groupby(colors):
                runs.extend([sum(1 for _ in group),palette[0] if color is None else color])
            code='H' if len(colors)<65536 else 'I'
            idx=struct.pack('<'+str(len(indices))+code,*indices)
            parts.append([obj.name,base64.b64encode(v).decode(),base64.b64encode(idx).decode(),runs])
        finally:
            ev.to_mesh_clear()
    return parts
