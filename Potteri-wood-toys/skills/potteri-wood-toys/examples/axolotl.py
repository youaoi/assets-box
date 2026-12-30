# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ウーパールーパー。顔レベル3、体レベル5。骨タイプ quad。平たく広い頭、左右3本ずつのえら、短い足、縦長の尾びれ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('axolotl'); P, G = C(226,170,156), C(200,98,86)
under = two_tone(lambda p: p[:,2] < -.075, 'natural', P)
def crisp(i):
    """薄い板は面ごとに陰影を付ける。なめらかにすると、縁だけ黒ずむ"""
    for q in t.parts[i:]: me = q[0].data; me.polygons.foreach_set('use_smooth', [False]*len(me.polygons)); me.update()
    return i
body = t.add(ball(.225, .36, .185, 5, k=6), under, at=(0, .16, .255), grain='y', wear=.15)
face = two_tone(lambda p: p[:,2] < -.165, 'natural', P)       # あごの下の白木
head = t.add(ball(.385, .315, .235, 3, n=2.25, k=8), face, at=(0, -.17, .47), grain='x', wear=.15)
t.eye(head, .235, .455, .031)
gills = [t.add(ball(w, .052, h, 0, n=2.35, k=3), G, at=(x, y, z), rot=(-14, a, 0), mirror=True, grain='z', wear=.15)
         for w, h, x, y, z, a in ((.064, .135, .275, -.06, .715, 32), (.066, .145, .405, -.05, .585, 64), (.060, .125, .415, -.05, .425, 98))]
fore = t.add(ball(.078, .098, .085, 0, n=2.6, k=3, seat=.06), P, at=(.185, -.06, .083), mirror=True, wear=.15)
hind = t.add(ball(.078, .098, .085, 0, n=2.6, k=3, seat=.06), P, at=(.185, .33, .083), mirror=True, wear=.15)
F = [(-.02, -.09), (.12, -.11), (.27, -.085), (.38, .0), (.415, .12), (.36, .225), (.23, .25), (.09, .195), (-.04, .10)]
fin = lambda p: np.where((((p[:,0]+.02)/.30)**2+((p[:,2]-.01)/.085)**2 < 1)[:, None], P, G)      # しんは体の色、ふちはえらの色
tail = crisp(t.add(plate(F, .10, .03, n=2, seg=1), fin, at=(0, .42, .27), rot=(0, 0, 90), grain='x', wear=.15))
JOINTS = {'Hips': (0,.32,.24), 'Spine': (0,.28,.24), 'Chest': (0,.10,.28), 'UpperChest': (0,-.02,.31), 'Neck': (0,-.03,.34), 'Head': (0,-.06,.36),
  'LeftShoulder': (.12,-.05,.20), 'LeftUpperArm': (.185,-.06,.15), 'LeftLowerArm': (.185,-.06,.09), 'LeftHand': (.185,-.06,.04),
  'LeftUpperLeg': (.185,.33,.15), 'LeftLowerLeg': (.185,.33,.09), 'LeftFoot': (.185,.33,.04), 'Tail': (0,.44,.27)}
t.paint(main=P, sub=G)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(under, lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.02, .09), lambda p: p[:,0] > .02, w=.046))       # 左の脇腹
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.04), lambda p: p[:,1] > .02, w=.06))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(P, sakka.end(2, -.03)))
t.sakka(tail, *sakka.leave(fin, sakka.end(0, .31, -1)))
t.sakka(gills[0]+1, 'natural')       # 右のいちばん上のえらだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, amp=dict(head=.7, body=.6), bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
