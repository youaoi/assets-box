# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# わく星くい虫。わく星レベル3、虫の顔レベル3。骨タイプ stand（わく星は床、虫の首が胸、虫の顔が頭）。輪のあるわく星から顔としっぽが出る
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('uchu_wakusei'); A, B1, G, D = C(206,122,78), C(226,154,104), C(134,160,108), C(106,130,86)
R = .335; hole = np.array([.02, -.03, 1.]); tl = np.array([.60, -.62, -.10])
def bands(p):
    z = p[:,2]+.10*p[:,0]+.012*np.sin(np.arctan2(p[:,1], p[:,0])*3); q = np.where((((z > -.17) & (z < -.08)) | ((z > .06) & (z < .15)))[:, None], color(B1), color(A)); u = p/np.linalg.norm(p, axis=1)[:, None]
    for d, r in ((hole, .50), (tl, .33)): q = np.where((np.linalg.norm(u-d/np.linalg.norm(d), axis=1) < r)[:, None], color(A)*.62, q)      # 虫くい穴のふち
    return q
planet = t.add(ball(.385, .375, R, 3, n=2.05, k=7, seat=.08), bands, at=(0, 0, R), grain='x', wear=.15)
ringc = lambda p: np.where((np.abs(np.hypot(p[:,0], p[:,1])-.475) < .018)[:, None], color('natural')*.80, color('natural'))
def ring(r0, r1, h, seg=24):
    bm = bmesh.new(); P = [(r0+.02,-h), (r1-.02,-h), (r1,0), (r1-.02,h), (r0+.02,h), (r0,0)]
    V = [[bm.verts.new((r*math.cos(a), r*math.sin(a), z)) for r, z in P] for a in np.linspace(0, 2*math.pi, seg, endpoint=False)]
    for i in range(seg):
        for j in range(6): bm.faces.new((V[i][j], V[(i+1) % seg][j], V[(i+1) % seg][(j+1) % 6], V[i][(j+1) % 6]))
    return bm
halo = t.add(ring(.365, .545, .038), 'natural', at=(0, 0, .335), rot=(9, -15, 0), grain='x', wear=.3)
seg1 = t.add(ball(.150, .145, .120, 0, k=4), D, at=(.0, -.02, .685), grain='x', wear=.15)
head = t.add(ball(.215, .200, .175, 3, n=2.1, k=6), G, at=(0, -.05, .860), grain='x', wear=.15)
t.eye(head, .110, .840, .031)
ant = t.add(tube([(.075,-.05,1.0), (.115,-.055,1.075), (.165,-.065,1.115)], [.036, .034, .048], seg=6, n=1), D, mirror=True, wear=.15)
tail = t.add(tube([(.17,-.20,.285), (.265,-.325,.235), (.36,-.36,.27), (.385,-.365,.375)], [.082, .075, .062, .048], seg=7, n=1), G, wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.40), 'Chest': (0,-.01,.56), 'UpperChest': (0,-.01,.64), 'Neck': (0,-.02,.70), 'Head': (0,-.03,.73), 'Tail': (.20,-.24,.27)}
t.paint(main=[A, B1], sub=[G, D])
# 作家性版（_sakka）
AZ = math.radians(80)
t.sakka(planet, *sakka.join(bands, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*10), lambda p: p[:,2], (.20, -.12), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.055, line=sakka.end(2, -.265, a=.010, f=5)))
t.sakka(head, *sakka.join(G, lambda p: p[:,0]+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.05, -.06), lambda p: p[:,1] > 0, w=.052))
t.sakka(tail, *sakka.leave(G, sakka.end(2, .345, -1))); t.sakka(ant+1, 'natural')       # 右の触角だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={planet: 'Hips', halo: 'Hips', seg1: 'Chest', tail: 'Tail'}, amp=dict(body=.7, head=.8))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'uchu_wakusei'], check=True)
