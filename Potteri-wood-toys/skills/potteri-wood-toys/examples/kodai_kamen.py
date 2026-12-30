# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 青銅の仮面。顔レベル2、体レベル5。骨タイプ stand（硬い動き）。飛び出した筒の目、翼のような大耳、にんまり口、金の額かざり
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_kamen'); G, D, K = C(108,116,100), C(82,88,76), C(226,170,80)
def FC(p):      # 金の仮面と、にんまり口
    x, z = p[:,0], p[:,2]; m = (p[:,1] < -.10) & (((np.abs(x)/.312)**3.2+(np.abs(z+.02)/.205)**3.2) < 1)
    c = np.where(m[:,None], color(K), color(G)); c[m & (np.abs(z+.150-1.0*x*x) < .0125) & (np.abs(x) < .235)] = color('ink'); return c
face = FC
head = t.add(ball(.350, .280, .260, 2, n=3.2, k=6), face, at=(0, -.02, .680), grain='x', wear=.15)
brow = t.add(plate([(-.13,-.030), (-.12,.030), (.02,.062), (.14,.034), (.15,-.022), (.02,.002)], .080, .022, n=1, seg=1), D, at=(.165, -.292, .832), mirror=True, grain='x', wear=.15)
cyl = t.add(lathe([(.080,0), (.080,.175), (.096,.192), (.096,.245), (.082,.262)], seg=12, n=1), two_tone(lambda p: p[:,2] > .184, K, D), at=(.158, -.225, .715), rot=(90, 0, 10), mirror=True, wear=.15)
t.eye(cyl, .205, .715, .048, y=-.3, flat=.3)
nose = t.add(ball(.054, .062, .072, 5, n=2.4, k=2), K, at=(0, -.306, .660), wear=.15)
er = [(0,-.090), (.085,-.150), (.205,-.150), (.245,-.090), (.245,.150), (.205,.205), (.085,.185), (0,.090)]
def EA(p):      # 四角い大耳の、うずのような切れこみ
    x, z = p[:,0]-.135, p[:,2]-.030; q = np.maximum(np.abs(x)/.080, np.abs(z)/.130); return (p[:,1] < -.02) & ((np.abs(q-.92) < .13) & ~((x < 0) & (z < -.02)) | (q < .36))
inner = two_tone(EA, D, K)
ear = t.add(plate(er, .120, .03, n=1, seg=1), inner, at=(.305, .01, .690), rot=(0, -8, -8), mirror=True, grain='x', wear=.15)
horn = t.add(tube([(0,-.235,.88), (0,-.265,1.00), (0,-.215,1.115), (0,-.115,1.105), (0,-.125,1.03)], [.056, .056, .054, .052, .052], seg=7, n=1), K, grain='z', wear=.15)
def RB(p): a = np.abs(p[:,0]); f = p[:,1] < 0; return f & ((np.abs(p[:,2]-.10+a*1.0) < .020) | (np.abs(p[:,2]-.02+a*1.0) < .012)) | (np.abs(p[:,2]+.135) < .012)
robe = two_tone(RB, K, G)
plain = two_tone(lambda p: RB(p) & ~((np.abs(p[:,2]-.02+np.abs(p[:,0])) < .02) & (p[:,1] < 0) & (np.abs(p[:,0]) < .15)), K, G)      # 作家性版: 蝶のまわりの内側の線を抜く
body = t.add(ball(.250, .220, .205, 5, k=4), robe, at=(0, 0, .305), grain='x', wear=.15)
arm = t.add(ball(.078, .085, .130, 0, n=2.4, k=3), G, at=(.268, -.06, .355), rot=(-22, -28, 0), mirror=True, wear=.15)
leg = t.add(ball(.112, .140, .082, 0, n=2.7, k=3, seat=.06), D, at=(.135, -.05, .080), mirror=True, grain='y', wear=.15)
def light(ids, r):      # 筒の目は減らすと縁が崩れるので、ほかの部品を先に軽くして、全体の減面を避ける
    for o in [t.parts[i][0] for i in ids]:
        bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = r; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
light([head, horn, body], .68); light([arm, arm+1, ear, ear+1], .70)
JOINTS = {'Hips': (0,0,.16), 'Spine': (0,0,.22), 'Chest': (0,0,.30), 'UpperChest': (0,0,.38), 'Neck': (0,0,.44), 'Head': (0,0,.46),
  'LeftShoulder': (.10,-.03,.43), 'LeftUpperArm': (.215,-.04,.435), 'LeftLowerArm': (.268,-.06,.355), 'LeftHand': (.32,-.08,.26),
  'LeftUpperLeg': (.135,0,.16), 'LeftLowerLeg': (.135,0,.10), 'LeftFoot': (.135,0,.05)}
t.paint(main=[G, D], sub=[K])
# 作家性版（_sakka）
t.sakka(body, *sakka.join(plain, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.055,), lambda p: p[:,1] < 0, w=.052))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.08, -.10), lambda p: p[:,1] > .02, w=.068))
t.sakka(arm, *sakka.leave(G, sakka.end(2, -.060, seed=6))); t.sakka(leg, *sakka.leave(D, sakka.end(2, -.026, seed=4)))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='stand', joints=JOINTS, hard=True, amp=dict(arm=.6, head=.5, body=.6), bind={body: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
