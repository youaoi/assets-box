# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ロバ。顔レベル3、体レベル5。骨タイプ quad（4足）。とても長い耳、白木の鼻先と目のまわり、短いたてがみ、肩の十字の線、房のしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('donkey')
HAI = C(152, 142, 136); SUMI = C(98, 87, 84)
def coat(p):      # 胴: 背中の線と肩の線（ロバの十字模様）。お腹は白木
    x, y, z = p.T
    c = np.where((z < -.085+.02*np.cos(y*9))[:, None], color('natural'), HAI)
    return np.where(((np.abs(x) < .030) & (z > .05) | (np.abs(y+.045) < .026*np.clip((z+.06)/.12, 0, 1)))[:, None], SUMI, c)
body = t.add(ball(.255, .325, .225, 5, k=5), coat, at=(0, .13, .365), grain='y', wear=.15)
RING = two_tone(lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.187)/.060, (p[:,2]-.014)/.057) < 1), 'natural', HAI)       # 目のまわりの白木
head = t.add(ball(.300, .300, .265, 3, n=2.2, k=7), RING, at=(0, -.14, .685), grain='x', wear=.15)
NOSE = two_tone(lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.072)/.018, (p[:,2]-.030)/.016) < 1), 'ink', 'natural')
muz = t.add(ball(.188, .155, .132, 2, n=2.3, k=4), NOSE, at=(0, -.40, .580), grain='x', wear=.15)
t.eye(head, .195, .700, .031)
ring = [(0, -.17), (.058, -.09), (.078, .03), (.058, .14), (.022, .20), (-.022, .20), (-.058, .14), (-.078, .03), (-.058, -.09)]
EAR = lambda p: np.where((p[:,2] > .125)[:, None], SUMI, two_tone(lambda q: (q[:,1] < -.02) & ((q[:,0]/.044)**2+((q[:,2]-.0)/.115)**2 < 1), 'natural', HAI)(p))
ears = t.add(plate(ring, .095, .028, n=1, seg=1), EAR, at=(.185, -.09, 1.045), rot=(0, 22, 0), mirror=True, wear=.15)
crest = [(-.29, .88), (-.27, .955), (-.17, 1.005), (-.04, 1.005), (.08, .965), (.165, .87), (.205, .76), (.205, .65), (.16, .56), (0, .70), (-.15, .82)]
mane = t.add(plate(crest, .105, .03, n=1, seg=1), SUMI, rot=(0, 0, 90), grain='z', wear=.15)
LEG = two_tone(lambda p: p[:,2] < -.062, SUMI, HAI)
fore = t.add(ball(.088, .094, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.135, -.05, .140), mirror=True, wear=.15)
hind = t.add(ball(.092, .100, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.140, .30, .140), mirror=True, wear=.15)
TAIL = two_tone(lambda p: p[:,2] < .335, SUMI, HAI)
tail = t.add(tube([(0, .41, .46), (0, .50, .42), (0, .545, .32), (0, .55, .21)], [.045, .045, .076, .058], seg=8, n=2), TAIL, grain='z', wear=.15)
t.paint(main=HAI, sub=SUMI)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(coat, lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.005, .105), lambda p: p[:,0] > .03, w=.046))       # 左の脇腹
t.sakka(head, *sakka.join(RING, lambda p: p[:,0]-.165+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.08, -.05), lambda p: p[:,1] > .02, w=.055))       # 後頭部の左（まん中はたてがみ）
for i in (fore, hind): t.sakka(i, *sakka.leave(LEG, sakka.end(2, -.105)))
t.sakka(mane, mark=sakka.brush()); t.sakka(tail, *sakka.leave(TAIL, sakka.end(2, .205))); t.sakka(ears+1, 'natural')       # 右耳だけ白木
JOINTS = {'Hips': (0,.30,.33), 'Spine': (0,.27,.33), 'Chest': (0,.10,.39), 'UpperChest': (0,-.03,.44), 'Neck': (0,-.03,.48), 'Head': (0,-.06,.52),
  'LeftShoulder': (.10,-.05,.32), 'LeftUpperArm': (.135,-.05,.25), 'LeftLowerArm': (.135,-.05,.14), 'LeftHand': (.135,-.05,.05),
  'LeftUpperLeg': (.14,.30,.25), 'LeftLowerLeg': (.14,.30,.14), 'LeftFoot': (.14,.30,.05), 'Tail': (0,.41,.45)}
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
