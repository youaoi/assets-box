# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 琵琶の付喪神。胴レベル7（しもぶくれの琵琶形）。骨タイプ stand。折れ曲がった首が頭。月形の穴を眠そうなまゆに見立てる
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_biwa'); M = 'orange'
FC = lambda p: (p[:,1] < -.02) & ((p[:,0]/.285)**2+((p[:,2]+.055)/.245)**2 < 1)
def board(p):
    c = np.where(FC(p)[:,None], color('natural'), color(M))
    moon = (p[:,1] < 0) & (np.hypot(np.abs(p[:,0])-.150, p[:,2]-.035) < .062) & (np.hypot(np.abs(p[:,0])-.150, p[:,2]-.008) > .062)
    st = (p[:,1] < 0) & (np.min([np.abs(p[:,0]-x) for x in (-.045, -.015, .015, .045)], 0) < .0045) & (p[:,2] > -.15)
    return np.where((moon | st)[:,None], color('darkbrown'), c)
def pear():
    bm = ball(.355, .245, .32, 5, n=2.1, k=7)
    for v in bm.verts:
        s = max(0, v.co.z/.32); f = 1-.42*s**1.3; v.co.x *= f; v.co.y *= f
    return bm
body = t.add(pear(), board, at=(0, 0, .40), grain='z', wear=.15)
bridge = t.add(rbox(.20, .07, .062, .02, 1), 'darkbrown', at=(0, -.235, .245), grain='x', wear=.2)
t.eye(body, .150, .36, .032)
neck = t.add(tube([(0,0,.62), (0,.0,.76), (0,.01,.90)], [.095,.075,.072], seg=10, n=1), two_tone(lambda p: p[:,1] < -.035, 'darkbrown', M), grain='z', wear=.15)
head = t.add(tube([(0,-.03,.915), (0,.10,.935), (0,.235,.915)], [.078,.075,.065], seg=8, n=1), M, grain='y', wear=.15)
peg = [t.add(tube([(.03*s,y,.93), (.115*s,y,.935), (.165*s,y,.935)], [.034,.036,.05], seg=6, n=1), 'darkbrown', grain='x', wear=.15) for s, y in ((1,.055), (-1,.105), (1,.165), (-1,.215))]
arm = t.add(ball(.056, .062, .115, 0, n=2.3, k=3), M, at=(.348, -.05, .37), rot=(-10, -30, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.105, .135, .08, 0, n=2.6, k=3, seat=.07), 'darkbrown', at=(.14, -.05, .075), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.20), 'Chest': (0,0,.32), 'UpperChest': (0,0,.48), 'Neck': (0,0,.63), 'Head': (0,0,.67),
  'LeftShoulder': (.12,0,.46), 'LeftUpperArm': (.29,-.04,.455), 'LeftLowerArm': (.348,-.05,.37), 'LeftHand': (.40,-.06,.28),
  'LeftUpperLeg': (.14,0,.17), 'LeftLowerLeg': (.14,0,.11), 'LeftFoot': (.14,-.02,.05)}
t.paint(main=M, sub='darkbrown')
t.sakka(body, *sakka.join(board, lambda p: p[:,0]+.010*np.sin(p[:,2]*14), lambda p: p[:,2], (.06, -.12), lambda p: p[:,1] > 0, w=.062))
t.sakka(arm, *sakka.leave(M, sakka.end(2, -.05, seed=6))); t.sakka(leg, *sakka.leave('darkbrown', sakka.end(2, -.025, seed=4)))
t.sakka(head, *sakka.leave(M, sakka.end(1, .20, -1, seed=3))); t.sakka(peg[0], 'natural')
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='stand', joints=JOINTS, amp=dict(body=.8, arm=.8, head=.7), bind={body: 'Chest', bridge: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯（隠れた所の影）を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yokai_biwa'], check=True)
