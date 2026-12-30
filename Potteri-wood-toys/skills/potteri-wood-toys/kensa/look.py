"""GLB を numpy だけで素早く描く。python kensa/look.py out.png フォルダ id… : 1行=1体: 正面 斜め 横 後ろ 上 / bow joy surprise(斜め)"""
import sys, os, io, numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first17'))
import check
BG = np.array([253,243,232.])
def load(f):
    g = check.G(f); j = g.j; pr = j['meshes'][next(n for n in j['nodes'] if 'skin' in n)['mesh']]['primitives']
    uv = np.vstack([g.acc(p['attributes']['TEXCOORD_0']) for p in pr]); v = j['bufferViews'][j['images'][0]['bufferView']]
    im = Image.open(io.BytesIO(g.d[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB'); return uv, np.asarray(im, float)
W = None
def weld(R):
    global W; W = np.unique(np.round(R*2e4).astype(int), axis=0, return_inverse=True)[1].ravel()
def draw(P, F, uv, tex, yaw, pitch=8, res=300, c=None, size=1.5):
    a, e = np.radians(yaw), np.radians(pitch); d = np.array([np.sin(a)*np.cos(e), -np.cos(a)*np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); u = np.cross(d, r)
    S = 2*res; Q = P-c; x = (Q@r/size+.5)*S; y = (.5-Q@u/size)*S; z = Q@d
    N = np.cross(P[F[:,1]]-P[F[:,0]], P[F[:,2]]-P[F[:,0]]); vn = np.zeros_like(P); np.add.at(vn, W[F].ravel(), np.repeat(N,3,0)); vn = vn[W]; vn /= np.linalg.norm(vn,axis=1)[:,None]+1e-12
    L = r*-.5+u*.75+d*.6; L /= np.linalg.norm(L); sh = .62+.42*np.clip(vn@L,0,1); front = N@d > 0
    zb = np.full((S,S), -9.); img = np.tile(BG, (S,S,1)); H = tex.shape[0]
    for t in F[front]:
        X, Y = x[t], y[t]; x0, x1, y0, y1 = max(0,int(X.min())), min(S-1,int(X.max())+1), max(0,int(Y.min())), min(S-1,int(Y.max())+1)
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0,x1+1)+.5, np.arange(y0,y1+1)+.5); D = (Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(D) < 1e-9: continue
        A = ((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/D; B = ((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/D; C = 1-A-B; zz = A*z[t[0]]+B*z[t[1]]+C*z[t[2]]
        m = (A >= -1e-6) & (B >= -1e-6) & (C >= -1e-6) & (zz > zb[y0:y1+1,x0:x1+1])
        if not m.any(): continue
        w = np.stack([A[m],B[m],C[m]],1); q = w@uv[t]; col = tex[np.clip((q[:,1]*H).astype(int),0,H-1), np.clip((q[:,0]*H).astype(int),0,H-1)]
        zb[y0:y1+1,x0:x1+1][m] = zz[m]; img[y0:y1+1,x0:x1+1][m] = np.minimum(col*(w@sh[t])[:,None], 255)
    return img.reshape(res,2,res,2,3).mean((1,3)).astype(np.uint8)
def poses(f, want):
    it = check.frames(f); _, F, R = next(it); out = {'rest': R}; 
    for n, t, P in it:
        if n in want and n not in out and t >= want[n]-1e-6: out[n] = P
        if len(out) == len(want)+1: break
    return F, out
POSE = dict(stand=0, bow=32/30, joy=5/30, surprise=7/30, wave=17/30, sorrow=17/30)
if __name__ == '__main__':
    out, d, ids = sys.argv[1], sys.argv[2], sys.argv[3:]; rows = []
    for i in ids:
        f = f'{d}/{i}.glb'; uv, tex = load(f); F, P = poses(f, POSE); weld(P['rest']); S = P['stand']; c = (S.min(0)+S.max(0))/2; s = max(np.ptp(S[:,2]), np.hypot(*np.ptp(S[:,:2],0)))*1.1
        k = dict(c=c, size=s); r = [draw(S,F,uv,tex,y,p,**k) for y,p in ((0,8),(48,8),(90,8),(180,8),(20,60))]; k['size'] = s*1.25; r += [draw(P[n],F,uv,tex,48,8,**k) for n in ('bow','joy','surprise')]
        rows.append(np.hstack(r))
    Image.fromarray(np.vstack(rows)).save(out)
