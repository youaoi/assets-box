# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""ガチャのカプセルを開けて、光の中から景品が出る演出。光の板と、すべての動きを glb に入れる。numpy と Pillow だけで動く。
使い方: python3 source/gacha_open.py <出力フォルダ>
出る物: gacha-open-pillar（光の柱に影が立つ）・gacha-open-blade（すき間から光の刃）・gacha-open-halo（後光が先にひと回り）。
  どれも同じ部品の名前・同じ動きの名前・同じ「開く時刻」なので、glb を差し替えるだけで入れ替わる。使い方は ../GACHA_OPEN.md
単位: 画面の高さが 2.0、画面のまん中が原点、+Z が手前。光の板は、9 度見下ろすカメラの正面を向く。遠近で大きさが変わらないように、奥の板ほど大きく作ってある"""
import io
import json
import math
import os
import struct
import sys

import numpy as np
from PIL import Image

EL, FOV = 9.0, 20.0
DIST = 1 / math.tan(math.radians(FOV / 2))
FPS, LONG, SHORT, IDLE = 60, 2.30, 1.00, 10.0
T0 = 1.34                                   # 開く時刻。3 つとも同じ
R, BY, FY, BIG = .46, -.47, -.64, 1.10      # カプセルの半径、柱のときの器の高さ、景品の足元、柱のときの器の大きさ
FAR = 2.60                                  # 後光の長さ。16:9 の角まで 2.04、19.5:9 で 2.39、21:9 で 2.54
KS = .66                                    # 影のときの景品の大きさ
HID = .001                                  # 見せない物の大きさ（置いたままの姿に 0 は使えない）
KIND = ("pillar", "blade", "halo")
IRO = {"shiro": "fffdf2", "ki": "ffd93b", "kiusu": "fff0a6"}
MARU = {"ao": ("2a94e0", "a0cff3"), "mura": ("7a62d6", "c4b9ee"), "mido": ("2fb98a", "a3dfcb")}     # 後ろの丸と、その薄い色。寒い色だけにして、木の色を浮かせる
FOR = {"ao": "ao", "aka": "ao", "ki": "mura", "pin": "mura", "mura": "mura", "mido": "mido", "daidai": "mido"}   # カプセルの色 → 丸の色
SW = ["shiro", "ki", "kiusu", "maru", "maruusu"]                    # 色の絵の並び（左から）

# ---- 時間の道具 ----
seg = lambda t, a, b: min(max((t - a) / (b - a), 0.), 1.)           # noqa: E731
out = lambda x, p=3: 1 - (1 - x) ** p                               # noqa: E731
io_ = lambda x: x * x * (3 - 2 * x)                                 # noqa: E731
sq = lambda x: x * x                                                # noqa: E731


def back(x, s=1.9):
    x -= 1
    return 1 + x * x * ((s + 1) * x + s)


def key(t, *ks):
    """(時刻, 値[, つなぎ]) を順につなぐ"""
    if t <= ks[0][0]:
        return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            return a[1] + (b[1] - a[1]) * (b[2] if len(b) > 2 else lambda x: x)((t - a[0]) / (b[0] - a[0]))
    return ks[-1][1]


# ---- 形（板はどれも XY の平面。色は SW の名前） ----
def fan(P, c):
    return [(P[0], P[i], P[i + 1], c) for i in range(1, len(P) - 1)]


def disc(r, c, z=0., n=56, ry=None):
    return fan([(r * math.cos(a), (ry or r) * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)], c)


def ring(r0, r1, c, n=56):
    q = [[(r * math.cos(a), r * math.sin(a), 0.) for r in (r0, r1)] for a in np.linspace(0, 2 * math.pi, n + 1)]
    return [t for a, b in zip(q, q[1:]) for t in fan([a[0], a[1], b[1], b[0]], c)]


def ray(w, r0, r1, c, a=0., tip=False, z=0.):
    """中心から外へのびる光の筋。w は角の幅（度）。tip は先のとがった刃"""
    k, u = math.tan(math.radians(w / 2)), math.radians(a)
    m = r0 + (r1 - r0) * .42
    P = [(r0, -r0 * k), (m, -m * k), (r1, 0), (m, m * k), (r0, r0 * k)] if tip else [(r0, -r0 * k), (r1, -r1 * k), (r1, r1 * k), (r0, r0 * k)]
    return fan([(x * math.cos(u) - y * math.sin(u), x * math.sin(u) + y * math.cos(u), z) for x, y in P], c)


def star(r, c):
    P = [((r if i % 2 == 0 else r * .2) * math.cos(math.pi / 4 * i), (r if i % 2 == 0 else r * .2) * math.sin(math.pi / 4 * i), 0.) for i in range(8)]
    return [((0., 0., 0.), P[i], P[(i + 1) % 8], c) for i in range(8)]


def flat(P, c):
    return fan([(x, y, 0.) for x, y in P], c)


def ball(r, c, n=20):
    t, a = np.linspace(0, math.pi, n // 2 + 1), np.linspace(0, 2 * math.pi, n + 1)
    p = [[(r * math.sin(u) * math.cos(v), r * math.cos(u), r * math.sin(u) * math.sin(v)) for v in a] for u in t]
    return [(*q, c) for i in range(len(t) - 1) for k in range(n) for q in ((p[i][k], p[i][k + 1], p[i + 1][k + 1]), (p[i][k], p[i + 1][k + 1], p[i + 1][k]))
            if len({tuple(np.round(x, 7)) for x in q}) == 3]


STARS = {k: [(x + g.uniform(-.07, .07), y + g.uniform(-.06, .06), g.uniform(.7, 1.25)) for x, y in ((-.86, .52), (.80, .66), (1.34, .12), (-1.38, -.10), (.92, -.50), (-.84, -.66), (1.46, .74), (-1.50, .76), (-1.44, -.78), (1.52, -.72))] for k, g in ((k, np.random.default_rng(i + 1)) for i, k in enumerate(KIND))}
BLADES = [(0, 10, 1.30), (180, 10, 1.45), (12, 6, .95), (191, 6, 1.0), (-12, 6, 1.05), (168, 6, .92), (23, 8, 1.25), (203, 8, 1.2), (-23, 8, 1.1), (157, 8, 1.3), (35, 6, .95), (215, 6, .9), (-35, 6, 1.0), (145, 6, 1.0), (46, 5, 1.2), (226, 5, 1.25)]
B = .475                                     # 柱の下の幅の半分


def parts(kind):
    """[(名前, 親, 奥行き z, 三角形)]。Light の子は板。奥の板ほど大きくする"""
    P = [("Light", None, 0, None), ("Halo", "Light", 0, None)]
    if kind == "blade":
        P.append(("Rays", "Halo", -.84, [t for i in range(24) for t in ray([9, 7, 7, 6][i % 4], .2, [FAR, 1.45, FAR, 1.15][i % 4], ["shiro", "ki", "kiusu", "shiro"][i % 4], i * 15, i % 4 in (1, 3), -.002 * (i % 4))]))
    else:
        P += [(f"Ray{i + 1:02d}", "Halo", -.84 - .003 * (i % 2), ray(15.6 if kind == "pillar" else 15, .15 if kind == "pillar" else .3, FAR, "shiro" if i % 2 == 0 else "ki")) for i in range(12)]
    if kind == "halo":
        P.append(("Spikes", "Light", -.83, [t for i in range(24) for t in ray(8, .56, .88, "maruusu", (i + .5) * 15, True)]))
    P += [("Pop", "Light", -.82, disc(1, "shiro")), ("Ring", "Light", -.81, ring(.9, 1, "shiro")),
          ("Disc", "Light", -.80, disc(.70, "shiro") + disc(.65, "maru", .02)), ("Podium", "Light", -.42, disc(.64, "shiro", ry=.105) + disc(.565, "ki", .01, ry=.083))]
    P += [(f"Star{i + 1}", "Light", .55, star(.15 * s, "shiro" if i % 2 else "ki")) for i, (_, _, s) in enumerate(STARS[kind])]
    if kind == "pillar":
        P += [("Slit", "Light", -.30, [t for a, w, l in ((8, 5, 1), (172, 5, 1), (24, 3, .85), (156, 3, .85), (-6, 3, .88), (186, 3, .88)) for t in ray(w, .24, 1.15 * l, "shiro" if w > 4 else "ki", a, True)]),
              ("BeamEdge", "Light", -.62, flat([(-B, 0), (B, 0), (B * 1.32, 1), (-B * 1.32, 1)], "ki")),
              ("Beam", "Light", -.61, flat([(-B * .82, 0), (B * .82, 0), (B * 1.32 * .82, 1), (-B * 1.32 * .82, 1)], "shiro"))]
        P += [(f"Streak{i + 1}", "Light", -.60, flat([(-.013, 0), (.013, 0), (.013, 1), (-.013, 1)], "ki")) for i in range(5)]
    if kind == "blade":
        P.append(("Seam", "Light", 0, None))
        P += [(f"Blade{n + 1}", "Seam", -.12 - .01 * n, [t for i, (a, w, l) in enumerate(BLADES[f:e], f) for t in ray(w, .22, .24 + .72 * l * (1.55 if i < 6 else 1.3 if i < 10 else 1), "shiro" if i % 3 != 1 else "ki", a, True)]) for n, (f, e) in enumerate(((0, 6), (6, 10), (10, 16)))]
        P.append(("Line", "Seam", -.10, ray(2.2, .2, .86, "shiro", 0, True) + ray(2.2, .2, .86, "shiro", 180, True)))
    P += [("LowerSlot", None, 0, None), ("UpperSlot", None, 0, None), ("PrizeSlot", None, 0, None)]
    if kind == "pillar":                    # 器の中の光。カプセルの単位（m）
        P.append(("Glow", "LowerSlot", 0, [tuple((x, -.0012, y) for x, y, _ in t[:3]) + (t[3],) for t in disc(.0338, "shiro", n=40)]))
    if kind == "blade":
        P.append(("Glow", "LowerSlot", 0, ball(.0325, "shiro")))
    return P


# ---- 時間割 ----
def quat(x=0., y=0., z=0.):
    """度。y（向き）→ x（前後）→ z（傾き）の順にかける"""
    q = np.array([0., 0, 0, 1])
    for a, v in ((z, (0, 0, 1)), (x, (1, 0, 0)), (y, (0, 1, 0))):
        s, c = math.sin(math.radians(a) / 2), math.cos(math.radians(a) / 2)
        p = np.array([v[0] * s, v[1] * s, v[2] * s, c])
        q = np.array([q[3] * p[0] + q[0] * p[3] + q[1] * p[2] - q[2] * p[1], q[3] * p[1] - q[0] * p[2] + q[1] * p[3] + q[2] * p[0], q[3] * p[2] + q[0] * p[1] - q[1] * p[0] + q[2] * p[3], q[3] * p[3] - q[0] * p[0] - q[1] * p[1] - q[2] * p[2]])
    return q


def spin_of(kind):
    return {"pillar": 6, "blade": 6, "halo": -6}[kind]              # 後光の回る速さ（度/秒）。10 秒で 60 度＝同じ絵に戻る


def pose(kind, t, sg=1):
    """時刻 t の、部品ごとの (位置, 向き, 大きさ)。位置の x・y は画面の長さ。sg=-1 は左右を入れ替えた b の動き"""
    o = {}

    def put(n, x=0., y=0., s=1., r=None, sy=None, sz=1., z=0.):
        o[n] = ((x, y, z), quat() if r is None else r, (max(s, HID), max(s if sy is None else sy, HID), sz))
    d = t - T0
    # 入り: 下から手前へ飛び込み、1 回つぶれて止まる
    y0 = key(t, (0, -.9), (.16, .10, lambda x: out(x, 2)), (.24, 0, io_))
    s0 = key(t, (0, .35), (.18, 1, lambda x: out(x, 2))) * R
    q0 = key(t, (.18, 1), (.23, .90), (.30, 1.04), (.36, 1))

    def half(n, x, y, z, r, s, q=1.):                               # カプセルの片方。q はつぶれ
        k = s / .036
        o[n] = ((x, y, z), r, (k / math.sqrt(q), k * q, k / math.sqrt(q)))
    gone = lambda n: half(n, 0, 0, -3, quat(), .036 * .04)          # noqa: E731  画面の外へ出たあと。後ろの丸のかげに小さく置く
    o["Light"] = ((0, 0, 0), quat(x=-EL), (1, 1, 1))
    put("Halo", r=quat(z=sg * spin_of(kind) * max(d, 0)))
    # 開いたあと。3 つとも同じ
    k = back(seg(t, T0 + .05, T0 + .17), 1.4) if d > .05 else 0
    put("Disc", s=k)
    u, v = seg(t, T0, T0 + .10), seg(t, T0 + .10, T0 + .17)
    put("Pop", s=0 if d < 0 or v >= 1 else .30 + .27 * out(u) + .12 * v)
    v = seg(t, T0 + .10, T0 + .36)
    put("Ring", s=0 if v <= 0 or v >= 1 else .66 + 1.9 * out(v, 2))
    put("Podium", y=FY + .005, s=back(seg(t, T0 + .20, T0 + .42)) if d > .20 else 0)
    for i, (x, y, _) in enumerate(STARS[kind]):
        u = seg(t, T0 + .40 + .04 * i, T0 + .40 + .04 * i + .30)
        put(f"Star{i + 1}", x=sg * x, y=y, s=back(u, 2.4) * key(t, (T0 + .8, 1), (LONG, .7 if i % 2 else .45, io_)) if u > 0 else 0)
    # 景品
    s = key(t, (T0, .28), (T0 + .16, 1.13, lambda x: out(x, 2)), (T0 + .27, .97, io_), (T0 + .36, 1, io_))
    y = FY + key(t, (T0, .42), (T0 + .14, .20, lambda x: out(x, 2)), (T0 + .27, 0, sq))
    q = key(t, (T0, 1.25), (T0 + .16, 1.08), (T0 + .27, .90), (T0 + .36, 1.04), (T0 + .44, 1))
    yaw = -150 * sg * (1 - out(seg(t, T0, T0 + .34))) if kind == "halo" else 0
    if kind == "pillar":
        T1, T2, T3, T4 = .40, .62, .72, 1.16                        # すき間・ふたが飛ぶ・影が出始める・影が立つ
        cy = y0 + key(t, (.30, 0), (T2, BY, io_))
        big = key(t, (T1, 1), (T3, BIG, io_))
        h = key(t, (T1, 0), (T1 + .05, 17), (T1 + .12, 12), (T2, 14), (T2 + .05, 20))
        kick = key(t, (T2, 1), (T2 + .06, .90), (T2 + .14, 1.05), (T2 + .22, 1), (T0, 1), (T0 + .07, .84), (T0 + .16, 1.06), (T0 + .24, 1))
        f = seg(t, T2, T2 + .26)
        up = 3.4 * f ** 1.35
        S = s0 * big
        fall = seg(t, T0 + .11, T0 + .38)                           # 器: 景品が跳んだ勢いで沈み、もどってから、傾いて下へ抜ける
        cy2 = cy + key(t, (T0, 0), (T0 + .07, -.09, lambda x: out(x, 2)), (T0 + .15, .02, io_)) - 1.5 * fall ** 1.8
        half("LowerSlot", sg * .30 * fall, cy2, -.60 * min(1, fall * 4), quat(x=25 * fall, z=-sg * 48 * fall), S, q0 * kick) if fall < 1 else gone("LowerSlot")
        half("UpperSlot", 0, cy + up, -S * q0 ** -.5, quat(x=-h - 60 * f, y=9 * (1 - f), z=sg * 25 * f), S, q0 * kick) if f < 1 else gone("UpperSlot")
        o["Glow"] = ((0, 0, 0), quat(), (1, 1, 1))                  # 閉じている間は、ふたに隠れて見えない
        put("Slit", y=cy, s=back(seg(t, T1, T1 + .08)) * key(t, (T2 - .06, 1), (T2 + .02, .4)) * big if T1 < t < T2 + .03 else 0)
        base, H = BY, key(t, (T2 + .03, 0), (T2 + .14, 2.5, lambda x: out(x, 2)))
        on = T2 + .03 < t < T0
        for n in ("Beam", "BeamEdge"):
            put(n, y=base, s=1 if on else 0, sy=H if on else 0)
        for i, (x, at, w, l) in enumerate(((-.26, .70, 2.6, .5), (.22, .78, 3.1, .42), (-.09, .90, 2.9, .36), (.13, .99, 2.4, .55), (-.2, 1.10, 2.8, .45))):
            a, b = base + max(0, (t - at) * w - l), base + min((t - at) * w, 2.4)
            put(f"Streak{i + 1}", x=sg * x, y=a if on and b > a else 0, s=1 if on and b > a else 0, sy=b - a if on and b > a else 0)
        for i in range(12):                                         # 柱が、上から左右へ順に扇のように開いて、後光になる。1 本が回るのは、隣までの半分ほど（同じ所を何本も通ると、ちらつく）
            n = i if i <= 6 else i - 12
            at = T0 + (.035 * (abs(n) - 2) if abs(n) > 2 else -.04)    # 上の 5 本は、開いた瞬間からある
            w = seg(t, at, at + .07)
            put(f"Ray{i + 1:02d}", s=1 if d >= 0 and w > 0 else 0, sy=.45 + .55 * out(w) if d >= 0 and w > 0 else 0, r=quat(z=90 + n * 30 - math.copysign(18, n) * (n != 0) * (1 - out(w))))
        if d < 0:
            u = key(t, (T3, 0), (T4, 1, lambda x: out(x, 2.4)))
            y, s, q, yaw = BY - .84 + (FY + .32 - BY + .84) * u, KS if t > T3 else HID, 1, 70 * sg * (1 - u)
        else:
            s = key(t, (T0, KS), (T0 + .05, KS * .92), (T0 + .17, 1.09, lambda x: out(x, 2)), (T0 + .28, 1, io_))
            y = FY + key(t, (T0, .32), (T0 + .11, .35), (T0 + .27, 0, sq))
            q, yaw = key(t, (T0, 1), (T0 + .05, .92), (T0 + .15, 1.07), (T0 + .27, .91), (T0 + .37, 1.03), (T0 + .44, 1)), 0
    else:
        go, fall = out(seg(t, T0, T0 + .46), 2), max(d - .12, 0) ** 2
    if kind == "blade":
        T1, T2, T3, TB, TL = .40, .68, .96, 1.14, -17 * sg          # 1・2・3 回目の光、光が引く、傾き
        gap = key(t, (T1, 0), (T1 + .05, .05), (T2, .05), (T2 + .05, .11), (T3, .11), (T3 + .05, .19), (TB, .19), (TB + .07, .06, io_), (T0, .06))
        jolt = sum(math.exp(-(t - T) * 16) * math.sin((t - T) * 62) * a for T, a in ((T1, 4), (T2, -6), (T3, 8)) if T < t < TB)
        tl = math.radians(TL + jolt)
        ux, uy = -math.sin(tl), math.cos(tl)
        if d < 0:
            gl, gu = gap * s0 * .9, gap * s0 * 1.1
            half("LowerSlot", -ux * gl, y0 - uy * gl, 0, quat(z=TL + jolt), s0, q0)
            half("UpperSlot", ux * gu, y0 + uy * gu, -s0 / math.sqrt(q0), quat(z=TL + jolt), s0, q0)
        elif go < 1:
            half("LowerSlot", -ux * (.2 + 1.35 * go) + sg * .40 * go, -uy * (.2 + 1.35 * go) - 1.1 * fall, .1, quat(x=35 * go, z=TL + sg * 170 * go), R)
            half("UpperSlot", ux * (.2 + 1.9 * go) - sg * .45 * go, uy * (.2 + 1.9 * go) + 1.5 * d * d, .1 - R, quat(x=-40 * go, z=TL + sg * 230 * go), R)
        else:
            gone("LowerSlot"), gone("UpperSlot")
        o["Glow"] = ((0, gap * .036 * .95, 0), quat(), (1,) * 3 if d < 0 else (.05,) * 3)
        put("Seam", y=y0, r=quat(z=TL + jolt))
        keep = key(t, (TB, 1), (TB + .10, .50, io_), (T0, .46))
        for i, b in enumerate((T1, T2, T3)):
            put(f"Blade{i + 1}", s=back(seg(t, b, b + .09)) * keep * (.80 + .10 * (t > T2) + .10 * (t > T3)) if b < t < T0 else 0)
        put("Line", s=out(seg(t, TB, TB + .08)) if TB < t < T0 else 0)
        put("Rays", s=back(seg(t, T0 + .02, T0 + .20), 1.2) if d > .02 else 0)
    if kind == "halo":
        TA, TS = .28, 1.10                                          # 1 本目・輪が閉じる
        w = 1 - io_(seg(t, TS - .14, TS))
        st = key(t, (TS, 1), (TS + .05, .88), (TS + .11, 1.05), (T0 - .04, .93), (T0, .90)) * q0
        yy, ax = y0 + .03 * math.sin(t * 6) * w, sg * 24 * seg(t, .20, .45) * w
        turn = sg * key(t, (.24, 0), (TS, 720, lambda x: x ** 1.7))
        a, b = math.radians(ax), math.radians(turn)                 # 傾けた軸を、縦の軸のまわりに回す。ふちが波打って見える
        qz, qy = np.array([0, 0, math.sin(a / 2), math.cos(a / 2)]), np.array([0, math.sin(b / 2), 0, math.cos(b / 2)])
        rq = np.array([qy[1] * qz[2], qy[1] * qz[3], qy[3] * qz[2], qy[3] * qz[3]])
        if d < 0:
            back_ = np.array([math.sin(b) * 0 - math.sin(b), 0., -math.cos(b)])     # ふたの原点（奥のふち）
            back_ = np.array([-math.sin(b), 0., -math.cos(b)]) * s0 / math.sqrt(st)
            half("LowerSlot", 0, yy, 0, rq, s0, st)
            half("UpperSlot", back_[0], yy, back_[2], rq, s0, st)
        elif go < 1:
            half("LowerSlot", sg * 1.5 * go, -.1 + .35 * go - 2.2 * fall, .15, quat(x=20 * go, z=-sg * 200 * go), R)
            half("UpperSlot", -sg * 1.5 * go, .1 + .75 * go - 2.2 * fall, .15 - R * (1 - go), quat(x=-30 * go, z=sg * 150 * go), R)
        else:
            gone("LowerSlot"), gone("UpperSlot")
        for i in range(12):
            b = TA + (TS - TA) * (i / 11) ** .62
            a = math.radians(90 - i * 30)                          # 横長の画面に合わせて、横の筋ほど長くのばす
            full = 1 / math.hypot(math.cos(a) / 1.76, math.sin(a) / 1.10) / FAR
            L = full * (.55 + .45 * back(seg(t, b, b + .09), 2.6)) * key(t, (TS, 1), (TS + .12, .82, io_)) if t > b else 0
            L = L if d < 0 else full * .82 + (1 - full * .82) * out(seg(t, T0, T0 + .16))
            put(f"Ray{i + 1:02d}", s=L, r=quat(z=90 - sg * i * 30))
        put("Spikes", s=k, r=quat(z=sg * 9 * max(d, 0)))
    n = quat(y=yaw)
    o["PrizeSlot"] = ((0, y, 0), n, (s / math.sqrt(q), s * q, s / math.sqrt(q)) if d >= 0 or kind == "pillar" else (HID,) * 3)
    return o


WARP = {"pillar": ((0, .56), (.10, .72), (.38, 1.16), (.46, T0), (SHORT, 2.10)), "blade": ((0, .90), (.28, 1.14), (.46, T0), (SHORT, 2.10)), "halo": ((0, .60), (.32, 1.10), (.46, T0), (SHORT, 2.10))}


def clips(kind):
    """{名前: (長さ, 時刻 → 姿勢)}"""
    end = {s: pose(kind, LONG, s) for s in (1, -1)}

    def idle(s):
        def f(t):
            o = {}
            for n, (p, q, k) in end[s].items():
                if n in ("Halo", "Spikes"):
                    w = {"Halo": spin_of(kind), "Spikes": 9}[n]
                    q = quat(z=s * (w * (LONG - T0) + (60 if w > 0 else -60) * t / IDLE if n == "Halo" else w * (LONG - T0) + 90 * t / IDLE))
                if n.startswith("Star"):                            # 1 つずつ、ゆっくりきらめく
                    i = int(n[4:]) - 1
                    u = ((t / IDLE * 2 + i * .3) % 1)
                    k = (max(k[0] * (1 + .9 * math.exp(-((u - .5) / .06) ** 2)), HID),) * 2 + (1,)
                o[n] = (p, q, k)
            return o
        return f
    C = {"open": (LONG, lambda t: pose(kind, t)), "open_b": (LONG, lambda t: pose(kind, t, -1)), "short": (SHORT, lambda t: pose(kind, key(t, *WARP[kind])) if t < SHORT else end[1]),
         "idle": (IDLE, idle(1)), "idle_b": (IDLE, idle(-1))}
    return C


def thin(T, V, tol):
    """直線でつないでも tol より外れない、少ない時刻だけを残す"""
    keep, i, n = [0], 0, len(T) - 1
    while i < n:
        j = i + 1
        while j < n:
            k = np.arange(i + 1, j + 1)
            w = ((T[k] - T[i]) / (T[j + 1] - T[i]))[:, None]
            if np.abs(V[i] * (1 - w) + V[j + 1] * w - V[k]).max() > tol:
                break
            j += 1
        keep.append(j)
        i = j
    return keep


# ---- 書き出し ----
def png(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()


def palette(maru):
    c = {**IRO, "maru": MARU[maru][0], "maruusu": MARU[maru][1]}
    im = Image.new("RGB", (256, 256), "#" + c["shiro"])
    for i, n in enumerate(SW):
        im.paste("#" + c[n], (i * 48, 0, i * 48 + 48, 256))
    return im


def write(kind, dst):
    P, name = parts(kind), f"gacha-open-{kind}"
    end = pose(kind, LONG)
    body, views, acc, meshes, nodes = bytearray(), [], [], [], []

    def view(data):
        body.extend(b"\0" * (-len(body) % 4))
        views.append({"buffer": 0, "byteOffset": len(body), "byteLength": len(data)})
        body.extend(data)
        return len(views) - 1

    def access(a, kind_, comp=5126, box=False):
        a = np.asarray(a)
        acc.append({"bufferView": view(a.astype({5126: "<f4", 5123: "<u2"}[comp]).tobytes()), "componentType": comp, "count": len(a), "type": kind_,
                    **({"min": np.atleast_1d(a.astype("f4").min(0)).tolist(), "max": np.atleast_1d(a.astype("f4").max(0)).tolist()} if box else {})})
        return len(acc) - 1
    far = lambda z: (DIST - z) / DIST                               # noqa: E731
    zs, tri = {}, 0
    for n, parent, z, T in P:
        zs[n] = (z, far(z) if parent in ("Light", "Halo", "Seam") else 1.)
        node = {"name": n}
        if T:
            tri += len(T)
            k = zs[n][1]
            pos = np.array([v for t in T for v in t[:3]], float) * [k, k, 1]
            e1, e2 = pos[1::3] - pos[::3], pos[2::3] - pos[::3]
            nor = np.repeat(np.cross(e1, e2), 3, 0)
            nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-12)
            uv = np.array([((SW.index(t[3]) * 48 + 24) / 256, .5) for t in T for _ in range(3)])
            row = np.concatenate([np.round(pos, 6), np.round(nor, 4), uv], 1)
            uq, inv = np.unique(row, axis=0, return_inverse=True)
            meshes.append({"name": n, "primitives": [{"attributes": {"POSITION": access(uq[:, :3], "VEC3", box=True), "NORMAL": access(uq[:, 3:6], "VEC3"), "TEXCOORD_0": access(uq[:, 6:], "VEC2")}, "indices": access(inv.ravel(), "SCALAR", 5123), "material": 0}]})
            node["mesh"] = len(meshes) - 1
        nodes.append(node)
    at = {n[0]: i for i, n in enumerate(P)}

    def place(n, v):
        (x, y, z), q, s = v
        dz, k = zs[n]
        return [x * k, y * k, z + dz], [float(a) for a in q], list(s)
    for i, (n, parent, _, _) in enumerate(P):
        t, r, s = place(n, end[n])
        nodes[i].update(translation=[round(a, 6) for a in t], rotation=[round(a, 7) for a in r], scale=[round(a, 6) for a in s])
        if parent:
            nodes[at[parent]].setdefault("children", []).append(i)
    anims = []
    for cn, (long, f) in clips(kind).items():
        T = np.arange(round(long * FPS) + 1) / FPS
        F = [f(min(t, long)) for t in T]
        sam, ch = [], []
        for n, *_ in P:
            v = [place(n, q[n]) for q in F]
            for path, c, tol in (("translation", 0, .0012), ("rotation", 1, .0008), ("scale", 2, .0015)):
                V = np.array([x[c] for x in v])
                if path == "rotation":
                    for i in range(1, len(V)):
                        if V[i] @ V[i - 1] < 0:
                            V[i] = -V[i]
                if path == "scale" and "Slot" in n and n != "PrizeSlot":
                    tol = .02                                       # カプセルは、もとが 0.036 m
                if np.abs(V - np.array([nodes[at[n]][path]])).max() < 1e-5:
                    continue
                k = thin(T, V, tol)
                sam.append({"input": access(T[k], "SCALAR", box=True), "output": access(V[k], "VEC4" if path == "rotation" else "VEC3"), "interpolation": "LINEAR"})
                ch.append({"sampler": len(sam) - 1, "target": {"node": at[n], "path": path}})
        # 長さをそろえる（最後まで動かない物しかないと、短くなる）
        if max(acc[s["input"]]["max"][0] for s in sam) < long - 1e-6:
            sam.append({"input": access(np.array([0, long]), "SCALAR", box=True), "output": access(np.array([nodes[at["Light"]]["scale"]] * 2), "VEC3"), "interpolation": "LINEAR"})
            ch.append({"sampler": len(sam) - 1, "target": {"node": at["Light"], "path": "scale"}})
        anims.append({"name": cn, "samplers": sam, "channels": ch})
    base = {"pillar": "ao", "blade": "ao", "halo": "ao"}[kind]
    img = [("albedo", png(palette(base))), ("ao-roughness-metallic", png(Image.new("RGB", (256, 256), (255, 255, 0))))]
    j = {"asset": {"version": "2.0", "generator": "aboxx-props/source/gacha_open.py"}, "scene": 0, "scenes": [{"nodes": [at[n] for n, p, *_ in P if not p]}], "nodes": nodes, "meshes": meshes,
         "materials": [{"name": name, "doubleSided": True, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}, "occlusionTexture": {"index": 1}}],
         "textures": [{"source": 0}, {"source": 1}], "images": [{"name": n, "mimeType": "image/png", "bufferView": view(d)} for n, d in img], "animations": anims, "accessors": acc, "bufferViews": views}
    body.extend(b"\0" * (-len(body) % 4))
    j["buffers"] = [{"byteLength": len(body)}]
    t = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    d = os.path.join(dst, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name + ".glb"), "wb") as f:
        f.write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(t) + len(body), len(t), 0x4E4F534A) + t + struct.pack("<II", len(body), 0x004E4942) + bytes(body))
    for m in MARU:
        with open(os.path.join(d, f"{name}-{m}_albedo.png"), "wb") as f:
            f.write(png(palette(m)))
    with open(os.path.join(d, name + "_timing.json"), "w", encoding="utf-8") as f:
        json.dump(timing(kind), f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("GACHA_OPEN", name, "三角形", tri, "部品", sum(1 for p in P if p[3]), "glb", round((28 + len(t) + len(body)) / 1024), "KB", {a["name"]: len(a["channels"]) for a in anims})


def unwarp(kind, t):
    return round(key(t, *[(b, a) for a, b in WARP[kind]]), 3)


def timing(kind):
    """glb に入れられない物（暗幕、景品の色の付き方、音の時刻）。どれも秒"""
    up = {"pillar": [("すき間が開く", .40), ("ふたが飛ぶ", .62), ("影が立つ", 1.16)], "blade": [("1 回目の光", .40), ("2 回目の光", .68), ("3 回目の光", .96), ("光が引く", 1.14)], "halo": [("1 本目の光", .28), ("輪が閉じる", 1.10)]}[kind]
    marks = [("止まる", .18)] + up + [("開く", T0), ("着地", T0 + .27), ("きらめき", T0 + .48)]
    wipe = [T0 + .04, T0 + .24] if kind == "pillar" else [T0 + .15, T0 + .36]
    look = lambda f: {"shadow": [f(.72), f(T0)] if kind == "pillar" else None, "light": [f(T0), f(wipe[0])], "wipe": [f(wipe[0]), f(wipe[1])], "joy": f(T0 + .40), "tap": f(T0 + .27)}  # noqa: E731
    same = lambda t: round(t, 3)                                    # noqa: E731
    return {"kind": kind, "mirror": {"open": "open_b", "idle": "idle_b"}, "open": {"length": LONG, "curtain": [[0, 0], [.24, .62], [round(T0 - .02, 3), .62], [round(T0 + .06, 3), .74]], "look": look(same), "marks": [[n, same(t)] for n, t in marks]},
            "short": {"length": SHORT, "curtain": [[0, 0], [.12, .62], [.46, .74]], "look": look(lambda t: unwarp(kind, t)), "marks": [[n, unwarp(kind, t)] for n, t in marks if t >= WARP[kind][0][1]]},
            "idle": {"length": IDLE, "loop": True},
            "camera": {"fov": FOV, "distance": round(DIST, 4), "look_down": EL, "screen_height": 2.0},
            "curtain_color": "17133a", "prize": {"max_height": 1.26, "max_width": 1.44, "max_box": 1.18, "max_depth": 1.56, "turn": 30, "turn_if_depth_over": 1.35, "outline": .020, "outline_color": IRO["shiro"], "shadow_color": "1b1740", "shadow_rim": "4a3f9e", "light_color": "ffe45c", "shadow_floor_y": round(BY + .0, 3),
                                                 "wipe_dir": [0, 1] if kind == "pillar" else [.41, .91], "wipe_from": .85, "wipe_to": -.85},
            "disc_of_capsule": FOR}


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for k in KIND:
        write(k, sys.argv[1])
