# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# シーツおばけ。レベル5。骨タイプ stand。だれかの寝具のシーツをかぶり、舌をぺろっと出す。頭の先はくるんと曲がり、すそから赤い靴が見える
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
import rig
t = Toy('hakaba_obake'); W, S, R = C(214,222,222), C(150,168,176), C(205,112,98)
sheet = ball(.335, .305, .455, 1, n=2.35, k=10, seat=.06)
for v in sheet.verts:      # すそを波打たせて広げ、下の面はくぼませる
    k = max(0, min(1, (-v.co.z+.02)/.36)); a = math.atan2(v.co.y, v.co.x); f = 1+k*(.16+.085*math.cos(7*a+.5)); r = math.hypot(v.co.x, v.co.y); v.co.x *= f; v.co.y *= f
    if v.co.z < -.20: v.co.z += .040*(1-math.cos(7*a+.5))*k*min(1, r/.2)
MOUTH = lambda p: (p[:,1] < 0) & (np.hypot(p[:,0]/.064, (p[:,2]-.045)/.050) < 1)
LINE = lambda p: np.any([np.abs(p[:,2]-z-.022*np.cos(7*np.arctan2(p[:,1], p[:,0])+.5+math.pi)) < w for z, w in ((-.135, .030), (-.225, .016))], 0)
strip = two_tone(LINE, S, W); stripes = lambda p: np.where(MOUTH(p)[:, None], color('ink'), strip(p))
body = t.add(sheet, stripes, at=(0, 0, .515), grain='x', wear=.15)
curl = t.add(tube([(0,.02,.90), (.02,.03,1.00), (.095,.03,1.055), (.165,.03,1.02)], [.130, .082, .052, .040], seg=9, n=2), W, grain='x', wear=.15)
t.eye(body, .140, .640, .037)
tongue = t.add(ball(.040, .028, .058, 0, n=2.4, k=3), R, at=(.014, -.316, .505), rot=(-10, 0, 5), grain='z', wear=.15)
arm = t.add(tube([(0,0,0), (.060,-.10,.035), (.090,-.200,.02), (.095,-.240,-.075)], [.070, .072, .068, .058], seg=9, n=2), W, at=(.265, -.10, .50), mirror=True, grain='y', wear=.15)
foot = t.add(ball(.100, .140, .072, 0, n=2.6, k=3, seat=.06), R, at=(.130, -.12, .070), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.20), 'Spine': (0,0,.28), 'Chest': (0,0,.36), 'UpperChest': (0,0,.44), 'Neck': (0,0,.50), 'Head': (0,0,.54),
  'LeftShoulder': (.12,-.06,.51), 'LeftUpperArm': (.265,-.10,.50), 'LeftLowerArm': (.315,-.22,.53), 'LeftHand': (.32,-.32,.48),
  'LeftUpperLeg': (.13,-.03,.18), 'LeftLowerLeg': (.13,-.05,.12), 'LeftFoot': (.13,-.08,.05)}
def soft(z, zs, names): u = rig._smooth(min(1, max(0, (z-.24)/.36))); return {'Hips': 1-u, 'Head': u}      # 1枚のシーツなので、すそから頭へなめらかに曲げる
rig.spine_weights = soft
t.paint(main=[W, S], sub=R)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
sakka.brush.__defaults__ = (None, 5, 2, .055)
plain = lambda p: np.where((np.hypot(p[:,0]-.0, p[:,2]+.18) < .12)[:, None] & (p[:,1] < 0)[:, None], W, stripes(p))       # 蝶のまわりだけしまを抜く
f = sakka.join(plain, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.18,), lambda p: (p[:,1] < 0) & (p[:,2] < -.09), w=.066, key=R, line=sakka.end(2, -.350, a=.016))
b = sakka.join(f[0], lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.24, .08), lambda p: p[:,1] > 0, w=.066, key=R)
t.sakka(body, b[0], lambda p: np.where(p[:,1] > 0, b[1](p), f[1](p)), wear=.15)
t.sakka(foot, *sakka.leave(R, sakka.end(1, -.075, seed=4))); t.sakka(arm+1, 'natural')       # 右手だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, amp=dict(arm=.55, armf=.55), bind={body: 'spine', arm: 'LeftUpperArm', foot: 'LeftLowerLeg'})
