# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""できあがりの .blend を軽くし、絵3枚（元の色・base・zone）を新しい並びに焼き直す
python light.py 名前 [三角形の上限]"""
import bpy,bmesh,sys,os,json,math,shutil
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
import toy
HI=os.path.join(os.environ['HI'],''); OUT=toy.OUT; TEX=1024
G3=dict(corgi='head chest body leg_front leg_front leg_back leg_back ear ear tail nose eye eye',shark='body fin_top fin_tail fin_side fin_side eye eye',duck='head body bill wing wing foot foot eye eye')
KEEP=('body','head','neck_head','box','chest','leg_front','leg_back','tail','wheel_front','wheel_back','wheel','hub_front','hub_back','hub','wing','arm','fin_side',*(f'leg{i}' for i in range(1,9)))   # 動かしたとき中が見えるので、隠れた面も残す
FLAT=('eye','nostril')
n=sys.argv[1]; LIM=int(sys.argv[2]) if len(sys.argv)>2 else 1396
bpy.ops.wm.open_mainfile(filepath=HI+n+'.blend'); o=next(q for q in bpy.data.objects if q.type=='MESH'); me=o.data
pid=np.rint([a.value for a in me.attributes['pid'].data]).astype(int); K=sorted(int(i) for i in set(pid)); V=np.array([v.co for v in me.vertices])
print('元の下端',n,round(float(V[:,2].min()),3))
for v in me.vertices: v.co.z=max(0,v.co.z)      # 床より下に出た所は平らにする
if n in G3:
    for k,g in zip(K,G3[n].split()):
        ix=np.where(pid==k)[0]; c=V[ix].mean(0)[0]; g+=('_L' if c>.03 else '_R' if c<-.03 else ''); (o.vertex_groups.get(g) or o.vertex_groups.new(name=g)).add([int(i) for i in ix],1.,'REPLACE')
def name(k):
    c={}
    for i in np.where(pid==k)[0][::3]:
        for g in me.vertices[int(i)].groups: c[g.group]=c.get(g.group,0)+g.weight
    return o.vertex_groups[max(c,key=c.get)].name.replace('_L','').replace('_R','')
nm={k:name(k) for k in K}
if 'fused' in n: pass
bpy.ops.object.select_all(action='DESELECT')
def part(k):
    m=me.copy(); b=bmesh.new(); b.from_mesh(m); la=b.verts.layers.float['pid']; bmesh.ops.delete(b,geom=[v for v in b.verts if round(v[la])!=k],context='VERTS')
    b.to_mesh(m); b.free(); q=o.copy(); q.data=m; q.name=f'h{k}'; q.modifiers.clear(); bpy.context.collection.objects.link(q); return q
H={k:part(k) for k in K}; T={}
for k in K: b=bmesh.new(); b.from_mesh(H[k].data); T[k]=BVHTree.FromBMesh(b); b.free()
def cross(t,p,u):
    c=0; q=p.copy()
    for _ in range(40):
        h=t.ray_cast(q,u)
        if h[0] is None: return c
        c+=1; q=h[0]+u*1e-5
    return c
DIR=[Vector(u).normalized() for u in((.31,.52,.79),(-.67,.21,-.71),(.12,-.93,.34))]
def inside(p,k,d):
    """ほかの部品の中に d より深く入っているか"""
    for j in K:
        if j==k or nm[j] in FLAT: continue
        if T[j].find_nearest(p)[3]>d and sum(cross(T[j],p,u)%2 for u in DIR)>=2: return True
    return False
L={}; full=set()
for k in K:
    q=H[k].copy(); q.data=H[k].data.copy(); q.name=f'l{k}'; bpy.context.collection.objects.link(q); L[k]=q
    if nm[k] in KEEP: continue
    d=.0005 if nm[k] in FLAT else .012; b=bmesh.new(); b.from_mesh(q.data); hid={v for v in b.verts if inside(v.co,k,d)}
    kill=[f for f in b.faces if all(v in hid for v in f.verts) and inside(f.calc_center_median(),k,d) and all(inside(e.verts[0].co.lerp(e.verts[1].co,u),k,d) for e in f.edges for u in(.25,.5,.75))]
    if nm[k] in FLAT:
        c=sum((v.co for v in b.verts),Vector())/len(b.verts); j=min((j for j in K if j!=k and nm[j] not in FLAT),key=lambda j:T[j].find_nearest(c)[3]); u=T[j].find_nearest(c)[1]
        kill=[f for f in b.faces if f.normal.dot(u)<.05 or f in set(kill)]
    if len(kill)<len(b.faces): bmesh.ops.delete(b,geom=kill,context='FACES')
    bmesh.ops.triangulate(b,faces=b.faces); b.to_mesh(q.data); b.free()
# 軸のまわりに丸い部品（車輪など）は、減らさずに、きれいな円で作り直す。(軸, 角の数, 角を落とす側)
ROUND=dict(wheel=(0,24,1),wheel_front=(0,24,1),wheel_back=(0,24,1),hub=(0,20,1),hub_front=(0,20,1),hub_back=(0,20,1),axle=(0,8,0),axle_front=(0,8,0),axle_back=(0,8,0),shaft=(1,14,0),button1=(1,16,-1),button2=(1,16,-1),button3=(1,16,-1),antenna=(2,14,0))
if n=='robot': ROUND['ear']=(0,22,1)
OPEN=('hub','hub_front','hub_back','button1','button2','button3','ear')      # 体に付く側の面はいらない
def lathe(k):
    ax,N,sd=ROUND[nm[k]]; P=np.array([v.co for v in H[k].data.vertices]); c=(P.max(0)+P.min(0))/2; Q=P-c; j,l=[i for i in range(3) if i!=ax]; r=np.hypot(Q[:,j],Q[:,l]); R=r.max(); h=np.ptp(Q[:,ax])/2
    s_=(np.sign(c[0]) or 1)*sd if ax==0 else sd; e=min(R*.16,h*.6)      # s_: 外側の向き
    z=lambda x:x*(s_ or 1); full=H[k].data; re=r[np.abs(Q[:,ax])>h-1e-4].max()
    pr=[(z(-h),R if nm[k] in OPEN or not sd else re)]+([(z(-h+(R-re)*1.),R)] if nm[k] in KEEP and nm[k] not in OPEN and False else [])+([(z(h-(R-re)),R),(z(h),re)] if sd else [(z(h),R)])
    if nm[k].startswith('wheel'): pr=[(z(-h),R*.97),(z(h-(R-re)*.9),R),(z(h),re)]
    if nm[k] in OPEN and nm[k]!='ear': pr=[(z(-h),R),(z(h),R*.985)]
    b=bmesh.new(); G=[]
    for x,q in pr:
        g=[]
        for i in range(N):
            t=2*math.pi*(i+.5)/N; v=[0,0,0]; v[ax]=x; v[j]=q*math.cos(t); v[l]=q*math.sin(t); g.append(b.verts.new(Vector(v)+Vector(c)))
        G.append(g)
    for p,q in zip(G,G[1:]):
        for i in range(N): b.faces.new((p[i],p[(i+1)%N],q[(i+1)%N],q[i]))
    if sd: b.faces.new(G[-1])
    if sd and nm[k] not in OPEN: b.faces.new(G[0])
    bmesh.ops.triangulate(b,faces=b.faces)
    for f in b.faces:
        f.normal_update(); m=f.calc_center_median()-Vector(c); m2=m.copy(); m2[ax]=0
        o_=Vector([0,0,0]); o_[ax]=m[ax]; w_=o_ if abs(f.normal[ax])>.9 else m2
        if f.normal.dot(w_)<0: f.normal_flip()
    q=L[k]; b.to_mesh(q.data); b.free(); q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons))
fixed={}; me_uv=me.uv_layers[0].name
for k in K:
    if nm[k] in ROUND: lathe(k); fixed[k]=len(L[k].data.polygons)
    elif nm[k] in FLAT: fixed[k]=14
# 三角形の割り当て: 表面積の平方根に比例。小さい部品にも最低限を残す
WT=dict(panda=dict(body=1.05,head=1.15,ear=.85,tail=.95,nose=1.6),plane=dict(nose=1.6,canopy=1.3,wing=.85,body=1.1)).get(n,{})
def area(q): return sum(p.area for p in q.data.polygons)
tri={k:len(L[k].data.polygons) for k in K}; w={k:math.sqrt(area(L[k]))*WT.get(nm[k],1) for k in K}; lo={k:min(tri[k],40) for k in K}
def alloc(s): return {k:fixed.get(k) or int(min(tri[k],max(lo[k],w[k]*s))) for k in K}
a,b_=0,1e5
for _ in range(60):
    m=(a+b_)/2
    if sum(alloc(m).values())>LIM: b_=m
    else: a=m
tg=alloc(a)
def eye(k):
    """目: 軽くした体の面に沿わせた14角の円。どこも体より上に出るまで持ち上げる"""
    P=np.array([v.co for v in H[k].data.vertices]); c=Vector((P.max(0)+P.min(0))/2); j=min((j for j in K if nm[j] not in FLAT),key=lambda j:T[j].find_nearest(c)[3])
    b=bmesh.new(); b.from_mesh(L[j].data); tr=BVHTree.FromBMesh(b); b.free(); u=T[j].find_nearest(c)[1]; u.normalize(); t2=(Vector((0,0,1))-u*u.z).normalized(); t1=t2.cross(u)
    ex=lambda t:np.ptp(P @ np.array(t))/2*.98
    r1,r2=ex(t1),ex(t2)
    def on(a_,b_):
        h=tr.ray_cast(c+t1*a_+t2*b_+u*.25,-u); assert h[0] is not None,('目が体の外',n); return h[0]
    rim=[on(r1*math.cos(q),r2*math.sin(q)) for q in np.arange(14)*2*math.pi/14]; top=on(0,0)+u*max(.006,.2*min(r1,r2)); up=0
    for i in range(14):
        A,B_,C_=top,rim[i],rim[(i+1)%14]
        for x in np.linspace(0,1,9):
            for y in np.linspace(0,1-x,9):
                p=A*(1-x-y)+B_*x+C_*y; h=tr.ray_cast(p+u*.25,-u); up=max(up,(h[0]-p).dot(u))
    up+=.005; b=bmesh.new(); vs=[b.verts.new(p+u*up) for p in rim]; ct=b.verts.new(top+u*up)
    for i in range(14):
        f=b.faces.new((ct,vs[i],vs[(i+1)%14])); f.normal_update()
        if f.normal.dot(u)<0: f.normal_flip()
    b.to_mesh(L[k].data); b.free(); print('目',n,'持ち上げ',round(up,4),'大きさ',round(r1,3),round(r2,3))
for k in sorted(K,key=lambda k:nm[k] in FLAT):
    q=L[k]; bpy.context.view_layer.objects.active=q
    if nm[k] in FLAT: eye(k)
    elif k not in fixed:
        if tri[k]>tg[k]:
            m=q.modifiers.new('d','DECIMATE'); m.ratio=tg[k]/tri[k]; bpy.ops.object.modifier_apply(modifier='d')
        b=bmesh.new(); b.from_mesh(q.data); bmesh.ops.dissolve_degenerate(b,dist=.0005,edges=b.edges); bmesh.ops.triangulate(b,faces=b.faces); b.to_mesh(q.data); b.free()
    q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons))
    if not q.data.uv_layers: q.data.uv_layers.new(name=me_uv)
    if k in fixed:      # 作り直した部品に、部品名のグループと番号を付け直す
        g=max(((g.group,) for v in H[k].data.vertices for g in v.groups),key=lambda x:1)[0]; q.vertex_groups[g].add(list(range(len(q.data.vertices))),1.,'REPLACE')
        at=q.data.attributes.get('pid') or q.data.attributes.new('pid','FLOAT','POINT'); at.data.foreach_set('value',[float(k)]*len(q.data.vertices))
    m=q.modifiers.new('n','DATA_TRANSFER'); m.object=H[k]; m.use_loop_data=True; m.data_types_loops={'CUSTOM_NORMAL'}; m.loop_mapping='POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n')
bpy.data.objects.remove(o)
# 新しい UV
bpy.ops.object.select_all(action='DESELECT')
for k in K: L[k].select_set(True)
bpy.context.view_layer.objects.active=L[K[0]]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
# 焼き直し: 同じ部品どうしで写す
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=1
mh=bpy.data.materials.new('h'); mh.use_nodes=True; N=mh.node_tree.nodes; N.clear(); ou=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); tx=N.new('ShaderNodeTexImage'); mh.node_tree.links.new(em.outputs[0],ou.inputs[0]); mh.node_tree.links.new(tx.outputs[0],em.inputs[0])
ml=bpy.data.materials.new('l'); ml.use_nodes=True; ti=ml.node_tree.nodes.new('ShaderNodeTexImage'); ml.node_tree.nodes.active=ti
for k in K:
    for q,m in((H[k],mh),(L[k],ml)): q.data.materials.clear(); q.data.materials.append(m)
def load(p):
    i=bpy.data.images.load(p); i.colorspace_settings.name='Non-Color'; return i
def bake(src,closest):
    tx.image=src; tx.interpolation='Closest' if closest else 'Linear'
    i=bpy.data.images.new('b',TEX,TEX,alpha=True,float_buffer=True,is_data=True); i.generated_color=(0,0,0,0); ti.image=i
    for j,k in enumerate(K):
        bpy.ops.object.select_all(action='DESELECT'); H[k].select_set(True); L[k].select_set(True); bpy.context.view_layer.objects.active=L[k]
        for z in K: H[z].hide_render=bool(z!=k)
        bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,cage_extrusion=.03,max_ray_distance=.09,margin=0,use_clear=j==0)
    a=np.empty(TEX*TEX*4,np.float32); i.pixels.foreach_get(a); return a.reshape(TEX,TEX,4)
one=bpy.data.images.new('one',4,4,is_data=True); one.pixels.foreach_set(np.ones(64,np.float32)); cov=bake(one,True)[...,0]>.5
from scipy.ndimage import distance_transform_edt as D
ix=D(~cov,return_distances=False,return_indices=True); R={}
for s,c in(('',False),('_base',False),('_zone',True)):
    a=bake(load(HI+n+s+'.png'),c)[...,:3][ix[0],ix[1]]
    if c: j=a.argmax(-1); a=np.eye(3)[j]*(a.max(-1,keepdims=True)>.5)
    R[s]=np.clip(a,0,1); Image.fromarray(np.round(R[s][::-1]*255).astype(np.uint8)).save(OUT+n+s+'.png',optimize=True)
shutil.copy(HI+n+'_iro.json',OUT+n+'_iro.json')
for k in K: bpy.data.objects.remove(H[k])
bpy.ops.object.select_all(action='DESELECT')
for k in K: L[k].select_set(True)
bpy.context.view_layer.objects.active=L[K[0]]; bpy.ops.object.join(); o=bpy.context.object; o.name=n
im=bpy.data.images.load(OUT+n+'.png'); im.pack(); m2=bpy.data.materials.new(n); m2.use_nodes=True; b=m2.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.62; x=m2.node_tree.nodes.new('ShaderNodeTexImage'); x.image=im; m2.node_tree.links.new(x.outputs[0],b.inputs['Base Color'])
o.data.materials.clear(); o.data.materials.append(m2)
for uv in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(uv)
z=min(v.co.z for v in o.data.vertices); print('TRI',n,len(o.data.polygons),'下端',round(z,3),'絵の埋まり',round(cov.mean(),2),'部品',{nm[k]:len([1 for p in L[k].data.polygons]) if False else tg[k] for k in K})
for a in('lp',):
    if o.data.attributes.get(a): o.data.attributes.remove(o.data.attributes[a])
bpy.ops.wm.save_as_mainfile(filepath=OUT+n+'.blend',compress=True)
if o.data.attributes.get('pid'): o.data.attributes.remove(o.data.attributes['pid'])
bpy.ops.export_scene.gltf(filepath=OUT+n+'.glb',use_selection=True,export_format='GLB')
J=json.load(open(HI+n+'_cam.json')); c=toy.Cam(J['yaw'],J['pitch'],J['x0'],J['g0'],tuple(J['crop']))
toy.FAST=False; toy.shoot_ref(o,c,500); sc.cycles.samples=16; toy.shoot(o,[0,90,180],res=300)
