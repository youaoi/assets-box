# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""GLB を並べて描く（確認用）。python look.py <出力.png> <見下ろす角度> <向き> <1体の px> a.glb b.glb …"""
import math, os, sys
import bpy
from mathutils import Vector
out, pitch, yaw, px, fs = os.path.abspath(sys.argv[1]), *map(float, sys.argv[2:5]), sys.argv[5:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32
a, e = math.radians(yaw), math.radians(pitch); d = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); side = Vector((math.cos(a), math.sin(a), 0)); n = len(fs); W = 1.45
for k, f in enumerate(fs):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f)); new = set(bpy.data.objects)-old; arm = next((o for o in new if o.type == 'ARMATURE'), None); big = max((o for o in new if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
    if arm and arm.animation_data: arm.animation_data_clear()
    for o in new:
        if o.type == 'MESH' and o is not big: o.hide_render = True
        if o.parent is None: o.location += side*(k-(n-1)/2)*W
bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.82, .74, .62, 1); b.inputs['Roughness'].default_value = 1; g.data.materials.append(m)
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (1, .97, .93, 1); bg.inputs[1].default_value = .6
wo = w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], wo.inputs[0])
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = W*max(n, 1); c.location = Vector((0, 0, .5))+d*20; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 2; l.data.angle = .5; l.rotation_euler = Vector((math.sin(a-.75), -math.cos(a-.75), 1.5)).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(l)
sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = int(px*n), int(px); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
