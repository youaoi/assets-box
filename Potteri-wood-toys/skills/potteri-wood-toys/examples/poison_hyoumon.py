# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ヒョウモンダコ: 骨タイプ jelly。頭レベル3。黄色い体に青い輪の模様、先がくるりと上がった足8本
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_hyoumon')
Y, B = 'yellow', C(74,116,168)
RG = [(62,48,.20), (-58,52,.20), (0,72,.17), (118,38,.22), (-122,36,.22), (178,30,.24), (180,75,.15), (88,2,.17), (-88,4,.17), (150,-12,.16), (-150,-10,.16), (0,30,.15)]
CEN = [(np.array([math.sin(math.radians(a))*math.cos(math.radians(e)), -math.cos(math.radians(a))*math.cos(math.radians(e)), math.sin(math.radians(e))]), r) for a, e, r in RG]
def rings(p, CEN=CEN):
    q = p/np.array([.37, .365, .37]); q = q/np.linalg.norm(q, axis=1)[:, None]; d = np.zeros(len(p), bool)
    for c, r in CEN: d |= np.abs(np.linalg.norm(q-c, axis=1)-r) < .058
    return np.where(d[:, None], B, color(Y))
cap = t.add(ball(.37, .365, .37, 3, n=2.1, k=6, seat=.1), rings, at=(0, .02, .60), grain='x', wear=.15)
t.eye(cap, .165, .50, .036)
bind = {cap: 'UpperChest'}; legs = []
def arm_c(p): return two_tone(lambda p: np.abs((np.hypot(p[:,0], p[:,1])-.27)) < .024, B, Y)(p)
for a, b in ((22, 'LeftUpperArm'), (67, 'LeftUpperArm'), (113, 'LeftUpperLeg'), (158, 'LeftUpperLeg')):
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a)); at = lambda r, z: (r*s, r*c, z)
    leg = t.add(tube([at(.13,.34), at(.265,.135), at(.415,.075), at(.50,.18)], [.092, .086, .072, .054], seg=6, n=1), arm_c, mirror=True, wear=.15); bind[leg] = b; legs.append(leg)
JOINTS = {'Hips': (0,0,.30), 'UpperChest': (0,0,.38), 'Head': (0,0,.7), 'LeftShoulder': (.06,-.06,.33), 'LeftUpperArm': (.10,-.10,.33), 'LeftLowerArm': (.2,-.2,.12), 'LeftHand': (.32,-.32,.06),
  'LeftUpperLeg': (.10,.10,.33), 'LeftLowerLeg': (.2,.2,.12), 'LeftFoot': (.32,.32,.06)}
t.paint(main=Y, sub=B)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
A2 = math.radians(68); keep = [q for q, r in zip(CEN, RG) if r[:2] not in ((62,48), (88,2))]       # 継ぎ目の近くの輪は抜く
t.sakka(cap, *sakka.join(lambda p: rings(p, keep), lambda p: p[:,0]*math.cos(A2)+p[:,1]*math.sin(A2)+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (-.04, .13), lambda p: p[:,0]*math.sin(A2)-p[:,1]*math.cos(A2) > .05, w=.052))
for l in legs: t.sakka(l, *sakka.leave(arm_c, lambda p: .425-np.hypot(p[:,0], p[:,1])-sakka.wob(p[:,2], 5, .012, 9)))
t.sakka(legs[1], 'natural', only=True)       # 左の足を1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='jelly', joints=JOINTS, bind=bind)
