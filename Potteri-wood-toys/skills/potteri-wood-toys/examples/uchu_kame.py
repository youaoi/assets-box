# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 目玉が生えたカメ。顔レベル3、甲羅レベル5。骨タイプ quad。甲羅から高さのちがう3本の目玉の柄
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def fit(e, s):
    """黒目を、丸い目玉 s の面に沿わせる（平らなままだと横から見て浮く）"""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(t.parts[s][0].data); tr = BVHTree.FromBMesh(bm); bm.free(); me = t.parts[e][0].data; c = me.vertices[-1].co.copy(); R = max((v.co-c).length for v in me.vertices)
    for v in me.vertices: d = (v.co-c).length/R; q, n, _, _ = tr.find_nearest(v.co); v.co = q+n*(.005+.006*(1-d*d))
    me.update()
t = Toy('uchu_kame'); S, K, R = C(112,136,126), C(146,170,152), C(214,142,132)
def spots(p):      # 寄生された所だけ、甲羅に色がにじむ
    k = np.zeros(len(p), bool)
    for x, y, r in ((.0,.02,.130), (.185,-.05,.095), (-.165,.11,.105)): k |= np.hypot(p[:,0]-x, p[:,1]-y)+.012*np.sin(9*np.arctan2(p[:,1]-y, p[:,0]-x)) < r
    k &= p[:,2] > 0
    return np.where(k[:, None], color(R), np.where((p[:,2] < -.115)[:, None], color('natural'), color(S)))
shell = t.add(ball(.355, .375, .240, 5, k=7), spots, at=(0, .12, .345), grain='y', wear=.15)
head = t.add(ball(.250, .235, .205, 3, n=2.15, k=6), K, at=(0, -.330, .420), grain='x', wear=.15)
t.eye(head, .135, .400, .032)
ST = [((.0,.13,.55), (.015,.13,.72), (.0,.11,.865), .098, .044), ((.175,.06,.50), (.235,.04,.62), (.275,.02,.715), .080, .036), ((-.155,.22,.51), (-.225,.22,.63), (-.270,.20,.76), .086, .038)]
stalk, balls = [], []
for a, b, c, r, e in ST:
    stalk.append(t.add(tube([a, b, c], [.062, .048, .046], seg=6, n=1), R, wear=.15))
    q = t.add(ball(r, r, r, 0, k=4), two_tone(lambda p, r=r: p[:,1] > r*.12, R, 'natural'), at=c, grain='x', wear=.1); balls.append(q); fit(t.eye(q, c[0], c[2], e, mirror=False, y=c[1]), q)
L = lambda x, y, r: t.add(ball(.098, .115, .095, 0, n=2.5, k=3, seat=.06), K, at=(x, y, .095), rot=(0, 0, r), mirror=True, wear=.15)
fore = L(.245, -.105, -25); hind = L(.235, .345, 25)
tail = t.add(ball(.055, .085, .050, 0, k=2), K, at=(0, .50, .215), grain='y', wear=.15)
JOINTS = {'Hips': (0,.32,.28), 'Spine': (0,.28,.28), 'Chest': (0,.05,.30), 'UpperChest': (0,-.10,.33), 'Neck': (0,-.13,.36), 'Head': (0,-.17,.38),
  'LeftShoulder': (.15,-.09,.24), 'LeftUpperArm': (.235,-.10,.19), 'LeftLowerArm': (.245,-.105,.11), 'LeftHand': (.245,-.11,.05),
  'LeftUpperLeg': (.23,.335,.19), 'LeftLowerLeg': (.235,.34,.11), 'LeftFoot': (.235,.345,.05), 'Tail': (0,.44,.22)}
t.paint(main=[C(145,172,157), S, K], sub=R)       # 先頭は色替えの基準の色（部品には使わない）。明るい方の色から決め、しろ・きいろに替えても木目が残るようにする
# 作家性版（_sakka）
t.sakka(shell, *sakka.join(spots, lambda p: p[:,1]-.03+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .075), lambda p: (p[:,0] > .19) & (p[:,2] > -.115), w=.050))       # 左の脇腹
t.sakka(head, *sakka.join(K, lambda p: p[:,0]+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.11,), lambda p: p[:,1] > -.02, w=.052))
for i in (fore, hind): t.sakka(i, *sakka.leave(K, sakka.end(2, -.042)))
t.sakka(stalk[2], 'natural')       # 右の柄だけ白木
b = {shell: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail', **{i: 'Spine' for i in stalk+balls}}
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind=b, amp=dict(head=.7, body=.6))
