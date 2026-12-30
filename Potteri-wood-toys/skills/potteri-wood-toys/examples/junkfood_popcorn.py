# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 爆発アフロのポップコーン: 骨タイプ stand。顔レベル3、入れ物レベル2。はじけた粒が大きなアフロになり、しま模様の入れ物をズボンのようにはく
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_popcorn'); R, W, Y = 'red', C(246,226,184), C(240,190,96)
def cup(w, d, h, b, k, seg=2):
    bm = rbox(w, d, h, b, seg)
    for v in bm.verts: f = 1+k*v.co.z/h; v.co.x *= f; v.co.y *= f
    return bm
stripe = two_tone(lambda p: np.where(np.abs(p[:,1])/.215 > np.abs(p[:,0])/.235, np.cos(p[:,0]/(1+.30*p[:,2]/.36)*2*math.pi/.157), np.cos(p[:,1]/(1+.30*p[:,2]/.36)*2*math.pi/.143)) > 0, R, 'natural')
tub = t.add(pottari(cup(.47, .43, .36, .05, .30, 2), 2), stripe, at=(0, 0, .31), grain='x', wear=.2)
head = t.add(ball(.315, .295, .245, 3, n=2.15, k=6), W, at=(0, -.02, .64), grain='x', wear=.15)
puff = []
for i, (x, y, z, q) in enumerate(((-.27,-.04,.80,.150), (-.135,-.07,.945,.155), (.045,-.05,.985,.165), (.20,-.06,.905,.150), (.315,-.02,.755,.140), (-.02,.17,.90,.170), (-.22,.17,.76,.150), (.22,.18,.76,.155), (.0,.24,.68,.150), (-.33,.05,.64,.110), (.335,.09,.61,.105))):
    puff.append(t.add(ball(q, q*.95, q*.88, 0, k=3), (W, Y)[i in (1, 4, 6)], at=(x, y, z), rot=(i*37, i*53, 0), grain='x', wear=.15))
t.eye(head, .150, .640, .036)
arm = t.add(ball(.075, .080, .120, 0, n=2.3, k=3), W, at=(.315, -.06, .37), rot=(-10, -30, 0), mirror=True, wear=.15)
leg = t.add(ball(.110, .145, .095, 0, n=2.7, k=3, seat=.06), R, at=(.130, -.05, .090), mirror=True, grain='y', wear=.15)
J = {'Hips': (0,0,.17), 'Spine': (0,0,.22), 'Chest': (0,0,.30), 'UpperChest': (0,0,.40), 'Neck': (0,0,.46), 'Head': (0,0,.49),
  'LeftShoulder': (.14,-.03,.43), 'LeftUpperArm': (.26,-.05,.45), 'LeftLowerArm': (.315,-.06,.37), 'LeftHand': (.36,-.07,.29),
  'LeftUpperLeg': (.13,0,.17), 'LeftLowerLeg': (.13,0,.11), 'LeftFoot': (.13,0,.05)}
t.paint(main=R, sub=Y, wood=['natural', W])
t.sakka(tub, *sakka.join(lambda p: np.where(((np.abs(p[:,0]) < .085) & (p[:,1] < -.1))[:,None], color(R), stripe(p)), lambda p: p[:,0]+.006*np.sin(p[:,2]*22), lambda p: p[:,2], (-.02,), lambda p: p[:,1] < 0, w=.056))
t.sakka(leg, *sakka.leave(R, sakka.end(2, -.022, seed=4))); t.sakka(puff[4], 'natural')       # 左上の粒だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=J, amp=dict(head=.6, body=.8),
        bind={tub: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
