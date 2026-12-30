import sys; from toy import *
T=Matrix.Translation; R=lambda x=0,y=0,z=0:Euler([math.radians(a) for a in(x,y,z)]).to_matrix().to_4x4()
at=lambda p,o:p+np.array(o)
def corgi():
    t=Toy('corgi'); c=Cam(48,8,408.5,519,(310,290,560,540))
    H=(0,0,0)
    by=np.array([340,347,350,361,373,385,392,398,409,420,432,446,460]); bx=np.array([420,412.5,405.5,398,390.5,385,383,385.5,392,400,410,423,436])
    def hc(p):
        w=at(p,H); w[:,0]=np.abs(w[:,0]); xi,yi=c.proj(w); return mix((xi>np.interp(yi,by,bx)),ORANGE,WOODC)
    ys=np.array([-.492,-.36,-.225,-.07,.08,.19,.27])
    t.add(loft(smooth_stations(ys,np.array([.475,.405,.368,.342,.372,.47,.57]),np.array([.65,.71,.785,.868,.868,.81,.73]),np.array([.095,.198,.28,.33,.302,.235,.15]),16,.06),26,lambda y:float(np.interp(y,[-.45,-.3,-.12,.02],[2.1,1.65,1.75,2.25])),3.5),hc,grain=1)
    st=[]
    for a in np.linspace(.12,math.pi/2,9):
        k=math.sin(a)**(2/2.5); z=.387-.262*math.cos(a)**(2/2.5); st.append((z,-.182*k,.182*k,.301*k))
    b=loft(st+[(.41,-.18,.18,.29)],24,2.4)
    for v in b.verts: v.co=Vector((v.co.x,v.co.z-.073,v.co.y))
    t.add(b,solid(WOODC),grain=2)
    L=[c.un(x,y,.29) for x,y in((420,474),(437,480),(465,494),(500,487),(541,487),(560,485))]; ly=[a for a,b in L]; lz=[b for a,b in L]
    sm=[c.un(x,y,.3) for x,y in((434,480),(440,470),(447,455),(450,440))]; sy=[a for a,b in sm]; sz=[b for a,b in sm]
    def oc(o): return lambda p:mix((p[:,1]>np.interp(p[:,2],sz,sy))&(p[:,2]>np.interp(p[:,1],ly,lz))|((p[:,1]>.10)&(p[:,1]<.45)),ORANGE,WOODC)
    by2=np.array([-.02,.08,.3,.45,.56,.63,.668])
    t.add(loft(smooth_stations(by2,np.full(7,.135),np.array([.40,.47,.548,.538,.49,.43,.385]),np.array([.265,.296,.30,.30,.298,.292,.28]),14,.04),28,3.6,9),oc((0,0,0)),grain=1)
    for y in(0,.55):
        h=.18 if y else .245; o=(.192,y,h/2); t.add(rbox(.212,.212,h,.034,3),(lambda o:lambda p:oc(0)(at(p,o)))(o) if not y else solid(WOODC),T(o),True,grain=2)
    ear=[(-.145,0),(-.146,.12),(-.10,.25),(-.02,.325),(.05,.30),(.128,.18),(.128,.0),(0,-.08)]
    def ec(p):
        u,v=p[:,1],p[:,2]; k=np.clip((v-.0)/.27,0,1); return mix((np.abs(u-.004)<.108*np.sqrt(np.clip(1-k**1.6,0,1)))&(p[:,0]>.022),WOODC,ORANGE)
    t.add(plate([(a*1.1,b*1.02) for a,b in ear],.092,.026,4,3),ec,T((.255,.044,.75))@R(-9.5,29,8)@R(0,0,-90),True,grain=2)
    t.add(sq(.077,.10,.08,2,4),solid(WOODC),T((0,.715,.452)),grain=2)
    p,n=c.hit(t,0,337,406)
    t.add(sq(.066,.042,.049,2.5,5,lambda p:Vector((p.x*(1+.4*p.z/.049),p.y,p.z))),DARK,T((0,p.y+.018,p.z-.012)))
    c.eye(t,0,400.5,396,.026)
    t.zones=dict(main=[ORANGE],sub=[WOODC]); return t,c
def shark():
    t=Toy('shark'); c=Cam(55,6.5,844,526,(836,275,1126,565))
    tp=[(850,383),(860,377),(880,371),(900,367),(940,361),(965,362),(1000,368),(1026,377),(1050,390),(1070,404),(1080,413)]
    bt=[(853,413),(870,440),(888,462),(910,481),(940,494),(970,499),(1000,496),(1032,484),(1060,466),(1080,450)]
    A=[c.un(*q) for q in tp]; Bm=[c.un(*q) for q in bt]
    ys=np.array([.038,.11,.2,.34,.5,.68,.85,1.02,1.2,1.33,1.44]); w=np.array([.075,.13,.20,.245,.28,.295,.285,.25,.18,.12,.07])
    top=np.interp(ys,[a for a,b in A],[b for a,b in A]); bot=np.interp(ys,[a for a,b in Bm],[b for a,b in Bm]); bot[0]=c.un(850,413)[1]+.0
    top-=np.interp(ys,[.1,.2,.45,.55],[0,.006,.006,0])
    t.add(loft(smooth_stations(ys,bot,top,w,17,.024),28,3.0,2.5),None,grain=1)
    line=[c.un(x,y,np.interp((x-844)/164,ys,w)*.97) for x,y in((848,412),(900,427),(960,445),(1020,457),(1075,455))]
    gl=[]
    for a,b in(((986,406),(979.5,431)),((1000.5,408.5),(993,433.5)),((1014,411.5),(1007.5,435.5))):
        gl.append([np.array(c.un(*q,float(c.hit(t,0,*q)[0].x))) for q in(a,b)])
    def bc(p):
        r=mix(p[:,2]>np.interp(p[:,1],[a for a,b in line],[b for a,b in line]),BLUE,WOODC); q=p[:,1:3]
        for a,b in gl:
            h=np.clip(((q-a)@(b-a))/((b-a)@(b-a)),0,1); r[np.linalg.norm(q-a-h[:,None]*(b-a),axis=1)<.0095]=C(52,54,62)
        return r
    t.parts[0]=(t.parts[0][0],bc)+t.parts[0][2:]
    pl=lambda L,X:[c.un(x,y,X) for x,y in L]
    t.add(plate(pl([(963,366),(975,350),(990,336),(1005,325),(1021,315),(1033,313),(1036,323),(1032,345),(1027,380),(1025,400),(965,390)],.08),.165,.022,3),solid(BLUE),grain=2)
    t.add(plate(pl([(1078,412),(1090,397),(1104,384),(1117,375),(1126,376),(1125,390),(1117,412),(1112.5,430),(1114,455),(1116,478),(1110,488),(1102,486),(1092,475),(1080,461),(1062,435)],.0825),.165,.022,3),solid(BLUE),grain=2)
    X0,z0,kb=.262,c.un(990,450,.28)[1],1.0; q=[]
    for x,y in ((967,443),(990,444.5),(1019,451),(1030,478),(1040,503),(1040,516),(1031,523),(1010,521),(995,508),(977,485),(967,467)):
        X=.3
        for _ in range(30): Y,Z=c.un(x,y,X); X=X0+.0375+kb*max(0,z0-Z)**2
        q.append((Y,Z-z0))
    b=plate(q,.075,.026,3)
    for v in b.verts: v.co.x+=kb*min(0,v.co.z)**2
    t.add(b,solid(BLUE),T((X0,0,z0)),True,grain=2)
    c.eye(t,0,921,407.5,.027)
    t.zones=dict(main=[BLUE],wood=[WOODC]); return t,c
def duck():
    FT=np.clip(BEAK*1.09,0,1)      # くちばしと同じ色み（色替えで濁らないように）
    t=Toy('duck'); c=Cam(48,8.5,143,257,(40,44,270,274)); 
    t.add(sq(.291,.297,.268,2.05,10,lambda p:Vector((p.x*(1+.42*u*u*(1-u)),p.y*(1+.42*u*u*(1-u)),p.z*(1.025 if p.z<0 else 1))) if (u:=max(0,-p.z/.268))<2 else p),solid(YEL),T((0,.005,.76)),grain=1)
    ys=np.array([-.275,-.2,0,.2,.4,.55,.63,.68])
    st=smooth_stations(ys,np.array([.20,.12,.085,.076,.074,.095,.15,.25]),np.array([.46,.53,.54,.545,.558,.565,.555,.525]),np.array([.14,.225,.30,.31,.26,.20,.15,.11]),14,.07)
    t.add(loft(st,24,2.35,2.6),solid(YEL),grain=1)
    t.add(rbox(.262,.255,.157,.032,3,lambda p:Vector((p.x,p.y,p.z*(1+.55*p.y)))),solid(BEAK),T((0,-.4075,.704)),grain=0)
    # 羽: 胴の横に沿わせる
    W=lambda y:float(np.interp(y,[-.3,-.1,0,.1,.2,.3,.4,.55,.65,.72],[.262,.27,.285,.29,.285,.27,.25,.205,.165,.13])); q=[]
    for x,y in((173,200),(175,189),(182,180),(192,174),(210,168),(231,161.5),(245,159),(252,165),(251,177),(247,192),(238,210),(225,221),(210,228),(197,230),(184,226),(175,214)):
        X=.3
        for _ in range(20): Y,Z=c.un(x,y,X); X=W(Y)+.05-max(0,Z-.3)*.3
        q.append((Y,Z))
    bm=plate(q,.08,.026,3)
    for v in bm.verts: v.co.x+=W(v.co.y)+.01-max(0,v.co.z-.3)*.3
    t.add(bm,solid(WOODC),grain=1,mirror=True)
    t.add(rbox(.215,.365,.115,.034,3),solid(FT),T((.188,.138,.0575)),True,grain=1)
    c.eye(t,0,132.7,109.5,.026)
    t.zones=dict(main=[YEL],sub=[BEAK,FT],wood=[WOODC]); return t,c
if __name__=='__main__':
    n=sys.argv[1]; full=len(sys.argv)>2
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t,c=globals()[n](); o=finish(t)
    if full: bpy.ops.wm.save_as_mainfile(filepath=OUT+n+'.blend',compress=True)
    print('PARTS',n,[(k+1,[round(float(v),2) for v in np.array([q.co for q in o.data.vertices if round(o.data.attributes['pid'].data[q.index].value)==k+1]).mean(0)]) for k in range(len(t.parts))]) 
    if full: bpy.ops.export_scene.gltf(filepath=OUT+n+'.glb',use_selection=True,export_format='GLB')
    shoot_ref(o,c,500 if FAST else 700)
    if full: shoot(o,[0,90,180])
