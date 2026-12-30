# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# リーゼントのピザ: 骨タイプ stand。具の面レベル0の厚い三角。太い耳（ふち）が前へせり出したリーゼントで、目に少しかぶさる。チーズがあごから垂れる
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_pizza'); Y, R, K = C(238,180,84), 'red', C(186,116,62)
TR = [(-.40,.86), (.40,.86), (.42,.76), (.30,.52), (.17,.27), (.09,.13), (-.09,.13), (-.17,.27), (-.30,.52), (-.42,.76)]
dough = t.add(plate([(x, z-.5) for x, z in TR], .30, .05, n=1, seg=2), K, at=(0, .05, .5), grain='x', wear=.15)
CH = [(-.385,.84), (.385,.84), (.375,.72), (.265,.50), (.125,.24), (.07,.165), (-.07,.165), (-.125,.24), (-.265,.50), (-.375,.72)]
cheese = t.add(plate([(x, z-.5) for x, z in CH], .11, .035, n=1, seg=1), Y, at=(0, -.13, .5), grain='x', wear=.15)
drips = [t.add(ball(rx, .050, rz, 3, k=3), Y, at=(x, -.135, z), wear=.15) for x, z, rx, rz in ((-.305, .535, .062, .125), (-.165, .285, .052, .100), (.225, .375, .062, .130))]
crust = t.add(tube([(-.47,.03,.83), (-.27,-.055,.915), (.0,-.13,.945), (.27,-.055,.915), (.47,.03,.83)], [.115, .150, .175, .150, .115], seg=10, n=2), K, grain='x', wear=.15)
PP = lambda x, z, r: t.add(lathe([(0,-.03), (r*.9,-.03), (r,-.01), (r,.02), (r*.88,.035), (0,.035)], 12, 1), R, at=(x, -.187, z), rot=(90, 0, 0), grain='x', wear=.15)
pep = [PP(.0, .575, .082), PP(-.235, .555, .062), PP(.085, .375, .070)]
t.eye(cheese, .165, .725, .042)
arm = t.add(ball(.070, .078, .130, 0, n=2.3, k=3), K, at=(.375, .02, .50), rot=(-10, -34, 0), mirror=True, wear=.15)
leg = t.add(ball(.110, .150, .100, 0, n=2.7, k=3, seat=.06), K, at=(.125, .02, .095), mirror=True, grain='y', wear=.15)
J = {'Hips': (0,.05,.18), 'Spine': (0,.05,.26), 'Chest': (0,.05,.42), 'UpperChest': (0,.05,.60), 'Neck': (0,.05,.72), 'Head': (0,.05,.78),
  'LeftShoulder': (.16,.03,.60), 'LeftUpperArm': (.31,.03,.60), 'LeftLowerArm': (.375,.02,.50), 'LeftHand': (.43,.01,.41),
  'LeftUpperLeg': (.125,.02,.18), 'LeftLowerLeg': (.125,.02,.12), 'LeftFoot': (.125,.02,.05)}
t.paint(main=Y, sub=R)
t.sakka(crust, *sakka.join(K, lambda p: p[:,0]-.17+.008*np.sin(p[:,2]*20), lambda p: p[:,2]+p[:,1]*.4, (.94,), lambda p: p[:,1] < .12, w=.052))
t.sakka(dough, *sakka.join(K, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.18, -.02), lambda p: p[:,1] > .10, w=.060))
t.sakka(cheese, mark=sakka.brush()); t.sakka(arm, *sakka.leave(K, sakka.end(2, -.05, seed=6))); t.sakka(leg, *sakka.leave(K, sakka.end(2, -.025, seed=4)))
t.sakka(pep[2], 'natural')       # 下のサラミだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=J, amp=dict(head=.4, body=.8),
        bind={dough: 'Chest', cheese: 'Chest', **{i: 'Chest' for i in drips}, **{i: 'Chest' for i in pep}, arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'junkfood_pizza'], check=True)
