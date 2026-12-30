# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# トラ: 骨タイプ quad（4足）。顔レベル3、体レベル5。だいだいの体に、先の細いこげ茶のしま。ほおと胸は白木
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('tiger')
def tri(white, stripe):
    """だいだいの地に、白木の所と、しま（しまが上）"""
    o, w, d = color('orange'), color('natural'), color('darkbrown')
    return lambda p: np.where(stripe(p)[:, None], d, np.where(white(p)[:, None], w, o))
cl = lambda x: np.clip(x, 0, 1)
def bst(p):      # 背中から脇腹へ下りる、先細りのしま
    s = np.zeros(len(p), bool)
    for y, z0 in ((-.05, -.06), (.085, -.11), (.215, -.04)): s |= np.abs(p[:,1]-y-.012*np.sin(p[:,2]*16)) < .034*cl((p[:,2]-z0)/.20)
    return s
body = t.add(ball(.255, .33, .225, 5, k=6), tri(lambda p: (p[:,1] < -.12) & (np.abs(p[:,0]) < .15), bst), at=(0, .13, .335), grain='y', wear=.15)
def hst(p):
    x, y, z = np.abs(p[:,0]), p[:,1], p[:,2]; f = y < .02
    s = f & (x < .026*cl((z-.085)/.09)) & (z > .085)                                              # おでこの真ん中
    s |= f & (np.abs(x-.095-.10*(z-.12)) < .024*cl((z-.115)/.08))                                 # その両わき
    for z0 in (-.005, -.105): s |= np.abs(z-z0-.10*(x-.26)) < .027*cl((x-.225)/.09)*cl((.12-y)/.10)      # ほお
    for z0 in (.12, .01): s |= np.abs(z-z0) < .028*cl((x-.09)/.12)*cl((y-.17)/.06)                  # 後ろ頭の両わき
    return s
hwh = lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.125)/.125, (p[:,2]+.135)/.095) < 1)
face = tri(hwh, hst)
head = t.add(ball(.35, .335, .265, 3, n=2.2, k=9), face, at=(0, -.155, .625), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0], p[:,2]+.008) < .058), 'natural', 'orange')
ring = [(.108*math.cos(a), .102*math.sin(a)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]
ear = t.add(plate(ring, .105, .03, n=1, seg=1), inner, at=(.24, -.15, .845), rot=(0, 34, 0), mirror=True, wear=.15)
t.add(ball(.112, .070, .074, 0, n=2.2, k=4), 'natural', at=(0, -.475, .54), grain='x', wear=.15)
t.add(ball(.040, .024, .026, 0, n=2.2, k=2), 'ink', at=(0, -.539, .571), paint=True)
t.eye(head, .17, .60, .031)
lst = tri(lambda p: p[:,2] < -.9, lambda p: (np.abs(p[:,2]-.015) < .022*cl((np.abs(p[:,0])-.02)/.05)))
fore = t.add(ball(.088, .098, .115, 0, n=2.7, k=3, seat=.06), 'orange', at=(.135, -.06, .112), mirror=True, wear=.15)
hind = t.add(ball(.092, .105, .115, 0, n=2.7, k=3, seat=.06), 'orange', at=(.14, .30, .112), mirror=True, wear=.15)
P = [(0,.40,.36), (0,.54,.37), (0,.63,.48), (0,.65,.63), (0,.63,.74)]
band = two_tone(lambda p: ((p[:,2] > .455) & (p[:,2] < .515)) | ((p[:,2] > .575) & (p[:,2] < .635)) | (p[:,2] > .70), 'darkbrown', 'orange')
tail = t.add(tube(P, [.062, .062, .062, .062, .058], seg=9, n=2), band, grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.135,-.06,.21), 'LeftLowerArm': (.135,-.06,.12), 'LeftHand': (.135,-.06,.05),
  'LeftUpperLeg': (.14,.30,.21), 'LeftLowerLeg': (.14,.30,.12), 'LeftFoot': (.14,.30,.05), 'Tail': (0,.41,.36)}
t.paint(main='orange', sub='darkbrown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
bcol = tri(lambda p: (p[:,1] < -.12) & (np.abs(p[:,0]) < .15), lambda p: bst(p) & ~((p[:,0] > .02) & (p[:,1] > .135)))      # 蝶が読めるよう、継ぎ目の側だけ後ろのしまを抜く
t.sakka(body, *sakka.join(bcol, lambda p: p[:,1]-.178+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.06, .06), lambda p: p[:,0] > .03, w=.046))       # 左の脇腹、しまの後ろ
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.05), lambda p: p[:,1] > .02, w=.065))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave('orange', sakka.end(2, -.055)))
t.sakka(tail, *sakka.leave(band, sakka.end(2, .745, -1))); t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
