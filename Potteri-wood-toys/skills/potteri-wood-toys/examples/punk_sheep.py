# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 黒い巻き毛のヒツジ（ベース）。骨タイプ quad。顔レベル3、体レベル5。もこもこの黒い毛、桃色の前髪、うず巻きの角、銀の鼻輪、革ブーツ
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_sheep'); WOOL, PINK = C(104,94,106), C(208,104,124)
def wool(at, rx, ry, rz, n, r, keep=lambda d: True):
    """丸い毛のこぶを、だ円の面にならべる。中は芯の丸"""
    g = math.pi*(3-5**.5); L = [t.add(ball(rx, ry, rz, 4, k=3), WOOL, at=at, grain='x', wear=.15)]
    for i in range(n):
        z = 1-2*(i+.5)/n; q = math.sqrt(1-z*z); d = (math.cos(i*g+.6)*q, math.sin(i*g+.6)*q, z)
        if keep(d): L.append(t.add(ball(r, r, r*.95, 0, k=2), WOOL, at=(at[0]+d[0]*rx*.80, at[1]+d[1]*ry*.80, at[2]+d[2]*rz*.80), grain='x', wear=.15))
    return L
body = wool((0, .15, .385), .285, .335, .245, 13, .168, lambda d: d[2] > -.75 and not (d[1] < -.72 and abs(d[0]) < .5))
head = t.add(ball(.265, .27, .245, 3, n=2.2, k=6), 'natural', at=(0, -.21, .625), grain='x', wear=.15); light(t, head, .42)
hair = wool((0, -.09, .79), .265, .215, .175, 9, .140, lambda d: d[2] > -.55 and not (d[1] < -.55 and d[2] < .25))
bang = [t.add(ball(r, r*.95, r*.95, 0, k=3), PINK, at=(x, y, z), grain='x', wear=.15) for x, y, z, r in ((.02, -.36, .855, .105), (-.115, -.33, .845, .080), (.135, -.32, .885, .078))]
for i in bang: light(t, i, .6)
t.eye(head, .140, .605, .032)
muz = t.add(ball(.105, .062, .070, 0, n=2.2, k=3), 'natural', at=(0, -.462, .535), grain='x', wear=.15); light(t, muz, .6)
t.add(ball(.038, .022, .024, 0, n=2.2, k=2), 'ink', at=(0, -.520, .560), paint=True)
nr = ring(t, (0, -.540, .515), .034, .012, seg=9, side=4)
hc = two_tone(lambda p: np.floor(np.arctan2(p[:,2]-.73, p[:,1]+.04)/.70) % 2 == 0, LEATHER, SILVER)
horn = t.add(tube([(.25,-.12,.85), (.36,-.03,.88), (.42,.07,.76), (.43,.0,.62), (.44,-.13,.60), (.46,-.17,.70)], [.070, .072, .066, .058, .048, .032], seg=6, n=1), hc, mirror=True, grain='y', wear=.2)
fore = boots(t, .15, -.05, .095, .105, .115, .5); hind = boots(t, .155, .33, .098, .108, .115, .5)
tail = t.add(ball(.085, .085, .085, 0, k=3), PINK, at=(0, .52, .42), wear=.15); light(t, tail, .6)
t.paint(main=[WOOL], sub=[PINK])
for i in body[1:]+hair[1:]: t.sakka(i, mark=sakka.brush())
def bump_at(L, d):       # d の向きにいちばん近いこぶ
    c = [sum((Vector(v.co) for v in t.parts[i][0].data.vertices), Vector())/len(t.parts[i][0].data.vertices) for i in L]; m = sum(c, Vector())/len(c); d = Vector(d).normalized()
    return L[max(range(len(L)), key=lambda k: (c[k]-m).normalized().dot(d))]
t.sakka(bump_at(body[1:], (1, -.15, .1)), *sakka.join(WOOL, lambda p: p[:,1]+.006*np.sin(p[:,2]*30), Z, (.0,), lambda p: p[:,0] > .02, w=.062))       # 左の脇腹
t.sakka(bump_at(hair[1:], (0, 1, .1)), *sakka.join(WOOL, lambda p: p[:,0]+.006*np.sin(p[:,2]*30), Z, (.0,), lambda p: p[:,1] > .02, w=.058))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(LEATHER, sakka.end(2, -.015)))
t.sakka(bang[1], 'natural', wear=.15); t.sakka(tail, mark=sakka.brush())
t.build(OUT, bones='quad', joints=quadj(tail=(0,.45,.42)), amp=dict(head=.7), bind={**B(body, 'Spine'), fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), OUT, 'punk_sheep'], check=True)
