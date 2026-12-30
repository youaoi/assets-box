# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ライオン: 骨タイプ quad（4足）。顔レベル3、体レベル5。花びら形の厚いたてがみの前に、低く離した目の丸い顔。しっぽの先に房
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('lion')
body = t.add(ball(.25, .32, .225, 5, k=6), 'yellow', at=(0, .16, .335), grain='y', wear=.15)
def light(i, ratio):
    """たてがみの丸い波を崩さないよう、ほかの部品だけ先に軽くする（全体が上限に収まれば、エンジンは一律に減らさない）"""
    for o, *_ in t.parts[i:i+1+(i in t.pair)]:
        bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
light(body, .45)
lobe = []
for a in np.linspace(0, 2*math.pi, 36, endpoint=False):      # 丸い花びら9枚
    r = .930+.105*abs(math.sin(4.5*a))**.75; lobe.append((.392*r*math.sin(a), .372*r*math.cos(a)))
mane = t.add(plate(lobe, .38, .16, n=1, seg=2), 'rust', at=(0, -.075, .645), grain='x', wear=.15)
head = t.add(ball(.295, .25, .245, 3, n=2.2, k=7), 'yellow', at=(0, -.235, .625), grain='x', wear=.15); light(head, .47)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0], p[:,2]+.008) < .050), 'natural', 'yellow')
ring = [(.092*math.cos(a), .088*math.sin(a)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]
ear = t.add(plate(ring, .10, .03, n=1, seg=1), inner, at=(.235, -.225, .865), rot=(0, 38, 0), mirror=True, wear=.15); light(ear, .75)
muz = t.add(ball(.112, .070, .076, 0, n=2.2, k=4), 'natural', at=(0, -.468, .545), grain='x', wear=.15); light(muz, .5)
t.add(ball(.042, .024, .027, 0, n=2.2, k=2), 'ink', at=(0, -.532, .578), paint=True)
t.eye(head, .155, .605, .031)
fore = t.add(ball(.088, .098, .115, 0, n=2.7, k=3, seat=.06), 'yellow', at=(.135, -.05, .112), mirror=True, wear=.15); light(fore, .50)
hind = t.add(ball(.092, .105, .115, 0, n=2.7, k=3, seat=.06), 'yellow', at=(.14, .32, .112), mirror=True, wear=.15); light(hind, .50)
tail = t.add(tube([(0,.42,.36), (0,.55,.36), (0,.63,.46), (0,.65,.58)], [.050, .046, .046, .046], seg=8, n=2), 'yellow', grain='z', wear=.15); light(tail, .5)
tuft = t.add(ball(.080, .080, .105, 4, k=3), 'rust', at=(0, .655, .655), grain='z', wear=.15); light(tuft, .7)
JOINTS = {'Hips': (0,.32,.30), 'Spine': (0,.29,.30), 'Chest': (0,.12,.36), 'UpperChest': (0,-.01,.40), 'Neck': (0,-.01,.44), 'Head': (0,-.05,.47),
  'LeftShoulder': (.10,-.05,.28), 'LeftUpperArm': (.135,-.05,.21), 'LeftLowerArm': (.135,-.05,.12), 'LeftHand': (.135,-.05,.05),
  'LeftUpperLeg': (.14,.32,.21), 'LeftLowerLeg': (.14,.32,.12), 'LeftFoot': (.14,.32,.05), 'Tail': (0,.43,.36)}
t.paint(main='yellow', sub='rust')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join('yellow', lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .08), lambda p: p[:,0] > .03, w=.052))       # 左の脇腹
t.sakka(mane, *sakka.join('rust', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.12, -.06), lambda p: p[:,1] > .04, w=.068))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave('yellow', sakka.end(2, -.055)))
t.sakka(head, mark=sakka.brush()); t.sakka(tail, mark=sakka.brush()); t.sakka(tuft, *sakka.leave('rust', sakka.end(2, .045, -1)))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail', tuft: 'Tail'})
