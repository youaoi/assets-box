# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 土から出た手。手レベル2、土レベル3。骨タイプ round。もり上がった土から大きな手が生え、手のひらに目がある。わきに骨が1本
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hakaba_te'); G, N, B = C(168,136,152), 'natural', color('brown')
crumb = two_tone(lambda p: noise(p*np.array([13, 13, 13]), 4) > .70, B*.80, B)
soil = t.add(ball(.430, .390, .190, 3, n=2.1, k=6, seat=.25), crumb, at=(0, .02, .125), grain='x', wear=.15)
clod = t.add(ball(.105, .095, .080, 0, n=2.4, k=3, seat=.08), B, at=(.355, -.235, .075), grain='x', wear=.15)
clod2 = t.add(ball(.080, .080, .065, 0, n=2.4, k=3, seat=.08), B, at=(-.385, -.13, .060), grain='x', wear=.15)
palm = t.add(ball(.255, .185, .225, 0, n=2.5, k=7), G, at=(0, -.01, .545), grain='z', wear=.15)
wrist = t.add(ball(.165, .150, .200, 0, n=2.4, k=4), G, at=(0, .0, .345), grain='z', wear=.15)
t.eye(palm, .100, .555, .034)
def finger(x, z, L, r, a): return t.add(ball(r, r*1.05, L, 0, n=2.35, k=3), two_tone(lambda p: (p[:,1] > .2*r) & (np.hypot(p[:,0]/(r*.68), (p[:,2]-L*.50)/(L*.34)) < 1), N, G), at=(x+math.sin(math.radians(a))*L*.6, -.01, z+math.cos(math.radians(a))*L*.6), rot=(0, a, 0), grain='z', wear=.15)
fing = [finger(-.185, .69, .170, .078, -20), finger(-.066, .72, .215, .084, -6), finger(.068, .72, .200, .084, 7), finger(.188, .68, .150, .076, 22)]
thumb = finger(.200, .47, .175, .086, 60)
bone = t.add(tube([(-.09,0,0), (-.05,0,0), (.05,0,0), (.09,0,0)], [.052, .032, .032, .052], seg=7, n=1), N, at=(-.235, -.285, .205), rot=(0, -48, 20), grain='x', wear=.15)
JOINTS = {'Hips': (0,0,.06), 'Spine': (0,0,.12), 'Chest': (0,0,.18), 'UpperChest': (0,0,.24), 'Neck': (0,0,.28), 'Head': (0,0,.31),
  'LeftShoulder': (.12,0,.44), 'LeftUpperArm': (.20,-.01,.47), 'LeftLowerArm': (.29,-.01,.52), 'LeftHand': (.38,-.01,.57)}
t.paint(main=G, sub=[B, B*.80])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
f = sakka.join(G, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.085,), lambda p: (p[:,1] < 0) & (p[:,2] < -.015), w=.056)
b = sakka.join(f[0], lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.10, -.06), lambda p: p[:,1] > 0, w=.064)
t.sakka(palm, b[0], lambda p: np.where(p[:,1] > 0, b[1](p), f[1](p)))
for i, h in zip(fing[:1]+fing[2:]+[thumb], (.100, .130, .085, .110)): t.sakka(i, *sakka.leave(G, sakka.end(2, h, -1, seed=i)))
t.sakka(wrist, mark=sakka.brush())
t.sakka(soil, *sakka.leave(crumb, sakka.end(2, -.065))); t.sakka(fing[1], 'natural')       # 中指の1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', joints=JOINTS, bind={thumb: 'LeftUpperArm', soil: 'Root', clod: 'Root', clod2: 'Root', bone: 'Root'}, amp=dict(arm=.25))      # 親指は腕の骨。大きく上げると手のひらに埋まる
