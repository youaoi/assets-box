# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# カップめんダコ: 骨タイプ jelly。さかさのカップがレベル2のかさ、めんが8本の足。割りばしの触角と、なるとの髪かざり
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_ramen'); B, N = 'blue', C(236,190,104)
wave = two_tone(lambda p: np.abs(p[:,2]-.115-.022*np.sin(np.arctan2(p[:,1], p[:,0])*9)) < .035, 'natural', B)
cup = t.add(lathe([(0,.0), (.36,.0), (.425,.012), (.435,.05), (.415,.085), (.385,.10), (.345,.30), (.315,.44), (.285,.485), (0,.50)], 20, 1), wave, at=(0, 0, .40), grain='x', wear=.2)
t.eye(cup, .150, .650, .042)
st = t.add(tube([(.07,.03,.86), (.115,.03,1.04), (.165,.03,1.24)], [.034, .036, .040], seg=8, n=1), C(196,96,72), mirror=True, wear=.15)
def swirl(p):
    q = np.hypot(p[:,0], p[:,2]); a = np.arctan2(p[:,2], p[:,0]); return (p[:,1] < -.02) & (q < .098) & (q > .012) & (np.abs(((q/.050-a/(2*math.pi)) % 1)-.5) < .20)
NA = [((.135+.014*math.cos(a*9))*math.cos(a), (.135+.014*math.cos(a*9))*math.sin(a)) for a in np.linspace(0, 2*math.pi, 27, endpoint=False)]
naru = t.add(plate(NA, .075, .018, n=1, seg=1), two_tone(swirl, C(214,120,122), C(244,234,216)), at=(-.275, -.205, .86), rot=(-20, -12, -34), grain='x', wear=.15)
legs, bind = [], {cup: 'UpperChest'}
for a, b in ((20, 'LeftUpperArm'), (66, 'LeftUpperArm'), (112, 'LeftUpperLeg'), (158, 'LeftUpperLeg')):
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a)); P = lambda q, z, w=0: (q*s+w*c, q*c-w*s, z)
    l = t.add(tube([P(.23, .44), P(.285, .27, .02), P(.335, .13, -.02), P(.43, .066, .0), P(.53, .095, .03)], [.066, .066, .068, .066, .062], seg=7, n=1), N, mirror=True, wear=.15)
    legs.append(l); bind[l] = b
J = {'Hips': (0,0,.40), 'UpperChest': (0,0,.52), 'Head': (0,0,.82), 'LeftShoulder': (.1,-.1,.46), 'LeftUpperArm': (.15,-.15,.43), 'LeftLowerArm': (.20,-.20,.25), 'LeftHand': (.25,-.25,.06),
  'LeftUpperLeg': (.15,.15,.43), 'LeftLowerLeg': (.20,.20,.25), 'LeftFoot': (.25,.25,.06)}
t.paint(main=B, sub=N)
AZ = math.radians(62)
t.sakka(cup, *sakka.join(wave, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.008*np.sin(p[:,2]*18), lambda p: p[:,2], (.24, .38), lambda p: (p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05) & (p[:,2] > .16), w=.050))
for i in legs: t.sakka(i, *sakka.leave(N, lambda p: .45-np.hypot(p[:,0], p[:,1])-sakka.wob(p[:,2]+p[:,0], 5, .012, 9)))
t.sakka(st+1, 'natural')       # 右の割りばしだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='jelly', joints=J, bind=bind)
