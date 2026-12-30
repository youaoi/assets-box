# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 一つ目の段々ピラミッド。体レベル2（石）。骨タイプ stand（硬い動き）。4段の石の正面に眠そうな目が1つ、階段、短い手足、つる草
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_dandan'); A, D, W, V = C(204,146,104), C(170,112,78), C(242,226,200), 'green'
def ST(w, d):      # 石積みの目地
    def f(p):
        z = p[:,2]; row = np.floor(z/.085+.5); x = np.where(np.abs(np.abs(p[:,0])-w/2) < .03, p[:,1], p[:,0])
        return (np.abs((z/.085+.5) % 1) < .10) | (np.abs(((x/.17+row*.5) % 1)-.5) < .035)
    return two_tone(f, D, A)
B = lambda w, d, h, b=.045: rbox(w, d, h, b, seg=1)
c1, c2, c3 = ST(.80, .70), ST(.63, .56), ST(.50, .45)
t1 = t.add(pottari(B(.80, .70, .21), 2), c1, at=(0, 0, .225), grain='x', wear=.5)
t2 = t.add(B(.63, .56, .20), c2, at=(0, 0, .415), grain='x', wear=.5)
t3 = t.add(B(.49, .44, .27), c3, at=(0, 0, .625), grain='x', wear=.5)
door = two_tone(lambda p: (p[:,1] < 0) & (np.abs(p[:,0]) < .040) & (p[:,2] < .035), 'ink', A)
t4 = t.add(B(.29, .27, .16, .035), door, at=(0, 0, .825), grain='x', wear=.5)
roof = t.add(B(.37, .34, .075, .03), 'red', at=(0, 0, .925), grain='x', wear=.5)
IRI = lambda p: np.where(((p[:,1] < 0) & (np.hypot(p[:,0], p[:,2]+.012) < .066))[:,None], color('red'), color(W))
eye = t.add(ball(.150, .085, .122, 0, k=6), IRI, at=(0, -.205, .625), grain='x', wear=.15)
t.eye(eye, 0, .612, .038, mirror=False, y=-.2)
lid = t.add(ball(.160, .100, .072, 0, n=2.3, k=5), A, at=(0, -.200, .712), grain='x', wear=.15)
step = two_tone(lambda p: np.abs((p[:,2]/.052) % 1-.5) < .16, D, 'natural')
stair = t.add(rbox(.21, .10, .33, .03, seg=1), step, at=(0, -.325, .312), rot=(-20, 0, 0), grain='x', wear=.15)
arm = t.add(ball(.072, .078, .120, 0, n=2.4, k=3), D, at=(.365, -.06, .400), rot=(-10, -38, 0), mirror=True, wear=.15)
leg = t.add(ball(.135, .200, .085, 0, n=2.8, k=3, seat=.06), D, at=(.200, -.11, .082), mirror=True, grain='y', wear=.15)
vine = t.add(tube([(.090,-.05,.972), (.205,-.09,.950), (.262,-.150,.800), (.285,-.190,.650)], [.030, .030, .028, .028], seg=6, n=2), V, wear=.15)
lf = [(0,0), (.045,.050), (.105,.050), (.150,0), (.105,-.045), (.045,-.045)]
lv = [t.add(plate(lf, .060, .018, n=1, seg=1), V, at=a, rot=r, grain='x', wear=.15) for a, r in (((.095,-.05,.975), (0,-65,0)), ((.255,-.150,.810), (0,15,-20)), ((.280,-.185,.660), (0,60,-10)))]
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.32), 'Chest': (0,0,.36), 'UpperChest': (0,0,.46), 'Neck': (0,0,.50), 'Head': (0,0,.51),
  'LeftShoulder': (.16,-.03,.45), 'LeftUpperArm': (.300,-.05,.465), 'LeftLowerArm': (.365,-.06,.40), 'LeftHand': (.43,-.07,.31),
  'LeftUpperLeg': (.20,0,.16), 'LeftLowerLeg': (.20,0,.10), 'LeftFoot': (.20,0,.05)}
t.paint(main=[A, D], sub='red', wood=['natural', W])
# 作家性版（_sakka）
def n1(p): return np.where(((p[:,0] > .1) & (np.abs(p[:,1]-.02) < .115))[:,None], color(A), c1(p))      # 蝶のまわりだけ目地を抜く
t.sakka(t1, *sakka.join(n1, lambda p: p[:,1]-.02+.007*np.sin(p[:,2]*22), lambda p: p[:,2], (.0,), lambda p: p[:,0] > .1, w=.056))
def nb(c): return lambda p: np.where(((p[:,1] > .05) & (np.abs(p[:,0]) < .10))[:,None], color(A), c(p))
t.sakka(t3, *sakka.join(nb(c3), lambda p: p[:,0]+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.0,), lambda p: p[:,1] > .05, w=.062))
t.sakka(t2, *sakka.join(nb(c2), lambda p: p[:,0]+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.0,), lambda p: p[:,1] > .05, w=.055))
t.sakka(arm, *sakka.leave(D, sakka.end(2, -.055, seed=6))); t.sakka(leg, *sakka.leave(D, sakka.end(2, -.028, seed=4)))
t.sakka(lv[1], 'natural')       # まん中の葉だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='stand', joints=JOINTS, hard=True, amp=dict(head=.3, body=.45, arm=.7, kubi=0),
        bind={t1: 'Hips', stair: 'Hips', t2: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
