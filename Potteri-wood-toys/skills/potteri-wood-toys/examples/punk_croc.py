# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ギターのワニ。顔レベル2、体レベル5。骨タイプ stand。長い口と白木の歯、背中の銀のとげ、角のはえたハート形のギター
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_croc'); GRN, RED = C(124,142,92), C(196,88,72)
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.175)**2+((p[:,2]+.03)/.19)**2 < 1)
tummy = two_tone(OV, 'natural', GRN)
body = t.add(ball(.285, .255, .25, 5, k=5), tummy, at=(0, 0, .325), grain='x', wear=.15); light(t, body, .55)
head = t.add(ball(.300, .285, .205, 2, n=2.4, k=6), GRN, at=(0, .0, .715), grain='x', wear=.15); light(t, head, .42)
jaw = two_tone(lambda p: p[:,2] < -.030, 'natural', GRN)
snout = t.add(ball(.205, .27, .115, 0, n=2.8, k=5), jaw, at=(0, -.295, .670), grain='y', wear=.15); light(t, snout, .6)
teeth = [t.add(cone(.026, .055, 5, False), 'natural', at=(x, y, .648), rot=(180, 0, 0), mirror=True, wear=.15) for x, y in ((.196, -.27), (.186, -.38), (.140, -.515))]
nos = t.add(ball(.020, .016, .016, 0, k=2), 'ink', at=(.065, -.548, .715), mirror=True, paint=True)
bump = t.add(ball(.088, .088, .088, 0, k=3), GRN, at=(.150, -.125, .885), mirror=True, wear=.15); light(t, bump, .7)
t.eye(bump, .152, .895, .033)
rh = []; rb = []
for d, h in (((0, -.15, 1), .11), ((0, .55, .85), .14), ((0, 1, .30), .14)): rh += stud(t, head, (0, 0, .715), d, .048, h, SILVER, aim=d, mid=True, sink=.02)
tail = t.add(tube([(0,.12,.20), (0,.32,.17), (0,.47,.17), (0,.60,.26)], [.15, .12, .085, .045], seg=8, n=1), GRN, grain='y', wear=.15)
rb += stud(t, body, (0, 0, .325), (0, 1, .55), .048, .12, SILVER, aim=(0, 1, .7), mid=True, sink=.02)
rt = stud(t, tail, (0, .32, .17), (0, .1, 1), .042, .10, SILVER, aim=(0, .25, 1), mid=True, sink=.015)+stud(t, tail, (0, .47, .17), (0, 0, 1), .034, .08, SILVER, aim=(0, .1, 1), mid=True, sink=.015)
GP = place((-.055, -.272, .285), (-10, 0, 0)) @ place((0,0,0), (0, 52, 0))       # ギターの面。上が左手側へ傾く
heart = [(0,-.175), (.105,-.085), (.165,.03), (.175,.165), (.105,.115), (.045,.105), (-.045,.105), (-.105,.115), (-.175,.165), (-.165,.03), (-.105,-.085)]
gcol = two_tone(lambda p: (p[:,1] < -.02) & (np.abs(p[:,0]) < .055) & (p[:,2] > -.075) & (p[:,2] < -.040), LEATHER, RED)
gt = [t.add(plate(heart, .075, .02, n=1, seg=1), gcol, matrix=GP, grain='x', wear=.3)]
gt.append(t.add(rbox(.050, .045, .34, .012, 1), 'natural', matrix=GP @ place((0, -.030, .20)), wear=.2))
gt.append(t.add(plate([(-.030,-.05), (.030,-.05), (.055,.055), (0,.025), (-.055,.055)], .050, .014, n=1, seg=1), RED, matrix=GP @ place((0, -.028, .395)), wear=.3))
gt += [t.add(cone(.020, .025, 6, False), SILVER, matrix=GP @ place((x, -.036, -.01), (90, 0, 0)), wear=.3) for x in (.085, -.085)]
arm = t.add(ball(.075, .085, .135, 0, n=2.3, k=3), GRN, at=(.298, -.08, .385), rot=(-20, -26, 0), mirror=True, grain='z', wear=.15); light(t, arm, .6)
leg = boots(t, .15, -.06, ratio=.5)
t.paint(main=[GRN], sub=[RED])
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]-.08+.008*np.sin(p[:,2]*22), Z, (-.09,), OV, w=.045, key=RED))
t.sakka(head, *sakka.join(GRN, lambda p: p[:,0]-.14+.010*np.sin(p[:,2]*12), Z, (.045, -.075), lambda p: p[:,1] > 0, w=.050))
t.sakka(gt[0], *sakka.join(gcol, lambda p: p[:,0]+.006*np.sin(p[:,2]*22), Z, (-.108,), lambda p: p[:,1] < 0, w=.034))
t.sakka(tail, *sakka.leave(GRN, sakka.end(1, .53, -1))); t.sakka(arm, *sakka.leave(GRN, sakka.end(2, -.055, seed=6))); t.sakka(leg, *sakka.leave(LEATHER, sakka.end(2, -.018, seed=4)))
t.sakka(gt[2], 'natural', wear=.15)
# 腕の付け根は、体に触れている高さに置く（腕を上げた時に離れない）
t.build(OUT, bones='stand', joints=standj((.235,.42), (.34,.29), -.05, .53, tail=(0,.18,.19)), amp=dict(head=.6, body=.7, arm=.8, armf=.4),
        bind={body: 'spine', **B(gt, 'Chest'), **B(rb, 'Chest'), arm: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Tail', **B(rt, 'Tail')})
if __name__ == '__main__' and not FAST:       # ギターの角の、黒い切れ目を直す
    import hosen_naoshi; hosen_naoshi.naosu(OUT, 'punk_croc', [((.183, .245, .296), .10, .85), ((-.10, .46, .23), .10, .85)])
