# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ヤギ: 骨タイプ quad（4足）。顔レベル3、体レベル5。白い毛、後ろへ反った角、あごひげ、横に垂れた耳、短く立ったしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('goat')
WHITE = (.925, .895, .835)       # 生成りの白（塗装）
body = t.add(ball(.25, .315, .225, 5, k=5), WHITE, at=(0, .13, .355), grain='y', wear=.15)
head = t.add(ball(.29, .29, .255, 3, n=2.2, k=7), WHITE, at=(0, -.14, .655), grain='x', wear=.15)
muz = t.add(ball(.135, .115, .10, 0, n=2.2, k=4), 'natural', at=(0, -.405, .575), grain='x', wear=.15)
t.add(ball(.040, .023, .025, 0, n=2.2, k=2), 'ink', at=(0, -.508, .612), paint=True)
t.eye(head, .165, .655, .031)
beard = t.add(tube([(0,-.40,.52), (0,-.43,.43), (0,-.455,.345)], [.085, .070, .034], seg=8, n=2), 'natural', grain='z', wear=.15)
horn = t.add(tube([(.10,-.19,.85), (.125,-.165,.98), (.155,-.065,1.065), (.185,.055,1.055), (.205,.13,.98)], [.068, .064, .056, .046, .032], seg=8, n=3), 'brown', mirror=True, grain='z', wear=.15)
ear = two_tone(lambda p: (p[:,1] < -.012) & (np.hypot(p[:,0]/.085, p[:,2]/.030) < 1), 'natural', WHITE)
ears = t.add(ball(.135, .042, .058, 0, k=3), ear, at=(.345, -.12, .70), rot=(0, 32, 0), mirror=True, grain='x', wear=.15)
leg = two_tone(lambda p: p[:,2] < -.045, 'brown', WHITE)       # 下はひづめ
fore = t.add(ball(.092, .10, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.15, -.06, .118), mirror=True, wear=.15)
hind = t.add(ball(.096, .105, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.155, .31, .118), mirror=True, wear=.15)
tail = t.add(tube([(0,.40,.47), (0,.48,.53), (0,.51,.61)], [.055, .058, .040], seg=8, n=2), WHITE, grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.15,-.06,.22), 'LeftLowerArm': (.15,-.06,.13), 'LeftHand': (.15,-.06,.05),
  'LeftUpperLeg': (.155,.31,.22), 'LeftLowerLeg': (.155,.31,.13), 'LeftFoot': (.155,.31,.05), 'Tail': (0,.41,.47)}
t.paint(main=[WHITE], sub='brown')
sakka.brush.__defaults__ = (None, 5, 2, .055)       # 白い塗装では刷毛目が濃く見えるので弱める
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える。白い毛には、こげ茶の蝶
t.sakka(body, *sakka.join(WHITE, lambda p: p[:,1]-.09+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .08), lambda p: p[:,0] > .03, w=.055, key='brown'))       # 左の脇腹
t.sakka(head, *sakka.join(WHITE, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.05), lambda p: p[:,1] > .02, w=.062, key='brown'))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(leg, sakka.end(2, -.080)))
t.sakka(tail, mark=sakka.brush())
t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
