# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# バッファロー: 骨タイプ quad（4足）。顔レベル3、体レベル5。盛り上がった肩、横へ張って上がる大きな角、前髪、灰色の鼻先
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('buffalo')
LIGHT = color('darkbrown')*1.28       # 明るい毛。こげ茶と色みをそろえ、色替えで濁らせない
coat = two_tone(lambda p: p[:,1] < .06+.02*np.sin(p[:,2]*22), 'darkbrown', LIGHT)       # 前半分は濃い毛
body = t.add(ball(.285, .345, .24, 5, k=5), coat, at=(0, .14, .35), grain='y', wear=.15)
hump = t.add(ball(.225, .23, .20, 3, k=4), 'darkbrown', at=(0, .11, .545), grain='y', wear=.15)
face = two_tone(lambda p: (p[:,1] < 0) & (np.hypot(p[:,0]/.262, (p[:,2]+.03)/.135) < 1), LIGHT, 'darkbrown')       # 目のまわりは明るい毛
head = t.add(ball(.325, .315, .265, 3, n=2.2, k=7), face, at=(0, -.155, .60), grain='x', wear=.15)
muz = t.add(ball(.185, .10, .105, 0, n=2.4, k=4), 'slate', at=(0, -.435, .50), grain='x', wear=.15)
t.eye(muz, .068, .522, .017)
t.eye(head, .185, .60, .032)
tuft = t.add(ball(.15, .125, .085, 3, k=3), LIGHT, at=(0, -.24, .835), grain='x', wear=.15)
horn = t.add(tube([(.20,-.15,.765), (.36,-.155,.765), (.455,-.165,.86), (.425,-.175,.985)], [.082, .076, .058, .036], seg=8, n=3), 'natural', mirror=True, grain='x', wear=.15)
ears = t.add(ball(.095, .04, .055, 0, k=3), LIGHT, at=(.355, -.11, .635), rot=(0, 24, 0), mirror=True, grain='x', wear=.15)
leg = two_tone(lambda p: p[:,2] < -.045, 'slate', 'darkbrown')       # 下はひづめ
fore = t.add(ball(.092, .10, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.15, -.06, .118), mirror=True, wear=.15)
hind = t.add(ball(.096, .105, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.155, .31, .118), mirror=True, wear=.15)
tail = t.add(tube([(0,.44,.44), (0,.53,.40), (0,.56,.29), (0,.565,.19)], [.036, .034, .036, .058], seg=6, n=2), two_tone(lambda p: p[:,2] < .245, 'darkbrown', LIGHT), grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.15,-.06,.22), 'LeftLowerArm': (.15,-.06,.13), 'LeftHand': (.15,-.06,.05),
  'LeftUpperLeg': (.155,.31,.22), 'LeftLowerLeg': (.155,.31,.13), 'LeftFoot': (.155,.31,.05), 'Tail': (0,.43,.42)}
t.paint(main=[C(133,85,60), 'darkbrown', LIGHT], sub='slate')       # 先頭は色替えの基準の色（部品には使わない）。明るい方の色から決め、しろ・きいろに替えても木目が残るようにする
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(coat, lambda p: p[:,1]-.11+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .08), lambda p: p[:,0] > .03, w=.055))       # 左の脇腹
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.185,), lambda p: p[:,1] > -.02, w=.062))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(leg, sakka.end(2, -.080)))
for i in (hump, tuft, tail): t.sakka(i, mark=sakka.brush())
t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail', hump: 'Spine'})
