# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ソーダのゾウ: 骨タイプ quad。倒れたカップが胴、ドームのふたが顔（レベル3）、曲がるストローが鼻、レモンの輪切りが耳
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_soda'); P, W, S = 'purple', C(238,224,204), C(203,96,72)
band = two_tone(lambda p: np.abs(p[:,2]-.23) < .065, 'natural', P)
cup = t.add(lathe([(0,0), (.205,0), (.235,.03), (.262,.22), (.295,.45), (.30,.52), (0,.52)], 20, 1), band, at=(0, .52, .375), rot=(90, 0, 0), grain='x', wear=.2)
rim = t.add(lathe([(0,0), (.325,0), (.345,.02), (.345,.075), (.325,.095), (0,.095)], 20, 1), W, at=(0, .07, .40), rot=(90, 0, 0), grain='x', wear=.2)
head = t.add(ball(.315, .30, .295, 3, n=2.1, k=7), W, at=(0, -.10, .425), grain='x', wear=.15)
ST = two_tone(lambda p: ((p[:,1]*-1+p[:,2]*1.0)*7.5 % 1) < .5, S, 'natural')
straw = t.add(tube([(0,-.33,.47), (0,-.50,.455), (0,-.60,.50), (0,-.63,.60), (0,-.63,.82)], [.062, .062, .062, .062, .062], seg=10, n=2), ST, grain='z', wear=.15)
t.eye(head, .165, .455, .036)
def lemon(p):
    q = np.hypot(p[:,0], p[:,2]); a = np.arctan2(p[:,2], p[:,0]); seg = np.abs(((a/(2*math.pi)*7) % 1)-.5) > .43
    return np.where((q > .150)[:,None], color('yellow'), np.where(((q > .128) | (seg & (q > .02)))[:,None], color('natural'), color(C(242,196,96))))
ear = t.add(plate([(.178*math.cos(a), .178*math.sin(a)) for a in np.linspace(0, 2*math.pi, 18, endpoint=False)], .08, .022, n=1, seg=1), lemon, at=(.355, -.02, .60), rot=(0, 0, 20), mirror=True, grain='x', wear=.15)
fore = t.add(ball(.095, .105, .125, 0, n=2.8, k=3, seat=.06), P, at=(.155, .02, .120), mirror=True, wear=.15)
hind = t.add(ball(.095, .105, .125, 0, n=2.8, k=3, seat=.06), P, at=(.145, .415, .120), mirror=True, wear=.15)
tail = t.add(ball(.060, .060, .075, 5, k=3), P, at=(0, .565, .43), wear=.15)
J = {'Hips': (0,.42,.32), 'Spine': (0,.38,.32), 'Chest': (0,.22,.37), 'UpperChest': (0,.10,.39), 'Neck': (0,.07,.40), 'Head': (0,.05,.40),
  'LeftShoulder': (.10,.02,.30), 'LeftUpperArm': (.155,.02,.22), 'LeftLowerArm': (.155,.02,.13), 'LeftHand': (.155,.02,.05),
  'LeftUpperLeg': (.145,.415,.22), 'LeftLowerLeg': (.145,.415,.13), 'LeftFoot': (.145,.415,.05), 'Tail': (0,.51,.43)}
t.paint(main=P, sub='yellow')
t.sakka(cup, *sakka.join(band, lambda p: p[:,1]+.02+.007*np.sin(p[:,2]*20), lambda p: p[:,2], (.23,), lambda p: (p[:,0] > 0), w=.052, key=P))
t.sakka(head, mark=sakka.brush(k=.055))
for i in (fore, hind): t.sakka(i, *sakka.leave(P, sakka.end(2, -.06)))
t.sakka(tail, 'natural')       # しっぽのしずくだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=J, amp=dict(head=.45, body=.6),
        bind={cup: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
if __name__ == '__main__' and not FAST:       # ふたの縁の上の、星形のしわを直す
    import hosen_naoshi; hosen_naoshi.naosu(sys.argv[1] if len(sys.argv) > 1 else 'out', 'junkfood_soda', [((-.105, .712, -.02), .10, 1.2)])
