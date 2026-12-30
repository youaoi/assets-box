# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# デメニギス: 骨タイプ fish。レベル3。透きとおる頭を淡い水色の丸で表し、上を向いた緑の筒の目を立てる
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('shinkai_demenigisu'); B, G, IC = 'teal', C(128, 160, 122), C(196, 210, 214)
body = t.add(ball(.285, .40, .285, 3, n=2.15, k=7, seat=.05), two_tone(lambda p: p[:,2] < -.10, 'natural', 'darkbrown'), at=(0, .06, .285), grain='y', wear=.15)
dome = t.add(ball(.300, .30, .235, 0, n=2.1, k=7), IC, at=(0, -.12, .47), grain='x', wear=.15)
can = t.add(lathe([(.001,0), (.098,0), (.100,.20), (.092,.235), (.001,.235)], seg=16, n=1), G, at=(.130, -.13, .59), rot=(46, 8, 0), mirror=True, wear=.3)
t.eye(can, .153, .753, .070, y=-.299, d=(.14, -.71, .69))
snout = t.add(ball(.105, .075, .055, 0, n=2.2, k=3), B, at=(0, -.345, .215), grain='x', wear=.15)
heart = [(0,-.055), (.08,.05), (.16,.165), (.25,.19), (.30,.12), (.255,0), (.30,-.12), (.25,-.19), (.16,-.165), (.08,-.05)]
tl = t.add(plate(heart, .10, .028, n=2, seg=1), B, at=(0, .40, .32), rot=(0, -12, 90), grain='x', wear=.4)
fin = t.add(plate([(-.03,.05), (.10,.10), (.24,.07), (.27,-.03), (.18,-.10), (.03,-.08), (-.03,-.04)], .085, .024, n=2, seg=1), B, at=(.245, .02, .22), rot=(-58, 24, -14), mirror=True, grain='x', wear=.4)
JOINTS = {'Hips': (0,.16,.29), 'Spine': (0,.08,.29), 'Head': (0,-.10,.35), 'LeftShoulder': (.14,.02,.24), 'LeftUpperArm': (.24,.02,.23), 'LeftLowerArm': (.33,.02,.19), 'LeftHand': (.44,.02,.15), 'Tail': (0,.42,.32)}
t.paint(main=IC, sub=B)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
skin = two_tone(lambda p: p[:,2] < -.10, 'natural', 'darkbrown')
t.sakka(body, *sakka.join(skin, lambda p: p[:,1]-.13+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.045,), lambda p: (p[:,0] > .03) & (p[:,2] > -.10), w=.050))      # 左の脇腹
t.sakka(dome, *sakka.join(IC, lambda p: p[:,0]+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.10,), lambda p: p[:,1] > .0, w=.055, key=B))      # 後頭部
t.sakka(can, *sakka.leave(G, sakka.end(2, .195, -1))); t.sakka(tl, *sakka.leave(B, sakka.end(0, .225, -1))); t.sakka(fin+1, mark=sakka.brush())
t.sakka(fin, 'natural', only=True)       # 左の胸びれだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='fish', joints=JOINTS, bind={body: 'Hips', tl: 'Tail', fin: 'LeftUpperArm'}, amp=dict(head=.5))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯（隠れた所の影）を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'shinkai_demenigisu'], check=True)
