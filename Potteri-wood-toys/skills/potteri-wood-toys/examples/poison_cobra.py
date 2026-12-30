# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# コブラ: 骨タイプ stand（とぐろ＝腰、首＝胴、広げたフード＝上の胸、頭。腕と足はない）。顔レベル3。大きなフードと背中の輪の模様、小さな舌
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_cobra')
G, D = C(120,146,118), C(74,92,80)
def coil(z0, z1, r0, r1, w0, w1, a0, a1, n):
    f = np.linspace(0, 1, n); A = np.radians(a0+(a1-a0)*f); return [((r0+(r1-r0)*u)*math.sin(a), -(r0+(r1-r0)*u)*math.cos(a), z0+(z1-z0)*u) for u, a in zip(f, A)], [w0+(w1-w0)*u for u in f]
band = lambda lo, hi: (lambda p: np.where((((np.degrees(np.arctan2(p[:,0], -p[:,1])))+40) % 60 < 17)[:, None], D, G))
def ring(R, z, r, m=16, seg=8):
    """切れ目のない輪。端どうしを重ねると、重なった所が黒く焼ける"""
    bm = bmesh.new(); A = np.linspace(0, 2*math.pi, m, endpoint=False)
    V = [[bm.verts.new(((R+r*math.cos(b))*math.sin(a), -(R+r*math.cos(b))*math.cos(a), z+r*math.sin(b))) for b in np.linspace(0, 2*math.pi, seg, endpoint=False)] for a in A]
    for i in range(m):
        for j in range(seg): bm.faces.new((V[i][j], V[i][(j+1) % seg], V[(i+1) % m][(j+1) % seg], V[(i+1) % m][j]))
    return bm
c1 = t.add(ring(.272, .108, .11), band(0,1), grain='x', wear=.15)
P2, W2 = coil(.255, .30, .185, .10, .105, .10, 20, 330, 11)
c2 = t.add(tube(P2, W2, seg=8, n=1), band(0,1), grain='x', wear=.15)
tip = t.add(tube([(.10,.27,.12), (.27,.33,.13), (.385,.30,.20), (.42,.25,.29)], [.09, .075, .058, .04], seg=8, n=1), G, wear=.15)
bel = two_tone(lambda p: p[:,1] < .015, 'natural', G)
neck = t.add(tube([(0,.05,.26), (0,.035,.42), (0,.0,.60), (0,-.01,.74)], [.12, .115, .11, .11], seg=10, n=1), bel, wear=.15)
HP = [(0,-.27), (.12,-.23), (.235,-.09), (.30,.07), (.285,.20), (.20,.28), (0,.31), (-.20,.28), (-.285,.20), (-.30,.07), (-.235,-.09), (-.12,-.23)]
def hood_c(p):
    x, z = np.abs(p[:,0]), p[:,2]; ring = np.abs(np.hypot(x-.125, z-.01)-.066) < .023
    back = np.where((ring | (np.hypot(x, z+.135) < .040))[:, None], color('natural'), D)
    front = np.where(((x/.235)**2+((z-.02)/.245)**2 < 1)[:, None], color('natural'), D); return np.where((p[:,1] < -.02)[:, None], front, back)
hood = t.add(plate(HP, .13, .036, n=2, seg=1), hood_c, at=(0, .085, .60), rot=(-3, 0, 0), wear=.15)
head = t.add(ball(.255, .25, .19, 3, n=2.2, k=7), two_tone(lambda p: (p[:,2] < -.085) & (p[:,1] < .06), 'natural', G), at=(0, -.05, .86), grain='x', wear=.15)
t.eye(head, .14, .86, .036)
tg = t.add(plate([(-.022,.06), (.022,.06), (.022,-.04), (.052,-.095), (.026,-.105), (0,-.065), (-.026,-.105), (-.052,-.095), (-.022,-.04)], .035, .008, n=1, seg=1), 'red', at=(0, -.285, .755), rot=(-30, 0, 0), wear=.15)
JOINTS = {'Hips': (0,.05,.16), 'Spine': (0,.06,.36), 'Chest': (0,.07,.46), 'UpperChest': (0,.07,.55), 'Neck': (0,.05,.68), 'Head': (0,.03,.74), 'Tail': (.12,.28,.12)}
t.paint(main=G, sub=D)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(head, *sakka.join(two_tone(lambda p: (p[:,2] < -.085) & (p[:,1] < .06), 'natural', G), lambda p: p[:,0]+.008*np.sin(p[:,2]*16), lambda p: np.arctan2(p[:,2], p[:,1])*.24, (.12, .28), lambda p: (p[:,1] > -.10) & (p[:,2] > -.05), w=.05))       # 後頭部
t.sakka(neck, *sakka.join(bel, lambda p: p[:,0]+.005*np.sin(p[:,2]*22), lambda p: p[:,2], (.50,), lambda p: p[:,1] < -.02, w=.046, key=D))       # 胸
t.sakka(c1, *sakka.leave(band(0,1), sakka.end(2, .05))); t.sakka(c2, mark=sakka.brush())
t.sakka(tip, 'natural')       # しっぽの先だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={c1: 'Hips', c2: 'Hips', tip: 'Hips', neck: 'spine', hood: 'UpperChest'}, amp=dict(head=.7, body=.8))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'poison_cobra'], check=True)
