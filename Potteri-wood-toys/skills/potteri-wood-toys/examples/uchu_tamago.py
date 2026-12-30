# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# いん石の卵。殻レベル3、中身レベル3。骨タイプ stand（殻の下半分は床、中身が胸、殻のふたが頭、縁にかけた触手が腕）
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
t = Toy('uchu_tamago'); S, D, G = C(136,122,126), C(104,92,97), C(176,180,98)
CR = [((-.62,-.62,-.2), .085), ((.78,-.5,-.45), .10), ((.95,.2,.05), .07), ((-.9,.25,-.5), .10), ((0,1,-.1), .11), ((.15,-.9,-.75), .06), ((-.4,.8,.1), .07), ((.6,.75,-.6), .07)]
def rock(p):      # くぼみは塗り分けで描く
    k = np.zeros(len(p), bool); u = p-np.array([0, 0, .33]); u = u/np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]
    for d, r in CR: d = np.array(d)/np.linalg.norm(d); k |= np.linalg.norm(u-d, axis=1) < r*2.6
    return np.where(k[:, None], color(D), color(S))
def shell(prof, rim, seg=16, a=.042):
    """割れ口がぎざぎざの殻。rim: 割れ口の高さ"""
    bm = lathe(prof, seg=seg, n=1)
    for v in bm.verts:
        if abs(v.co.z-rim) < .004 and v.co.xy.length > .1: k = round(math.atan2(v.co.y, v.co.x)/(2*math.pi/seg)); v.co.z += a if k % 2 else -a
    return bm
low = t.add(shell([(.17,0), (.27,.028), (.360,.13), (.395,.27), (.375,.44), (.32,.44)], .44), rock, grain='x', wear=.3)
core = t.add(ball(.315, .310, .270, 3, k=7), G, at=(0, 0, .520), grain='x', wear=.15)
eyeb = big(core, 0, .600, .125, .056)
CAPC = lambda p: rock(p*np.array([1., 1, -1])+np.array([0, 0, .33]))
cap = t.add(shell([(.29,.0), (.325,.0), (.300,.11), (.225,.205), (.11,.255), (.0,.265)], .0), CAPC, at=(.03, .04, .757), rot=(-13, 12, 0), grain='x', wear=.3)
arm = t.add(tube([(.215,-.16,.50), (.29,-.215,.535), (.35,-.255,.515), (.38,-.275,.44), (.385,-.28,.35)], [.054, .054, .053, .053, .058], seg=7, n=1), G, mirror=True, wear=.15)
JOINTS = {'Hips': (0,0,.16), 'Spine': (0,0,.26), 'Chest': (0,0,.36), 'UpperChest': (0,0,.50), 'Neck': (0,.02,.66), 'Head': (0,.04,.72),
  'LeftShoulder': (.12,-.08,.50), 'LeftUpperArm': (.26,-.19,.50), 'LeftLowerArm': (.36,-.26,.49), 'LeftHand': (.39,-.285,.36)}
t.paint(main=[S, D], sub=G)
# 作家性版（_sakka）
AZ = math.radians(40)
t.sakka(low, *sakka.join(rock, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*14), lambda p: p[:,2]-.24, (.075, -.085), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.055, line=sakka.end(2, .050)))
t.sakka(cap, mark=sakka.brush(seed=8)); t.sakka(core, mark=sakka.brush(seed=3))
t.sakka(arm, *sakka.leave(G, sakka.end(2, .385))); t.sakka(arm+1, 'natural', only=True)       # 右の触手だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, amp=dict(kubi=0, head=.6, body=.45, arm=.5, armf=.4),
        bind={low: 'Hips', core: 'Chest', eyeb: 'Chest', arm: 'LeftUpperArm'})
