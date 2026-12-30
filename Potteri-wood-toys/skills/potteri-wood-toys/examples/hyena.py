# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ハイエナ: 骨タイプ quad（4足）。顔レベル3、体レベル5。前が高く後ろが低い背中、丸い耳、こげ茶の鼻先とたてがみ、体のぶち
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hyena')
KHA = C(200,170,130); DK = 'darkbrown'
SPOT = [(-.10,.06,.036), (-.02,-.05,.030), (.03,.09,.040), (.10,.0,.036), (.16,.09,.032), (.20,-.03,.030), (.08,-.10,.026), (.245,.04,.026)]
def coat(p, spot=SPOT):
    c = np.broadcast_to(KHA, p.shape).copy()
    for y, z, r in spot: c[(np.abs(p[:,0]) > .07) & (np.hypot(p[:,1]-y, p[:,2]-z) < r)] = color(DK)
    return c
body = t.add(ball(.25, .325, .225, 5, k=6), coat, at=(0, .13, .36), rot=(-13, 0, 0), grain='y', wear=.15)
def facef(p):      # ほおと頭の横のぶち（向きで決めるので、横から見ても丸い）
    q = np.stack([np.abs(p[:,0])/.345, p[:,1]/.335, p[:,2]/.262], 1); q /= np.linalg.norm(q, axis=1)[:, None]; k = np.zeros(len(p), bool)
    for d, r in (((.72, -.52, .46), .105), ((.93, -.28, .12), .115), ((.93, .10, .36), .10)): d = np.array(d)/np.linalg.norm(d); k |= np.linalg.norm(q-d, axis=1) < r
    return k
face = two_tone(facef, DK, KHA)
head = t.add(ball(.345, .335, .262, 3, n=2.2, k=9), face, at=(0, -.165, .675), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0]/.9, p[:,2]+.008) < .066), 'natural', DK)
ring = [(.108*math.cos(a), .122*math.sin(a)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]
ears = t.add(plate(ring, .105, .03, n=1, seg=1), inner, at=(.245, -.15, .905), rot=(0, 28, 0), mirror=True, wear=.15)
t.add(ball(.135, .095, .088, 0, n=2.3, k=4), DK, at=(0, -.485, .585), grain='x', wear=.15)
t.add(ball(.042, .025, .028, 0, n=2.2, k=2), 'ink', at=(0, -.572, .622), paint=True)
t.eye(head, .165, .660, .032)
mane = t.add(ball(.056, .21, .088, 0, n=2.1, k=4), DK, at=(0, -.09, .918), rot=(-16, 0, 0), grain='y', wear=.15)       # 頭のてっぺん
back = t.add(ball(.056, .23, .080, 0, n=2.1, k=4), DK, at=(0, .20, .555), rot=(-22, 0, 0), grain='y', wear=.15)       # 背中
fore = t.add(ball(.088, .098, .140, 0, n=2.7, k=3, seat=.05), KHA, at=(.135, -.07, .137), mirror=True, wear=.15)
hind = t.add(ball(.09, .102, .110, 0, n=2.7, k=3, seat=.06), KHA, at=(.137, .30, .107), mirror=True, wear=.15)
tipc = two_tone(lambda p: p[:,2] < .245, DK, KHA)
tail = t.add(tube([(0,.40,.34), (0,.49,.33), (0,.55,.26), (0,.565,.17)], [.045, .048, .058, .05], seg=9, n=3), tipc, grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.38), 'UpperChest': (0,-.03,.43), 'Neck': (0,-.03,.47), 'Head': (0,-.07,.51),
  'LeftShoulder': (.10,-.07,.32), 'LeftUpperArm': (.135,-.07,.25), 'LeftLowerArm': (.135,-.07,.14), 'LeftHand': (.135,-.07,.05),
  'LeftUpperLeg': (.137,.30,.20), 'LeftLowerLeg': (.137,.30,.12), 'LeftFoot': (.137,.30,.05), 'Tail': (0,.40,.35)}
t.paint(main=[KHA], sub='darkbrown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(lambda p: coat(p, [s for s in SPOT if abs(s[0]-.06) > .085]), lambda p: p[:,1]-.06+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.062, .068), lambda p: p[:,0] > .03, w=.048))       # 左の脇腹
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.07), lambda p: p[:,1] > .02, w=.065))       # 後頭部
t.sakka(fore, *sakka.leave(KHA, sakka.end(2, -.080))); t.sakka(hind, *sakka.leave(KHA, sakka.end(2, -.052)))
for i in (mane, back): t.sakka(i, mark=sakka.brush())
t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', back: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
