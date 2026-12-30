# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ウシ: 骨タイプ quad（4足）。顔レベル3、体レベル5。白木にこげ茶のぶち、広い桃色の鼻先、横に寝た耳、短い角
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('cow')
def blob(p, *cs): return np.any([((p[:,1]-y)/a)**2+((p[:,2]-z)/b)**2+(np.maximum(0, -s*p[:,0])*50)**2 < 1 for s, y, z, a, b in cs], 0)
spots = two_tone(lambda p: blob(p, (1, .17, .08, .13, .15), (1, -.16, -.04, .10, .10), (-1, .05, .09, .14, .13), (-1, .26, -.06, .09, .10)), 'darkbrown', 'natural')
body = t.add(ball(.275, .345, .235, 5, k=5), spots, at=(0, .14, .35), grain='y', wear=.15)
face = two_tone(lambda p: (np.abs(p[:,0]) > .075+.10*np.clip(-p[:,1]/.3, 0, 1)*np.clip((.16-p[:,2])/.1, 0, 1)) & (p[:,2] > .068+.02*np.cos(p[:,0]*14)), 'darkbrown', 'natural')
head = t.add(ball(.325, .315, .265, 3, n=2.2, k=7), face, at=(0, -.145, .645), grain='x', wear=.15)
muz = t.add(ball(.205, .105, .115, 0, n=2.4, k=4), 'pink', at=(0, -.43, .55), grain='x', wear=.15)
t.eye(muz, .075, .575, .017)
t.eye(head, .185, .635, .031)
ear = two_tone(lambda p: (p[:,1] < -.012) & (np.hypot(p[:,0]/.075, p[:,2]/.036) < 1), 'pink', 'darkbrown')
ears = t.add(ball(.125, .045, .068, 0, k=3), ear, at=(.375, -.12, .725), rot=(0, 14, 0), mirror=True, grain='x', wear=.15)
horn = t.add(tube([(.15,-.13,.86), (.20,-.135,.93), (.20,-.14,.995)], [.052, .046, .032], seg=8, n=2), 'natural', mirror=True, grain='z', wear=.15)
leg = two_tone(lambda p: p[:,2] < -.045, 'darkbrown', 'natural')       # 下はひづめ
fore = t.add(ball(.092, .10, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.15, -.06, .118), mirror=True, wear=.15)
hind = t.add(ball(.096, .105, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.155, .31, .118), mirror=True, wear=.15)
tail = t.add(tube([(0,.44,.44), (0,.53,.40), (0,.56,.29), (0,.565,.19)], [.036, .034, .036, .058], seg=6, n=2), two_tone(lambda p: p[:,2] < .245, 'darkbrown', 'natural'), grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.15,-.06,.22), 'LeftLowerArm': (.15,-.06,.13), 'LeftHand': (.15,-.06,.05),
  'LeftUpperLeg': (.155,.31,.22), 'LeftLowerLeg': (.155,.31,.13), 'LeftFoot': (.155,.31,.05), 'Tail': (0,.43,.42)}
t.paint(main='darkbrown', sub='pink')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(spots, lambda p: p[:,1]--.02+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.03,), lambda p: p[:,0] > .03, w=.055, key='darkbrown'))       # 左の脇腹
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05,), lambda p: p[:,1] > .02, w=.062, key='darkbrown'))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(leg, sakka.end(2, -.080)))
t.sakka(tail, mark=sakka.brush()); t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
