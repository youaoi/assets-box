# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# イノシシ: 骨タイプ quad（4足）。顔レベル3、体レベル5。前へ出た鼻、白い牙、頭から背中へ続くこげ茶のたてがみ、立った小さい耳
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('hog')
body = t.add(ball(.28, .345, .245, 5, k=5), 'brown', at=(0, .14, .355), grain='y', wear=.15)
head = t.add(ball(.325, .33, .26, 3, n=2.2, k=7), 'brown', at=(0, -.14, .625), grain='x', wear=.15)
snout = t.add(ball(.135, .155, .105, 0, n=2.7, k=4), two_tone(lambda p: p[:,1] < -.095, 'pink', 'brown'), at=(0, -.475, .555), grain='y', wear=.15)
t.eye(snout, .046, .565, .020)
t.eye(head, .185, .625, .031)
tusk = t.add(tube([(.115,-.50,.50), (.175,-.525,.515), (.19,-.53,.60)], [.034, .036, .022], seg=7, n=2), 'natural', mirror=True, grain='z', wear=.15)
ears = t.add(plate([(-.075,-.07), (.075,-.07), (.07,.02), (0,.115), (-.07,.02)], .075, .024, n=2, seg=1), two_tone(lambda p: (p[:,1] < -.02) & (np.abs(p[:,0]) < .040*(1-(p[:,2]+.05)/.13)) & (p[:,2] > -.05), 'pink', 'brown'), at=(.215, -.12, .87), rot=(0, 24, 0), mirror=True, wear=.15)
mane = [t.add(ball(.075, .12, .10, 0, n=2.3, k=3), 'darkbrown', at=(0, y, z), rot=(r, 0, 0), grain='y', wear=.15) for y, z, r in ((-.21, .875, 10), (-.03, .87, -18), (.17, .60, -12), (.33, .555, -22))]
leg = two_tone(lambda p: p[:,2] < -.045, 'darkbrown', 'brown')       # 下はひづめ
fore = t.add(ball(.092, .10, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.15, -.06, .118), mirror=True, wear=.15)
hind = t.add(ball(.096, .105, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.155, .31, .118), mirror=True, wear=.15)
tail = t.add(tube([(0,.45,.42), (0,.53,.40), (0,.565,.31), (0,.57,.24)], [.034, .032, .034, .050], seg=6, n=2), two_tone(lambda p: p[:,2] < .29, 'darkbrown', 'brown'), grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.15,-.06,.22), 'LeftLowerArm': (.15,-.06,.13), 'LeftHand': (.15,-.06,.05),
  'LeftUpperLeg': (.155,.31,.22), 'LeftLowerLeg': (.155,.31,.13), 'LeftFoot': (.155,.31,.05), 'Tail': (0,.43,.42)}
t.paint(main='brown', sub='darkbrown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join('brown', lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .08), lambda p: p[:,0] > .03, w=.055))       # 左の脇腹
t.sakka(head, *sakka.join('brown', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.05), lambda p: p[:,1] > .02, w=.062))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(leg, sakka.end(2, -.080)))
for i in (*mane, tail): t.sakka(i, mark=sakka.brush())
t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail', mane[2]: 'Spine', mane[3]: 'Spine'})
