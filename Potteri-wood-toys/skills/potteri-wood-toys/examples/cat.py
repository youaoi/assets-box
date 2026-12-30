# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ネコ: 骨タイプ quad（4足）。顔レベル3、体レベル5。灰色のとら猫。三角の耳、額と背中のしま、立てた長いしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('cat')
GRAY = C(166,168,162); STR = C(104,106,104)
def coat(p, ys=(-.01, .11, .23)):
    c = np.broadcast_to(GRAY, p.shape).copy(); w = .034*np.clip((p[:,2]+.03)/.10, 0, 1)
    for y in ys: c[np.abs(p[:,1]-y) < w] = STR
    c[(p[:,1] < -.10) & (np.abs(p[:,0]) < .15) & (p[:,2] < .06)] = color('natural'); return c
body = t.add(ball(.25, .315, .22, 5, k=6), coat, at=(0, .13, .33), grain='y', wear=.15)
def face(p):
    c = np.broadcast_to(GRAY, p.shape).copy(); f = p[:,1] < .02; x = np.abs(p[:,0])
    for a, lo, w in ((0, .085, .024), (.085, .115, .021)): c[f & (np.abs(x-a) < w*np.clip((p[:,2]-lo)/.05, 0, 1))] = STR
    for z in (-.035, -.105): c[(x > .245) & (np.abs(p[:,2]-z-.10*(x-.29)) < .022*np.clip((x-.245)/.04, 0, 1)*np.clip((.10-p[:,1])/.16, 0, 1))] = STR      # ほおのしま
    c[(p[:,1] < 0) & ((p[:,0]/.165)**2+((p[:,2]+.150)/.092)**2 < 1)] = color('natural'); return c
head = t.add(ball(.36, .335, .262, 3, n=2.2, k=9), face, at=(0, -.155, .62), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.abs(p[:,0]) < .075-.50*(p[:,2]+.055)) & (p[:,2] > -.055), 'pink', GRAY)
tri = [(-.115,-.09), (0,-.10), (.115,-.09), (.085,.01), (.028,.115), (0,.135), (-.028,.115), (-.085,.01)]
ears = t.add(plate(tri, .10, .028, n=2, seg=1), inner, at=(.215, -.14, .885), rot=(0, 22, 0), mirror=True, wear=.15)
t.add(ball(.078, .050, .050, 0, n=2.2, k=3), 'natural', at=(0, -.482, .535), grain='x', wear=.15)
t.add(ball(.028, .018, .020, 0, n=2.2, k=2), 'ink', at=(0, -.525, .560), paint=True)
t.eye(head, .165, .585, .033)
fore = t.add(ball(.084, .094, .115, 0, n=2.7, k=3, seat=.06), GRAY, at=(.13, -.06, .112), mirror=True, wear=.15)
hind = t.add(ball(.09, .103, .115, 0, n=2.7, k=3, seat=.06), GRAY, at=(.137, .29, .112), mirror=True, wear=.15)
ring = two_tone(lambda p: (np.abs((p[:,2]-.55) % .13-.065) < .027) & (p[:,2] > .52), STR, GRAY)
tail = t.add(tube([(0,.39,.36), (0,.52,.40), (0,.585,.54), (0,.56,.72), (0,.60,.87)], [.058, .058, .056, .056, .052], seg=9, n=3), ring, grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.13,-.06,.21), 'LeftLowerArm': (.13,-.06,.12), 'LeftHand': (.13,-.06,.05),
  'LeftUpperLeg': (.137,.29,.21), 'LeftLowerLeg': (.137,.29,.12), 'LeftFoot': (.137,.29,.05), 'Tail': (0,.39,.36)}
t.paint(main=[GRAY], sub=[STR], wood=['natural', 'pink'])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(lambda p: coat(p, (-.01, .23)), lambda p: p[:,1]-.11+.006*np.sin(p[:,2]*14), lambda p: p[:,2], (-.06, .065), lambda p: p[:,0] > .03, w=.050))       # 左の脇腹、まん中のしまの代わり
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.05), lambda p: p[:,1] > .03, w=.065))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(GRAY, sakka.end(2, -.055)))
t.sakka(tail, *sakka.leave(ring, sakka.end(2, .845, -1))); t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
