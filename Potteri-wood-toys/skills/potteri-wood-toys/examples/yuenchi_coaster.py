# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ドラゴンコースター: 骨タイプ car。先頭車両の竜。顔レベル3、車体レベル2。片方の角が折れて木口が見え、後ろの車輪が1つだけ別の大きさ、背びれが1枚抜けている
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_coaster')
SA, KI, KOGE = C(176, 88, 78), C(232, 178, 90), C(96, 72, 60)
HULL = two_tone(lambda p: p[:,2] < -.055, KI, SA)
hull = t.add(pottari(rbox(.54, .86, .32, .085, 3), 2), HULL, at=(0, .14, .315), grain='y', wear=.2)
well = t.add(rbox(.40, .30, .06, .024, 1), KOGE, at=(0, .20, .462), grain='x', wear=.1)       # 座席のくぼみ（濃い色）
seat = t.add(ball(.215, .085, .185, 0, n=2.7, k=3), KI, at=(0, .375, .56), grain='x', wear=.15)
bar = t.add(tube([(-.20, .09, .46), (-.17, .10, .62), (.17, .10, .57), (.20, .09, .46)], [.040, .040, .040, .040], seg=6, n=1), 'natural', grain='x', wear=.15)
neck = t.add(ball(.215, .185, .235, 3, n=2.2, k=4), two_tone(lambda p: (p[:,1] < -.04) & (np.abs(p[:,0]) < .12), KI, SA), at=(0, -.205, .525), grain='x', wear=.15)
head = t.add(ball(.285, .265, .225, 3, n=2.2, k=6), SA, at=(0, -.250, .815), grain='x', wear=.15)
def MUZ(p):       # 鼻の穴と、ぎざぎざの歯の列
    x, y, z = p.T; n = (y < 0) & (np.hypot((np.abs(x)-.085)/.024, (z-.055)/.018) < 1); b = -.035; saw = np.abs((x-y*.7*np.sign(x))/.070 % 1-.5)*2*.040
    tooth = (z < b) & (z > b-.012-saw) & (y < .06); c = np.where((z < b)[:, None], color(KI), color(SA)); c = np.where(tooth[:, None], color('natural'), c); return np.where(n[:, None], KOGE, c)
muz = t.add(ball(.205, .175, .125, 0, n=2.5, k=5), MUZ, at=(0, -.500, .745), grain='x', wear=.15)
t.eye(head, .185, .865, .034)
hornL = t.add(tube([(.135, -.19, .98), (.185, -.13, 1.10), (.225, -.02, 1.175)], [.066, .056, .046], seg=7, n=1), 'natural', wear=.15)
hornR = t.add(tube([(-.135, -.19, .97), (-.155, -.165, 1.035)], [.066, .062], seg=7, n=1), KOGE, wear=.15)
cut = t.add(lathe([(0, -.03), (.058, -.03), (.058, .012), (.044, .022), (0, .022)], 8, 1), 'natural', at=(-.165, -.150, 1.080), rot=(-20, -16, 0), wear=.15)
SP = lambda s: plate([(-.085*s, -.05*s), (.085*s, -.05*s), (.055*s, .065*s), (.0, .125*s), (-.045*s, .065*s)], .08, .022, n=1, seg=1)
fin = [t.add(SP(s), KI, at=(0, y, z), rot=(r, 0, 90), wear=.15) for y, z, s, r in ((-.115, 1.045, 1.05, 0), (.030, .925, .95, 0))]
tail = t.add(tube([(0, .52, .36), (0, .66, .40), (0, .74, .54)], [.105, .080, .050], seg=8, n=1), SA, wear=.15)
tip = t.add(plate([(-.11, -.02), (0, -.07), (.11, -.02), (.075, .05), (0, .13), (-.075, .05)], .075, .022, n=1, seg=1), KI, at=(0, .755, .625), rot=(0, 0, 0), wear=.15)
WHL = lambda r: lathe([(0, -.05), (r*.82, -.05), (r, -.028), (r, .028), (r*.82, .05), (0, .05)], 18, 1); W = {}
for y, b in ((-.12, 'LeftHand'), (.40, 'LeftFoot')):
    q = t.add(WHL(.145), KOGE, at=(.285, y, .145), rot=(0, 90, 0), mirror=True, grain='x', wear=.15); W[q] = b
t.parts[q] = t.parts[q][:1]+(lambda p: np.broadcast_to(color('natural'), p.shape).copy(),)+t.parts[q][2:]       # 本人の左の後輪だけ、白木の代わりの車輪
JOINTS = {'Hips': (0,.40,.16), 'Spine': (0,.40,.20), 'Chest': (0,.18,.30), 'UpperChest': (0,-.10,.40), 'Neck': (0,-.17,.52), 'Head': (0,-.20,.62),
  'LeftShoulder': (.10,-.12,.27), 'LeftUpperArm': (.16,-.12,.24), 'LeftLowerArm': (.22,-.12,.19), 'LeftHand': (.285,-.12,.145),
  'LeftUpperLeg': (.10,.40,.24), 'LeftLowerLeg': (.20,.40,.19), 'LeftFoot': (.285,.40,.145)}
t.paint(main=SA, sub=KI)
t.sakka(hull, *sakka.join(HULL, lambda p: p[:,1]-.01+.006*np.sin(p[:,2]*16), lambda p: p[:,2], (.045,), lambda p: (p[:,0] > .15) & (p[:,2] > -.05), w=.048))
t.sakka(head, *sakka.join(SA, lambda p: p[:,0]-.150+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.07), lambda p: p[:,1] > .03, w=.055))
t.sakka(neck, mark=sakka.brush()); t.sakka(muz, mark=sakka.brush()); t.sakka(seat, *sakka.leave(KI, sakka.end(2, .115, -1))); t.sakka(tail, mark=sakka.brush()); t.sakka(tip, 'natural')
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
karuku([seat, *W], 1518)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='car', hard=True, joints=JOINTS, bind={**W, **{i: 'Spine' for i in (hull, well, seat, bar, neck, tail, tip)}})
if __name__ == '__main__' and not FAST:       # 浮いた背びれを、頭に沿わせる（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yuenchi_kodai_teire.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_coaster'], check=True)
