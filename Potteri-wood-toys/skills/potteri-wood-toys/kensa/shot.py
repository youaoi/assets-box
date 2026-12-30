# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""仕上がりの絵: 斜め48度。通常版 tsujo、作家性版 sakka。 python kensa/shot.py フォルダ id…"""
import sys
import bpy, math, numpy as np; from mathutils import Vector; from PIL import Image
D,*ids=sys.argv[1:]; r=math.radians
for i in ids:
  for v,o_ in (('','tsujo'),('_sakka','sakka')):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{D}/{i}{v}.glb')
    o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices)); arm=next(x for x in bpy.data.objects if x.type=='ARMATURE')
    for x in bpy.data.objects:
        if x.type=='MESH' and x is not o: x.hide_render=True
    arm.animation_data.action=None
    for t in arm.animation_data.nla_tracks: t.mute=t.name!='stand'
    sc=bpy.context.scene; sc.frame_set(0); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); P=np.array([e.matrix_world @ q.co for q in e.data.vertices]); lo,hi=P.min(0),P.max(0); c=Vector((lo+hi)/2); size=float(max(hi[2]-lo[2],np.hypot(hi[0]-lo[0],hi[1]-lo[1])))*1.22
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.film_transparent=True; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,lo[2])); g=bpy.context.object; g.is_shadow_catcher=True
    w=sc.world=bpy.data.worlds.new('w'); w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(1,.97,.93,1); b.inputs[1].default_value=.6
    wo=w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0],wo.inputs[0])
    cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.type='ORTHO'; cd.ortho_scale=size
    a,h=r(48),r(8); d=Vector((math.sin(a)*math.cos(h),-math.cos(a)*math.cos(h),math.sin(h))); co.location=c+d*10; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=2; l.data.angle=.5; sc.collection.objects.link(l); l.rotation_euler=Vector((math.sin(a-.75),-math.cos(a-.75),1.5)).to_track_quat('Z','Y').to_euler()
    sc.cycles.samples=40; sc.render.resolution_x=sc.render.resolution_y=700; p=f'{D}/{i}_{o_}.png'; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    m=Image.open(p).convert('RGBA'); Image.alpha_composite(Image.new('RGBA',m.size,(253,243,232,255)),m).convert('RGB').save(p)
