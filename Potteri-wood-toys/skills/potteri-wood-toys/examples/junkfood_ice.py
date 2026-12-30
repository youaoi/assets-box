# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 溶けかけのアイス: 骨タイプ round（腕と足なし）。玉のレベル5。さかさに落ちてコーンが帽子。顔が溶けて、目の高さが左右でずれている
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_ice'); M, K = C(150,190,170), C(218,150,86)
PD = [((.50+.055*math.sin(a*3+.6)+.04*math.sin(a*5))*math.cos(a), (.45+.055*math.sin(a*3+.6)+.04*math.sin(a*5))*math.sin(a)) for a in np.linspace(0, 2*math.pi, 26, endpoint=False)]
pud = t.add(plate(PD, .10, .035, n=1, seg=2), M, at=(0, 0, .05), rot=(90, 0, 0), grain='x', wear=.15)
body = t.add(ball(.375, .355, .345, 5, n=2.15, k=8), M, at=(0, 0, .375), grain='x', wear=.15)
drip = [t.add(ball(rx, .090, rz, 0, k=4), M, at=(x, y, z), grain='z', wear=.15) for x, y, z, rx, rz in ((-.25, -.275, .135, .125, .105), (.33, -.20, .115, .105, .080))]
ro = (6, 13, 0)
WF = two_tone(lambda p: np.minimum(np.abs(((np.arctan2(p[:,1], p[:,0])*8/(2*math.pi)+p[:,2]*5) % 1)-.5), np.abs(((np.arctan2(p[:,1], p[:,0])*8/(2*math.pi)-p[:,2]*5) % 1)-.5)) < .06, C(176,108,56), K)
cone = t.add(lathe([(.275,0), (.225,.13), (.160,.29), (.095,.44), (.045,.515), (0,.525)], 18, 1), WF, at=(.0, .0, .655), rot=ro, grain='z', wear=.15)
rim = t.add(lathe([(.0,-.04), (.285,-.04), (.318,-.015), (.318,.055), (.285,.08), (0,.08)], 18, 1), C(200,130,70), at=(-.0, .0, .655), rot=ro, grain='x', wear=.15)
t.eye(body, -.155, .475, .038, mirror=False); t.eye(body, .150, .375, .046, mirror=False)
J = {'Hips': (0,0,.08), 'Spine': (0,0,.20), 'Chest': (0,0,.36), 'UpperChest': (0,0,.48), 'Neck': (0,0,.58), 'Head': (0,0,.62)}
t.paint(main=M, sub=[K, C(200,130,70), C(176,108,56)])
AZ = math.radians(62); LN = sakka.end(2, -.012)
t.sakka(body, *sakka.join(M, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (-.10, .10), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.058))
t.sakka(pud, *sakka.leave(M, lambda p: .495-np.hypot(p[:,0], p[:,2]*1.1)-sakka.wob(np.arctan2(p[:,2], p[:,0]), 5, .02, 4))); t.sakka(drip[0], 'natural')
t.sakka(cone, *sakka.leave(WF, sakka.end(2, .45, -1))); t.sakka(rim, mark=sakka.brush())
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', joints=J, bind={pud: 'Root', body: 'round', drip[0]: 'Hips', drip[1]: 'Hips'}, amp=dict(head=.5, body=.8))
