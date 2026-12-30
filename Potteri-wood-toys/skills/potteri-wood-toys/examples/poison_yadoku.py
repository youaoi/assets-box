# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ヤドクガエル: 骨タイプ quad。顔レベル3、体レベル5。青い体に黒いぶち、上に飛び出た目、大きい後ろ足、指先の丸い足
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_yadoku')
B, K = C(92,134,178), C(58,64,82)
def spots(L, ax):
    """ぶち: L は (x, y, z, 半径)。ax は部品の半径。向きだけで決める"""
    A = np.array(ax)
    def f(p):
        q = p/A; q = q/np.linalg.norm(q, axis=1)[:, None]; d = np.zeros(len(p), bool); w = (noise(q*2.6+3, 4)-.5)*.16
        for x, y, z, r in L: c = np.array([x, y, z], float); d |= np.linalg.norm(q-c/np.linalg.norm(c), axis=1)+w < r
        return d
    return f
S1 = [(.1,.5,1,.30), (-.75,.35,.75,.26), (.85,.05,.65,.26), (.7,.9,.3,.27), (-.6,1,.25,.24), (0,1,.0,.22), (-.95,-.15,.3,.2)]
S2 = [(.12,-.05,1,.27), (-.62,.4,.7,.24), (.75,.5,.6,.25), (.95,-.05,.1,.17), (-.95,.05,.05,.2), (0,1,.15,.3)]
body = t.add(ball(.27, .315, .225, 5, k=6), two_tone(spots(S1, (.27,.315,.225)), K, B), at=(0, .15, .27), grain='y', wear=.15)
headc = two_tone(spots(S2, (.37,.30,.225)), K, B)
head = t.add(ball(.37, .30, .225, 3, n=2.2, k=7), headc, at=(0, -.15, .455), grain='x', wear=.15)
bump = t.add(ball(.108, .105, .105, 0, k=3), B, at=(.205, -.17, .655), mirror=True, wear=.15)
t.eye(bump, .215, .665, .046, y=-.17, d=(.28, -1, .05))
for k in t.eye_on:       # 三角形を減らすと体の面が少し動くので、目を前へわずかに出して、ふちが埋まらないようにする
    for v in t.parts[k][0].data.vertices: v.co.y -= .004
thigh = t.add(ball(.105, .175, .135, 0, n=2.2, k=4), two_tone(spots([(1,.2,.4,.36), (.8,-.9,.1,.26)], (.105,.175,.135)), K, B), at=(.275, .235, .175), rot=(14, 0, -14), mirror=True, grain='y', wear=.15)
foot = t.add(ball(.10, .125, .052, 0, n=2.6, k=3, seat=.06), K, at=(.325, .06, .05), rot=(0, 0, 14), mirror=True, grain='y', wear=.15)
fore = t.add(tube([(.20,-.10,.28), (.245,-.17,.17), (.235,-.20,.07)], [.07, .062, .062], seg=8, n=1), B, mirror=True, wear=.15)
hand = t.add(ball(.10, .095, .048, 0, n=2.6, k=3, seat=.06), K, at=(.24, -.23, .046), mirror=True, wear=.15)
JOINTS = {'Hips': (0,.30,.24), 'Spine': (0,.26,.24), 'Chest': (0,.12,.28), 'UpperChest': (0,.02,.32), 'Neck': (0,-.01,.34), 'Head': (0,-.03,.37),
  'LeftShoulder': (.12,-.06,.30), 'LeftUpperArm': (.20,-.11,.27), 'LeftLowerArm': (.245,-.17,.17), 'LeftHand': (.24,-.21,.05),
  'LeftUpperLeg': (.24,.28,.22), 'LeftLowerLeg': (.28,.22,.13), 'LeftFoot': (.32,.10,.05)}
t.paint(main=B, sub=K)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
A2 = math.radians(50); PH = lambda p: np.arctan2(p[:,2], p[:,1])       # 顔の左の頬に縦、背中のまんなかを上から後ろへ
t.sakka(head, *sakka.join(headc, lambda p: p[:,0]*math.cos(A2)+p[:,1]*math.sin(A2)+.008*np.sin(p[:,2]*16), lambda p: p[:,2], (-.075, .055), lambda p: p[:,0]*math.sin(A2)-p[:,1]*math.cos(A2) > .05, w=.05))
t.sakka(body, *sakka.join(two_tone(spots([S1[k] for k in (1,2,3,4,6)], (.27,.315,.225)), K, B), lambda p: p[:,0]+.008*np.sin(p[:,2]*16), lambda p: PH(p)*.27, (.08, .25), lambda p: (p[:,1] > .0) & (p[:,2] > -.12), w=.05))
for i, z in ((foot, -.024), (hand, -.022)): t.sakka(i, *sakka.leave(K, sakka.end(2, z)))
t.sakka(bump+1, 'natural')       # 右の目のこぶだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, amp=dict(head=.7, body=.7, leg=.5), bind={body: 'Spine', thigh: 'LeftUpperLeg', foot: 'LeftUpperLeg', fore: 'LeftUpperArm', hand: 'LeftUpperArm'})
