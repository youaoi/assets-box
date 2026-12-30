# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ひとつ目ドーナツ: 骨タイプ stand。輪はレベル0、目玉は穴にはまった玉。目玉が頭の骨なので、見回すと穴の中で目だけが動く。右上はかじられた跡
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_donut'); P, D, LD = C(214,140,142), C(206,146,88), C(190,112,118)
RR, r, CZ = .285, .165, .565
an = np.radians(np.linspace(72, 385, 15))
ring = tube([(RR*math.cos(a), 0, RR*math.sin(a)) for a in an], [r]*15, seg=12, n=1)
SP = [(math.cos(q)*(RR+dr), math.sin(q)*(RR+dr), q*2.3) for q, dr in ((1.75,.03), (2.15,-.05), (2.55,.05), (2.95,-.03), (3.35,.05), (3.75,-.05), (4.15,.04), (4.6,-.04), (5.0,.05), (5.4,-.04), (5.8,.04), (6.2,-.03))]
def ice(p):
    a = np.arctan2(p[:,2], p[:,0]); q = np.hypot(p[:,0], p[:,2])-RR; g = p[:,1] < -.015+.040*np.sin(a*7)*np.sign(q)
    c = np.where(g[:,None], color(P), color(D))
    for i, (x, z, w) in enumerate(SP):
        u, v = (p[:,0]-x)*math.cos(w)+(p[:,2]-z)*math.sin(w), -(p[:,0]-x)*math.sin(w)+(p[:,2]-z)*math.cos(w)
        c = np.where(((p[:,1] < -.05) & ((u/.034)**4+(v/.0125)**4 < 1))[:,None], color(('natural', 'yellow', 'teal')[i % 3]), c)
    return c
body = t.add(ring, ice, at=(0, .02, CZ), grain='x', wear=.15)
ball_ = t.add(ball(.182, .182, .182, 0, k=6), two_tone(lambda p: (p[:,1] < 0) & (np.hypot(p[:,0], p[:,2]+.022) < .078), 'ink', 'natural'), at=(0, -.01, CZ), grain='x', wear=.1)
bm = ball(.200, .200, .200, 0, k=5)
for v in bm.verts: v.co.z = max(v.co.z, .055)
lid = t.add(bm, LD, at=(0, -.012, CZ), rot=(10, -10, 0), grain='x', wear=.15)
arm = t.add(ball(.075, .082, .135, 0, n=2.3, k=3), D, at=(.455, -.02, .44), rot=(-10, -28, 0), mirror=True, wear=.15)
leg = t.add(ball(.115, .150, .100, 0, n=2.7, k=3, seat=.06), D, at=(.155, -.01, .095), mirror=True, grain='y', wear=.15)
J = {'Hips': (0,.02,.18), 'Spine': (0,.02,.24), 'Chest': (0,.02,.32), 'UpperChest': (0,.02,.42), 'Neck': (0,.0,.50), 'Head': (0,-.01,CZ),
  'LeftShoulder': (.2,0,.52), 'LeftUpperArm': (.40,-.01,.53), 'LeftLowerArm': (.455,-.02,.44), 'LeftHand': (.51,-.03,.34),
  'LeftUpperLeg': (.155,0,.18), 'LeftLowerLeg': (.155,0,.12), 'LeftFoot': (.155,0,.05)}
t.paint(main=[P, LD], sub=D)
AN = lambda p: np.arctan2(p[:,2], p[:,0])
t.sakka(body, *sakka.join(ice, lambda p: (AN(p)+.62)*RR+.006*np.sin(np.hypot(p[:,0], p[:,2])*40), lambda p: np.hypot(p[:,0], p[:,2])-RR, (.02,), lambda p: (p[:,1] < .02) & (p[:,0] > 0), w=.056))
t.sakka(arm, *sakka.leave(D, sakka.end(2, -.055, seed=6))); t.sakka(leg, *sakka.leave(D, sakka.end(2, -.025, seed=4))); t.sakka(lid, 'natural')       # まぶただけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=J, amp=dict(kubi=-4, head=.4),
        bind={body: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
