# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ヒヨコ。顔レベル3、体レベル4。骨タイプ stand（翼＝腕）。大きい頭の丸いひな。白木の卵のからをはいて、足だけ出す
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import potteri, sakka
PALETTE['lemon'] = C(241,196,92)
def shell(rx, ry, rz, top, th=.028, seg=18, zig=.032):
    """ぎざぎざの縁の、卵のから。底は丸く、縁は1つおきに上下する"""
    bm = bmesh.new(); R = []; A = np.linspace(0, 2*math.pi, seg, endpoint=False)
    def ring(s, k): return [bm.verts.new((rx*k*math.cos(s)*math.cos(a), ry*k*math.cos(s)*math.sin(a), rz*k*math.sin(s))) for a in A]
    def rim(k, dz=0): return [bm.verts.new((rx*k*math.cos(a), ry*k*math.sin(a), top+dz+(zig if i % 2 else -zig))) for i, a in enumerate(A)]
    for s in (-1.35, -.95, -.55, -.2): R.append(ring(s, 1))
    k = 1-th/rx; R += [rim(1.0), rim(1-th*.5/rx, .010), rim(k)]
    R.append(ring(-.35, k))
    for a, b in zip(R, R[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i+1) % seg], b[(i+1) % seg], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return bm
t = Toy('chick')
foot = t.add(ball(.092, .125, .05, 0, n=2.5, k=3, seat=.08), 'deeporange', at=(.12, -.085, .046), mirror=True, grain='y', wear=.15)
egg = t.add(shell(.318, .295, .245, .045), 'natural', at=(0, 0, .30), grain='x', wear=.15)
body = t.add(ball(.288, .265, .245, 4, k=5), 'lemon', at=(0, 0, .345), grain='x', wear=.15)
head = t.add(ball(.342, .315, .272, 3, n=2.1, k=8), 'lemon', at=(0, -.02, .70), grain='x', wear=.15)
beak = t.add(ball(.052, .058, .036, 0, n=2.1, k=3), 'deeporange', at=(0, -.335, .635), grain='y', wear=.15)
t.eye(head, .165, .665, .034)
wing = t.add(ball(.048, .092, .098, 2, n=2.2, k=3), 'lemon', at=(.295, .0, .445), rot=(16, -26, 0), mirror=True, grain='z', wear=.15)
tuft = [t.add(ball(.034, .038, .072, 0, k=3), 'lemon', at=(x, 0, z), rot=(0, r, 0), grain='z', wear=.15) for x, z, r in ((0, .985, 0), (.045, .968, 38), (-.045, .968, -38))]
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.30), 'Chest': (0,0,.36), 'UpperChest': (0,0,.42), 'Neck': (0,0,.47), 'Head': (0,0,.50),
  'LeftShoulder': (.12,0,.51), 'LeftUpperArm': (.245,0,.53), 'LeftLowerArm': (.292,0,.455), 'LeftHand': (.335,0,.37),
  'LeftUpperLeg': (.12,0,.15), 'LeftLowerLeg': (.12,0,.10), 'LeftFoot': (.12,-.02,.06)}
t.paint(main='lemon', sub='deeporange')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(egg, *sakka.join('natural', lambda p: p[:,0]+.008*np.sin(p[:,2]*30), lambda p: p[:,2], (-.06,), lambda p: p[:,1] < 0, w=.062, key='deeporange'))
t.sakka(head, *sakka.join('lemon', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.07, -.08), lambda p: p[:,1] > 0, w=.065))       # 後頭部
t.sakka(body, mark=sakka.brush())
t.sakka(wing, *sakka.leave('lemon', sakka.end(2, -.045, seed=6))); t.sakka(foot, *sakka.leave('deeporange', sakka.end(1, -.065, seed=4)))
t.sakka(tuft[2], 'natural', wear=.15)       # 頭の羽を1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, amp=dict(body=.7, arm=.65), bind={body: 'spine', egg: 'Hips', wing: 'LeftUpperArm', foot: 'LeftLowerLeg'})
