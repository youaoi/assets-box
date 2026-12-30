import sys; from toy import *; import toy,json
from crops import B
from PIL import Image
toy.CROPS.update(B)
REF=json.load(open(os.path.join(toy.HERE,'iro17.json')))      # 部品の色。{'x,y,r': [R,G,B]}（名前は pick の引数）
T=Matrix.Translation; R=lambda x=0,y=0,z=0:Euler([math.radians(a) for a in(x,y,z)]).to_matrix().to_4x4()
COL=json.load(open(os.path.join(toy.HERE,'col.json'))); PICKS=[]
def pick(x,y,r=5,k=1):
    """部品の色。描いたあとの明るさに合わせて col.json の倍率をかける"""
    PICKS.append((x,y,r)); return np.clip(np.array(REF[f'{x},{y},{r}'])/255*COL.get(f'{x},{y}',[1,1,1]),0,1)
WOODAT=dict(angler=(370,222),hippo=(700,248),platypus=(938,205),jelly=(1268,230),bat=(150,478),rhino=(600,385),panda=(1212,438),truck=(200,680),racer=(474,740),dino=(655,690),plane=(450,993),robot=(986,967))
CREAM=C(240,200,150); BROWN=C(108,82,64)
def tone(a,b):
    """b の明るさだけを a の色みに移す。同じ塗り場所の2色は色みをそろえないと、色替えで濁る"""
    l=np.array([.3,.59,.11]); return np.clip(a*float(np.clip((b@l)/(a@l),.6,1.18)),0,1)
def V(b): 
    for v in b.verts: v.co=Vector((v.co.x,v.co.z,v.co.y))
    return b
def vloft(st,seg=22,n=2.3,cap=0):
    """縦に積む輪切り (z, y0, y1, 半幅)"""
    return V(loft(st,seg,n))
def rev(prof,seg=28): return V(loft([(z,-r,r,r) for r,z in prof],seg,2))
def cyl(r,h,b=.02,seg=22): return rev([(max(r-b,.01),-h/2),(r-b*.3,-h/2+b*.3),(r,-h/2+b),(r,h/2-b),(r-b*.3,h/2-b*.3),(max(r-b,.01),h/2)],seg)
def rpoly(P,r,k=3):
    P=[np.array(p,float) for p in P]; o=[]; m=len(P)
    for i in range(m):
        a,b,c=P[i-1],P[i],P[(i+1)%m]; u=(a-b)/np.linalg.norm(a-b); w=(c-b)/np.linalg.norm(c-b)
        s,e=b+u*r,b+w*r
        for t in np.linspace(0,1,k+1): o.append((1-t)**2*s+2*t*(1-t)*b+t*t*e)
    return o
def tube(path,ra,rb,up,seg=12,n=2,sub=5):
    """path に沿う管。up: 断面の rb 方向"""
    P=np.array(path,float); m=len(P); Q=[]
    for i in range(m-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,m-1)]
        for t in np.linspace(0,1,sub,endpoint=False): Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    Q.append(P[-1]); bm=bmesh.new(); Rg=[]; up=np.array(up,float)
    T0=[(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]) for i in range(len(Q))]; T0=[v/np.linalg.norm(v) for v in T0]
    def ring(q,t,k):
        s=np.cross(t,up); s/=np.linalg.norm(s); g=[]
        for j in range(seg):
            a=2*math.pi*j/seg; ca,sa=math.cos(a),math.sin(a); f=(abs(ca)**n+abs(sa)**n)**(-1/n)
            g.append(bm.verts.new(q+s*ra*k*ca*f+up*rb*k*sa*f))
        return g
    e=min(ra,rb)*.35
    Rg.append(ring(Q[0]-T0[0]*0,T0[0],.72)); Rg.append(ring(Q[0]+T0[0]*e,T0[0],1))
    for q,t in zip(Q[1:-1],T0[1:-1]): Rg.append(ring(q,t,1))
    Rg.append(ring(Q[-1]-T0[-1]*e,T0[-1],1)); Rg.append(ring(Q[-1],T0[-1],.72))
    for a,b in zip(Rg,Rg[1:]):
        for i in range(seg): bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]))
    for g in(Rg[0],Rg[-1]): bm.faces.new(g)
    bmesh.ops.poke(bm,faces=bm.faces[-2:]); return bm
def inpoly(x,y,P):
    r=np.zeros(len(x),bool); m=len(P)
    for i in range(m):
        (x1,y1),(x2,y2)=P[i-1],P[i]
        if y1==y2: continue
        r^=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1)+x1)
    return r
def segd(x,y,a,b):
    a,b=np.array(a,float),np.array(b,float); q=np.stack([x,y],1); h=np.clip(((q-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(q-a-h[:,None]*(b-a),axis=1)
def px(c,p,o=(0,0,0)):
    w=p+np.array(o); w=w.copy(); w[:,0]=np.abs(w[:,0]); return c.proj(w)
def unY(c,x,y,Y):
    X=((x-c.x0)/c.U-Y*c.s)/c.c; return X,((c.g0-y)/c.U-c.sp*(Y*c.c-X*c.s))/c.cp
FY=Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))      # plate の厚みを Y へ、輪郭 (X,Z)
UP=Matrix(((0,1,0,0),(0,0,1,0),(1,0,0,0),(0,0,0,1)))      # 厚みを Z へ、輪郭 (X,Y)
def st5(*rows,N=15,cap=.04): 
    a=[np.array(r,float) for r in rows]; return smooth_stations(*a,N,cap)
def tuck(t,srcs,body,zt):
    """足の上のほうを胴の中に収める。zt: 胴の幅がいっぱいになる高さ"""
    bm=bmesh.new(); bm.from_mesh(t.parts[body][0].data); tr=BVHTree.FromBMesh(bm); bm.free()
    for (k,sg,_),(o,*_) in zip(t.info,t.parts):
        if k not in srcs: continue
        for v in o.data.vertices:
            p=v.co.copy(); u=min(1,max(0,(p.z-zt+.14)/.14)); q=Vector((p.x,p.y,max(p.z,zt))); l,n,_,d=tr.find_nearest(q)
            if u>0 and (q-l).dot(n)>-.015:
                e=(l-n*.015-q)*u
                if p.z<zt: e.z=0
                v.co=p+e
def fuse(t,srcs,col,vox=.02,tris=2200,sm=6,zt=.34):
    """いくつかの部品を1つの木の塊にまとめ、つなぎ目をなめらかにする。色は全体の座標で塗る"""
    if any(a.startswith('fit') for a in sys.argv): return
    tuck(t,(1,2),0,zt)
    ix=[k for k,i in enumerate(t.info) if i[0] in srcs]; bm=bmesh.new()
    for k in ix: bm.from_mesh(t.parts[k][0].data)
    me=bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('f',me); bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; bpy.ops.object.modifier_apply(modifier='r')
    m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=sm; bpy.ops.object.modifier_apply(modifier='s')
    m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/(2*len(o.data.polygons))); bpy.ops.object.modifier_apply(modifier='d')
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_degenerate(bm,dist=.004,edges=bm.edges); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    me=o.data; z=min(v.co.z for v in me.vertices)
    for v in me.vertices: v.co.z-=z*max(0,1-v.co.z/.3)
    while me.attributes.get('lp'): me.attributes.remove(me.attributes['lp'])
    while me.attributes.get('pid'): me.attributes.remove(me.attributes['pid'])
    a=me.attributes.new('lp','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',[c for v in me.vertices for c in v.co]); me.attributes.new('pid','FLOAT','POINT')
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    for k in ix: bpy.data.objects.remove(t.parts[k][0])
    t.fused=srcs; f=t.parts[ix[0]]; t.parts=[(o,col,f[2],f[3])]+[p for k,p in enumerate(t.parts) if k not in ix]
    for k,p in enumerate(t.parts): d=p[0].data; d.attributes['pid'].data.foreach_set('value',[float(k+1)]*len(d.vertices))
def feet(z,body):
    return lambda p:mix((p[:,2]<z)&(p[:,1]<.72),CREAM,body if isinstance(body,np.ndarray) else body(p))
def sweep(st,seg=24,n=2.4,sub=3):
    """曲がった軸に沿う輪切り (y, z, 進む向きの角度, 半分の厚み, 半幅)"""
    S_=np.array(st,float); m=len(S_); Q=[]
    for i in range(m-1):
        a,b,c,d=S_[max(i-1,0)],S_[i],S_[i+1],S_[min(i+2,m-1)]
        for t in np.linspace(0,1,sub,endpoint=False): Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    Q.append(S_[-1]); bm=bmesh.new(); G_=[]
    for y,z,a,h,w in Q:
        a=math.radians(a); ny,nz=math.sin(a),-math.cos(a); g=[]
        for j in range(seg):
            q=2*math.pi*j/seg; ca,sa=math.cos(q),math.sin(q); f=(abs(ca)**n+abs(sa)**n)**(-1/n)
            g.append(bm.verts.new((w*ca*f,y+ny*h*sa*f,z+nz*h*sa*f)))
        G_.append(g)
    for A,B_ in zip(G_,G_[1:]):
        for i in range(seg): bm.faces.new((A[i],A[(i+1)%seg],B_[(i+1)%seg],B_[i]))
    for g in(G_[0],G_[-1]):
        v=bm.verts.new(sum((x.co for x in g),Vector())/seg)
        for i in range(seg): bm.faces.new((g[i],g[(i+1)%seg],v))
    return bm
def leg(w,d,h,b):
    """高さ方向にも頂点を持つ角丸の足"""
    e=(b*.3,b*.12); m=[(-h/2,.62*b),(-h/2+b*.3,.2*b),(-h/2+b,0)]+[(z,0) for z in np.linspace(-h/2+.10,h/2,9)]
    bm=bmesh.new(); R_=[]
    base=np.array(rpoly([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],b*1.25,3))
    f=[]
    for i in range(len(base)):
        a,c=base[i],base[(i+1)%len(base)]; f.append(a); L=np.linalg.norm(c-a)
        if L>.08: f+= [a+(c-a)*u for u in(1/3,2/3)]
    f=np.array(f)
    for z,i in m:
        k=1-2*i/min(w,d); R_.append([bm.verts.new((x*k,y*k,z)) for x,y in f])
    for A,B_ in zip(R_,R_[1:]):
        for i in range(len(f)): bm.faces.new((A[i],A[(i+1)%len(f)],B_[(i+1)%len(f)],B_[i]))
    bm.faces.new(R_[0][::-1]); bm.faces.new(R_[-1]); return bm
def quad_legs(t,X,Ys,w,h,z,col,b=.034,d=None):
    h=.46
    for y in Ys:
        o=(X,y,h/2); t.add(leg(w,d or w,h,b),(lambda p:mix(p[:,2]+h/2>z,col,CREAM)) if z else solid(col),T(o),True,grain=1)
# ---------------------------------------------------------------- 動物
def hippo():
    t=Toy('hippo'); c=Cam(52,8,681.5,254,B['hippo']); P=pick(760,150); K=pick(640,185); E=pick(640,60); E=tone(K,E)
    t.add(loft(st5([-.11,.05,.2,.38,.52,.62,.665],[.2]*7,[.66,.76,.80,.81,.76,.66,.56],[.315,.322,.322,.322,.32,.31,.28],N=14),28,3.4,8),solid(P))
    quad_legs(t,.21,(0,.51),.222,.25,.165,P)
    back=lambda k:lambda p:Vector((p.x,p.y*(k if p.y>0 else 1),p.z))      # 後ろ側だけ厚くする
    t.add(sq(.31,.25,.32,2.6,9,back(1.6)),solid(P),T((0,-.057,.605)))
    t.add(sq(.33,.205,.215,3,9,back(1.9)),solid(K),T((0,-.29,.475)))
    t.add(plate([(.122*math.cos(a),.122*math.sin(a)) for a in np.linspace(0,2*math.pi,16,endpoint=False)],.10,.022,3),lambda p:mix(p[:,0]>-.02,E,P),T((.215,.01,.905))@FY@R(0,180,0),True,grain=2)
    c.eye(t,5,675.5,115.5,.026); NOS=solid(C(120,70,58)); NOS.nograin=True; p,n=c.hit(t,6,636,159); t.add(sq(.02,.02,.005,2,4),NOS,T(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4(),True)
    for (k,_,_),(o,*_) in zip(t.info,t.parts):
        if k>2:
            for v in o.data.vertices: v.co.y-=.06      # 頭全体を少し前へ
    fuse(t,(0,1,2),feet(.165,P)); t.zones=dict(main=[P],sub=[K,E],wood=[CREAM]); return t,c
def rhino():
    t=Toy('rhino'); c=Cam(52,8,677,514,B['rhino']); G=pick(770,430)
    t.add(loft(st5([-.11,.05,.2,.38,.52,.63,.69],[.2]*7,[.64,.74,.775,.78,.73,.62,.50],[.315,.322,.322,.322,.32,.31,.28],N=14),28,3.4,8),solid(G))
    quad_legs(t,.21,(0,.53),.222,.25,.13,G)
    t.add(loft(st5([-.51,-.40,-.28,-.15,-.03,.06],[.38,.33,.315,.305,.32,.38],[.56,.66,.77,.86,.89,.84],[.16,.23,.275,.30,.31,.27],N=14,cap=.05),26,2.6),solid(G))
    t.add(vloft([(z,y-r,y+r,r) for z,y,r in((.55,-.44,.10),(.585,-.45,.133),(.62,-.46,.137),(.70,-.47,.118),(.78,-.48,.092),(.86,-.487,.066),(.90,-.49,.05),(.925,-.49,.028))],20,2),solid(CREAM),grain=2)
    t.add(plate([(.105*math.cos(a),.125*math.sin(a)) for a in np.linspace(0,2*math.pi,16,endpoint=False)],.10,.024,3),solid(G),T((.19,.0,.91))@FY,True,grain=2)
    c.eye(t,5,656,403,.026); fuse(t,(0,1,2),feet(.13,G)); t.zones=dict(main=[G],wood=[CREAM]); return t,c
def platypus():
    t=Toy('platypus'); c=Cam(42,9,964,255,B['platypus']); W=pick(1000,170); G=pick(900,185)
    def bc(p):
        x,y=px(c,p); return mix((y>191)&(x<np.interp(y,[191,194,200,212,225,240,256],[925,945,965,980,991,998,1002]))&(p[:,1]<.2)&~((np.abs(p[:,0])>.2)&(p[:,2]<.2)),CREAM,W)
    t.add(loft(st5([-.34,-.22,-.05,.12,.28,.42,.55],[.18,.08,.05,.06,.07,.09,.16],[.60,.76,.865,.85,.755,.60,.38],[.15,.245,.30,.31,.29,.24,.15],N=22,cap=.06),30,2.2),bc)
    for y in(0,.39): t.add(leg(.20,.20,.34,.055),solid(W),T((.24,y,.17)),True,grain=1)
    def bf(p):
        u=(p.y+.215)/.43; k=.50+.5*u; return Vector((p.x*(1-.10*(abs(u-.5)*2)**2),p.y,(p.z+.13)*k*1.04+.30))
    t.add(rbox(.42,.43,.26,.08,5,bf),solid(G),T((0,-.53,0)))
    a=math.radians(21); M=Matrix(((0,1,0,0),(-math.sin(a),0,math.cos(a),.42),(math.cos(a),0,math.sin(a),.14),(0,0,0,1)))
    t.add(plate([(-.12,0),(-.17,.25),(-.205,.45),(-.21,.6),(-.185,.74),(-.13,.83),(-.05,.865),(.05,.865),(.13,.83),(.185,.74),(.21,.6),(.205,.45),(.17,.25),(.12,0)],.13,.03,3),solid(W),M,grain=2)
    c.eye(t,0,963,155,.027); t.flat=1; fuse(t,(0,1,2,4),bc,zt=.30); t.zones=dict(main=[W],sub=[G],wood=[CREAM]); return t,c
def jelly():
    t=Toy('jelly'); c=Cam(25,9,1291,246,B['jelly']); L=pick(1300,110); S=pick(1330,220); S=tone(L,S)
    pr=[(.40,.415),(.47,.42),(.515,.435),(.53,.465),(.525,.52),(.505,.59),(.47,.67),(.415,.755),(.34,.84),(.25,.91),(.15,.962),(.05,.985)]
    t.add(rev(pr,32),solid(L),grain=0)
    for i in range(8):
        a=math.radians(45*i); dx,dy=math.sin(a),-math.cos(a); q=[]
        b=rev([(.045,0),(.085,.02),(.108,.06),(.113,.11),(.105,.2),(.093,.32),(.085,.43)],14)
        for v in b.verts: r=.44-.36*v.co.z; v.co.x+=dx*r; v.co.y+=dy*r
        t.add(b,solid(CREAM if i==0 else S),grain=2)
    p,n=c.hit(t,0,1286,136); t.add(sq(.026,.034,.006,2,4),DARK,T(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4(),True)
    t.zones=dict(main=[L,S],wood=[CREAM]); return t,c
def bat():
    t=Toy('bat'); c=Cam(12,7,157,523,B['bat']); W=pick(150,425); I=pick(235,370); P=pick(240,460)
    def bc(p): return mix(((p[:,0]/.19)**2+((p[:,2]-.02)/.165)**2<1)&(p[:,1]<0),CREAM,W)
    t.add(sq(.235,.20,.235,2.2,9),bc,T((0,0,.30)),grain=2)
    t.add(sq(.275,.24,.215,2.35,9),solid(W),T((0,0,.615)))
    t.add(rbox(.19,.21,.17,.05,3),solid(W),T((.108,-.01,.085)),True,grain=2)
    er=[(196,392),(178,358),(190,335),(208,321),(230,315),(246,322),(253,342),(251,368),(240,390),(224,404),(208,412)]
    q=[unY(c,x,y,0) for x,y in er]; ip=[unY(c,x,y,-.045) for x,y in((192,372),(205,346),(222,331),(240,325),(250,335),(254,360),(247,386),(230,404),(205,415))]
    t.add(plate(q,.09,.022,3),lambda p:mix(inpoly(p[:,1],p[:,2],ip)&(p[:,0]<-.02),I,W),FY,True,grain=2)
    wg=[(185,470),(200,440),(212,424),(225,413),(240,409),(255,413),(270,425),(282,445),(290,466),(294,482),(289,486),(278,483),(262,486),(249,493),(238,502),(224,498),(208,498),(190,505)]
    q=[unY(c,x,y,.05) for x,y in wg]; ln=[unY(c,x,y,.015) for x,y in((180,470),(203,449),(217,435),(236,424),(246,425),(259,438),(273,461),(285,484),(300,500))]
    t.add(plate(q,.075,.018,2),lambda p:mix((p[:,2]<np.interp(p[:,1],[a for a,b in ln],[b for a,b in ln]))&(p[:,0]<.02),P,W),T((0,.05,0))@FY,True,grain=2)
    c.eye(t,1,166.5,402,.025); t.zones=dict(main=[W],sub=[P],wood=[CREAM,I]); return t,c
def panda():
    t=Toy('panda'); c=Cam(28.5,6.3,1238.8,521.5,B['panda']); O=pick(1230,365); D=pick(1260,480); M=pick(1370,440); M=tone(O,M); rp=lambda L:[(1140+x/6,300+y/6) for x,y in L]
    t.add(loft(st5([-.135,-.06,.08,.25,.42,.54,.645],[.14]*7,[.42,.46,.475,.47,.455,.42,.33],[.235,.27,.283,.287,.283,.27,.215],N=13),26,2.8,6),solid(D))
    for y in(.005,.525): t.add(leg(.232,.235,.36,.055),solid(D),T((.171,y,.18)),True,grain=1)
    H=(0,-.063,.662); ck=[]
    def hs(p):
        z=p.z/.28; k=1-.15*z-.095*z*z; return Vector((p.x*k*1.02,p.y*(1.7 if p.y>0 else 1)*(1-.06*z-.05*z*z),p.z if z>0 else p.z*(1-.05*(p.x/.45)**2)))
    def hc(p):
        w=p+np.array(H); return mix((p[:,1]<.05)&inpoly(np.abs(w[:,0]),w[:,2],ck),CREAM,O)
    t.add(sq(.436,.262,.285,2.35,12,hs),hc,T(H))
    ck+=[(h.x,h.z) for h in (c.hit(t,5,*q)[0] for q in spline(rp([(636,545),(655,508),(700,502),(755,528),(815,582),(862,645),(893,710),(902,765),(888,812),(845,846),(775,869),(690,885),(706,850),(719,795),(719,735),(705,672),(676,625),(648,585)]),6)) if h]
    sn=sq(.160,.125,.142,2.15,8,lambda p:Vector((p.x*(1-.10*p.z/.142),p.y,p.z)))
    t.add(sn,solid(CREAM),T((0,-.262,.520)))
    q=[unY(c,x,y,0) for x,y in rp([(680,238),(740,185),(820,135),(900,107),(965,104),(1020,135),(1053,200),(1065,275),(1062,360),(1050,445),(1033,510),(1012,530),(960,490),(880,430),(790,350),(720,290)])]
    ip=[unY(c,*z,-.05) for z in spline(rp([(745,300),(790,262),(845,233),(890,223),(928,238),(943,285),(943,345),(935,405),(922,455),(850,440),(780,370)]),6)]
    t.add(plate(q,.125,.036,3),lambda p:mix(inpoly(p[:,1],p[:,2],ip)&(p[:,0]<-.036),M,CREAM),T((0,.05,0))@FY,True,grain=2)
    a,b=Vector((.05,.62,.20)),Vector((.18,1.225,.48)); ax=(b-a); L=ax.length; QM=T((a+b)/2)@ax.to_track_quat('Z','Y').to_matrix().to_4x4()
    def tc(p):
        u=p[:,2]/L+.5; return np.where(((u<.36)|((u>.56)&(u<.75)))[:,None],CREAM,M)
    t.add(sq(.243,.243,L/2+.05,2.25,9),tc,QM,grain=2)
    p,n=c.hit(t,5,1140+582/6,300+626/6); t.add(sq(.0215,.029,.005,2,4),DARK,T(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4(),True)
    p,n=c.hit(t,6,1140+376/6,300+706/6); t.add(sq(.0385,.022,.035,2.2,5,lambda p:Vector((p.x*(1+.18*p.z/.035),p.y,p.z))),DARK,T((0,p.y,p.z)))
    fuse(t,(0,1,2),solid(D),zt=.27); t.zones=dict(main=[O,M],sub=[D],wood=[CREAM]); return t,c
def dino():
    t=Toy('dino'); c=Cam(55,8,682,782.5,B['dino']); G=pick(720,710); S=pick(764,672,4,1.0); S=tone(G,S)
    def col(o):
        def f(p):
            x,y=px(c,p,o); w=p+np.array(o); w[:,0]=np.abs(w[:,0]); r=mix((x<np.interp(y,[608,614,625,660,690,710,735,755],[640,655,659,661,665,670,676,676]))&(y>611)&(w[:,1]<.0)&(w[:,2]<.9),CREAM,G)
            for a,b,ra,rb in((732,660,11,6.5),(764,672,15,10.5),(790,675,6,7),(766,652,8,3)): r[(((x-a)/ra)**2+((y-b)/rb)**2<1)&(w[:,1]>.1)&(w[:,0]>.035)]=S
            return r
        return f
    t.add(loft(st5([-.19,-.05,.12,.36,.55,.70,.85,1.0,1.08],[.21,.2,.2,.2,.19,.10,.05,.05,.08],[.50,.60,.665,.69,.62,.47,.32,.215,.17],[.19,.27,.292,.30,.285,.225,.155,.10,.06],N=20),26,2.5,3.5),col((0,0,0)))
    quad_legs(t,.187,(0,.47),.205,.25,.127,G)
    t.add(sweep([(-.06,.22,92,.12,.16),(-.075,.34,93,.19,.205),(-.085,.48,93,.185,.19),(-.105,.60,93,.165,.17),(-.115,.72,92,.152,.158),(-.12,.84,94,.148,.152),(-.13,.94,105,.148,.155),(-.175,1.025,135,.155,.17),(-.27,1.05,165,.158,.185),(-.36,1.035,180,.143,.172),(-.435,1.015,185,.118,.143),(-.475,1.0,185,.08,.10),(-.49,.997,185,.03,.04)]),col((0,0,0)),grain=2)
    c.eye(t,len(t.parts)-1,647,581.5,.026); fuse(t,(0,1,2,3),feet(.127,col((0,0,0))),tris=3200,sm=4); t.zones=dict(main=[G,S],wood=[CREAM]); return t,c
def angler():
    t=Toy('angler'); c=Cam(45,8,417,256,B['angler']); O=pick(420,150); W2=C(222,170,112)
    def bc(p):
        x,y=px(c,p,(0,0,.39)); return mix(y>np.interp(x,[330,345,352,365,385,400,420,440,455,480,510],[172,173,175,180,190,200,214,227,235,246,256]),CREAM,O)
    t.add(sq(.455,.47,.39,2.12,12,lambda p:Vector((p.x,p.y,max(p.z,-.383)))),bc,T((0,0,.39)))
    pth=[(0,)+tuple(c.un(x,y,0)) for x,y in((406,112),(405,88),(399,68),(386,55),(367,50),(349,55),(337,67),(330,84),(328,95))]
    t.add(tube(pth,.052,.052,(1,0,0),12,2,3),solid(W2),grain=0)
    Y,Z=c.un(327,106,0); t.add(sq(.123,.123,.123,2,7),solid(CREAM),T((0,Y,Z)))
    def fin(pts,lines,X,th,mirror=False,rot=None):
        q=[c.un(x,y,X) for x,y in pts]; ls=[(c.un(*a,X),c.un(*b,X)) for a,b in lines]
        def f(p):
            r=np.broadcast_to(CREAM,p.shape).copy()
            for a,b in ls: r[(segd(p[:,1],p[:,2],a,b)<.0055)]=C(150,100,60)
            return r
        t.add(plate(q,th,.024,3),f,T((X-th/2,0,0)),mirror,grain=1)
    fin([(462,118),(468,103),(478,91),(490,82),(501,86),(508,99),(510,115),(508,135),(502,147),(484,146),(466,140),(455,126)],[((471,118),(501,90)),((478,124),(506,106)),((487,134),(508,125))],.05,.10)
    fin([(507,168),(514,152),(526,139),(537,133),(546,138),(551,152),(551,175),(548,197),(542,211),(533,217),(520,212),(490,203),(472,196),(472,180),(490,176)],[((515,171),(549,150)),((511,179),(549,174)),((511,186),(546,199))],.05,.10)
    ex=lambda y,z:.455*math.sqrt(max(.35,1-(y/.47)**2-((z-.39)/.39)**2))
    def on(x,y):
        X=.45
        for _ in range(8): Y,Z=c.un(x,y,X); X=ex(Y,Z)+.085
        return Y,Z
    q=[on(x,y) for x,y in((463,181),(474,181),(487,187),(500,195),(506,206),(505,225),(498,237),(486,242),(472,239),(460,231),(455,220),(457,203))]
    ls=[(on(*a),on(*b)) for a,b in(((467,196),(502,217)),((463,208),(493,233)))]
    def ff(p):
        k=np.broadcast_to(CREAM,p.shape).copy()
        for a,b in ls: k[(segd(p[:,1],p[:,2],a,b)<.0055)]=C(150,100,60)
        return k
    b=plate(q,.10,.024,3)
    bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); x0=min(v.co.x for v in b.verts)
    for v in b.verts: v.co.x+=ex(v.co.y,v.co.z)-.015-x0
    t.add(b,ff,mirror=True,grain=1)
    c.eye(t,0,397,168,.026); t.zones=dict(main=[O],wood=[CREAM,W2,C(150,100,60)]); return t,c
# ---------------------------------------------------------------- 乗り物・おもちゃ
def wheel(t,X,Y,r,w,hub,mirror=True):
    M=T((X,Y,r))@R(0,90,0); t.add(cyl(r,w,.035,24),solid(BROWN),M,mirror,grain=0); t.add(cyl(hub,.03,.008,18),solid(CREAM),T((X+w/2,Y,r))@R(0,90,0),mirror,grain=0)
def truck():
    t=Toy('truck'); c=Cam(49,13.5,154,771,B['truck']); Yl=pick(75,725); BL=pick(95,665)
    prof=rpoly([(-.50,.19),(-.12,.19),(-.12,.865),(-.32,.865),(-.50,.54)],.035)
    def cc(p):
        y,z,x=p[:,1],p[:,2],np.abs(p[:,0]); u=(z-.54)/.325; f=(y<-.5+u*.18+.03)
        m=f&(x<.25)&(u>.07)&(u<.86); m2=f&(x<.258)&(u>.045)&(u<.885); r=mix(m2,C(120,100,60),Yl); r[m]=BL; return r
    t.add(plate(prof,.64,.035,1),cc,grain=0)
    t.add(rbox(.64,.64,.66,.04,3),solid(CREAM),T((0,.28,.617)),grain=1)
    t.add(rbox(.42,.72,.12,.02,2),solid(Yl*.92),T((0,.12,.235)),grain=1)
    for y in(-.222,.36): wheel(t,.30,y,.2,.14,.105)
    t.flat=1
    t.zones=dict(main=[Yl,Yl*.92],wood=[CREAM]); return t,c
def racer():
    t=Toy('racer'); c=Cam(36,12.2,440,765,B['racer']); G=pick(430,690); O=pick(450,645); ST=pick(366,712)
    t.add(loft(st5([-.50,-.39,-.24,-.04,.16,.31,.46,.57],[.10,.07,.065,.065,.07,.09,.16,.27],[.30,.42,.52,.575,.60,.61,.56,.47],[.20,.25,.262,.245,.225,.205,.17,.12],N=17,cap=.06),26,2.5),lambda p:mix((np.abs(p[:,0])<.105)&(p[:,1]<-.06),ST,G))
    t.add(sq(.18,.175,.2,2.1,8),solid(O),T((0,.10,.55)))
    t.add(rbox(.59,.14,.10,.035,3),solid(CREAM),T((0,.51,.715)),grain=0)
    t.add(rbox(.075,.085,.2,.012,2),solid(CREAM),T((.135,.49,.60)),True,grain=2)
    wheel(t,.334,-.30,.228,.14,.095); wheel(t,.334,.346,.245,.14,.105); [t.add(cyl(.045,.66,.01,14),solid(BROWN),T((0,y,z))@R(0,90,0),grain=0) for y,z in((-.30,.228),(.346,.245))]; t.flat=1; t.zones=dict(main=[G],sub=[O],wood=[ST,CREAM]); return t,c
def top():
    t=Toy('top'); c=Cam(45,9.5,992,777,B['top']); RD=pick(990,730); BL=pick(990,660,4); Yl=pick(990,683)
    def f(p):
        z=p[:,2]; r=np.empty(p.shape); r[:]=RD; r[z>.497]=Yl; r[z>.622]=BL; r[z>.7055]=pick(945,637,4); r[z<.122]=CREAM; return r
    t.add(rev([(.02,0),(.05,.012),(.085,.05),(.137,.108),(.145,.125),(.24,.21),(.34,.30),(.43,.385),(.49,.455),(.522,.51),(.53,.56),(.518,.605),(.49,.65),(.46,.685),(.435,.705),(.42,.711)],36),f,grain=0)
    t.add(cyl(.09,.24,.006,20),solid(CREAM),T((0,0,.79)),grain=2)
    t.add(rev([(.075,.855),(.095,.865),(.108,.91),(.119,.97),(.12,1.03),(.105,1.075),(.075,1.10),(.03,1.108)],24),solid(RD),grain=2); t.zones=dict(main=[RD],sub=[Yl],wood=[C(246,212,168),pick(945,637,4),CREAM]); return t,c
def blocks():
    t=Toy('blocks'); c=Cam(24,7.3,1250.6,777,B['blocks']); RD=pick(1220,745); BL=pick(1235,675); Yl=pick(1250,610); G=pick(1335,750)
    t.add(rbox(.67,.56,.36,.06,4),solid(RD),T((0,0,.18)),grain=0)
    t.add(rbox(.55,.54,.34,.055,4),solid(BL),T((.06,-.005,.53)),grain=2)
    t.add(plate(rpoly([(-.235,.70),(.415,.70),(.09,1.135)],.05,4),.50,.03,1),solid(Yl),T((0,-.01,0))@FY,grain=1)
    t.add(cyl(.2,.60,.02,28),solid(G),T((.60,-.05,.2))@R(90,0,5),grain=2); t.zones=dict(main=[RD],sub=[BL]); return t,c
def plane():
    t=Toy('plane'); c=Cam(49,5.8,505.8,1049.7,B['plane']); RD=pick(490,935); GR=pick(520,880); W=pick(590,970); Yl=pick(400,945); W=tone(RD,W)
    t.add(loft(st5([-.54,-.46,-.25,.0,.25,.5,.72,.93],[.33,.265,.19,.165,.17,.205,.29,.40],[.735,.765,.79,.795,.77,.72,.655,.60],[.17,.20,.24,.265,.255,.19,.12,.07],N=18,cap=.045),28,5.5,2.6),lambda p:mix(p[:,2]>.455,RD,CREAM))
    t.add(sq(.205,.268,.262,2,9),solid(GR),T((0,.14,.735)))
    q=[c.un(345+x/5,825+y/5,.04) for x,y in((1225,400),(1245,300),(1285,190),(1335,95),(1395,55),(1455,95),(1490,180),(1503,300),(1503,440),(1500,560),(1350,560),(1240,480))]
    t.add(plate(q,.10,.03,3),solid(RD),grain=2)
    b=plate([(.08,-.11),(.30,-.10),(.54,-.06),(.76,.02),(.87,.13),(.89,.26),(.81,.37),(.62,.42),(.35,.45),(.08,.47)],.09,.03,3)
    for v in b.verts: v.co.x-=max(0,v.co.y-.2)*.21
    t.add(b,solid(W),T((0,0,.475))@UP,True,grain=1)
    t.add(plate([(-.05,.64),(.18,.63),(.32,.68),(.40,.77),(.40,.88),(.32,.96),(.16,.98),(-.05,.98)],.105,.03,3),solid(CREAM),T((0,0,.515))@UP,True,grain=1)
    nz=min(v.co.y for v in t.parts[0][0].data.vertices); py=nz-.055      # 羽根の中心。機首との間は .03
    for a in(8,128,248): t.add(plate([(-.03,.05),(-.075,.2),(-.08,.34),(-.045,.43),(.045,.43),(.08,.34),(.075,.2),(.03,.05)],.05,.016,3),solid(CREAM),T((0,py,.56))@R(0,a,0)@FY,grain=2)
    t.add(sq(.117,.125,.117,2,7),solid(Yl),T((0,py-.05,.56)))
    t.add(rbox(.80,.06,.06,.01,2),solid(BROWN),T((0,0,.168)),grain=0)
    wheel(t,.415,0,.168,.14,.078); t.add(cyl(.065,.16,.01,16),solid(CREAM),T((0,py+.05,.56))@R(90,0,0),grain=2); t.flat=1; t.zones=dict(main=[RD,W],sub=[Yl],wood=[CREAM]); return t,c
def robot():
    t=Toy('robot'); c=Cam(19,9.2,898,1048,B['robot']); G=pick(880,960,4); Yl=pick(975,905); BL=pick(865,1035)
    t.add(rbox(.65,.59,.385,.05,4),solid(G),T((0,0,.372)),grain=0)      # 胴は頭より厚く
    t.add(rbox(.605,.42,.385,.05,4),solid(G),T((0,0,.76)),grain=0)
    t.add(rbox(.25,.27,.2,.03,3,lambda p:Vector((p.x*(1-.35*p.z),p.y*(1-.35*p.z),p.z))),solid(BL),T((.2,0,.1)),True,grain=2)
    t.add(cyl(.125,.14,.022,22),solid(Yl),T((.355,0,.75))@R(0,90,0),True,grain=2)
    t.add(cyl(.062,.16,.006,18),solid(CREAM),T((0,0,1.0)),grain=2); t.add(sq(.103,.103,.103,2,7),solid(Yl),T((0,0,1.135)))
    p,_=c.hit(t,0,881,982)
    for X in(-.176,0,.176): t.add(cyl(.057,.05,.012,18),solid(Yl),T((X,p.y,p.z))@R(90,0,0),grain=0)
    pth=[(.475-.118*math.cos(a),0,.372+.118*math.sin(a)) for a in np.linspace(0,math.pi,8)]
    pth=[(.357,0,.255)]+[(.357,0,.31)]+pth+[(.593,0,.31),(.593,0,.255)]
    t.add(tube(pth,.05,.075,(0,1,0),12,3,2),solid(CREAM),T((0,-.02,0)),True,grain=0)
    c.eye(t,1,911,903,.026); t.zones=dict(main=[G],sub=[Yl],wood=[CREAM]); return t,c
G2={'hippo':[((0,.33,.42),(.6,.36,.28),(.12,.04,.07)),((0,-.2,.55),(.6,.36,.28),(.125,.05,.04))],
 'rhino':[((0,.34,.42),(.6,.36,.28),(.12,.04,.07)),((0,-.16,.52),(.6,.32,.24),(.13,.04,.05))],
 'platypus':[((0,.08,.34),(.6,.42,.28),(.13,.06,.05))],
 'jelly':[((0,0,.62),(.6,.6,.24),(.15,.15,.04))],
 'bat':[((0,0,.30),(.34,.4,.20),(.15,.12,.04)),((0,0,.56),(.36,.4,.18),(.145,.10,.04))],
 'panda':[],
 'dino':[((0,.33,.40),(.5,.36,.28),(.15,.04,.08)),((0,-.25,1.02),(.4,.24,.16),(.13,.05,.05)),((0,-.1,.55),(.4,.3,.3),(.08,.05,0))],
 'angler':[((0,-.05,.36),(.6,.5,.24),(.13,.05,.05))]}
toy.PLUMP.update(G2)
for k in('truck','racer','top','blocks','plane','robot'): toy.PLUMP[k]=[]
NAMES=dict(angler='body rod light fin_top fin_tail fin_side eye',hippo='body leg_front leg_back head snout ear eye nostril',rhino='body leg_front leg_back head horn ear eye',
 platypus='body leg_front leg_back bill tail eye',jelly='body '+' '.join(f'leg{i}' for i in range(1,9))+' eye',bat='body head foot ear wing eye',panda='body leg_front leg_back head snout ear tail eye nose',
 dino='body leg_front leg_back neck_head eye',truck='body box chassis wheel_front hub_front wheel_back hub_back',racer='body cockpit wing wing_post wheel_front hub_front wheel_back hub_back axle_front axle_back',top='body stem knob',
 blocks='red blue yellow green',plane='body canopy fin wing tailplane propeller1 propeller2 propeller3 nose axle wheel hub shaft',robot='body head foot ear antenna antenna_ball button1 button2 button3 arm eye')
def gaps(t):
    """どこにも触れていない部品を探す"""
    tr=[]
    for o,*_ in t.parts:
        bm=bmesh.new(); bm.from_mesh(o.data); tr.append(BVHTree.FromBMesh(bm)); bm.free()
    nm=NAMES[t.name].split(); lk={0}; todo=[0]
    while todo:
        a=todo.pop()
        for b in range(len(tr)):
            if b not in lk and tr[a].overlap(tr[b]): lk.add(b); todo.append(b)
    return [nm[t.info[k][0]] for k in range(len(tr)) if k not in lk]
def rig_groups(t,o):
    """骨を付けやすいよう、部品ごとの頂点グループを作る。1つにまとめた胴は、場所で足・首・しっぽに分ける"""
    nm=NAMES[t.name].split(); assert len(nm)==len(t.src),(t.name,len(nm),len(t.src)); me=o.data
    pid=np.rint([a.value for a in me.attributes['pid'].data]).astype(int); V=np.array([v.co for v in me.vertices]); f=getattr(t,'fused',None); mir={i for i,s_,_ in t.info if s_<0}
    keep=[q for q in t.info if not f or q[0] not in f]; 
    def put(n,ix,w=None):
        g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
        for k,i in enumerate(ix): g.add([int(i)],1. if w is None else float(w[k]),'REPLACE')
    for k,(i,sg,_) in enumerate(keep): put(nm[i]+(('_L' if sg>0 else '_R') if i in mir else ''),np.where(pid==k+1+(1 if f else 0))[0])
    if f:
        ix=np.where(pid==1)[0]; P=V[ix]; W={}; st=lambda x,a,b:np.clip((x-a)/(b-a),0,1); lo=1-st(P[:,2],.16,.34); ym=.27 if t.name!='panda' else .2
        for s_,q in((1,'_L'),(-1,'_R')):
            a=lo*(P[:,0]*s_>.02); W['leg_front'+q]=a*(P[:,1]<ym); W['leg_back'+q]=a*(P[:,1]>=ym)*(P[:,1]<.75)
        if t.name=='dino': W['neck_head']=st(P[:,2],.62,.95)*(P[:,1]<.1)
        if t.name=='platypus': W['tail']=st(P[:,1],.48,.66)
        for n,w in W.items(): m=w>.001; put(n,ix[m],w[m])
        w=1-np.clip(sum(W.values()),0,1); m=w>.001; put('body',ix[m],w[m])
    un=[v.index for v in me.vertices if not v.groups]; assert not un,(t.name,len(un))
if __name__=='__main__':
    n=sys.argv[1]; full=len(sys.argv)>2
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if len(sys.argv)>2 and sys.argv[2]=='fit_gap':
        if n in WOODAT: CREAM=pick(*WOODAT[n])
        t,c=globals()[n](); print('GAP',n,gaps(t)); sys.exit()
    if n in WOODAT: CREAM=pick(*WOODAT[n])
    t,c=globals()[n](); o=finish(t)
    rig_groups(t,o); w=np.array([v.co for v in o.data.vertices]); print('SIZE',n,np.round(w.max(0)-w.min(0),3))
    if full: bpy.ops.wm.save_as_mainfile(filepath=toy.OUT+n+'.blend',compress=True)
    if full: bpy.ops.export_scene.gltf(filepath=toy.OUT+n+'.glb',use_selection=True,export_format='GLB')
    json.dump(dict(picks=PICKS,crop=c.crop),open(toy.OUT+n+'_picks.json','w'))
    shoot_ref(o,c,500 if FAST else 700)
    if full: shoot(o,[0,90,180])
