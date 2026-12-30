"""絵の重なり検査: 2つ以上の面が同じ画素を使っていないか。python kensa/uvchk.py x.glb…"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first17'))
import check
for f in sys.argv[1:]:
    g=check.G(f); j=g.j; pr=j['meshes'][next(n for n in j['nodes'] if 'skin' in n)['mesh']]['primitives'][0]
    uv=g.acc(pr['attributes']['TEXCOORD_0'])*1024; F=g.acc(pr['indices']).astype(int).reshape(-1,3); P=g.acc(pr['attributes']['POSITION'])
    n=np.zeros((1025,1025),int); own=np.full((1025,1025),-1); bad={}
    for k,t in enumerate(F):
        X,Y=uv[t].T; x0,x1,y0,y1=int(X.min()),int(X.max())+1,int(Y.min()),int(Y.max())+1; gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); D=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(D)<1e-9: continue
        a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/D; b=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/D; m=(a>.03)&(b>.03)&(1-a-b>.03)
        s=own[y0:y1,x0:x1]; h=m&(s>=0)
        if h.sum()>8: c=P[t].mean(0); bad[k]=(int(h.sum()),[round(float(v),2) for v in (c[0],-c[2],c[1])])
        n[y0:y1,x0:x1]+=m; s[m]=k
    print(f.split('/')[-1], '重なり画素', int((n>1).sum()), 'うち面', sorted(bad.values())[-3:])
