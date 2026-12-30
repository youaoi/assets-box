# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 観覧車: 骨タイプ round のかたい動き。輪とゴンドラが頭の骨で、首をかしげる代わりに輪が回る。目は軸の丸い顔。ゴンドラが1つ落ちて、1つは外れかけ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_kanransha')
DAI, AOI, KI = C(214, 128, 66), C(124, 148, 160), C(232, 184, 100)
Z = .66; R = .37; N = 24
def torus(R, r, n, m):
    bm = bmesh.new(); V = [[bm.verts.new(((R+r*math.cos(b))*math.sin(a), r*math.sin(b), (R+r*math.cos(b))*math.cos(a))) for b in np.linspace(0, 2*math.pi, m, endpoint=False)] for a in np.linspace(0, 2*math.pi, n, endpoint=False)]
    for i in range(n):
        for j in range(m): bm.faces.new((V[i][j], V[i][(j+1) % m], V[(i+1) % n][(j+1) % m], V[(i+1) % n][j]))
    return bm
rim = t.add(torus(R, .052, N, 6), DAI, at=(0, 0, Z), grain='x', wear=.15)
spokes = [t.add(rbox(.070, .060, 2*R, .018, 1), 'natural', at=(0, 0, Z), rot=(0, a, 0), wear=.2) for a in (0, 60, 120)]
hub = t.add(ball(.205, .185, .195, 3, n=2.2, k=5), KI, at=(0, -.050, Z), grain='x', wear=.15)
t.eye(hub, .092, Z+.005, .033)
bind = {}; gon = {}
for a in (30, 90, 150, 210, 330):       # 270度（本人の右の横）は落ちてない
    x, z = (R+.045)*math.sin(math.radians(a)), Z+(R+.045)*math.cos(math.radians(a)); c = AOI if a in (30, 150, 330) else 'natural'
    tilt = 38 if a == 90 else 0
    two = two_tone(lambda p: p[:,2] > .012, DAI if isinstance(c, str) else 'natural', c)
    gon[a] = t.add(ball(.112, .125, .105, 3, n=2.6, k=3), two, at=(x+(.045 if tilt else 0), 0, z-(.075 if tilt else .045)), rot=(0, tilt, 0), grain='x', wear=.15)
peg = t.add(tube([(-R+.02, 0, Z), (-R-.095, 0, Z-.02)], [.046, .046], seg=6, n=1), 'natural', grain='x', wear=.15)
legs = [t.add(tube([(.055, y*.78, Z-.10), (.295, y*1.32, .075)], [.056, .062], seg=6, n=1), AOI, mirror=True, wear=.15) for y in (-.155, .155)]
base = t.add(rbox(.80, .58, .10, .034, 2), 'natural', at=(0, 0, .05), grain='x', wear=.3)
for i in legs: bind[i] = bind[i+1] = 'Hips'
bind.update({base: 'Hips'})
JOINTS = {'Hips': (0,0,.05), 'Head': (0,0,Z)}
t.paint(main=[DAI], sub=AOI)
t.sakka(rim, mark=sakka.brush())
t.sakka(hub, *sakka.join(KI, lambda p: p[:,0]+.006*np.sin(p[:,2]*16), lambda p: p[:,2], (.105,), lambda p: (p[:,1] < 0) & (p[:,2] > .04), w=.042))
for i in legs: t.sakka(i, *sakka.leave(AOI, sakka.end(2, .17)))
t.sakka(gon[210], 'natural')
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
karuku([rim], 1625)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', hard=True, joints=JOINTS, amp=dict(head=.45, body=.5), bind=bind)
if __name__ == '__main__' and not FAST:       # 顔の玉の、脚が刺さる所に焼けた濃い穴を消す
    import hosen_naoshi; hosen_naoshi.naosu(sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_kanransha', [((x, y, z), .13, .85) for x in (-1, 1) for x, y, z in ((x*.031, .559, -.126), (x*.078, .517, .188))])
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_kanransha'], check=True)
