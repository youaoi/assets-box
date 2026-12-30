# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 三つ首の番犬。顔レベル3、体レベル5。骨タイプ quad。まん中は起きていて、左の首は居眠り中。黄色い首輪に骨の札、まゆの点で目が四つに見える
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hakaba_banken'); M, D, Y, N = C(168,106,92), C(168,106,92)*.74, 'yellow', 'natural'
body = t.add(ball(.300, .325, .230, 5, k=5), M, at=(0, .15, .340), grain='y', wear=.15)
def dog(x, y, z, s, turn, sleep, k):
    """首1つ。sleep=True は目を閉じる"""
    m = place((x, y, z), (0, 0, turn)); q = lambda at, rot=(0, 0, 0): m @ place(at, rot)
    def face(p):
        c = np.broadcast_to(M, p.shape).copy()
        c[(p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.110*s)/(.036*s), (p[:,2]-.105*s)/(.026*s)) < 1)] = color(N)       # まゆの点。目が4つに見える番犬
        if sleep: u, v = np.abs(p[:,0])-.150*s, p[:,2]-.016*s; c[(p[:,1] < 0) & (np.abs(u) < .044) & (np.abs(v-7*u*u+.008) < .0105)] = color('ink')
        return c
    h = t.add(ball(.290*s, .270*s, .235*s, 3, n=2.2, k=k), face, matrix=m, grain='x', wear=.15)
    nose = two_tone(lambda p: (p[:,1] < 0) & (np.hypot(p[:,0]/.040, (p[:,2]-.030*s)/.030) < 1), 'ink', N)
    t.add(ball(.105*s, .085*s, .072*s, 0, n=2.2, k=3), nose, matrix=q((0, -.255*s, -.075*s)), grain='x', wear=.15)
    e = [t.add(plate([(-.085*s,0), (.085*s,0), (.085*s,.090*s), (.030*s,.185*s), (-.025*s,.185*s), (-.070*s,.110*s)], .085*s, .024, n=1, seg=1), D, matrix=q((g*.165*s, -.01, .165*s), (0, g*16, 0)), grain='z', wear=.3) for g in (1, -1)]
    if not sleep:
        for g in (1, -1):
            d = m.to_3x3() @ Vector((g*.66, -1, 0)); o = m @ Vector((0, 0, .016*s)); a, n = t.surf(h, o, d)
            i = t.add(_dome(.034*(.5+.5*s), .0068, 12), 'ink', matrix=Matrix.Translation(a+n*.0045) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4(), paint=True); t.eye_on[i] = h
    return h, e
from potteri import _dome
mid, e0 = dog(0, -.170, .735, 1.0, 0, False, 6)
lef, e1 = dog(.365, -.055, .545, .76, 34, True, 5)
rig_, e2 = dog(-.365, -.055, .545, .76, -34, False, 5)
collar = t.add(lathe([(.215,-.035), (.250,-.035), (.262,0), (.250,.035), (.215,.035), (.215,-.035)], seg=16, n=1), Y, at=(0, -.110, .505), rot=(14, 0, 0), grain='x', wear=.15)
tag = t.add(tube([(-.065,0,0), (-.035,0,0), (.035,0,0), (.065,0,0)], [.040, .026, .026, .040], seg=6, n=1), N, at=(0, -.375, .425), grain='x', wear=.15)
fore = t.add(ball(.098, .110, .115, 0, n=2.7, k=3, seat=.06), D, at=(.165, -.08, .112), mirror=True, wear=.15)
hind = t.add(ball(.098, .110, .115, 0, n=2.7, k=3, seat=.06), D, at=(.165, .31, .112), mirror=True, wear=.15)
tail = t.add(tube([(0,.44,.40), (0,.53,.46), (0,.56,.56)], [.052, .054, .042], seg=7, n=2), D, grain='z', wear=.15)
JOINTS = {'Hips': (0,.31,.30), 'Spine': (0,.28,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.42), 'Neck': (0,-.03,.46), 'Head': (0,-.06,.49),
  'LeftShoulder': (.10,-.08,.28), 'LeftUpperArm': (.165,-.08,.21), 'LeftLowerArm': (.165,-.08,.12), 'LeftHand': (.165,-.08,.05),
  'LeftUpperLeg': (.165,.31,.21), 'LeftLowerLeg': (.165,.31,.12), 'LeftFoot': (.165,.31,.05), 'Tail': (0,.43,.40)}
t.paint(main=[M, D], sub=Y)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(M, lambda p: p[:,1]-.13+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.04, .08), lambda p: p[:,0] > .03, w=.055))       # 左の脇腹
t.sakka(mid, *sakka.join(M, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.07, -.06), lambda p: p[:,1] > .02, w=.062))       # 後頭部
t.sakka(lef, mark=sakka.brush()); t.sakka(rig_, mark=sakka.brush())
for i in (fore, hind): t.sakka(i, *sakka.leave(D, sakka.end(2, -.060)))
t.sakka(tail, *sakka.leave(D, sakka.end(2, .535, -1))); t.sakka(e0[1], 'natural')       # まん中の右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, amp=dict(head=.6, body=.7), bind={body: 'Spine', collar: 'UpperChest', tag: 'UpperChest', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
if __name__ == '__main__' and not FAST:       # 裂けた首輪を作り直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dokuhaka_naosu.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'hakaba_banken'], check=True)
