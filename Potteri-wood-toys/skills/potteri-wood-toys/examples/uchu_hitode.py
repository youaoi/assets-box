# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 一つ目の星ヒトデ。体レベル5。骨タイプ stand。5本の腕で立つ星、まん中に大きな目、左腕に小さな子が乗る
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def fit(e, s):
    """黒目を、丸い目玉 s の面に沿わせる（平らなままだと横から見て浮く）"""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(t.parts[s][0].data); tr = BVHTree.FromBMesh(bm); bm.free(); me = t.parts[e][0].data; c = me.vertices[-1].co.copy(); R = max((v.co-c).length for v in me.vertices)
    for v in me.vertices: d = (v.co-c).length/R; q, n, _, _ = tr.find_nearest(v.co); v.co = q+n*(.005+.006*(1-d*d))
    me.update()
def big(i, x, z, R, r, th=.62):
    """部品 i の正面に、白木の大きな目玉と黒い点を付ける"""
    p, n = t.surf(i, (x, 0, z), (0, -1, 0)); s = t.add(ball(R, R*th, R, 0, k=4), "natural", at=tuple(p), grain="x", wear=.1)
    fit(t.eye(s, x, z, r, mirror=False), s); return s
t = Toy('uchu_hitode'); Y, D = C(224,168,82), C(196,134,62)
dots = lambda cs: two_tone(lambda p: np.any([np.hypot(p[:,0]-x, p[:,2]-z) < r for x, z, r in cs], axis=0), 'plum', Y)
core = t.add(ball(.285, .250, .270, 5, k=6), Y, at=(0, 0, .440), grain='x', wear=.15)
eyeb = big(core, 0, .455, .150, .066, .5)
top = t.add(ball(.150, .145, .210, 8, n=2.05, k=5), dots([(.015,.10,.028), (-.045,.02,.024), (.055,-.03,.020)]), at=(0, .01, .765), wear=.15)
arm = t.add(ball(.140, .140, .215, 8, n=2.05, k=5), dots([(.0,.10,.028), (.05,.015,.022), (-.045,.03,.018)]), at=(.325, .0, .535), rot=(0, 72, 0), mirror=True, wear=.15)
leg = t.add(ball(.135, .150, .200, 0, n=2.2, k=5, seat=.07), dots([(.045,-.05,.024), (-.03,.0,.020)]), at=(.180, .0, .175), rot=(0, -14, 0), mirror=True, wear=.15)
rider = t.add(ball(.108, .102, .088, 5, k=4), 'plum', at=(.400, -.005, .722), rot=(0, -14, 0), grain='x', wear=.15)
e = t.eye(rider, .360, .722, .020, mirror=False); e2 = t.eye(rider, .445, .712, .020, mirror=False)
JOINTS = {'Hips': (0,0,.26), 'Spine': (0,0,.31), 'Chest': (0,0,.42), 'UpperChest': (0,0,.52), 'Neck': (0,0,.58), 'Head': (0,0,.62),
  'LeftShoulder': (.08,0,.50), 'LeftUpperArm': (.20,0,.50), 'LeftLowerArm': (.33,0,.55), 'LeftHand': (.47,0,.60),
  'LeftUpperLeg': (.14,0,.30), 'LeftLowerLeg': (.16,0,.25), 'LeftFoot': (.19,-.02,.05)}
t.paint(main=[Y, D], sub='plum')
# 作家性版（_sakka）
t.sakka(core, *sakka.join(Y, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.08, -.07), lambda p: p[:,1] > 0, w=.062))       # 背中
t.sakka(top, *sakka.join(t.parts[top][1], lambda p: p[:,0]-.055+.006*np.sin(p[:,2]*20), lambda p: p[:,2], (.02,), lambda p: p[:,1] < 0, w=.045))
t.sakka(arm, *sakka.leave(t.parts[arm][1], sakka.end(2, .135, -1))); t.sakka(leg, *sakka.leave(t.parts[leg][1], sakka.end(2, -.135)))
t.sakka(rider, mark=sakka.brush(seed=8)); t.sakka(leg+1, 'natural')       # 右足だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={core: 'Chest', eyeb: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', rider: 'LeftUpperArm', e: 'LeftUpperArm', e2: 'LeftUpperArm'}, amp=dict(arm=.30, head=.8, body=.8))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'uchu_hitode'], check=True)
