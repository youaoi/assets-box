# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 乗り物の例: バス。直線の物はぽってりレベル2で裾だけ少し広げる。目なし。窓は塗り分け、車輪はろくろ挽き
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('bus')
def paint(p):
    x, y, z = p.T; c = np.where((z < -.10)[:, None], color('natural'), color('yellow'))
    side = (np.abs(x) > .26) & (np.abs(z-.13) < .10) & (np.abs((y+.02+.115) % .23-.115) < .085) & (np.abs(y+.02) < .345)
    front = (np.abs(y) > .43) & (np.abs(z-.13) < .11) & (np.abs(x) < .21)
    return np.where((side | front)[:, None], color('blue'), c)
body = t.add(pottari(rbox(.66, 1.0, .70, .07, 4), 2), paint, at=(0, 0, .50), grain='y')
wheel = [(0,-.06), (.13,-.06), (.165,-.035), (.165,.035), (.13,.06), (0,.06)]
hub = [(0,-.02), (.065,-.02), (.075,0), (.065,.02), (0,.02)]
W = {}
for y, b in ((-.29, 'LeftHand'), (.29, 'LeftFoot')):
    rear = t.add(lathe(wheel, 24, 2), 'darkbrown', at=(.345, y, .165), rot=(0, 90, 0), mirror=True, grain='x'); W[rear] = b
    W[t.add(lathe(hub, 16, 2), 'natural', at=(.405, y, .165), rot=(0, 90, 0), mirror=True, grain='x')] = b
lamp = t.add(rbox(.13, .04, .09, .018), 'natural', at=(.22, -.525, .30), mirror=True, grain='x')
JOINTS = {'Hips': (0,.31,.17), 'Spine': (0,.31,.20), 'Chest': (0,.10,.30), 'UpperChest': (0,-.10,.36), 'Neck': (0,-.05,.45), 'Head': (0,.10,.50),
  'LeftShoulder': (.10,-.31,.30), 'LeftUpperArm': (.18,-.31,.26), 'LeftLowerArm': (.25,-.31,.21), 'LeftHand': (.345,-.29,.165),
  'LeftUpperLeg': (.10,.31,.26), 'LeftLowerLeg': (.20,.31,.21), 'LeftFoot': (.31,.31,.165)}
t.paint(main='yellow', sub='blue')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
def body2(p): q = paint(p); z = p[:,2]+sakka.wob(p[:,0]+p[:,1], 5, .014, 7); return np.where((np.abs(p[:,2]+.10) < .03)[:, None], np.where((z < -.10)[:, None], color('natural'), color('yellow')), q)
t.sakka(body, *sakka.join(body2, lambda p: p[:,1]-.095+.005*np.sin(p[:,2]*16), lambda p: p[:,2], (-.03, .285), lambda p: p[:,0] > .25, w=.052))       # 左側面。窓の間を通す
t.sakka(rear, 'natural', wear=.15, only=True)       # 左の後輪だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='car', hard=True, joints=JOINTS, bind={**W, body: 'Spine', lamp: 'Spine', lamp+1: 'Spine'})
