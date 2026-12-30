# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# スフィンクス。顔レベル3、体レベル5。骨タイプ quad。伏せたライオンの体、しま模様の頭巾、あごひげ、前へ伸ばした前足
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_sphinx'); A, D, B = C(226,176,104), C(190,138,76), C(86,116,146)
def CO(p):      # 胸の首かざり: 青と金の輪
    z = p[:,2]; c = np.broadcast_to(color(A), p.shape).copy(); c[z > -.070] = color(B); c[(np.abs(z+.035) < .015) | (np.abs(z-.035) < .015)] = color('yellow'); return c
body = t.add(ball(.265, .350, .205, 5, k=5, seat=.05), A, at=(0, .15, .205), grain='y', wear=.15)
chest = t.add(ball(.205, .175, .195, 5, k=3), CO, at=(0, -.105, .290), grain='x', wear=.15)
def NM(p):      # 頭巾: 顔のまわりから後ろまで、青と金のしま
    x, y, z = p[:,0], p[:,1], p[:,2]; f = (y < -.02) & ((x/.225)**2+((z+.062)/.190)**2 < 1)
    s = np.abs(((z-.55*np.abs(x)*np.clip((.16-y)/.32, 0, 1)+.3)/.092) % 1-.5) < .25; c = np.where(s[:,None], color(B), color('yellow'))
    c[(z > .085) & (z < .125) & (y < .05)] = color('yellow'); c[f] = color(A); return c
head = t.add(ball(.325, .305, .270, 3, n=2.3, k=6), NM, at=(0, -.10, .645), grain='x', wear=.15)
FL = lambda p: np.where((np.abs((p[:,2]/.082) % 1-.5) < .25)[:,None], color(B), color('yellow'))
flap = t.add(plate([(.0,.17), (.075,.13), (.135,-.02), (.150,-.17), (.085,-.215), (-.02,-.205), (-.045,-.03)], .115, .03, n=1, seg=1), FL, at=(.255, -.115, .545), rot=(0, 0, 12), mirror=True, grain='x', wear=.15)
t.eye(head, .135, .612, .034)
nose = t.add(ball(.036, .032, .028, 0, k=2), D, at=(0, -.405, .575), grain='x', wear=.15)
beard = t.add(tube([(0,-.340,.435), (0,-.385,.365), (0,-.410,.295)], [.046, .050, .058], seg=8, n=1), two_tone(lambda p: np.abs((p[:,2]/.05) % 1-.5) < .22, 'yellow', B), grain='z', wear=.15)
snake = t.add(ball(.040, .045, .070, 5, k=2), 'red', at=(0, -.330, .835), rot=(-14, 0, 0), wear=.15)
fore = t.add(ball(.092, .235, .080, 0, n=2.7, k=3, seat=.06), A, at=(.150, -.330, .078), mirror=True, grain='y', wear=.15)
hind = t.add(ball(.105, .185, .135, 3, n=2.4, k=3, seat=.10), A, at=(.225, .300, .132), mirror=True, grain='y', wear=.15)
tail = t.add(tube([(0,.44,.20), (0,.565,.23), (0,.61,.36), (0,.555,.475)], [.046, .045, .045, .046], seg=8, n=1), A, grain='z', wear=.15)
tuft = t.add(ball(.070, .070, .085, 3, k=2), B, at=(0, .535, .520), rot=(20, 0, 0), wear=.15)
JOINTS = {'Hips': (0,.30,.20), 'Spine': (0,.26,.22), 'Chest': (0,.10,.28), 'UpperChest': (0,-.02,.33), 'Neck': (0,-.05,.37), 'Head': (0,-.07,.40),
  'LeftShoulder': (.11,-.12,.19), 'LeftUpperArm': (.15,-.17,.155), 'LeftLowerArm': (.15,-.27,.09), 'LeftHand': (.15,-.45,.06),
  'LeftUpperLeg': (.20,.33,.19), 'LeftLowerLeg': (.22,.30,.12), 'LeftFoot': (.22,.20,.05), 'Tail': (0,.44,.20)}
t.paint(main=[A, D], sub=[B], wood=['natural', 'yellow'])
# 作家性版（_sakka）
t.sakka(body, *sakka.join(A, lambda p: p[:,1]+.030+.006*np.sin(p[:,2]*14), lambda p: p[:,2], (.075,), lambda p: p[:,0] > .03, w=.050))
def NK(p): c = NM(p); c[(p[:,1] > .02) & (np.abs(p[:,0]) < .105)] = color('yellow'); return c      # 継ぎ目のまわりだけ、しまを抜く
t.sakka(head, *sakka.join(NK, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.07), lambda p: p[:,1] > .02, w=.064))
t.sakka(fore, *sakka.leave(A, sakka.end(1, -.150, seed=6), ax=1)); t.sakka(hind, *sakka.leave(A, sakka.end(2, -.085, seed=4)))
t.sakka(tuft, 'natural')       # しっぽの房だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='quad', joints=JOINTS, amp=dict(head=.6, body=.5, leg=.4), bind={body: 'Spine', chest: 'UpperChest', fore: 'LeftUpperArm', hind: 'Hips', hind+1: 'Hips', tail: 'Tail', tuft: 'Tail'})
