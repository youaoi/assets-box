# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# パンダカー（またがって乗る電動パンダ）: 骨タイプ car。顔レベル3、体レベル5。足の下に小さな車輪、首にハンドル、背中に鞍、わき腹に硬貨を入れる箱。片目のまわりの塗りがはげている
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_panda')
SHI, KURO, AKA = C(238, 228, 210), C(104, 98, 104), C(196, 92, 74)
body = t.add(ball(.300, .365, .255, 5, n=2.1, k=5), two_tone(lambda p: p[:,1] < -.13, KURO, SHI), at=(0, .16, .455), grain='y', wear=.15)
def FACE(p):
    x, y, z = p.T; e = lambda s: (y < 0) & ((((x-s*.150)*.88+s*(z+.035)*.47)/.066)**2+(((z+.035)*.88-s*(x-s*.150)*.47)/.088)**2 < 1)
    bare = e(1); return np.where(e(-1)[:, None], color(KURO), np.where(bare[:, None], color('natural'), color(SHI)))
head = t.add(ball(.350, .315, .275, 3, n=2.2, k=7), FACE, at=(0, -.195, .790), grain='x', wear=.15)
muz = t.add(ball(.105, .060, .068, 0, n=2.2, k=3), 'natural', at=(0, -.490, .690), grain='x', wear=.15)
t.add(ball(.036, .022, .024, 0, n=2.2, k=2), 'ink', at=(0, -.545, .715), paint=True)
t.eye(head, .145, .765, .031)
ring = [(.098*math.cos(a), .095*math.sin(a)) for a in np.linspace(0, 2*math.pi, 11, endpoint=False)]
ear = t.add(plate(ring, .11, .032, n=1, seg=1), KURO, at=(.245, -.17, 1.035), rot=(0, 36, 0), mirror=True, wear=.15)
bar = t.add(tube([(-.37, .045, 1.15), (-.20, .085, 1.13), (0, .10, 1.10), (.20, .085, 1.11), (.34, .055, 1.02)], [.044]*5, seg=6, n=1), 'natural', grain='x', wear=.15)
grip = t.add(ball(.080, .060, .060, 0, k=2), AKA, at=(.390, .045, .995), rot=(0, 20, 0), wear=.15); grip2 = t.add(ball(.080, .060, .060, 0, k=2), AKA, at=(-.415, .040, 1.155), rot=(0, 10, 0), wear=.15)
stem = t.add(tube([(0, .20, .66), (0, .10, 1.10)], [.050, .046], seg=6, n=1), 'natural', wear=.15)
saddle = t.add(ball(.235, .175, .085, 0, n=2.5, k=4), AKA, at=(0, .335, .690), rot=(-6, 0, 0), grain='x', wear=.15)
coin = t.add(rbox(.115, .20, .20, .028, 1), two_tone(lambda p: (np.abs(p[:,1]) < .013) & (np.abs(p[:,2]-.02) < .055) & (p[:,0] > .03), 'ink', AKA), at=(.305, .235, .490), rot=(0, 0, 8), wear=.2)
fore = t.add(ball(.112, .118, .130, 0, n=2.6, k=3), KURO, at=(.185, -.045, .270), mirror=True, wear=.15)
hind = t.add(ball(.115, .122, .130, 0, n=2.6, k=3), KURO, at=(.185, .385, .270), mirror=True, wear=.15)
tail = t.add(ball(.065, .060, .062, 0, k=2), SHI, at=(0, .520, .480), wear=.15)
HUB = two_tone(lambda p: np.hypot(p[:,0], p[:,1]) < .050, 'natural', AKA); WHL = lathe([(0, -.06), (.095, -.06), (.115, -.035), (.115, .035), (.095, .06), (0, .06)], 16, 1); W = {}
for y, b in ((-.045, 'LeftHand'), (.385, 'LeftFoot')): W[t.add(WHL, HUB, at=(.225, y, .115), rot=(0, 90, 0), mirror=True, grain='x', wear=.15)] = b
JOINTS = {'Hips': (0,.385,.12), 'Spine': (0,.385,.18), 'Chest': (0,.20,.36), 'UpperChest': (0,.0,.48), 'Neck': (0,-.05,.54), 'Head': (0,-.10,.58),
  'LeftShoulder': (.08,-.045,.20), 'LeftUpperArm': (.11,-.045,.17), 'LeftLowerArm': (.15,-.045,.13), 'LeftHand': (.225,-.045,.115),
  'LeftUpperLeg': (.08,.385,.18), 'LeftLowerLeg': (.13,.385,.14), 'LeftFoot': (.225,.385,.115)}
t.paint(main=KURO, sub=AKA, wood=['natural', SHI])
sakka.brush.__defaults__ = (None, 5, 2, .055)       # 白い所は刷毛目を薄く
t.sakka(body, *sakka.join(two_tone(lambda p: p[:,1] < -.13, KURO, SHI), lambda p: p[:,1]+.05+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.09, .06), lambda p: p[:,0] > .03, w=.050, key=KURO))
t.sakka(head, *sakka.join(FACE, lambda p: p[:,0]-.15+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.08, -.10), lambda p: p[:,1] > 0, w=.062, key=KURO))
sakka.brush.__defaults__ = (None, 5, 2, .085)
t.sakka(fore, *sakka.leave(KURO, sakka.end(2, -.075))); t.sakka(hind, *sakka.leave(KURO, sakka.end(2, -.075))); t.sakka(saddle, mark=sakka.brush()); t.sakka(ear+1, 'natural')
full = {}
for i in (fore, hind): full[i] = full[i+1] = 'Spine'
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
karuku([*W], 1455)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='car', hard=True, joints=JOINTS, bind={**W, **full, **{i: 'Spine' for i in (body, saddle, coin, tail, bar, stem, grip, grip2)}})
if __name__ == '__main__' and not FAST:       # 横棒の裏に突き抜けたハンドルの棒を直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yuenchi_kodai_teire.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_panda'], check=True)
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_panda'], check=True)
