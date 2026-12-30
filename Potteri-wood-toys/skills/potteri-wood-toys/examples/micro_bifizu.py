# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ビフィズス菌: 骨タイプ stand。体は棒（レベル0）。Y字に枝分かれした体。長さの違う2本の枝を上へ広げ、片方に小さな枝が付く。首がないのでまっすぐ
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_bifizu'); K = C(214,146,134); K2 = K*.80
RG = lambda *zs: two_tone(lambda p: np.any([np.abs(p[:,2]-z) < .020 for z in zs], 0), K2, K)       # 節の輪
trunk = RG(.235)
stem = t.add(tube([(0,0,.225), (0,0,.40), (0,0,.62)], [.232, .212, .206], seg=14, n=2), trunk, grain='z', wear=.15)
t.eye(stem, .098, .455, .034)
bl = t.add(tube([(.06,0,.66), (.19,.0,.755), (.365,.0,.93)], [.165, .150, .176], seg=10, n=2), RG(.835), wear=.15)
br = t.add(tube([(-.06,0,.66), (-.19,.0,.72), (-.36,.0,.83)], [.165, .150, .172], seg=10, n=2), RG(.765), wear=.15)
nub = t.add(tube([(.21,.0,.76), (.40,.0,.725)], [.105, .118], seg=8, n=1), K, wear=.15)       # 左の枝からもう1本、小さな枝
arm = t.add(ball(.060, .072, .100, 0, n=2.3, k=3), K, at=(.228, -.105, .325), rot=(-22, -30, 0), mirror=True, wear=.15)
foot = t.add(ball(.098, .135, .070, 0, n=2.6, k=3, seat=.08), K, at=(.125, -.075, .064), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.13), 'Spine': (0,0,.19), 'Chest': (0,0,.27), 'UpperChest': (0,0,.45), 'Neck': (0,0,.55), 'Head': (0,0,.59),
  'LeftShoulder': (.10,-.03,.38), 'LeftUpperArm': (.19,-.06,.39), 'LeftLowerArm': (.232,-.085,.325), 'LeftHand': (.28,-.12,.24),
  'LeftUpperLeg': (.125,0,.14), 'LeftLowerLeg': (.125,-.02,.09), 'LeftFoot': (.125,-.05,.05)}
t.paint(main=[K, K2])
# 作家性版（_sakka）
t.sakka(stem, *sakka.join(trunk, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.40, .27), lambda p: p[:,1] > 0, w=.055))       # 背中
t.sakka(bl, *sakka.leave(RG(.835), sakka.end(2, 1.01, -1))); t.sakka(br, *sakka.leave(RG(.765), sakka.end(2, .915, -1))); t.sakka(nub, 'natural')       # 小さな枝だけ白木
t.sakka(arm, *sakka.leave(K, sakka.end(2, -.042, seed=6))); t.sakka(foot, *sakka.leave(K, sakka.end(2, -.030, seed=4)))
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400,  bones='stand', joints=JOINTS, bind={stem: 'Chest', nub: 'Chest', arm: 'LeftUpperArm', foot: 'LeftLowerLeg', bl: 'Chest', br: 'Chest'}, amp=dict(kubi=0))
