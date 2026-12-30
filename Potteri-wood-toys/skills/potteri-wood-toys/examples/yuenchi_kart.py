# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ゴーカート（バンパーカー）: 骨タイプ car のかたい動き。車体レベル2。ライトが目。片方のライトが飛び出し、集電の棒がぐにゃりと曲がる
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_kart')
AOI, KI, KOGE = C(112, 134, 158), C(230, 174, 82), C(96, 72, 60)
def ov(a, b, n=20, e=2.6): return [(math.copysign(abs(math.cos(q))**(2/e), math.cos(q))*a, math.copysign(abs(math.sin(q))**(2/e), math.sin(q))*b) for q in np.linspace(0, 2*math.pi, n, endpoint=False)]
bump = t.add(plate(ov(.385, .515), .175, .055, n=1, seg=2), KOGE, at=(0, 0, .185), rot=(90, 0, 0), grain='x', wear=.3)
BODY = two_tone(lambda p: (np.abs(p[:,0]) < .075) & (p[:,1] < .05), KI, AOI)       # まん中の帯
nosec = t.add(ball(.325, .285, .215, 2, n=2.5, k=5), BODY, at=(0, -.215, .345), grain='y', wear=.2)
back = t.add(ball(.325, .175, .285, 2, n=2.8, k=5), AOI, at=(0, .315, .430), grain='x', wear=.2)
floor = t.add(rbox(.58, .55, .20, .04, 1), AOI, at=(0, .10, .315), grain='x', wear=.2)
seat = t.add(ball(.205, .115, .175, 0, n=2.6, k=3), KI, at=(0, .195, .515), grain='x', wear=.15)
sw = t.add(lathe([(0, -.022), (.120, -.022), (.140, 0), (.120, .022), (0, .022)], 12, 1), KOGE, at=(0, -.065, .600), rot=(38, 0, 0), grain='x', wear=.15)
LAMP = lambda: lathe([(0, -.05), (.098, -.05), (.108, .0), (.098, .030), (0, .042)], 14, 1)
lampR = t.add(LAMP(), 'natural', at=(-.165, -.465, .400), rot=(82, 0, 0), grain='x', wear=.15)
lampL = t.add(LAMP(), 'natural', at=(.215, -.610, .330), rot=(62, 0, 24), grain='x', wear=.15)
coil = t.add(tube([(.165, -.42, .40), (.18, -.50, .43), (.205, -.585, .36)], [.046, .046, .046], seg=6, n=1), KOGE, wear=.15)
for l, x, z in ((lampR, -.165, .400), (lampL, .222, .322)): t.eye(l, x, z, .042, mirror=False)
pole = t.add(tube([(0, .40, .60), (0, .42, .92), (.02, .42, 1.06), (.16, .40, 1.10), (.23, .38, .98)], [.048, .046, .046, .046, .046], seg=7, n=1), 'natural', wear=.15)
ballp = t.add(ball(.078, .078, .078, 0, k=3), C(200, 96, 74), at=(.250, .375, .925), wear=.15)
WH = [(0, -.05), (.095, -.05), (.115, -.03), (.115, .03), (.095, .05), (0, .05)]; W = {}
for y, b in ((-.27, 'LeftHand'), (.29, 'LeftFoot')): W[t.add(lathe(WH, 16, 1), KOGE, at=(.255, y, .115), rot=(0, 90, 0), mirror=True, grain='x', wear=.15)] = b
JOINTS = {'Hips': (0,.29,.12), 'Spine': (0,.29,.16), 'Chest': (0,.10,.25), 'UpperChest': (0,-.08,.30), 'Neck': (0,-.05,.38), 'Head': (0,.10,.45),
  'LeftShoulder': (.10,-.27,.22), 'LeftUpperArm': (.15,-.27,.19), 'LeftLowerArm': (.20,-.27,.15), 'LeftHand': (.255,-.27,.115),
  'LeftUpperLeg': (.10,.29,.19), 'LeftLowerLeg': (.18,.29,.15), 'LeftFoot': (.255,.29,.115)}
t.paint(main=AOI, sub=KI)
t.sakka(back, *sakka.join(AOI, lambda p: p[:,1]+.02+.006*np.sin(p[:,2]*16), lambda p: p[:,2], (.03,), lambda p: p[:,0] > .12, w=.048))
t.sakka(nosec, *sakka.join(BODY, lambda p: p[:,1]-.02+.006*np.sin(p[:,0]*16), lambda p: p[:,0], (.185,), lambda p: (p[:,0] > .09) & (p[:,2] > 0), w=.048))
t.sakka(floor, mark=sakka.brush()); t.sakka(seat, *sakka.leave(KI, sakka.end(2, .105, -1))); t.sakka(ballp, 'natural')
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
karuku([sw, lampR, lampL, *W], 1605)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='car', hard=True, amp=dict(body=.75), joints=JOINTS, bind={**W, **{i: 'Spine' for i in (bump, nosec, back, floor, seat, sw, lampR, lampL, coil, pole, ballp)}})
