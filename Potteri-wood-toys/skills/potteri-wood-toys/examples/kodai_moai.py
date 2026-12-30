# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# モアイ。体も顔もレベル2（石）。骨タイプ round。長い顔、張り出したまゆ、大きな鼻、赤い石の帽子から芽が1本
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_moai'); S, D, R = C(158,152,142), C(128,122,114), 'red'
base = t.add(ball(.355, .290, .150, 2, n=2.6, k=5, seat=.08), D, at=(0, .01, .145), grain='x', wear=.15)
hand = t.add(ball(.105, .060, .042, 0, n=2.4, k=2), S, at=(.125, -.262, .150), rot=(0, 14, 0), mirror=True, grain='x', wear=.15)
head = t.add(ball(.285, .285, .355, 2, n=2.7, k=6), S, at=(0, 0, .560), grain='x', wear=.15)
brow = t.add(ball(.250, .085, .062, 0, n=2.6, k=4), S, at=(0, -.232, .705), grain='x', wear=.15)
nose = t.add(ball(.078, .100, .150, 5, n=2.4, k=3), S, at=(0, -.290, .580), rot=(-8, 0, 0), grain='z', wear=.15)
lip = t.add(ball(.112, .050, .034, 0, n=2.4, k=3), D, at=(0, -.275, .372), grain='x', wear=.15)
ear = t.add(ball(.045, .080, .165, 0, n=2.5, k=3), D, at=(.285, .0, .560), mirror=True, grain='z', wear=.15)
t.eye(head, .148, .610, .034)
hat = t.add(lathe([(.175,-.02), (.250,.0), (.268,.045), (.262,.115), (.215,.150), (.10,.158)], seg=14, n=1), R, at=(0, .01, .880), wear=.3)
stem = t.add(tube([(0,0,1.02), (.005,0,1.10), (0,0,1.155)], [.026, .024, .024], seg=6, n=1), 'green', at=(0, .01, 0), wear=.15)
lf = [(0,0), (.05,.055), (.12,.060), (.175,.0), (.12,-.050), (.05,-.045)]
leaf = t.add(plate(lf, .070, .02, n=1, seg=1), 'green', at=(0, .01, 1.145), rot=(0, -28, 0), grain='x', wear=.15)
leaf2 = t.add(plate(lf, .070, .02, n=1, seg=1), 'green', at=(0, .01, 1.145), rot=(0, -28, 180), grain='x', wear=.15)
JOINTS = {'Hips': (0,0,.10), 'Spine': (0,0,.16), 'Chest': (0,0,.20), 'UpperChest': (0,0,.23), 'Neck': (0,0,.25), 'Head': (0,0,.27)}
t.paint(main=[S, D], sub=R)
# 作家性版（_sakka）
AZ = math.radians(35)
t.sakka(head, *sakka.join(S, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (-.215,), lambda p: (p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05) & (p[:,2] < -.10), w=.050))
t.sakka(hat, *sakka.join('red', lambda p: p[:,0]+.006*np.sin(p[:,2]*22), lambda p: p[:,2], (.065,), lambda p: p[:,1] < 0, w=.055))
t.sakka(base, *sakka.leave(D, sakka.end(2, -.085, seed=4))); t.sakka(brow, mark=sakka.brush()); t.sakka(nose, mark=sakka.brush())
t.sakka(leaf2, 'natural')       # 右の葉だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='round', joints=JOINTS, hard=True, ashiura=True, amp=dict(kubi=-5, head=.45, body=.6), bind={base: 'Hips', hand: 'Hips', hand+1: 'Hips'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'kodai_moai'], check=True)
