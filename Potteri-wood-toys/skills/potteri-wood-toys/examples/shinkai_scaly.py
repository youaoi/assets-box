# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# スケーリーフット（鉄のうろこの巻貝）: 骨タイプ quad を使わず stand。レベル3。黒い巻貝、うろこの重なる足、のんきな顔
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('shinkai_scaly'); K, G, S = C(96, 90, 92), C(206, 162, 96), C(170, 104, 84)
foot = t.add(ball(.29, .42, .15, 3, n=2.4, k=5, seat=.06), S, at=(0, .02, .14), grain='y', wear=.15)
head = t.add(ball(.245, .225, .215, 3, n=2.15, k=6), 'natural', at=(0, -.37, .35), grain='x', wear=.15)
t.eye(head, .130, .335, .033)
ten = t.add(tube([(.10,-.38,.52), (.135,-.42,.61), (.19,-.47,.67)], [.040, .038, .060], seg=7, n=2), 'natural', mirror=True, wear=.15)
def scale(a, z, k, c, r):
    x, y = .30*k*math.sin(a), .02-.43*k*math.cos(a); return t.add(ball(r, .036, r*1.12, 0, n=2.3, k=2), c, at=(x, y, z), rot=(-24, 0, math.degrees(math.atan2(x/.30**2, -(y-.02)/.43**2))), mirror=abs(x) > .02, wear=.6)
low = [scale(a, .095, 1.04, K, .086) for a in np.radians([42, 71, 98, 125, 155])]
upr = [scale(a, .205, .97, G, .082) for a in np.radians([57, 85, 112, 140])]
band = lambda z: two_tone(lambda p: np.abs(p[:,2]-z-.10*p[:,0]) < .016, G, K)
shell = t.add(ball(.30, .315, .27, 3, n=2.1, k=6), band(-.03), at=(0, .11, .50), rot=(-8, 12, 0), grain='x', wear=.15)
whorl = t.add(ball(.215, .225, .175, 3, k=5), band(-.035), at=(.06, .15, .735), rot=(-8, 16, 0), grain='x', wear=.15)
tip = t.add(ball(.125, .13, .125, 3, k=4), G, at=(.105, .18, .905), rot=(-8, 20, 0), grain='x', wear=.15)
JOINTS = {'Hips': (0,.05,.10), 'Spine': (0,.05,.20), 'Chest': (0,.0,.24), 'UpperChest': (0,-.10,.26), 'Neck': (0,-.2,.28), 'Head': (0,-.25,.29)}
scales = low+upr; t.paint(main=K, sub=G)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
sb = band(-.03); AZ = math.radians(75)
t.sakka(shell, *sakka.join(sb, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.008*np.sin(p[:,2]*12), lambda p: p[:,2], (.075, -.12), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.050))      # 殻の左
t.sakka(whorl, band(-.035), sakka.brush()); t.sakka(foot, *sakka.leave(S, sakka.end(2, -.10)))
for s in low: t.sakka(s, *sakka.leave(K, sakka.end(2, -.055)))
t.sakka(ten+1, G)       # 頭が白木なので、右の触角だけ真ちゅう色
t.sakka(upr[1], 'natural', only=True)       # 左のうろこを1枚だけ白木
b = {foot: 'Hips', shell: 'Chest', whorl: 'Chest', tip: 'Chest'}
for s in scales: b[s] = b[s+1] = 'Hips'
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind=b, amp=dict(kubi=-4, body=.5, head=.7))
