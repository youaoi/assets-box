# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 目玉の像。体レベル5。骨タイプ round。すその広い体から首が伸び、巨大な輪の目が2つ。お腹に小さな子どもの像
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_medama'); P, L, W = C(150,112,132), C(116,84,102), C(240,220,190)
def BD(p):      # 首かざりのぎざぎざと、すその線
    a = np.arctan2(p[:,0], -p[:,1])/(2*math.pi); z = p[:,2]; zig = .040*np.abs((a*14) % 1-.5)*2
    return (np.abs(z-.105-zig) < .012) | (np.abs(z-.075) < .009) | (np.abs(z+.165) < .013)
robe = two_tone(BD, W, P)
body = t.add(ball(.345, .270, .285, 7, n=2.3, k=6, seat=.08), robe, at=(0, 0, .280), grain='x', wear=.15)
neck = t.add(lathe([(.130,-.05), (.100,.03), (.092,.12), (.080,.21)], seg=12, n=1), L, at=(0, 0, .535), wear=.15)
def ring(r): return lathe([(.05*r,-.52*r), (.70*r,-.48*r), (.96*r,-.28*r), (.98*r,.24*r), (.80*r,.46*r), (.56*r,.26*r), (.02,.36*r)], seg=18, n=1)
EY = lambda p: np.where(((np.hypot(p[:,0], p[:,1]) < .152) & (p[:,2] > 0))[:,None], color(W), color(L))
eyes = t.add(ring(.235), EY, at=(.222, -.02, .800), rot=(90, 0, 6), mirror=True, wear=.15)
pupil = t.eye(eyes, .222, .800, .078, y=-.02)
bridge = t.add(ball(.09, .085, .075, 0, k=2), L, at=(0, 0, .760), wear=.15)
child = t.add(ball(.105, .055, .100, 7, k=2), W, at=(0, -.262, .185), rot=(-10, 0, 0), wear=.15)
ceye = t.add(ball(.058, .040, .058, 0, k=2), W, at=(.052, -.262, .315), rot=(-10, 0, 0), mirror=True, wear=.15)
cp = t.eye(ceye, .052, .315, .024, y=-.262)
JOINTS = {'Hips': (0,0,.10), 'Spine': (0,0,.22), 'Chest': (0,0,.36), 'UpperChest': (0,0,.48), 'Neck': (0,0,.55), 'Head': (0,0,.60)}
t.paint(main=[P, L], wood=['natural', W])
# 作家性版（_sakka）
AZ = math.radians(38)
LN = lambda p: p[:,2]+.212-sakka.wob(np.arctan2(p[:,0], -p[:,1])*.3, 5, .012, 9)
t.sakka(body, *sakka.join(robe, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.02, -.13), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.050, line=LN))
t.sakka(eyes, mark=sakka.brush()); t.sakka(neck, mark=sakka.brush())
t.sakka(bridge, 'natural')       # 目のつなぎだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='round', joints=JOINTS, ashiura=True, amp=dict(kubi=-5), bind={body: 'Hips', neck: 'Neck', child: 'Hips', ceye: 'Hips', ceye+1: 'Hips'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'kodai_medama'], check=True)
