# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# メリーゴーラウンドの馬: 骨タイプ quad（4足）。顔レベル3、体レベル5。片目が取れて木のふたに×印、傾いたねじり棒、1本だけ付け替えた白木の足
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_mokuba')
AO, KOI, AKA, KIN = C(150, 176, 164), C(112, 140, 130), C(190, 92, 74), C(226, 172, 84)
body = t.add(ball(.250, .325, .215, 5, k=5), AO, at=(0, .14, .390), grain='y', wear=.15)
FACE = two_tone(lambda p: (p[:,1] < 0) & (np.abs(p[:,0]) < .055-.10*(p[:,2]-.02)) & (p[:,2] > -.06), 'natural', AO)       # 鼻すじの白木
head = t.add(ball(.255, .275, .240, 3, n=2.2, k=6), FACE, at=(0, -.16, .735), grain='x', wear=.15)
NOSE = two_tone(lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.070)/.018, (p[:,2]-.035)/.016) < 1), 'ink', 'natural')
muz = t.add(ball(.165, .165, .125, 2, n=2.3, k=4), NOSE, at=(0, -.425, .625), grain='x', wear=.15)
eye = t.eye(head, -.165, .745, .033, mirror=False)
PX, PN = t.surf(head, (.165, 0, .745), (0, -1, 0))
X = two_tone(lambda p: (np.abs(np.abs(p[:,0])-np.abs(p[:,1])) < .012) & (np.hypot(p[:,0], p[:,1]) < .046), 'ink', 'natural')
plug = t.add(lathe([(0, -.03), (.062, -.03), (.062, .014), (.050, .022), (0, .022)], 14, 1), X, matrix=Matrix.Translation(PX) @ PN.to_track_quat('Z', 'Y').to_matrix().to_4x4(), grain='x', wear=.15)
ring = [(0, -.09), (.052, -.035), (.056, .035), (.028, .105), (-.028, .105), (-.056, .035), (-.052, -.035)]
ears = t.add(plate(ring, .085, .024, n=1, seg=1), AO, at=(.150, -.10, .985), rot=(0, 18, 0), mirror=True, wear=.15)
crest = [(.27, .90), (.21, 1.00), (.12, 1.045), (.04, 1.02), (-.04, 1.02), (-.13, .97), (-.17, .87), (-.205, .77), (-.185, .66), (-.165, .56), (0, .66), (.12, .84)]
mane = t.add(plate(crest, .13, .038, n=1, seg=1), AKA, rot=(0, 0, -90), grain='z', wear=.15)
saddle = t.add(ball(.185, .165, .085, 0, n=2.4, k=4), AKA, at=(0, .20, .585), grain='x', wear=.15)
STR = two_tone(lambda p: ((p[:,2]/.17-np.arctan2(p[:,1]-.21, p[:,0])/(2*math.pi)) % 1) < .45, 'natural', KIN)
pole = t.add(tube([(0, .21, .13), (0, .21, .55), (0, .21, .98), (.045, .22, 1.13)], [.046, .046, .046, .046], seg=8, n=1), STR, wear=.15)
kin = t.add(ball(.080, .080, .074, 0, k=3), KIN, at=(.060, .225, 1.185), wear=.15)
LEG = two_tone(lambda p: p[:,2] < -.070, KOI, AO)
fore = t.add(ball(.088, .094, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.135, -.04, .140), mirror=True, wear=.15)
hind = t.add(ball(.092, .100, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.140, .31, .140), mirror=True, wear=.15)
t.parts[fore] = t.parts[fore][:1]+(lambda p: np.broadcast_to(color('natural'), p.shape).copy(),)+t.parts[fore][2:]       # 本人の左の前足だけ、色の違う付け替え
tail = t.add(tube([(0, .42, .47), (0, .54, .49), (0, .62, .38), (0, .64, .24)], [.050, .078, .088, .048], seg=8, n=2), AKA, wear=.15)
t.paint(main=[AO, KOI], sub=AKA)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(AO, lambda p: p[:,1]+.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.035, .075), lambda p: p[:,0] > .03, w=.052))
t.sakka(head, *sakka.join(FACE, lambda p: p[:,0]-.160+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.07, -.05), lambda p: p[:,1] > .02, w=.052))
t.sakka(fore+1, *sakka.leave(LEG, sakka.end(2, -.105)), only=True); t.sakka(hind, *sakka.leave(LEG, sakka.end(2, -.105)))
t.sakka(mane, mark=sakka.brush()); t.sakka(saddle, mark=sakka.brush()); t.sakka(tail, *sakka.leave(AKA, sakka.end(2, .29))); t.sakka(ears+1, 'natural')
JOINTS = {'Hips': (0,.31,.34), 'Spine': (0,.28,.34), 'Chest': (0,.10,.41), 'UpperChest': (0,-.03,.47), 'Neck': (0,-.03,.52), 'Head': (0,-.06,.56),
  'LeftShoulder': (.10,-.04,.33), 'LeftUpperArm': (.135,-.04,.25), 'LeftLowerArm': (.135,-.04,.14), 'LeftHand': (.135,-.04,.05),
  'LeftUpperLeg': (.14,.31,.25), 'LeftLowerLeg': (.14,.31,.14), 'LeftFoot': (.14,.31,.05), 'Tail': (0,.42,.46)}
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
karuku([plug, pole, kin, tail, fore, hind], 1470)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, amp=dict(head=.8, body=.8), bind={body: 'Spine', saddle: 'Spine', pole: 'Spine', kin: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_mokuba'], check=True)
