# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 羽毛の蛇。顔レベル3、体レベル3。骨タイプ stand（足なし）。とぐろの上に大きな頭、首のまわりに色ちがいの羽根のえり
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_hebi'); G, D, Y = C(104,146,124), C(74,108,92), 'yellow'
N = 21; th = np.linspace(-.35*math.pi, 3.35*math.pi, N); u = np.linspace(0, 1, N)
P = [((.285-.120*k)*math.sin(a), .03-(.265-.110*k)*math.cos(a), .100+.235*max(0, k-.25)/.75) for a, k in zip(th, u)]; R = [.070+.040*min(1, k*5) for k in u]
def SC(p):      # ひし形のもよう
    a = np.arctan2(p[:,0], -(p[:,1]-.03))/(2*math.pi)*8; z = p[:,2]+a/8*-.12; d = np.abs((a % 1)-.5)*2+np.abs(((p[:,2]-.02) % .118)/.118-.5)*2
    return d < .62
scale = two_tone(SC, D, G)
def flat(bm, z=.022):      # 底を平らに
    for v in bm.verts: v.co.z = max(v.co.z, z)
    return bm
coil, coil2 = [t.add(flat(tube(P[a:b], R[a:b], seg=8, n=1)), scale, grain='x', wear=.15) for a, b in ((0, 11), (10, N))]      # 1周ごとに分ける（1本だと絵の展開図で上下の段が重なる）
core = t.add(ball(.17, .16, .16, 0, k=2), D, at=(0, .03, .22), wear=.15)
tip = t.add(ball(.062, .125, .062, 0, k=3), Y, at=(-.330, -.120, .085), rot=(0, 0, -52), grain='y', wear=.15)
belly = two_tone(lambda p: (p[:,1] < -.03) & (np.abs(p[:,0]) < .085), Y, G)
neck = t.add(ball(.150, .140, .190, 3, k=4), belly, at=(0, -.02, .465), grain='x', wear=.15)
def FC(p):      # 下あごと、鼻の穴
    c = np.where((p[:,2] < -.085-.30*np.maximum(p[:,1], 0))[:,None], color(Y), color(G)); c[(p[:,1] < 0) & (np.hypot(np.abs(p[:,0])-.045, p[:,2]+.045) < .0125)] = color('ink'); return c
face = FC
head = t.add(ball(.300, .320, .225, 3, n=2.25, k=6), face, at=(0, -.09, .755), grain='x', wear=.15)
eye = t.eye(head, .165, .745, .034)
for q in t.parts[eye:eye+2]:      # 減面で縁がわずかに埋まるので、目を少し前へ出す
    for v in q[0].data.vertices: v.co.y -= .004
tongue = t.add(plate([(-.030,.06), (.030,.06), (.030,-.02), (.055,-.085), (.022,-.095), (0,-.05), (-.022,-.095), (-.055,-.085), (-.030,-.02)], .034, .012, n=1, seg=1), 'red', at=(0, -.390, .625), rot=(-62, 0, 0), wear=.15)
fe = [(-.055,0), (-.082,.13), (-.060,.235), (0,.285), (.060,.235), (.082,.13), (.055,0)]
fth = []
for a, c in ((0, 'red'), (38, Y), (76, 'red'), (114, Y)):
    pat = two_tone(lambda p: ((p[:,0]/.036)**2+((p[:,2]-.185)/.055)**2 < 1), G, c); s = math.radians(a)
    fth.append(t.add(plate(fe, .075, .022, n=1, seg=1), pat, at=(.215*math.sin(s), .055, .745+.150*math.cos(s)), rot=(-16, a, 0), mirror=a > 0, wear=.15))
JOINTS = {'Hips': (0,.02,.12), 'Spine': (0,.02,.24), 'Chest': (0,0,.36), 'UpperChest': (0,0,.46), 'Neck': (0,-.01,.54), 'Head': (0,-.01,.58)}
t.paint(main=[G, D], sub='red', wood=['natural', 'yellow'])
# 作家性版（_sakka）
t.sakka(neck, *sakka.join(belly, lambda p: p[:,0]+.006*np.sin(p[:,2]*22), lambda p: p[:,2], (-.015,), lambda p: p[:,1] < 0, w=.050, key=D))
t.sakka(head, *sakka.join(face, lambda p: p[:,1]-.02+.010*np.sin(p[:,0]*12), lambda p: p[:,0], (.10, -.10), lambda p: p[:,2] > .05, w=.058))
t.sakka(coil, *sakka.leave(scale, lambda p: p[:,2]-.078-sakka.wob(np.arctan2(p[:,0], -p[:,1])*.3, 5, .012, 9)))
t.sakka(fth[1]+1, 'natural')       # 右上の羽根だけ白木
t.sakka(coil2, mark=sakka.brush())
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='stand', joints=JOINTS, amp=dict(body=.7), bind={coil: 'Hips', coil2: 'Hips', core: 'Hips', tip: 'Hips', neck: 'Chest'})
if __name__ == '__main__' and not FAST:       # とぐろのつなぎ目の、ぎざぎざの線を直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yuenchi_kodai_teire.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'kodai_hebi'], check=True)
