# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""CPU の席に立つ、箱を組んだロボット。python cpu_robot.py <出力フォルダ>"""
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
t = Lite('cpu_robot')
# 頭: 見下ろしても顔が見えるよう、顔の面を上へ寝かせる
HX, HY, HZ, LEAN = .66, .46, .40, .15
def lean(p):
    if p[1] < 0: p[1] += LEAN*(p[2]/HZ+.5)
    return p
def head(p):
    f = p[:, 1] < -HY/2+.002; x, z = p[:, 0], p[:, 2]+.012
    eye = np.hypot(np.abs(x)-.125, z-.035) < .047; mouth = rr(x, z+.085, .15, .034, .017)
    return paint(p, MAIN, (f & rr(x, z, .50, .285, .07), WOOD), (f & (eye | mouth), INK))
t.add(box(HX, HY, HZ, .05, lean, drop=('z-',)), head, (0, .05, .69), grain='x', dens={'y-': 1.5, 'z+': 1.1, 'y+': .8, 'x-': .7, 'x+': .7}, 
      sakka=sakka.join(head, lambda p: p[:, 0]-.185+sakka.wob(p[:, 1], 3, .006), lambda p: p[:, 1], (.03,), lambda p: p[:, 2] > HZ/2-.002, w=.052), bevel=((HX, HY, HZ), .05))
# 胴: 頭より厚く
BX, BY, BZ = .56, .52, .36
def body(p):
    f = p[:, 1] < -BY/2+.002; x, z = p[:, 0], p[:, 2]
    return paint(p, MAIN, (f & rr(x, z, .36, .19, .05), WOOD), (f & (np.hypot(np.abs(np.abs(x)-.055)-.055, z) < .037), SUB))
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
# アンテナ
t.add(turn([(.036, 0), (.032, .12)], 6, cap=False), WOOD, (0, .05, .875), grain='z', dens=.6)
t.add(turn([(0, -.08), (.052, -.062), (.08, -.022), (.08, .022), (.052, .062), (0, .08)], 10, cap=False), SUB, (0, .05, 1.045), grain='x', dens=.55, sakka=(None, sakka.brush()))
t.build(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'out'), dict(main=MAIN, sub=SUB, wood=WOOD))
