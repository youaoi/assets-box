# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 着ぐるみのうさぎ: 骨タイプ stand。体レベル5。うさぎの頭を脱いで小脇に抱え、首の穴から小さな中の人（黄色い子）がのぞく。頭は片耳が折れ、片目が×
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_kigurumi')
MO, KOI, KI, AO = C(208, 142, 140), C(172, 104, 108), C(236, 184, 92), C(120, 142, 156)
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.180)**2+((p[:,2]+.03)/.185)**2 < 1)
BODY = two_tone(OV, 'natural', MO)
body = t.add(ball(.305, .270, .285, 5, n=2.1, k=6), BODY, at=(0, 0, .385), grain='x', wear=.15)
btn = [t.add(ball(.034, .022, .034, 0, k=2), AO, at=(0, y, z), paint=False, wear=.15) for y, z in ((-.262, .435), (-.283, .325))]
col = t.add(lathe([(0, .0), (.215, .0), (.240, .04), (.225, .085), (.180, .090), (.165, .055), (0, .05)], 16, 1), two_tone(lambda p: (np.hypot(p[:,0], p[:,1]) < .172), C(92, 66, 58), AO), at=(0, -.005, .600), grain='x', wear=.15)
kid = t.add(ball(.165, .155, .165, 3, n=2.1, k=5), KI, at=(0, -.010, .795), grain='x', wear=.15)
t.eye(kid, .080, .815, .030)
beak = t.add(ball(.034, .034, .024, 0, k=2), 'deeporange', at=(0, -.168, .785), wear=.15)
tuft = [t.add(tube([(0, 0, .945), (x, 0, 1.03)], [.036, .034], seg=6, n=1), KI, wear=.15) for x in (-.045, .045)]
SODE = two_tone(lambda p: p[:,2] < -.085, KOI, MO)
arm = t.add(ball(.078, .085, .165, 0, n=2.3, k=3), SODE, at=(.315, -.035, .435), rot=(-10, -30, 0), wear=.15)
hug = t.add(ball(.078, .085, .175, 0, n=2.3, k=3), SODE, at=(-.300, -.150, .490), rot=(-62, 30, 0), wear=.15)       # 頭を抱える腕
leg = t.add(ball(.120, .165, .080, 0, n=2.7, k=3, seat=.06), KOI, at=(.145, -.055, .078), mirror=True, grain='y', wear=.15)
H = place((-.365, -.235, .305), (6, -16, -12))       # 抱えた頭
X = lambda p: (p[:,1] < 0) & (np.abs(np.abs(p[:,0]-.100)-np.abs(p[:,2]-.020)) < .014) & (np.hypot(p[:,0]-.100, p[:,2]-.020) < .050)
MASK = lambda p: np.where(X(p)[:, None], color('ink'), np.where(((p[:,1] < 0) & (np.hypot(p[:,0]/.095, (p[:,2]+.075)/.062) < 1))[:, None], color('natural'), color(MO)))
mask = t.add(ball(.225, .195, .190, 3, n=2.2, k=6), MASK, matrix=H, grain='x', wear=.15)
P, NN = t.surf(mask, H @ Vector((-.100, 0, .020)), H.to_3x3() @ Vector((0, -1, 0)))
me = t.add(__import__('potteri')._dome(.033, .0066), 'ink', matrix=Matrix.Translation(P+NN*.002) @ NN.to_track_quat('Z', 'Y').to_matrix().to_4x4(), paint=True); t.eye_on[me] = mask
mn = t.add(ball(.026, .018, .019, 0, k=2), 'ink', matrix=H @ place((0, -.192, -.045)), paint=True)
E1 = [(-.040, -.10), (.040, -.10), (.066, .02), (.058, .16), (0, .225), (-.058, .16), (-.066, .02)]
inn = two_tone(lambda p: (p[:,1] < -.02) & ((p[:,0]/.036)**2+((p[:,2]-.06)/.125)**2 < 1), 'natural', MO)
earR = t.add(plate(E1, .09, .026, n=1, seg=1), inn, matrix=H @ place((-.085, 0, .255), (0, -10, 0)), wear=.15)
E2 = [(-.044, -.09), (.044, -.09), (.066, .0), (.060, .055), (-.060, .055), (-.066, .0)]
earL = t.add(plate(E2, .09, .026, n=1, seg=1), MO, matrix=H @ place((.090, 0, .245), (0, 12, 0)), wear=.15)
fold = t.add(plate([(-.060, .06), (.060, .06), (.062, -.06), (0, -.13), (-.062, -.06)], .085, .026, n=1, seg=1), inn, matrix=H @ place((.150, -.055, .265), (-14, -38, 0)), wear=.15)       # 折れて垂れた耳
JOINTS = {'Hips': (0,0,.20), 'Spine': (0,0,.27), 'Chest': (0,0,.39), 'UpperChest': (0,0,.50), 'Neck': (0,0,.62), 'Head': (0,0,.66),
  'LeftShoulder': (.13,-.02,.55), 'LeftUpperArm': (.245,-.02,.555), 'LeftLowerArm': (.315,-.035,.435), 'LeftHand': (.37,-.05,.33),
  'LeftUpperLeg': (.145,0,.19), 'LeftLowerLeg': (.145,0,.11), 'LeftFoot': (.145,0,.05)}
t.paint(main=[MO, KOI], sub=KI)
t.sakka(body, *sakka.join(BODY, lambda p: p[:,0]-.085+.008*np.sin(p[:,2]*18), lambda p: p[:,2], (-.05,), lambda p: OV(p), w=.044, key=KOI))

for i in (arm, hug): t.sakka(i, *sakka.leave(MO, sakka.end(2, -.085, seed=6)))
t.sakka(leg, *sakka.leave(KOI, sakka.end(2, -.030, seed=4))); t.sakka(mask, MASK, sakka.brush()); t.sakka(kid, mark=sakka.brush()); t.sakka(earL, 'natural')
hold = {i: 'Chest' for i in (hug, mask, me, mn, earR, earL, fold, col, *btn)}
def karuku(keep, goal):
    """keep（車輪、輪など、円を崩したくない部品）を残し、ほかの部品だけを先に軽くする。床に着く底は平らに戻す"""
    n = lambda o: sum(len(f.vertices)-2 for f in o.data.polygons); K = set(keep) | {k+1 for k in keep if k in t.pair}
    rest = [q[0] for i, q in enumerate(t.parts) if i not in K and not q[4] and n(q[0]) > 60]; tot = sum(n(q[0]) for q in t.parts); s = sum(map(n, rest)); r = (goal-tot+s)/s
    for o in rest if r < 1 else ():
        low = min(v.co.z for v in o.data.vertices); bpy.context.view_layer.objects.active = o
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = r; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
        if low < .004:
            for v in o.data.vertices:
                if v.co.z < low+.032: v.co.z = low
    for i, h in t.eye_on.items():      # 軽くすると面が動くので、目を新しい面の上へ置き直す
        me = t.parts[i][0].data; V = [v.co.copy() for v in me.vertices]; n = (V[-1]-sum(V[:16], Vector())/16).normalized()
        b = bmesh.new(); b.from_mesh(t.parts[h][0].data); tr = BVHTree.FromBMesh(b); b.free()
        hit = [(v, tr.ray_cast(v+n*.1, -n)[0]) for v in V[:32]]; up = max((p-v).dot(n) for v, p in hit[:16] if p)+.0015
        for v in me.vertices: v.co += n*up
karuku([col], 1450)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, amp=dict(head=.8), bind={body: 'spine', leg: 'LeftLowerLeg', arm: 'LeftUpperArm', **hold})
