# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""作家性版（作家の手跡）の部品。どれも絵だけを変え、形は変えない。塗りの端や継ぎ目は、部品のローカル座標 p(N,3) を受ける関数で表す"""
import numpy as np
from potteri import _h, noise, color
def bow(u, v, w=.055, h=.075, waist=.45):
    """ちぎり（蝶形の木片）。u 横、v 縦、w 半幅"""
    a = np.abs(u)/w; return (a < 1) & (np.abs(v) < h*.62*(waist+(1-waist)*a))
def edge(d, w=.0045, k=.45):
    """線から d 離れた所の暗さ（継ぎ目の細い溝）"""
    return 1-k*np.exp(-(d/w)**2)
def wob(x, s, a=.012, f=14):
    """手で引いた線のゆれ"""
    q = np.stack([x*f, np.full(len(x), s*1.), np.zeros(len(x))], 1); return (noise(q, s)-.5)*2*a+(noise(q*2.7, s+1)-.5)*a
def brush(line=None, seed=5, ax=2, k=.085):
    """刷毛目: 太い筋。ax は筋に直交する軸。line(p)=塗りの端からの距離(+が塗った側)。端は絵の具がたまって少し濃い"""
    def f(p):
        o = [j for j in range(3) if j != ax]; q = np.stack([p[:, ax]*46, p[:, o[0]]*3.2, p[:, o[1]]*3.2], 1)
        s = (noise(q, seed)-.5)*2*k+(noise(q*np.array([2.6, 1, 1]), seed+1)-.5)*k
        if line is None: return 1+s
        d = line(p); return np.where(d > 0, 1+s-.12*np.exp(-(np.maximum(d, 0)/.012)**2), 1.)
    return f
def end(ax, at, side=1, seed=5, a=.012, f=9):
    """塗り残しの端。軸 ax（0/1/2）の座標 at より side 側を塗る。例: 足は end(2, -.02)、右へ伸びる翼の先は end(0, .30, -1)"""
    o = [j for j in range(3) if j != ax]; return lambda p: side*(p[:, ax]-at)-wob(p[:, o[0]]+p[:, o[1]], seed, a, f)
def fn(col): return col if callable(col) else (lambda p, c=color(col): np.broadcast_to(c, p.shape).copy())
def leave(col, line, ax=2, seed=5):
    """塗り残し。線の外を白木にする。(色, mark) を返す"""
    c = fn(col); return (lambda p: np.where((line(p) > 0)[:, None], c(p), color('natural'))), brush(line, seed, ax)
def join(col, s, v, at, where, w=.055, key='natural', line=None, ax=2):
    """ちぎり継ぎ。(色, mark) を返す。s(p)=継ぎ目からの横の距離、v(p)=継ぎ目に沿った位置、at=蝶を置く v のリスト、where(p)=継ぎ目を通す範囲、
    w=蝶の半幅、key=蝶の色（塗った面は白木、白木の面はサブの色）、line=塗り残しの端"""
    base = fn(col); nat = color('natural'); br = brush(line, ax=ax)
    def K(p):
        k = np.zeros(len(p), bool)
        for a in at: k |= bow(s(p), v(p)-a, w, w*1.36)
        return k & where(p)
    def c(p):
        q = base(p)
        if line: q = np.where((line(p) > 0)[:, None], q, nat)
        return np.where(K(p)[:, None], color(key), q)
    def m(p): k = K(p); return np.where(k | (np.abs(base(p)-nat).max(1) < .004), 1, br(p))*edge(np.where(where(p) & ~k, np.abs(s(p)), 1))
    return c, m
