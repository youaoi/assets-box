# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 円盤ヤドカリ。体レベル3、円盤はろくろ挽き。骨タイプ stand（はさみ＝腕、足は床、円盤は背中）。空飛ぶ円盤を殻にする
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def fit(e, s):
    """黒目を、丸い目玉 s の面に沿わせる（平らなままだと横から見て浮く）"""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(t.parts[s][0].data); tr = BVHTree.FromBMesh(bm); bm.free(); me = t.parts[e][0].data; c = me.vertices[-1].co.copy(); R = max((v.co-c).length for v in me.vertices)
    for v in me.vertices: d = (v.co-c).length/R; q, n, _, _ = tr.find_nearest(v.co); v.co = q+n*(.005+.006*(1-d*d))
    me.update()
t = Toy('uchu_yadokari'); S, L, R = C(142,152,156), C(168,196,190), C(208,112,84)
def disk(p):      # ふちの丸い明かり
    a = np.arctan2(p[:,1], p[:,0]); n = 10; q = (a/(2*math.pi/n)) % 1-.5; r = np.hypot(p[:,0], p[:,1])
    return np.where((np.hypot(q*2*math.pi/n*.40, (r-.395)) < .042)[:, None] & (p[:,2] > 0)[:, None], color('natural'), color(S))
M = place((0, .10, .520), (13, 0, 0))
saucer = t.add(lathe([(.17,-.125), (.30,-.095), (.455,-.035), (.480,.005), (.455,.040), (.33,.095), (.20,.125)], seg=22, n=1), disk, matrix=M, grain='x', wear=.3)
dome = t.add(ball(.235, .235, .190, 0, k=5), L, matrix=M @ place((0, 0, .125)), grain='x', wear=.15)
knob = t.add(ball(.048, .048, .048, 0, k=2), R, matrix=M @ place((0, 0, .335)), wear=.15)
body = t.add(ball(.235, .240, .170, 3, k=5), R, at=(0, -.055, .290), grain='x', wear=.15)
stalk = t.add(tube([(.085,-.23,.35), (.105,-.335,.43), (.115,-.375,.50)], [.044, .042, .042], seg=6, n=1), R, mirror=True, wear=.15)
eyeb = t.add(ball(.078, .076, .078, 0, k=3), 'natural', at=(.120, -.400, .555), mirror=True, wear=.1)
e = t.eye(eyeb, .120, .555, .036, y=-.40); fit(e, eyeb); fit(e+1, eyeb+1)
armp = t.add(tube([(.16,-.19,.27), (.265,-.30,.235), (.315,-.36,.26)], [.056, .056, .056], seg=6, n=1), R, mirror=True, wear=.15)
CL = [(-.06,-.10), (-.135,.0), (-.13,.12), (-.075,.215), (-.015,.24), (-.035,.13), (.005,.03), (.055,.09), (.085,.19), (.135,.15), (.14,.05), (.10,-.06), (.03,-.115)]
claw = t.add(plate([(x*.86, z*.86) for x, z in CL], .14, .034, n=1, seg=1), R, at=(.350, -.385, .270), rot=(10, 26, 12), mirror=True, wear=.3)
legs = []
for y, r in ((-.05, -12), (.12, 18)):
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    legs.append(t.add(tube([(.14, y, .22), (.14+.17*c, y+.17*s, .205), (.14+.215*c, y+.215*s, .055)], [.056, .060, .055], seg=6, n=1), R, mirror=True, wear=.15))
JOINTS = {'Hips': (0,.02,.17), 'Spine': (0,.02,.21), 'Chest': (0,.01,.26), 'UpperChest': (0,-.05,.31), 'Neck': (0,-.15,.33), 'Head': (0,-.20,.34),
  'LeftShoulder': (.10,-.12,.28), 'LeftUpperArm': (.18,-.21,.27), 'LeftLowerArm': (.29,-.33,.245), 'LeftHand': (.36,-.385,.33),
  'LeftUpperLeg': (.10,.03,.24), 'LeftLowerLeg': (.15,.03,.22), 'LeftFoot': (.34,.04,.05)}
t.paint(main=R, sub=[C(166,185,185), S, L])       # 先頭は色替えの基準の色（部品には使わない）。明るい方の色から決め、しろ・きいろに替えても木目が残るようにする
# 作家性版（_sakka）
AZ = math.radians(50)
t.sakka(saucer, *sakka.join(disk, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.006*np.sin(p[:,2]*40), lambda p: np.hypot(p[:,0], p[:,1])-.30, (.0,), lambda p: (p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05) & (p[:,2] > 0), w=.046))
t.sakka(dome, *sakka.join(L, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (.075,), lambda p: p[:,1] < 0, w=.052))
t.sakka(body, mark=sakka.brush()); t.sakka(claw, *sakka.leave(R, sakka.end(2, .125, -1)))
for l in legs: t.sakka(l, *sakka.leave(R, sakka.end(2, .075)))
t.sakka(knob, 'natural')       # てっぺんの玉だけ白木
b = {saucer: 'Chest', dome: 'Chest', knob: 'Chest', body: 'Chest', armp: 'LeftUpperArm', claw: 'LeftUpperArm', **{l: 'LeftLowerLeg' for l in legs}}
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind=b, amp=dict(kubi=0, arm=.3, head=.35, body=.6))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'uchu_yadokari'], check=True)
