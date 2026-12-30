# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 墓石。硬い体レベル2。骨タイプ stand の硬い動き。丸い頭の墓石に苔の帽子と双葉、額のひびと、読めない墓碑銘
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hakaba_boseki'); S, D, G = C(158,160,154), C(126,128,123), C(125,134,82)
arch = [(-.285,0), (.285,0), (.295,.18), (.290,.36)]+[(.290*math.cos(a), .36+.300*math.sin(a)) for a in np.linspace(.3, math.pi-.3, 10)]+[(-.290,.36), (-.295,.18)]
MOSS = lambda p: p[:,2] > .555+.035*np.sin(p[:,0]*21+p[:,1]*9)+.030*np.sin(p[:,0]*47+1)-.13*np.clip((p[:,0]-.08)/.2, 0, 1)
def stone(p):
    c = np.broadcast_to(S, p.shape).copy(); f = p[:,1] < -.11
    c[f & (np.abs(p[:,2]-.165) < .013) & (np.abs(p[:,0]) < .135)] = D; c[f & (np.abs(p[:,2]-.110) < .013) & (np.abs(p[:,0]+.03) < .105)] = D       # 墓碑銘
    zz = np.abs((p[:,2]*11) % 1-.5)*.11-.027; c[f & (np.abs(p[:,0]+.175-zz-(.52-p[:,2])*.25) < .0085) & (p[:,2] > .345)] = D       # ひび
    c[MOSS(p)] = G; return c
head = t.add(plate(arch, .345, .045, n=1, seg=2), stone, at=(0, 0, .335), grain='x', wear=.5)
t.eye(head, .120, .635, .034)
base = t.add(pottari(rbox(.68, .51, .235, .05, 2), 2), D, at=(0, 0, .245), grain='x', wear=.5)
arm = t.add(ball(.082, .095, .110, 0, n=2.9, k=3), S, at=(.385, -.07, .325), rot=(-10, -22, 0), mirror=True, grain='z', wear=.4)
foot = t.add(ball(.125, .165, .085, 0, n=2.8, k=3, seat=.06), S, at=(.175, -.12, .083), mirror=True, grain='y', wear=.4)
stem = t.add(tube([(0,0,0), (.005,0,.06), (0,0,.12)], [.030, .028, .030], seg=6, n=1), G, at=(.075, 0, .965), grain='z', wear=.15)
lf = [(0,-.01), (.05,.058), (.125,.062), (.175,.01), (.12,-.045), (.045,-.045)]
leaf = [t.add(plate(lf, .065, .02, n=1, seg=1), G, at=(.075, 0, 1.070), rot=(-30, r, z), grain='x', wear=.15) for r, z in ((-28, 0), (28, 180))]
JOINTS = {'Hips': (0,0,.17), 'Spine': (0,0,.21), 'Chest': (0,0,.26), 'UpperChest': (0,0,.31), 'Neck': (0,0,.34), 'Head': (0,0,.36),
  'LeftShoulder': (.17,-.02,.35), 'LeftUpperArm': (.345,-.05,.395), 'LeftLowerArm': (.385,-.07,.325), 'LeftHand': (.41,-.08,.24),
  'LeftUpperLeg': (.175,0,.17), 'LeftLowerLeg': (.175,0,.11), 'LeftFoot': (.175,0,.05)}
t.paint(main=[S, D], sub=G)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(base, *sakka.join(D, lambda p: p[:,0]-.12+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (.0,), lambda p: p[:,1] < 0, w=.062))
t.sakka(head, *sakka.join(stone, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.40, .20), lambda p: p[:,1] > .10, w=.066))       # うしろ
t.sakka(arm, *sakka.leave(S, sakka.end(2, -.052, seed=6))); t.sakka(foot, *sakka.leave(S, sakka.end(2, -.022, seed=4)))
t.sakka(leaf[1], 'natural')       # 右の葉だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, hard=True, amp=dict(head=.6, body=.6, arm=.7), bind={base: 'Chest', arm: 'LeftUpperArm', foot: 'LeftLowerLeg'})
