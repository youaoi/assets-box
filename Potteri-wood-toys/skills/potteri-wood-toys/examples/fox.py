# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# キツネ: 骨タイプ quad（4足）。顔レベル3、体レベル5。とがり気味の鼻先、白いほお、先の黒い大きな耳、こげ茶の足、先の白い太いしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('fox')
FOX = 'deeporange'
bib = two_tone(lambda p: (p[:,1] < -.10) & (np.abs(p[:,0]) < .16) & (p[:,2] < .08), 'natural', FOX)
body = t.add(ball(.245, .32, .22, 5, k=6), bib, at=(0, .13, .335), grain='y', wear=.15)
face = two_tone(lambda p: p[:,2] < -.105+.42*np.clip(np.abs(p[:,0])-.05, 0, .30)-1.6*np.clip(p[:,1]+.10, 0, 1), 'natural', FOX)
head = t.add(ball(.355, .335, .255, 3, n=2.1, k=9), face, at=(0, -.155, .62), grain='x', wear=.15)
def earc(p):
    c = np.broadcast_to(color(FOX), p.shape).copy(); c[p[:,2] > .075] = color('darkbrown')
    c[(p[:,1] < -.02) & (np.abs(p[:,0]) < .062-.42*(p[:,2]+.07)) & (p[:,2] > -.07)] = color('natural'); return c
tri = [(-.12,-.11), (0,-.12), (.12,-.11), (.095,.02), (.034,.155), (0,.178), (-.034,.155), (-.095,.02)]
ears = t.add(plate(tri, .105, .03, n=2, seg=1), earc, at=(.215, -.14, .90), rot=(0, 20, 0), mirror=True, wear=.15)
snout = two_tone(lambda p: p[:,2] < .004, 'natural', FOX)
t.add(ball(.098, .125, .068, 0, n=2.0, k=4), snout, at=(0, -.485, .545), grain='y', wear=.15)
t.add(ball(.036, .027, .029, 0, n=2.2, k=2), 'ink', at=(0, -.605, .562), paint=True)
t.eye(head, .165, .600, .031)
fore = t.add(ball(.082, .092, .115, 0, n=2.7, k=3, seat=.06), 'darkbrown', at=(.13, -.06, .112), mirror=True, wear=.15)
hind = t.add(ball(.09, .103, .115, 0, n=2.7, k=3, seat=.06), 'darkbrown', at=(.137, .29, .112), mirror=True, wear=.15)
tip = two_tone(lambda p: p[:,2] > .655+.012*np.sin(p[:,0]*60), 'natural', FOX)
tail = t.add(tube([(0,.38,.33), (0,.53,.36), (0,.67,.48), (0,.71,.64), (0,.67,.80)], [.07, .115, .145, .125, .05], seg=10, n=3), tip, grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.13,-.06,.21), 'LeftLowerArm': (.13,-.06,.12), 'LeftHand': (.13,-.06,.05),
  'LeftUpperLeg': (.137,.29,.21), 'LeftLowerLeg': (.137,.29,.12), 'LeftFoot': (.137,.29,.05), 'Tail': (0,.39,.34)}
t.paint(main=FOX, sub='darkbrown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(bib, lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .08), lambda p: p[:,0] > .03, w=.052))       # 左の脇腹
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.05), lambda p: p[:,1] > .05, w=.065))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave('darkbrown', sakka.end(2, -.055)))
t.sakka(tail, mark=sakka.brush()); t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
