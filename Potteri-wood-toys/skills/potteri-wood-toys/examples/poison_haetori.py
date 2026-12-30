# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ハエトリグサ: 骨タイプ stand（鉢＝腰、茎＝胴、葉＝腕、二枚貝のような口＝頭。足はない）。頭レベル2。大きく開いた赤い口、丸い歯、鉢植え
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_haetori')
G, DG, R, POT = C(150,158,92), C(118,126,72), C(198,92,84), C(178,104,72)
pot = t.add(lathe([(0,0), (.155,0), (.185,.03), (.225,.215), (.262,.225), (.265,.30), (.225,.315), (0,.325)], seg=14, n=1), POT, wear=.3)
stem = t.add(tube([(0,.02,.28), (0,.05,.40), (0,.03,.52)], [.085, .07, .085], seg=8, n=1), DG, grain='z', wear=.15)
leafP = [(-.02,-.05), (.09,-.095), (.23,-.12), (.36,-.075), (.415,.015), (.36,.095), (.22,.125), (.08,.08), (-.03,.045)]
leaf = t.add(plate(leafP, .085, .024, n=1, seg=1), DG, at=(.07, -.04, .345), rot=(24, -6, -20), mirror=True, grain='x', wear=.15)
# 口は、奥のちょうつがいで開いた上下2枚。歯はそれぞれの縁に沿わせる
U = place((0,.02,.80), (-17,0,0)); D = place((0,.02,.575), (13,0,0))
mouth = lambda z, s: two_tone(lambda p: (s*(p[:,2]-z) < 0) & ((p[:,0]/.335)**2+(p[:,1]/.30)**2 < 1), R, G)
up = t.add(ball(.40, .355, .215, 0, n=2.15, k=7), mouth(-.06, 1), matrix=U, grain='x', wear=.15)
lo = t.add(ball(.385, .345, .125, 0, n=2.15, k=6), mouth(.02, -1), matrix=D, grain='x', wear=.15)
t.eye(up, .205, .87, .036)
tooth = lathe([(.036,0), (.033,.05), (.016,.095), (0,.10)], seg=6, n=1)
for a in (13, 40, 68):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    t.add(tooth, 'natural', matrix=U @ place((.345*s, -.305*c, -.075), (180, 0, 0)), mirror=True, wear=.15)
for a in (0, 27, 54):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    t.add(tooth, 'natural', matrix=D @ place((.325*s, -.29*c, .045)), mirror=a > 0, wear=.15)
JOINTS = {'Hips': (0,.02,.16), 'Spine': (0,.02,.30), 'Chest': (0,.04,.38), 'UpperChest': (0,.04,.44), 'Neck': (0,.04,.49), 'Head': (0,.05,.54),
  'LeftShoulder': (.02,-.0,.38), 'LeftUpperArm': (.07,-.03,.38), 'LeftLowerArm': (.22,-.06,.45), 'LeftHand': (.36,-.09,.51)}
t.paint(main=[G, DG], sub=R)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
PH = lambda p: np.arctan2(p[:,2], -p[:,1])       # 頭のてっぺんを前から後ろへ
t.sakka(up, *sakka.join(mouth(-.06, 1), lambda p: p[:,0]+.010*np.sin(PH(p)*6), lambda p: PH(p)*.27, (.27, .45, .63), lambda p: p[:,2] > .0))
t.sakka(lo, mark=sakka.brush()); t.sakka(pot, *sakka.leave(POT, sakka.end(2, .05)))
t.sakka(leaf, *sakka.leave(DG, sakka.end(0, .29, -1))); t.sakka(leaf+1, 'natural')       # 右の葉だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={pot: 'Hips', stem: 'spine', leaf: 'LeftUpperArm'}, amp=dict(arm=.25, head=.8, body=.8))      # 葉は腕の骨。大きく上げると下のあごを突き抜けて口に出る
