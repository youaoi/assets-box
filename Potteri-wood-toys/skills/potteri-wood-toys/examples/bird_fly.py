# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 飛ぶ鳥。顔レベル3、体レベル5。大きい頭と短い体をくっつけ、翼は短く丸く、顔は白いお面
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('bird_fly')
body = t.add(ball(.235, .29, .235, 5, k=6, seat=.06), two_tone(lambda p: p[:,2] < -.03-.32*p[:,1], 'natural', 'blue'), at=(0, .10, .235), grain='y', wear=.15)
mask = lambda p: (p[:,1] < .05) & (((np.abs(p[:,0])-.092)**2+(p[:,2]+.012)**2 < .098**2) | (p[:,2] < -.045-.9*np.maximum(0, p[:,1]+.16)))
head = t.add(ball(.255, .235, .22, 3, n=2.1, k=7), two_tone(mask, 'natural', 'blue'), at=(0, -.185, .40), grain='x', wear=.15)
beak = t.add(ball(.042, .055, .034, 0, k=3), 'deeporange', at=(0, -.42, .352), grain='y', wear=.15)
t.eye(head, .125, .385, .030)
wing = t.add(plate([(-.04,.10), (.12,.16), (.28,.13), (.38,.03), (.37,-.08), (.27,-.13), (.12,-.13), (-.04,-.10)], .095, .026, n=2, seg=1), 'slate', at=(.17, .07, .29), rot=(62,-15,-10), mirror=True, grain='x', wear=.4)
tail = t.add(plate([(-.055,.03), (-.105,-.12), (-.075,-.215), (0,-.19), (.075,-.215), (.105,-.12), (.055,.03)], .085, .023, n=2, seg=1), 'slate', at=(0, .34, .26), rot=(112,0,0), grain='z', wear=.4)
JOINTS = {'Hips': (0,.17,.21), 'Spine': (0,.11,.23), 'UpperChest': (0,-.02,.27), 'Neck': (0,-.07,.29), 'Head': (0,-.11,.31),
  'LeftShoulder': (.09,.07,.27), 'LeftUpperArm': (.17,.07,.29), 'LeftLowerArm': (.34,.06,.33), 'LeftHand': (.52,.05,.37), 'LeftUpperLeg': (.07,.18,.12), 'LeftLowerLeg': (.07,.24,.10), 'LeftFoot': (.07,.30,.10), 'Tail': (0,.34,.26)}
t.paint(main='blue', sub='slate')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
PH = lambda p: np.arctan2(p[:,2], -p[:,1])       # 頭のてっぺんを前から後ろへ
t.sakka(head, *sakka.join(two_tone(mask, 'natural', 'blue'), lambda p: p[:,0]+.008*np.sin(PH(p)*6), lambda p: PH(p)*.235, (.223, .435, .635), lambda p: ~mask(p) & (p[:,2] > -.12)))
t.sakka(wing, *sakka.leave('slate', sakka.end(0, .30, -1))); t.sakka(tail, 'natural')
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='bird_fly', joints=JOINTS, bind={body: 'Hips', wing: 'LeftUpperArm', tail: 'Tail'})
