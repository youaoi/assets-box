# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ジャッカル頭のつぼ。顔レベル3、つぼは肩の張ったろくろ挽き。骨タイプ round。黒い頭がふた。金のえりと、つぼの古代もじ（どこの文字でもない作り物）
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_tsubo'); T, K, B, W = C(118,160,162), C(222,168,82), C(78,68,72), C(240,220,190)
def GL(p):      # 正面に、作り物のしるしが縦に3つ。上下に金の帯
    x, z = p[:,0], p[:,2]; f = p[:,1] < 0; c = np.broadcast_to(color(T), p.shape).copy(); box = f & (np.abs(x) < .098) & (z > .085) & (z < .375)
    c[box] = color(W); r = np.hypot(x, z-.325); k = (np.abs(r-.027) < .0085)
    k |= (np.abs(z-.238-.018*np.sin(x*82)) < .0085) & (np.abs(x) < .064); k |= (np.abs(z-.210-.018*np.sin(x*82)) < .0085) & (np.abs(x) < .064)
    k |= (np.abs(np.abs(x)-(.158-z)*.62) < .010) & (z > .100) & (z < .158); k |= (np.abs(z-.108) < .008) & (np.abs(x) < .040)
    c[box & k] = color(B); c[(np.abs(z-.047) < .017) | (np.abs(z-.412) < .016)] = color(K); return c
jar = t.add(lathe([(.190,0), (.215,.012), (.235,.07), (.285,.20), (.325,.32), (.322,.39), (.275,.455), (.20,.485), (.12,.49)], seg=20, n=1), GL, wear=.15)
CL = lambda p: np.where((np.abs((np.arctan2(p[:,0], -p[:,1])/(2*math.pi)*16) % 1-.5) < .25)[:,None], color(T), color(K))
collar = t.add(lathe([(.17,-.01), (.262,.0), (.272,.035), (.235,.075), (.15,.085)], seg=18, n=1), CL, at=(0, 0, .470), wear=.15)
head = t.add(ball(.270, .275, .225, 3, n=2.2, k=6), B, at=(0, -.01, .735), grain='x', wear=.15)
snout = t.add(ball(.106, .160, .090, 0, n=2.4, k=3), B, at=(0, -.275, .680), rot=(6, 0, 0), grain='y', wear=.15)
nz = t.add(ball(.042, .028, .031, 0, k=2), K, at=(0, -.428, .715), wear=.15)
pt = [(-.090,-.10), (-.095,.03), (-.040,.215), (0,.255), (.040,.215), (.095,.03), (.090,-.10)]
inr = two_tone(lambda p: (p[:,1] < -.02) & (np.abs(p[:,0]) < .050-.24*(p[:,2]-.02)) & (p[:,2] > -.06), K, B)
ear = t.add(plate(pt, .110, .028, n=1, seg=1), inr, at=(.145, .02, .975), rot=(0, 9, 0), mirror=True, wear=.15)
def rim(s, x, z):
    p, n = t.surf(head, (x, 0, z), (0, -1, 0)); return t.add(ball(.056, .012, .048, 0, k=3), K, matrix=Matrix.Translation(p-n*.002) @ n.to_track_quat('-Y','Z').to_matrix().to_4x4(), mirror=True, wear=.15)
rm = rim(t, .150, .755)
t.eye(rm, .150, .755, .031)
JOINTS = {'Hips': (0,0,.10), 'Spine': (0,0,.22), 'Chest': (0,0,.34), 'UpperChest': (0,0,.44), 'Neck': (0,0,.50), 'Head': (0,0,.54)}
t.paint(main=[T], sub=[K], wood=['natural', W])
# 作家性版（_sakka）
AZ = math.radians(52)
LN = lambda p: p[:,2]-.032-sakka.wob(np.arctan2(p[:,0], -p[:,1])*.3, 5, .010, 9)
t.sakka(jar, *sakka.join(GL, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.315, .165), lambda p: (p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05) & (p[:,2] < .39), w=.048, line=LN))
t.sakka(head, *sakka.join(B, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.08), lambda p: p[:,1] > .02, w=.062))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='round', joints=JOINTS, ashiura=True, amp=dict(kubi=-6, head=.5, body=.6), bind={jar: 'Hips', collar: 'Hips'})
