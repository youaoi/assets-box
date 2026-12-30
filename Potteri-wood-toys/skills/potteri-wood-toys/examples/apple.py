# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# リンゴ。ぽってりレベル3。低めの丸に広いくぼみ、太く短いヘタ、大小2枚のふっくらした葉
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('apple'); R = .43
body = t.add(ball(.475, .462, R, 3, n=2.2, k=9, dimple=(.17, .19), seat=.03), 'red', at=(0, 0, R), grain='x', wear=.2)
t.add(tube([(0,0,.60), (.0,0,.77), (-.04,0,.90)], [.05, .047, .06], seg=8, n=2), 'brown', grain='z')
big = [(0,0), (.05,.095), (.17,.145), (.29,.105), (.345,.0), (.27,-.085), (.15,-.105), (.045,-.07)]
leaf = t.add(plate(big, .10, .028, n=2, seg=1), 'green', at=(.01,-.02,.80), rot=(-28,-24,14), grain='x')
small = [(x*.62, z*.68) for x, z in big]
leaf2 = t.add(plate(small, .085, .024, n=2, seg=1), 'green', at=(-.01,-.015,.815), rot=(-28,40,166), grain='x')
JOINTS = {'Hips': (0,0,.12), 'Spine': (0,0,.24), 'Chest': (0,0,.40), 'UpperChest': (0,0,.54), 'Neck': (0,0,.64), 'Head': (0,0,.69)}
t.paint(main='red', sub='green')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
AZ = math.radians(30); ang = lambda p: np.arctan2(p[:,1], p[:,0])
LN = lambda p: p[:,2]+.27-sakka.wob(np.cos(ang(p)), 3, .017, 3.5)-sakka.wob(np.sin(ang(p)), 8, .017, 3.5)       # 底の塗り残し
seam = lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.012*np.sin(p[:,2]*9)       # 本人の左前を通る継ぎ目
t.sakka(body, *sakka.join('red', seam, lambda p: p[:,2], (-.12, .12), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, line=LN))
t.sakka(leaf, mark=sakka.brush(seed=9)); t.sakka(leaf2, 'natural')
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', joints=JOINTS, bind={body: 'round'})
