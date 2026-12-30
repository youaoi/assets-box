# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ドラゴン。顔レベル3、体レベル5。骨タイプ stand。大きい頭、丸めた角2本、背中の小さい翼、上がったしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('dragon'); R, O = 'red', 'yellow'
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.165)**2+((p[:,2]+.03)/.185)**2 < 1)       # お腹の白木
tummy = two_tone(OV, 'natural', R)
def crisp(i):
    """薄い板は面ごとに陰影を付ける。なめらかにすると、縁だけ黒ずむ"""
    for q in t.parts[i:]: me = q[0].data; me.polygons.foreach_set('use_smooth', [False]*len(me.polygons)); me.update()
    return i
body = t.add(ball(.27, .25, .25, 5, k=5), tummy, at=(0, 0, .325), grain='x', wear=.15)
head = t.add(ball(.35, .315, .265, 3, n=2.25, k=7), R, at=(0, -.03, .745), grain='x', wear=.15)
snout = t.add(ball(.185, .125, .105, 0, n=2.4, k=4), R, at=(0, -.315, .665), grain='x', wear=.15)
t.eye(snout, .072, .702, .016)       # 鼻の穴（裏の面のない浅い点）
t.eye(head, .205, .735, .032)
horn = t.add(tube([(.17, .0, .93), (.215, .04, 1.05), (.225, .115, 1.14)], [.070, .058, .040], seg=9, n=2), 'natural', mirror=True, grain='z', wear=.15)
W = [(0, -.10), (.01, .08), (.09, .24), (.25, .33), (.41, .29), (.47, .17), (.45, .05), (.36, .035), (.31, -.055), (.21, -.045), (.12, -.13)]
wing = crisp(t.add(plate(W, .085, .022, n=1, seg=1), O, at=(.12, .235, .42), rot=(0, 0, 18), mirror=True, grain='x', wear=.15))
crest = [t.add(ball(.034, .075, .07, 0, n=2.2, k=2), O, at=(0, y, z), rot=(a, 0, 0), grain='z', wear=.15) for y, z, a in ((-.05, 1.005, 0), (.135, .955, -30), (.262, .83, -60))]
arm = t.add(ball(.070, .078, .125, 0, n=2.3, k=3), R, at=(.275, -.085, .385), rot=(-22, -26, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.115, .15, .088, 0, n=2.7, k=3, seat=.06), R, at=(.15, -.07, .085), mirror=True, grain='y', wear=.15)
tail = t.add(tube([(0, .17, .20), (0, .34, .13), (0, .52, .16), (0, .63, .27)], [.12, .098, .075, .05], seg=9, n=2), R, grain='z', wear=.15)
tip = t.add(ball(.082, .082, .105, 4, n=2.1, k=3), O, at=(0, .655, .35), rot=(-18, 0, 0), grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.33), 'UpperChest': (0,0,.42), 'Neck': (0,0,.49), 'Head': (0,0,.52),
  'LeftShoulder': (.11,-.05,.47), 'LeftUpperArm': (.232,-.06,.47), 'LeftLowerArm': (.275,-.085,.385), 'LeftHand': (.32,-.11,.30),
  'LeftUpperLeg': (.15,0,.17), 'LeftLowerLeg': (.15,0,.10), 'LeftFoot': (.15,0,.05), 'Tail': (0,.19,.20)}
t.paint(main=R, sub=O)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.04,), OV, w=.062, key=O))
t.sakka(head, *sakka.join(R, lambda p: p[:,0]-.14+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.10), lambda p: p[:,1] > .02, w=.06))       # 後頭部（たてがみの左）
t.sakka(snout, mark=sakka.brush())
t.sakka(arm, *sakka.leave(R, sakka.end(2, -.05, seed=6))); t.sakka(leg, *sakka.leave(R, sakka.end(2, -.022, seed=4)))
t.sakka(wing, *sakka.leave(O, sakka.end(0, .355, -1, seed=3))); t.sakka(tail, mark=sakka.brush())
t.sakka(tip, 'natural')       # しっぽの先だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS,
        bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', wing: 'UpperChest', wing+1: 'UpperChest', tail: 'Tail', tip: 'Tail'})
