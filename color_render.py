"""Run with blender -b -t 4 -P code/color_render.py. Dimensions scaled uniformly."""
import bpy as b,math,os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False
s.render.resolution_x=1000;s.render.resolution_y=540;s.render.resolution_percentage=100
s.world=b.data.worlds.new('Studio');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.33,.34,.4,1)
def aim(o,target=(0,0,0)):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(.81,-3.8,1.86));s.camera=b.context.object;aim(s.camera,(0,0,-.055));s.camera.data.lens=60
for loc,size,energy in [((-2,1,2.6),2.1,165),((2,-2,3),2,52),((0,3,.7),1,40)]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;aim(o);o.data.energy=energy;o.data.shape='RECTANGLE';o.data.size=size;o.data.size_y=size*.55
def mat(name):
 m=b.data.materials.new(name);m.use_nodes=True;return m,m.node_tree.nodes.get('Principled BSDF')
wood,p=mat('Oak');p.inputs['Roughness'].default_value=.51
nodes=wood.node_tree.nodes;link=wood.node_tree.links.new
tc=nodes.new('ShaderNodeTexCoord');scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(.68,18,1)
link(tc.outputs['Object'],scale.inputs[0])
n=nodes.new('ShaderNodeTexNoise');link(scale.outputs[0],n.inputs[0]);n.inputs['Scale'].default_value=3;n.inputs['Detail'].default_value=5;n.inputs['Distortion'].default_value=.4
r=nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.26;r.color_ramp.elements[0].color=(.092,.034,.012,1);r.color_ramp.elements[1].position=.75;r.color_ramp.elements[1].color=(.63,.34,.15,1)
link(n.outputs[0],r.inputs[0]);link(r.outputs[0],p.inputs[0])
for i in range(-6,7):
 b.ops.mesh.primitive_cube_add(location=(-i*.078,i*.6453,-.05),scale=(5,.3249,.05))
 o=b.context.object;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(wood);o.rotation_euler.z=.12
 mod=o.modifiers.new('Edges','BEVEL');mod.width=.002;mod.segments=3
cer,p=mat('Glazed ivory');p.inputs[0].default_value=(.72,.78,.79,1);p.inputs['Roughness'].default_value=.21
from mathutils import Color
ramp=[tuple(map(float,line.split())) for line in (root/'assets'/'palette.txt').read_text().splitlines()]
for name in ['Core15']:
 b.ops.wm.stl_import(filepath=str(root/'experiment'/'prototypes'/(name+'.stl')),global_scale=.01)
 o=b.context.object;o.data.materials.append(cer)
 col=o.data.color_attributes.new(name='Height',type='FLOAT_COLOR',domain='POINT')
 for i,v in enumerate(o.data.vertices):
  z=max(5 if v.co.z<=0 else v.co.z*o.scale.z*100,4.4)
  u=.5+.5*(z-5)/(1.4 if z>5 else .6)
  col.data[i].color=(*ramp[min(255,round(255*u))],1)
 nodes=cer.node_tree.nodes;link=cer.node_tree.links.new
 attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='Height'
 link(attr.outputs['Color'],p.inputs['Base Color'])
 p.inputs['Roughness'].default_value=.5
 s.view_settings.view_transform='Standard'
 for item in s.objects:
  if item.type=='LIGHT':item.data.energy*=.55
 
 for poly in o.data.polygons:poly.use_smooth=poly.normal.z>.5
 s.render.filepath=str(root/'fig'/(name+'_map.png'));b.ops.render.render(write_still=True)
 b.data.objects.remove(o,do_unlink=True)
