# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""軽いモデルの絵の1画素ごとに、位置・部品・向きを求める（絵の並びは変えない）"""
import bpy,numpy as np,sys,os
from scipy.ndimage import distance_transform_edt as D
T=1024
def pmap(blend):
    bpy.ops.wm.open_mainfile(filepath=blend); o=next(q for q in bpy.data.objects if q.type=='MESH'); me=o.data; g={q.index:q.name for q in o.vertex_groups}
    V=np.array([v.co for v in me.vertices]); vg=[g[max(v.groups,key=lambda q:q.weight).group] for v in me.vertices]; pid=np.rint([a.value for a in me.attributes['pid'].data]).astype(int)
    nm={}
    for k in set(pid): s=[vg[i] for i in np.where(pid==k)[0]]; nm[k]='body' if 'body' in s else max(set(s),key=s.count)
    uv=np.array([l.uv for l in me.uv_layers.active.data])*T-.5; P=np.zeros((T,T,3)); N=np.zeros((T,T,3)); K=np.zeros((T,T),int); G=np.zeros((T,T),int); gi=sorted(set(vg))
    for f in me.polygons:
        a,b,c=uv[list(f.loop_indices)]; x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int); x0=max(x0,0);y0=max(y0,0);x1=min(x1,T-1);y1=min(y1,T-1)
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; m=(u>=-.02)&(v>=-.02)&(u+v<=1.02); i=list(f.vertices)
        q=V[i[0]]*(1-u-v)[...,None]+V[i[1]]*u[...,None]+V[i[2]]*v[...,None]; yy,xx=Y[m],X[m]; P[yy,xx]=q[m]; N[yy,xx]=f.normal; K[yy,xx]=pid[i[0]]; G[yy,xx]=gi.index(vg[i[0]])+1
    ix=D(K==0,return_distances=False,return_indices=True); f=lambda a:a[ix[0],ix[1]][::-1]      # 画像と同じ上から下の順
    kn=np.array([nm.get(k,'') for k in range(max(nm)+1)]); return f(P).reshape(-1,3),f(N).reshape(-1,3),kn[f(K).ravel()],np.array(['']+gi)[f(G).ravel()]
if __name__=='__main__':
    from PIL import Image
    LO=os.path.join(os.environ['LO'],'')
    for n in sys.argv[1:]:
        P,N,K,G=pmap(f'{LO}{n}.blend'); np.savez(f'{LO}pm_{n}.npz',P=P,N=N,K=K,G=G); z=np.asarray(Image.open(f'{LO}{n}_zone.png').convert('RGB')).reshape(-1,3)
        zz=np.where(z.max(1)<128,3,z.argmax(1)); print('##',n)
        for k in sorted(set(K)): s=K==k; print('  ',k,P[s].min(0).round(2),P[s].max(0).round(2),{'main sub wood fixed'.split()[q]:round(float((zz[s]==q).mean()),2) for q in set(zz[s])})
