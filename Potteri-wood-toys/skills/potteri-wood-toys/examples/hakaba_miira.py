# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ミイラ。顔レベル3、体レベル5。骨タイプ stand。両手を前へつき出し、包帯のすき間から青い顔がのぞく。頭のうしろで包帯がほどけている
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hakaba_miira'); W, L, B = C(236,222,196), C(196,182,158), 'blue'
def band(ax, pitch, tilt, w=.009):
    """包帯の重なり目。少しずつ傾きの違う線"""
    def f(p):
        u = p[:,0]*tilt+p[:,ax]; k = np.floor(u/pitch); return np.abs(u-k*pitch-pitch/2-.25*pitch*np.sin(k*2.1+p[:,0]*5)*.6) < w
    return f
wrap = lambda ax, pitch, tilt: two_tone(band(ax, pitch, tilt), L, W)
bw = wrap(2, .085, .30)
body = t.add(ball(.275, .245, .235, 5, k=5), bw, at=(0, 0, .315), grain='x', wear=.15)
GAP = lambda p: (p[:,1] < 0) & (p[:,2]+.040-.17*p[:,0] < .072) & (p[:,2]+.030+.16*p[:,0] > -.078) & (np.abs(p[:,0]) < .225+.25*(p[:,2]+.04)*np.sign(p[:,0]))       # 包帯のすき間。上下のふちは巻く向きに沿う
hw = wrap(2, .082, -.28); face = lambda p: np.where(GAP(p)[:, None], color(B), hw(p))
head = t.add(ball(.365, .325, .285, 3, n=2.25, k=8), face, at=(0, -.02, .725), grain='x', wear=.15)
t.eye(head, .128, .688, .033)
tail = [t.add(plate([(0,.045), (.12,.06), (.25,.10), (.36,.06), (.35,-.035), (.24,.0), (.12,-.04), (0,-.045)], .07, .02, n=1, seg=1), W, at=at, rot=rot, grain='x', wear=.15) for at, rot in (((.255, .10, .665), (0, 62, 48)), ((.21, .17, .885), (0, -4, 34)))]
aw = two_tone(lambda p: p[:,2] < -.085, B, W); al = band(2, .062, .3, .006); armc = lambda p: np.where((al(p) & (p[:,2] > -.085))[:, None], L, aw(p))
arm = t.add(ball(.074, .078, .165, 0, n=2.4, k=4), armc, at=(.205, -.265, .435), rot=(-82, 0, 4), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.115, .145, .088, 0, n=2.7, k=3, seat=.06), wrap(1, .07, .2), at=(.142, -.06, .085), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.32), 'UpperChest': (0,0,.40), 'Neck': (0,0,.47), 'Head': (0,0,.50),
  'LeftShoulder': (.11,-.05,.44), 'LeftUpperArm': (.20,-.13,.42), 'LeftLowerArm': (.205,-.265,.435), 'LeftHand': (.21,-.40,.45),
  'LeftUpperLeg': (.14,0,.17), 'LeftLowerLeg': (.14,0,.10), 'LeftFoot': (.14,0,.05)}
t.paint(main=[W, L], sub=B)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える。白い面なので、蝶は青
sakka.brush.__defaults__ = (None, 5, 2, .055)
plain = lambda p: np.where((np.hypot(p[:,0], p[:,2]+.05) < .10)[:, None], W, bw(p))
t.sakka(body, *sakka.join(plain, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.05,), lambda p: p[:,1] < 0, w=.062, key=B))
hp = lambda p: np.where(((np.abs(p[:,0]) < .10) & (p[:,1] > 0))[:, None], W, face(p))
t.sakka(head, *sakka.join(hp, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.14, -.12), lambda p: p[:,1] > 0, w=.062, key=B))       # 後頭部
t.sakka(leg, *sakka.leave(wrap(1, .07, .2), sakka.end(2, -.022, seed=4))); t.sakka(arm, *sakka.leave(armc, sakka.end(2, -.125, seed=6)))
t.sakka(tail[1], 'natural')       # ほどけた包帯の1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, amp=dict(arm=.7, armf=.5), bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
