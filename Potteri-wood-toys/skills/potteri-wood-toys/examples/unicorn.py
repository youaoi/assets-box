# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ユニコーン。顔レベル3、体レベル5。骨タイプ quad（4足）。白い体、ねじり模様の黄色い角、ふわふわの桃色のたてがみとしっぽ、白木の鼻先
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('unicorn')
SHIRO = C(240, 232, 218); MOMO = C(206, 140, 146); KOI = C(180, 112, 124); KI = C(234, 170, 66); KIKOI = C(205, 138, 50)
body = t.add(ball(.255, .325, .225, 5, k=5), SHIRO, at=(0, .13, .365), grain='y', wear=.15)
head = t.add(ball(.300, .300, .265, 3, n=2.2, k=7), SHIRO, at=(0, -.14, .685), grain='x', wear=.15)
NOSE = two_tone(lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.068)/.016, (p[:,2]-.030)/.014) < 1), KOI, 'natural')
muz = t.add(ball(.172, .145, .122, 2, n=2.3, k=4), NOSE, at=(0, -.40, .585), grain='x', wear=.15)
t.eye(head, .195, .700, .031)
SPIRAL = two_tone(lambda p: ((p[:,2]/.082-np.arctan2(p[:,1], p[:,0])/(2*math.pi)) % 1) < .28, KIKOI, KI)       # 角のねじり模様
horn = t.add(lathe([(.074, 0), (.066, .07), (.048, .16), (.030, .235), (.014, .262)], seg=10, n=1), SPIRAL, at=(0, -.275, .895), rot=(24, 0, 0), wear=.15)
ring = [(0, -.10), (.058, -.04), (.062, .04), (.034, .105), (0, .125), (-.034, .105), (-.062, .04), (-.058, -.04)]
EAR = two_tone(lambda p: (p[:,1] < -.02) & ((p[:,0]/.034)**2+((p[:,2]-.005)/.072)**2 < 1), MOMO, SHIRO)
ears = t.add(plate(ring, .09, .026, n=1, seg=1), EAR, at=(.190, -.10, .960), rot=(0, 26, 0), mirror=True, wear=.15)
crest = [(-.19, .93), (-.15, 1.03), (-.05, 1.075), (.03, 1.04), (.115, 1.045), (.19, .97), (.20, .885), (.265, .82), (.27, .72), (.225, .655), (.25, .57), (.20, .49), (.10, .52), (0, .70), (-.12, .84)]
LOCK = two_tone(lambda p: ((np.arctan2(p[:,2]-.72, -p[:,0]-.03)/.60+.15) % 1) < .45, KOI, MOMO)       # 房ごとの濃淡
mane = t.add(plate(crest, .135, .04, n=1, seg=1), LOCK, rot=(0, 0, 90), grain='z', wear=.15)
bang = t.add(tube([(.030, -.285, .925), (.105, -.330, .890), (.185, -.325, .805)], [.046, .062, .034], seg=8, n=2), MOMO, grain='x', wear=.15)       # 角の横から流した前髪
LEG = two_tone(lambda p: p[:,2] < -.062, KOI, SHIRO)
fore = t.add(ball(.088, .094, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.135, -.05, .140), mirror=True, wear=.15)
hind = t.add(ball(.092, .100, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.140, .30, .140), mirror=True, wear=.15)
TAIL = two_tone(lambda p: ((p[:,2]+.9*np.abs(p[:,0]))/.125 % 1) < .42, KOI, MOMO)
tail = t.add(tube([(0, .41, .46), (0, .53, .50), (0, .625, .40), (0, .635, .26), (0, .69, .17)], [.050, .082, .105, .085, .045], seg=8, n=2), TAIL, grain='z', wear=.15)
t.paint(main=SHIRO, sub=[MOMO, KOI])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(SHIRO, lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.035, .085), lambda p: p[:,0] > .03, w=.052, key=MOMO))       # 左の脇腹。白い体なので蝶は桃色
t.sakka(head, *sakka.join(SHIRO, lambda p: p[:,0]-.175+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.08, -.05), lambda p: p[:,1] > .02, w=.055, key=MOMO))       # 後頭部の左（まん中はたてがみ）
for i in (fore, hind): t.sakka(i, *sakka.leave(LEG, sakka.end(2, -.105)))
t.sakka(mane, mark=sakka.brush()); t.sakka(tail, *sakka.leave(TAIL, sakka.end(2, .215))); t.sakka(bang, mark=sakka.brush()); t.sakka(ears+1, 'natural')       # 右耳だけ白木
JOINTS = {'Hips': (0,.30,.33), 'Spine': (0,.27,.33), 'Chest': (0,.10,.39), 'UpperChest': (0,-.03,.44), 'Neck': (0,-.03,.48), 'Head': (0,-.06,.52),
  'LeftShoulder': (.10,-.05,.32), 'LeftUpperArm': (.135,-.05,.25), 'LeftLowerArm': (.135,-.05,.14), 'LeftHand': (.135,-.05,.05),
  'LeftUpperLeg': (.14,.30,.25), 'LeftLowerLeg': (.14,.30,.14), 'LeftFoot': (.14,.30,.05), 'Tail': (0,.41,.45)}
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
