# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# シカ。顔レベル3、体レベル5。骨タイプ quad（4足）。枝分かれした角、横に開いた葉の形の耳、背中の白い斑点、白木の鼻先と胸、短いしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('deer')
SHIKA = C(188, 124, 78); KOGE = C(118, 78, 56)
DOTS = [(-.075, .10), (.055, .135), (.175, .095), (-.005, .035), (.115, .015), (.235, -.005)]       # 脇腹の斑点 (y, z)
def coat(p, seam=False):      # seam は作家性版で、左の脇腹の継ぎ目に掛かる斑点を省く
    x, y, z = p.T; d = np.zeros(len(p), bool)
    for a, b in DOTS: d |= (np.hypot(y-a, z-b) < .029) & ~((x > 0) & seam & (abs(a-.055) < .09))
    return (d & (np.abs(x) > .05)) | (z < -.095+.02*np.cos(y*9)) | ((y < -.10) & (np.hypot(x/.150, (z+.03)/.185) < 1))
COAT = two_tone(coat, 'natural', SHIKA)
body = t.add(ball(.250, .325, .225, 5, k=5), COAT, at=(0, .13, .365), grain='y', wear=.15)
FACE = two_tone(lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.085)/.125, (p[:,2]+.135)/.095) < 1), 'natural', SHIKA)       # 口もとからほほの白木
head = t.add(ball(.305, .295, .265, 3, n=2.2, k=7), FACE, at=(0, -.14, .685), grain='x', wear=.15)
muz = t.add(ball(.128, .125, .092, 1, n=2.2, k=4), 'natural', at=(0, -.40, .595), grain='x', wear=.15)
t.add(ball(.044, .026, .030, 0, n=2.2, k=2), 'ink', at=(0, -.512, .632), paint=True)
t.eye(head, .190, .690, .032)
ring = [(0, -.115), (.056, -.05), (.066, .03), (.040, .105), (0, .14), (-.040, .105), (-.066, .03), (-.056, -.05)]
EAR = two_tone(lambda p: (p[:,1] < -.02) & ((p[:,0]/.040)**2+((p[:,2]-.008)/.088)**2 < 1), 'natural', SHIKA)
ears = t.add(plate(ring, .09, .026, n=1, seg=1), EAR, at=(.305, -.10, .845), rot=(0, 66, 0), mirror=True, wear=.15)
horn = t.add(tube([(.105, -.10, .88), (.135, -.09, 1.02), (.215, -.07, 1.12), (.225, -.06, 1.23)], [.048, .045, .043, .036], seg=7, n=2), KOGE, mirror=True, grain='z', wear=.15)
tine = t.add(tube([(.140, -.09, 1.02), (.105, -.13, 1.10), (.100, -.15, 1.165)], [.032, .040, .035], seg=7, n=1), KOGE, mirror=True, grain='z', wear=.15)       # 角の枝
LEG = two_tone(lambda p: p[:,2] < -.062, KOGE, SHIKA)
fore = t.add(ball(.088, .094, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.135, -.05, .140), mirror=True, wear=.15)
hind = t.add(ball(.092, .100, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.140, .30, .140), mirror=True, wear=.15)
TAIL = two_tone(lambda p: p[:,1] > .012, 'natural', SHIKA)
tail = t.add(ball(.062, .055, .095, 0, n=2.2, k=3), TAIL, at=(0, .445, .475), rot=(-32, 0, 0), grain='z', wear=.15)
t.paint(main=SHIKA, sub=KOGE)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(two_tone(lambda p: coat(p, True), 'natural', SHIKA), lambda p: p[:,1]-.055+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.015, .100), lambda p: p[:,0] > .03, w=.048))       # 左の脇腹
t.sakka(head, *sakka.join(FACE, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.05), lambda p: p[:,1] > .02, w=.065))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(LEG, sakka.end(2, -.105)))
t.sakka(horn, *sakka.leave(KOGE, sakka.end(2, 1.195, -1))); t.sakka(tine, mark=sakka.brush()); t.sakka(ears+1, 'natural')       # 角の先は塗り残し、右耳だけ白木
JOINTS = {'Hips': (0,.30,.33), 'Spine': (0,.27,.33), 'Chest': (0,.10,.39), 'UpperChest': (0,-.03,.44), 'Neck': (0,-.03,.48), 'Head': (0,-.06,.52),
  'LeftShoulder': (.10,-.05,.32), 'LeftUpperArm': (.135,-.05,.25), 'LeftLowerArm': (.135,-.05,.14), 'LeftHand': (.135,-.05,.05),
  'LeftUpperLeg': (.14,.30,.25), 'LeftLowerLeg': (.14,.30,.14), 'LeftFoot': (.14,.30,.05), 'Tail': (0,.41,.45)}
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
