# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ゾウ: 骨タイプ quad（4足）。顔レベル3、体レベル5。大きな丸い耳と、先が前へ上がる太い鼻。短いきば
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('elephant')
body = t.add(ball(.275, .33, .245, 5, k=5), 'blue', at=(0, .17, .36), grain='y', wear=.15)
head = t.add(ball(.30, .30, .265, 3, n=2.2, k=7), 'blue', at=(0, -.14, .655), grain='x', wear=.15)
EO = [(.035+(.185+.02*math.sin(a))*math.cos(a), .240*math.sin(a)) for a in np.linspace(0, 2*math.pi, 14, endpoint=False)]      # 上がやや広い丸
def inn(p): return (p[:,1] < -.02) & (np.hypot((p[:,0]-.045)/.128, (p[:,2]-.005)/.172) < 1)
ear = t.add(plate(EO, .085, .03, n=1, seg=1), two_tone(inn, 'pink', 'blue'), at=(.365, -.125, .665), rot=(0, 0, 20), mirror=True, wear=.15)
trunk = t.add(tube([(0,-.36,.60), (0,-.475,.55), (0,-.515,.450), (0,-.555,.360), (0,-.635,.335), (0,-.690,.390)], [.105, .098, .082, .072, .066, .064], seg=10, n=2), 'blue', grain='z', wear=.15)
tusk = t.add(ball(.036, .062, .036, 0, k=2), 'natural', at=(.135, -.43, .515), rot=(-14, 0, 0), mirror=True, grain='y', wear=.15)
t.eye(head, .165, .655, .032)
fore = t.add(ball(.100, .108, .130, 0, n=2.8, k=3, seat=.06), 'blue', at=(.145, -.04, .126), mirror=True, wear=.15)
hind = t.add(ball(.102, .110, .130, 0, n=2.8, k=3, seat=.06), 'blue', at=(.15, .345, .126), mirror=True, wear=.15)
tail = t.add(tube([(0,.47,.42), (0,.55,.38), (0,.58,.28)], [.046, .045, .050], seg=8, n=2), 'blue', grain='z', wear=.15)
JOINTS = {'Hips': (0,.34,.32), 'Spine': (0,.31,.32), 'Chest': (0,.14,.38), 'UpperChest': (0,.0,.42), 'Neck': (0,.0,.46), 'Head': (0,-.04,.50),
  'LeftShoulder': (.10,-.04,.30), 'LeftUpperArm': (.145,-.04,.23), 'LeftLowerArm': (.145,-.04,.13), 'LeftHand': (.145,-.04,.05),
  'LeftUpperLeg': (.15,.345,.23), 'LeftLowerLeg': (.15,.345,.13), 'LeftFoot': (.15,.345,.05), 'Tail': (0,.48,.42)}
t.paint(main='blue', sub='pink')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join('blue', lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .08), lambda p: p[:,0] > .03, w=.054))       # 左の脇腹
t.sakka(head, *sakka.join('blue', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.11, -.03), lambda p: p[:,1] > .02, w=.065))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave('blue', sakka.end(2, -.062)))
t.sakka(trunk, *sakka.leave('blue', lambda p: p[:,1]+.650-sakka.wob(p[:,0]+p[:,2], 5, .012, 9)))       # 鼻の先
t.sakka(ear, mark=sakka.brush()); t.sakka(tail, 'natural')       # しっぽだけ白木（耳は大きく、白木にすると目立ちすぎる）
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'},
        amp=dict(head=.45, body=.6))       # 鼻が床に当たらない大きさ
