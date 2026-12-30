# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 血小板: 骨タイプ stand。体レベル0。ぷっくりした星形（7つのとげ）に、おでこの大きなばんそうこう。首がないのでまっすぐ
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_kesshoban'); Y2 = color('yellow')*.86
def star(n, r, amp, ry, k):
    """とげの丸い、ぷっくりした星。XZ 面で半径を波打たせる"""
    bm = bmesh.new(); m = n*k; rings = []
    for a in np.linspace(math.pi/2, 0, 4)[1:]:
        for s in (1,): rings.append((math.cos(a), math.sin(a)))
    prof = [(c, -s) for c, s in rings]+[(c, s) for c, s in reversed(rings[:-1])]
    R = []
    for f, y in prof:
        q = []
        for i in range(m):
            t_ = math.pi/2+2*math.pi*i/m; w = math.cos(n*(t_-math.pi/2)); w = math.copysign(abs(w)**.62, w); e = r*(1+amp*w*f**2)*f; q.append(bm.verts.new((e*math.cos(t_), y*ry, e*math.sin(t_))))
        R.append(q)
    for a, b in zip(R, R[1:]):
        for i in range(m): bm.faces.new((a[i], a[(i+1) % m], b[(i+1) % m], b[i]))
    for q, s in ((R[0], -1), (R[-1], 1)):
        c = bm.verts.new((0, s*ry, 0))
        for i in range(m): bm.faces.new((q[i], q[(i+1) % m], c))
    return bm
def tape(p):       # ばんそうこう: 白木の帯に、色の濃い当て布と小さな穴
    A = math.radians(-24); x, z = p[:,0]+.02, p[:,2]-.165; u, v = x*math.cos(A)+z*math.sin(A), -x*math.sin(A)+z*math.cos(A); c = color('yellow')+0*p
    fr = p[:,1] < 0; d = np.hypot(np.maximum(np.abs(u)-.125, 0), v); c[fr & (d < .070)] = color('natural')
    c[fr & (np.abs(u) < .055) & (np.abs(v) < .070)] = color('pink')
    for s in (-1, 1):
        for a, b in ((.095, .028), (.095, -.028), (.145, 0)): c[fr & (np.hypot(u-s*a, v-b) < .012)] = color('pink')
    return c
body = t.add(star(7, .385, .195, .275, 8), tape, at=(0, 0, .555), grain='x', wear=.15)
t.eye(body, .135, .500, .036)
foot = t.add(ball(.105, .145, .085, 0, n=2.5, k=3, seat=.08), Y2, at=(.150, -.035, .078), mirror=True, grain='y', wear=.15)
arm = t.add(ball(.066, .080, .110, 0, n=2.3, k=3), Y2, at=(.365, -.150, .420), rot=(-30, -34, 0), mirror=True, wear=.15)
JOINTS = {'Hips': (0,0,.16), 'Spine': (0,0,.23), 'Chest': (0,0,.34), 'UpperChest': (0,0,.48), 'Neck': (0,0,.60), 'Head': (0,0,.64),
  'LeftShoulder': (.18,-.05,.48), 'LeftUpperArm': (.315,-.11,.49), 'LeftLowerArm': (.365,-.15,.42), 'LeftHand': (.41,-.20,.34),
  'LeftUpperLeg': (.15,0,.16), 'LeftLowerLeg': (.15,0,.11), 'LeftFoot': (.15,-.03,.05)}
t.paint(main=['yellow', Y2], sub='pink')
# 作家性版（_sakka）
tip = lambda p: .420-np.hypot(p[:,0], p[:,2])-sakka.wob(p[:,0]+p[:,2], 5, .012, 9)       # とげの先を塗り残す
SM = lambda p: p[:,0]+.010*np.sin(p[:,2]*12)
t.sakka(body, *sakka.join(tape, SM, lambda p: p[:,2], (.10, -.12), lambda p: p[:,1] > .02, w=.062, line=tip))       # 背中
t.sakka(foot, *sakka.leave(Y2, sakka.end(2, -.035, seed=4))); t.sakka(arm, *sakka.leave(Y2, sakka.end(2, -.050, seed=6))); t.sakka(arm+1, 'natural')       # 右手だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400,  bones='stand', joints=JOINTS, bind={body: 'Chest', arm: 'LeftUpperArm', foot: 'LeftLowerLeg'}, amp=dict(kubi=0))
if __name__ == '__main__' and not FAST:       # 手をふる・たのしいの動きで足が体から離れるので、足の丸の上を体の中へ深く差しこむ（描いた確認の画像は、直す前の形のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'micro_kesshoban_ashi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out'], check=True)
