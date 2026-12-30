# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ハチ: 骨タイプ bird_fly（羽が翼）。顔レベル3、体レベル5。大きい頭、しま模様の丸い体、白木の羽4枚、触角2本、短い針
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('bee')
band = two_tone(lambda p: ((p[:,1] > -.03) & (p[:,1] < .07)) | ((p[:,1] > .16) & (p[:,1] < .245)), 'darkbrown', 'yellow')
stripe = lambda p: np.where((p[:,1] < -.125)[:, None], color('natural'), band(p))       # 胸は白木のえり
body = t.add(ball(.265, .32, .255, 5, k=6, seat=.06), stripe, at=(0, .13, .255), grain='y', wear=.15)
head = t.add(ball(.29, .26, .245, 3, n=2.15, k=7), 'yellow', at=(0, -.20, .43), grain='x', wear=.15)
t.eye(head, .145, .405, .033)
ant = t.add(tube([(.085,-.25,.63), (.12,-.30,.735), (.165,-.375,.80)], [.036, .034, .056], seg=8, n=1), 'darkbrown', mirror=True, wear=.15)
W1 = [(-.05,0), (-.13,.16), (-.142,.305), (-.07,.425), (.045,.435), (.13,.33), (.125,.17), (.05,0)]
wing = t.add(plate(W1, .08, .022, n=2, seg=1), 'natural', at=(.075, .08, .46), rot=(-22, 48, 0), mirror=True, wear=.3)
wing2 = t.add(plate([(x*.78, z*.72) for x, z in W1], .075, .02, n=2, seg=1), 'natural', at=(.085, .20, .43), rot=(-48, 52, 0), mirror=True, wear=.3)
sting = t.add(lathe([(.062, 0), (.05, .05), (.026, .10), (0, .115)], seg=8, n=1), 'darkbrown', at=(0, .425, .235), rot=(-90, 0, 0), wear=.15)
JOINTS = {'Hips': (0,.18,.23), 'Spine': (0,.12,.26), 'UpperChest': (0,.0,.31), 'Neck': (0,-.06,.33), 'Head': (0,-.10,.34),
  'LeftShoulder': (.03,.10,.42), 'LeftUpperArm': (.075,.11,.46), 'LeftLowerArm': (.20,.17,.58), 'LeftHand': (.34,.22,.68), 'Tail': (0,.40,.235)}
t.paint(main='yellow', sub='darkbrown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
PH = lambda p: np.arctan2(p[:,2], -p[:,1])       # 頭のてっぺんを前から後ろへ
t.sakka(head, *sakka.join('yellow', lambda p: p[:,0]+.008*np.sin(PH(p)*6), lambda p: PH(p)*.255, (.27, .47, .67), lambda p: p[:,2] > .06))
t.sakka(body, *sakka.leave(stripe, sakka.end(2, -.17)))
t.sakka(ant+1, 'natural')       # 右の触角だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='bird_fly', joints=JOINTS, bind={body: 'Hips', wing: 'LeftUpperArm', wing2: 'LeftUpperArm', sting: 'Tail'})
