# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# イモムシ: 骨タイプ stand（起こした前半分が胴と頭、小さい前足が腕。床の節は腰の骨、最後の節はしっぽの骨）。顔レベル3、節レベル3
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('caterpillar')
LG = C(172, 164, 104)       # 明るい緑。green と色みをそろえ、色を替えても濁らない
head = t.add(ball(.295, .265, .245, 3, n=2.15, k=6), 'green', at=(0, -.13, .735), grain='x', wear=.15)
t.eye(head, .15, .705, .033)
ant = t.add(tube([(.09,-.13,.94), (.125,-.15,1.03), (.175,-.18,1.10)], [.036, .034, .056], seg=8, n=1), 'deeporange', mirror=True, wear=.15)
S = lambda y, z, r, c, k: t.add(ball(r, r*.86, r*.97, 3, k=k), c, at=(0, y, z), grain='x', wear=.15)
chest = S(-.08, .45, .218, LG, 5); base = S(-.03, .235, .225, 'green', 5)
s3 = S(.235, .225, .215, LG, 5); s4 = S(.475, .20, .19, 'green', 5); s5 = S(.68, .17, .16, LG, 4)
arm = t.add(ball(.062, .064, .092, 0, k=3), 'deeporange', at=(.218, -.155, .455), rot=(-20, -38, 0), mirror=True, wear=.15)
F = lambda x, y: t.add(ball(.066, .074, .058, 0, n=2.3, k=3, seat=.06), 'deeporange', at=(x, y, .055), mirror=True, wear=.15)
feet = [F(.135, -.10), F(.14, .225), F(.12, .465)]
JOINTS = {'Hips': (0,.0,.20), 'Spine': (0,-.04,.32), 'Chest': (0,-.06,.40), 'UpperChest': (0,-.08,.48), 'Neck': (0,-.09,.53), 'Head': (0,-.10,.56),
  'LeftShoulder': (.08,-.10,.50), 'LeftUpperArm': (.17,-.13,.50), 'LeftLowerArm': (.205,-.15,.455), 'LeftHand': (.24,-.17,.40), 'Tail': (0,.57,.18)}
t.paint(main=[C(161,152,96), 'green', LG], sub='deeporange')       # 先頭は色替えの基準の色（部品には使わない）。明るい方の色から決め、しろ・きいろに替えても木目が残るようにする
# 作家性版（_sakka）
t.sakka(chest, *sakka.join(LG, lambda p: p[:,0]+.007*np.sin(p[:,2]*22), lambda p: p[:,2], (-.01,), lambda p: p[:,1] < 0, w=.058))       # お腹
t.sakka(head, *sakka.join('green', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.07, -.08), lambda p: p[:,1] > 0, w=.062))       # 後頭部
for i, c, z in ((base, 'green', -.165), (s3, LG, -.155), (s4, 'green', -.135), (s5, LG, -.115)): t.sakka(i, *sakka.leave(c, sakka.end(2, z)))
t.sakka(arm, *sakka.leave('deeporange', sakka.end(2, -.03)))
t.sakka(ant+1, 'natural')       # 右の触角だけ白木
b = {chest: 'Chest', base: 'Hips', s3: 'Hips', s4: 'Hips', s5: 'Tail', arm: 'LeftUpperArm'}
for f in feet: b[f] = b[f+1] = 'Hips'
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind=b)
