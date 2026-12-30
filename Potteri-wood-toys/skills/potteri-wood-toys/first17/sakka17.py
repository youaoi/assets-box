"""17体の作家性版: 通常版の絵の画素ごとの3D位置をもとに、絵・塗る場所の地図・色のデータだけを作り直す。形と UV は触らない
python sakka17.py 名前…    (先に pmap.py で pm_<名前>.npz を作る)"""
import sys,os,json,shutil,math,numpy as np
from PIL import Image
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','scripts')); import irokae
LO=os.path.join(os.environ['LO'],''); T=1024
_e=lambda f:f*f*(3-2*f)
def _h(i,j,k,s):
    n=(i*374761393+j*668265263+k*2147483647+int(s*1000)*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
def noise(p,s=0):
    i=np.floor(p).astype(np.int64); f=_e(p-i); r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])*_h(i[:,0]+a,i[:,1]+b,i[:,2]+c,s)
    return r
# scripts/sakka.py と同じ式
def bow(u,v,w,h,waist=.45): a=np.abs(u)/w; return (a<1)&(np.abs(v)<h*.62*(waist+(1-waist)*a))
def wob(x,s,a=.010,f=9): q=np.stack([x*f,np.full(len(x),s*1.),np.zeros(len(x))],1); return (noise(q,s)-.5)*2*a+(noise(q*2.7,s+1)-.5)*a
def brush(p,k=.085,seed=5):
    q=np.stack([p[:,2]*46,p[:,0]*3.2,p[:,1]*3.2],1); return 1+(noise(q,seed)-.5)*2*k+(noise(q*np.array([2.6,1,1]),seed+1)-.5)*k
class S:
    def __init__(s,n):
        s.n=n; d=np.load(f'{LO}pm_{n}.npz'); s.P,s.N,s.K,s.G=d['P'],d['N'],d['K'],d['G']; rd=lambda e:np.asarray(Image.open(LO+n+e).convert('RGB')).reshape(-1,3)/255.
        s.b,s.z,s.rgb=rd('_base.png').copy(),np.round(rd('_zone.png')),rd('.png'); s.J=json.load(open(LO+n+'_iro.json')); s.mul=np.ones(len(s.b)); s.ch=np.zeros(len(s.b),bool); s.bw=s.ch.copy()
        w=s.z[:,2]>.5; s.tar=np.median(s.b[w]) if w.mean()>.03 else .66; s.z0=s.z.copy()
    def part(s,*k): return np.isin(s.K,k)|np.isin(s.G,k)
    def painted(s): return (s.z[:,0]>.5)|(s.z[:,1]>.5)
    def to(s,m,zone,like=None):
        """塗る場所を替え、明るさを替えた先の木目の明るさにそろえる"""
        if not m.any(): print('  !! 空',s.n,zone); return
        tar=np.median(s.b[s.part(like)],0) if like else s.tar
        for q in range(4):
            a=m&((s.z.max(1)<.5) if q==3 else (s.z[:,q]>.5))
            if a.sum()<4: continue
            k=np.median(s.b[a],0); g=s.b[a]/np.maximum(k,.02); s.b[a]=np.clip(tar*(1+(g-1)*.8),0,1)
        s.z[m]=np.eye(3)['main sub wood'.split().index(zone)]; s.ch|=m
    def bare(s,m,d):
        """塗り残し: d>0 が塗った側。端は絵の具がたまって少し濃い"""
        s.mul*=np.where(m&(d>0)&s.painted(),1-.12*np.exp(-(np.maximum(d,0)/.012)**2),1); s.to(m&(d<=0)&(s.z[:,2]<.5),'wood')
    def feet(s,h,*k,seed=4): s.bare(s.part(*k)&s.painted2(),s.P[:,2]-h-wob(s.P[:,0]+s.P[:,1],seed))
    def painted2(s): return s.z[:,2]<.5
    def seam(s,k,d,c,bows,w=.055,zone='wood',lo=-9,hi=9,wave=.008,f=14,nm=-.05):
        """k の部品に、d の向きから見える縦の継ぎ目。c=通る点(x,y)、bows=蝶の高さ"""
        d=np.array(d,float); d/=np.linalg.norm(d); u=(s.P[:,0]-c[0])*-d[1]+(s.P[:,1]-c[1])*d[0]+wave*np.sin(s.P[:,2]*f); z=s.P[:,2]
        m=s.part(*k)&(s.N[:,0]*d[0]+s.N[:,1]*d[1]>nm)&((s.P[:,0]-s.cx(k)[0])*d[0]+(s.P[:,1]-s.cx(k)[1])*d[1]>0)&(s.K!='eye_L'); B=np.zeros(len(z),bool)
        for q in bows:      # 斜めの面では、面に沿った長さで測って蝶が伸びないようにする
            near=m&(np.abs(u)<w)&(np.abs(z-q)<w); k=math.sqrt(max(.2,1-float(np.median(np.abs(s.N[near,2])))**2)) if near.any() else 1; B|=m&bow(u,(z-q)/k,w,w*1.35)
        s.to(B,zone); s.bw|=B; s.mul*=np.where(m&(z>lo)&(z<hi)&~B,1-.45*np.exp(-(u/.0055)**2),1)
    def cx(s,k): p=s.P[s.part(*k)]; return (p.max(0)+p.min(0))/2
    def save(s):
        a=s.painted()&~s.bw; s.mul*=np.where(a,brush(s.P),1); b=np.clip(s.b*s.mul[:,None],0,1); h=lambda k:irokae.unhex(s.J[k]); c=irokae.compose(b,s.z,{k:h(k) for k in('main','sub','wood','fixed')})
        rgb=np.where(s.ch[:,None],c,np.clip(s.rgb*s.mul[:,None],0,1)); o=LO+s.n+'_sakka'
        for e,q in(('_base.png',b),('_zone.png',s.z),('.png',rgb)): Image.fromarray(np.round(q.reshape(T,T,3)*255).astype(np.uint8)).save(o+e,optimize=True)
        shutil.copy(LO+s.n+'_iro.json',o+'_iro.json'); irokae.swap_texture(LO+s.n+'.glb',open(o+'.png','rb').read(),o+'.glb'); print('SAKKA',s.n,'変えた画素 %.1f%%'%(s.ch.mean()*100))
L=(1,0); FR=(0,-1); BK=(0,1)      # 本人の左、正面、後ろ
def corgi(s): s.feet(.05,'leg_front_L','leg_front_R','leg_back_L','leg_back_R'); s.to(s.part('ear_R'),'wood'); s.seam(['body'],L,(0,.33),(.43,.27))
def shark(s):
    s.bare(s.part('fin_tail'),.60-s.P[:,2]+wob(s.P[:,1],3)); s.bare(s.part('fin_top'),.94-s.P[:,2]+wob(s.P[:,1],5)); s.bare(s.part('fin_side_R'),s.P[:,2]-.07-wob(s.P[:,1],6)); s.to(s.part('fin_side_L'),'wood'); s.seam(['body'],L,(0,.50),(.68,.54),w=.05)
def duck(s): s.feet(.045,'foot_L'); s.to(s.part('foot_R'),'wood'); s.bare(s.part('body'),.60-s.P[:,1]+wob(s.P[:,0],3)); s.seam(['body'],(.45,-1),(.10,-.2),(.36,.22),w=.05); s.seam(['head'],BK,(0,0),(.86,.70),w=.06)
def hippo(s): s.to(s.part('ear_R'),'wood'); s.seam(['body'],L,(0,.33),(.62,.42),w=.06)
def rhino(s): s.to(s.part('ear_R'),'wood'); s.seam(['body'],L,(0,.36),(.60,.40),w=.06)
def platypus(s): s.feet(.07,'body'); s.bare(s.part('body'),1.08-s.P[:,1]+wob(s.P[:,0],3)); s.to(s.part('leg_front_R')&(s.P[:,2]<.20+wob(s.P[:,0]+s.P[:,1],8)),'wood'); s.seam(['body'],L,(0,.18),(.60,.42),w=.06)
def jelly(s): s.feet(.07,*[f'leg{i}' for i in(2,4,5,6,7,8)]); s.to(s.part('leg3'),'wood'); s.seam(['body'],(1,-.25),(0,-.03),(.80,.63),w=.065)
def bat(s):
    s.feet(.04,'foot_L','foot_R'); s.bare(s.part('wing_L','wing_R'),.58-np.abs(s.P[:,0])+wob(s.P[:,2],3)); s.to(s.part('ear_R'),'wood'); s.seam(['body'],FR,(0,0),(.26,),w=.05,zone='sub',lo=.10); s.seam(['head'],BK,(0,0),(.72,.57),w=.055)
def panda(s): s.feet(.06,'body'); s.to(s.part('ear_R'),'wood'); s.seam(['body'],L,(0,.30),(.345,.215),w=.045)
def dino(s):
    x0=s.cam(); g=s.b.mean(1); dk=s.part('body')&(s.z[:,0]>.5)&(g<.82*np.median(g[s.z[:,0]>.5]))&(s.P[:,1]>.1)&(s.P[:,0]>.04)&(s.P[:,2]>.45)
    i=np.where(dk)[0]; c=s.P[i[np.argmin(np.hypot(x0[0][i]-764,x0[1][i]-672))]]
    for _ in range(8): c=s.P[dk&(np.linalg.norm(s.P-c,axis=1)<.085)].mean(0)
    q=dk&(np.linalg.norm(s.P-c,axis=1)<.115); s.to(q,'wood'); s.bare(s.part('body'),.93-s.P[:,1]+wob(s.P[:,0],3)); s.seam(['body'],L,(0,.12),(.50,.34),w=.05,hi=.70)
def angler(s): s.seam(['body'],L,(0,-.25),(.645,.545),w=.05)
def truck(s): s.feet(.255,'body'); s.to(s.part('wheel_front_L'),'wood'); s.seam(['box'],L,(0,.20),(.60,),w=.07,zone='main',nm=.3)
def racer(s): s.bare(s.part('body'),s.P[:,2]-.12-wob(s.P[:,0]+s.P[:,1],4)); s.to(s.part('wheel_front_L'),'wood','hub_front_L'); s.seam(['body'],L,(0,.02),(.45,.30),w=.05)
def top(s): s.to(s.part('knob'),'wood'); s.bare(s.part('body'),s.P[:,2]-.12-wob(np.arctan2(s.P[:,1],s.P[:,0]),4)); s.seam(['body'],(.6,-1),(0,0),(.34,),w=.06,hi=.44)
def blocks(s): s.to(s.part('green'),'wood'); s.feet(.045,'red'); s.bare(s.part('blue'),s.P[:,2]-.40-wob(s.P[:,0]+s.P[:,1],7)); s.seam(['red'],FR,(.10,0),(.19,),w=.07,nm=.3)
def plane(s): s.bare(s.part('wing_L','wing_R'),.77-np.abs(s.P[:,0])+wob(s.P[:,1],3)); s.bare(s.part('fin'),.95-s.P[:,2]+wob(s.P[:,1],5)); s.to(s.part('wheel_L'),'wood'); s.seam(['body'],L,(0,-.27),(.66,.54),w=.045)
def robot(s): s.feet(.05,'foot_L','foot_R'); s.to(s.part('ear_R'),'wood'); s.seam(['body'],FR,(.088,0),(.255,),w=.05,nm=.3); s.seam(['head'],BK,(0,0),(.84,.69),w=.055)
def cam(s):
    c=json.load(open(LO+s.n+'_cam.json')); a,p=math.radians(c['yaw']),math.radians(c['pitch']); X,Y,Z=np.abs(s.P[:,0]),s.P[:,1],s.P[:,2]
    return c['x0']+200*(X*math.cos(a)+Y*math.sin(a)),c['g0']-200*(Z*math.cos(p)+math.sin(p)*(Y*math.cos(a)-X*math.sin(a)))
S.cam=cam
if __name__=='__main__':
    for n in sys.argv[1:]: s=S(n); globals()[n](s); s.save()
