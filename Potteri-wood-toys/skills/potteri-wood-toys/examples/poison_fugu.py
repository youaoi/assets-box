# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# フグ: 骨タイプ fish。レベル3。まん丸にふくらんだ体、丸いとげ、小さなひれ、ちょこんとした口
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_fugu')
B, D = C(134,172,164), C(84,122,120)
SP = [(0,.1,1,.17), (.62,.35,.72,.15), (-.62,.35,.72,.15), (0,.85,.6,.16), (.75,.8,.25,.13), (-.75,.8,.25,.13), (.42,-.45,.8,.11), (-.42,-.45,.8,.11)]
def skin(p):
    q = p/np.array([.44,.44,.41]); q = q/np.linalg.norm(q, axis=1)[:, None]; d = np.zeros(len(p), bool)
    for x, y, z, r in SP: c = np.array([x,y,z]); d |= np.linalg.norm(q-c/np.linalg.norm(c), axis=1) < r
    return np.where((p[:,2] < -.06+.10*np.clip(-p[:,1]/.44, -1, 1))[:, None], color('natural'), np.where(d[:, None], D, B))
body = t.add(ball(.44, .44, .41, 3, n=2.05, k=8, seat=.05), skin, at=(0, 0, .41), grain='x', wear=.15)
t.eye(body, .215, .445, .042)
mth = t.add(ball(.082, .042, .042, 0, k=3), D, at=(0, -.440, .335), grain='x', wear=.15)
spike = lathe([(.042,-.03), (.040,.02), (.017,.10), (0,.107)], seg=6, n=1); sp = []
for x, y, z, m in ((0,-.42,.9,0), (0,.30,1,0), (.55,-.05,.9,1), (.95,-.35,.30,1), (.93,.35,.42,1), (.45,.75,.62,1), (.62,-.72,-.28,1), (.70,.72,-.15,1)):
    p, n = t.surf(body, (0, 0, .41), (x, y, z)); sp.append(t.add(spike, 'natural', matrix=Matrix.Translation(p) @ n.to_track_quat('Z','Y').to_matrix().to_4x4(), mirror=bool(m), wear=.15))
heart = [(0,-.055), (.09,.05), (.17,.15), (.25,.13), (.245,0), (.25,-.13), (.17,-.15), (.09,-.05)]
tl = t.add(plate(heart, .095, .027, n=1, seg=1), D, at=(0,.38,.40), rot=(0,0,90), grain='x', wear=.3)
fin = t.add(plate([(-.03,.055), (.08,.10), (.18,.075), (.205,-.01), (.15,-.08), (.03,-.075)], .085, .024, n=1, seg=1), D, at=(.415,.03,.37), rot=(-30,12,24), mirror=True, grain='x', wear=.3)
JOINTS = {'Hips': (0,.10,.40), 'Spine': (0,.05,.40), 'Head': (0,-.2,.41), 'LeftShoulder': (.3,.03,.38), 'LeftUpperArm': (.42,.03,.37), 'LeftLowerArm': (.50,.06,.36), 'LeftHand': (.58,.10,.35), 'Tail': (0,.41,.40)}
t.paint(main=B, sub=D)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(skin, lambda p: p[:,1]-.0+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.115, .245), lambda p: (p[:,0] > .05) & (p[:,2] > -.04), w=.05))       # 左の脇腹
t.sakka(tl, *sakka.leave(D, sakka.end(0, .185, -1))); t.sakka(fin, *sakka.leave(D, sakka.end(0, .145, -1)))
t.sakka(fin+1, 'natural')       # 右の胸びれだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='fish', joints=JOINTS, bind={**{i: 'Hips' for i in range(len(t.parts))}, **{i: 'Hips' for i in [body]}, tl: 'Tail', fin: 'LeftUpperArm', fin+1: 'RightUpperArm'})
