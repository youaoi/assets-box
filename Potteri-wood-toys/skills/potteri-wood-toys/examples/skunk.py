# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# スカンク。顔レベル3、体レベル5。骨タイプ quad。鼻すじから背中、しっぽまで続く白い帯と、立てた大きなしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('skunk')
BLK, WHT = C(92,82,84), C(240,226,204)       # 墨色（目より明るい）と、塗った白
back = two_tone(lambda p: (p[:,2] > .03) & (np.abs(p[:,0]) < .135), WHT, BLK)
body = t.add(ball(.25, .32, .22, 5, k=6), back, at=(0, .13, .33), grain='y', wear=.15)
def face(p):       # 鼻すじの帯は上へ行くほど広い。口元からほおは白く、目がその縁に乗る
    x, z, f = np.abs(p[:,0]), p[:,2], p[:,1] < .05
    w = (x < .030+.085*np.clip((z+.06)/.28, 0, 1)) & ((p[:,1] < 0) | (z > 0))
    ck = f & ((np.hypot((x-.13)/.155, (z+.105)/.105) < 1) | ((x < .14) & (z < -.08) & (p[:,1] < -.12)))
    return np.where((w | ck)[:,None], WHT, BLK)
head = t.add(ball(.345, .335, .262, 3, n=2.2, k=8), face, at=(0, -.155, .615), grain='x', wear=.15)
ring = [(.092*math.cos(a), .088*math.sin(a)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0], p[:,2]+.008) < .050), WHT, BLK)
ear = t.add(plate(ring, .10, .03, n=1, seg=1), inner, at=(.235, -.15, .825), rot=(0, 32, 0), mirror=True, wear=.15)
t.add(ball(.095, .075, .065, 0, n=2.2, k=4), WHT, at=(0, -.475, .525), grain='x', wear=.15)
t.add(ball(.037, .024, .026, 0, n=2.2, k=2), 'ink', at=(0, -.542, .552), paint=True)
t.eye(head, .175, .575, .031)
fore = t.add(ball(.088, .098, .115, 0, n=2.7, k=3, seat=.06), BLK, at=(.135, -.06, .112), mirror=True, wear=.15)
hind = t.add(ball(.092, .105, .115, 0, n=2.7, k=3, seat=.06), BLK, at=(.14, .30, .112), mirror=True, wear=.15)
tail = t.add(tube([(0,.36,.34), (0,.52,.38), (0,.62,.56), (0,.60,.80), (0,.68,1.0), (0,.80,.98)], [.08, .135, .19, .205, .165, .09], seg=10, n=3), two_tone(lambda p: p[:,1] > np.interp(p[:,2], [.34, .56, .80, 1.0], [.50, .655, .635, .60]), WHT, BLK), grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.135,-.06,.21), 'LeftLowerArm': (.135,-.06,.12), 'LeftHand': (.135,-.06,.05),
  'LeftUpperLeg': (.14,.30,.21), 'LeftLowerLeg': (.14,.30,.12), 'LeftFoot': (.14,.30,.05), 'Tail': (0,.39,.35)}
t.paint(main=BLK, sub=WHT)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(back, lambda p: p[:,1]-.06+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.07, .06), lambda p: (p[:,0] > .03) & (p[:,2] < .13), w=.050))       # 左の脇腹
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.09), lambda p: p[:,1] > 0, w=.065, key=BLK))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(BLK, sakka.end(2, -.055)))
t.sakka(tail, mark=sakka.brush()); t.sakka(ear+1, 'natural')       # 右耳だけ白木
# 背の高いしっぽが、前へ振れたときに後頭部へ食い込むので、前へ倒す角度だけ小さくする
import motions; _drive = motions.drive
def drive(*a, **k):
    K = _drive(*a, **k); p, y, r = K['Tail']; K['Tail'] = (p*0.45 if p > 0 else p, y, r); return K
motions.drive = drive
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'}, amp=dict(body=.8))
