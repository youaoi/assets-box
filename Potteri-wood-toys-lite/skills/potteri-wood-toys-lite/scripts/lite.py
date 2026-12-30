# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""Potteri-wood-toys-lite: 骨なし・1メッシュ・小さい絵1枚の、軽い木のおもちゃを作る共通部。
座標: 正面 -Y / 右 +X / 上 +Z / 足元 z=0（GLB では +Z が正面、+Y が上）。
木目、陰影の式、塗りの分け方は Potteri-wood-toys の scripts/ をそのまま使い、形・UV・書き出しだけを軽い作りにする。
 - 角は1段の面取り。頂点の向きは広い面にそろえ、少ない三角形で角を丸く見せる
 - UV は面ごとの板に分けて詰める。左右で同じ部品は同じ場所を使う（add の share）
 - 絵は SS 倍で焼いてから縮め、塗りの境目をなめらかにする"""
import json, math, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'Potteri-wood-toys', 'skills', 'potteri-wood-toys', 'scripts'))
import bpy
import numpy as np
import irokae, kenri
from potteri import wood, noise, color
TEX, SS, PAD = 256, 4, 2

class Mesh:
    """v: 仮の形（塗りの座標）、w: できあがりの形、n: 頂点の向き、f: 三角形、c: 三角形ごとの板の名前"""
    def __init__(s): s.v, s.w, s.n, s.f, s.c, s.ax = [], [], [], [], [], {}

def box(sx, sy, sz, b, warp=lambda p: p, drop=(), cut=()):
    """1段面取りの箱（44三角形）。drop: 平らな面だけ省く、cut: 面取りごと省く。面の名前は x- x+ y- y+ z- z+"""
    m = Mesh(); h = np.array((sx, sy, sz))/2; b = np.broadcast_to(b, 3); ix = {}
    for a in range(3):
        for s in (-1, 1):
            for t in (-1, 1):
                for u in (-1, 1):
                    q = [0]*3; o = [k for k in range(3) if k != a]; q[a], q[o[0]], q[o[1]] = s, t, u
                    ix[a, tuple(q)] = len(m.v); m.v.append([q[k]*(h[k] if k == a else h[k]-b[k]) for k in range(3)])
    m.v = np.array(m.v); m.w = np.array([warp(p.copy()) for p in m.v]); m.n = np.zeros_like(m.v)
    nm = lambda a, s: 'xyz'[a]+('+' if s > 0 else '-'); rank = {'y-': 0, 'y+': 1, 'z+': 2, 'z-': 3, 'x-': 4, 'x+': 4}
    def tri(idx, chart, out):
        for k in range(1, len(idx)-1):
            t = [idx[0], idx[k], idx[k+1]]; A, B, C = m.w[t]
            if np.cross(B-A, C-A) @ out < 0: t = [t[0], t[2], t[1]]
            m.f.append(t); m.c.append(chart)
    for a in range(3):
        o = [k for k in range(3) if k != a]
        for s in (-1, 1):
            q = []
            for t, u in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                e = [0]*3; e[a], e[o[0]], e[o[1]] = s, t, u; q.append(ix[a, tuple(e)])
            out = np.zeros(3); out[a] = s; P = m.w[q]; nn = np.cross(P[2]-P[0], P[3]-P[1]); nn /= np.linalg.norm(nn); m.n[q] = nn*np.sign(nn @ out)
            if nm(a, s) not in drop+cut: tri(q, nm(a, s), out)
    pick = lambda *fs: min(fs, key=lambda n: rank[n])
    for a in range(3):                       # 辺の面取り
        p, q = [k for k in range(3) if k != a]
        for s in (-1, 1):
            for t in (-1, 1):
                F = nm(p, s), nm(q, t)
                if set(F) & set(cut): continue
                e = lambda k, r: ix[k, tuple(r if i == a else s if i == p else t for i in range(3))]; out = np.zeros(3); out[p], out[q] = s, t
                tri([e(p, -1), e(p, 1), e(q, 1), e(q, -1)], pick(*F), out)
    for s in (-1, 1):                        # 角
        for t in (-1, 1):
            for u in (-1, 1):
                F = nm(0, s), nm(1, t), nm(2, u)
                if not set(F) & set(cut): tri([ix[k, (s, t, u)] for k in range(3)], pick(*F), np.array((s, t, u), float))
    P = np.array((1, 0, 0)), np.array((0, 1, 0)), np.array((0, 0, 1))
    m.ax = {'y-': (P[0], P[2]), 'y+': (-P[0], P[2]), 'z+': (P[0], P[1]), 'z-': (P[0], -P[1]), 'x+': (P[1], P[2]), 'x-': (-P[1], P[2])}
    return m

def turn(prof, seg, cap=True):
    """ろくろ挽き。prof: [(半径,高さ)] を下から上へ。板は側面（開いた帯）と上のふた。半径 0 の端は1点に閉じる"""
    m = Mesh(); R = []; A = np.linspace(0, 2*math.pi, seg+1); d = np.diff(np.array(prof, float), axis=0); en = np.stack([d[:, 1], -d[:, 0]], 1); en /= np.linalg.norm(en, axis=1)[:, None]
    V, N, U = [], [], []; L = np.append(0, np.cumsum(np.linalg.norm(d, axis=1)))
    for i, (r, z) in enumerate(prof):
        n = en[max(i-1, 0)]+en[min(i, len(en)-1)]; n = n/np.linalg.norm(n); R.append(len(V)); rm = max(q for q, _ in prof)
        for k, a in enumerate(A):
            V.append((r*math.cos(a), r*math.sin(a), z)); N.append((n[0]*math.cos(a), n[0]*math.sin(a), n[1])); U.append((a*rm, L[i]))
    for i in range(len(prof)-1):
        for k in range(seg):
            a, b, c, e = R[i]+k, R[i]+k+1, R[i+1]+k+1, R[i+1]+k
            if prof[i][0] > 0: m.f.append([a, b, c if prof[i+1][0] > 0 else e]); m.c.append('side')
            if prof[i+1][0] > 0: m.f.append([a, c, e]); m.c.append('side')
    if cap:
        o = len(V); r, z = prof[-1]; n = en[-1]+(0, 1); n /= np.linalg.norm(n); N[R[-1]:] = [(n[0]*math.cos(a), n[0]*math.sin(a), n[1]) for a in A]      # ふたと側面の向きをそろえ、縁取りの線に切れ目を作らない
        for a in A[:-1]: V.append((r*math.cos(a), r*math.sin(a), z)); N.append((n[0]*math.cos(a), n[0]*math.sin(a), n[1])); U.append((r*math.cos(a), r*math.sin(a)))
        for k in range(1, seg-1): m.f.append([o, o+k, o+k+1]); m.c.append('cap')
    m.v = np.array(V); m.w = m.v.copy(); m.n = np.array(N); m.uv = np.array(U); return m

def rot(rx=0, ry=0, rz=0):
    a, b, c = map(math.radians, (rx, ry, rz)); X = np.array(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a))))
    Y = np.array(((math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b)))); Z = np.array(((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1)))
    return Z @ Y @ X

class Lite:
    def __init__(s, name): s.name = name; s.parts = []; s.charts = {}
    def add(s, m, col, at=(0, 0, 0), r=(0, 0, 0), grain='z', dens=1., share=False, sakka=None, bevel=None):
        """部品を足す。col(p)->色 (N,3)、sakka: 作家性版の (色, 明るさの倍率)。dens: 絵の細かさ（数か {板: 数}）。
        share=True: 左右対称にもう1つ置き、絵は同じ場所を使う。bevel: 角の擦れを付ける箱の (大きさ, 面取り)"""
        k = len(s.parts); M = rot(*r); at = np.array(at, float); W = m.w @ M.T+at; N = m.n @ M.T; F = np.array(m.f); C = np.array(m.c)
        for c in dict.fromkeys(m.c):
            i = np.unique(F[C == c]); uv = m.uv if hasattr(m, 'uv') else np.stack([m.w @ m.ax[c][0], m.w @ m.ax[c][1]], 1)
            d = dens.get(c, 1.) if isinstance(dens, dict) else dens; lo = uv[i].min(0); s.charts[k, c] = [(uv-lo)*d, (uv[i].max(0)-lo)*d]
        s.parts.append(dict(v=m.v, W=W, N=N, F=F, C=C, col=col if callable(col) else lambda p, q=color(col): np.broadcast_to(q, p.shape).copy(), grain='xyz'.index(grain), share=share, sakka=sakka, bevel=bevel))
        return k
    def pack(s):
        """板を高い順に棚へ詰める。入る最大の倍率を探す"""
        ks = sorted(s.charts, key=lambda k: -s.charts[k][1][1])
        def tryit(q):
            x = y = PAD; h = 0; pos = {}
            for k in ks:
                w, t = s.charts[k][1]*q
                if x+w+PAD > TEX: x = PAD; y += h+2*PAD; h = 0
                if x+w+PAD > TEX or y+t+PAD > TEX: return None
                pos[k] = np.array((x, y)); x += w+2*PAD; h = max(h, t)
            return pos
        a, b = 10., 2000.
        for _ in range(40): c = (a+b)/2; a, b = (c, b) if tryit(c) else (a, c)
        s.q = a; s.pos = tryit(a); return a
    def mesh(s):
        """頂点をまとめる。(位置, 向き, uv, 塗りの座標, 部品番号, 三角形, 対の片割れか)"""
        s.pack(); out = [[] for _ in range(6)]; tri = []; n = 0
        for k, p in enumerate(s.parts):
            for sg in ((1, -1) if p['share'] else (1,)):
                for c in dict.fromkeys(p['C']):
                    f = p['F'][p['C'] == c]; i, j = np.unique(f, return_inverse=True); j = j.reshape(f.shape)+n; S = np.array((sg, 1, 1)); n += len(i)
                    for o, x in zip(out, (p['W'][i]*S, p['N'][i]*S, (s.charts[k, c][0][i]*s.q+s.pos[k, c])/TEX, p['v'][i], np.full(len(i), k), np.full(len(i), sg < 0))): o.append(x)
                    tri.append(j if sg > 0 else j[:, ::-1])
        return [np.concatenate(o) for o in out]+[np.concatenate(tri)]
    def build(s, out, zones, fixed='ink'):
        os.makedirs(out, exist_ok=True); P, N, UV, LP, ID, MR, T = s.mesh(); P[:, 2] -= P[:, 2].min(); f = lambda e: os.path.join(out, s.name+e)
        lp, pid, nz, ao, ac = _bake(P, N, UV, LP, ID, MR, T); R = TEX*SS
        known = pid > 0
        from scipy.ndimage import distance_transform_edt as D
        ix = D(~known.reshape(R, R), return_distances=False, return_indices=True); img = lambda a: a.reshape(R, R, 3)[ix[0], ix[1]][::-1].reshape(TEX, SS, TEX, SS, 3).mean((1, 3))
        z = {k: [color(c) for c in (v if isinstance(v, (list, tuple)) else [v])] for k, v in zones.items()}
        for tag in ('', '_sakka'):
            c0 = np.zeros((R*R, 3)); sh = c0.copy()
            for k, p in enumerate(s.parts):
                q = pid == k+1; x = lp[q].astype(float); col, mk = p['col'], None
                if tag and p['sakka']: col, mk = p['sakka'][0] or col, p['sakka'][1]
                c0[q] = np.clip(col(x), 0, 1); g = wood(x, p['grain'], k*7.31)*(mk(x) if mk else 1); e = np.zeros(len(x))
                if p['bevel']:
                    h, b = np.array(p['bevel'][0])/2, p['bevel'][1]; e = np.clip((np.sort((np.abs(x)-(h-b))/b, 1)[:, 1]-.12)/.25, 0, 1)*(.35+.65*noise(x*22, 9))*.75
                ink = np.abs(c0[q]-color(fixed)).max(1) < .005; g = np.where(ink, 1, g); e = np.where(ink, 0, e); li = np.where(ink, 1, .95+.09*nz[q])
                sh[q] = irokae.shade(g, e, li, ao[q], ac[q])
            bs, zn, cl = irokae.split(c0, sh, known, z); cl['fixed'] = color(fixed); bs, zn = img(bs), img(zn); irokae.save(f(tag), bs, zn, cl)
            from PIL import Image
            rd = lambda e: np.asarray(Image.open(f(tag+e)).convert('RGB'))/255
            Image.fromarray(np.round(irokae.compose(rd('_base.png'), rd('_zone.png'), cl)*255).astype(np.uint8)).save(f(tag+'_tex.png'), optimize=True)
        J = json.load(open(os.path.join(HERE, '..', 'license.json'), encoding='utf-8'))
        for tag in ('', '_sakka'):
            i = f(tag+'_iro.json'); d = json.load(open(i)); d['license'] = {k: J[k] for k in ('spdx', 'url', 'author')}; json.dump(d, open(i, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
            if not tag: _glb(f('.glb'), s.name, P, N, UV, T, open(f('_tex.png'), 'rb').read()); kenri.stamp_glb(f('.glb'), J)      # GLB は1つ。作家性版は絵だけ
            os.remove(f(tag+'_tex.png'))
        open(f('_CREDITS.txt'), 'w', encoding='utf-8').write(kenri.line(J)+'\n'+J['source']+'\n')
        d = np.ptp(P, axis=0); print('CHECK 三角形', len(T), '頂点', len(P), '幅x奥行x高さ', d.round(3), '絵の細かさ px/単位', round(s.q), '体積の向き', 'OK' if (P[T[:, 0]]*np.cross(P[T[:, 1]], P[T[:, 2]])).sum() > 0 else 'NG')

def _bake(P, N, UV, LP, ID, MR, T):
    """塗りの座標・部品番号・上向き・陰を焼く。対の片割れは影だけを落とす"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; objs = []
    for part in (False, True):
        t = T[MR[T[:, 0]] == part]
        if not len(t): continue
        me = bpy.data.meshes.new('m'); me.from_pydata(P.tolist(), [], t.tolist()); uv = me.uv_layers.new(name='UV'); uv.data.foreach_set('uv', UV[t.ravel()].ravel())
        me.attributes.new('lp', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', LP.ravel()); me.attributes.new('pid', 'FLOAT', 'POINT').data.foreach_set('value', ID+1.)
        me.polygons.foreach_set('use_smooth', [True]*len(t)); me.normals_split_custom_set(N[t.ravel()].tolist())
        o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); objs.append(o)
    o = objs[0]; o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    m = bpy.data.materials.new('b'); m.use_nodes = True; nt = m.node_tree; X = nt.nodes; X.clear(); o.data.materials.append(m)
    mo, em, im, at, ge = (X.new('ShaderNode'+k) for k in ('OutputMaterial', 'Emission', 'TexImage', 'Attribute', 'NewGeometry')); nt.links.new(em.outputs[0], mo.inputs[0]); X.active = im; R = TEX*SS
    def bake(kind='EMIT', src=None, n=1, margin=0):
        i = bpy.data.images.new('x', R, R, float_buffer=True, is_data=True); im.image = i; sc.cycles.samples = n
        if src: nt.links.new(src, em.inputs[0])
        bpy.ops.object.bake(type=kind, margin=margin, use_clear=True); a = np.empty(R*R*4, np.float32); i.pixels.foreach_get(a); return a.reshape(-1, 4)[:, :3]
    sc.world = bpy.data.worlds.new('w'); ls = sc.world.light_settings
    at.attribute_name = 'lp'; lp = bake(src=at.outputs['Vector']); at.attribute_name = 'pid'; pid = np.rint(bake(src=at.outputs['Fac'])[:, 0]).astype(int)
    vm = X.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = vm.inputs[2].default_value = (.5,)*3; nt.links.new(ge.outputs['Normal'], vm.inputs[0])
    nz = np.clip((bake(src=vm.outputs[0])*2-1) @ np.array([0, -.5, .87]), 0, 1); from scipy.ndimage import gaussian_filter as G
    A = []
    for d in (.35, .05):
        ls.distance = d; a = bake('AO', n=48)[:, 0].reshape(R, R); w = (pid > 0).reshape(R, R)*1.; A.append(np.where(w > 0, G(a*w, 2)/np.maximum(G(w, 2), 1e-6), 1).ravel())      # 粒を消す。板の外は混ぜない
    return lp, pid, nz, *A

def _glb(path, name, P, N, UV, T, png):
    """1ノード・1メッシュ・1材質・絵1枚の GLB。絵の名前は baseColor。正面 -Y → +Z、上 +Z → +Y"""
    g = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype('<f4'); N = N/np.linalg.norm(N, axis=1)[:, None]
    D = [g(P), g(N), np.stack([UV[:, 0], 1-UV[:, 1]], 1).astype('<f4'), T.astype('<u2').ravel()]; b = b''; bv = []
    for k, x in enumerate([d.tobytes() for d in D]+[png]):
        b += b'\0'*(-len(b) % 4); v = dict(buffer=0, byteOffset=len(b), byteLength=len(x)); b += x
        if k < 4: v['target'] = 34963 if k == 3 else 34962
        bv.append(v)
    b += b'\0'*(-len(b) % 4); n = len(P)
    ac = [dict(bufferView=0, componentType=5126, count=n, type='VEC3', min=D[0].min(0).tolist(), max=D[0].max(0).tolist()), dict(bufferView=1, componentType=5126, count=n, type='VEC3'),
          dict(bufferView=2, componentType=5126, count=n, type='VEC2'), dict(bufferView=3, componentType=5123, count=len(D[3]), type='SCALAR')]
    j = dict(asset=dict(version='2.0', generator='Potteri-wood-toys-lite'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=name, mesh=0)],
             meshes=[dict(name=name, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2), indices=3, material=0)])],
             materials=[dict(name=name, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.62))], textures=[dict(source=0, sampler=0)],
             samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], images=[dict(name=name+'_tex', mimeType='image/png', bufferView=4)], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(b))])
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(t)+len(b))+struct.pack('<I4s', len(t), b'JSON')+t+struct.pack('<I4s', len(b), b'BIN\0')+b)
