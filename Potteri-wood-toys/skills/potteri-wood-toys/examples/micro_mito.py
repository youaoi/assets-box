# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ミトコンドリア: 骨タイプ stand。体レベル2。エネルギー工場なので、力こぶのポーズ。お腹の窓に、ひだひだの内側が見える。首がないのでまっすぐ
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_mito'); O, D = 'orange', C(178,106,46)
def coat(p):
    c = color(O)+0*p; x, z = p[:,0], p[:,2]+.115; fr = p[:,1] < 0
    q = lambda a, b: fr & ((np.abs(x)/a)**2.6+(np.abs(z)/b)**2.6 < 1)
    c[q(.235, .215)] = color('natural'); i = q(.205, .185); c[i] = color(D)
    for k, zz in enumerate((.115, .038, -.038, -.115)):       # 左右から交互に伸びるひだ
        s = 1 if k % 2 else -1; d = np.hypot(np.maximum(-(s*x+.085), 0), z-zz-.006*np.sin(x*22)); c[i & (d < .021)] = color('natural')
    return c
body = t.add(ball(.325, .285, .420, 2, n=2.5, k=7), coat, at=(0, 0, .52), grain='x', wear=.15)
t.eye(body, .150, .745, .035)
upper = t.add(tube([(.27,-.02,.55), (.44,-.03,.555)], [.070, .078], seg=8, n=1), O, mirror=True, wear=.15)
bicep = t.add(ball(.100, .095, .092, 0, k=3), O, at=(.405, -.03, .605), mirror=True, grain='x', wear=.15)       # 力こぶ
fore = t.add(tube([(.475,-.03,.565), (.490,-.05,.70), (.462,-.06,.80)], [.080, .074, .092], seg=8, n=1), O, mirror=True, wear=.15)
foot = t.add(ball(.120, .155, .085, 0, n=2.5, k=3, seat=.08), D, at=(.155, -.05, .078), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.16), 'Spine': (0,0,.24), 'Chest': (0,0,.36), 'UpperChest': (0,0,.50), 'Neck': (0,0,.62), 'Head': (0,0,.66),
  'LeftShoulder': (.15,-.01,.55), 'LeftUpperArm': (.29,-.02,.55), 'LeftLowerArm': (.475,-.03,.565), 'LeftHand': (.43,-.07,.80),
  'LeftUpperLeg': (.155,0,.16), 'LeftLowerLeg': (.155,0,.11), 'LeftFoot': (.155,-.03,.05)}
t.paint(main=[O, D])
# 作家性版（_sakka）
t.sakka(body, *sakka.join(coat, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.17, -.03), lambda p: p[:,1] > 0, w=.065))       # 背中
t.sakka(fore, *sakka.leave(O, sakka.end(2, .765, -1))); t.sakka(foot, *sakka.leave(D, sakka.end(2, -.035, seed=4))); t.sakka(upper, mark=sakka.brush())
t.sakka(bicep, 'natural', only=True)       # 左の力こぶだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400,  bones='stand', joints=JOINTS, bind={body: 'Chest', upper: 'LeftUpperArm', bicep: 'LeftUpperArm', fore: 'LeftUpperArm', foot: 'LeftLowerLeg'}, amp=dict(arm=.18, armf=.5, kubi=0))
