# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# カニ: 骨タイプ stand（はさみ＝腕、足6本は床、目の柄＝頭）。体レベル5。横長の甲羅1つ、大きいはさみ、飛び出した目。首がないのでまっすぐ立つ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('crab')
belly = two_tone(lambda p: p[:,2] < -.085-.02*np.abs(p[:,0]), 'natural', 'red')
body = t.add(ball(.40, .32, .27, 3, n=2.2, k=6), belly, at=(0, .03, .345), grain='x', wear=.15)
stalk = t.add(tube([(.13,-.08,.54), (.14,-.10,.65)], [.058, .055], seg=8, n=1), 'red', mirror=True, wear=.15)
knob = t.add(ball(.092, .090, .092, 0, k=3), 'red', at=(.145, -.115, .715), mirror=True, wear=.15)
t.eye(knob, .145, .715, .036)
armp = t.add(tube([(.31,-.12,.36), (.40,-.21,.36), (.45,-.25,.43)], [.066, .066, .064], seg=8, n=1), 'red', mirror=True, wear=.15)
CL = [(-.06,-.10), (-.135,.0), (-.13,.12), (-.075,.215), (-.015,.24), (-.035,.13), (.005,.03), (.055,.09), (.085,.19), (.135,.15), (.14,.05), (.10,-.06), (.03,-.115)]
claw = t.add(plate([(x*1.12, z*1.1) for x, z in CL], .17, .04, n=1, seg=1), 'red', at=(.505, -.27, .47), rot=(8, 24, 10), mirror=True, wear=.3)
bind = {body: 'Chest', armp: 'LeftUpperArm', claw: 'LeftUpperArm'}; legs = []
for y, r in ((-.10, -22), (.06, 4), (.22, 30)):
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    l = t.add(tube([(.25, y, .24), (.25+.17*c, y+.17*s, .205), (.25+.205*c, y+.205*s, .06)], [.064, .066, .060], seg=8, n=1), 'deeporange', mirror=True, wear=.15); legs.append(l); bind[l] = 'LeftLowerLeg'
JOINTS = {'Hips': (0,.03,.20), 'Spine': (0,.03,.25), 'Chest': (0,.03,.30), 'UpperChest': (0,.0,.42), 'Neck': (0,-.05,.50), 'Head': (0,-.08,.53),
  'LeftShoulder': (.20,-.05,.36), 'LeftUpperArm': (.33,-.10,.36), 'LeftLowerArm': (.46,-.21,.38), 'LeftHand': (.53,-.27,.50),
  'LeftUpperLeg': (.15,.05,.28), 'LeftLowerLeg': (.24,.06,.26), 'LeftFoot': (.46,.07,.05)}
t.paint(main='red', sub='deeporange')
# 作家性版（_sakka）
AZ = math.radians(62)
t.sakka(body, *sakka.join(belly, lambda p: p[:,0]+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.01, .12), lambda p: (p[:,1] < .05) & (p[:,2] > -.08), w=.052))
t.sakka(claw, *sakka.leave('red', sakka.end(2, .15, -1)))
for l in legs: t.sakka(l, *sakka.leave('deeporange', sakka.end(2, .085)))
t.sakka(stalk+1, 'natural')       # 右の目の柄だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind=bind, amp=dict(arm=.32, head=.6, body=.9, kubi=0))
