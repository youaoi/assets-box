"""動きの途中を11こま並べる（numpy だけ）。python kensa/posesheet.py out.png フォルダ id…"""
import sys; o,d,*ids=sys.argv[1:]
import look, numpy as np; from PIL import Image
W=dict(bow=1.0,wave=.55,joy=.33*1.1,frustrated=.3,sorrow=.55,fun=.35,surprise=.2,idea=.2,shy=.45,root=.2,whew=.25)
R=[]
for i in ids:
    f=f'{d}/{i}.glb'; uv,tex=look.load(f); F,P=look.poses(f,W); look.weld(P['rest']); S=P['rest']; c=(S.min(0)+S.max(0))/2; s=max(np.ptp(S[:,2]), np.hypot(*np.ptp(S[:,:2],0)))*1.25
    R.append(np.hstack([look.draw(P[n],F,uv,tex,(48 if k%2 else 20),8,res=210,c=c+np.array([0,0,.05]),size=s) for k,n in enumerate(W)]))
Image.fromarray(np.vstack(R)).save(o)
