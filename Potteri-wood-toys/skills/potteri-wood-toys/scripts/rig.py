# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""おもちゃに人間と同じリグ（Godot の SkeletonProfileHumanoid と同じ骨の名前・親子・軸）を付ける。
potteri の t.build(out, bones=骨タイプ, joints=…, bind=…) から呼ばれる。
骨の座標はおもちゃと同じ（正面 -Y・右の手＝画面の左 -X・上 +Z）。左手側（+X）だけ書けば右は自動で対称になる。
手足のない物は、腕と足の骨を書かなければよい。"""
import bpy, bmesh, math, os, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion
import motions

# 名前: (親, 全体の軸 x,y,z を並べた 9 数。Godot の座標: 正面 +Z・上 +Y)。Godot 4.7 から書き出した値
PROFILE = {
 "Root": ("", [1, 0, 0, 0, 1, 0, 0, 0, 1]),
 "Hips": ("Root", [1, 0, 0, 0, 1, 0, 0, 0, 1]),
 "Spine": ("Hips", [1, 0, 0, 0, 1, 0, 0, 0, 1]),
 "Chest": ("Spine", [1, 0, 0, 0, 1, 0, 0, 0, 1]),
 "UpperChest": ("Chest", [1, 0, 0, 0, 1, 0, 0, 0, 1]),
 "Neck": ("UpperChest", [1, 0, 0, 0, 1, 0, 0, 0, 1]),
 "Head": ("Neck", [1, 0, 0, 0, 1, 0, 0, 0, 1]),
 "LeftShoulder": ("UpperChest", [0, 0, 1, 1, 0, 0, 0, 1, 0]),
 "LeftUpperArm": ("LeftShoulder", [0, 0, -1, 1, 0, 0, 0, -1, 0]),
 "LeftLowerArm": ("LeftUpperArm", [0, -1, 0, 1, 0, 0, 0, 0, 1]),
 "LeftHand": ("LeftLowerArm", [0, 0, -1, 1, 0, 0, 0, -1, 0]),
 "LeftUpperLeg": ("Hips", [-1, 0, 0, 0, -1, 0, 0, 0, 1]),
 "LeftLowerLeg": ("LeftUpperLeg", [1, 0, 0, 0, -1, 0, 0, 0, -1]),
 "LeftFoot": ("LeftLowerLeg", [-1, 0, 0, 0, 0, 1, 0, 1, 0]),
 "RightShoulder": ("UpperChest", [0, 0, -1, -1, 0, 0, 0, 1, 0]),
 "RightUpperArm": ("RightShoulder", [0, 0, 1, -1, 0, 0, 0, -1, 0]),
 "RightLowerArm": ("RightUpperArm", [0, 1, 0, -1, 0, 0, 0, 0, 1]),
 "RightHand": ("RightLowerArm", [0, 0, 1, -1, 0, 0, 0, -1, 0]),
 "RightUpperLeg": ("Hips", [-1, 0, 0, 0, -1, 0, 0, 0, 1]),
 "RightLowerLeg": ("RightUpperLeg", [1, 0, 0, 0, -1, 0, 0, 0, -1]),
 "RightFoot": ("RightLowerLeg", [-1, 0, 0, 0, 0, 1, 0, 1, 0])}
PROFILE["Tail"] = ("Hips", PROFILE["Hips"][1])           # 人間にない骨はこれだけ（しっぽ・尾びれ・尾羽）
SPINE = ['Hips', 'Spine', 'Chest', 'UpperChest', 'Neck', 'Head']
G2B = Matrix(((1,0,0),(0,0,-1),(0,1,0)))                # Godot → Blender の向き
FPS = 30

def _basis(name, d):
    """骨の軸。腕と足は、基準（腕を横に伸ばした形）から、実際の部品の向き d へ最短で回す"""
    b = PROFILE[name][1]; M = G2B @ Matrix((b[0:3], b[3:6], b[6:9])).transposed()
    return M if d is None else (M.col[1].rotation_difference(d).to_matrix() @ M)

def skeleton(joints, kind='stand'):
    """joints: {骨: (x,y,z)}。戻り値 {骨: 4x4 行列}。省いた胴の骨は間を補う"""
    J = {k: Vector(v) for k, v in joints.items()}; J.setdefault('Root', Vector((0,0,0)))
    known = [(i, J[n]) for i, n in enumerate(SPINE) if n in J]
    for i, n in enumerate(SPINE):
        if n not in J:
            a = [k for k in known if k[0] < i][-1]; b = [k for k in known if k[0] > i][0]
            J[n] = a[1].lerp(b[1], (i-a[0])/(b[0]-a[0]))
    for n in [k for k in J if k.startswith('Left')]: v = J[n]; J['Right'+n[4:]] = Vector((-v.x, v.y, v.z))
    out = {}
    for n in PROFILE:
        if n not in J: continue
        d = None; s = 'Left' if n.startswith('Left') else 'Right'; q = n[len(s):]
        nxt = {'UpperArm': 'LowerArm', 'LowerArm': 'Hand', 'UpperLeg': 'LowerLeg', 'LowerLeg': 'Foot'}.get(q) if n.startswith(s) else None
        if nxt and s+nxt in J: d = (J[s+nxt]-J[n]).normalized()
        elif kind not in ('stand', 'round') and n in SPINE[1:-1]: d = (J[SPINE[SPINE.index(n)+1]]-J[n]).normalized()      # 横に寝た背骨
        elif n == 'Tail': d = (J[n]-J['Hips']).normalized()
        elif n.startswith(s) and q == 'Hand': d = (J[n]-J[s+'LowerArm']).normalized()
        out[n] = Matrix.Translation(J[n]) @ _basis(n, d).to_4x4()
    return out

def _smooth(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def spine_weights(z, zs, names):
    """高さで隣り合う骨をなめらかに混ぜる。zs は各骨の付け根の高さ"""
    w = dict.fromkeys(names, 0.); w[names[0]] = 1.
    for i in range(1, len(names)):
        h = (zs[i]-zs[i-1])*.9; t = _smooth((z-(zs[i]-h/2))/h) if h > 1e-6 else float(z > zs[i])
        for k in names[:i]: w[k] *= 1-t
        w[names[i]] = t
    return w

# ---------------------------------------------------------------- 動き
# {骨: [(秒, 前へ, 左右へひねる, 横へ倒す)…]} 度。前へ＋＝お辞儀の向き、ひねり＋＝本人の左を向く、横＋＝本人の左へ倒す
# 'hop': [(秒, 高さ, 縦の拡縮)…]。高さは全高 1 に対する割合
def _k(ts, vs): return [(t, *(v if isinstance(v, tuple) else (v, 0, 0))) for t, v in zip(ts, vs)]
def _bow():
    T = [0, .25, .75, 1.35, 1.95, 2.2]; f = lambda a: _k(T, [0, -.10*a, a, a, -.03*a, 0])
    return 2.2, {'Spine': f(12), 'Chest': f(12), 'UpperChest': f(7), 'Neck': f(4), 'Head': f(10),
                 'LeftUpperArm': f(-14), 'RightUpperArm': f(-14)}
def _wave():
    T = [0, .3, .55, .8, 1.05, 1.3, 1.7]; side = lambda a: _k(T, [0]+[(0, 0, s*a) for s in (1, -.5, 1, -.5, 1)]+[0])
    return 1.7, {'Spine': side(5), 'Chest': side(5), 'Head': side(13),
                 'LeftUpperArm': _k(T, [0]+[(0, 0, -s) for s in (100, 72, 100, 72, 100)]+[0])}
def _joy():
    T = [0, .15, .35, .6, .75, .95, 1.2, 1.4]; f = lambda a: _k(T, [0, a, -a, a, a, -a, a, 0])
    arm = lambda s: _k(T, [0, 0, (0, 0, -s*110), (0, 0, -s*30), (0, 0, -s*30), (0, 0, -s*110), (0, 0, -s*20), 0])
    return 1.4, {'Spine': f(6), 'Chest': f(4), 'Head': f(9), 'LeftUpperArm': arm(1), 'RightUpperArm': arm(-1),
                 'hop': [(0,0,1), (.15,0,.90), (.35,.20,1.06), (.6,0,.92), (.75,0,.92), (.95,.20,1.06), (1.2,0,.93), (1.4,0,1)]}
def _qbow():      # 前足を前へすべらせ、胸を沈めて頭を下げる（犬の「遊ぼう」の形）
    T = [0, .25, .8, 1.4, 2.0, 2.25]; f = lambda a: _k(T, [0, -.08*a, a, a, -.03*a, 0])
    return 2.25, {'Spine': f(13), 'Head': f(20), 'Tail': _yaw([0, .4, .7, 1, 1.3, 1.6, 2.25], [0, 12, -12, 12, -12, 12, 0]), 'reach': ['LeftUpperArm', 'RightUpperArm']}
def _qwave():     # 片方の前足を上げて振り、首をかしげる
    T = [0, .3, .55, .8, 1.05, 1.3, 1.7]
    return 1.7, {'Spine': _k(T, [0]+[(-5, 0, -4)]*5+[0]), 'Head': _k(T, [0]+[(0, 0, s) for s in (-12, 4, -12, 4, -12)]+[0]),
                 'LeftUpperArm': _k(T, [0]+[(-s, 0, -12) for s in (80, 50, 80, 50, 80)]+[0]), 'reach': ['RightUpperArm']}
def _qjoy():
    L, K = _joy(); T = [k[0] for k in K['hop']]; f = lambda a: _k(T, [0, a, -a, a, a, -a, a, 0])
    leg = lambda a: _k(T, [0, 0, a, 0, 0, a, 0, 0])
    return L, {'hop': K['hop'], 'Spine': f(4), 'Head': f(9), **{s+'UpperArm': leg(-30) for s in ('Left','Right')}, **{s+'UpperLeg': leg(30) for s in ('Left','Right')}}
WHEELS = [s+b for s in ('Left','Right') for b in ('Hand','Foot')]
def _cbow():      # タイヤは床に残し、車体の前を沈める
    T = [0, .25, .75, 1.35, 1.8, 2.05, 2.2]; f = lambda a: _k(T, [0, -.25*a, a, a, -.2*a, .05*a, 0])
    return 2.2, {'Spine': f(9), 'plant': WHEELS}
def _cwave():
    T = [0, .3, .55, .8, 1.05, 1.3, 1.7]
    return 1.7, {'Spine': _k(T, [0]+[(0, 0, s) for s in (7, -7, 7, -7, 5)]+[0]), 'plant': WHEELS}
def _cjoy():
    L, K = _joy(); T = [k[0] for k in K['hop']]
    return L, {'hop': K['hop'], 'Spine': _k(T, [0, 3, -6, 3, 3, -6, 3, 0]), 'plant': WHEELS}
FEET = ['LeftFoot', 'RightFoot']
_W = [0, .3, .55, .8, 1.05, 1.3, 1.7]
def _yaw(T, vs): return _k(T, [(0, v, 0) for v in vs])
def _roll(T, vs): return _k(T, [(0, 0, v) for v in vs])
def _flap(T, vs): return {'LeftUpperArm': _roll(T, [-v for v in vs]), 'RightUpperArm': _roll(T, vs)}
def _hop(): return _joy()[1]['hop']
def _fbow():      # 少し浮いて鼻先を下げ、尾びれで支える
    T = [0, .3, .8, 1.4, 1.95, 2.2]
    return 2.2, {'hop': [(0,0,1), (.3,.10,1), (.8,.17,1), (1.4,.17,1), (1.95,.03,1), (2.2,0,1)], 'Hips': _k(T, [0, -4, 20, 20, 0, 0]),
                 'Tail': _yaw([0, .3, .6, .9, 1.2, 1.5, 1.8, 2.2], [0, 14, -14, 14, -14, 14, -8, 0]), **_flap(T, [0, 10, -18, -18, 0, 0])}
def _fwave():     # 胸びれをぱたぱた、尾びれをふる
    return 1.7, {'LeftUpperArm': _roll(_W, [0, -55, -10, -55, -10, -55, 0]), 'Hips': _yaw(_W, [0, 6, -6, 6, -6, 6, 0]), 'Tail': _yaw(_W, [0, -26, 26, -26, 26, -26, 0])}
def _fjoy():
    T = [k[0] for k in _hop()]
    return 1.4, {'hop': _hop(), 'Hips': _yaw(T, [0, 8, -10, 10, -8, 10, -6, 0]), 'Tail': _yaw(T, [0, -25, 30, -30, 25, -30, 15, 0]), **_flap(T, [0, -10, 45, 0, -10, 45, 0, 0])}
def _ybow():      # 飛ぶ鳥: 羽ばたいて浮いたまま、頭から前へ傾く
    T = [0, .3, .8, 1.4, 1.95, 2.3]; F = [i*.115 for i in range(21)]
    return 2.3, {'hop': [(0,0,1), (.3,.18,1), (.8,.26,1), (1.4,.26,1), (1.95,.10,1), (2.3,0,1)], 'Hips': _k(T, [0, -5, 20, 20, -3, 0]), 'Head': _k(T, [0, 0, 14, 14, 0, 0]),
                 **_flap(F, [0]+[34 if i % 2 else -16 for i in range(1, 20)]+[0])}
def _ywave():     # 左右に傾いて翼をふる
    return 1.7, {'hop': [(0,0,1), (.3,.18,1), (1.3,.18,1), (1.7,0,1)], 'Hips': _roll(_W, [0, 16, -16, 16, -16, 12, 0]), **_flap(_W, [0, 14, 4, 14, 4, 14, 0])}
def _yjoy():
    F = [i*.1 for i in range(15)]
    return 1.4, {'hop': [(0,0,1), (.3,.35,1), (.7,.22,1), (1.05,.35,1), (1.4,0,1)], **_flap(F, [0]+[42 if i % 2 else -20 for i in range(1, 14)]+[0]), 'Tail': _k([0, .3, .7, 1.05, 1.4], [0, -12, 8, -12, 0])}
def _pbow():      # とまる鳥: 足は枝をつかんだまま、体ごと前へ。尾羽が上がる
    T = [0, .25, .75, 1.35, 1.95, 2.2]; f = lambda a: _k(T, [0, -.10*a, a, a, -.03*a, 0])
    return 2.2, {'Hips': f(34), 'Head': f(8), 'Tail': f(6), 'plant': FEET}
def _pwave():     # 片方の翼を開く
    return 1.7, {'Hips': _roll(_W, [0, 4, 2, 4, 2, 4, 0]), 'Head': _roll(_W, [0, 13, -4, 13, -4, 13, 0]), 'LeftUpperArm': _roll(_W, [0, -95, -55, -95, -55, -95, 0]), 'plant': FEET}
def _pjoy():      # 枝から離れず、両方の翼を広げて体を弾ませる
    T = [0, .15, .35, .6, .75, .95, 1.2, 1.4]
    return 1.4, {'Hips': _k(T, [0, 10, -6, 10, 10, -6, 8, 0]), 'Tail': _k(T, [0, -8, 14, -8, -8, 14, -5, 0]), 'plant': FEET, **_flap(T, [0, 0, 95, 25, 25, 95, 15, 0])}
def _nbow():      # 飛行機: 浮いて機首を下げる。プロペラは回り続ける
    T = [0, .3, .8, 1.4, 1.95, 2.2]
    return 2.2, {'hop': [(0,0,1), (.3,.10,1), (.8,.18,1), (1.4,.18,1), (1.95,.04,1), (2.2,0,1)], 'Hips': _k(T, [0, -5, 24, 24, -2, 0]), 'Head': _roll([0, 2.2], [0, 1440])}
def _nwave():     # 左右の翼をかわるがわる下げる
    return 1.7, {'hop': [(0,0,1), (.3,.16,1), (1.3,.16,1), (1.7,0,1)], 'Hips': _roll(_W, [0, 18, -18, 18, -18, 12, 0]), 'Head': _roll([0, 1.7], [0, 1080])}
JLEGS = ['LeftUpperArm', 'RightUpperArm', 'LeftUpperLeg', 'RightUpperLeg']
def _jbow():      # クラゲ: 前の足を開いてかさを前へ倒す
    T = [0, .25, .75, 1.35, 1.95, 2.2]; f = lambda a: _k(T, [0, -.10*a, a, a, -.03*a, 0])
    return 2.2, {'Hips': f(8), 'UpperChest': f(14), 'plant': JLEGS}
def _jwave():     # 左前の足を上げてふる
    return 1.7, {'Hips': _roll(_W, [0, -7, -4, -7, -4, -7, 0]), 'LeftUpperArm': _k(_W, [0]+[(-a*.6, 0, -a) for a in (62, 36, 62, 36, 62)]+[0]), 'plant': JLEGS[1:]}
def _tbow():      # コマ: 先端を床につけたまま、軸を前へ倒す
    T = [0, .25, .75, 1.35, 1.95, 2.2]
    return 2.2, {'Hips': _k(T, [0, -3, 30, 30, -1, 0])}
def _twave():     # 軸を左右に倒す
    return 1.7, {'Hips': _roll(_W, [0, 16, -16, 16, -16, 12, 0])}
_ST = dict(bow=_bow, wave=_wave)
# 骨タイプ: 同じ名前で呼べば、タイプに合った動きになる
CLIPS = dict(stand=_ST, round=_ST, quad=dict(bow=_qbow, wave=_qwave), car=dict(bow=_cbow, wave=_cwave), fish=dict(bow=_fbow, wave=_fwave), bird_fly=dict(bow=_ybow, wave=_ywave),
             bird_perch=dict(bow=_pbow, wave=_pwave), plane=dict(bow=_nbow, wave=_nwave), jelly=dict(bow=_jbow, wave=_jwave), top=dict(bow=_tbow, wave=_twave))
NAMES = list(motions.SEC)+['bow', 'wave', 'stand']      # ゲームにある13＋追加の2＋標準の立ち姿
# 標準の立ち姿: 首を少しかしげる（度。−＝本人の右へ＝正面から見て左へ）。骨の基準の姿勢はまっすぐのまま、動きの方に入れる。首のない骨タイプは 0
KUBI = dict(stand=-6, quad=-6, bird_perch=-6, bird_fly=-6)
KEEP = ('stand', 'breath', 'look', 'sorrow', 'whew', 'sway')      # かしげたまま動く。ほかは途中で首を起こし、終わりにまたかしげる
def _kubi(name, t, L):
    if name in KEEP: return 1.
    a, b = min(.25, .25*L), min(.35, .3*L); return 1-_smooth(t/a)*(1-_smooth((t-L+b)/b))

def _sample(keys, t):
    ts = [k[0] for k in keys]; i = max(0, min(len(ts)-2, int(np.searchsorted(ts, t, 'right'))-1))
    u = _smooth((t-ts[i])/(ts[i+1]-ts[i])); a, b = np.array(keys[i][1:], float), np.array(keys[i+1][1:], float); return a+(b-a)*u

def _frame(kind, name, hard, amp):
    """(長さ, 秒→その瞬間の姿勢)。姿勢は motions.drive と同じ形"""
    if name == 'stand': return 1., lambda t: dict(Root=dict(y=0, sy=1, ps=1, p=0, r=0, w=0, fwd=0, spin=0), Head=(0, 0, 0))
    if name in motions.SEC: L = motions.SEC[name]; return L, lambda t: motions.drive(kind, name, min(1, t/L), hard, **amp)
    L, K = CLIPS[kind][name]()
    def at(t):
        F = {k: (v if k in ('plant', 'reach') else tuple(_sample(v, t))) for k, v in K.items() if k != 'hop'}
        for b in ('LeftUpperArm', 'RightUpperArm'):
            if b in F and kind in ('stand', 'round'): k = amp.get('arm', 1); F[b] = (F[b][0]*k*amp.get('armf', 1), F[b][1]*k, F[b][2]*k)
        for b, k in (('Head', 'head'), ('Spine', 'body'), ('Chest', 'body'), ('UpperChest', 'body')):
            if b in F and k in amp: F[b] = tuple(x*amp[k] for x in F[b])
        if 'hop' in K: h, s = _sample(K['hop'], t); F['Root'] = dict(y=h, sy=1 if hard else s, ps=1, p=0, r=0, w=0, fwd=0, spin=0)
        return F
    return L, at

def _bake_clip(arm, M, name, kind, hard, amp, V, W, bones, kubi=0):
    """V: 頂点 (N,4)、W: 重み (N,骨)。床より下に出た分だけ全体を持ち上げる"""
    length, at0 = _frame(kind, name, hard, amp)
    def at(t):
        F = at0(t)
        if kubi: p, y, r = F.get('Head', (0, 0, 0)); F['Head'] = (p, y, r+kubi*_kubi(name, t, length))
        return F
    act = bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action = act
    H = V[:, 2].max(); inv = {n: M[n].inverted() for n in M}; rl = {n: (inv[PROFILE[n][0]] @ M[n]) if PROFILE[n][0] else M[n] for n in M}; prev = {}
    low_tail = 'Tail' in bones and V[W[:, bones.index('Tail')] > .5, 2].min() < .12*H     # 床の近くのしっぽは下げない
    N = round(length*FPS); used = {'Root'}
    for f in range(N+1):
        F = at(0 if f == 0 else length if f == N else f/FPS); used |= {k for k in F if k in M} | set(F.get('plant', [])) | set(F.get('reach', []))
    used = [n for n in M if n in used]
    for f in range(N+1):
        F = at(0 if f == 0 else length if f == N else f/FPS); plant, reach, wheels = (F.get(k, []) for k in ('plant', 'reach', 'wheels')); R = F.get('Root') or dict(y=0, sy=1, ps=1, p=0, r=0, w=0, fwd=0, spin=0); G = {}; TR = {}
        if low_tail and 'Tail' in F: F['Tail'] = (max(0, F['Tail'][0]), *F['Tail'][1:])
        for n in M:
            par = PROFILE[n][0]; base = (G[par] if par else Matrix()) @ rl[n]; B = M[n].to_quaternion(); loc, q, sc = Vector((0,0,0)), Quaternion(), Vector((1,1,1))
            if n == 'Root':
                w = Quaternion((0,0,1), math.radians(R['w'])) @ Quaternion((1,0,0), math.radians(R['p'])) @ Quaternion((0,1,0), math.radians(R['r'])) @ Quaternion((0,0,1), math.radians(R['spin']))
                loc = B.inverted() @ Vector((0, -R['fwd'], R['y']*H)); q = B.inverted() @ w @ B; s = R['sy']; sc = Vector((s**-.5, s, s**-.5))*R['ps']
            elif n in plant:
                m = base.inverted() @ G['Root'] @ inv['Root'] @ M[n]
                if n in wheels: m = m @ (B.inverted() @ Quaternion((1,0,0), R['fwd']/M[n].translation.z) @ B).to_matrix().to_4x4()
                loc, q, sc = m.decompose()
            elif n in F or n in reach:
                p, y, r = [math.radians(v) for v in F[n]] if n in F else (0, 0, 0)
                if n in reach:
                    rel = (G['Root'] @ inv['Root']).inverted() @ base; lean = (rel.to_quaternion() @ B.inverted()).to_euler().x
                    p = -math.acos(min(1, max(-1, rel.translation.z/M[n].translation.z)))-lean
                w = Quaternion((0,0,1), y) @ Quaternion((1,0,0), p) @ Quaternion((0,1,0), r); q = B.inverted() @ w @ B
            TR[n] = [loc, q, sc]; G[n] = base @ Matrix.LocRotScale(loc, q, sc)
        z = sum(W[:, k]*(V @ np.array(G[n] @ inv[n])[2]) for k, n in enumerate(bones)); low = z.min()
        if low < -1e-4: TR['Root'][0] = TR['Root'][0]+M['Root'].to_quaternion().inverted() @ Vector((0, 0, -low))
        for n in used:
            pb = arm.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; loc, q, sc = TR[n]
            if n in prev and prev[n].dot(q) < 0: q = -q                # 遠回りさせない
            prev[n] = q; pb.location, pb.rotation_quaternion, pb.scale = loc, q, sc; pb.keyframe_insert('rotation_quaternion', frame=f)
            if n == 'Root' or n in plant: pb.keyframe_insert('location', frame=f); pb.keyframe_insert('scale', frame=f)
    tr = arm.animation_data.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 0, act)
    if act.slots: st.action_slot = act.slots[0]
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.matrix_basis = Matrix()

def attach(o, name, out, joints, kind, hard=False, **amp):
    """骨の名前の頂点グループが付いたメッシュ o に、骨と全部の動きを足して GLB に書き出す。形・UV・絵には触らない"""
    kubi = amp.pop('kubi', KUBI.get(kind, 0)); M = skeleton(joints, kind); out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
    ad = bpy.data.armatures.new(name+'_rig'); arm = bpy.data.objects.new('Armature', ad); bpy.context.collection.objects.link(arm)
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, m in M.items():
        e = ad.edit_bones.new(n); e.head = (0,0,0); e.tail = (0,.06,0); e.matrix = m; e.length = .06
        if PROFILE[n][0]: e.parent = ad.edit_bones[PROFILE[n][0]]
    bpy.ops.object.mode_set(mode='OBJECT'); o.parent = arm; o.modifiers.new('rig', 'ARMATURE').object = arm; bpy.context.scene.render.fps = FPS
    bones = [g.name for g in o.vertex_groups]; bad = [b for b in bones if b not in M]
    if bad: raise ValueError(f'{name}: 骨がない {bad}')
    V = np.array([(*v.co, 1) for v in o.data.vertices]); W = np.zeros((len(V), len(bones)))
    for v in o.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    if (W.sum(1) < .99).any(): raise ValueError(f'{name}: 骨の付いていない頂点 {(W.sum(1) < .99).sum()}')
    for c in NAMES: _bake_clip(arm, M, c, kind, hard, amp, V, W, bones, kubi)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); arm.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name+'.glb'), use_selection=True, export_format='GLB', export_animation_mode='NLA_TRACKS', export_force_sampling=True,
        export_optimize_animation_size=True, export_def_bones=False, export_rest_position_armature=True)
    print('RIG', json.dumps(dict(名前=name, 三角形=sum(len(p.vertices)-2 for p in o.data.polygons), 骨=len(M), 動き=len(NAMES)), ensure_ascii=False)); return arm

def _spin_centers(t, joints, bind, kind):
    """回る部品の軸を、部品の実際の中心に合わせる（車輪は円の中心、プロペラは羽根全体の中心）。ずれると、回したときに揺れて見える"""
    J = dict(joints)
    for b in {'car': ('LeftHand', 'LeftFoot'), 'plane': ('Head',)}.get(kind, ()):
        P = [v.co for i, x in bind.items() if x == b for v in t.parts[i][0].data.vertices]
        if not P or b not in J: continue
        if b == 'Head': J[b] = (0, J[b][1], sum(p.z for p in P)/len(P))
        else: J[b] = tuple((min(p[k] for p in P)+max(p[k] for p in P))/2 for k in range(3))
    return J

def build_rigged(t, out, joints, bind, max_tris=1400, kind='stand', hard=False, **amp):
    """bind: {部品の番号: 骨の名前 または 'spine'（細めの胴。高さで胴の骨に分ける）または 'round'（リンゴのような太い丸1つ。'round:番号' は、その番号の部品と同じ曲がり方）。どちらも、うしろに「@高さ」を付けると、部品を曲げずに、その高さの胴に付いて動く}。
    kind（骨タイプ）: 'stand' 立つ / 'round' 置物 / 'quad' 4足 / 'car' 車 / 'fish' 魚 / 'bird_fly' 飛ぶ鳥 / 'bird_perch' とまる鳥 / 'plane' 飛行機 / 'jelly' クラゲ / 'top' コマ。
    hard=True でつぶれない、かたい動き。amp: arm, armf, head, body, leg（動きの大きさ。motions.drive を参照）、kubi（標準の立ち姿で首をかしげる角度。0 でまっすぐ）
    対の部品は 'Left…' と書くと、もう片方が 'Right…' になる。書かない部品は 'Head'"""
    import potteri as P
    out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
    if kind not in CLIPS: raise ValueError(f'骨タイプは {list(CLIPS)} のどれか')
    lift = -min(v.co.z for p in t.parts for v in p[0].data.vertices)
    joints = _spin_centers(t, joints, bind, kind)
    M = skeleton({k: (v[0], v[1], v[2]+lift) for k, v in joints.items()}, kind); names = [n for n in SPINE if n in M]
    zs = [M[n].translation.z for n in names]; full = {}; host = {}
    for i, b in bind.items():
        full[i] = b
        if b.startswith('Left'): full[i+1] = 'Right'+b[4:]
    for k, h in getattr(t, 'eye_on', {}).items():      # 目は、貼った部品と同じ重みで動かす。体が曲がっても埋まったり離れたりしない
        if k not in full: full[k] = full.get(h, 'Head'); host[k] = h
    top = [max(v.co.z for v in p[0].data.vertices)+lift for p in t.parts]
    for i, p in enumerate(t.parts):
        o = p[0]; b, _, one = full.get(i, 'Head').partition('@')
        for v in o.data.vertices:
            z = (float(one) if one else v.co.z)+lift      # 「@高さ」は、部品の全体を、その高さの重みで動かす（曲げない）
            if b == 'spine': W = spine_weights(z, zs[:-1], names[:-1])
            elif b.startswith('round'): u = _smooth(z/top[int(b[6:]) if b[6:] else host.get(i, i)]); W = {'Hips': 1-u, 'UpperChest': u}     # 太い塊は 2 本でゆるく。細かく分けると腹にしわが寄る
            else: W = {b: 1.}
            for n, w in W.items():
                if w > 1e-3: (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index], w, 'REPLACE')
    o = P._finish(t, max_tris, os.path.join(out, t.name+'_tex.png'))
    if P.STEP == 'katachi': return o, None      # 形だけの段階。骨と動きは付けない
    J = {k: (v[0], v[1], v[2]+lift) for k, v in joints.items()}; arm = attach(o, t.name, out, J, kind, hard, **amp); return o, arm
