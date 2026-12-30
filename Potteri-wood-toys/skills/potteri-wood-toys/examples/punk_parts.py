# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""パンク・メタルの動物10体の共通部品（鋲、とげ髪、首輪、革ブーツ）。手本ではなく、punk_*.py が読み込む部品"""
import os, sys
_h = os.path.dirname(os.path.abspath(__file__))
for _p in (os.environ.get('POTTERI'), os.path.join(_h, '..', 'scripts')):
    if _p and os.path.isfile(os.path.join(_p, 'potteri.py')): sys.path.insert(0, _p); break
from potteri import *
import potteri, sakka
rad = math.radians
LEATHER, SILVER = C(90,82,81), C(206,200,192)       # 革と鋲。目の黒と一緒に「固定」に入り、色を替えても変わらない
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
def cone(r, h, seg=6, mid=True):
    """先を丸く落とした木の鋲・とげ"""
    return lathe([(r, 0)]+([(r*.66, h*.55)] if mid else [])+[(r*.26, h)], seg=seg, n=1)
def stud(t, i, o, d, r=.032, h=.055, col=SILVER, mirror=False, aim=None, seg=6, mid=False, sink=.008, wear=.3):
    """部品 i の表面（o から d の向き）に鋲を立てる。aim を渡すと法線でなくその向きに立てる。番号のリストを返す"""
    p, n = t.surf(i, o, d); n = Vector(aim).normalized() if aim else n
    k = t.add(cone(r, h, seg, mid), col, matrix=Matrix.Translation(p-n*sink) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4(), mirror=mirror, wear=wear)
    return [k, k+1] if mirror else [k]
def band(t, at, rx, ry, h, angs, rot=(0,0,0), r=.03, sh=.055, col=LEATHER, seg=14, studcol=SILVER):
    """鋲を並べた革の輪（首輪・腕輪）。angs は鋲の角度（正面 0、本人の左 +）"""
    M = place(at, rot); bm = lathe([(.93, -h/2), (1, -h*.3), (1, h*.3), (.93, h/2)], seg=seg, n=1)
    for v in bm.verts: v.co.x *= rx; v.co.y *= ry
    k = [t.add(bm, col, matrix=M, grain='x', wear=.2)]
    for a in angs:
        a = rad(a); n = Vector((math.sin(a)/rx, -math.cos(a)/ry, 0)).normalized(); p = Vector((rx*math.sin(a), -ry*math.cos(a), 0))
        k.append(t.add(cone(r, sh, 6, False), studcol, matrix=M @ Matrix.Translation(p-n*.008) @ n.to_track_quat('Z','Y').to_matrix().to_4x4(), wear=.3))
    return k
def light(t, i, ratio):
    """大きい部品だけ先に軽くする（上限に収まれば、エンジンは鋲やとげを崩さない）。平らな足の裏は床に戻す"""
    for o, *_ in t.parts[i:i+1+(i in t.pair)]:
        l = min(v.co.z for v in o.data.vertices); n = sum(v.co.z < l+.002 for v in o.data.vertices)
        bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
        if n >= 4 and l < .02:
            for v in o.data.vertices:
                if v.co.z < l+.03: v.co.z = l
SOLE = two_tone(lambda p: p[:,2] < -.040, 'natural', LEATHER)
def boots(t, x=.142, y=-.07, rx=.115, ry=.145, rz=.088, ratio=.6):
    """白木の厚底の革ブーツ"""
    k = t.add(ball(rx, ry, rz, 0, n=2.7, k=3, seat=.06), SOLE, at=(x, y, rz-.003), mirror=True, grain='y', wear=.15); light(t, k, ratio); return k
def ring(t, at, R=.045, r=.013, col=SILVER, rot=(90,0,0), mirror=False, seg=10, side=5):
    """鼻輪・ピアス"""
    bm = bmesh.new(); V = [[bm.verts.new(((R+r*math.cos(b))*math.cos(a), (R+r*math.cos(b))*math.sin(a), r*math.sin(b))) for b in np.linspace(0, 2*math.pi, side, endpoint=False)] for a in np.linspace(0, 2*math.pi, seg, endpoint=False)]
    for i in range(seg):
        for j in range(side): bm.faces.new((V[i][j], V[(i+1) % seg][j], V[(i+1) % seg][(j+1) % side], V[i][(j+1) % side]))
    k = t.add(bm, col, at=at, rot=rot, mirror=mirror, wear=.3); return [k, k+1] if mirror else [k]
def standj(arm=(.232,.465), hand=(.32,.29), y=-.05, neck=.50, leg=.14, hip=.18, tail=None):
    J = {'Hips': (0,0,hip), 'Spine': (0,0,hip+.06), 'Chest': (0,0,(hip+neck)/2), 'UpperChest': (0,0,neck-.10), 'Neck': (0,0,neck-.03), 'Head': (0,0,neck),
      'LeftShoulder': (arm[0]*.5,y,arm[1]), 'LeftUpperArm': (arm[0],y,arm[1]), 'LeftLowerArm': ((arm[0]+hand[0])/2,y,(arm[1]+hand[1])/2), 'LeftHand': (hand[0],y,hand[1]),
      'LeftUpperLeg': (leg,0,.17), 'LeftLowerLeg': (leg,0,.10), 'LeftFoot': (leg,0,.05)}
    if tail: J['Tail'] = tail
    return J
def quadj(fx=.15, fy=-.06, hx=.155, hy=.31, head=(0,-.07,.47), tail=(0,.42,.42)):
    return {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': head,
      'LeftShoulder': (.10,fy,.28), 'LeftUpperArm': (fx,fy,.22), 'LeftLowerArm': (fx,fy,.13), 'LeftHand': (fx,fy,.05),
      'LeftUpperLeg': (hx,hy,.22), 'LeftLowerLeg': (hx,hy,.13), 'LeftFoot': (hx,hy,.05), 'Tail': tail}
def B(ids, bone): return {i: bone for i in ids}
def tail_soft(f=.5):
    """大きいしっぽが前へ振れて背中に食い込むのを抑える"""
    import motions; d0 = motions.drive
    def drive(*a, **k):
        K = d0(*a, **k)
        if 'Tail' in K: p, y, r = K['Tail']; K['Tail'] = (p*f if p > 0 else p, y, r)
        return K
    motions.drive = drive
HEADSEAM = lambda p: p[:,0]+.010*np.sin(p[:,2]*12)       # 後頭部の継ぎ目
MIDSEAM = lambda p: p[:,0]+.008*np.sin(p[:,2]*22)        # お腹の継ぎ目
Z = lambda p: p[:,2]
_reduce0 = potteri._reduce
def _reduce(t, max_tris):
    """三角形を減らすと体の面が動き、目のふちが埋まる。減らした後の面に、目を沿わせて置き直す"""
    _reduce0(t, max_tris)
    for k, h in t.eye_on.items():
        if h in t.pair and t.parts[k][0].data.vertices[0].co.x < 0: h += 1
        b = bmesh.new(); b.from_mesh(t.parts[h][0].data); tr = BVHTree.FromBMesh(b); b.free(); me = t.parts[k][0].data
        V = np.array([v.co for v in me.vertices]); m = len(V)//2; rim, top = V[:m], V[-1]; c = rim.mean(0); n = Vector(top-c).normalized()      # _dome は ふち・中の輪・頂点 の順
        q = [tr.ray_cast(Vector(p)+n*.15, -n)[0] for p in [*rim, *(c+(rim-c)*.5), c]]; q = np.array([p for p in q if p is not None]); g = q.mean(0)
        w = Vector(np.linalg.svd(q-g)[2][2]); w = w if w.dot(n) > 0 else -w; R = n.rotation_difference(w).to_matrix(); lift = float(((q-g) @ np.array(w)).max())
        for v in me.vertices: v.co = R @ (v.co-Vector(c))+Vector(g)+w*(lift+.0012)
potteri._reduce = _reduce
