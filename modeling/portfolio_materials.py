"""Shared cottage paints, enamel, brass and window emission for all seven sets."""
import bpy
mats={}
def material(c):
 if c not in mats:
  m=bpy.data.materials.new(c)
  rgb=[(int(c[i:i+2],16)/255)**2.2 for i in (0,2,4)]
  m.diffuse_color=(*rgb,1)
  m.use_nodes=True
  n=m.node_tree.nodes.get('Principled BSDF')
  n.inputs['Base Color'].default_value=m.diffuse_color
  n.inputs['Roughness'].default_value=.36 if c in ('a32b21','b53b28','eda33f') else .68
  if c=='eda33f':n.inputs['Metallic'].default_value=.42
  # Warm indoor panes, with a brighter lower sash and soft vertical highlight.
  illumination={
   'cc4815':((1,.135,.023,1),.99),
   'f68b33':((1,.48,.09,1),2.55),
   'ac663a':((1,.265,.035,1),3.1),
   'df964f':((1,.39,.062,1),5.2),
   'ffd88a':((1,.56,.15,1),8.0),
  }
  if c in illumination:
   tint,watts=illumination[c]
   n.inputs['Emission Color'].default_value=tint
   n.inputs['Emission Strength'].default_value=watts
  mats[c]=m
 return mats[c]
iv='fff1cf';sand='dcb78b';siding='f3d8aa';white='fff9e8';wood='74462b';dark='432a21';glass='69402b';light='ffd88a';red='a32b21';gold='eda33f';sage='799366'
