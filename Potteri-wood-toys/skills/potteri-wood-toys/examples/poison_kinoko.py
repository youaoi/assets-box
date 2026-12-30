# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ベニテングタケ: 骨タイプ stand。体レベル5、かさレベル3。大きな赤いかさに白木のいぼ模様。顔は柄に付き、かさが頭の骨（お辞儀で帽子のように傾く）
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_kinoko')
R, B = 'red', C(150,92,80)
body = t.add(ball(.30, .28, .29, 3, n=2.15, k=6), 'natural', at=(0, 0, .35), grain='x', wear=.15)
t.eye(body, .14, .40, .037)
for k in t.eye_on:       # 三角形を減らすと体の面が少し動くので、目を前へわずかに出して、ふちが埋まらないようにする
    for v in t.parts[k][0].data.vertices: v.co.y -= .004
DOT = [(0,-62,.115), (62,-38,.095), (-60,-34,.10), (118,-36,.10), (-122,-40,.09), (178,-38,.105), (28,-16,.062), (-26,-14,.058), (90,-12,.058), (-92,-10,.055), (150,-10,.06), (-150,-12,.055), (0,-90,.0)]
CEN = [(np.array([math.sin(math.radians(a))*math.cos(math.radians(e)), -math.cos(math.radians(a))*math.cos(math.radians(e)), -math.sin(math.radians(e))]), r) for a, e, r in DOT]
def cap_c(p, CEN=CEN):
    q = p/np.array([.50, .48, .30]); q = q/np.linalg.norm(q, axis=1)[:, None]; d = np.zeros(len(p), bool)
    for c, r in CEN: d |= np.linalg.norm(q-c, axis=1) < r*2.1
    return np.where((d | (p[:,2] < -.115))[:, None], color('natural'), color(R))
cap = t.add(ball(.50, .48, .30, 3, n=2.1, k=8, seat=.27), cap_c, at=(0, 0, .74), grain='x', wear=.15)
frill = t.add(lathe([(.20,.03), (.30,.03), (.355,-.03), (.33,-.06), (.20,-.045)], seg=12, n=1), 'natural', at=(0, 0, .255), wear=.3)
arm = t.add(ball(.062, .068, .105, 0, k=3), 'natural', at=(.315, -.05, .35), rot=(-10, -32, 0), mirror=True, wear=.15)
leg = t.add(ball(.112, .14, .08, 0, n=2.6, k=3, seat=.06), B, at=(.135, -.05, .078), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.16), 'Spine': (0,0,.22), 'Chest': (0,0,.32), 'UpperChest': (0,0,.42), 'Neck': (0,0,.54), 'Head': (0,0,.60),
  'LeftShoulder': (.12,-.02,.40), 'LeftUpperArm': (.25,-.04,.41), 'LeftLowerArm': (.29,-.05,.34), 'LeftHand': (.33,-.06,.26),
  'LeftUpperLeg': (.135,0,.16), 'LeftLowerLeg': (.135,0,.10), 'LeftFoot': (.135,0,.05)}
t.paint(main=R, sub=B)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
A2 = math.radians(25); keep = [q for q, d in zip(CEN, DOT) if d[:2] not in ((0,-62), (28,-16))]       # 継ぎ目の近くのいぼは抜く
out = lambda p: p[:,0]*math.sin(A2)-p[:,1]*math.cos(A2)
t.sakka(cap, *sakka.join(lambda p: cap_c(p, keep), lambda p: p[:,0]*math.cos(A2)+p[:,1]*math.sin(A2)+.012*np.sin(p[:,2]*16), lambda p: np.arctan2(p[:,2]/.30, out(p)/.48)*.42, (.10, .30), lambda p: (out(p) > .05) & (p[:,2] > -.10), w=.052))
t.sakka(leg, *sakka.leave(B, sakka.end(2, -.03))); t.sakka(leg+1, 'natural')       # 右の足だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={body: 'spine', frill: 'Spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'}, amp=dict(body=.6, arm=.6, head=.75))
if __name__ == '__main__' and not FAST:       # ふちに出る暗い焼きむらを直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dokuhaka_naosu.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'poison_kinoko'], check=True)
