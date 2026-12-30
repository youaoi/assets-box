# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""Potteri-wood-toys: 木のおもちゃを作る共通エンジン。
座標: 正面 -Y / 右 +X / 上 +Z / 足元 z=0。全高はおよそ 1.0。
使い方は SKILL.md と examples/apple.py を参照。"""
import bpy, bmesh, math, os, sys, json
import numpy as np
import irokae
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

FAST = bool(os.environ.get('FAST'))          # FAST=1: 形の確認用の粗い出力
STEP = os.environ.get('STEP', '')            # 作る段階（SKILL.md の手順）。katachi=形と塗り分けだけ / tsujo=通常版だけ / sakka=できている通常版に、作家性の絵だけを足す / 空=通常版と作家性版を一度に
if STEP not in ('', 'katachi', 'tsujo', 'sakka'): sys.exit('STEP は katachi、tsujo、sakka のどれか')
TEX = 512 if FAST or STEP == 'katachi' else 1024
_rad = math.radians
_ease = lambda f: f*f*(3-2*f)

# ---------------------------------------------------------------- 色 (sRGB)
def C(r, g, b): return np.array((r, g, b), float)/255
PALETTE = dict(
    natural=C(244,207,163), yellow=C(234,170,66), orange=C(226,142,64), deeporange=C(205,108,48),
    red=C(203,96,72), pink=C(208,161,139), purple=C(143,102,106), plum=C(142,102,100),
    brown=C(144,90,55), darkbrown=C(112,71,50), rust=C(192,112,70),
    blue=C(122,139,155), sky=C(180,190,194), slate=C(153,160,158), teal=C(138,158,146),
    green=C(135,126,80), darkgreen=C(93,90,58),
    ink=C(52,40,36))
def color(c): return PALETTE[c] if isinstance(c, str) else np.asarray(c, float)
def two_tone(test, a, b):
    """塗り分け。test(p)->bool 配列。p は部品のローカル座標 (N,3)"""
    a, b = color(a), color(b)
    return lambda p: np.where(np.asarray(test(p))[:, None], a, b)

# ---------------------------------------------------------------- ぽってり
# x(t)=(R-k sin t)cos t,  y(t)=R(1+sin t)-c(cos2t+1)  を R で割った比 (k/R, c/R) で持つ
# ぽってりレベル L: 0=真円、5=基準(数式の「弱め」)、10=最大(ほぼ「強め」)。等間隔。小数も可
LEVEL_K, LEVEL_C = .22/1.2/5, .07/1.2/5      # R=1.2 で k=0.044L, c=0.014L
def pottari_level(L):
    if not 0 <= L <= 10: raise ValueError('ぽってりレベルは 0〜10')
    return LEVEL_K*L, LEVEL_C*L                # (k/R, c/R)
def pottari_curve(R, k, c, t):
    return (R-k*np.sin(t))*np.cos(t), R*(1+np.sin(t))-c*(np.cos(2*t)+1)
def _pottari(p, h, lv):
    """中心原点・半高 h の点を変形。s=sin t とみなすと球では数式と厳密に一致する"""
    kr, cr = pottari_level(lv)
    s = max(-1, min(1, p.z/h)); f = 1-kr*s
    return Vector((p.x*f, p.y*f, h*(s-2*cr*(1-s*s))))
def pottari(bm, level=5):
    """どの部品にも掛けられる版。外接箱の中心と半高を R とみなす"""
    P = np.array([v.co for v in bm.verts]); lo, hi = P.min(0), P.max(0)
    c = Vector((lo+hi)/2); h = (hi[2]-lo[2])/2
    for v in bm.verts: v.co = _pottari(v.co-c, h, level)+c
    return bm

# ---------------------------------------------------------------- 形
def _cubesphere(k):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2)
    if k > 1: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=k-1, use_grid_fill=True)
    for v in bm.verts: v.co = Vector([math.tan(x*math.pi/4) for x in v.co]).normalized()
    return bm
def ball(rx, ry, rz, level=5, n=2.0, k=10, dimple=None, seat=0):
    """ぽってり球。原点中心、半径 rx,ry,rz。n: 2=球 → 4=角丸の箱。
    dimple=(深さ,広さ): 頂上のくぼみ。 seat: 底を高さの何割平らに削るか(接地する部品は .03)"""
    bm = _cubesphere(k)
    for v in bm.verts:
        d = v.co; r = (abs(d.x)**n+abs(d.y)**n+abs(d.z)**n)**(-1/n)
        p = _pottari(Vector((d.x*r*rx, d.y*r*ry, d.z*r*rz)), rz, level)
        if dimple and p.z > 0: p.z -= dimple[0]*math.exp(-(p.x**2+p.y**2)/dimple[1]**2)
        p.z = max(p.z, -rz+2*rz*seat); v.co = p
    return bm
def _dome(r, h, seg=16):
    """目用の浅いドーム。裏の面なし"""
    bm = bmesh.new(); A = np.linspace(0, 2*math.pi, seg, endpoint=False); q = lambda f, z: [bm.verts.new((r*f*math.cos(a), r*f*math.sin(a), z)) for a in A]
    a, b, c = q(1, 0), q(.75, h*.7), bm.verts.new((0, 0, h))
    for i in range(seg): j = (i+1) % seg; bm.faces.new((a[i], a[j], b[j], b[i])); bm.faces.new((b[i], b[j], c))
    return bm
def rbox(sx, sy, sz, b=.034, seg=3):
    """角丸の箱。原点中心、辺の長さ sx,sy,sz、b: 面取り"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*sx, v.co.y*sy, v.co.z*sz))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.5, affect='EDGES'); return bm
def spline(pts, n, closed=True):
    P = np.array(pts, float); m = len(P); out = []
    g = (lambda i: P[i % m]) if closed else (lambda i: P[i] if 0 <= i < m else (2*P[0]-P[1] if i < 0 else 2*P[-1]-P[-2]))
    for i in range(m if closed else m-1):
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out if closed else out+[P[-1]]
def plate(pts, th, b=.026, n=3, seg=3):
    """板から切り出した部品(葉・耳・羽・ひれ)。輪郭 (横,縦) → XZ 面、厚み th は Y 方向"""
    o = spline(pts, n) if n > 1 else [np.array(p, float) for p in pts]
    b = min(b, th*.49); c = sum(o)/len(o); m = len(o); bm = bmesh.new(); rings = []
    prof = [(b*(1-math.sin(a)), -th/2+b*(1-math.cos(a))) for a in np.linspace(0, math.pi/2, seg+1)]
    for ins, y in prof+[(x, -z) for x, z in reversed(prof)]:
        r = []
        for q in o:
            l = np.linalg.norm(q-c); w = c+(q-c)*max(.05, 1-ins/l); r.append(bm.verts.new((w[0], y, w[1])))
        rings.append(r)
    for a, q in zip(rings, rings[1:]):
        for i in range(m): bm.faces.new((a[i], a[(i+1) % m], q[(i+1) % m], q[i]))
    bmesh.ops.poke(bm, faces=[bm.faces.new(rings[0]), bm.faces.new(rings[-1])]); return bm
def lathe(prof, seg=28, n=3):
    """ろくろ挽き(こま・車輪・きのこ・柄)。prof: [(半径,高さ)] を下から上へ。
    角を立てたい所は同じ点を 2 回書く"""
    P = spline(prof, n, False) if n > 1 else prof
    bm = bmesh.new(); R = []
    for r, z in P:
        r = max(r, 1e-4); R.append([bm.verts.new((r*math.cos(a), r*math.sin(a), z)) for a in np.linspace(0, 2*math.pi, seg, endpoint=False)])
    for a, b in zip(R, R[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i+1) % seg], b[(i+1) % seg], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=5e-4); return bm
def tube(path, radii, seg=14, n=4):
    """曲がった丸棒(枝・しっぽ・首・腕)。端は丸く閉じる。path: 3D 点列、radii: 各点の半径"""
    Q = [np.append(p, r) for p, r in zip(path, radii)]; S = np.array(spline(Q, n, False)); P, r = S[:, :3], S[:, 3]
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    st = []
    for a in np.linspace(.2, math.pi/2, 4)[:-1]: st.append((P[0]-T[0]*r[0]*math.cos(a)*.8, T[0], r[0]*math.sin(a)))
    st += list(zip(P, T, r))
    for a in np.linspace(math.pi/2, .2, 4)[1:]: st.append((P[-1]+T[-1]*r[-1]*math.cos(a)*.8, T[-1], r[-1]*math.sin(a)))
    bm = bmesh.new(); R = []; u = np.array([1., 0, 0]) if abs(T[0][0]) < .9 else np.array([0, 1., 0])
    for c, t, q in st:
        u = u-t*(u@t); u /= np.linalg.norm(u); v = np.cross(t, u)
        R.append([bm.verts.new(c+q*(u*math.cos(a)+v*math.sin(a))) for a in np.linspace(0, 2*math.pi, seg, endpoint=False)])
    for a, b in zip(R, R[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i+1) % seg], b[(i+1) % seg], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return bm

# ---------------------------------------------------------------- 木目
def _h(i, j, k, s):
    n = (i*374761393+j*668265263+k*2147483647+int(s*1000)*1274126177) & 0xffffffff
    n = ((n ^ (n >> 13))*1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff)/65535.
def noise(p, s=0):
    i = np.floor(p).astype(np.int64); f = _ease(p-i); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
                r = r+w*_h(i[:,0]+a, i[:,1]+b, i[:,2]+c, s)
    return r
GRAIN = 1.2      # 調整済み。濃くしない
def wood(p, ax, seed):
    """明るさの倍率。軸 ax に流れる繊維 + 年輪の細い線"""
    q = np.roll(p, -ax, axis=1)+seed; S = lambda a, b: q*np.array([a, b, b])
    broad = noise(S(.8,4), 1)-.5; fib = noise(S(3,90), 2)-.5; fib2 = noise(S(6,190), 3)-.5
    c = np.roll(p, -ax, axis=1); rr = np.hypot(c[:,1]+.21, c[:,2]-.37)+(noise(S(.8,3), 4)-.5)*.10
    k = rr*21+noise(S(.5,1), 7)*2; f = k % 1; amp = .35+.65*_h(np.floor(k).astype(np.int64), 0, 0, 8)
    line = np.exp(-(np.minimum(f, 1-f)/.07)**2)*amp*np.clip(noise(S(1.6,9), 5)*1.7-.25, 0, 1)
    return 1+GRAIN*(.03*broad+.035*fib+.07*fib2-.085*line-.035*np.abs((k*3.3) % 1-.5)*2-.01*(f-.5))+.017

# ---------------------------------------------------------------- 組み立て
def place(at=(0,0,0), rot=(0,0,0)):
    return Matrix.Translation(at) @ Euler([_rad(a) for a in rot]).to_matrix().to_4x4()
class Toy:
    def __init__(s, name):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.name = name; s.parts = []; s.wear = []; s.zones = None; s.eye_on = {}; s.alt = {}; s.pair = set()
    def add(s, bm, col, at=(0,0,0), rot=(0,0,0), mirror=False, grain='z', paint=False, matrix=None, wear=1.):
        """部品を足して番号を返す。mirror: 左右対称にもう1つ。grain: 木目の流れる軸(ローカル x/y/z)。
        paint=True: 木目なし(目・鼻)"""
        m = matrix or place(at, rot); idx = len(s.parts)
        for sg in ((1, -1) if mirror else (1,)):
            b = bm.copy(); lp = [c for v in b.verts for c in v.co]; me = bpy.data.meshes.new('p')
            for v in b.verts: p = m @ v.co; v.co = Vector((p.x*sg, p.y, p.z))
            b.normal_update(); bmesh.ops.recalc_face_normals(b, faces=b.faces)
            if b.calc_volume(signed=True) < 0 and all(e.is_manifold for e in b.edges): bmesh.ops.reverse_faces(b, faces=b.faces)     # 裏返ると真っ黒に焼ける
            b.to_mesh(me); b.free()
            me.attributes.new('lp', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', lp)
            me.attributes.new('pid', 'FLOAT', 'POINT').data.foreach_set('value', [float(len(s.parts)+1)]*len(me.vertices))
            me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
            o = bpy.data.objects.new('p', me); bpy.context.collection.objects.link(o)
            f = col if callable(col) else (lambda p, c=color(col): np.broadcast_to(c, p.shape).copy())
            s.parts.append((o, f, 'xyz'.index(grain), len(s.parts)*7.31, paint)); s.wear.append(wear)
        if mirror: s.pair.add(idx)
        return idx
    def surf(s, i, origin, d):
        """部品 i の表面を、origin から見て方向 d の外側から当てた点と法線"""
        bm = bmesh.new(); bm.from_mesh(s.parts[i][0].data); t = BVHTree.FromBMesh(bm); bm.free()
        d = Vector(d).normalized(); h = t.ray_cast(Vector(origin)+d*5, -d)
        if h[0] is None: raise ValueError('表面に当たりません: origin と d を確認')
        return h[0], h[1]
    def eye(s, i, x, z, r=.027, mirror=True, flat=.2, y=0, d=(0, -1, 0)):
        """部品 i の正面 (x,z) に黒い点の目を貼る。魚など横に付けるときは y と d(外向きの向き)も渡す"""
        p, n = s.surf(i, (x, y, z), d)
        k = s.add(_dome(r, r*flat), 'ink', matrix=Matrix.Translation(p+n*.002) @ n.to_track_quat('Z','Y').to_matrix().to_4x4(), mirror=mirror, paint=True)
        for j in range(k, len(s.parts)): s.eye_on[j] = i
        return k
    def paint(s, main, sub=None, wood='natural'):
        """塗る場所を色の名前で決める(色替え用)。それぞれ色名か、色名のリスト。どこにも入れない色は固定になる"""
        L = lambda v: [] if v is None else [color(c) for c in (v if isinstance(v, (list, tuple)) else [v])]
        s.zones = dict(main=L(main), sub=L(sub), wood=L(wood))
    def sakka(s, i, col=None, mark=None, wear=None, only=False):
        """作家性版での部品 i の塗り。col: 色（名前か関数）、mark: 明るさの倍率を返す関数（sakka.py）、wear: 角の擦れ。書かないものは通常版と同じ。
        対の部品は両方に効く。片方だけ変えるときは only=True（i が本人の左、i+1 が右）。1つでも書くと、t.build が <名前>_sakka も書き出す"""
        f = col if col is None or callable(col) else (lambda p, c=color(col): np.broadcast_to(c, p.shape).copy())
        for j in ([i, i+1] if i in s.pair and not only else [i]): s.alt[j] = (f, mark, wear)
    def build(s, out='out', max_tris=1400, bones=None, joints=None, bind=None, hard=False, amp=None, ashiura=None):
        """bones: 骨タイプ stand/round/quad/car/fish/bird_fly/bird_perch/plane/jelly/top。None なら骨なし。hard=True: つぶれない動き。
        amp: 動きの大きさ {'arm','armf','head','body','leg'}（既定 1）と、標準の立ち姿で首をかしげる角度 'kubi'（動物は -6、ほかは 0）。
        joints: {骨: 付け根の座標}、bind: {部品番号: 骨}（references/rig.md）
        ashiura: 三角形を減らしたあと、足の裏を平らに戻すか。既定は、足で立つ stand と quad だけ True。False は、この直しの前に作った手本を同じ形で作り直すため"""
        s.ashiura = bones in ('stand', 'quad') if ashiura is None else ashiura
        out = os.path.abspath(out); os.makedirs(out, exist_ok=True); f = lambda e: os.path.join(out, s.name+e)
        if STEP == 'sakka': return _tasu(s, f, out)
        if STEP: _kesu(f, STEP)
        if STEP: s.alt = {}
        if bones:
            import rig; o, arm = rig.build_rigged(s, out, joints, bind or {}, max_tris, bones, hard, **(amp or {}))
        else: arm = None; o = _finish(s, max_tris, f('_tex.png'))
        if not arm:
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
            bpy.ops.export_scene.gltf(filepath=f('.glb'), use_selection=True, export_format='GLB')
        if s.alt: irokae.swap_texture(f('.glb'), open(f('_sakka_tex.png'), 'rb').read(), f('_sakka.glb'))      # 通常版の絵だけを入れ替える。形、UV、骨、動きは同じ
        import kenri; kenri.stamp(out, s.name)      # 生成物に著者名とライセンスを付ける
        if not os.environ.get('NORENDER') and STEP != 'katachi': _render(o, f, arm, f('_sakka_tex.png') if s.alt else None)
        rep = _check(o, s, bones)
        if arm: rep['骨タイプ'] = bones; rep['骨'] = len(arm.data.bones); rep['動き'] = [t.name for t in arm.animation_data.nla_tracks]
        json.dump(rep, open(f('_check.json'), 'w'), ensure_ascii=False, indent=1)
        print('CHECK', json.dumps(rep, ensure_ascii=False)); return o

def _cull(t):
    """ほかの部品の中に隠れた面を消し、その分の三角形を見える所へ回す。同じ骨の部品どうしは浅く、胴と頭は深い所だけ。手足は動いて見えるので触らない"""
    G = [max((g.name for g in p[0].vertex_groups), default='') if len(p[0].vertex_groups) == 1 else '*' for p in t.parts]; T = []
    for p in t.parts: b = bmesh.new(); b.from_mesh(p[0].data); T.append(BVHTree.FromBMesh(b)); b.free()
    n = 0
    box = [(np.min(q, 0), np.max(q, 0)) for q in ([v.co[:] for v in p[0].data.vertices] for p in t.parts)]      # 相手の部品の外接箱の外にある点は、中とみなさない（角の近くでは法線の向きだけだと外の点も中と判定され、穴があく）
    for i, p in enumerate(t.parts):
        if any(w in G[i] for w in ('Arm', 'Tail')) or p[4]: continue
        b = bmesh.new(); b.from_mesh(p[0].data); hide = set()
        for j, tr in enumerate(T):
            if j == i or t.parts[j][4] or any(w in G[j] for w in ('Arm', 'Tail', 'Leg')): continue
            if any(w in G[i] for w in ('Leg', 'Foot')) and G[i] != G[j]: continue
            dep = .006 if G[i] == G[j] and G[i] != '*' else .055; ins = set()
            for v in b.verts:
                if (np.array(v.co) < box[j][0]).any() or (np.array(v.co) > box[j][1]).any(): continue
                q, nn, _, d = tr.find_nearest(v.co)
                if d > dep and (v.co-q).dot(nn) < -.5*d: ins.add(v)
            hide |= {f for f in b.faces if all(v in ins for v in f.verts)}
        n += sum(len(f.verts)-2 for f in hide); bmesh.ops.delete(b, geom=list(hide), context='FACES'); b.to_mesh(p[0].data); b.free()
    return n

def _reduce(t, max_tris):
    """上限を超えたら部品ごとに減らす。目と鼻は円が崩れるので減らさない"""
    n = lambda q: sum(len(f.vertices)-2 for f in q[0].data.polygons)
    keep = sum(n(q) for q in t.parts if q[4]); rest = [q for q in t.parts if not q[4]]; tot = sum(map(n, rest))
    if keep+tot <= max_tris: return
    r = (max_tris-keep)/tot*.985; print('DECIMATE', keep+tot, '->', max_tris)
    lows = [min(v.co.z for v in q[0].data.vertices) for q in rest]; fl = min(lows)
    def flat(q, l):      # 底が平らに削ってあるか。線や点で接する部品は直さない
        P = [v.co for v in q[0].data.vertices if v.co.z < l+.003]; return all(max(p[k] for p in P)-min(p[k] for p in P) > .03 for k in (0, 1))
    seat = [getattr(t, 'ashiura', False) and l < fl+.003 and flat(q, l) for q, l in zip(rest, lows)]
    for q in rest:
        o = q[0]; bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = r; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    for q, f in zip(rest, seat):      # 減らすと足の裏が傾き、1点だけで立つ。平らに削った底を床の高さへ戻す
        if f:
            for v in q[0].data.vertices:
                if v.co.z < fl+.032: v.co.z = fl

def _nuri(t, y, path, versions):
    """焼いた陰影 y に、部品の色と木目を塗って、色替え用の絵と値を書く。versions=[({} か t.alt, 名前の後ろ)]。{後ろ: できあがりの絵} を返す"""
    lp, pid, edge, top, ao, ac = (y[k] for k in ('lp', 'pid', 'edge', 'top', 'ao', 'ac')); TEX = int(round(len(pid)**.5))
    def coat(alt):      # 陰影は1回だけ焼き、塗りだけを版ごとに作る
        rgb = np.zeros((TEX*TEX, 3)); c0 = rgb.copy(); sh = rgb.copy()
        for k, (_, col, g, seed, paint) in enumerate(t.parts):
            c2, mk, wr = alt.get(k, (None,)*3); col = c2 or col
            s = pid == k+1
            if not s.any(): continue
            p = lp[s].astype(float); c = np.clip(col(p), 0, 1); c0[s] = c; f = np.ones(len(p)); e = np.zeros(len(p)); li = e+1
            if not paint:
                f = wood(p, g, seed)*(mk(p) if mk else 1); c = c*f[:, None]*(1-(1-f[:, None])*np.array([0,.25,.5]))     # 暗い所ほど赤み
                e = np.clip((edge[s]-.55)/.02, 0, 1)*(.55+.45*noise(p*26, 9))*(wr if wr is not None else t.wear[k]); c = c+(np.clip(c*1.22+.05, 0, 1)-c)*(e*.8)[:, None]   # 角の擦れ
                li = .96+.13*top[s]; c = c*li[:, None]
            c = c*(.55+.45*np.clip(ao[s]*1.15, 0, 1))[:, None]**np.array([.8,1,1.15])*(1-.42*np.clip(1-ac[s]*1.08, 0, 1))[:, None]**np.array([.8,1,1.2]); rgb[s] = c; sh[s] = irokae.shade(f, e, li, ao[s], ac[s])
        return rgb, c0, sh
    from scipy.ndimage import distance_transform_edt as D
    known = np.isin(pid, range(1, len(t.parts)+1)).reshape(TEX, TEX); ix = D(~known, return_distances=False, return_indices=True)
    fill = lambda a: np.clip(a.reshape(TEX, TEX, 3)[ix[0], ix[1]].reshape(-1, 3), 0, 1); up = lambda a: fill(a).reshape(TEX, TEX, 3)[::-1]
    from PIL import Image
    done = {}
    for alt, tag in versions:
        a, c0, sh = coat(alt); bs, zn, cl = irokae.split(c0, sh, known.ravel(), t.zones); irokae.save(path+tag, up(bs), up(zn), cl)
        done[tag] = fill(a)
        if tag: Image.fromarray(np.round(up(a)*255).astype(np.uint8)).save(path+tag+'_tex.png')
    return done

def _sha(p):
    import hashlib; return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def _kesu(f, step):
    """前の段階へ戻って作り直すとき、古くなった先の段階のファイルを消す（まぜて使わないように）"""
    old = ['_sakka.glb', '_sakka_tex.png', '_sakka_base.png', '_sakka_zone.png', '_sakka_iro.json', '_sakka.png', '_sakka_views.png', '_sakka_kansa.json', '_yaki.npz', '_tsujo_kansa.json']
    if step == 'katachi': old += ['_base.png', '_zone.png', '_iro.json', '_poses.png']
    for e in old:
        if os.path.exists(f(e)): os.remove(f(e))

def _tasu(t, f, out):
    """作家性の段階。形は作り直さず、通常版のファイルにも触らない。焼いた陰影（_yaki.npz）に塗り直し、できている GLB の絵だけを入れ替えた物を書く"""
    if not t.alt: sys.exit('t.sakka(...) が 1 つもありません')
    if not os.path.exists(f('_yaki.npz')): sys.exit('先に STEP=tsujo で通常版を仕上げてください（'+f('_yaki.npz')+' がない）')
    import tempfile; y = dict(np.load(f('_yaki.npz')))
    with tempfile.TemporaryDirectory() as d:       # 通常版の部品や色を、合格のあとで書き換えていないか
        _nuri(t, y, os.path.join(d, 'x'), [({}, '')])
        if _sha(os.path.join(d, 'x_base.png')) != str(y['base']): sys.exit('通常版の部品か色が、仕上げたときと違います。STEP=tsujo からやり直してください')
    _nuri(t, y, f(''), [(t.alt, '_sakka')])
    irokae.swap_texture(f('.glb'), open(f('_sakka_tex.png'), 'rb').read(), f('_sakka.glb'))
    import kenri; kenri.stamp(out, t.name, versions=('_sakka',)); print('SAKKA', t.name, '絵だけを足した')

def _finish(t, max_tris, texpath):
    if max_tris < 3000: print('CULL', _cull(t))
    _reduce(t, max_tris)
    sc = bpy.context.scene; objs = [p[0] for p in t.parts]; act = bpy.context.view_layer.objects
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    limb = [k+1 for k, q in enumerate(t.parts) if len(q[0].vertex_groups) == 1 and any(w in q[0].vertex_groups[0].name for w in ('Arm', 'Tail'))]     # 動いて離れる部品
    act.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = t.name; me = o.data
    z = min(v.co.z for v in me.vertices)
    for v in me.vertices: v.co.z -= z                       # 足元を z=0 に
    w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.weight = 100; w.keep_sharp = True; bpy.ops.object.modifier_apply(modifier='w')
    me = o.data; me.uv_layers.new(name='UV')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.uv.smart_project(angle_limit=_rad(60), island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    m = bpy.data.materials.new('b'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear(); me.materials.clear(); me.materials.append(m)
    mo = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); nt.links.new(em.outputs[0], mo.inputs[0])
    img = N.new('ShaderNodeTexImage'); N.active = img; ge = N.new('ShaderNodeNewGeometry'); at = N.new('ShaderNodeAttribute')
    def bake(kind='EMIT', src=None, samples=1):
        i = bpy.data.images.new('x', TEX, TEX, float_buffer=True, is_data=True); img.image = i; sc.cycles.samples = samples
        if src: nt.links.new(src, em.inputs[0])
        bpy.ops.object.bake(type=kind, margin=6, use_clear=True)
        a = np.empty(TEX*TEX*4, np.float32); i.pixels.foreach_get(a); return a.reshape(-1, 4)[:, :3]
    sc.world = bpy.data.worlds.new('w'); ls = sc.world.light_settings; n = 8 if FAST else 48
    at.attribute_name = 'lp'; lp = bake(src=at.outputs['Vector'])
    at.attribute_name = 'pid'; pid = np.rint(bake(src=at.outputs['Fac'])[:, 0]).astype(int)
    if STEP == 'katachi':      # 塗り分けだけを、木目も陰もなしで塗る
        rgb = np.zeros((TEX*TEX, 3))
        for k, q in enumerate(t.parts):
            w = pid == k+1; rgb[w] = np.clip(q[1](lp[w].astype(float)), 0, 1)
        from scipy.ndimage import distance_transform_edt as D
        ix = D((pid == 0).reshape(TEX, TEX), return_distances=False, return_indices=True); return _e(t, o, me, rgb.reshape(TEX, TEX, 3)[ix[0], ix[1]].reshape(-1, 3), texpath)
    edge = bake(src=ge.outputs['Pointiness'])[:, 0]
    vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = vm.inputs[2].default_value = (.5,)*3
    nt.links.new(ge.outputs['Normal'], vm.inputs[0]); top = np.clip((bake(src=vm.outputs[0])*2-1) @ np.array([0,-.5,.87]), 0, 1)
    ls.distance = .35; ao = bake('AO', samples=n)[:, 0]; ls.distance = .05; ac = bake('AO', samples=n)[:, 0]
    if limb:      # 動く部品の影を体に焼くと、上げたときに濃い影が残る。体は動く部品を外して焼き直し、動く部品は影に下限を付ける
        h = o.copy(); h.data = me.copy(); sc.collection.objects.link(h); b = bmesh.new(); b.from_mesh(h.data); L = b.verts.layers.float['pid']
        bmesh.ops.delete(b, geom=[v for v in b.verts if round(v[L]) in limb], context='VERTS'); b.to_mesh(h.data); b.free()
        o.hide_render = True; bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); act.active = h
        ls.distance = .35; a2 = bake('AO', samples=n)[:, 0]; ls.distance = .05; c2 = bake('AO', samples=n)[:, 0]
        bpy.data.objects.remove(h, do_unlink=True); o.hide_render = False; o.select_set(True); act.active = o
        q = np.isin(pid, limb); ao = np.where(q, np.maximum(ao, .6), a2); ac = np.where(q, np.maximum(ac, .75), c2)
    y = dict(lp=lp, pid=pid, edge=edge, top=top, ao=ao, ac=ac); path = texpath[:-8]
    rgb = _nuri(t, y, path, [({}, '')]+([(t.alt, '_sakka')] if t.alt else []))['']
    if STEP == 'tsujo': np.savez_compressed(path+'_yaki.npz', **y, base=_sha(path+'_base.png'))      # 作家性を足す段階で使う
    return _e(t, o, me, rgb, texpath)

def _e(t, o, me, rgb, texpath):
    """できあがりの絵を、材質として付ける"""
    TEX = int(round(len(rgb)**.5))
    im = bpy.data.images.new(t.name+'_tex', TEX, TEX); px = np.ones((TEX*TEX, 4), np.float32); px[:, :3] = rgb; im.pixels.foreach_set(px.ravel())
    im.filepath_raw = texpath; im.file_format = 'PNG'; im.save(); im.pack()
    m2 = bpy.data.materials.new(t.name); m2.use_nodes = True; b = m2.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .62
    ti = m2.node_tree.nodes.new('ShaderNodeTexImage'); ti.image = im; m2.node_tree.links.new(ti.outputs[0], b.inputs['Base Color'])
    me.materials.clear(); me.materials.append(m2)
    for a in ('lp', 'pid'): me.attributes.remove(me.attributes[a])
    return o

BG = (253, 243, 232)
def _render(o, f, arm=None, alt=None):
    """斜め48度・見下ろし8度・平行投影の1枚と、4方向の一覧"""
    from PIL import Image
    sc = bpy.context.scene; tr = list(arm.animation_data.nla_tracks) if arm else []
    def pose(n, a):
        for t in tr: t.mute = t.name != n
        for b in (arm.pose.bones if arm else ()): b.matrix_basis.identity()      # 前の動きの姿勢を残さない
        sc.frame_set(a)
    rest = lambda: pose('stand', 0)             # 標準の立ち姿（動物は首を少しかしげる）
    rest(); P = np.array([v.co for v in o.data.vertices]); lo, hi = P.min(0), P.max(0); c = Vector((lo+hi)/2)
    size = float(max(hi[2]-lo[2], np.hypot(hi[0]-lo[0], hi[1]-lo[1])))*1.28
    bpy.ops.mesh.primitive_plane_add(size=400); g = bpy.context.object; g.is_shadow_catcher = True; sc.render.film_transparent = True
    gm = bpy.data.materials.new('g'); gm.use_nodes = True; b = gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.93,.84,.74,1)
    b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; g.data.materials.append(gm)
    w = sc.world; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (1,.97,.93,1); bg.inputs[1].default_value = .6
    wo = w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], wo.inputs[0])
    cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co; cd.type = 'ORTHO'; cd.ortho_scale = size
    l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 2.; l.data.angle = .5; sc.collection.objects.link(l)
    sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'
    def shot(yaw, res, smp, path, pitch=8):
        a, e = _rad(yaw), _rad(pitch); d = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
        co.location = c+d*10; co.rotation_euler = (-d).to_track_quat('-Z','Y').to_euler()
        l.rotation_euler = Vector((math.sin(a-.75), -math.cos(a-.75), 1.5)).to_track_quat('Z','Y').to_euler()
        sc.cycles.samples = smp; sc.render.resolution_x = sc.render.resolution_y = res; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
        i = Image.open(path).convert('RGBA'); i = Image.alpha_composite(Image.new('RGBA', i.size, BG+(255,)), i).convert('RGB'); i.save(path); return i
    shot(48, 500 if FAST else 900, 12 if FAST else 64, f('.png'))
    sh = Image.new('RGB', (1600, 400), BG)
    for k, y in enumerate((0, 48, 90, 180)): sh.paste(shot(y, 400, 12 if FAST else 24, f('_v.png')), (k*400, 0))
    sh.save(f('_views.png'))
    if tr:                                      # 動きの確認: 上段 基本・お辞儀・手をふる・よろこぶ / 下段 しょんぼり・おどろき・てれ・たのしい
        cd.ortho_scale = size*1.35; sh = Image.new('RGB', (1600, 800), BG)
        for k, (n, a) in enumerate((('stand', 0), ('bow', 32), ('wave', 17), ('joy', 5), ('sorrow', 17), ('surprise', 7), ('shy', 14), ('fun', 16))):
            pose(n, a); sh.paste(shot(48, 400, 12 if FAST else 24, f('_v.png')), (k%4*400, k//4*400))
        rest(); sh.save(f('_poses.png'))
    if alt:                                     # 作家性版: 絵を入れ替えて、同じ向きで描く
        for m in o.data.materials:
            for nd in m.node_tree.nodes:
                if nd.type == 'TEX_IMAGE': nd.image = bpy.data.images.load(alt)
        cd.ortho_scale = size; shot(48, 500 if FAST else 900, 12 if FAST else 64, f('_sakka.png')); sh = Image.new('RGB', (1600, 400), BG)
        for k, y in enumerate((0, 48, 90, 180)): sh.paste(shot(y, 400, 12 if FAST else 24, f('_v.png')), (k*400, 0))
        sh.save(f('_sakka_views.png'))
    os.remove(f('_v.png'))

def _check(o, t, bones=None):
    me = o.data; P = np.array([v.co for v in me.vertices]); d = P.max(0)-P.min(0)
    a = np.zeros(len(me.polygons)); me.polygons.foreach_get('area', a)
    foot = P[P[:, 2] < .012][:, :2]; cx = (P.max(0)+P.min(0))[:2]/2
    ok = {'三角形': len(me.polygons), '幅x奥行x高さ': [round(float(x), 3) for x in d],
          '重心の高さ比': round(float(np.average(np.array([p.center.z for p in me.polygons]), weights=a)/d[2]), 3), '接地面の幅': round(float(np.ptp(foot[:, 0])), 3)}
    w = []
    if not .8 <= max(d) <= 1.6: w.append('いちばん長い辺を 1.0 前後に')
    if abs(cx[0]) > .15 or abs(cx[1]) > .3: w.append('中心が原点からずれている')
    if ok['接地面の幅'] < .12 and bones != 'top': w.append('接地面が狭い(seat を増やすか足を付ける)')
    ok['注意'] = w; return ok
