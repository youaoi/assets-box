# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""CPU ロボットの強さ4種類（簡単、普通、強い、最強）。形と UV は cpu_robot と同じで、絵だけが違う。
python cpu_robot_tsuyosa.py <出力フォルダ> kantan|futsuu|tsuyoi|saikyou"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lite import *
import sakka
MAIN, SUB, WOOD, INK = color('blue'), np.array((84, 80, 82))/255, color('natural'), color('ink')
rr = lambda x, z, w, h, r: np.hypot(np.maximum(np.abs(x)-w/2+r, 0), np.maximum(np.abs(z)-h/2+r, 0))+np.minimum(np.maximum(np.abs(x)-w/2+r, np.abs(z)-h/2+r), 0) < r       # 角丸の四角の中か
def paint(p, base, *layers):
    c = np.broadcast_to(base, p.shape).copy()
    for m, q in layers: c[m] = q
    return c
wide = lambda sz, k: (lambda p: p*np.array((1-k*p[2]/sz*2, 1-k*p[2]/sz*2, 1)))      # 下ほど広い（ぽってりレベル2ほど）
LV = sys.argv[2]; NO = ('kantan', 'futsuu', 'tsuyoi', 'saikyou').index(LV)
t = Lite('cpu_robot_'+LV)
# 頭: 見下ろしても顔が見えるよう、顔の面を上へ寝かせる
HX, HY, HZ, LEAN = .66, .46, .40, .15
def lean(p):
    if p[1] < 0: p[1] += LEAN*(p[2]/HZ+.5)
    return p
def line(x, z, a, b, w):      # a から b への太さ w の丸い線
    a, b = np.array(a), np.array(b); d = b-a; q = np.stack([x, z], 1)-a; u = np.clip(q @ d/(d @ d), 0, 1); return np.hypot(*(q-u[:, None]*d).T) < w/2
def arc(x, z, cx, cz, r, w, lo, hi):      # 円弧（度。0 が右、90 が上）
    g = np.degrees(np.arctan2(z-cz, x-cx)); return (np.abs(np.hypot(x-cx, z-cz)-r) < w/2) & (((g-lo) % 360) < hi-lo)
def head(p):
    f = p[:, 1] < -HY/2+.002; x, z = p[:, 0], p[:, 2]+.005; a = np.abs(x); top = p[:, 2] > HZ/2-.002; ch = ~f & ~top & (p[:, 1] < -HY/2+.0501) & (p[:, 2] > HZ/2-.0501) & (a < HX/2-.05)
    L = [(f & rr(x, z, .54, .295, .075), INK if NO == 3 else WOOD)]
    if NO == 0:      # まんまるの目、にっこり口、ほっぺ
        L += [(f & ((np.hypot(a-.14, z-.035) < .062) | arc(x, z, 0, -.028, .062, .032, 195, 345)), INK), (f & (np.hypot((a-.213)/1.25, z+.062) < .03), MAIN)]
    if NO == 1:      # 落ち着いた顔
        L += [(f & ((np.hypot(a-.125, z-.03) < .047) | rr(x, z+.082, .15, .034, .017)), INK)]
    if NO == 2:      # つり上がった太い眉、上を切った目、への字に近い一文字の口、額の帯
        L += [(f & (((np.hypot(a-.13, z-.005) < .058) & (z < .005+.42*(a-.13)+.012)) | line(a, z, (.055, .042), (.215, .11), .044) | rr(x, z+.098, .20, .036, .01)), INK), (ch | (top & (p[:, 1] < -.10)), SUB)]
    if NO == 3:      # 目のない黒い顔に、不敵な笑み。額に王冠
        m = arc(x, z, -.01, .125, .20, .04, 225, 318) | line(x, z, (.139, -.009), (.185, -.004), .04)
        q = (p[:, 1]+HY/2-.05)/(HY-.10); u = np.abs(((x/.112+.5) % 1)-.5)*2      # 王冠: 帯と5つの山。q は頭の上の前から後ろ
        L += [(f & m, WOOD), (ch | (top & (a < .28) & (q < .20+.52*(1-u))), WOOD), (ch & (np.abs(x/.112-np.round(x/.112)) < .13) & (np.abs(p[:, 2]-HZ/2+.025) < .013), INK)]
    return paint(p, MAIN, *L)
t.add(box(HX, HY, HZ, .05, lean, drop=('z-',)), head, (0, .05, .69), grain='x', dens={'y-': 1.5, 'z+': 1.1, 'y+': .8, 'x-': .7, 'x+': .7}, 
      sakka=(None, sakka.brush()) if NO == 3 else sakka.join(head, lambda p: p[:, 0]-.185+sakka.wob(p[:, 1], 3, .006), lambda p: p[:, 1], (.03,), lambda p: p[:, 2] > HZ/2-.002, w=.052), bevel=((HX, HY, HZ), .05))
# 胴: 頭より厚く
BX, BY, BZ = .56, .52, .36
def body(p):
    f = p[:, 1] < -BY/2+.002; x, z = p[:, 0], p[:, 2]
    L = [(f & rr(x, z, .44, .22, .05), WOOD)]
    for i in range(4):      # アンテナマーク。立っている棒の数が強さ。残りは低い点だけ
        t = .07+i*.036 if i <= NO else .022; L.append((f & rr(x-(i-1.5)*.088, z+.089-t/2, .06, t, .008), SUB))
    return paint(p, MAIN, *L)
t.add(box(BX, BY, BZ, .05, wide(BZ, .05)), body, (0, .03, .325), grain='x', dens={'y-': 1.2, 'z+': .7, 'y+': .8, 'x-': .7, 'x+': .7, 'z-': .3},
      sakka=(None, sakka.brush()), bevel=((BX, BY, BZ), .05))
# 足: 胴より前へ出す。足の中心が原点
FX, FY, FZ = .23, .50, .19
t.add(box(FX, FY, FZ, .035, wide(FZ, .05)), SUB, (.148, 0, FZ/2), grain='y', dens={'y-': .8, 'x-': .5, 'x+': .8, 'y+': .5, 'z+': .4, 'z-': .3}, share=True,
      sakka=sakka.leave(SUB, sakka.end(2, -.045)), bevel=((FX, FY, FZ), .035))
# 腕: 上から見えるよう、開いて前へ出す
AX, AY, AZ = .14, .19, .34
arm = lambda p: paint(p, MAIN, (p[:, 2] < -.055, SUB))
t.add(box(AX, AY, AZ, .035), arm, (.365, -.025, .325), (-32, -16, 0), grain='z', dens=.75, share=True,
      sakka=sakka.leave(arm, sakka.end(2, -.125)), bevel=((AX, AY, AZ), .035))
# 耳: 左右で別の絵（作家性版は右耳だけ白木）
for sg in (1, -1):
    t.add(turn([(.105, 0), (.105, .055), (.08, .08)], 12), SUB, (sg*(HX/2-.012), .09, .68), (0, 90*sg, 0), grain='x', dens={'side': .5, 'cap': .7}, sakka=None if sg > 0 else (sakka.fn(WOOD), None))
# アンテナ。簡単だけ玉を塗り残す
t.add(turn([(.036, 0), (.032, .12)], 6, cap=False), WOOD, (0, .05, .875), grain='z', dens=.6)
t.add(turn([(0, -.08), (.052, -.062), (.08, -.022), (.08, .022), (.052, .062), (0, .08)], 10, cap=False), WOOD if NO == 0 else SUB, (0, .05, 1.045), grain='x', dens=.55, sakka=None if NO == 0 else (None, sakka.brush()))
t.build(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'out'), dict(main=MAIN, sub=SUB, wood=WOOD))
