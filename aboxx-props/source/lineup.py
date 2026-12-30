# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""並べて撮る。引数: <出力 png> <幅> <高さ> <カメラ x,y,z> <注視 x,y,z> <glb:x:y:yaw> ..."""
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for s in a[5:]:
    f, x, y, yaw = s.rsplit(":", 3)
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    root = bpy.data.objects.new("root", None)
    sc.collection.objects.link(root)
    for o in set(bpy.data.objects) - old - {root}:
        if o.parent is None:
            o.parent = root
    root.location = (float(x), float(y), 0)
    root.rotation_euler.z = math.radians(float(yaw))
m = bpy.data.materials.new("floor"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.36, 0.29, 1)
m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(m)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.92, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.45
l = bpy.data.lights.new("k", "AREA"); l.energy = 160; l.size = 1.6; l.color = (1, .93, .84)
lo = bpy.data.objects.new("k", l); lo.location = (-1.8, -1.6, 2.6); sc.collection.objects.link(lo)
lo.rotation_euler = (Vector((0, 0, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
c = bpy.data.cameras.new("c"); c.lens = 50
co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co
co.location = [float(v) for v in a[3].split(",")]
co.rotation_euler = (Vector([float(v) for v in a[4].split(",")]) - co.location).to_track_quat("-Z", "Y").to_euler()
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
sc.render.resolution_x, sc.render.resolution_y = int(a[1]), int(a[2])
sc.render.filepath = a[0]
bpy.ops.render.render(write_still=True)
