# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 鋲ベルトのコブラ（マネージャー）。顔レベル3。骨タイプ round（手足なし、首はまっすぐ）。とぐろに革の鋲ベルト3本、広げた首、紫のとげ髪
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_cobra'); MUS, PUR = C(218,166,82), C(138,96,140)
pts, rr = [], []
for i in range(13):
    u = i/12; a = rad(150-660*u); R = .315-.135*u; pts.append((R*math.sin(a), -R*math.cos(a)*.95, .108+.185*max(0, u-.30)/.70)); rr.append(.050+.062*min(1, u*4))
pts[0] = (pts[0][0]*1.25, pts[0][1]*1.25+.02, .062)
pts += [(0, .02, .42), (0, .02, .58), (0, -.02, .74)]; rr += [.118, .110, .10]
BELT = (62, -48, 180)
def skin(p):
    c = np.broadcast_to(MUS, p.shape).copy(); a = np.degrees(np.arctan2(p[:,0], -p[:,1])); r = np.hypot(p[:,0], p[:,1]); lo = p[:,2] < .222
    for b in BELT: c[lo & (r > .27) & (np.abs((a-b+180) % 360-180)*r < 3.4)] = LEATHER
    return c
# とぐろは1周ごとに別の部品にする（1本の管だと、上下の段が絵の上で重なって模様がにじむ）
low = t.add(tube(pts[:7], rr[:7], seg=8, n=2), skin, grain='x', wear=.15); up = t.add(tube(pts[6:13], rr[6:13], seg=8, n=2), skin, grain='x', wear=.15)
neck = t.add(tube([(-.066, .105, .32), (-.040, .072, .43), (-.012, .030, .57), (0, -.02, .74)], [.112, .114, .110, .10], seg=8, n=2), MUS, grain='z', wear=.15)
def hoodc(p):       # 白木のお腹に紫の横じま
    f = (p[:,1] < 0) & (np.abs(p[:,0]) < .112); s = f & (np.abs((p[:,2]+.20) % .085-.0425) < .014)
    return np.where(s[:,None], PUR, np.where(f[:,None], color('natural'), MUS))
hood = t.add(plate([(-.085,-.26), (.085,-.26), (.215,-.10), (.265,.07), (.225,.21), (.10,.27), (-.10,.27), (-.225,.21), (-.265,.07), (-.215,-.10)], .155, .05, n=1, seg=2), hoodc, at=(0, -.045, .655), grain='x', wear=.15)
head = t.add(ball(.225, .235, .175, 3, n=2.2, k=7), MUS, at=(0, -.09, .905), grain='x', wear=.15); 
t.eye(head, .125, .900, .032)
fang = t.add(cone(.028, .085, 5, False), 'natural', at=(.070, -.262, .822), rot=(180, 0, 0), mirror=True, wear=.15)
tong = t.add(plate([(-.018,-.07), (.018,-.07), (.020,.02), (.048,.085), (0,.045), (-.048,.085), (-.020,.02)], .026, .008, n=1, seg=1), PUR, at=(0, -.335, .845), rot=(105, 0, 0), wear=.15)
moh = []
for a, h, r in ((-38, .13, .048), (-6, .19, .056), (28, .20, .056), (62, .16, .050)):
    d = (0, math.sin(rad(a)), math.cos(rad(a))); moh += stud(t, head, (0, -.09, .905), d, r, h, PUR, aim=d, seg=7, mid=True, sink=.025, wear=.2)
light(t, head, .45)
st = []
for b in BELT:
    d = (math.sin(rad(b)), -math.cos(rad(b)), 0)
    for z in (.09, .165): st += stud(t, low, (0, 0, z), d, .032, .06, sink=.012)
J = {'Hips': (0,0,.06), 'Spine': (0,0,.20), 'Chest': (0,0,.34), 'UpperChest': (0,0,.46), 'Neck': (0,-.02,.70), 'Head': (0,-.03,.78)}
t.paint(main=[MUS], sub=[PUR])
ARC = lambda p: (np.arctan2(p[:,0], -p[:,1])-.13)*np.hypot(p[:,0], p[:,1])+.006*np.sin(p[:,2]*30)       # とぐろの正面寄りの継ぎ目
t.sakka(low, *sakka.join(skin, ARC, Z, (.115,), lambda p: (np.hypot(p[:,0], p[:,1]) > .2) & (p[:,1] < 0), w=.058, line=sakka.end(2, .045)))
t.sakka(head, *sakka.join(MUS, HEADSEAM, Z, (.035, -.075), lambda p: p[:,1] > .02, w=.052))
t.sakka(up, mark=sakka.brush()); t.sakka(neck, mark=sakka.brush()); t.sakka(hood, mark=sakka.brush())
t.sakka(moh[1], 'natural', wear=.15)
t.build(OUT, bones='round', joints=J, amp=dict(head=.7), bind={low: 'Hips', up: 'Hips', neck: 'round', hood: 'UpperChest', **B(st, 'Hips')})
if __name__ == '__main__' and not FAST:       # とぐろの継ぎ目の線を消す
    import punk_cobra_tsugime; punk_cobra_tsugime.naosu(OUT)
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), OUT, 'punk_cobra'], check=True)
