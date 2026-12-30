# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ピロリ菌: 骨タイプ fish（尾＝べん毛）。レベル0〜3。らせんにねじれた体に、おしりから広がる5本の毛
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_pirori'); G, G2 = C(134,146,84), C(104,114,66)
W, R, PT, Y0, N = 2.625, .156, .262, -.20, 23       # 巻き数、巻きの半径、1巻きの長さ
HX = lambda k: (lambda a: (R*math.sin(a), Y0+PT*k, .318+R*math.cos(a)))(math.pi*.75+2*math.pi*k)
P = [HX(W*i/(N-1)) for i in range(N)]
body = t.add(tube(P, [.112]*N, seg=8, n=1), G, grain='y', wear=.15)
head = t.add(ball(.275, .240, .240, 3, n=2.1, k=5, seat=.09), G, at=(0, -.33, .235), grain='x', wear=.15)
t.eye(head, .148, .250, .034); E = Vector(P[-1])
tails = []
for a, ln in ((0, .40), (72, .34), (144, .34), (216, .34), (288, .34)):
    x, z = math.sin(math.radians(a)), math.cos(math.radians(a)); q = .0 if a == 0 else 1
    tails.append(t.add(tube([E+Vector((.04*x, -.02, .04*z)), E+Vector((.19*x, .12, .05+.17*z)), E+Vector((.20*x, .24+ln*.1, .06+.21*z)), E+Vector((.31*x, .30+ln*.2, .13+.27*z))], [.052, .052, .052, .062], seg=5, n=1), G2, grain='y', wear=.15))
JOINTS = {'Hips': (0,.20,.24), 'Spine': (0,.05,.27), 'Head': (0,-.16,.30), 'Tail': tuple(E-Vector((0,.03,0)))}
t.paint(main=[G, G2])
# 作家性版（_sakka）
LN = lambda p: p[:,2]-.095-sakka.wob(p[:,1], 3, .014, 8)
t.sakka(body, *sakka.leave(G, LN))
t.sakka(head, *sakka.join(G, lambda p: p[:,1]-.030+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.075, -.065), lambda p: p[:,0] > .02, w=.050, line=lambda p: p[:,2]+.165-sakka.wob(p[:,0]+p[:,1], 5, .014, 8)))       # 頭の左
for i in tails[1:]: t.sakka(i, *sakka.leave(G2, sakka.end(1, E.y+.30, -1)))
t.sakka(tails[0], 'natural')       # 真ん中の毛だけ白木
b = {body: 'Hips', head: 'Head'}; b.update({i: 'Tail' for i in tails})
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False,  bones='fish', joints=JOINTS, bind=b, amp=dict(head=.5))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'micro_pirori'], check=True)
