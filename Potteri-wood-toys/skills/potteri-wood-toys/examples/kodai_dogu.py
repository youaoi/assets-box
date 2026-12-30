# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 土偶（遮光器の形）。顔レベル3、体レベル5。骨タイプ stand。巨大な横一文字の目、ふくらんだ手足、かんむり、うずまき模様
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_dogu'); A, D = C(196,118,82), C(142,84,58)      # 素焼きの色と、同じ色みの濃い線
def spiral(x, z, r1=.085, pitch=.042, w=.30):
    r = np.hypot(x, z); return (r < r1) & (np.abs((r/pitch-np.arctan2(z, x)/(2*math.pi)) % 1-.5) < w*.5+.02)
def BD(p):      # 胸の左右のうずまきと、腰の点の帯
    x, z = p[:,0], p[:,2]; f = p[:,1] < 0; a = np.arctan2(x, -p[:,1])
    s = f & (spiral(x-.105, z-.015) | spiral(-x-.105, z-.015)); b = np.abs(z+.115) < .010
    return s | b
torso = two_tone(BD, D, A)
body = t.add(ball(.265, .225, .215, 5, n=2.25, k=5), torso, at=(0, 0, .365), grain='x', wear=.15)
def HD(p):      # 額の帯と、ほおの点
    x, z = p[:,0], p[:,2]; return (np.abs(z-.150) < .011) | ((np.abs(z-.182) < .016) & (np.abs((np.arctan2(x, -p[:,1])*4.0) % 1-.5) < .24))
band = two_tone(HD, D, A)
head = t.add(ball(.365, .315, .245, 3, n=2.3, k=6), band, at=(0, -.02, .745), grain='x', wear=.15)
def GD(p):      # 横一文字の目
    c = np.broadcast_to(color('natural'), p.shape).copy(); x, z = p[:,0], p[:,2]; r = np.hypot(x/.155, z/.120)
    c[r > .86] = D; c[(p[:,1] < 0) & ((x/.112)**2+(z/.019)**2 < 1)] = color('ink'); return c
gog = t.add(ball(.158, .085, .122, 0, n=2.1, k=4), GD, at=(.168, -.262, .715), rot=(0, 0, 14), mirror=True, grain='x', wear=.15)
nose = t.add(ball(.034, .034, .030, 0, k=2), A, at=(0, -.338, .672), grain='x', wear=.15)
crown = t.add(lathe([(.17,0), (.205,.03), (.195,.075), (.14,.10), (.05,.105)], seg=12, n=1), D, at=(0, 0, .955), wear=.15)
knob = [t.add(ball(.058, .062, .070, 0, k=2), A, at=(x, 0, z), rot=(0, r, 0), wear=.15) for x, z, r in ((-.135, 1.055, -28), (0, 1.085, 0), (.135, 1.055, 28))]
def ring(z1, z2): return lambda p: (np.abs(p[:,2]-z1) < .012) | (np.abs(p[:,2]-z2) < .012)
ac, lc = two_tone(ring(-.075, -.045), D, A), two_tone(ring(.045, .015), D, A)
arm = t.add(ball(.118, .115, .155, 0, n=2.2, k=3), ac, at=(.325, -.03, .400), rot=(-6, -34, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.138, .155, .118, 0, n=2.4, k=3, seat=.06), lc, at=(.150, -.04, .112), mirror=True, grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.19), 'Spine': (0,0,.26), 'Chest': (0,0,.36), 'UpperChest': (0,0,.45), 'Neck': (0,0,.52), 'Head': (0,0,.55),
  'LeftShoulder': (.12,-.02,.50), 'LeftUpperArm': (.24,-.02,.50), 'LeftLowerArm': (.325,-.03,.40), 'LeftHand': (.40,-.04,.30),
  'LeftUpperLeg': (.15,0,.20), 'LeftLowerLeg': (.15,0,.12), 'LeftFoot': (.15,0,.05)}
t.paint(main=[A], sub=[D])
# 作家性版（_sakka）
t.sakka(body, *sakka.join(torso, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.045,), lambda p: p[:,1] < 0, w=.052))
t.sakka(head, *sakka.join(band, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.09), lambda p: p[:,1] > .02, w=.066))
t.sakka(arm, *sakka.leave(ac, sakka.end(2, -.100, seed=6))); t.sakka(leg, *sakka.leave(lc, sakka.end(2, -.050, seed=4)))
t.sakka(knob[0], 'natural')       # 右のかんむりの玉だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='stand', joints=JOINTS, amp=dict(arm=.8), bind={body: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
