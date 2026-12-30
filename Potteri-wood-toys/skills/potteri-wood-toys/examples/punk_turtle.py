# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 甲羅がアンプのカメ（ローディー）。体レベル2（箱）、顔レベル3。骨タイプ quad。赤いギターアンプの甲羅に、左右のスピーカー、銀のつまみ、角の鋲、取っ手
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_turtle'); RED, GRN = C(190,82,72), C(138,150,96)
W, D, HH = .56, .56, .42
def box(p):
    s = (np.abs(p[:,0]) > W/2-.012) & (np.abs(p[:,1]) < D/2-.055) & (np.abs(p[:,2]) < HH/2-.055)       # 左右の網
    b = (p[:,1] > D/2-.012) & (np.abs(p[:,0]) < W/2-.055) & (np.abs(p[:,2]) < HH/2-.055)
    f = (p[:,1] < -D/2+.012) & (np.abs(p[:,0]) < W/2-.055) & (p[:,2] > .065) & (p[:,2] < HH/2-.045)       # 前のつまみの板
    q = np.hypot(p[:,0], p[:,2]); b2 = (p[:,1] > D/2-.012) & (q < .145)
    if b2.any(): c = np.where((s | b)[:,None], LEATHER, np.where(f[:,None], color('natural'), RED)); c[b2] = SILVER; c[b2 & (q < .120)] = color('natural'); c[b2 & (q < .045)] = SILVER; return c
    return np.where((s | b)[:,None], LEATHER, np.where(f[:,None], color('natural'), RED))
shell = t.add(pottari(rbox(W, D, HH, .045, 2), 2), box, at=(0, .16, .44), grain='y', wear=.4)
def cone_sp(R):      # 谷を .018 より深くすると、少しふくらんだ甲羅の壁が皿を突き抜け、黒い三日月に見える
    return lathe([(R, 0), (R, .028), (R*.86, .040), (R*.40, .018), (R*.28, .030), (0, .034)], seg=16, n=1)
rim = two_tone(lambda p: np.hypot(p[:,0], p[:,1]) > .118, SILVER, 'natural')
sp = t.add(cone_sp(.150), rim, at=(W/2-.004, .16, .435), rot=(0, 90, 0), mirror=True, wear=.2)
knob = [t.add(lathe([(.030, 0), (.026, .035)], seg=8, n=1), SILVER, at=(x, .16-D/2+.004, .565), rot=(90, 0, 0), wear=.3) for x in (-.15, -.05, .05, .15)]
cor = [t.add(cone(.042, .085, 6, True), SILVER, at=(.215, y, .638), rot=(0, 12, 0), mirror=True, wear=.3) for y in (-.055, .375)]
hnd = t.add(tube([(0,.03,.635), (0,.055,.715), (0,.265,.715), (0,.29,.635)], [.030, .032, .032, .030], seg=6, n=2), LEATHER, grain='y', wear=.2)
belly = t.add(ball(.255, .30, .10, 0, n=2.6, k=4), 'natural', at=(0, .14, .225), grain='y', wear=.15); light(t, belly, .5)
FC = lambda p: (p[:,1] < 0) & (np.hypot(p[:,0]/.150, (p[:,2]+.095)/.085) < 1)
face = two_tone(FC, 'natural', GRN)       # 白木の口もと
head = t.add(ball(.265, .265, .235, 3, n=2.15, k=7), face, at=(0, -.330, .445), grain='x', wear=.15)
t.eye(head, .140, .440, .033); t.eye(head, .030, .385, .012)
moh = []
for a, h in ((-42, .12), (-12, .17), (20, .17)):
    d = (0, math.sin(rad(a)), math.cos(rad(a))); moh += stud(t, head, (0, -.33, .445), d, .052, h, RED, aim=d, seg=7, mid=True, sink=.025, wear=.2)
light(t, head, .45)
fore = t.add(ball(.100, .105, .115, 0, n=2.7, k=3, seat=.06), GRN, at=(.215, -.035, .110), mirror=True, wear=.15); light(t, fore, .5)
hind = t.add(ball(.100, .105, .115, 0, n=2.7, k=3, seat=.06), GRN, at=(.215, .345, .110), mirror=True, wear=.15); light(t, hind, .5)
tail = t.add(ball(.05, .10, .045, 0, k=2), GRN, at=(0, .47, .235), rot=(-12, 0, 0), wear=.15)
t.paint(main=[RED], sub=[GRN])
t.sakka(shell, *sakka.join(box, lambda p: p[:,0]-.135+.006*np.sin(p[:,1]*16), lambda p: p[:,1], (-.10, .13), lambda p: p[:,2] > HH/2-.02, w=.058, ax=1))
t.sakka(head, *sakka.join(face, HEADSEAM, Z, (.05,), lambda p: p[:,1] > .02, w=.05))
for i in (fore, hind): t.sakka(i, *sakka.leave(GRN, sakka.end(2, -.055)))
t.sakka(moh[1], 'natural', wear=.15)
t.build(OUT, bones='quad', joints=quadj(.215, -.035, .215, .345, (0,-.14,.40), (0,.40,.24)), amp=dict(head=.7, body=.6),
        bind={shell: 'Spine', belly: 'Spine', sp: 'Spine', sp+1: 'Spine', hnd: 'Spine', **B(knob, 'Spine'), **B([i+k for i in cor for k in (0, 1)], 'Spine'), fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
