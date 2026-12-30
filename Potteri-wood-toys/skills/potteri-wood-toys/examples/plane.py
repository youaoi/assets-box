# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# プロペラ機: 骨タイプ plane。プロペラは3枚を120度ずつ均等に置き、Head に付ける。主翼＝腕
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('plane')
body = t.add(ball(.21, .56, .22, 2, n=2.5, k=10), two_tone(lambda p: p[:,2] < -.05, 'natural', 'red'), at=(0, .02, .42), grain='y')
cab = t.add(ball(.13, .17, .13, 0, k=7), 'sky', at=(0, -.06, .62), grain='y')
wing = t.add(plate([(0,.15), (.30,.12), (.50,.07), (.54,-.02), (.48,-.10), (.28,-.13), (0,-.15)], .085, .03), 'red', at=(.14, .0, .40), rot=(90,-4,0), mirror=True, grain='x')
fin = t.add(plate([(-.12,0), (-.02,.20), (.07,.27), (.13,.24), (.12,0)], .08, .028), 'red', at=(0, .46, .53), rot=(0,0,90))
tail = t.add(plate([(0,.09), (.20,.06), (.24,0), (.20,-.06), (0,-.09)], .07, .026), 'natural', at=(.05, .48, .50), rot=(90,0,0), mirror=True, grain='x')
nose = t.add(ball(.07, .06, .07, 0, k=6), 'yellow', at=(0, -.60, .43))
blade = [(-.03,.02), (-.055,.16), (-.05,.27), (0,.305), (.05,.27), (.055,.16), (.03,.02)]
bl = [t.add(plate(blade, .045, .018), 'natural', at=(0, -.585, .43), rot=(0, a, 0)) for a in (0, 120, 240)]
wheel = [(0,-.045), (.08,-.045), (.105,-.02), (.105,.02), (.08,.045), (0,.045)]
gear = t.add(lathe(wheel, 20, 2), two_tone(lambda p: np.hypot(p[:,0], p[:,1]) < .045, 'natural', 'darkbrown'), at=(.17, -.16, .105), rot=(0,90,0), mirror=True)
leg = t.add(tube([(.10,-.14,.30), (.15,-.16,.11)], [.032, .032], n=2), 'natural', mirror=True)
back = t.add(ball(.05, .05, .05, 0, k=5), 'darkbrown', at=(0, .44, .20)); post = t.add(tube([(0,.42,.36), (0,.44,.21)], [.032, .032], n=2), 'natural')
JOINTS = {'Hips': (0,.05,.42), 'UpperChest': (0,-.3,.43), 'Neck': (0,-.48,.43), 'Head': (0,-.56,.43), 'LeftShoulder': (.05,0,.40), 'LeftUpperArm': (.16,0,.40), 'LeftLowerArm': (.40,0,.42), 'LeftHand': (.66,0,.44),
  'LeftUpperLeg': (.08,-.12,.30), 'LeftLowerLeg': (.13,-.14,.2), 'LeftFoot': (.17,-.16,.105), 'Tail': (0,.45,.5)}
B = {body: 'Hips', cab: 'Hips', wing: 'LeftUpperArm', fin: 'Tail', tail: 'Tail', tail+1: 'Tail', nose: 'Head', back: 'Hips', post: 'Hips'}
B.update({i: 'Head' for i in bl}); B.update({i: 'Hips' for i in (gear, gear+1, leg, leg+1)})
t.paint(main='red', sub='sky')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
red = two_tone(lambda p: p[:,2] < -.05, 'natural', 'red')
t.sakka(body, *sakka.join(red, lambda p: p[:,1]+.27+.006*np.sin(p[:,2]*20), lambda p: p[:,2], (.02, .125), lambda p: p[:,0] > .03, w=.042))       # 左の鼻先寄り
t.sakka(wing, *sakka.leave('red', sakka.end(0, .43, -1))); t.sakka(fin, 'natural')
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='plane', hard=True, joints=JOINTS, bind=B)
