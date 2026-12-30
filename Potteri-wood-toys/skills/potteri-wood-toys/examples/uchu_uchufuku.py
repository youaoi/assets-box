# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 乗っとられた宇宙服。ヘルメットレベル3、体レベル5。骨タイプ stand。窓いっぱいの一つ目、そで口と頭から出る触手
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
t = Toy('uchu_uchufuku'); W, O, T = C(226,214,196), 'deeporange', C(132,96,132)
body = t.add(ball(.255, .245, .215, 5, n=2.3, k=5), two_tone(lambda p: np.abs(p[:,2]+.055) < .036, O, W), at=(0, 0, .275), grain='x', wear=.15)
head = t.add(ball(.345, .330, .275, 3, n=2.15, k=7), two_tone(lambda p: (p[:,1] < 0) & ((p[:,0]/.268)**2+((p[:,2]+.012)/.205)**2 < 1), T, W), at=(0, -.01, .665), grain='x', wear=.15)
eyeb = big(head, 0, .640, .148, .066, .5)
pod = t.add(ball(.075, .10, .10, 0, n=2.6, k=3), O, at=(.335, .0, .655), mirror=True, wear=.15)
pack = t.add(rbox(.34, .17, .30, .05, seg=1), O, at=(0, .255, .315), wear=.3)
horn = [t.add(tube(a, [.056, .052, .050, .052], seg=6, n=1), T, wear=.15) for a in
        ([(.0,.03,.90), (-.012,.03,.985), (.005,.025,1.06), (.05,.02,1.115)], [(.15,.02,.86), (.195,.02,.93), (.255,.01,.97), (.32,.0,.975)], [(-.15,.02,.86), (-.20,.02,.93), (-.215,.01,1.0), (-.195,.0,1.06)])]
slv = t.add(ball(.080, .080, .085, 0, n=2.4, k=3), W, at=(.270, -.045, .375), rot=(-10, -35, 0), mirror=True, wear=.15)
hand = t.add(tube([(.300,-.055,.33), (.345,-.08,.285), (.40,-.11,.275), (.445,-.135,.305), (.46,-.15,.365)], [.052, .053, .052, .050, .052], seg=6, n=1), T, mirror=True, wear=.15)
leg = t.add(ball(.105, .130, .075, 0, n=2.8, k=3, seat=.07), O, at=(.125, -.035, .068), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.19), 'Chest': (0,0,.28), 'UpperChest': (0,0,.36), 'Neck': (0,0,.42), 'Head': (0,0,.45),
  'LeftShoulder': (.10,0,.42), 'LeftUpperArm': (.215,-.02,.435), 'LeftLowerArm': (.27,-.045,.375), 'LeftHand': (.32,-.07,.31),
  'LeftUpperLeg': (.125,0,.15), 'LeftLowerLeg': (.125,-.01,.11), 'LeftFoot': (.125,-.03,.04)}
t.paint(main=W, sub=[T], wood='natural')
# 作家性版（_sakka）: 白い塗りは刷毛目を弱める
BD = two_tone(lambda p: np.abs(p[:,2]+.055) < .036, O, W); HD = two_tone(lambda p: (p[:,1] < 0) & ((p[:,0]/.268)**2+((p[:,2]+.012)/.205)**2 < 1), T, W)
t.sakka(body, *sakka.join(BD, lambda p: p[:,0]-.02+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (.055,), lambda p: p[:,1] < 0, w=.055, key=T))
t.sakka(head, *sakka.join(HD, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.08, -.08), lambda p: p[:,1] > 0, w=.062, key=T))       # 後頭部
t.sakka(slv, mark=sakka.brush(k=.055)); t.sakka(hand, *sakka.leave(T, sakka.end(2, .325, -1))); t.sakka(leg, *sakka.leave(O, sakka.end(2, -.028, seed=4)))
t.sakka(horn[1], 'natural')       # 左の頭の触手だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={body: 'spine', pack: 'Chest', slv: 'LeftUpperArm', hand: 'LeftUpperArm', leg: 'LeftLowerLeg'}, amp=dict(head=.8, arm=.85))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'uchu_uchufuku'], check=True)
