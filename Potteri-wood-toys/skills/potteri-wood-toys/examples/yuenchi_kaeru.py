# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# カエルのゴミ箱: 骨タイプ round。箱レベル2、ふたレベル3。大きく開いた口がごみの投入口で、ふた（頭の骨）がぱくぱく動く。片方の目玉が取れて、木口だけ残る
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_kaeru')
MI, KO, AKA = C(140, 146, 88), C(104, 112, 66), C(200, 98, 80)
def POT(p):
    r = np.hypot(p[:,0], p[:,1]); inn = (r < .315) & (p[:,2] > .30); b = np.abs(p[:,2]-.105) < .032
    c = np.where(((p[:,1] < 0) & ((p[:,0]/.215)**2+((p[:,2]-.27)/.115)**2 < 1))[:, None], color('natural'), color(MI)); c = np.where(b[:, None], color(KO), c); return np.where(inn[:, None], color(AKA)*.72, c)
pot = t.add(lathe([(0, 0), (.30, 0), (.345, .035), (.385, .16), (.380, .32), (.365, .435), (.350, .455), (.315, .455), (.300, .43), (.290, .34), (0, .33)], 20, 1), POT, at=(0, 0, .04), grain='x', wear=.2)
L = place((0, .26, .515), (-27, 0, 0))       # ふた。後ろのちょうつがいで開く
LID = two_tone(lambda p: p[:,2] < -.105, AKA, MI)
lid = t.add(ball(.405, .370, .200, 3, n=2.15, k=7, seat=.20), LID, matrix=L @ place((0, -.27, .155)), grain='x', wear=.15)
SK = lambda x: L @ place((x, -.37, .345))
kn = t.add(ball(.118, .112, .115, 0, k=4), MI, matrix=SK(.205), wear=.15)
P, NN = t.surf(kn, SK(.205) @ Vector((0, 0, .01)), (.22, -1, .16))
e1 = t.add(__import__('potteri')._dome(.046, .010), 'ink', matrix=Matrix.Translation(P+NN*.002) @ NN.to_track_quat('Z', 'Y').to_matrix().to_4x4(), paint=True); t.eye_on[e1] = kn
stump = t.add(lathe([(0, -.08), (.112, -.08), (.108, .0), (.090, .018), (0, .018)], 14, 1), MI, matrix=SK(-.205), wear=.15)
cut = t.add(lathe([(0, -.02), (.086, -.02), (.080, .012), (0, .012)], 14, 1), 'natural', matrix=SK(-.205) @ place((0, 0, .022)), wear=.15)
tongue = t.add(plate([(-.115, .17), (.115, .17), (.125, -.06), (.085, -.155), (0, -.175), (-.085, -.155), (-.125, -.06)], .062, .02, n=1, seg=1), AKA, at=(.02, -.340, .532), rot=(-62, 0, 6), wear=.15)
trash = t.add(ball(.105, .095, .090, 0, n=1.7, k=3), 'natural', at=(-.165, -.165, .520), rot=(20, 30, 10), wear=.4)
foot = t.add(ball(.150, .150, .065, 0, n=2.4, k=3, seat=.10), KO, at=(.215, -.255, .058), rot=(0, 0, 24), mirror=True, grain='y', wear=.15)
arm = t.add(ball(.066, .070, .125, 0, n=2.3, k=3), KO, at=(.385, -.10, .285), rot=(-18, -16, 0), mirror=True, wear=.15)
JOINTS = {'Hips': (0,0,.05), 'Spine': (0,0,.12), 'Chest': (0,0,.25), 'UpperChest': (0,.05,.38), 'Neck': (0,.20,.47), 'Head': (0,.27,.51),
  'LeftShoulder': (.25,-.05,.40), 'LeftUpperArm': (.355,-.07,.385), 'LeftLowerArm': (.385,-.10,.285), 'LeftHand': (.41,-.13,.19)}
t.paint(main=[MI, KO], sub=[AKA, AKA*.72])
t.sakka(pot, *sakka.join(POT, lambda p: p[:,0]-.10+.007*np.sin(p[:,2]*20), lambda p: p[:,2], (.255,), lambda p: (p[:,1] < -.2) & (p[:,2] > .14) & (p[:,2] < .44), w=.048, key=AKA, line=sakka.end(2, .035)))
t.sakka(lid, *sakka.join(LID, lambda p: p[:,0]+.010*np.sin(p[:,1]*12), lambda p: p[:,1], (.06, .24), lambda p: (p[:,2] > 0) & (p[:,1] > -.05), w=.060))
t.sakka(foot, *sakka.leave(KO, sakka.end(1, -.095))); t.sakka(arm, *sakka.leave(KO, sakka.end(2, -.065))); t.sakka(kn, mark=sakka.brush()); t.sakka(arm+1, 'natural')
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
karuku([pot, cut], 1445)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', joints=JOINTS, amp=dict(head=.7, body=.6, arm=.8),
        bind={pot: 'Spine', tongue: 'Spine', trash: 'Spine', foot: 'Hips', foot+1: 'Hips', arm: 'LeftUpperArm'})
if __name__ == '__main__' and not FAST:       # 口の中に出た継ぎ目の線を消し、口の中をサブの色に入れ、ふたのうしろを胴のふちに付けて、そこを軸に開け閉めする（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yuenchi_kodai_teire.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_kaeru'], check=True)
