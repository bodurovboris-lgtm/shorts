from actor import *
f32=np.float32
def cam(eye_,tgt,fov,roll=0.):
    e=np.array(eye_,float);z=np.array(tgt,float)-e;z=nz(z);x=nz(np.cross(z,[0,1,0]));y=np.cross(x,z)
    if roll:c,q=np.cos(roll),np.sin(roll);x,y=x*c+y*q,y*c-x*q
    return np.r_[e,x,y,z,np.tan(np.radians(fov)/2)].astype(f32)
def L_rect(c,to,w,h,col):
    c=np.array(c,float);d=nz(np.array(to,float)-c);u=np.cross([0,1,0],d);u=nz(u) if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]);v=np.cross(d,u);return [0,*c,*(u*w/2),*(v*h/2),*col,0,0,0,0,0,0,0]
def L_sph(c,r,col,dir_=None,ct=0,cs=0):return [1,*c,0,0,0,0,0,0,*col,r,ct,cs,*(dir_ if dir_ is not None else(0,0,0)),0]
def setlights(ls,sun=(0,1,0),sunc=(0,0,0),sr=.01):q=C(np.array(ls if ls else np.zeros((1,20))));Rt.lights(P(q),len(ls),P(C([*sun,*sunc,sr])))
DEF=dict(far=6000.,env=1.,amb=(0,0,0),sclamp=4.,near=.3,bem=.0,fog=0.,fogc=(0,0,0),hsh=.25,iclamp=6.,fog0=0.)
def setglobals(fov,H_,**k):d={**DEF,**k};g=np.zeros(64,f32);g[0]=d['far'];g[1]=d['env'];g[2:5]=d['amb'];g[5]=d['sclamp'];g[6]=d['near'];g[7]=d['bem'];g[8]=d['fog'];g[9:12]=d['fogc'];g[12]=d['hsh'];g[13]=d['iclamp'];g[14]=d['fog0'];g[15]=np.tan(np.radians(fov)/2)*2/H_;Rt.globals(P(g))
def setsky(im):
    im=C(im);lo=C(cv2.GaussianBlur(cv2.resize(im,(64,32),interpolation=cv2.INTER_AREA),(0,0),2.2));Rt.skymap(P(im),im.shape[1],im.shape[0],P(lo),64,32)
def skygrad(top,hor,gnd,W=256):
    y=np.linspace(0,1,W//2)[:,None];e=np.cos(np.pi*y);t=np.clip(e,0,1)**.55;c=np.array(hor)*(1-t)+np.array(top)*t;c=np.where(e<-.02,np.array(gnd),c);return np.repeat(c[:,None],W,1).astype(f32)
def render(c,cp,W,H,spp=2,seed=0,ae=.10,as_=.18,taa=.80,it=5,sig=2.2,sss=.052):
    o=np.zeros((H,W,3),f32);d=np.zeros((H,W),f32);m=np.zeros((H,W,2),f32);Rt.render(P(c),P(cp),W,H,spp,seed,P(C([ae,as_,taa,it,sig,sss])),P(o),P(d),P(m));return o,d,m
def active(ids):a=np.array(ids,np.int32);Rt.active(P(a),len(a))
def aces(x):return np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1)
