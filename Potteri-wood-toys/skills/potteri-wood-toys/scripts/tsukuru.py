# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""短い設計データ（JSON）から、おもちゃを一気に作る。骨・動き・焼き込み・黒い影の直し・機械の検査・作家性まで、途中で止まらない。書き方は references/sekkei.md。
使い方: python scripts/tsukuru.py <設計.json>… -o <出力フォルダ> [--dake id,id…]      通常版を作り、機械で調べ、残った体を 1 枚に並べる
        python scripts/tsukuru.py <設計.json>… -o <出力フォルダ> --sakka [id,id…]                      合格した体に作家性を足し、1 枚に並べる（id を省くと、機械の検査に残った全部）
        --saigo を付けると、1 回で最後まで（通常版 → 検査に残れば作家性）。1 体だけ作るとき
1 つの JSON に、設計を何体分でも（リストで）書ける。設計で書けない形は、examples/<id>.py のスクリプトを書き、設計には "script" の場所だけを書く。"""
import argparse, concurrent.futures as cf, json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kensa'), os.path.join(HERE, '..', 'examples')]
KATA = {'stand': dict(ashi=[.115, .145, .088], te=[.075, .082, .138]), 'quad': dict(ashi=[.094, .103, .122]), 'fish': {}, 'round': {}, 'car': dict(ashi=[.115, .05])}
IRO = 'natural red orange deeporange yellow green darkgreen pink ink brown darkbrown rust blue sky slate teal purple plum'.split(); KATACHI = 'ball box maru happa sankaku ita bou rokuro'.split()
MAE = {'ue': (0, 1, 2, 1), 'mae': (0, 2, 1, -1), 'ushiro': (0, 2, 1, 1), 'yoko': (1, 2, 0, 1), 'shita': (0, 1, 2, -1)}      # 面: (1つ目の軸, 2つ目の軸, 外へ向く軸, 向き)

def roku(v): a, b = zip(*v['rokuro']); r, h = max(a), (max(b)-min(b))/2; return {'x': [h, r, r], 'y': [r, h, r]}.get(v.get('neru'), [r, r, h])      # ろくろ挽きの {大きさ}
def eyes(D):
    """目の一覧 [[x, z, 半径, 部品, 1つだけか]…]"""
    f = 'atama' if D.get('atama') else 'dou'; m = D.get('me', [.5, -.17, .031] if D.get('atama') or D['kata'] == 'fish' else []) or []
    return [[*(e[:2]), *((e[2:]+[.031, f, 0][len(e)-2:])[:3])] for e in (m if m and isinstance(m[0], list) else [m] if m else [])]

def oku(D):
    """型の決まりから、頭・胴・手足の {大きさ, 場所} を決める。設計に at があればそちら"""
    k = D['kata']; g = lambda n: D.get(n, KATA[k].get(n)); S = {}
    def put(n, r, at): v = g(n); at = v.get('at', at) if isinstance(v, dict) else at; S[n] = dict(r=r, at=at)
    size = lambda n: (lambda v: roku(v) if isinstance(v, dict) and 'rokuro' in v else v['r'] if isinstance(v, dict) else v)(g(n)); d = size('dou'); a, h = g('ashi') and size('ashi'), g('atama') and size('atama')
    if k == 'stand':
        put('dou', d, [0, 0, d[2]+(.9*a[2] if a else 0)]); z = S['dou']['at'][2]
        if a: put('ashi', a, [.54*d[0], -.07, a[2]-.003])
        if g('te'): put('te', size('te'), [1.05*d[0], -.06, z+.26*d[2]])
        if h: put('atama', h, [0, -.03, z+d[2]+.6*h[2]])
    elif k == 'quad':
        put('dou', d, [0, .14, 1.86*a[2]+.5*d[2]]); y, z = S['dou']['at'][1:]
        put('ashi', a, [.55*d[0], y-.58*d[1], a[2]-.006]); S['ato'] = dict(r=a, at=(D.get('ato') or {}).get('at', [.56*d[0], y+.5*d[1], a[2]-.006])); put('atama', h, [0, y-.83*d[1], z+.5*d[2]+.67*h[2]])
    elif k == 'car': put('dou', d, [0, 0, d[2]+a[0]*.75]); S['wa'] = dict(r=a, at=[d[0]-.01, .56*d[1], a[0]])
    else: put('dou', d, [0, 0, d[2]-(.005 if k == 'fish' else 0)])
    return S

def hone(k, S):
    """型ごとの骨の付け根（あなたは書かない）"""
    d, z, y = S['dou']['r'], S['dou']['at'][2], S['dou']['at'][1]; J = {}
    if k == 'stand':
        b, H = z-d[2], 2*d[2]; J = {n: (0, 0, b+f*H) for n, f in zip(('Hips', 'Spine', 'Chest', 'UpperChest', 'Neck', 'Head'), (.21, .34, .51, .68, .83, .89))}
        x, _, tz = S['te']['at'] if 'te' in S else (d[0], 0, z); tr = S['te']['r'][2] if 'te' in S else .1
        J.update(LeftShoulder=(.42*d[0], -.03, b+.81*H), LeftUpperArm=(.85*x, -.05, tz+.65*tr), LeftLowerArm=(x, -.06, tz), LeftHand=(x+.3*tr, -.07, tz-.6*tr))
        x = S['ashi']['at'][0] if 'ashi' in S else .5*d[0]; J.update(LeftUpperLeg=(x, 0, .17), LeftLowerLeg=(x, 0, .10), LeftFoot=(x, 0, .05), Tail=(0, .85*d[1], z-.3*d[2]))
    elif k == 'quad':
        (fx, fy, _), (hx, hy, _) = S['ashi']['at'], S['ato']['at']; t = 1.8*S['ashi']['r'][2]
        J = dict(Hips=(0, hy-.01, z-.05), Spine=(0, hy-.04, z-.05), Chest=(0, y-.04, z+.01), UpperChest=(0, y-.17, z+.05), Neck=(0, y-.17, z+.09), Head=(0, y-.21, z+.12), LeftShoulder=(.67*fx, fy, t+.06), LeftUpperArm=(fx, fy, t), LeftLowerArm=(fx, fy, .6*t), LeftHand=(fx, fy, .05),
                 LeftUpperLeg=(hx, hy, t), LeftLowerLeg=(hx, hy, .6*t), LeftFoot=(hx, hy, .05), Tail=(0, y+.84*d[1], z+.07))
    elif k == 'fish':
        s = d[1]/.385; x = d[0]; J = dict(Hips=(0, .12*s, z), Spine=(0, .05*s, z), Head=(0, -.18*s, z+.01), LeftShoulder=(.5*x, -.03, z-.07), LeftUpperArm=(.85*x, -.03, z-.08), LeftLowerArm=(1.15*x, -.03, z-.12), LeftHand=(1.47*x, -.03, z-.15), Tail=(0, .88*d[1], z+.01))
    elif k == 'round': J = {n: (0, 0, z-d[2]+f*2*d[2]) for n, f in zip(('Hips', 'Spine', 'Chest', 'UpperChest', 'Neck', 'Head'), (.14, .28, .465, .63, .744, .80))}
    else:
        x, w, r = S['wa']['at']; J = dict(Hips=(0, w, r), Spine=(0, w, r+.04), Chest=(0, .1, z-.1), UpperChest=(0, -.1, z-.05), Neck=(0, -.05, z+.02), Head=(0, .1, z+.08))
        for n, q, v in (('LeftShoulder', .3, -w), ('LeftUpperArm', .52, -w), ('LeftLowerArm', .75, -w), ('LeftHand', 1, -w), ('LeftUpperLeg', .3, w), ('LeftLowerLeg', .65, w), ('LeftFoot', 1, w)): J[n] = (q*x, v, r+.1*(1-q))
    return J

def kiso(D):
    """Blender を動かす前に、比率だけを確かめる"""
    lost = [q for q in ('id', 'title', 'tokucho') + (() if D.get('script') else ('kata', 'main', 'dou')) if not D.get(q)]
    if lost: return ['足りない欄 '+'・'.join(lost)]
    if D.get('script'): return []
    if D['kata'] not in KATA: return [f"型 {D['kata']} はない"]
    N = {'dou', 'atama', 'te', 'ashi', 'ato', 'obire', 'sebire', 'munabire', 'wa'}; w = []; c = [D['main'], D.get('sub') or 'natural']+D.get('main_too', [])+D.get('sub_too', [])+[m[2] for m in D.get('moyou', [])]
    for x in D.get('add', []):
        if len(x) < 5: w.append(f'部品 {x[0]} は [名前, 形, 大きさ, 色, 場所, {{…}}]'); continue
        c.append(x[3]); N.add(x[0])
        if x[1] not in KATACHI: w.append(f'形 {x[1]} はない')
        if x[1] == 'ita':      # まん中から見て、輪郭が折れ返っていると、面が裏返る
            q = x[2][0]; m = len(q); cx, cz = sum(p[0] for p in q)/m, sum(p[1] for p in q)/m; z = [(q[i][0]-cx)*(q[(i+1) % m][1]-cz)-(q[i][1]-cz)*(q[(i+1) % m][0]-cx) for i in range(m)]
            if any(v*sum(z) < -1e-6 for v in z): w.append(f'板 {x[0]} の輪郭が折れ返っていて、面が裏返る（まん中から全部のふちが見える形に）')
        if x[4] and isinstance(x[4][0], str) and (x[4][0] not in N or x[4][1] not in MAE): w.append(f'部品 {x[0]} の場所 {x[4][:2]} はない')
    w += [f'色 {x} はない' for x in c if isinstance(x, str) and x[0] != '#' and x not in IRO]+[f'模様の部品 {m[0]} はない' for m in D.get('moyou', []) if m[0] not in N]
    S = oku(D); d = S['dou']['r']
    if 'atama' in S:
        h = S['atama']['r']
        if h[0] < .98*d[0] and not D.get('hiroi') and not (isinstance(D['dou'], dict) and 'rokuro' in D['dou']): w.append(f'頭の幅÷胴の幅 {h[0]/d[0]:.2f}（1 以上に。膜や着物のように、わざと胴を広くするなら "hiroi":1）')
        if h[1] < .8*h[0]: w.append(f'頭の奥行き÷幅 {h[1]/h[0]:.2f}（.84〜.99）')
    if d[1] < .55*d[0]: w.append(f'胴の奥行き÷幅 {d[1]/d[0]:.2f}（薄い）')
    w += [f'目の部品 {e[3]} はない' for e in eyes(D) if e[3] not in N]+[f'目 {e[:3]} が大きすぎるか小さすぎる（半径 .028〜.06）' for e in eyes(D) if not .028 <= e[2] <= .06]
    return w

# ---------------------------------------------------------------- ここから Blender の中
def tsukuru(D, out):
    from potteri import Toy, ball, rbox, plate, lathe, tube, pottari, color, np, C, PALETTE, STEP
    import sakka
    iro = lambda c: C(*(int(c[i:i+2], 16) for i in (1, 3, 5))) if isinstance(c, str) and c[0] == '#' else C(*c) if isinstance(c, list) else PALETTE[c]
    k, S, t = D['kata'], oku(D), Toy(D['id']); main, sub, J = D['main'], D.get('sub') or 'natural', hone(k, S); N, bind, FN, order = {}, {}, {}, []
    def nuri(name, c):
        """部品の色に、moyou（模様）を順に重ねる"""
        fs = []
        for p, kind, mc, *a in D.get('moyou', []):
            if p != name: continue
            r = S[p]['r'] if p in S else [.1, .1, .1]; ax = 'xyz'
            if kind == 'hara': rx, rz, z0 = a or (.58*r[0], .62*r[2], -.2*r[2]); f = lambda q, rx=rx, rz=rz, z0=z0: (q[:, 1] < 0) & ((q[:, 0]/rx)**2+((q[:, 2]-z0)/rz)**2 < 1)
            elif kind == 'obi': f = lambda q, i=ax.index(a[0]), c0=a[1], w=a[2]: np.abs(q[:, i]-c0) < w
            elif kind == 'shima': f = lambda q, i=ax.index(a[0]), p_=a[1], w=a[2]: np.abs((q[:, i]+p_/2) % p_-p_/2) < w
            elif kind == 'saki': f = lambda q, i=ax.index(a[0]), c0=a[1], s=a[2]: s*(q[:, i]-c0) > 0
            elif kind == 'ten': f = lambda q, i=ax.index(a[0][0]), j=ax.index(a[0][1]), L=a[1], m=a[0] in ('xz', 'zx'): (q[:, 1] < 0 if m else True) & np.any([(q[:, i]-u)**2+(q[:, j]-v)**2 < w*w for u, v, w in L], 0)
            else: raise ValueError(f'模様 {kind} はない')
            fs.append((f, iro(mc)))
        if not fs: return iro(c)
        def g(q, c0=iro(c)):
            o = np.broadcast_to(c0, q.shape).copy()
            for f, m in fs: o[f(q)] = m
            return o
        return g
    def add(name, bm, c, at, bone, **kw):
        FN[name] = nuri(name, c); i = N[name] = t.add(bm, FN[name], at=tuple(at), wear=.15, **kw); order.append((name, i, c)); bind[i] = bone; return i
    v = lambda n, q, d: (D.get(n) or {}).get(q, d) if isinstance(D.get(n), dict) else d; own = lambda n, d: v(n, 'c', d)
    r = S['dou']['r']; at = S['dou']['at']; body = {'stand': 'spine', 'quad': 'Spine', 'fish': 'Hips', 'round': 'round', 'car': 'Spine'}[k]; L = {'stand': 5, 'quad': 5, 'car': 2}.get(k, 3); hako = v('dou', 'hako', k == 'car')
    def ro(n):
        bm = ro_(n); q = v(n, 'neru', None)
        for e in bm.verts if q else (): x, y, z = e.co; e.co = (z, y, -x) if q == 'x' else (x, z, -y)      # 横に寝かせる。模様と作家性の座標は、寝かせたあとの向き
        return bm
    ro_ = lambda n: pottari(lathe([(max(a, .0), b-(min(q[1] for q in v(n, 'rokuro', 0))+max(q[1] for q in v(n, 'rokuro', 0)))/2) for a, b in v(n, 'rokuro', 0)], 20, 1), v(n, 'L', 0))
    if v('dou', 'rokuro', 0): add('dou', ro('dou'), own('dou', main), at, body, grain=v('dou', 'g', v('dou', 'neru', 'x')))
    elif hako: add('dou', pottari(rbox(2*r[0], 2*r[1], 2*r[2], .07, 4), v('dou', 'L', 2)), own('dou', main), at, body, grain='y')
    else: add('dou', ball(*r, v('dou', 'L', L), n=v('dou', 'n', 2.2 if k == 'round' else 2.1 if k == 'fish' else 2), k=8, seat=0 if k in ('stand', 'quad') and 'ashi' in S else .04, dimple=v('dou', 'kubomi', None)), own('dou', main), at, body, grain='y' if k in ('quad', 'fish') else 'x')
    if 'atama' in S: add('atama', ro('atama') if v('atama', 'rokuro', 0) else ball(*S['atama']['r'], v('atama', 'L', 3), n=v('atama', 'n', 2.2), k=8), own('atama', main), S['atama']['at'], 'Head', grain='x')
    if 'te' in S: add('te', ball(*S['te']['r'], 0, n=2.3, k=3), own('te', main), S['te']['at'], 'LeftUpperArm', rot=tuple(v('te', 'rot', (-12, -26, 0))), mirror=True)
    if 'ashi' in S: add('ashi', ball(*S['ashi']['r'], 0, n=2.7, k=3, seat=.06), own('ashi', sub if k == 'stand' else main), S['ashi']['at'], 'LeftLowerLeg' if k == 'stand' else 'LeftUpperArm', mirror=True, grain='y' if k == 'stand' else 'z')
    if 'ato' in S: S['ato']['nm'] = 1; D.setdefault('moyou', []).extend([['ato', *m[1:]] for m in D.get('moyou', []) if m[0] == 'ashi']); add('ato', ball(*S['ato']['r'], 0, n=2.7, k=3, seat=.06), own('ashi', main), S['ato']['at'], 'LeftUpperLeg', mirror=True)
    if k == 'car':
        R, w = S['wa']['r']; x, y, z = S['wa']['at']
        for s, b in ((-1, 'LeftHand'), (1, 'LeftFoot')): add('wa' if s > 0 else 'wa_mae', lathe([(0, -w), (R*.8, -w), (R, -w*.55), (R, w*.55), (R*.8, w), (0, w)], 20, 1), own('ashi', 'darkbrown'), (x, s*y, z), b, rot=(0, 90, 0), mirror=True, grain='x')
    if k == 'fish':      # ひれ。null で外せる
        q = r[1]/.385; heart = [(0, -.055), (.08, .05), (.16, .185), (.27, .215), (.335, .13), (.285, 0), (.335, -.13), (.27, -.215), (.16, -.185), (.08, -.05)]
        if D.get('obire', 1): add('obire', plate([(a*q, b*q) for a, b in heart], .105, .028, n=2, seg=1), sub, (0, .82*r[1], at[2]+.02), 'Tail', rot=(0, -14, 90), grain='x')
        if D.get('sebire', 1): add('sebire', plate([(a*q, b*q) for a, b in ((-.15, -.02), (-.10, .10), (.02, .155), (.13, .12), (.165, .02), (.10, -.07), (-.10, -.08))], .10, .027, n=2, seg=1), sub, (0, .035, at[2]+.95*r[2]), 'Hips', rot=(0, 0, 90), grain='x')
        if D.get('munabire', 1): add('munabire', plate([(-.03, .05), (.08, .085), (.18, .05), (.205, -.03), (.14, -.09), (.03, -.075), (-.03, -.04)], .085, .024, n=2, seg=1), sub, (.86*r[0], -.03, at[2]-.085), 'LeftUpperArm', rot=(-58, 24, -14), mirror=True, grain='x')
    mata = f"round:{N['dou']}" if k == 'round' else body      # 胴に付ける部品は、胴と同じ曲がり方をする
    PB = {'atama': 'Head' if 'atama' in S else mata, 'dou': 'Hips' if k == 'fish' else mata, 'te': 'LeftUpperArm', 'ashi': bind.get(N.get('ashi')), 'ato': 'LeftUpperLeg', 'o': 'Tail', 'yuka': 'Root'}
    dai = {}      # 上に物をのせた部品。のせた物と一緒に、曲げずに動かす
    for x in D.get('add', []):
        q = (x[5] if len(x) > 5 else {}).get('hone') or (x[4][0] if x[4] and isinstance(x[4][0], str) else None)
        if q in {y[0] for y in D['add']}: dai[q] = 1
    for name, kind, size, c, where, *o in D.get('add', []):
        o = o[0] if o else {}; g = o.get('g', 'x')
        if kind == 'ball': bm = ball(*size, o.get('L', 0), n=o.get('n', 2.2), k=4); dep = size
        elif kind == 'box': bm = rbox(*size, o.get('kado', .03), 2); dep = [x/2 for x in size]
        elif kind == 'maru': bm = plate([(size[0]*math.cos(a), size[0]*math.sin(a)) for a in np.linspace(0, 2*math.pi, 14, endpoint=False)], size[1], .03, n=1, seg=1); dep = (size[0], size[1]/2, size[0])
        elif kind == 'happa': l, w, h = size; bm = plate([(0, 0), (.15*l, .8*w), (.5*l, w), (.85*l, .7*w), (l, 0), (.85*l, -.7*w), (.5*l, -w), (.15*l, -.8*w)], h, .028, n=2, seg=1); dep = (l/2, h/2, w)
        elif kind == 'sankaku': w, h, d_ = size; bm = plate([(-w, 0), (-.8*w, .45*h), (-.28*w, .95*h), (0, h), (.28*w, .95*h), (.8*w, .45*h), (w, 0), (.5*w, -.06), (-.5*w, -.06)], d_, .028, n=2, seg=1); dep = (w, d_/2, h/2)
        elif kind == 'ita': bm = plate([tuple(p) for p in size[0]], size[1], .026, n=2, seg=1); dep = (.1, size[1]/2, .1)
        elif kind == 'bou': bm = tube([tuple(p) for p in size[0]], size[1], seg=8, n=2); dep = (0, 0, 0)
        elif kind == 'rokuro': bm = lathe([tuple(p) for p in size], 18, 1); dep = (.1, .1, .1)
        else: raise ValueError(f'形 {kind} はない')
        host = 'dou'
        if where and isinstance(where[0], str):      # [どの部品, どの面, 横, 縦]: 面の上に置く。横と縦は -1〜1（端が 1）
            host, face, a, b = where; i, j, m, sg = MAE[face]; R, A = S[host]['r'], S[host]['at']; p = list(A); p[i] += a*R[i]; p[j] += b*R[j]; n = [0, 0, 0]; n[m] = sg
            hit = t.surf(N[host], tuple(p), tuple(n))[0]; p = list(hit); p[m] += sg*(o['dasu'] if 'dasu' in o else (-.03 if kind == 'sankaku' else dep[m]*(.45 if face == 'ue' else .12))); where = p
        elif where: host = min((q for q in S if q in ('dou', 'atama', 'te', 'ashi', 'ato')), key=lambda q: sum(((where[x]-S[q]['at'][x])/max(S[q]['r'][min(x, len(S[q]['r'])-1)], .05))**2 for x in range(3)))
        b = o.get('hone', host); b = PB.get(b, b) or 'Hips'
        zs = [v.co.z for v in bm.verts] if b.startswith(('spine', 'round')) and '@' not in b else []; rx, ry, _ = (math.radians(e) for e in o.get('rot', (0, 0, 0)))
        if zs:
            zs = [-math.sin(ry)*v.co.x+math.cos(ry)*(math.sin(rx)*v.co.y+math.cos(rx)*v.co.z)+(where[2] if where else 0) for v in bm.verts]      # 回したあとの高さ
            if name in dai or max(zs)-min(zs) < .3: b += f'@{(max(zs)+min(zs))/2:.3f}'      # 小さい部品と、物をのせた台は、曲げずに動かす。長いひげや着物だけが、胴と一緒に曲がる
        PB[name] = b
        if where: S[name] = dict(r=[max(abs(x), .02) for x in dep], at=where)      # あとの部品を、この上に置ける
        add(name, bm, c, where or (0, 0, 0), b, rot=tuple(o.get('rot', (0, 0, 0))), mirror=bool(o.get('pair')), grain=g, paint=c == 'ink')
    for x, z, e, face, one in eyes(D):
        R, A = S[face]['r'], S[face]['at']; h = N[face]
        if k == 'fish' and face == 'dou': t.eye(h, 0, A[2]+(z+.18)*R[2], e, y=-.61*R[1], d=(1, -.6, .05))
        else: t.eye(h, A[0]+x*R[0], A[2]+z*R[2], e, mirror=not one and abs(x) > .01, y=A[1])
    t.paint(main=[iro(c) for c in ([main]+D.get('main_too', []))], sub=[iro(c) for c in ([sub]+D.get('sub_too', []))] if sub != 'natural' else None)
    # ---- 作家性（references/sakka.md の決まりを、型ごとに当てる）
    w = lambda c: np.abs(iro(c)-color('natural')).max() < .02; key = (sub if not w(sub) else 'brown') if w(own('dou', main)) else 'natural'; key = iro(key); r = S['dou']['r']; done = set()
    if k == 'stand' and 'atama' not in N and eyes(D):      # 頭のない体は、顔に掛からないように後ろへ
        t.sakka(N['dou'], *sakka.join(FN['dou'], lambda p: p[:, 0]+.010*np.sin(p[:, 2]*12), lambda p: p[:, 2], (.2*r[2], -.3*r[2]), lambda p: p[:, 1] > .02, w=.066, key=key)); done |= {'dou'}
    elif k == 'stand':
        hara = any(p == 'dou' and q == 'hara' for p, q, *_ in D.get('moyou', [])); t.sakka(N['dou'], *sakka.join(FN['dou'], lambda p: p[:, 0]+.008*np.sin(p[:, 2]*22), lambda p: p[:, 2], (-.2*r[2],), (lambda p: (p[:, 1] < 0) & (np.abs(FN['dou'](p)-iro(own('dou', main))).max(1) > .01)) if hara else (lambda p: p[:, 1] < 0), w=.06, key=iro(sub if not w(sub) else main) if hara else key)); done |= {'dou'}
    if k == 'stand':
        for n, f in (('te', .4), ('ashi', .25)):
            if n in N: t.sakka(N[n], *sakka.leave(FN[n], sakka.end(2, -f*S[n]['r'][2], seed=4))); done |= {n}
    if k == 'quad':
        t.sakka(N['dou'], *sakka.join(FN['dou'], lambda p: p[:, 1]+.02+.008*np.sin(p[:, 2]*14), lambda p: p[:, 2], (.03,), lambda p: p[:, 0] > .03, w=.055, key=key))
        for n in ('ashi', 'ato'): t.sakka(N[n], *sakka.leave(FN[n], sakka.end(2, -.55*S['ashi']['r'][2]))); done |= {n}
        done |= {'dou'}
    if 'atama' in N: h = S['atama']['r'][2]; t.sakka(N['atama'], *sakka.join(FN['atama'], lambda p: p[:, 0]+.010*np.sin(p[:, 2]*12), lambda p: p[:, 2], (.17*h, -.38*h), lambda p: p[:, 1] > .02, w=.066, key=iro(sub if not w(sub) else 'brown') if w(own('atama', main)) else iro('natural'))); done |= {'atama'}
    if k == 'fish': LN = lambda p: p[:, 2]+.66*r[2]-sakka.wob(p[:, 1], 3, .016, 8)-sakka.wob(p[:, 0], 8, .012, 8); t.sakka(N['dou'], *sakka.join(FN['dou'], lambda p: p[:, 1]+.018+.010*np.sin(p[:, 2]*10), lambda p: p[:, 2], (.14*r[2], .54*r[2]), lambda p: p[:, 0] > .02, w=.052, line=LN, ax=1, key=key)); done |= {'dou'}
    if k == 'round':
        AZ = math.radians(210 if eyes(D) else 30); ang = lambda p: np.arctan2(p[:, 1], p[:, 0]); LN = lambda p: p[:, 2]+.63*r[2]-sakka.wob(np.cos(ang(p)), 3, .017, 3.5)-sakka.wob(np.sin(ang(p)), 8, .017, 3.5)
        t.sakka(N['dou'], *sakka.join(FN['dou'], lambda p: p[:, 0]*math.cos(AZ)+p[:, 1]*math.sin(AZ)+.012*np.sin(p[:, 2]*9), lambda p: p[:, 2], (-.28*r[2], .28*r[2]), lambda p: p[:, 0]*math.sin(AZ)-p[:, 1]*math.cos(AZ) > .05, line=LN, key=key)); done |= {'dou'}
    if k == 'car': LN = lambda p: p[:, 2]+.8*r[2]-sakka.wob(p[:, 0]+p[:, 1], 5, .014, 7); t.sakka(N['dou'], *sakka.join(FN['dou'], lambda p: p[:, 1]-.03+.005*np.sin(p[:, 2]*16), lambda p: p[:, 2], (-.35*r[2], .3*r[2]), lambda p: p[:, 0] > .6*r[0], w=.05, line=LN, key=key)); done |= {'dou'}
    pick = D.get('shiroki') or next((n for n, i, c in order if i in t.pair and n not in done and n not in ('dou',) and not w(c) and c != 'ink'), None)      # 対の部品の片方だけ。1 つしかない部品は特徴のことが多いので、自動では選ばない
    for n, i, c in order:
        if n in done or c == 'ink' or w(c): continue
        if n == pick: t.sakka(i+1 if i in t.pair and k != 'car' else i, 'natural', only=True)
        else: t.sakka(i, mark=sakka.brush())
    t.build(out, max_tris=1400, bones=k, joints={**J, **{a: tuple(b) for a, b in D.get('joints', {}).items()}}, bind=bind, hard=D.get('hard', k == 'car'), amp=D.get('amp'))

def yomu(files):
    L = []
    for f in files: x = json.load(open(f, encoding='utf-8')); L += [(f, i, d) for i, d in enumerate(x)] if isinstance(x, list) else [(f, -1, x)]
    return L
def hito(a):
    """1 体を、別の Blender で動かす"""
    f, i, D, out, step = a; env = {**os.environ, 'STEP': step, 'NORENDER': '1'}; log = open(os.path.join(out, D['id']+f'_{step}.log'), 'w')
    for c in ([os.path.join(HERE, '..', D['script']), out] if D.get('script') else [__file__, '--one', f, str(i), out], [os.path.join(HERE, '..', 'examples', 'kage_naoshi.py'), out, D['id']]):
        if subprocess.run([sys.executable, *c], env=env, stdout=log, stderr=subprocess.STDOUT).returncode: return open(log.name).read().strip().split('\n')[-1][:200]
    return ''

def main():
    if sys.argv[1:2] == ['--one']:
        f, i, out = sys.argv[2:]; x = json.load(open(f, encoding='utf-8')); return tsukuru(x if int(i) < 0 else x[int(i)], out)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('files', nargs='+'); ap.add_argument('-o', '--out', required=True); ap.add_argument('--dake', default='', help='この id だけ')
    ap.add_argument('--sakka', nargs='?', const='*'); ap.add_argument('--saigo', action='store_true'); ap.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 2)//2)); a = ap.parse_args()
    import kansa; os.makedirs(a.out, exist_ok=True); L = [x for x in yomu(a.files) if not a.dake or x[2].get('id') in a.dake.split(',')]; st = os.path.join(a.out, 'kekka.json'); K = json.load(open(st, encoding='utf-8')) if os.path.exists(st) else {}
    def run(step, L):
        ok, rows = [], []
        with cf.ThreadPoolExecutor(a.jobs) as ex: err = list(ex.map(hito, [(f, i, d, a.out, step) for f, i, d in L]))
        with cf.ProcessPoolExecutor(a.jobs) as ex: res = list(ex.map(kansa.hitotsu, [(step, a.out, d['id'], None, a.out) if not e else None for (_, _, d), e in zip(L, err)]))
        for (f, i, d), e, r in zip(L, err, res):
            if e: print(f"ボツ {d['id']}: 作れなかった（{e}）"); K[d['id']] = 'ボツ'; continue
            items, row = r; ng = [f'{n} {x}' for n, x, z, _ in items if z == '直す']; mi = [f'{n} {x}' for n, x, z, _ in items if z == '見る']
            print(('ボツ ' if ng else '残る ')+f"{d['id']} {d.get('title', '')}: 合格 {sum(q[2] == '合格' for q in items)}/{len(items)}"+(' ／ 落ちた: '+'、'.join(ng) if ng else '')+(' ／ 絵で見る: '+'、'.join(mi) if mi else '')); K[d['id']] = 'ボツ' if ng else step
            if not ng: ok.append((f, i, d)); rows.append(row)
        for (_, _, d), row in zip(ok, rows): kansa.koma(row, d, a.out, step)
        n = kansa.zenin([i for i in K if K[i] != 'ボツ'], a.out, step) if rows else 0
        if n: print(f'開く絵は 1 枚: {a.out}/ichiran_{step}.png（{n} 体。同じ出力フォルダで前に作った体も並ぶ）')
        json.dump(K, open(st, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return ok
    if a.sakka: return run('sakka', [x for x in L if (K.get(x[2]['id']) in ('tsujo', 'sakka') if a.sakka == '*' else x[2]['id'] in a.sakka.split(','))])
    todo = []
    for f, i, d in L:
        w = kiso(d)
        if w: print(f"設計を直す {d['id']}: "+'、'.join(w))
        else: todo.append((f, i, d))
    ok = run('tsujo', todo)
    if a.saigo and ok: run('sakka', ok)
if __name__ == '__main__': main()
