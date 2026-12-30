# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# こま: 骨タイプ top。ろくろ挽き1つと軸。先端を軸に傾いて回る
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('top')
band = lambda p: np.select([(p[:,2] > .60)[:,None], (p[:,2] > .52)[:,None], (p[:,2] > .44)[:,None], (p[:,2] > .10)[:,None]], [color('natural'), color('blue'), color('yellow'), color('red')], color('natural'))
body = t.add(lathe([(0,0), (.045,.01), (.09,.07), (.28,.27), (.43,.43), (.46,.50), (.44,.57), (.36,.61), (.12,.635), (0,.64)], 32, 3), band, grain='x')
pin = t.add(lathe([(0,.60), (.07,.60), (.07,.60), (.065,.76), (0,.76)], 16, 2), 'natural')
knob = t.add(ball(.10, .10, .11, 0, n=2.6, k=6), 'red', at=(0, 0, .85))
JOINTS = {'Hips': (0,0,.02), 'Head': (0,0,.74)}
t.paint(main='red', sub='blue')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
AZ = math.radians(48); RD = lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ)       # 上の面を、中心から見る側へ
t.sakka(body, *sakka.join(band, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.006*np.sin(RD(p)*24), RD, (.24,), lambda p: (p[:,2] > .60) & (RD(p) > .05), w=.055, key='red', line=sakka.end(2, .135)))
t.sakka(knob, 'natural')
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='top', hard=True, joints=JOINTS, bind={body: 'Hips', pin: 'Hips', knob: 'Hips'})
