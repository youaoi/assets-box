# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""目が体の面より上に出ているか: 目の三角形の上の点で、体の面までの高さ（全高=1に対する %）を測る"""
import bpy,sys,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
d=sys.argv[1]
for n in sys.argv[2:]:
    bpy.ops.wm.open_mainfile(filepath=f'{d}/{n}.blend'); o=next(q for q in bpy.data.objects if q.type=='MESH'); me=o.data; V=[v.co.copy() for v in me.vertices]; g={q.index:q.name for q in o.vertex_groups}; H=max(v.z for v in V)
    G=[g[max(v.groups,key=lambda q:q.weight).group] for v in me.vertices]; E={}; B=[]
    for p in me.polygons:
        k=G[p.vertices[0]]
        if k.startswith(('eye','nostril')): E.setdefault(k,[]).append(tuple(p.vertices))
        else: B.append(tuple(p.vertices))
    t=BVHTree.FromPolygons(V,B)
    for k,F in E.items():
        r=[]
        for f in F:
            a,b,c=[V[i] for i in f]; ar=(b-a).cross(c-a).length
            for x in np.linspace(.05,.9,7):
                for y in np.linspace(.05,.95-x,5):
                    p=a*(1-x-y)+b*x+c*y; l,m,_,q=t.find_nearest(p); r.append(((p-l).dot(m),ar))
        r=np.array(r); print('EYE',n,k,'低い所 %.2f%% 埋まった面積 %.0f%%'%(r[:,0].min()/H*100,(r[r[:,0]<=0,1].sum()/r[:,1].sum())*100))
