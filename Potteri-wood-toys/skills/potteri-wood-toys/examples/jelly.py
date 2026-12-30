# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# クラゲ: 骨タイプ jelly。かさ1つと足8本。前の足は腕の骨、後ろの足は足の骨
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('jelly')
cap = t.add(ball(.46, .44, .34, 3, n=2.2, k=12, seat=.22), 'sky', at=(0, 0, .66), grain='x')
t.eye(cap, .13, .62, .032)
bind = {cap: 'UpperChest'}; legs = []
for a, b in ((22, 'LeftUpperArm'), (67, 'LeftUpperArm'), (113, 'LeftUpperLeg'), (158, 'LeftUpperLeg')):      # 正面から左まわりの角度
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
    leg = t.add(tube([(.17*s, .17*c, .52), (.22*s, .22*c, .30), (.27*s, .27*c, .07)], [.055, .062, .070]), 'natural' if a == 22 else 'slate', mirror=True)
    bind[leg] = b; legs.append(leg)
JOINTS = {'Hips': (0,0,.42), 'UpperChest': (0,0,.6), 'Head': (0,0,.8), 'LeftShoulder': (.1,-.1,.5), 'LeftUpperArm': (.13,-.13,.5), 'LeftLowerArm': (.17,-.17,.25), 'LeftHand': (.19,-.19,.03),
  'LeftUpperLeg': (.13,.13,.5), 'LeftLowerLeg': (.17,.17,.25), 'LeftFoot': (.19,.19,.03)}
t.paint(main='sky', sub='slate')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
AZ = math.radians(62); LN = sakka.end(2, -.125, a=.016, f=5)
t.sakka(cap, *sakka.join('sky', lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*10), lambda p: p[:,2], (.0, .15), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, line=LN))
for i in legs[1:]: t.sakka(i, *sakka.leave('slate', sakka.end(2, .06)))
t.sakka(legs[2], 'natural', only=True)       # 左の足を1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='jelly', joints=JOINTS, bind=bind)
