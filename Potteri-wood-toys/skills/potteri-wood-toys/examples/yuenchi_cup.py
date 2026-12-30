# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# コーヒーカップ: 骨タイプ round。カップレベル3。ふちの欠け、傾いたまま止まったカップ、折れ曲がったハンドル
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yuenchi_cup')
SORA, AKA, KI = C(156, 186, 188), C(200, 98, 80), C(232, 184, 100)
bm = lathe([(0, .0), (.20, .0), (.235, .03), (.345, .14), (.415, .32), (.435, .50), (.425, .535), (.385, .535), (.370, .49), (.350, .37), (0, .36)], 28, 1)
for v in bm.verts:       # ふちの欠け（本人の左前）
    a = math.degrees(math.atan2(v.co.x, -v.co.y)); r = math.hypot(v.co.x, v.co.y)
    if v.co.z > .45 and r > .3: v.co.z -= .13*max(0, 1-((a-52)/22)**2)
def CUP(p):       # 水玉と、ふちの帯。内側は白木
    a = np.degrees(np.arctan2(p[:,0], -p[:,1])); r = np.hypot(p[:,0], p[:,1]); inn = (r < .395) & (p[:,2] > .355) & (r < .345+(p[:,2]-.36)*.30)
    lim = .47-.13*np.clip(1-((a-52)/22)**2, 0, 1); chip = (np.abs(a-52) < 24) & (p[:,2] > lim-.035)
    d = np.hypot((((a+60) % 60)-30)*.0075, p[:,2]-.17) < .048
    c = np.where((p[:,2] > .44)[:, None], color(AKA), color(SORA)); c = np.where(d[:, None], color(AKA), c)
    return np.where((inn | chip)[:, None], color('natural'), c)
TI = (-5, 9, 0); AT = (0, 0, .125)
W = place(AT, TI) @ Matrix.Scale(1.14, 4)
cup = t.add(bm, CUP, matrix=W, grain='x', wear=.2)
for x in (-.135, .135): t.eye(cup, x, .475, .038, mirror=False)       # カップが傾いているので、左右を別々に貼る
han = t.add(tube([(.36, 0, .43), (.54, 0, .46), (.60, 0, .30), (.50, 0, .16), (.33, 0, .15)], [.052, .056, .058, .056, .050], seg=7, n=2), SORA, matrix=W, wear=.15)
post = t.add(tube([(0, 0, .34), (0, 0, .58), (-.07, .02, .68)], [.058, .055, .055], seg=7, n=1), 'natural', matrix=W, wear=.15)
whl = t.add(lathe([(0, -.03), (.19, -.03), (.225, 0), (.19, .03), (0, .03)], 20, 1), two_tone(lambda p: np.hypot(p[:,0], p[:,1]) > .135, AKA, 'natural'), matrix=W @ place((-.085, .025, .715), (0, -34, 0)), grain='x', wear=.15)
knob = t.add(ball(.062, .062, .050, 0, k=2), KI, matrix=W @ place((-.085, .025, .715), (0, -34, 0)) @ place((0, 0, .045)), wear=.15)
DISH = two_tone(lambda p: np.hypot(p[:,0], p[:,1]) > .43, AKA, 'natural')
dish = t.add(lathe([(0, 0), (.32, 0), (.485, .055), (.51, .085), (.485, .110), (.34, .080), (0, .080)], 30, 1), DISH, grain='x', wear=.3)
JOINTS = {'Hips': (0,0,.05), 'Spine': (0,0,.14), 'Chest': (0,0,.26), 'UpperChest': (0,0,.38), 'Neck': (0,0,.46), 'Head': (0,0,.50)}
t.paint(main=SORA, sub=AKA)
AZ = math.radians(52)
t.sakka(cup, *sakka.join(CUP, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.008*np.sin(p[:,2]*16), lambda p: p[:,2], (.22,), lambda p: (p[:,0] > 0) & (p[:,1] < 0) & (p[:,2] < .33), w=.052, line=sakka.end(2, .055)))
t.sakka(han, mark=sakka.brush()); t.sakka(dish, *sakka.leave(DISH, lambda p: .480-np.hypot(p[:,0], p[:,1])-sakka.wob(p[:,0]+p[:,1], 4, .010, 6))); t.sakka(knob, 'natural')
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
karuku([cup, dish, whl], 1480)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', joints=JOINTS, amp=dict(head=.5, body=.7), bind={dish: 'Hips', cup: 'Spine', han: 'Spine', post: 'Spine'})
if __name__ == '__main__' and not FAST:       # 内側の青い点線と、突き抜けた取っ手を直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yuenchi_kodai_teire.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'yuenchi_cup'], check=True)
