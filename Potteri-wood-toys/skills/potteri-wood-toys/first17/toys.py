# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""17体の骨タイプ・付け根・部品の割り当て。python toys.py 出力先 入力…  （<id>.blend か <id>.glb）
bind の値: '骨' / 'Left…'（x<0 の頂点は Right…）/ ('z'|'y', 骨A, 骨B, a, b) 座標 a→b で A から B へなめらかに / {骨: 重み}"""
import bpy, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import rig
def quad(hy, hz, fy, by, lx, legz, bz, tail=None):
    """hy,hz=頭の付け根 fy,by=前足と後ろ足の y"""
    J = {'Hips': (0,by,bz), 'Spine': (0,by-.03,bz), 'Head': (0,hy,hz), 'LeftShoulder': (lx*.8,fy,legz+.05), 'LeftUpperArm': (lx,fy,legz), 'LeftLowerArm': (lx,fy,legz*.5), 'LeftHand': (lx,fy,.03),
         'LeftUpperLeg': (lx,by,legz), 'LeftLowerLeg': (lx,by,legz*.5), 'LeftFoot': (lx,by,.03)}
    if tail: J['Tail'] = tail
    return J
def car(fw, fx, fr, bw, bx, br, bz, top):
    return {'Hips': (0,bw,bz), 'Spine': (0,bw,bz), 'Chest': (0,bw*.4,bz+.05), 'UpperChest': (0,fw*.5,bz+.1), 'Neck': (0,0,top-.05), 'Head': (0,.05,top), 'LeftShoulder': (.1,fw,fr+.06), 'LeftUpperArm': (.15,fw,fr+.04), 'LeftLowerArm': (fx*.7,fw,fr+.02), 'LeftHand': (fx,fw,fr),
            'LeftUpperLeg': (.1,bw,br+.06), 'LeftLowerLeg': (bx*.7,bw,br+.02), 'LeftFoot': (bx,bw,br)}
def fish(hip, head, fin, tail):
    x, y, z = fin; return {'Hips': hip, 'Head': head, 'LeftShoulder': (x-.08,y,z), 'LeftUpperArm': fin, 'LeftLowerArm': (x+.08,y,z-.05), 'LeftHand': (x+.15,y,z-.1), 'Tail': tail}
def stand(hip, chest, head, sh, elbow, hand, lx, lz, ly=0):
    return {'Hips': (0,0,hip), 'Spine': (0,0,hip+.02), 'UpperChest': (0,0,chest), 'Head': (0,0,head), 'LeftShoulder': (sh[0]*.6,sh[1],sh[2]), 'LeftUpperArm': sh, 'LeftLowerArm': elbow, 'LeftHand': hand,
            'LeftUpperLeg': (lx,ly,lz+.04), 'LeftLowerLeg': (lx,ly,lz), 'LeftFoot': (lx,ly,lz*.4)}
LEGS = {'leg_front': 'LeftUpperArm', 'leg_back': 'LeftUpperLeg'}
TOYS = {
 'corgi': dict(kind='quad', joints=quad(.02,.50,0,.55,.2,.22,.32,(0,.64,.44)), bind={**LEGS, 'body': 'Spine', 'chest': 'Spine', 'tail': 'Tail'}),
 'hippo': dict(kind='quad', amp=dict(leg=.4), joints=quad(.10,.52,.03,.50,.2,.24,.45), bind={**LEGS, 'body': 'Spine'}),
 'rhino': dict(kind='quad', joints=quad(.04,.52,.05,.52,.2,.24,.45), bind={**LEGS, 'body': 'Spine'}),
 'panda': dict(kind='quad', joints=quad(.14,.46,.06,.36,.165,.2,.32,(0,.60,.28)), bind={**LEGS, 'body': 'Spine', 'tail': 'Tail'}),
 'dino': dict(kind='quad', amp=dict(head=.5), joints=quad(-.10,.64,0,.50,.2,.26,.42,(0,.72,.28)), bind={**LEGS, 'body': ('y','Spine','Tail',.62,.92)}),
 'platypus': dict(kind='quad', joints=quad(.02,.46,-.05,.50,.2,.2,.38,(0,.52,.30)), bind={**LEGS, 'body': ('y','Spine','Head',.12,-.28), 'tail': 'Tail'}),
 'truck': dict(kind='car', hard=True, joints=car(-.24,.3,.19,.37,.3,.205,.24,.84), bind={'wheel_front': 'LeftHand', 'hub_front': 'LeftHand', 'wheel_back': 'LeftFoot', 'hub_back': 'LeftFoot', '*': 'Spine'}),
 'racer': dict(kind='car', hard=True, joints=car(-.30,.35,.23,.345,.35,.245,.24,.6), bind={'wheel_front': 'LeftHand', 'hub_front': 'LeftHand', 'wheel_back': 'LeftFoot', 'hub_back': 'LeftFoot', '*': 'Spine'}),
 'shark': dict(kind='fish', joints=fish((0,.75,.42),(0,.40,.48),(.30,.66,.32),(0,1.32,.42)), bind={'*': 'Hips', 'fin_tail': 'Tail', 'fin_side': 'LeftUpperArm'}),
 'angler': dict(kind='fish', joints=fish((0,.05,.38),(0,-.10,.76),(.40,.0,.32),(0,.40,.35)), bind={'*': 'Hips', 'rod': 'Head', 'light': 'Head', 'fin_tail': 'Tail', 'fin_side': 'LeftUpperArm'}),
 'duck': dict(kind='stand', joints={**stand(.12,.40,.51,(.24,.0,.42),(.28,.15,.33),(.28,.35,.27),.19,.11,.12)}, amp=dict(arm=.6, armf=0), bind={'body': 'Spine', 'wing': 'LeftUpperArm', 'foot': 'LeftFoot'}),
 'bat': dict(kind='stand', joints=stand(.12,.34,.43,(.2,.05,.34),(.4,.06,.36),(.62,.06,.3),.1,.12), amp=dict(arm=.55), bind={'body': 'spine', 'wing': 'LeftUpperArm', 'foot': 'LeftFoot'}),
 'robot': dict(kind='stand', hard=True, amp=dict(head=.7), joints={**stand(.18,.5,.57,(.32,0,.47),(.50,0,.46),(.58,0,.32),.195,.17), 'Hips': (0,.2,.18), 'Spine': (0,.2,.2), 'Head': (0,.1,.57)}, bind={'body': 'Spine', 'button1': 'Spine', 'button2': 'Spine', 'button3': 'Spine', 'arm': 'LeftUpperArm', 'foot': 'LeftFoot'}),
 'blocks': dict(kind='round', hard=True, amp=dict(head=.35, body=.6), joints={'Hips': (0,0,.02), 'Spine': (0,0,.36), 'Head': (0,0,.73), 'LeftUpperLeg': (.40,0,.20), 'LeftLowerLeg': (.5,0,.1), 'LeftFoot': (.59,0,.02)}, bind={'red': 'Hips', 'blue': 'Spine', 'yellow': 'Head', 'green': 'LeftUpperLeg'}),
 'jelly': dict(kind='jelly', joints={'Hips': (0,0,.42), 'UpperChest': (0,0,.6), 'Head': (0,0,.8), 'LeftShoulder': (.1,-.1,.5), 'LeftUpperArm': (.18,-.18,.5), 'LeftLowerArm': (.22,-.22,.25), 'LeftHand': (.24,-.24,.03), 'LeftUpperLeg': (.18,.18,.5), 'LeftLowerLeg': (.22,.22,.25), 'LeftFoot': (.24,.24,.03)},
   bind={'body': ('z','Hips','UpperChest',.41,1.0), 'leg1': {'LeftUpperArm': .5, 'RightUpperArm': .5}, 'leg2': 'LeftUpperArm', 'leg3': {'LeftUpperArm': .5, 'LeftUpperLeg': .5}, 'leg4': 'LeftUpperLeg', 'leg5': {'LeftUpperLeg': .5, 'RightUpperLeg': .5}, 'leg6': 'RightUpperLeg', 'leg7': {'RightUpperArm': .5, 'RightUpperLeg': .5}, 'leg8': 'RightUpperArm', 'eye': ('z','Hips','UpperChest',.41,1.0)}),
 'plane': dict(kind='plane', hard=True, joints={'Hips': (0,.1,.45), 'UpperChest': (0,-.3,.53), 'Neck': (0,-.5,.56), 'Head': (0,-.6,.56), 'LeftShoulder': (.05,.18,.41), 'LeftUpperArm': (.2,.18,.41), 'LeftLowerArm': (.5,.18,.40), 'LeftHand': (.85,.18,.38), 'LeftUpperLeg': (.1,0,.25), 'LeftLowerLeg': (.2,0,.2), 'LeftFoot': (.41,0,.165), 'Tail': (0,.62,.54)},
   bind={'*': 'Hips', 'propeller': 'Head', 'propeller1': 'Head', 'propeller2': 'Head', 'propeller3': 'Head', 'nose': 'Head', 'wing': 'LeftUpperArm', 'tailplane': 'Tail', 'fin': 'Tail'}),
 'top': dict(kind='top', hard=True, joints={'Hips': (0,0,.02), 'Head': (0,0,.7)}, bind={'body': 'Hips'})}
# グループのない3体（corgi, duck, shark）用: つながった塊の中心 (|x|,y,z) からいちばん近い名前を選ぶ
PARTS = {'corgi': dict(head=(0,-.11,.6), chest=(0,-.08,.27), body=(0,.33,.35), leg_front=(.2,0,.12), leg_back=(.2,.55,.09), ear=(.29,.07,.85), tail=(0,.72,.45), nose=(0,-.47,.6), eye=(.24,-.25,.67)),
         'duck': dict(head=(0,0,.76), body=(0,.2,.32), bill=(0,-.42,.7), wing=(.27,.22,.32), foot=(.2,.14,.06), eye=(.19,-.24,.8)),
         'shark': dict(body=(0,.74,.44), fin_top=(0,.88,.8), fin_tail=(0,1.47,.38), fin_side=(.34,.73,.2), eye=(.27,.3,.6))}
def parts(o):
    """つながった塊ごとの頂点番号"""
    n = len(o.data.vertices); root = list(range(n))
    def find(a):
        while root[a] != a: root[a] = root[root[a]]; a = root[a]
        return a
    V = np.array([v.co for v in o.data.vertices]); key = {}
    for i, v in enumerate(np.round(V, 4)): j = key.setdefault(tuple(v), i); root[find(i)] = find(j)
    for e in o.data.edges: root[find(e.vertices[0])] = find(e.vertices[1])
    ix = {}; [ix.setdefault(find(i), []).append(i) for i in range(n)]
    return list(ix.values())
def regroup(o, name):
    V = np.array([v.co for v in o.data.vertices])
    for vs in parts(o):
        c = (V[vs].min(0)+V[vs].max(0))/2; c[0] = abs(c[0]); g = min(PARTS[name], key=lambda k: np.linalg.norm(c-np.array(PARTS[name][k])))
        (o.vertex_groups.get(g) or o.vertex_groups.new(name=g)).add(vs, 1, 'REPLACE')
def run(src, out, name=None):
    os.makedirs(out, exist_ok=True)
    name = name or os.path.splitext(os.path.basename(src))[0]; S = TOYS[name]
    if src.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=src)
    else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
    o = max((x for x in bpy.data.objects if x.type == 'MESH' and x.name != 'Cube'), key=lambda x: len(x.data.vertices))
    for x in list(bpy.data.objects):
        if x != o: bpy.data.objects.remove(x)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if not o.vertex_groups: regroup(o, name)
    gn = {g.index: g.name for g in o.vertex_groups}; lab = [gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else None for v in o.data.vertices]; V = np.array([v.co for v in o.data.vertices])
    lift = -V[:, 2].min(); S = {**S, 'joints': dict(S['joints'])}
    def mid(g): P = V[[i for i, x in enumerate(lab) if x == g]]; return (P.min(0)+P.max(0))/2
    for g, bone in (('wheel_front_L', 'LeftHand'), ('wheel_back_L', 'LeftFoot')):      # 車輪は、実際の円の中心で回す
        if g in lab: c = mid(g); S['joints'][bone] = (S['joints'][bone][0], c[1], c[2])
    if 'shaft' in lab: c = mid('shaft'); S['joints']['Head'] = (0, c[1], c[2])          # 羽根は軸の中心で回す
    if abs(lift) > 1e-5:                              # 底を床 z=0 にそろえる
        for v in o.data.vertices: v.co.z += lift
        V[:, 2] += lift
    J = {k: (a, b, c+lift) for k, (a, b, c) in S['joints'].items()}; known = [n for n in rig.SPINE if n in J]; M = rig.skeleton(J, S['kind']); o.vertex_groups.clear(); B = S['bind']; miss = set()
    zs = [M[n].translation.z for n in rig.SPINE]; eye = [bool(g) and g.startswith(('eye', 'nostril')) for g in lab]; W = {}
    for i, g in enumerate(lab):
        base = g[:-2] if g and g[-2:] in ('_L', '_R') else g; b = B.get(g, B.get(base, B.get('*', 'Head')))
        if g is None: miss.add(i)
        if isinstance(b, dict): w = b
        elif b == 'spine': w = rig.spine_weights(V[i, 2], zs[:-1], rig.SPINE[:-1])
        elif isinstance(b, tuple): a = V[i, 1 if b[0] == 'y' else 2]; u = rig._smooth((a-b[3])/(b[4]-b[3])); w = {b[1]: 1-u, b[2]: u}
        else: w = {('Right'+b[4:]) if b.startswith('Left') and V[i, 0] < 0 else b: 1.}
        W[i] = w
    if any(eye):                                      # 目は、すぐ下の体の面と同じ重みにする。体がゆがんでも離れたり埋まったりしない
        F = [p.vertices[:] for p in o.data.polygons if not eye[p.vertices[0]]]; T = [t for f in F for t in ([f] if len(f) == 3 else [(f[0], f[k], f[k+1]) for k in range(1, len(f)-1)])]
        bvh = BVHTree.FromPolygons([Vector(v) for v in V], T)
        for i in [i for i, e in enumerate(eye) if e]:
            p, _, t, _ = bvh.find_nearest(Vector(V[i])); a, b, c = (Vector(V[k]) for k in T[t]); n = (b-a).cross(c-a); d = n.length_squared; u = [(c-b).cross(p-b).dot(n)/d, (a-c).cross(p-c).dot(n)/d, (b-a).cross(p-a).dot(n)/d]
            W[i] = {}
            for k, x in zip(T[t], u):
                for m, y in W[k].items() if k in W else (): W[i][m] = W[i].get(m, 0)+max(0, x)*y
        json.dump({'eye': [list(map(float, V[i])) for i, e in enumerate(eye) if e], **{g: [list(map(float, V[i])) for i, x in enumerate(lab) if x == g] for g in set(lab) if g and g.startswith(('wheel', 'propeller', 'nose', 'shaft'))}}, open(os.path.join(out, name+'.lab.json'), 'w'))
    elif 'wheel_L' in lab or 'wheel_front_L' in lab: json.dump({g: [list(map(float, V[i])) for i, x in enumerate(lab) if x == g] for g in set(lab) if g.startswith(('wheel', 'propeller', 'nose', 'shaft'))}, open(os.path.join(out, name+'.lab.json'), 'w'))
    for i, w in W.items():
        for n, x in w.items():
            if x > 1e-3: (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i], x, 'REPLACE')
    if miss: print('!! グループなしの頂点', name, len(miss))
    o.name = name; rig.attach(o, name, out, J, S['kind'], S.get('hard', False), **S.get('amp', {}))
def reclip(src, out, kind, name=None, **amp):
    """もう骨の付いた GLB（りんご、くま、魚、鳥など）の動きだけを作り直す。骨の位置と割り当てはそのまま使う"""
    name = name or os.path.splitext(os.path.basename(src))[0]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
    arm = next(x for x in bpy.data.objects if x.type == 'ARMATURE'); o = next(x for x in bpy.data.objects if x.type == 'MESH' and x.parent == arm)
    J = {b.name: tuple(arm.matrix_world @ b.head_local) for b in arm.data.bones if not b.name.startswith('Right')}
    m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; [o.modifiers.remove(x) for x in list(o.modifiers)]
    for x in list(bpy.data.objects):
        if x != o: bpy.data.objects.remove(x)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    used = {g.group for v in o.data.vertices for g in v.groups if g.weight > 1e-3}
    for g in [g for g in o.vertex_groups if g.index not in used]: o.vertex_groups.remove(g)
    if kind == 'stand' and len(used) > 1:             # 腰だけに付いた小さな部品（しっぽ）は、同じ高さの胴と一緒に動かす。残すと曲げたとき穴が見える
        M = rig.skeleton(J, kind); zs = [M[n].translation.z for n in rig.SPINE]; n = len(o.data.vertices); V = np.array([v.co for v in o.data.vertices]); gi = o.vertex_groups['Hips'].index
        for vs in parts(o):
            if all(any(g.group == gi and g.weight > .99 for g in o.data.vertices[i].groups) for i in vs):
                for b, x in rig.spine_weights(V[vs, 2].mean(), zs[:-1], rig.SPINE[:-1]).items():
                    for i in vs: (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i], x, 'REPLACE')
    o.name = name; rig.attach(o, name, out, J, kind, False, **amp)
if __name__ == '__main__':                 # 骨つきの GLB は「ファイル:骨タイプ」と書く
    for f in sys.argv[2:]: (reclip(*f.split(':')[:1], sys.argv[1], f.split(':')[1]) if ':' in f else run(f, sys.argv[1]))
