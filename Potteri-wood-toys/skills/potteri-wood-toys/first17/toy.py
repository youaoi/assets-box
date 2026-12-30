# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 木のおもちゃ（はじめの17体）。正面 -Y、上 +Z、足元 z=0
import bpy,bmesh,math,sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'..','scripts')]
import numpy as np, irokae
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
OUT=os.path.join(os.environ.get('TOYOUT','out'),'');os.makedirs(OUT,exist_ok=True)
FAST=bool(os.environ.get('FAST'));TEX=512 if FAST else 1024;DIST=1.42;cam_lens=85
import json
ADJ=json.load(open(os.environ['ADJ'])) if os.path.exists(os.environ.get('ADJ','')) else {}
class Toy:
    def __init__(s,name): s.name=name; s.parts=[]; s.src=[]; s.info=[]; s.adj=ADJ.get(name,{}).get('parts',[])
    def add(s,bm,col,mat=Matrix(),mirror=False,grain=1,eyeR=None):
        """col: (local pos Nx3, 色辞書)->Nx3 sRGB。grain: 木目の軸 0/1/2"""
        a=s.adj[len(s.src)] if not getattr(col,'nograin',False) and len(s.src)<len(s.adj) else None; s.src.append(0)
        if a is not None:      # 部品ごとの位置と大きさの補正（adj.json）
            P=np.array([mat @ v.co for v in bm.verts]); q=P.mean(0); q[0]*=mirror; a=np.array(a,float); a[0]*=mirror
            mat=Matrix.Translation(q+a[:3])@Matrix.Diagonal((*a[3:],1))@Matrix.Translation(-q)@mat
        for sgn in ([1,-1] if mirror else [1]):
            s.info.append((len(s.src)-1,sgn,getattr(col,'nograin',False)))
            b=bm.copy(); me=bpy.data.meshes.new('p'); 
            lp=[v.co.copy() for v in b.verts]
            for v in b.verts:
                p=mat @ v.co; v.co=Vector((p.x*sgn,p.y,p.z))
            if sgn<0: bmesh.ops.reverse_faces(b,faces=b.faces)
            bmesh.ops.recalc_face_normals(b,faces=b.faces)
            if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
            b.to_mesh(me); b.free()
            a=me.attributes.new('lp','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',[c for p in lp for c in p])
            a=me.attributes.new('pid','FLOAT','POINT'); a.data.foreach_set('value',[float(len(s.parts)+1)]*len(lp))
            me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
            o=bpy.data.objects.new('p',me); bpy.context.collection.objects.link(o)
            s.parts.append((o,col,grain,len(s.parts)*7.31))
    def surf(s,i,origin,d):
        o=s.parts[i][0]; bm=bmesh.new(); bm.from_mesh(o.data); t=BVHTree.FromBMesh(bm); bm.free()
        # 外側から内へ当てる
        d=Vector(d).normalized(); q=Vector(origin)+d*3; h=t.ray_cast(q,-d); return h[0],h[1]
    def eye(s,i,origin,d,r,mirror=True,flat=.35):
        p,n=s.surf(i,origin,d)
        m=Matrix.Translation(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4()
        s.add(sq(r,r,r*flat,2,4),DARK,m,mirror)
def cubesphere(k):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2)
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=k-1,use_grid_fill=True)
    for v in bm.verts:
        c=[math.tan(x*math.pi/4) for x in v.co]; v.co=Vector(c).normalized()
    return bm
def sq(rx,ry,rz,n=2,k=6,f=None):
    bm=cubesphere(k)
    for v in bm.verts:
        d=v.co; r=(abs(d.x)**n+abs(d.y)**n+abs(d.z)**n)**(-1/n); p=Vector((d.x*r*rx,d.y*r*ry,d.z*r*rz)); v.co=f(p) if f else p
    return bm
def rbox(sx,sy,sz,b,seg=3,f=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector((v.co.x*sx,v.co.y*sy,v.co.z*sz))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=seg,profile=.5,affect='EDGES')
    if f:
        for v in bm.verts: v.co=f(v.co)
    return bm
def spline(pts,n):
    """閉じた Catmull-Rom"""
    P=np.array(pts,float);m=len(P);out=[]
    for i in range(m):
        a,b,c,d=P[i-1],P[i],P[(i+1)%m],P[(i+2)%m]
        for t in np.linspace(0,1,n,endpoint=False):
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out
def plate(pts,th,b,n=3,seg=3,taper=None):
    """輪郭(u,v)→ローカル(厚みx, u=y, v=z)。縁は丸める"""
    o=spline(pts,n) if n>1 else [np.array(p,float) for p in pts]
    c=sum(o)/len(o); m=len(o); rings=[]; bm=bmesh.new()
    nor=[]
    for i in range(m):
        t=o[(i+1)%m]-o[i-1]; q=np.array([t[1],-t[0]]); q/=np.linalg.norm(q)+1e-9; nor.append(q)
    area=sum(o[i][0]*o[(i+1)%m][1]-o[(i+1)%m][0]*o[i][1] for i in range(m)); sg=1 if area>0 else -1
    prof=[]
    for j in range(seg+1):
        a=math.pi/2*j/seg; prof.append((b*(1-math.sin(a)),-th/2+b*(1-math.cos(a))))
    prof=prof+[(x,-z) for x,z in reversed(prof)]
    for ins,x in prof:
        r=[]
        for i in range(m):
            p=c+(o[i]-c)*(1-ins/np.linalg.norm(o[i]-c)); k=taper(p) if taper else 1
            r.append(bm.verts.new((x*k,p[0],p[1])))
        rings.append(r)
    for a,q in zip(rings,rings[1:]):
        for i in range(m): bm.faces.new((a[i],a[(i+1)%m],q[(i+1)%m],q[i]))
    f1=bm.faces.new(rings[0]); f2=bm.faces.new(rings[-1])
    bmesh.ops.poke(bm,faces=[f1,f2]); return bm
def loft(stations,seg=20,n=2.3,nb=None):
    """stations: (y, zbot, ztop, halfwidth)"""
    bm=bmesh.new(); R=[]
    for y,b,t,w in stations:
        r=[]
        for i in range(seg):
            a=2*math.pi*i/seg; ca,sa=math.cos(a),math.sin(a)
            m=nb if nb and sa<0 else (n(y) if callable(n) else n); k=(abs(ca)**m+abs(sa)**m)**(-1/m); r.append(bm.verts.new((w*ca*k,y,(b+t)/2+(t-b)/2*sa*k)))
        R.append(r)
    for a,b in zip(R,R[1:]):
        for i in range(seg): bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]))
    for r in (R[0],R[-1]):
        c=sum((v.co for v in r),Vector())/seg; cv=bm.verts.new(c)
        for i in range(seg): bm.faces.new((r[i],r[(i+1)%seg],cv))
    return bm
def smooth_stations(ys,bs,ts,ws,N,cap=.04):
    """端を丸く閉じる"""
    out=[];L=ys[-1]-ys[0]
    def cr(X,Y,x):
        i=min(max(np.searchsorted(X,x)-1,0),len(X)-2);h=X[i+1]-X[i];t=(x-X[i])/h
        def m(j): return (Y[min(j+1,len(Y)-1)]-Y[max(j-1,0)])/(X[min(j+1,len(Y)-1)]-X[max(j-1,0)])
        return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*m(i)+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h*m(i+1)
    us=[cap*(1-math.cos(a)) for a in np.linspace(.25,math.pi/2,4)]
    yy=[ys[0]+u for u in us]+list(np.linspace(ys[0]+cap,ys[-1]-cap,N)[1:-1])+[ys[-1]-u for u in reversed(us)]
    for y in yy:
        e=min(y-ys[0],ys[-1]-y,cap)/cap; k=math.sqrt(max(0,1-(1-e)**2))
        b,t,w=cr(ys,bs,y),cr(ys,ts,y),cr(ys,ws,y); c=(b+t)/2
        s=lambda r:max(r-cap*(1-k),r*.12)
        out.append((y,c-s((t-b)/2),c+s((t-b)/2),s(w)))
    return out
# ---- 色（sRGB 0-255）
C=lambda *c:np.array(c,float)/255
ORANGE=C(226,142,64);WOODC=C(244,207,163);BLUE=C(122,139,155);YEL=C(234,170,66);BEAK=C(205,108,48);FOOT=C(222,130,38)
def solid(c): return lambda p:np.broadcast_to(c,p.shape).copy()
def DARK(p): return np.broadcast_to(C(52,40,36),p.shape).copy()
DARK.nograin=True
def mix(mask,a,b): return np.where(mask[:,None],a,b)
def _h(i,j,k,s):
    n=(i*374761393+j*668265263+k*2147483647+int(s*1000)*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
def noise(p,s=0):
    i=np.floor(p).astype(np.int64);f=p-i;f=f*f*(3-2*f);r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                w=(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
                r=r+w*_h(i[:,0]+a,i[:,1]+b,i[:,2]+c,s)
    return r
GR=float(os.environ.get('GR','1.2'))
def wood(p,ax,seed):
    """明るさの倍率。ax 方向に流れる繊維＋年輪の細い線"""
    q=np.roll(p,-ax,axis=1)+seed          # q[:,0] が繊維の向き
    S=lambda a,b:q*np.array([a,b,b])
    broad=noise(S(.8,4),1)-.5
    fib=noise(S(3,90),2)-.5; fib2=noise(S(6,190),3)-.5
    c=p-0; c=np.roll(c,-ax,axis=1); w1=noise(S(.8,3),4)-.5
    rr=np.hypot(c[:,1]+.21,c[:,2]-.37)+w1*.10; k=rr*21+noise(S(.5,1),7)*2; f=k%1; amp=.35+.65*_h(np.floor(k).astype(np.int64),0,0,8)
    line=np.exp(-(np.minimum(f,1-f)/.07)**2)*amp*np.clip(noise(S(1.6,9),5)*1.7-.25,0,1); band=(f-.5)
    return 1+GR*(.03*broad+.035*fib+.07*fib2-.085*line-.035*np.abs((k*3.3)%1-.5)*2-.01*band)+.017
# ぽってり: (中心, 広がり, 軸ごとのふくらみ)。塗りと目は元の位置から計算済みなので、形と一緒に動く
PL=float(os.environ.get('PLUMP','0'))
PLUMP={'corgi':[((0,-.14,.53),(.55,.30,.20),(.12,.05,.04)),((0,.30,.33),(.6,.36,.24),(.12,.05,.10)),((0,-.10,.32),(.5,.2,.15),(.03,.10,0))],
 'shark':[((0,.34,.50),(.5,.30,.26),(.13,.02,.05)),((0,.78,.44),(.55,.36,.28),(.15,0,.12))],
 'duck':[((0,-.02,.69),(.55,.40,.20),(.11,.07,.05)),((0,.16,.29),(.6,.45,.22),(.13,.07,.06))]}
def plump(o,t):
    """目・足は形を変えずに位置だけ動かす"""
    if not PL: return
    def D(p):
        d=np.zeros(3); f=min(1,max(0,p[2]/.16)); f=f*f*(3-2*f)
        for c,s,a in PLUMP[t.name]:
            q=p-np.array(c); d+=q*np.array(a)*math.exp(-float(((q/np.array(s))**2).sum()))*1.5
        d[2]*=f; d[:2]*=.25+.75*f; return d*PL
    V=np.array([v.co for v in o.data.vertices]); pid=np.rint([a.value for a in o.data.attributes['pid'].data]).astype(int); N=V.copy()
    for k in range(1,len(t.parts)+1):
        ix=np.where(pid==k)[0]; P=V[ix]
        if getattr(t.parts[k-1][1],'nograin',False) or P[:,2].max()<.26:
            d=D(P.mean(0)); d[2]*=P[:,2].min()>.05; N[ix]=P+d
        else: N[ix]=[p+D(p) for p in P]
    for v,p in zip(o.data.vertices,N): v.co=Vector((p[0],p[1],max(0,p[2])))
def finish(t):
    bpy.context.view_layer.update()
    sc=bpy.context.scene; objs=[p[0] for p in t.parts]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=t.name
    plump(o,t)
    w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.weight=100; w.keep_sharp=True; bpy.ops.object.modifier_apply(modifier='w')
    me=o.data; me.uv_layers.new(name='UV')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'
    m=bpy.data.materials.new('b'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); me.materials.clear(); me.materials.append(m)
    out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); at=N.new('ShaderNodeAttribute'); nt.links.new(em.outputs[0],out.inputs[0])
    img=N.new('ShaderNodeTexImage'); N.active=img
    def bake(kind,attr=None,samples=1):
        i=bpy.data.images.new('x',TEX,TEX,float_buffer=True,is_data=True); img.image=i; sc.cycles.samples=samples
        if attr:
            for l in list(em.inputs[0].links): nt.links.remove(l)
            at.attribute_name=attr; nt.links.new(at.outputs['Vector' if attr=='lp' else 'Fac'],em.inputs[0])
        bpy.ops.object.bake(type=kind,margin=6,use_clear=True)
        a=np.empty(TEX*TEX*4,np.float32); i.pixels.foreach_get(a); return a.reshape(-1,4)[:,:3]
    sc.world=bpy.data.worlds.new('w') ; sc.world.light_settings.distance=.35
    lp=bake('EMIT','lp'); pid=np.rint(bake('EMIT','pid')[:,0]).astype(int); ge=N.new('ShaderNodeNewGeometry'); i0=bake('EMIT','pid'); nt.links.new(ge.outputs['Pointiness'],em.inputs[0]); pt=bake('EMIT')[:,0]; vm=N.new('ShaderNodeVectorMath'); vm.operation='MULTIPLY_ADD'; vm.inputs[1].default_value=vm.inputs[2].default_value=(.5,.5,.5); nt.links.new(ge.outputs['Normal'],vm.inputs[0]); nt.links.new(vm.outputs[0],em.inputs[0]); nr=bake('EMIT')*2-1; top=np.clip(nr @ np.array([0,-.5,.87]),0,1)
    print('PT',np.percentile(pt[pid>0],[1,25,50,75,90,99])); ao=bake('AO',samples=8 if FAST else 48)[:,0]
    sc.world.light_settings.distance=.05; ac=bake('AO',samples=8 if FAST else 48)[:,0]
    # 動く部品の下になる所: 完全に隠れた面は明るく戻し、継ぎ目の陰にも下限を付ける（腕や羽を上げても穴に見えないように）
    hd=np.clip((.10-ao)/.08,0,1); hd=hd*hd*(3-2*hd); ao=np.maximum(ao,.35); ac=np.maximum(ac,.55); ao=ao+(.82-ao)*hd; ac=ac+(.93-ac)*hd
    rgb=np.zeros((TEX*TEX,3)); c0=rgb.copy(); sh=rgb.copy()
    for k,(_,col,g,seed) in enumerate(t.parts):
        s=pid==k+1
        if not s.any(): continue
        p=lp[s].astype(float); c=col(p); c0[s]=c; f=np.ones(len(p)); e=np.zeros(len(p)); li=e+1
        if not getattr(col,'nograin',False):
            f=wood(p,g,seed); c=np.clip(c,0,1)**np.array([1,1,1])*f[:,None]
            c*=1-(1-f[:,None])*np.array([0,.25,.5])      # 暗い所ほど赤み
        if not getattr(col,'nograin',False):
            e=np.clip((pt[s]-.55)/.02,0,1)*(.55+.45*noise(p*np.array([26,26,26]),9)); c=c+(np.clip(c*1.22+.05,0,1)-c)*(e*.8)[:,None]
        if not getattr(col,'nograin',False): li=(.98-.07*top[s]) if getattr(t,'flat',0) else (.96+.13*top[s]); c=c*li[:,None]
        c*=(.55+.45*np.clip(ao[s]*1.15,0,1))[:,None]**np.array([.8,1,1.15]); c*=(1-.42*np.clip(1-ac[s]*1.08,0,1))[:,None]**np.array([.8,1,1.2]); rgb[s]=c; sh[s]=irokae.shade(f,e,li,ao[s],ac[s])
    from scipy.ndimage import distance_transform_edt as D
    known=np.isin(pid,range(1,len(t.parts)+1)).reshape(TEX,TEX); ix=D(~known,return_distances=False,return_indices=True); fill=lambda a:np.clip(a.reshape(TEX,TEX,3)[ix[0],ix[1]].reshape(-1,3),0,1); rgb=fill(rgb)
    bs,mk,cl=irokae.split(c0,sh,np.isin(pid,range(1,len(t.parts)+1)),getattr(t,'zones',None)); up=lambda a:fill(a).reshape(TEX,TEX,3)[::-1]; irokae.save(OUT+t.name,up(bs),up(mk),cl)
    im=bpy.data.images.new(t.name+'_tex',TEX,TEX); px=np.ones((TEX*TEX,4),np.float32); px[:,:3]=rgb; im.pixels.foreach_set(px.ravel())
    im.filepath_raw=OUT+t.name+'.png'; im.file_format='PNG'; im.save(); im.pack()
    m2=bpy.data.materials.new(t.name); m2.use_nodes=True; b=m2.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.62
    ti=m2.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=im; m2.node_tree.links.new(ti.outputs[0],b.inputs['Base Color'])
    me.materials.clear(); me.materials.append(m2)
    print('TRI',t.name,len(me.polygons)); return o
def shoot(o,angs,res=400,pitch=9,pre=''):
    sc=bpy.context.scene; me=o.data
    P=np.array([o.matrix_world @ v.co for v in me.vertices]); lo,hi=P.min(0),P.max(0); c=Vector((lo+hi)/2); s=float(np.linalg.norm(hi-lo))
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,lo[2])); g=bpy.context.object; g.is_shadow_catcher=True; sc.render.film_transparent=True
    gm=bpy.data.materials.new('g'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.93,.84,.74,1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; g.data.materials.append(gm)
    w=sc.world; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(1,.97,.93,1); bg.inputs[1].default_value=.62
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=60
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=1.45; l.data.angle=.5; sc.collection.objects.link(l)
    sc.cycles.samples=20; gm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=res
    for i,a in enumerate(angs):
        r=math.radians(a);e=math.radians(pitch); d=Vector((math.sin(r)*math.cos(e),-math.cos(r)*math.cos(e),math.sin(e)))
        cam.location=c+d*s*DIST; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        L=Vector((math.sin(r-.7),-math.cos(r-.7),1.5)); l.rotation_euler=L.to_track_quat('Z','Y').to_euler()
        sc.render.filepath=f'{OUT}{pre}{o.name}_{i}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(g)

CROPS={}
class Cam:
    """斜め前のカメラ（平行投影）。x0,g0: X=Y=0 の足元の画素位置。U: 1 単位の画素数"""
    def __init__(s,yaw,pitch,x0,g0,crop,U=200):
        d=ADJ.get(next((k for k,v in CROPS.items() if v==crop),''),{}).get('cam',(0,0,0,0)); yaw+=d[0]; pitch+=d[1]; x0+=d[2]; g0+=d[3]
        s.a=math.radians(yaw);s.p=math.radians(pitch);s.x0=x0;s.g0=g0;s.crop=crop;s.U=U
        s.c,s.s=math.cos(s.a),math.sin(s.a);s.cp,s.sp=math.cos(s.p),math.sin(s.p)
        s.d=Vector((s.s*s.cp,-s.c*s.cp,s.sp))
    def un(s,x,y,X=0):
        Y=((x-s.x0)/s.U-X*s.c)/s.s; dp=Y*s.c-X*s.s; return Y,((s.g0-y)/s.U-s.sp*dp)/s.cp
    def proj(s,P):
        P=np.asarray(P,float); X,Y,Z=P[...,0],P[...,1],P[...,2]
        return s.x0+s.U*(X*s.c+Y*s.s), s.g0-s.U*(Z*s.cp+s.sp*(Y*s.c-X*s.s))
    def hit(s,t,i,x,y):
        o=t.parts[i][0]; bm=bmesh.new(); bm.from_mesh(o.data); tr=BVHTree.FromBMesh(bm); bm.free()
        Y,Z=s.un(x,y,0); h=tr.ray_cast(Vector((0,Y,Z))+s.d*5,-s.d); return h[0],h[1]
    def eye(s,t,i,x,y,r,flat=.2):
        p,n=s.hit(t,i,x,y); print('EYE',[round(v,3) for v in p])
        t.add(sq(r,r,r*flat,2,4),DARK,Matrix.Translation(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4(),True)
def shoot_ref(o,cam,res):
    json.dump(dict(yaw=math.degrees(cam.a),pitch=math.degrees(cam.p),x0=cam.x0,g0=cam.g0,crop=list(cam.crop)),open(OUT+o.name+'_cam.json','w'))
    sc=bpy.context.scene; x0,y0,x1,y1=cam.crop
    bpy.ops.mesh.primitive_plane_add(size=400); g=bpy.context.object; g.is_shadow_catcher=True; sc.render.film_transparent=True
    w=sc.world; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(1,.97,.93,1); bg.inputs[1].default_value=.6
    cd=bpy.data.cameras.new('r'); co=bpy.data.objects.new('r',cd); sc.collection.objects.link(co); sc.camera=co; cd.type='ORTHO'; cd.ortho_scale=(x1-x0)/cam.U
    Y,Z=cam.un((x0+x1)/2,(y0+y1)/2,0); co.location=Vector((0,Y,Z))+cam.d*10; co.rotation_euler=(-cam.d).to_track_quat('-Z','Y').to_euler()
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=2.0; l.data.angle=.5; sc.collection.objects.link(l)
    b=cam.a-.75; l.rotation_euler=Vector((math.sin(b),-math.cos(b),1.5)).to_track_quat('Z','Y').to_euler()
    sc.cycles.samples=12 if FAST else 48; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=res
    sc.render.filepath=f'{OUT}{o.name}_ref.png'; bpy.ops.render.render(write_still=True)
    g.hide_render=True; sc.render.filepath=f'{OUT}{o.name}_mask.png'; sc.cycles.samples=4; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(g); bpy.data.objects.remove(l)
