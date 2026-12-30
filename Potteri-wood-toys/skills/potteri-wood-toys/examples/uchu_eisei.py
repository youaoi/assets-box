# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 乗っとられた人工衛星。箱レベル2。骨タイプ stand（太陽電池の板＝腕、触手＝足、皿形アンテナ＝頭）。箱の窓から一つ目
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def fit(e, s):
    """黒目を、丸い目玉 s の面に沿わせる（平らなままだと横から見て浮く）"""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(t.parts[s][0].data); tr = BVHTree.FromBMesh(bm); bm.free(); me = t.parts[e][0].data; c = me.vertices[-1].co.copy(); R = max((v.co-c).length for v in me.vertices)
    for v in me.vertices: d = (v.co-c).length/R; q, n, _, _ = tr.find_nearest(v.co); v.co = q+n*(.005+.006*(1-d*d))
    me.update()
def big(i, x, z, R, r, th=.62):
    """部品 i の正面に、白木の大きな目玉と黒い点を付ける"""
    p, n = t.surf(i, (x, 0, z), (0, -1, 0)); s = t.add(ball(R, R*th, R, 0, k=4), "natural", at=tuple(p), grain="x", wear=.1)
    fit(t.eye(s, x, z, r, mirror=False), s); return s
t = Toy('uchu_eisei'); S, V, B2 = C(214,164,84), C(126,152,116), C(110,130,152)
slime = lambda p: np.where((p[:,2] < -.055+.050*np.sin(np.arctan2(p[:,1], p[:,0])*6+.6))[:, None], color(V), color(S))       # 下からはい上がる緑
body = t.add(ball(.235, .225, .245, 2, n=4, k=6), slime, at=(0, 0, .500), grain='x', wear=.3)
eyeb = big(body, 0, .520, .142, .062, .55)
neck = t.add(lathe([(.075,0), (.075,.09)], seg=10, n=1), S, at=(0, 0, .725), wear=.2)
dish = t.add(lathe([(.045,0), (.13,.025), (.205,.085), (.212,.110), (.185,.112), (.09,.055), (.0,.045)], seg=16, n=1), 'natural', at=(0, .0, .795), rot=(24, 0, 0), grain='x', wear=.3)
pin = t.add(tube([(0,-.02,.835), (0,-.075,.965)], [.038, .046], seg=6, n=1), V, wear=.15)
rod = t.add(tube([(.20,0,.555), (.345,0,.555)], [.045, .045], seg=6, n=1), S, mirror=True, grain='x', wear=.15)
grid = lambda p: np.where(((np.abs(p[:,2]) < .009) | (np.abs(np.abs(p[:,0])-.058) < .009) | (np.abs(p[:,0]) > .152) | (np.abs(p[:,2]) > .137))[:, None], color(S), color(B2))
panel = t.add(rbox(.345, .075, .315, .024, seg=1), grid, at=(.500, 0, .555), rot=(-12, 0, 0), mirror=True, grain='x', wear=.3)
legs = []
for x, y, X, Y in ((.10,-.10,.215,-.235), (.10,.10,.215,.215)):
    legs.append(t.add(tube([(x, y, .32), (x+.055, y*1.5, .17), (X, Y, .058)], [.064, .058, .056], seg=6, n=1), V, mirror=True, wear=.15))
JOINTS = {'Hips': (0,0,.27), 'Spine': (0,0,.32), 'Chest': (0,0,.42), 'UpperChest': (0,0,.58), 'Neck': (0,0,.70), 'Head': (0,0,.75),
  'LeftShoulder': (.10,0,.555), 'LeftUpperArm': (.215,0,.555), 'LeftLowerArm': (.45,0,.555), 'LeftHand': (.66,0,.555),
  'LeftUpperLeg': (.09,0,.34), 'LeftLowerLeg': (.10,0,.31), 'LeftFoot': (.20,0,.05)}
t.paint(main=S, sub=[V], wood='natural')
# 作家性版（_sakka）
t.sakka(body, *sakka.join(slime, lambda p: p[:,1]+.120+.006*np.sin(p[:,2]*18), lambda p: p[:,2], (.120, .02), lambda p: p[:,0] > .05, w=.042))       # 左側面
t.sakka(panel, *sakka.leave(grid, sakka.end(0, .125, -1)))
for l in legs: t.sakka(l, *sakka.leave(V, sakka.end(2, .072)))
t.sakka(pin, 'natural')       # アンテナの芯だけ白木
b = {body: 'Chest', eyeb: 'Chest', rod: 'LeftUpperArm', panel: 'LeftUpperArm', **{l: 'LeftLowerLeg' for l in legs}}
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind=b, amp=dict(arm=.3, armf=.5, head=.9, body=.7))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'uchu_eisei'], check=True)
