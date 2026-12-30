# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# セアカゴケグモ: 骨タイプ quad（足8本。前の2対が前足、後ろの2対が後ろ足の骨）。頭レベル3、おなかレベル3。大きな丸いおなかに赤い背中の模様、目は大小4つ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_kumo')
K, R = C(98,86,100), C(206,84,70)
mark = lambda p: (p[:,2] > -.02) & (p[:,1] > -.22) & (np.abs(p[:,0]) < .055+.075*np.cos((p[:,1]+p[:,2]*-.55+.02)*15)**2*(p[:,2] > .0))
ab = t.add(ball(.345, .345, .325, 3, k=8), two_tone(mark, R, K), at=(0, .24, .47), grain='x', wear=.15)
head = t.add(ball(.30, .25, .225, 3, n=2.15, k=6), two_tone(lambda p: (p[:,1] < -.05) & ((p[:,0]/.225)**2+((p[:,2]+.02)/.135)**2 < 1), 'natural', K), at=(0, -.20, .36), grain='x', wear=.15)
E1 = t.eye(head, .125, .335, .040); E2 = t.eye(head, .062, .418, .021)
for k in t.eye_on:       # 三角形を減らすと体の面が少し動くので、目を前へわずかに出して、ふちが埋まらないようにする
    for v in t.parts[k][0].data.vertices: v.co.y -= .004
legs = []; bind = {ab: 'Spine'}
def leg(a, r1, h, r2, y0):
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a)); q = lambda r, z: (.10+r*s, y0+r*c, z); return tube([q(.06,.30), q(r1,h), q(r2*.93,.20), q(r2,.035)], [.056, .058, .054, .048], seg=6, n=1)
for a, r1, h, r2, y0, b in ((38, .30, .47, .44, -.14, 'LeftUpperArm'), (72, .27, .49, .42, -.10, 'LeftUpperArm'), (104, .27, .49, .42, -.04, 'LeftUpperLeg'), (136, .32, .47, .46, .02, 'LeftUpperLeg')):
    l = t.add(leg(a, r1, h, r2, y0), K, mirror=True, wear=.15); legs.append(l); bind[l] = b
JOINTS = {'Hips': (0,.20,.32), 'Spine': (0,.10,.32), 'Chest': (0,.02,.32), 'UpperChest': (0,-.04,.32), 'Neck': (0,-.06,.32), 'Head': (0,-.08,.32),
  'LeftShoulder': (.08,-.12,.32), 'LeftUpperArm': (.14,-.13,.32), 'LeftLowerArm': (.32,-.26,.30), 'LeftHand': (.42,-.36,.04),
  'LeftUpperLeg': (.14,.0,.32), 'LeftLowerLeg': (.32,.08,.30), 'LeftFoot': (.42,.2,.04)}
t.paint(main=K, sub=R)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(ab, *sakka.join(two_tone(mark, R, K), lambda p: p[:,1]+.03+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.02, .16), lambda p: p[:,0] > .12, w=.052))       # おなかの左
for l in legs: t.sakka(l, *sakka.leave(K, sakka.end(2, .075)))
t.sakka(legs[2]+1, 'natural')       # 右の足を1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind=bind, amp=dict(head=.6, body=.5, leg=.4))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'poison_kumo'], check=True)
