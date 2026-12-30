# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# サソリ: 骨タイプ stand（はさみ＝腕、足6本は床、しっぽは Tail）。頭レベル3、体レベル5。頭の上まで反り返った玉つなぎのしっぽ、橙の毒針、丸いはさみ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_sasori')
P, Y = C(152,114,146), C(226,142,64)
body = t.add(ball(.27, .30, .185, 5, k=5), P, at=(0, .17, .235), grain='y', wear=.15)
head = t.add(ball(.34, .28, .225, 3, n=2.2, k=6), P, at=(0, -.12, .335), grain='x', wear=.15)
t.eye(head, .17, .33, .038)
for k in t.eye_on:       # 三角形を減らすと体の面が少し動くので、目を前へわずかに出して、ふちが埋まらないようにする
    for v in t.parts[k][0].data.vertices: v.co.y -= .004
tail = []
for y, z, r in ((.48,.31,.135), (.60,.50,.125), (.56,.70,.115)): tail.append(t.add(ball(r, r, r*.94, 0, k=3), P, at=(0, y, z), grain='x', wear=.15))
bulb = t.add(ball(.118, .125, .112, 0, k=4), Y, at=(0, .41, .855), grain='y', wear=.15); tail.append(bulb)
st = t.add(tube([(0,.33,.88), (0,.22,.875), (0,.15,.80)], [.07, .052, .028], seg=8, n=1), Y, wear=.15); tail.append(st)
armp = t.add(tube([(.25,-.16,.28), (.40,-.24,.27), (.43,-.33,.31)], [.06, .062, .062], seg=8, n=1), P, mirror=True, wear=.15)
CL = [(-.05,-.11), (-.125,-.03), (-.14,.08), (-.10,.185), (-.03,.225), (-.03,.13), (.005,.06), (.045,.13), (.06,.205), (.115,.15), (.13,.04), (.095,-.065), (.03,-.115)]
claw = t.add(plate(CL, .16, .038, n=1, seg=1), Y, at=(.455, -.375, .41), rot=(16, 14, 8), mirror=True, wear=.3)
bind = {body: 'Hips', armp: 'LeftUpperArm', claw: 'LeftUpperArm', **{i: 'Tail' for i in tail}}; legs = []
for y, r in ((.02, -14), (.17, 8), (.31, 32)):
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    l = t.add(tube([(.17, y, .20), (.17+.17*c, y+.17*s, .215), (.17+.235*c, y+.235*s, .055)], [.055, .056, .052], seg=6, n=1), P, mirror=True, wear=.15); legs.append(l); bind[l] = 'LeftLowerLeg'
JOINTS = {'Hips': (0,.20,.18), 'Spine': (0,.12,.21), 'Chest': (0,.06,.24), 'UpperChest': (0,.03,.27), 'Neck': (0,.02,.29), 'Head': (0,.0,.31),
  'LeftShoulder': (.16,-.10,.28), 'LeftUpperArm': (.27,-.17,.28), 'LeftLowerArm': (.40,-.25,.28), 'LeftHand': (.45,-.37,.40),
  'LeftUpperLeg': (.12,.17,.22), 'LeftLowerLeg': (.18,.17,.21), 'LeftFoot': (.40,.20,.05), 'Tail': (0,.40,.25)}
t.paint(main=P, sub=Y)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
PH = lambda p: np.arctan2(p[:,2], -p[:,1])       # 頭のてっぺんを前から後ろへ
t.sakka(head, *sakka.join(P, lambda p: p[:,0]+.008*np.sin(PH(p)*6), lambda p: PH(p)*.25, (.24, .42), lambda p: p[:,2] > .06, w=.052))
t.sakka(body, mark=sakka.brush()); t.sakka(claw, *sakka.leave(Y, sakka.end(2, .13, -1)))
for l in legs: t.sakka(l, *sakka.leave(P, sakka.end(2, .085)))
t.sakka(tail[1], 'natural')       # しっぽの玉を1つだけ白木
# 頭の上に来るしっぽが、前へ振れたときに頭へ当たるので、前へ倒す角度だけ小さくする
import motions; _drive = motions.drive
def drive(*a, **k):
    K = _drive(*a, **k); p, y, r = K['Tail']; K['Tail'] = (p*.2 if p > 0 else p*.6, y*.6, r); return K
motions.drive = drive
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind=bind, amp=dict(arm=.32, head=.55, body=.5))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'poison_sasori'], check=True)
