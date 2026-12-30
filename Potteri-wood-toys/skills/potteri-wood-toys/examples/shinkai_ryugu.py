# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# リュウグウノツカイ: 骨タイプ stand。とぐろを巻いた銀の長い体、赤い冠と背びれ、胸の長いひれ＝腕
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka, potteri
t = Toy('shinkai_ryugu'); B, R = 'sky', 'red'
A = np.radians(np.linspace(-100, 470, 17)); U = np.linspace(0, 1, 17); RT = np.linspace(.055, .125, 17)       # 2重のとぐろ
coil = [((.345-.115*u)*math.cos(a), (.33-.11*u)*math.sin(a), r+.20*potteri._ease(min(1, max(0, (u-.42)/.45)))) for a, u, r in zip(A, U, RT)]
SP = lambda p: np.hypot((p[:,0]+p[:,1]*.6) % .16-.08, (p[:,2]+p[:,1]*.5) % .15-.075) < .019       # 点々もよう
tail = t.add(tube(coil, RT, seg=8, n=1), two_tone(SP, 'slate', B), grain='x', wear=.15)
P = [coil[-2], coil[-1], (-.14,.14,.42), (-.06,.17,.54), (.03,.13,.66), (.02,.04,.77), (0,-.02,.86)]
body = t.add(tube(P, [.118, .125, .138, .140, .138, .136, .136], seg=10, n=2), two_tone(SP, 'slate', B), grain='z', wear=.15)
mane = t.add(tube([(x, y+.125, z+.05) for x, y, z in P[2:6]]+[(0,.13,.99)], [.05, .062, .066, .066, .055], seg=7, n=2), R, grain='z', wear=.15)
head = t.add(ball(.225, .25, .205, 3, n=2.3, k=6), B, at=(0, -.09, .90), grain='x', wear=.15)
chin = t.add(ball(.092, .070, .052, 0, n=2.3, k=3), C(208,214,214), at=(0, -.305, .800), grain='x', wear=.15)
t.eye(head, .140, .905, .046)
crest = [t.add(tube([(0,y0,1.06), (0,y0+.02+d*.3,1.06+h*.6), (0,y0+d,1.06+h)], [.044, .038, .058], seg=7, n=2), R, wear=.15) for y0, d, h in ((-.17,-.05,.19), (-.08,.10,.30), (.02,.23,.21))]
fin = t.add(tube([(.10,-.03,.68), (.23,-.13,.60), (.27,-.17,.45)], [.036, .034, .066], seg=7, n=2), R, mirror=True, wear=.15)
JOINTS = {'Hips': (0,.05,.20), 'Spine': (-.12,.14,.38), 'Chest': (-.08,.16,.50), 'UpperChest': (.02,.13,.63), 'Neck': (.02,.05,.74), 'Head': (0,.0,.79),
  'LeftShoulder': (.05,.0,.68), 'LeftUpperArm': (.10,-.03,.68), 'LeftLowerArm': (.23,-.13,.60), 'LeftHand': (.27,-.17,.45)}
t.paint(main=[B, C(208,214,214), 'slate'], sub=R)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
dots = two_tone(SP, 'slate', B)
t.sakka(tail, *sakka.leave(dots, sakka.end(2, .045))); t.sakka(body, dots, sakka.brush())
t.sakka(head, *sakka.join(B, lambda p: p[:,1]-.075+.007*np.sin(p[:,2]*16), lambda p: p[:,2], (.07, -.05), lambda p: p[:,0] > .02, w=.046))       # 頭の左
t.sakka(fin, *sakka.leave(R, sakka.end(2, .455))); t.sakka(mane, mark=sakka.brush())
t.sakka(crest[2], 'natural')       # 冠のうしろの1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={tail: 'Hips', body: 'spine', mane: 'spine', fin: 'LeftUpperArm'}, amp=dict(arm=.6, body=.7))
if __name__ == '__main__' and not FAST:       # とぐろの上の段と下の段で重なる絵を分け、塗り直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shinkai_ryugu_kasanari.py'), sys.argv[1] if len(sys.argv) > 1 else 'out'], check=True)
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯（隠れた所の影）を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'shinkai_ryugu'], check=True)
