# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 三つ目の宇宙人と、頭にすわる寄生生物。顔レベル3、体レベル5。骨タイプ stand。横に広い頭、縦に離れた3つ目、頭の上の一つ目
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
t = Toy('uchu_mitsume'); P, D, G = C(158,112,138), C(128,90,112), C(128,166,146)
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.150)**2+((p[:,2]+.02)/.150)**2 < 1)
tummy = two_tone(OV, 'natural', P)
body = t.add(ball(.255, .235, .215, 5, k=5), tummy, at=(0, 0, .265), grain='x', wear=.15)
head = t.add(ball(.395, .335, .225, 3, n=2.2, k=7), P, at=(0, -.02, .600), grain='x', wear=.15)
t.eye(head, .205, .555, .035); t.eye(head, 0, .665, .042, mirror=False)
ear = t.add(ball(.075, .070, .115, 0, k=4), D, at=(.415, .0, .655), rot=(0, 52, 0), mirror=True, wear=.15)
rider = t.add(ball(.170, .155, .125, 5, k=5), G, at=(0, -.03, .885), grain='x', wear=.15)
eyeb = big(rider, 0, .895, .078, .034)
hold = t.add(tube([(.10,-.09,.84), (.195,-.13,.825), (.255,-.16,.755)], [.046, .044, .046], seg=6, n=1), G, mirror=True, wear=.15)
arm = t.add(ball(.058, .062, .100, 0, n=2.3, k=3), P, at=(.255, -.06, .330), rot=(-12, -26, 0), mirror=True, wear=.15)
leg = t.add(ball(.090, .115, .060, 0, n=2.6, k=3, seat=.08), D, at=(.120, -.045, .055), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.13), 'Spine': (0,0,.18), 'Chest': (0,0,.27), 'UpperChest': (0,0,.35), 'Neck': (0,0,.41), 'Head': (0,0,.44),
  'LeftShoulder': (.10,0,.40), 'LeftUpperArm': (.205,-.03,.405), 'LeftLowerArm': (.255,-.06,.33), 'LeftHand': (.29,-.08,.25),
  'LeftUpperLeg': (.12,0,.13), 'LeftLowerLeg': (.12,-.01,.09), 'LeftFoot': (.12,-.03,.04)}
t.paint(main=[P, D], sub=G)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.02,), OV, w=.055, key=G))
t.sakka(head, *sakka.join(P, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.07, -.07), lambda p: p[:,1] > 0, w=.062))       # 後頭部
t.sakka(arm, *sakka.leave(P, sakka.end(2, -.040, seed=6))); t.sakka(leg, *sakka.leave(D, sakka.end(2, -.022, seed=4)))
t.sakka(rider, mark=sakka.brush(seed=8)); t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'}, amp=dict(head=.9))
