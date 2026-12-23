"""Cottage bounce lighting for separately projected miniature scenes."""
import bpy

def cottage_daylight(scene, floor_z=-6):
    # The floor returns light into recesses but must never cover the white page.
    floor=scene.objects.get('Plane')
    if floor is None:
        bpy.ops.mesh.primitive_plane_add(size=6700,location=(0,0,floor_z))
        floor=bpy.context.object
    floor.visible_camera=False
    mat=bpy.data.materials.new('Cottage · ivory bounce')
    mat.use_nodes=True
    surf=mat.node_tree.nodes.get('Principled BSDF').inputs
    surf['Base Color'].default_value=tuple((v/255)**2.2 for v in (255,253,247))+(1,)
    surf['Roughness'].default_value=.68
    surf['Emission Color'].default_value=(1,1,1,1)
    surf['Emission Strength'].default_value=.38
    floor.data.materials.clear()
    floor.data.materials.append(mat)
