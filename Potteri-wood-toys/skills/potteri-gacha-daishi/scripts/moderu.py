# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""おもちゃの GLB を、動きの途中の姿で読む（骨の計算）。場面を組んで egaku（描画器）に渡す。numpy と Pillow だけで動く。"""
import io, json, math, os, struct, subprocess, sys, tempfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CT = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float)/12.92, ((np.asarray(c, float)+.055)/1.055)**2.4)
def hexc(s): s = s.lstrip('#'); return np.array([int(s[i:i+2], 16)/255 for i in (0, 2, 4)])
hexl = lambda s: lin(hexc(s))

def rotm(deg, axis):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array(dict(x=[[1, 0, 0], [0, c, -s], [0, s, c]], y=[[c, 0, s], [0, 1, 0], [-s, 0, c]], z=[[c, -s, 0], [s, c, 0], [0, 0, 1]])[axis])
def nrm(a): return a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)

class Mesh:
    """三角形の束。p n: (T,3,3)、uv: (T,3,2)"""
    def __init__(s, p, n, uv=None, mat=None): s.p = np.asarray(p, float); s.n = np.asarray(n, float); s.uv = np.zeros((len(s.p), 3, 2)) if uv is None else np.asarray(uv, float); s.mat = mat
    def move(s, t=(0, 0, 0), yaw=0, pitch=0, roll=0, scale=1):
        R = rotm(yaw, 'y') @ rotm(pitch, 'x') @ rotm(roll, 'z'); k = np.broadcast_to(np.asarray(scale, float), 3)
        return Mesh((s.p*k) @ R.T+np.asarray(t, float), nrm((s.n/k) @ R.T), s.uv, s.mat)

class Glb:
    def __init__(s, path):
        b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20+n]); s.b = b[28+n:]; s.path = path
        i = s.j['images'][0]; v = s.j['bufferViews'][i['bufferView']]; o = v.get('byteOffset', 0); s.tex = Image.open(io.BytesIO(s.b[o:o+v['byteLength']])).convert('RGB')
        s.rough = s.j['materials'][0]['pbrMetallicRoughness'].get('roughnessFactor', .6)
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; c = NC[a['type']]; d = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0)+a.get('byteOffset', 0); st = v.get('byteStride') or c*d.itemsize
        r = np.lib.stride_tricks.as_strided(np.frombuffer(s.b, d, offset=o, count=(st*(a['count']-1)+c*d.itemsize)//d.itemsize), (a['count'], c), (st, d.itemsize)).astype(float)
        return r/{'u1': 255, 'u2': 65535}.get(CT[a['componentType']], 1) if a.get('normalized') else r
    def pose(s, clip='stand', u=0.):
        """動き clip を、長さに対する割合 u（0〜1）で止めた姿の Mesh"""
        T = [[np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float), np.array(n.get('scale', [1, 1, 1]), float)] for n in s.j['nodes']]
        names = [a['name'] for a in s.j['animations']]
        if clip not in names: raise SystemExit(f'{s.path}: 動き {clip} がありません（{" ".join(sorted(names))}）')
        A = s.j['animations'][names.index(clip)]; tm = max(s.j['accessors'][q['input']]['max'][0] for q in A['samplers'])*u
        for c in A['channels']:
            q = A['samplers'][c['sampler']]; t = s.acc(q['input'])[:, 0]; o = s.acc(q['output']); k = int(np.clip(np.searchsorted(t, tm, 'right')-1, 0, len(t)-1)); w = {'translation': 0, 'rotation': 1, 'scale': 2}[c['target']['path']]
            if k == len(t)-1 or q.get('interpolation') == 'STEP': r = o[k]
            else:
                f = np.clip((tm-t[k])/(t[k+1]-t[k]), 0, 1); x, y = o[k], o[k+1]
                if w == 1 and x @ y < 0: y = -y
                r = x*(1-f)+y*f
            T[c['target']['node']][w] = r/np.linalg.norm(r) if w == 1 else r
        G = [None]*len(T); par = {c: i for i, n in enumerate(s.j['nodes']) for c in n.get('children', [])}
        def g(i):
            if G[i] is None:
                t, (x, y, z, w), k = T[i]; M = np.eye(4); M[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])*k; M[:3, 3] = t; G[i] = g(par[i]) @ M if i in par else M
            return G[i]
        sk = s.j['skins'][0]; IB = s.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); J = np.array([g(i) for i in sk['joints']]) @ IB
        pr = s.j['meshes'][0]['primitives'][0]; a = pr['attributes']; P, N, UV = s.acc(a['POSITION']), s.acc(a['NORMAL']), s.acc(a['TEXCOORD_0']); W = s.acc(a['WEIGHTS_0']); K = s.acc(a['JOINTS_0']).astype(int); F = s.acc(pr['indices']).astype(int).reshape(-1, 3)
        M = np.einsum('vk,vkij->vij', W, J[K]); p = np.einsum('vij,vj->vi', M[:, :3, :3], P)+M[:, :3, 3]; n = nrm(np.einsum('vij,vj->vi', np.linalg.inv(M[:, :3, :3]).transpose(0, 2, 1), N))
        return Mesh(p[F], n[F], UV[F], dict(tex=s.tex, rough=s.rough, spec=.04))

def namerakani(tex, k=3):
    """大写し用。絵を k 倍にし、塗り分けのぎざぎざを取る（木目の細かい濃淡は残す）"""
    from PIL import ImageFilter
    big = tex.resize((tex.width*k, tex.height*k), Image.BICUBIC); a = np.asarray(big, 'f4'); m = big
    for r in (7, 9, 9): m = m.filter(ImageFilter.MedianFilter(r))
    m = np.asarray(m, 'f4'); d = a-m; w = np.clip(1.6-np.abs(d).max(-1, keepdims=True)/9, 0, 1); return Image.fromarray(np.clip(m+d*w, 0, 255).astype('u1'))
def marumeru(m, k=3, al=.55):
    """輪郭の角を取る（Phong tessellation）。角を立てた所（同じ点に違う向きの面がある所）は動かさない"""
    key = np.round(m.p.reshape(-1, 3), 5); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); n = m.n.reshape(-1, 3); c = inv.max()+1
    s = np.zeros((c, 3)); np.add.at(s, inv, n); cnt = np.bincount(inv, minlength=c)[:, None]; soft = (np.linalg.norm(s/cnt, axis=1) > .995)[inv].reshape(-1, 3)
    B = []; g = lambda i, j: (1-(i+j)/k, i/k, j/k)
    for i in range(k):
        for j in range(k-i):
            B.append((g(i, j), g(i+1, j), g(i, j+1)))
            if i+j < k-1: B.append((g(i+1, j), g(i+1, j+1), g(i, j+1)))
    B = np.array(B); f = lambda a: np.einsum('sck,tkd->tscd', B, a)
    p, nn, uv = f(m.p), f(m.n), f(m.uv); q = np.zeros_like(p)
    for c in range(3):
        d = ((p-m.p[:, None, None, c])*m.n[:, None, None, c]).sum(-1, keepdims=True); pi = p-d*m.n[:, None, None, c]*soft[:, None, None, c, None]; q += pi*B[None, :, :, c, None]
    p = p*(1-al)+q*al
    return Mesh(p.reshape(-1, 3, 3), nrm(nn).reshape(-1, 3, 3), uv.reshape(-1, 3, 2), m.mat)

# ---- 小道具の形 ----
def grid(P, uvs=(1, 1), close=False, mat=None):
    """(A,B,3) の点の網から。向きは網から計算"""
    P = np.asarray(P, float); du = np.roll(P, -1, 1)-np.roll(P, 1, 1) if close else np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); z = np.linalg.norm(N, axis=-1) < 1e-10
    if z.any():
        for a in np.unique(np.where(z)[0]): N[a] = N[min(a+1, len(P)-1)] if a == 0 else N[a-1]; N[a] = N[a].mean(0)
    N = nrm(N); A, B = P.shape[:2]; r = []; b2 = B if close else B-1
    i, j = np.meshgrid(np.arange(A-1), np.arange(b2), indexing='ij'); i, j = i.ravel(), j.ravel(); j2 = (j+1) % B
    ix = [(i, j), (i, j2), (i+1, j2), (i+1, j)]; uv = [(j/b2*uvs[0], i/(A-1)*uvs[1]), ((j+1)/b2*uvs[0], i/(A-1)*uvs[1]), ((j+1)/b2*uvs[0], (i+1)/(A-1)*uvs[1]), (j/b2*uvs[0], (i+1)/(A-1)*uvs[1])]
    for t in ((0, 1, 2), (0, 2, 3)): r.append((np.stack([P[ix[k]] for k in t], 1), np.stack([N[ix[k]] for k in t], 1), np.stack([np.stack(uv[k], -1) for k in t], 1)))
    m = Mesh(*(np.concatenate([q[k] for q in r]) for k in range(3)), mat); g = np.cross(m.p[:, 1]-m.p[:, 0], m.p[:, 2]-m.p[:, 0]); return Mesh(m.p[np.linalg.norm(g, axis=1) > 1e-12], m.n[np.linalg.norm(g, axis=1) > 1e-12], m.uv[np.linalg.norm(g, axis=1) > 1e-12], mat)
def rokuro(prof, seg=48, mat=None, uvs=(1, 1)):
    """ろくろ形。prof = [(半径, 高さ)…] 下から上へ"""
    pr = np.array(prof, float); a = np.linspace(0, 2*np.pi, seg, endpoint=False); P = np.stack([pr[:, None, 0]*np.cos(a), np.repeat(pr[:, 1:2], seg, 1), -pr[:, None, 0]*np.sin(a)], -1); return grid(P, uvs, True, mat)
def maru_hako(w, h, d, r=.05, k=4, mat=None, uvs=1.):
    """角の丸い箱。底が y=0"""
    out = []; r = min(r, w/2, h/2, d/2)
    for ax in range(3):
        for sg in (1, -1):
            o = [(1, 2), (2, 0), (0, 1)][ax]; sz = [w, h, d]
            def line(L): e = np.linspace(0, 1, k+1); c = L/2-r; return np.concatenate([-c-r*np.cos(e*np.pi/4)[::1]*0-r*np.tan((1-e)*np.pi/4), [0], c+r*np.tan(e*np.pi/4)])
            a, b = line(sz[o[0]]), line(sz[o[1]]); U, V = np.meshgrid(a, b); Q = np.zeros(U.shape+(3,)); Q[..., o[0]] = U*1; Q[..., o[1]] = V*1; Q[..., ax] = sg*sz[ax]/2
            core = np.array(sz)/2-r; c = np.clip(Q, -core, core); n = nrm(Q-c); P = c+n*r; P[..., 1] += h/2; m = grid(P if sg > 0 else P[:, ::-1], mat=mat)
            q = m.p.copy(); q[..., 1] -= h/2; m.n = nrm(q-np.clip(q, -core, core)); m.uv = np.stack([m.p[..., o[0]]*uvs, m.p[..., o[1]]*uvs], -1); out.append(m)
    return awase(out, mat)
def awase(ms, mat=None): return Mesh(np.concatenate([m.p for m in ms]), np.concatenate([m.n for m in ms]), np.concatenate([m.uv for m in ms]), mat or ms[0].mat)
def tama(r=1., mat=None, seg=32, dekobo=0., seed=0, sc=(1, 1, 1)):
    """球。dekobo で岩や茂みになる"""
    t = np.linspace(0, np.pi, seg//2+1); a = np.linspace(0, 2*np.pi, seg, endpoint=False); D = np.stack([np.sin(t)[:, None]*np.cos(a), np.repeat(-np.cos(t)[:, None], seg, 1), -np.sin(t)[:, None]*np.sin(a)], -1)
    g = np.random.default_rng(seed); q = 1.
    if dekobo:
        q = 1+sum(dekobo/f*np.sin((D @ nrm(g.normal(size=3)))*f*2.6+g.uniform(0, 6)) for f in (1, 1.5, 2.2, 3.1))
        q = np.asarray(q)[..., None]
    return grid(D*q*r*np.array(sc), (1, 1), True, mat)

# ---- 場面 ----
class Bamen:
    def __init__(s): s.ms = []; s.suns = []; s.lamps = []; s.env = [hexl('ffffff')*.8, hexl('ffffff')*.6, hexl('d8c8b8')*.3]
    def add(s, m, obj=0): s.ms.append((m, obj)); return s
    def sun(s, d, col, pw, ang=8): s.suns.append((*d, *(hexl(col)*pw), math.radians(ang)))
    def lamp(s, p, col, pw, r=.1): s.lamps.append((*p, *(hexl(col)*pw), r))
    def draw(s, W, H, cam, spp=96, th=0, exe=None):
        """cam = dict(pos, look, fov 縦の度, fstop 絞りの半径, focus, shift)。戻り: 色(線形・乗算済み), 透明度, 影, 体の番号"""
        mats, tex, tid = [], [], {}; V = []; MI = []; seen = {}
        for m, o in s.ms:
            k = id(m.mat)
            if k not in seen:
                q = m.mat; t = -1
                if q.get('tex') is not None:
                    z = id(q['tex'])
                    if z not in tid: tid[z] = len(tex); a = np.asarray(q['tex'], np.float32)/255; tex.append(lin(a).astype('f4'))
                    t = tid[z]
                seen[k] = len(mats); mats.append(struct.pack('<8f2i', *(hexl(q.get('col', 'ffffff'))*q.get('mul', 1)), q.get('rough', .6), *(hexl(q['emi'])*q.get('pw', 1) if 'emi' in q else (0, 0, 0)), q.get('spec', .04), t, q.get('flag', 0)))
            V.append(np.concatenate([m.p.reshape(-1, 9), m.n.reshape(-1, 9), m.uv.reshape(-1, 6)], 1).astype('f4')); MI.append(np.tile(np.array([[seen[k], o]], 'i4'), (len(m.p), 1)))
        V = np.concatenate(V); MI = np.concatenate(MI); look = np.array(cam['look'], float); pos = np.array(cam['pos'], float)
        with tempfile.TemporaryDirectory() as td:
            with open(td+'/s', 'wb') as f:
                f.write(struct.pack('<9i', len(V), len(mats), len(tex), len(s.suns), len(s.lamps), W, H, spp, th)); f.write(struct.pack('<14f', *pos, *look, 0, 1, 0, math.radians(cam.get('fov', 20)), cam.get('fstop', 0), cam.get('focus', np.linalg.norm(look-pos)), *cam.get('shift', (0, 0)))); f.write(np.array(s.env, 'f4').tobytes())
                f.write(V.tobytes()); f.write(MI.tobytes()); f.write(b''.join(mats))
                for t in tex: f.write(struct.pack('<2i', t.shape[1], t.shape[0])); f.write(t.tobytes())
                for q in s.suns: f.write(struct.pack('<7f', *q))
                for q in s.lamps: f.write(struct.pack('<7f', *q))
            subprocess.run([exe or egaku(), td+'/s', td+'/o'], check=True); a = np.fromfile(td+'/o', 'f4').reshape(H, W, 6)
        return a[..., :3], np.clip(a[..., 3], 0, 1), np.clip(a[..., 4], 0, 1), a[..., 5].astype(int)
def egaku():
    """描画器を（なければ）その場でコンパイルする"""
    src = HERE+'/egaku.c'; exe = os.path.join(os.environ.get('GACHA_TMP', tempfile.gettempdir()), 'egaku-gacha')
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src): t = f'{exe}.{os.getpid()}'; subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-fopenmp', src, '-o', t, '-lm'], check=True, stderr=subprocess.DEVNULL); os.replace(t, exe)      # 同時に動いても壊れないよう、できてから名前を替える
    return exe
def shago(rgb, a, ev=1., sat=1.1):
    """線形の色 → 画面の色。明るい所だけなだらかに抑える"""
    x = rgb/np.maximum(a, 1e-4)[..., None]*ev; g = x @ [.2126, .7152, .0722]; x = np.maximum(g[..., None]+(x-g[..., None])*sat, 0); k = .72; x = np.where(x > k, k+(1-k)*(1-np.exp(-(x-k)/(1-k))), x)
    return np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-9), 1/2.4)-.055).clip(0, 1)
def utsusu(p, cam, W, H):
    """場所 (N,3) → 画素"""
    o = np.array(cam['pos'], float); f = nrm(np.array(cam['look'], float)-o); r = nrm(np.cross(f, [0, 1, 0])); u = np.cross(r, f); d = np.asarray(p, float)-o; z = d @ f; h = math.tan(math.radians(cam.get('fov', 20))/2); sx, sy = cam.get('shift', (0, 0))
    return np.stack([((d @ r)/z/(h*W/H)-sx+1)/2*W, (1-((d @ u)/z/h-sy))/2*H], -1)
def toy(repo, cat, i, clip='stand', u=0., yaw=0, marumi=3):
    m = Glb(f'{repo}/Potteri-wood-toys/toys/{cat}/{i}/{i}_sakka.glb').pose(clip, u); m = marumeru(m, marumi) if marumi > 1 else m; return m.move(yaw=yaw)
def ita(P): return Image.fromarray((np.clip(P, 0, 1)*255+.5).astype('u1'))
