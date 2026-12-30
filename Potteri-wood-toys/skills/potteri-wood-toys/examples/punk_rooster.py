# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# モヒカンのニワトリ（ボーカル）。顔レベル3、体レベル5。骨タイプ stand（翼＝腕）。赤いとげのとさか、革ベスト、鋲の首輪、厚底ブーツ
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_rooster'); CREAM = C(236,226,208)
VEST = lambda p: (np.abs(p[:,0]) > .075+.32*np.clip(p[:,2]+.12, 0, 1)) | (p[:,1] > 0)
vest = two_tone(lambda p: VEST(p) & (p[:,2] > -.13), LEATHER, CREAM)
body = t.add(ball(.285, .27, .25, 5, k=6), vest, at=(0, 0, .335), grain='x', wear=.15); light(t, body, .45)
head = t.add(ball(.325, .30, .265, 3, n=2.1, k=7), CREAM, at=(0, -.02, .735), grain='x', wear=.15)
beak = t.add(ball(.062, .085, .046, 0, n=2.1, k=3), 'natural', at=(0, -.335, .690), grain='y', wear=.15); light(t, beak, .6)
wat = t.add(ball(.040, .036, .062, 4, k=2), 'red', at=(.036, -.300, .600), mirror=True, wear=.15)
t.eye(head, .160, .715, .033)
moh = []
for a, h, r in ((-52, .19, .066), (-24, .26, .074), (4, .30, .078), (33, .29, .076), (62, .24, .070), (92, .18, .062)):
    d = (0, math.sin(rad(a)), math.cos(rad(a))); moh += stud(t, head, (0, -.02, .735), d, r, h, 'red', aim=d, seg=6, mid=True, sink=.035, wear=.2)
light(t, head, .42)
col = band(t, (0, -.005, .492), .262, .25, .075, (-100, -67, -34, 0, 34, 67, 100), sh=.06)
wing = t.add(ball(.055, .11, .155, 1, n=2.2, k=3), CREAM, at=(.300, .0, .385), rot=(6, -24, 0), mirror=True, grain='z', wear=.15); light(t, wing, .7)
foot = boots(t, .13, -.075, .108, .145, .082)
tail = [t.add(plate([(-.05,-.10), (.05,-.10), (.066,.06), (.03,.155), (-.03,.155), (-.066,.06)], .075, .022, n=1, seg=1), c, at=(x, .30, .47), rot=(-38, r, 0), wear=.15) for x, r, c in ((0, 0, 'red'), (.085, 30, LEATHER), (-.085, -30, LEATHER))]
t.paint(main=[CREAM], sub='red')
sakka.brush.__defaults__ = (None, 5, 2, .06)
t.sakka(body, *sakka.join(vest, lambda p: MIDSEAM(p), Z, (-.075,), lambda p: (p[:,1] < 0) & ~VEST(p), w=.055, key='red'))
t.sakka(head, *sakka.join(CREAM, lambda p: p[:,0]-.15+.010*np.sin(p[:,2]*12), Z, (.05, -.075), lambda p: p[:,1] > 0, w=.055, key='red'))
t.sakka(wing, *sakka.leave(CREAM, sakka.end(2, -.075, seed=6))); t.sakka(foot, *sakka.leave(LEATHER, sakka.end(2, -.018, seed=4)))
for i in tail: t.sakka(i, mark=sakka.brush())
t.sakka(moh[1], 'natural', wear=.15)       # とさかを1本だけ白木
tail_soft(.35)       # 跳んだ時に、尾羽が頭へめり込むのを抑える
t.build(OUT, bones='stand', joints=standj((.245,.50), (.35,.26), 0, .52, .13, .16, (0,.24,.40)), amp=dict(arm=.8, head=.8),
        bind={body: 'spine', wing: 'LeftUpperArm', foot: 'LeftLowerLeg', **B(tail, 'Tail'), **B(col, 'UpperChest')})
