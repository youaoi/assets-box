# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ほうきの妖怪。頭レベル0。骨タイプ stand。逆立ちした古い座敷ぼうき。穂先がつんつん頭、柄が体。片方の目だけ大きい
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_houki'); M = 'yellow'
W = lambda z: .185+.25*np.clip(z/.40, 0, 1.3)**.85      # 穂先の扇の半幅
def straw(red=True):
    def f(p):
        k = np.abs((p[:,0]/W(p[:,2])*8+.5) % 1-.5); c = np.where((k < .07)[:,None], color(M)*.84, color(M)); q = .10*(p[:,0]/.4)**2
        st = (np.abs(p[:,2]-.055-q) < .013) | (np.abs(p[:,2]-.105-q) < .013); return np.where((st & red)[:,None], color('blue'), c)
    return f
TOP = [.43, .35, .53, .41, .60, .45, .565, .46, .63, .45, .585, .42, .54, .36, .45]      # ばらばらの穂の先の高さ
def fan():
    """根もとから広がる厚い扇。前後の面を縦の列でつなぎ、先だけ薄くする"""
    bm = bmesh.new(); n = len(TOP); U = np.linspace(-1, 1, n); G = []
    for sg in (-1, 1):
        g = []
        for u, tz in zip(U, TOP):
            e = 1-.45*abs(u)**4; g.append([bm.verts.new((u*hx, sg*hy*e, z)) for hx, hy, z in ((.17,.125,0), (.32,.185,.12), (.42,.185,.27), (.455+.05*(tz-.35),.035,tz))])
        G.append(g)
    F, B = G; f = bm.faces.new
    for i in range(n-1):
        for k in range(3): f((F[i][k], F[i+1][k], F[i+1][k+1], F[i][k+1])); f((B[i+1][k], B[i][k], B[i][k+1], B[i+1][k+1]))
        f((F[i][3], F[i+1][3], B[i+1][3], B[i][3])); f((F[i+1][0], F[i][0], B[i][0], B[i+1][0]))
    for i in (0, n-1):
        for k in range(3): f((F[i][k], F[i][k+1], B[i][k+1], B[i][k]))
    return bm
head = t.add(fan(), straw(), at=(0, 0, .40), grain='z', wear=.15)
q = t.parts[head][0].data; q.polygons.foreach_set('use_smooth', [False]*len(q.polygons))      # 薄い先の縁が黒く焼けないように
cord = t.add(lathe([(.02,0), (.15,0), (.176,.022), (.176,.048), (.15,.07), (.02,.07)], seg=16, n=1), 'blue', at=(0, 0, .37), grain='x', wear=.15)
e1 = t.add(ball(.112, .09, .112, 0, k=4), eyeball(M, .50, 0, -.05, .48, -.25, .112), at=(.150, -.180, .62), rot=(0, 0, 12), grain='x', wear=0)
e2 = t.add(ball(.085, .07, .085, 0, k=4), eyeball(M, .35, 0, -.10, .50, .25, .085), at=(-.135, -.185, .605), rot=(0, 0, -12), grain='x', wear=0)
body = t.add(ball(.165, .155, .19, 5, n=2.5, k=5), two_tone(lambda p: (np.abs(p[:,2]+.055) < .009) | (np.abs(p[:,2]-.055) < .009), color('natural')*.80, 'natural'), at=(0, 0, .245), grain='z', wear=.15)
arm = t.add(tube([(.13,0,.32), (.235,-.02,.27), (.295,-.05,.33)], [.046,.046,.052], seg=7, n=1), 'blue', mirror=True, grain='x', wear=.15)
leg = t.add(ball(.095, .125, .072, 0, n=2.6, k=3, seat=.07), 'blue', at=(.105, -.045, .068), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.12), 'Spine': (0,0,.17), 'Chest': (0,0,.24), 'UpperChest': (0,0,.31), 'Neck': (0,0,.37), 'Head': (0,0,.39),
  'LeftShoulder': (.08,0,.33), 'LeftUpperArm': (.14,0,.32), 'LeftLowerArm': (.235,-.02,.27), 'LeftHand': (.295,-.05,.33),
  'LeftUpperLeg': (.105,0,.15), 'LeftLowerLeg': (.105,0,.10), 'LeftFoot': (.105,-.02,.05)}
t.paint(main=[M, color(M)*.86], sub='blue', wood=['natural', color('natural')*.80])
t.sakka(head, *sakka.join(straw(), lambda p: p[:,0]+.008*np.sin(p[:,2]*18), lambda p: p[:,2], (.33, .20), lambda p: p[:,1] > 0, w=.06, line=lambda p: .475-.10*np.sin(p[:,0]*9+.6)-p[:,2]-sakka.wob(p[:,0], 5, .018, 12)))
t.sakka(cord, 'natural'); t.sakka(leg, *sakka.leave('blue', sakka.end(2, -.022, seed=4))); t.sakka(arm, *sakka.leave('blue', sakka.end(0, .27, -1, seed=6)))
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='stand', joints=JOINTS, amp=dict(arm=.45, head=.7), bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
