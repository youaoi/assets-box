# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 神経細胞: 骨タイプ stand。顔レベル3。枝分かれした髪（樹状突起）の頭、玉をつないだ胴（さや）、根っこのような足先
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_shinkei'); P, P2 = 'purple', C(180,132,138)
head = t.add(ball(.255, .235, .215, 3, n=2.1, k=6), P, at=(0, -.02, .655), grain='x', wear=.15)
t.eye(head, .128, .635, .034)
T = lambda pts, r, c=P, **k: t.add(tube(pts, r, seg=6, n=1), c, wear=.15, **k)
mid = T([(0,0,.82), (.0,.02,.97), (.0,.02,1.09)], [.066, .054, .060])
tw = T([(0,.02,.95), (.085,.03,1.04)], [.045, .050]); tw2 = T([(0,.02,.95), (-.085,.03,1.02)], [.045, .050])
side = T([(.15,-.01,.78), (.27,.0,.91), (.30,.0,1.02)], [.066, .054, .058], mirror=True)
fork = T([(.26,.0,.90), (.385,.0,.93)], [.046, .054], mirror=True)
back = T([(.12,.13,.72), (.20,.27,.80), (.21,.31,.90)], [.064, .052, .056], mirror=True)
arm = T([(.19,-.03,.58), (.325,-.06,.545), (.395,-.10,.62)], [.062, .052, .060], mirror=True)
beads = [t.add(ball(r, r*.95, h, 3, n=2.3, k=4), c, at=(0, .0, z), grain='x', wear=.15) for r, h, z, c in ((.135,.095,.415,'natural'), (.155,.105,.265,P2))]
foot = T([(.05,-.03,.18), (.165,-.09,.12), (.215,-.13,.068)], [.062, .058, .070], mirror=True)
heel = T([(0,.05,.18), (0,.17,.11), (0,.21,.068)], [.062, .058, .070])
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.22), 'Chest': (0,0,.34), 'UpperChest': (0,0,.42), 'Neck': (0,0,.47), 'Head': (0,0,.49),
  'LeftShoulder': (.10,-.02,.44), 'LeftUpperArm': (.20,-.03,.575), 'LeftLowerArm': (.325,-.06,.545), 'LeftHand': (.395,-.10,.62),
  'LeftUpperLeg': (.04,-.03,.19), 'LeftLowerLeg': (.06,-.03,.17), 'LeftFoot': (.20,-.12,.06)}
t.paint(main=P, sub=P2)
# 作家性版（_sakka）
t.sakka(head, *sakka.join(P, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.03, -.10), lambda p: p[:,1] > 0, w=.055))       # 後頭部
t.sakka(beads[1], *sakka.join(P2, lambda p: p[:,0]+.006*np.sin(p[:,2]*30), lambda p: p[:,2], (0,), lambda p: p[:,1] < 0, w=.048))
t.sakka(mid, *sakka.leave(P, sakka.end(2, 1.055, -1))); t.sakka(side, *sakka.leave(P, sakka.end(2, .985, -1))); t.sakka(back, *sakka.leave(P, sakka.end(2, .865, -1)))
t.sakka(foot, *sakka.leave(P, sakka.end(2, .055))); t.sakka(heel, *sakka.leave(P, sakka.end(2, .055))); t.sakka(arm, mark=sakka.brush())
t.sakka(fork, 'natural', only=True)       # 左の枝を1本だけ白木
b = {beads[0]: 'Chest', beads[1]: 'Hips', foot: 'LeftLowerLeg', heel: 'Hips', arm: 'Head', arm+1: 'Head'}
for i in (side, fork, back): b[i] = b[i+1] = 'Head'
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400,  bones='stand', joints=JOINTS, bind=b, amp=dict(head=.8))
