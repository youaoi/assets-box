# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 急須の付喪神。体レベル5。骨タイプ stand（腕なし）。注ぎ口が鼻、持ち手がしっぽ、ふたが帽子。半分閉じた目で、ふきげん
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_kyusu'); M = 'green'
GL = lambda p: p[:,2] > .085+.022*np.sin(np.arctan2(p[:,1], p[:,0])*5)-.03*np.sin(np.arctan2(p[:,1], p[:,0])*3+1)
glaze = two_tone(GL, M, 'natural')
body = t.add(ball(.40, .37, .27, 5, n=2.2, k=7), M, at=(0, 0, .37), grain='x', wear=.15)
lid = t.add(ball(.255, .245, .085, 0, n=2.2, k=4), 'natural', at=(0, .0, .625), grain='x', wear=.15)
knob = t.add(ball(.075, .075, .07, 0, k=3), M, at=(0, 0, .735), grain='x', wear=.15)
spout = t.add(tube([(0,-.27,.36), (0,-.40,.38), (0,-.475,.47), (0,-.505,.575)], [.13,.10,.082,.092], seg=10, n=2), two_tone(lambda p: (np.hypot(p[:,0], p[:,1]+.515) < .062) & (p[:,2] > .60), 'ink', M), grain='z', wear=.15)
han = t.add(tube([(0,.28,.53), (0,.43,.57), (0,.52,.46), (0,.47,.30), (0,.31,.27)], [.055,.055,.058,.055,.055], seg=8, n=2), M, grain='z', wear=.15)
eye = t.add(ball(.092, .07, .092, 0, k=4), eyeball('natural', 9, -.1, -.12, .52, 0, .092), at=(.195, -.292, .455), rot=(-10, 0, 32), mirror=True, grain='x', wear=0)
brow = t.add(ball(.098, .080, .062, 0, k=3), M, at=(.196, -.292, .515), rot=(-6, 16, 32), mirror=True, grain='x', wear=.15)
leg = t.add(ball(.125, .145, .09, 0, n=2.6, k=3, seat=.07), 'darkbrown', at=(.185, -.05, .08), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.12), 'Spine': (0,0,.18), 'Chest': (0,0,.28), 'UpperChest': (0,0,.42), 'Neck': (0,.10,.58), 'Head': (0,.14,.61),
  'LeftUpperLeg': (.185,0,.18), 'LeftLowerLeg': (.185,0,.12), 'LeftFoot': (.185,-.02,.05)}
t.paint(main=M, sub='darkbrown')
AZ = math.radians(75)
t.sakka(body, *sakka.join(M, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*14), lambda p: p[:,2], (-.07, .08), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.06))
t.sakka(leg, *sakka.leave('darkbrown', sakka.end(2, -.03, seed=4))); t.sakka(spout, *sakka.leave(two_tone(lambda p: (np.hypot(p[:,0], p[:,1]+.515) < .062) & (p[:,2] > .60), 'ink', M), lambda p: np.where((np.hypot(p[:,0], p[:,1]+.515) < .062) & (p[:,2] > .60), 1, sakka.end(2, .575, -1, seed=8)(p)))); t.sakka(han, mark=sakka.brush(seed=9)); t.sakka(brow, mark=sakka.brush(seed=3)); t.sakka(knob, 'natural'); t.sakka(lid, M, sakka.brush(seed=2))
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='stand', joints=JOINTS, amp=dict(body=.7, head=.32), bind={body: 'Chest', spout: 'Chest', han: 'Chest', eye: 'Chest', brow: 'Chest', leg: 'LeftLowerLeg'})
