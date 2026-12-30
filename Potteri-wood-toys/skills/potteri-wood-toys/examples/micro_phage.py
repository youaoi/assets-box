# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# バクテリオファージ: 六角の頭（顔）、しま模様の筒、六本の折れた足。骨タイプ jelly（足＝腕と足の骨）。硬い殻なのでレベル0
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_phage'); INK = C(92,104,118)
cap = lathe([(.15,-.30), (.345,-.17), (.345,.17), (.15,.30)], seg=6, n=1)       # 六角形の頭。正面が平らな面になる
bmesh.ops.bevel(cap, geom=cap.edges[:], offset=.030, segments=2, profile=.5, affect='EDGES')
head = t.add(cap, 'blue', at=(0, 0, .80), grain='x', wear=.35)
t.eye(head, .098, .775, .034)
ribs = lambda p: np.where((np.floor((p[:,2]+.2)/.052) % 2 == 0)[:, None], color('natural'), color('yellow'))
neck = t.add(lathe([(.10,.10), (.185,.11), (.185,.165), (.10,.19)], seg=12, n=1), 'yellow', at=(0, 0, .345), grain='x', wear=.2)       # えり
tube_ = t.add(lathe([(.10,-.145), (.128,-.13), (.128,.14), (.10,.15)], seg=12, n=1), ribs, at=(0, 0, .345), grain='x', wear=.15)
base = t.add(lathe([(.11,-.045), (.185,-.03), (.185,.03), (.11,.045)], seg=6, n=1), 'blue', at=(0, 0, .215), grain='x', wear=.3)
bind = {head: 'Head', neck: 'UpperChest', tube_: 'UpperChest', base: 'Hips'}; legs = []
for a, b in ((32, 'LeftUpperArm'), (90, 'LeftUpperLeg'), (148, 'LeftUpperLeg')):
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
    l = t.add(tube([(.13*s, .13*c, .215), (.335*s, .335*c, .40), (.455*s, .455*c, .055)], [.058, .062, .064], seg=7, n=1), 'yellow', mirror=True, wear=.2)
    bind[l] = b; legs.append(l)
JOINTS = {'Hips': (0,0,.20), 'UpperChest': (0,0,.27), 'Neck': (0,0,.47), 'Head': (0,0,.50), 'LeftShoulder': (.05,-.08,.215), 'LeftUpperArm': (.07,-.11,.215), 'LeftLowerArm': (.18,-.28,.39), 'LeftHand': (.24,-.385,.05),
  'LeftUpperLeg': (.12,.05,.215), 'LeftLowerLeg': (.26,.12,.39), 'LeftFoot': (.36,.18,.05)}
t.paint(main='blue', sub='yellow')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(head, *sakka.join('blue', lambda p: p[:,0]-.255+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.075, -.075), lambda p: p[:,1] < .02, w=.050))       # 左前の面
for l in legs: t.sakka(l, *sakka.leave('yellow', sakka.end(2, .105)))
t.sakka(neck, mark=sakka.brush()); t.sakka(base, mark=sakka.brush()); t.sakka(legs[1], 'natural', only=True)       # 左の足を1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400,  bones='jelly', joints=JOINTS, bind=bind, hard=True, amp=dict(head=.5, body=.7))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'micro_phage'], check=True)
