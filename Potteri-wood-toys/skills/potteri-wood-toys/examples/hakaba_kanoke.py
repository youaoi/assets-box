# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 棺おけ。硬い体レベル0〜2。骨タイプ stand の硬い動き。ふたの窓から中の住人がのぞき、手足だけ外へ出ている
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hakaba_kanoke'); B, L, S = color('darkbrown'), color('darkbrown')*1.28, C(146,176,158)
def hexa(pts, th, col, at, seg=1):
    i = t.add(plate(pts, th, .032, n=1, seg=seg), col, at=at, grain='z', wear=.5); me = t.parts[i][0].data
    me.polygons.foreach_set('use_smooth', [False]*len(me.polygons)); return i      # 平らな面のままにする。なめらかにすると、継ぎ目の下が黒く焼ける
low = [(-.190,0), (.190,0), (.318,.475), (-.318,.475)]; up = [(-.320,0), (.320,0), (.345,.05), (.200,.40), (-.200,.40), (-.345,.05)]
s = lambda q, k, c: [(x*k, c+(z-c)*k) for x, z in q]
body = hexa(low, .41, B, (0, .03, .10)); lid = hexa(s(low, .90, .25), .10, L, (0, -.190, .10))
head = hexa(up, .42, B, (0, .03, .555))
WIN = lambda p: np.hypot(p[:,0]/.172, (p[:,2]-.175)/.142)
def peek(p):
    c = np.broadcast_to(L, p.shape).copy(); c[WIN(p) < 1] = color('ink')
    c[(WIN(p) < 1) & (np.hypot(p[:,0]/.150, (p[:,2]-.115)/.128) < 1)] = S; return c
lid2 = hexa(s(up, .90, .19), .10, peek, (0, -.200, .555))
t.eye(lid2, .072, .710, .030)
stud = [t.add(ball(.030, .022, .030, 0, k=2), S, at=(x, -.243, z), mirror=True, grain='x', wear=.15) for x, z in ((.232, .625),)]
hand = t.add(ball(.078, .092, .078, 0, n=2.3, k=3), S, at=(.345, -.10, .455), mirror=True, grain='x', wear=.15)
foot = t.add(ball(.105, .150, .078, 0, n=2.6, k=3, seat=.06), S, at=(.125, -.09, .075), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,.02,.14), 'Spine': (0,.02,.20), 'Chest': (0,.02,.30), 'UpperChest': (0,.02,.46), 'Neck': (0,.02,.54), 'Head': (0,.02,.57),
  'LeftShoulder': (.16,0,.50), 'LeftUpperArm': (.28,-.03,.50), 'LeftLowerArm': (.345,-.10,.455), 'LeftHand': (.37,-.14,.42),
  'LeftUpperLeg': (.125,0,.16), 'LeftLowerLeg': (.125,0,.11), 'LeftFoot': (.125,0,.05)}
t.paint(main=[C(146,93,65), B, L], sub=S)       # 先頭は色替えの基準の色（部品には使わない）。明るい方の色から決め、しろ・きいろに替えても木目が残るようにする
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(lid, *sakka.join(L, lambda p: p[:,0]-.02+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (.23,), lambda p: p[:,1] < 0, w=.062, line=sakka.end(2, .062)))
t.sakka(head, *sakka.join(B, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.30, .13), lambda p: p[:,1] > .15, w=.066))       # うしろ
t.sakka(body, *sakka.leave(B, sakka.end(2, .045, seed=4))); t.sakka(lid2, mark=sakka.brush())
t.sakka(foot, *sakka.leave(S, sakka.end(1, -.085, seed=4))); t.sakka(hand+1, 'natural')       # 右手だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, hard=True, amp=dict(head=.6, body=.7, arm=.7), bind={body: 'Chest', lid: 'Chest', hand: 'LeftUpperArm', foot: 'LeftLowerLeg'})
