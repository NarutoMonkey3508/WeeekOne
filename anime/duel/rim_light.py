"""bake neon rim light + night grade into the character parts; G_* = quarter-density emission used by the bloom pass"""
import numpy as np, cv2, os
R=os.environ.get('ART','art')+'/'; Q=4; W,H=1672*Q,941*Q
ORG=dict(dhead=(370,0),dbody=(0,0),dhand=(80,370),rhead=(950,150),rbody=(960,300),rarm=(560,640))
def src(n):
    b=R+f'T_{n}_pre.npy'
    if not os.path.exists(b): np.save(b,np.load(R+f'T_{n}.npy'))
    return np.load(b)
def paste(C,a,o):
    x,y=o[0]*Q,o[1]*Q; h=min(a.shape[0],H-y); w=min(a.shape[1],W-x); C[y:y+h,x:x+w]=np.maximum(C[y:y+h,x:x+w],a[:h,:w])
def band(A,w,Ld):      # A: alpha 0..255 (padded so crops are not edges) -> rim strength, lit side
    q=cv2.resize(A,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); d=cv2.distanceTransform((q>127).astype(np.uint8),cv2.DIST_L2,5)/2.; g=cv2.GaussianBlur(q.astype(np.float32)/255,(0,0),14); gx=cv2.Sobel(g,cv2.CV_32F,1,0); gy=cv2.Sobel(g,cv2.CV_32F,0,1); m=np.hypot(gx,gy)+1e-6; l=np.clip(-(gx*Ld[0]+gy*Ld[1])/m,0,1)
    k=np.where(d>0,np.exp(-(d/w)**1.5),0)*(.22+.78*l**.8); hot=np.where(d>0,np.exp(-(d/(w*.42))**2),0)*(.10+.90*l); return [cv2.resize(v.astype(np.float32),(A.shape[1],A.shape[0]),interpolation=cv2.INTER_LINEAR) for v in (k,hot)]
for who,parts,Ld,col,hot,front in (('d',('dbody','dhead','dhand'),(.80,-.60),(1.,.10,.42),(1.,.72,.92),{'dhand':.9,'dhead':.45}),('r',('rbody','rarm','rhead'),(-.80,-.60),(.10,.62,1.),(.80,.97,1.),{'rarm':.8,'rhead':.55})):
    C=np.zeros((H,W),np.uint8); T={n:src(n) for n in parts}
    for n in parts: paste(C,T[n][...,3],ORG[n])
    P=200; Cp=cv2.copyMakeBorder(C,P,P,P,P,cv2.BORDER_REPLICATE); K,Ho=[v[P:-P,P:-P] for v in band(Cp,4.6,Ld)]
    for n in parts:
        a=T[n]; h,w=a.shape[:2]; x,y=ORG[n][0]*Q,ORG[n][1]*Q; k=np.zeros((h,w),np.float32); o=k.copy(); hh,ww=min(h,H-y),min(w,W-x); k[:hh,:ww]=K[y:y+hh,x:x+ww]; o[:hh,:ww]=Ho[y:y+hh,x:x+ww]
        if n in front: ap=cv2.copyMakeBorder(a[...,3],80,80,80,80,cv2.BORDER_CONSTANT,value=0); k2,o2=[v[80:-80,80:-80] for v in band(ap,3.4,Ld)]; k=np.maximum(k,k2*front[n]); o=np.maximum(o,o2*front[n]*.8)
        if n=='rarm': u=np.arange(w)[None]/Q+560; k*=np.clip((u-1300)/60,0,1); o*=np.clip((u-1300)/60,0,1)       # not on the blade itself
        al=a[...,3:].astype(np.float32)/255; f=a[...,:3].astype(np.float32)/255; lum=f@np.array([.3,.59,.11],np.float32); f=f*(.80+.20*np.clip(lum*2,0,1))[...,None]*np.array([.93,.90,1.05],np.float32)+np.array([.012,.008,.040],np.float32)*al
        c=np.array(col,np.float32); h_=np.array(hot,np.float32); k=k[...,None]*al; o=o[...,None]*al; f=f*(1-.75*k)+c*k*.95; f=f*(1-o)+h_*o
        out=np.dstack([np.clip(f,0,1)*255,a[...,3]]).astype(np.uint8); out[...,:3]=np.minimum(out[...,:3],out[...,3:]); np.save(R+f'T_{n}.npy',out)
        e=cv2.resize((c*k*.75+h_*o*.35).astype(np.float32),(w//4,h//4),interpolation=cv2.INTER_AREA); np.save(R+f'G_{n}.npy',(np.clip(e,0,1)*255).astype(np.uint8)); print(n,out.shape)
