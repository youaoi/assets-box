# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# シロクマ: 骨タイプ quad（4足）。顔レベル3、体レベル5。白い毛、長めの鼻先、小さい耳、太い足。足先と耳の中だけ氷の色
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('polar')
W, B = C(242,234,220), C(142,164,178)
body = t.add(ball(.285, .37, .25, 5, k=7), W, at=(0, .15, .365), grain='y', wear=.15)
head = t.add(ball(.315, .315, .25, 3, n=2.2, k=8), W, at=(0, -.20, .605), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0], p[:,2]+.006) < .040), B, W)
ring = [(.072*math.cos(a), .070*math.sin(a)) for a in np.linspace(0, 2*math.pi, 10, endpoint=False)]
ears = t.add(plate(ring, .09, .024, n=1, seg=1), inner, at=(.215, -.17, .815), rot=(0, 34, 0), mirror=True, wear=.15)
muz = t.add(ball(.120, .125, .082, 0, n=2.3, k=4), 'natural', at=(0, -.495, .525), grain='x', wear=.15)
t.add(ball(.046, .027, .031, 0, n=2.2, k=2), 'ink', at=(0, -.606, .562), paint=True)
t.eye(head, .155, .592, .031)
SOCK = lambda p: p[:,2]+.035
sock = two_tone(lambda p: SOCK(p) < 0, B, W)
fore = t.add(ball(.108, .118, .130, 0, n=2.7, k=3, seat=.06), sock, at=(.160, -.06, .125), mirror=True, wear=.15)
hind = t.add(ball(.110, .122, .130, 0, n=2.7, k=3, seat=.06), sock, at=(.165, .34, .125), mirror=True, wear=.15)
tail = t.add(ball(.062, .062, .056, 0, k=2), W, at=(0, .525, .37), grain='x', wear=.15)
JOINTS = {'Hips': (0,.34,.33), 'Spine': (0,.30,.33), 'Chest': (0,.10,.38), 'UpperChest': (0,-.03,.42), 'Neck': (0,-.05,.45), 'Head': (0,-.09,.47),
  'LeftShoulder': (.11,-.06,.30), 'LeftUpperArm': (.160,-.06,.23), 'LeftLowerArm': (.160,-.06,.13), 'LeftHand': (.160,-.06,.05),
  'LeftUpperLeg': (.165,.34,.23), 'LeftLowerLeg': (.165,.34,.13), 'LeftFoot': (.165,.34,.05), 'Tail': (0,.48,.37)}
t.paint(main=W, sub=B)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える。白い面なので、蝶は氷の色
sakka.brush.__defaults__ = (None, 5, 2, .055)      # 白い面では筋が濃く見えるので、刷毛目を標準の .085 より薄くする
t.sakka(body, *sakka.join(W, lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .09), lambda p: p[:,0] > .03, w=.055, key=B))       # 左の脇腹
t.sakka(head, *sakka.join(W, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.04), lambda p: p[:,1] > .02, w=.06, key=B))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(sock, sakka.end(2, -.078)))
t.sakka(tail, mark=sakka.brush()); t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
