# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""できている GLB を同じカメラと光で描く(色替えの確認用)。 python scripts/preview.py bear_blue.glb 出力の名前"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from potteri import *
import potteri
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(sys.argv[1]))
o = max((x for x in bpy.data.objects if x.type == 'MESH'), key=lambda x: len(x.data.vertices))
arm = next((x for x in bpy.data.objects if x.type == 'ARMATURE'), None)
if arm and not (arm.animation_data and arm.animation_data.nla_tracks): arm = None
if arm: arm.animation_data.action = None
for x in bpy.data.objects:
    if x.type == 'MESH' and x is not o: x.hide_render = True      # 骨の表示用の形
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.world = bpy.data.worlds.new('w')
out = os.path.abspath(sys.argv[2]); potteri._render(o, lambda e: out+e, arm)
