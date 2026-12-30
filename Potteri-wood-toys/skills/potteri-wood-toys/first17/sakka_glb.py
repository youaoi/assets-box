"""骨付きの通常版 GLB に、作家性版の絵を入れた GLB を作る。python sakka.py 骨付き/ 作家性/ 出力/ id…（形、UV、骨、動きは通常版のまま。形とUVが違えば止める）"""
import sys, json, struct, os, numpy as np
from check import G
def raw(f): b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]), b[28+n:]
def pts(f):
    g=G(f); r=[]
    for m in g.j['meshes']:
        for p in m['primitives']: r.append((g.acc(p['attributes']['POSITION']),g.acc(p['attributes']['TEXCOORD_0']),g.acc(p['indices']).ravel().astype(int)))
    r=[np.c_[p[i],u[i]] for p,u,i in r]; t=np.vstack(r); t[:,1]-=t[:,1].min(); return t[np.lexsort(np.round(t[:,::-1],3).T)]
rig,sak,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
for i in sys.argv[4:]:
    a,b=pts(f'{rig}/{i}.glb'),pts(f'{sak}/{i}_sakka.glb')
    ok=a.shape==b.shape
    if ok:
        from scipy.spatial import cKDTree as K
        d=max(K(a).query(b)[0].max(),K(b).query(a)[0].max()); ok=d<2e-3
    j,d0=raw(f'{rig}/{i}.glb'); js,ds=raw(f'{sak}/{i}_sakka.glb')
    print(i,'同じ' if ok else f'!! 違う {a.shape} {b.shape}', '絵',len(j['images']),len(js['images']))
    if not ok: sys.exit(1)      # 続けると、古い _sakka.glb が新しい絵と組になって残る
    im=js['images'][0]; v=js['bufferViews'][im['bufferView']]; o=v.get('byteOffset',0); png=ds[o:o+v['byteLength']]
    k=j['images'][0]['bufferView']; new=b''
    for n,w in enumerate(j['bufferViews']):
        q=png if n==k else d0[w.get('byteOffset',0):w.get('byteOffset',0)+w['byteLength']]; new+=b'\0'*(-len(new)%4); w['byteOffset']=len(new); w['byteLength']=len(q); new+=q
    j['images'][0]['mimeType']=im['mimeType']; new+=b'\0'*(-len(new)%4); j['buffers'][0]['byteLength']=len(new); t=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode(); t+=b' '*(-len(t)%4)
    open(f'{out}/{i}_sakka.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(t)+len(new))+struct.pack('<II',len(t),0x4E4F534A)+t+struct.pack('<II',len(new),0x004E4942)+new)
