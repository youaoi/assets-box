# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 踊る埴輪。顔レベル3、体レベル5。骨タイプ stand（足なし）。筒の体、まん丸の穴の目と口、まが玉、片手を上げて片手を腰へ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_haniwa'); A, D, W = C(222,150,98), C(176,100,66), C(240,216,184)
def TR(p):      # 腰の三角もようの帯と、すその線
    c = np.broadcast_to(color(A), p.shape).copy(); z = p[:,2]; u = (np.arctan2(p[:,0], -p[:,1])/(2*math.pi)*10+.5) % 1
    b = (z > .150) & (z < .265); c[b] = color(W); c[b & ((z-.150)/.115 < 1-2*np.abs(u-.5))] = color(D)
    c[(np.abs(z-.143) < .012) | (np.abs(z-.272) < .012)] = color(D); return c
body = t.add(lathe([(.255,0), (.285,.018), (.280,.06), (.255,.15), (.232,.27), (.222,.38), (.215,.47), (.190,.52), (.10,.55)], seg=18, n=1), TR, wear=.15)
def FC(p):
    x, z = p[:,0], p[:,2]; f = p[:,1] < 0; h = ((np.abs(x)-.108)/.050)**2+((z+.010)/.060)**2 < 1; m = (x/.040)**2+((z+.148)/.044)**2 < 1
    c = np.broadcast_to(color(A), p.shape).copy(); u = (np.arctan2(x, -p[:,1])/(2*math.pi)*14+.5) % 1      # はちまきの三角もよう
    b = (z > .118) & (z < .188); c[b] = color(W); c[b & ((z-.118)/.070 < 1-2*np.abs(u-.5))] = color(D); c[(np.abs(z-.113) < .010) | (np.abs(z-.193) < .010)] = color(D)
    c[f & (h | m)] = color('ink'); return c
face = FC
head = t.add(ball(.262, .250, .305, 3, n=2.5, k=7), face, at=(0, 0, .750), grain='x', wear=.15)
nose = t.add(ball(.026, .032, .044, 3, k=2), A, at=(0, -.246, .722), grain='z', wear=.15)
maga = t.add(tube([(.030,-.232,.440), (-.020,-.240,.425), (-.030,-.240,.375), (.012,-.240,.345)], [.040, .036, .030, .022], seg=7, n=1), 'green', wear=.15)      # まが玉
up = t.add(tube([(.17,0,.44), (.315,-.02,.455), (.395,-.03,.565), (.375,-.03,.700)], [.062, .066, .064, .070], seg=9, n=2), A, grain='z', wear=.15)
dn = t.add(tube([(-.17,0,.43), (-.300,-.02,.405), (-.375,-.05,.310), (-.440,-.08,.235)], [.062, .066, .064, .068], seg=9, n=2), A, grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.10), 'Spine': (0,0,.20), 'Chest': (0,0,.31), 'UpperChest': (0,0,.42), 'Neck': (0,0,.49), 'Head': (0,0,.52),
  'LeftShoulder': (.10,0,.45), 'LeftUpperArm': (.19,0,.445), 'LeftLowerArm': (.33,-.02,.46), 'LeftHand': (.39,-.03,.58)}
t.paint(main=[A], sub=[D], wood=['natural', W])
# 作家性版（_sakka）
LN = lambda p: p[:,2]-.055-sakka.wob(np.arctan2(p[:,0], -p[:,1])*.3, 5, .012, 9)
t.sakka(body, *sakka.join(TR, lambda p: p[:,0]*.707+p[:,1]*.707+.007*np.sin(p[:,2]*22), lambda p: p[:,2], (.380,), lambda p: (p[:,0]-p[:,1] > 0) & (p[:,2] > .285), w=.052, line=LN))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.045, -.12), lambda p: p[:,1] > .02, w=.064))
t.sakka(up, *sakka.leave(A, sakka.end(2, .665, -1))); t.sakka(dn, *sakka.leave(A, sakka.end(0, -.395)))
t.sakka(maga, 'natural')       # まが玉だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='stand', joints=JOINTS, amp=dict(arm=.40), bind={body: 'spine', maga: 'UpperChest', up: 'LeftUpperArm', dn: 'RightUpperArm'})
if __name__ == '__main__' and not FAST:       # 手が頭に隠れないように、上げた腕の動きを小さくする（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yuenchi_kodai_teire.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'kodai_haniwa'], check=True)
