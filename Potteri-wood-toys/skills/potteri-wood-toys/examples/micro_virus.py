# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ウイルス: 骨タイプ stand。体レベル3。丸い体から赤い突起が生え、左右で大きさの違う目がきょろり。首がないのでまっすぐ
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_virus'); TL, KN = C(104,150,142), 'red'
CZ, RR = .465, .325
body = t.add(ball(RR*1.06, RR, RR, 3, n=2.05, k=7), TL, at=(0, 0, CZ), grain='x', wear=.15)
t.eye(body, .135, .48, .050, mirror=False); t.eye(body, -.130, .48, .030, mirror=False)
spike = lathe([(.040,-.02), (.040,.085), (.082,.110), (.088,.150), (.055,.190), (0,.196)], seg=8, n=1)
sp = []
DIR = [(0,0,1), (52,0,1), (52,60,1), (52,120,1), (52,180,1), (52,240,1), (52,300,1), (90,90,1), (90,142,1), (90,218,1), (90,270,1), (118,180,1)]       # 上からの角度、正面から左まわり
for a, b, _ in DIR:
    if (a, b) == (52, 0): a = 40
    s = math.sin(math.radians(a)); d = Vector((s*math.sin(math.radians(b)), -s*math.cos(math.radians(b)), math.cos(math.radians(a))))
    p, n = t.surf(body, (0, 0, CZ), d)
    sp.append(t.add(spike, KN, matrix=Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), grain='z', wear=.15))
foot = t.add(ball(.100, .135, .095, 0, n=2.5, k=3, seat=.08), KN, at=(.145, -.04, .087), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.34), 'UpperChest': (0,0,.48), 'Neck': (0,0,.58), 'Head': (0,0,.62),
  'LeftUpperLeg': (.145,0,.18), 'LeftLowerLeg': (.145,0,.12), 'LeftFoot': (.145,-.03,.05)}
t.paint(main=TL, sub=KN)
# 作家性版（_sakka）
AZ = math.radians(58); SM = lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*12)
t.sakka(body, *sakka.join(TL, SM, lambda p: p[:,2], (.075, -.10), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.050))
t.sakka(foot, *sakka.leave(KN, sakka.end(2, -.040, seed=4)))
for i in sp: t.sakka(i, mark=sakka.brush())
t.sakka(sp[2], 'natural')       # 左上の突起1つだけ白木
b = {body: 'Chest', foot: 'LeftLowerLeg'}; b.update({i: 'Chest' for i in sp})
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400,  bones='stand', joints=JOINTS, bind=b, amp=dict(kubi=0))
