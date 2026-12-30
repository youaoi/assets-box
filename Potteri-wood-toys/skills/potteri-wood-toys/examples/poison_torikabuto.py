# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# トリカブト: 骨タイプ stand（すその広い花びら＝胴、葉＝腕、かぶと形の花＝頭。足はない）。顔レベル3、体レベル5。紫のずきんを深くかぶった、花の修道士
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_torikabuto')
V, L, G = C(120,100,158), C(152,132,184), C(116,132,86)
# すその広い花びらの服。すそは5枚の花びらの波
def robe():
    bm = lathe([(0,0), (.27,0), (.325,.025), (.31,.09), (.245,.24), (.185,.40), (.13,.50), (0,.52)], seg=30, n=1)
    for v in bm.verts:
        a = math.atan2(v.co.x, -v.co.y); f = 1+.13*math.cos(5*a)*max(0, 1-v.co.z/.40); v.co.x *= f; v.co.y *= f
    return bm
body = t.add(robe(), L, grain='z', wear=.15)
face = lambda p: (p[:,1] < -.05) & ((p[:,0]/.232)**2+((p[:,2]+.055)/.180)**2 < 1)
head = t.add(ball(.345, .325, .295, 3, n=2.15, k=8), two_tone(face, 'natural', V), at=(0, -.01, .72), grain='x', wear=.15)
t.eye(head, .125, .665, .034)
# ずきんの縁: 顔のまわりを通る太い輪。上で前へひさしのように出す
rim = []
for a in np.linspace(0, 2*math.pi, 17)[:-1]:
    x, z = .245*math.sin(a), .665+.195*math.cos(a); p, n = t.surf(head, (x, 0, z), (0, -1, 0)); rim.append((x, p.y-.004-.055*max(0, math.cos(a))**2, z+.02*max(0, math.cos(a))))
def loop(P, r, seg=6):
    P = [Vector(p) for p in P]; m = len(P); c = sum(P, Vector())/m; bm = bmesh.new(); R = []
    for i, p in enumerate(P):
        T = (P[(i+1)%m]-P[i-1]).normalized(); u = (p-c); u = (u-T*u.dot(T)).normalized(); v = T.cross(u); R.append([bm.verts.new(p+r*(u*math.cos(b)+v*math.sin(b))) for b in np.linspace(0, 2*math.pi, seg, endpoint=False)])
    for i in range(m):
        for j in range(seg): bm.faces.new((R[i][j], R[i][(j+1)%seg], R[(i+1)%m][(j+1)%seg], R[(i+1)%m][j]))
    return bm
brim = t.add(loop(rim, .048), L, wear=.15)
crest = t.add(tube([(0,.06,.93), (0,.03,1.06), (0,-.09,1.12), (0,-.19,1.075)], [.20, .135, .085, .05], seg=10, n=1), V, wear=.15)
collar = t.add(lathe([(0,-.02), (.20,-.02), (.235,.01), (.20,.045), (0,.05)], seg=14, n=1), G, at=(0, 0, .445), wear=.15)
LP = [(-.02,-.05), (.08,-.075), (.16,-.135), (.225,-.12), (.225,-.055), (.32,-.03), (.335,.03), (.225,.055), (.225,.12), (.16,.135), (.08,.075), (-.03,.045)]
leaf = t.add(plate(LP, .085, .022, n=1, seg=1), G, at=(.165, -.04, .37), rot=(12, 26, -22), mirror=True, grain='x', wear=.15)
JOINTS = {'Hips': (0,0,.10), 'Spine': (0,0,.20), 'Chest': (0,0,.29), 'UpperChest': (0,0,.38), 'Neck': (0,0,.45), 'Head': (0,0,.49),
  'LeftShoulder': (.08,-.02,.40), 'LeftUpperArm': (.17,-.04,.37), 'LeftLowerArm': (.29,-.09,.31), 'LeftHand': (.41,-.14,.25)}
t.paint(main=[C(150,127,189), V, L], sub=G)       # 先頭は色替えの基準の色（部品には使わない）。明るい方の色から決め、しろ・きいろに替えても木目が残るようにする
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(L, lambda p: p[:,0]+.008*np.sin(p[:,2]*20), lambda p: p[:,2], (.15, .29), lambda p: p[:,1] < 0, w=.046, line=sakka.end(2, .045)))
t.sakka(head, *sakka.join(two_tone(face, 'natural', V), lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.10), lambda p: p[:,1] > .03, w=.062))       # 後頭部
t.sakka(brim, mark=sakka.brush()); t.sakka(crest, *sakka.leave(V, sakka.end(1, -.125))); t.sakka(leaf, *sakka.leave(G, sakka.end(0, .25, -1)))
t.sakka(leaf+1, 'natural')       # 右の葉だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={body: 'spine', collar: 'UpperChest', leaf: 'LeftUpperArm'}, amp=dict(arm=.6, head=.8, body=.8))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'poison_torikabuto'], check=True)
