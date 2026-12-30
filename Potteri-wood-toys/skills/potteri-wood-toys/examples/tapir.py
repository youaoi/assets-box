# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# バク（マレーバク）。顔レベル3、体レベル5。骨タイプ quad。下へ曲がった短い鼻、白い背中、丸い耳
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('tapir'); K, W = C(124,112,113), C(238,216,186)
SD = lambda p: (p[:,1] > -.05) & (p[:,2] > -.10-.05*np.cos((p[:,1]-.12)*9))       # 背中の白
coat = two_tone(SD, W, K)
body = t.add(ball(.27, .36, .25, 5, k=7), coat, at=(0, .15, .365), grain='y', wear=.15)
head = t.add(ball(.32, .32, .255, 3, n=2.2, k=7), K, at=(0, -.20, .61), grain='x', wear=.15)
nose = t.add(tube([(0, -.42, .575), (0, -.53, .56), (0, -.595, .515), (0, -.615, .47)], [.170, .140, .108, .090], seg=12, n=2), K, grain='x', wear=.15)
t.eye(head, .185, .625, .031)
ring = [(.088*math.cos(a), .092*math.sin(a)) for a in np.linspace(0, 2*math.pi, 11, endpoint=False)]
rim = two_tone(lambda p: p[:,2] > .035, W, K)       # 耳の先の白
ear = t.add(plate(ring, .095, .028, n=1, seg=1), rim, at=(.205, -.15, .845), rot=(0, 28, 0), mirror=True, grain='z', wear=.15)
fore = t.add(ball(.095, .105, .125, 0, n=2.7, k=3, seat=.06), K, at=(.15, -.06, .12), mirror=True, wear=.15)
hind = t.add(ball(.098, .108, .125, 0, n=2.7, k=3, seat=.06), K, at=(.155, .33, .12), mirror=True, wear=.15)
tail = t.add(ball(.045, .055, .06, 0, k=2), K, at=(0, .505, .36), rot=(20, 0, 0), grain='z', wear=.15)
JOINTS = {'Hips': (0,.32,.32), 'Spine': (0,.28,.32), 'Chest': (0,.10,.37), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.05,.44), 'Head': (0,-.09,.47),
  'LeftShoulder': (.11,-.06,.30), 'LeftUpperArm': (.15,-.06,.22), 'LeftLowerArm': (.15,-.06,.13), 'LeftHand': (.15,-.06,.05),
  'LeftUpperLeg': (.155,.33,.22), 'LeftLowerLeg': (.155,.33,.13), 'LeftFoot': (.155,.33,.05), 'Tail': (0,.47,.38)}
t.paint(main=K, sub=W)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(coat, lambda p: p[:,1]-.12+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.05,), lambda p: p[:,0] > .03, w=.058, key=K))       # 左の脇腹
t.sakka(head, *sakka.join(K, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.15, .03), lambda p: p[:,1] > .02, w=.05))       # 後頭部
t.sakka(nose, mark=sakka.brush())
for i in (fore, hind): t.sakka(i, *sakka.leave(K, sakka.end(2, -.06)))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, amp=dict(head=.7, body=.6), bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
