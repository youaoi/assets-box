# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# きっぷ売り場: 骨タイプ round のかたい動き。小屋レベル2。窓口からのびた舌のようなきっぷ、片目だけ閉じた眠そうな顔、しましまの傾いた屋根、折れた旗
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_kippu')
KI, AKA, NAT, KOGE = C(230, 176, 88), C(196, 88, 70), color('natural'), C(92, 66, 54)
def WALL(p):       # 窓口（口）と、閉じた目、すその板
    x, y, z = p.T; f = y < -.15; m = f & (np.abs(x) < .165) & (z < .005) & (z > -.105)
    wink = f & (np.abs(z-.100-9*(x-.125)**2) < .012) & (np.abs(x-.125) < .048)
    c = np.where((z < -.215)[:, None], NAT, color(KI)); return np.where((m | wink)[:, None], np.where(wink[:, None], color('ink'), KOGE), c)
wall = t.add(pottari(rbox(.58, .52, .62, .06, 3), 2), WALL, at=(0, 0, .36), grain='z', wear=.3)
t.eye(wall, -.125, .465, .035, mirror=False)
sill = t.add(rbox(.44, .13, .065, .022, 1), 'natural', at=(0, -.285, .235), grain='x', wear=.2)
PERF = two_tone(lambda p: (np.abs(((p[:,2]+.35*p[:,1]) % .125)-.06) < .010) | (np.abs(p[:,0]) > .098), AKA, 'natural')
S = [(-.275, .315), (-.375, .300), (-.430, .220), (-.440, .130), (-.500, .055), (-.610, .040)]       # 舌のように垂れて、先が床をはうきっぷ
def strip(P, w, th):
    P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.stack([-T[:,1], T[:,0]], 1); bm = bmesh.new(); R = []
    for (y, z), n in zip(P, Nn): R.append([bm.verts.new((sx*w, y+n[0]*s*th, z+n[1]*s*th)) for sx, s in ((-1, -.5), (-.93, -1), (.93, -1), (1, -.5), (1, .5), (.93, 1), (-.93, 1), (-1, .5))])
    for a, b in zip(R, R[1:]):
        for i in range(8): bm.faces.new((a[i], a[(i+1) % 8], b[(i+1) % 8], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return bm
tongue = t.add(strip(S, .125, .030), PERF, grain='x', wear=.2)
def ROOF(p): a = np.arctan2(p[:,1], p[:,0]); return np.where(((a/(2*math.pi)*10) % 1 < .5)[:, None], color(AKA), NAT)
RT = place((0, 0, .665), (0, 7, 0))
roof = t.add(lathe([(0, 0), (.40, 0), (.435, .035), (.415, .085), (.27, .20), (.13, .315), (.055, .40), (0, .41)], 20, 1), ROOF, matrix=RT, grain='z', wear=.3)
pole = t.add(tube([(0, 0, .37), (0, 0, .50), (.055, 0, .60)], [.046, .046, .046], seg=7, n=1), 'natural', matrix=RT, wear=.15)
flag = t.add(plate([(0, -.075), (.20, -.055), (.145, .0), (.20, .065), (0, .075)], .07, .02, n=1, seg=1), KI, matrix=RT @ place((.075, 0, .575), (0, 24, 0)), grain='x', wear=.2)
foot = t.add(ball(.105, .135, .075, 0, n=2.7, k=4, seat=.08), AKA, at=(.185, -.105, .070), mirror=True, grain='y', wear=.15)
foot2 = t.add(ball(.105, .115, .075, 0, n=2.7, k=3, seat=.08), AKA, at=(.185, .155, .070), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.07), 'Spine': (0,0,.14), 'Chest': (0,0,.30), 'UpperChest': (0,0,.50), 'Neck': (0,0,.62), 'Head': (0,0,.66)}
t.paint(main=KI, sub=AKA)
t.sakka(wall, *sakka.join(WALL, lambda p: p[:,1]-.04+.006*np.sin(p[:,2]*16), lambda p: p[:,2], (-.05, .15), lambda p: p[:,0] > .2, w=.050))
def ROOF2(p): return np.where((p[:,2] < .055+sakka.wob(p[:,0]*2+p[:,1]*3, 4, .010, 5))[:, None], NAT, ROOF(p))
t.sakka(roof, ROOF2, sakka.brush()); t.sakka(foot, *sakka.leave(AKA, sakka.end(2, -.030))); t.sakka(foot2, *sakka.leave(AKA, sakka.end(2, -.030))); t.sakka(flag, 'natural')
def karuku(keep, goal):
    """keep（車輪、輪など、円を崩したくない部品）を残し、ほかの部品だけを先に軽くする。床に着く底は平らに戻す"""
    n = lambda o: sum(len(f.vertices)-2 for f in o.data.polygons); K = set(keep) | {k+1 for k in keep if k in t.pair}
    rest = [q[0] for i, q in enumerate(t.parts) if i not in K and not q[4] and n(q[0]) > 60]; tot = sum(n(q[0]) for q in t.parts); s = sum(map(n, rest)); r = (goal-tot+s)/s
    for o in rest if r < 1 else ():
        low = min(v.co.z for v in o.data.vertices); bpy.context.view_layer.objects.active = o
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = r; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
        if low < .004:
            for v in o.data.vertices:
                if v.co.z < low+.032: v.co.z = low
    for i, h in t.eye_on.items():      # 軽くすると面が動くので、目を新しい面の上へ置き直す
        me = t.parts[i][0].data; V = [v.co.copy() for v in me.vertices]; n = (V[-1]-sum(V[:16], Vector())/16).normalized()
        b = bmesh.new(); b.from_mesh(t.parts[h][0].data); tr = BVHTree.FromBMesh(b); b.free()
        hit = [(v, tr.ray_cast(v+n*.1, -n)[0]) for v in V[:32]]; up = max((p-v).dot(n) for v, p in hit[:16] if p)+.0015
        for v in me.vertices: v.co += n*up
karuku([roof], 1400)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', hard=True, joints=JOINTS, amp=dict(head=.28, body=.6),
        bind={wall: 'Spine', sill: 'Spine', tongue: 'Spine', foot: 'Hips', foot+1: 'Hips', foot2: 'Hips', foot2+1: 'Hips'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_kippu'], check=True)
