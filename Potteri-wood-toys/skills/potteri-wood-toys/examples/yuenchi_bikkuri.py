# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# びっくり箱: 骨タイプ round（箱は床に残り、ばねの上の頭がゆれる）。箱レベル2、顔レベル3。のびきって曲がったばね、片方が折れた道化帽、外れかけたふた
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_bikkuri')
MU, KI, AKA = 'purple', C(226, 172, 84), C(196, 92, 72)
def BOX(p):       # 四つの面に大きなひし形
    u = np.where(np.abs(p[:,1]) > np.abs(p[:,0]), p[:,0], p[:,1]); d = np.abs(u)/.165+np.abs(p[:,2])/.150
    return np.where((d < 1)[:, None], color(KI), color(MU))
box = t.add(pottari(rbox(.62, .58, .44, .05, 2), 2), BOX, at=(0, .02, .22), grain='x', wear=.3)
rim = t.add(rbox(.68, .64, .085, .028, 1), 'natural', at=(0, .02, .425), grain='x', wear=.2)
lid = t.add(rbox(.62, .58, .085, .028, 1), MU, at=(.06, .405, .66), rot=(74, 14, 0), grain='x', wear=.3)
crank = t.add(tube([(.26, .02, .22), (.40, .02, .22), (.42, .02, .34)], [.046, .046, .046], seg=6, n=1), 'natural', wear=.15)
grip = t.add(ball(.068, .068, .068, 0, k=3), AKA, at=(.435, .02, .37), wear=.15)
N = 26; A = np.linspace(0, 2*math.pi*2.6, N); f = np.linspace(0, 1, N)
spring = t.add(tube([(.115*math.cos(a)-.07*math.sin(q*math.pi), .02+.115*math.sin(a)-.06*q, .42+.36*q) for a, q in zip(A, f)], [.038]*N, seg=5, n=1), KI, wear=.1)
CH = lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.175)/.045, (p[:,2]+.055)/.038) < 1)       # ほっぺ
face = two_tone(CH, AKA, 'natural')
head = t.add(ball(.275, .255, .225, 3, n=2.15, k=6), face, at=(0, -.06, .925), grain='x', wear=.15)
nose = t.add(ball(.058, .050, .052, 0, k=3), AKA, at=(0, -.325, .905), wear=.15)
t.eye(head, .120, .930, .033)
HAT = two_tone(lambda p: p[:,0] > 0, MU, KI)
cap = t.add(ball(.262, .245, .150, 0, n=2.2, k=5, seat=.38), HAT, at=(0, -.035, 1.055), grain='x', wear=.15)
hornL = t.add(tube([(.09, -.03, 1.12), (.235, -.03, 1.235), (.355, -.03, 1.165), (.385, -.03, 1.04)], [.105, .085, .062, .046], seg=7, n=1), MU, wear=.15)
bell = t.add(ball(.062, .062, .062, 0, k=3), 'natural', at=(.388, -.03, .985), wear=.15)
hornR = t.add(tube([(-.09, -.03, 1.12), (-.185, -.03, 1.205)], [.105, .085], seg=7, n=1), KI, wear=.15)
cut = t.add(lathe([(0, -.02), (.080, -.02), (.080, .02), (.066, .034), (0, .034)], 9, 1), 'natural', at=(-.222, -.03, 1.238), rot=(0, -48, 0), wear=.15)       # 折れ口
JOINTS = {'Hips': (0,.02,.10), 'Spine': (0,.02,.46), 'Chest': (0,.01,.55), 'UpperChest': (0,-.01,.63), 'Neck': (0,-.03,.70), 'Head': (0,-.04,.76)}
t.paint(main=MU, sub=KI)
t.sakka(box, *sakka.join(BOX, lambda p: p[:,1]+.17+.006*np.sin(p[:,2]*16), lambda p: p[:,2], (-.01,), lambda p: p[:,0] > .2, w=.050, line=sakka.end(2, -.175)))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (-.03,), lambda p: p[:,1] > .05, w=.062, key=MU))
t.sakka(lid, mark=sakka.brush(ax=1)); t.sakka(cap, mark=sakka.brush()); t.sakka(hornL, *sakka.leave(MU, sakka.end(2, 1.075))); t.sakka(grip, 'natural')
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
karuku([spring, grip, bell], 1590)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', joints=JOINTS, amp=dict(head=.8), bind={**{i: 'Hips' for i in (box, rim, lid, crank, grip)}, spring: 'spine'})
if __name__ == '__main__' and not FAST:       # ばねの絵の重なりを直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yuenchi_kodai_teire.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_bikkuri'], check=True)
