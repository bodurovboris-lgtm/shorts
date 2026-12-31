"""helpers for staging characters; a story's scenes.py does `from acting import *` after `from sets import *`"""
import math,numpy as np
from core import *
from sets import GY,prop
def A_(at,hand='relax',f=(0,-1,.2),palm=(0,0,1),thumb=(0,1,0),pole=None):
    d=dict(at=tuple(at),hand=hand,f=tuple(f),palm=tuple(palm),thumb=tuple(thumb))
    if pole is not None:d['pole']=tuple(pole)
    return d
def loc(pos,s,yaw,wp,lift=5.3):
    """world point -> a standing character's own coordinates (for hand targets)"""
    d=np.array(wp,float)-V(pos[0],pos[1]+lift*s,pos[2]);c,sn=math.cos(yaw),math.sin(yaw)
    return (float((d[0]*c-d[2]*sn)/s),float(d[1]/s),float((d[0]*sn+d[2]*c)/s))
def stand(F,who,pos,t,s=1.0,yaw=0,e='neutral',legs=True,seed=None,**k):
    root=T(pos[0],pos[1]+5.3*s,pos[2])@Ry(yaw)@S(s)
    ee=expr(e) if isinstance(e,str) else e
    out=character(F,who,root,t,ee,seed=seed,**k)
    if legs and WHO[who]['torso']!='torso_woman':F.add('legs',root,WHO[who]['pal'])
    elif legs:F.add('skirt',root,WHO[who]['pal'])
    return out
_base=dict(SKIN=(.9,.64,.5),HAIR=(.2,.11,.06),EYE=(.24,.4,.55),PANTS=(.16,.13,.16),BOOT=(.07,.05,.04),GOLD=(.95,.7,.26),LIP=(.66,.32,.3))
def person(n,hair='hair0',hat=None,face=None,torso='torso_man',upper='upper',fore='fore',brow='brow',sh='m',**p):
    d=dict(_base);d.update(p);pal(n,**d);WHO[n]=dict(sh=sh,pal=n,hair=hair,hat=hat,face=face,torso=torso,upper=upper,fore=fore,brow=brow);return n
def bar(F,a,b,w,p,mesh='plank',**k):
    a,b=V(*a),V(*b);c=(a+b)/2;d=b-a;L=np.linalg.norm(d)
    if L<1e-4:return
    y=d/L;x=nz(np.cross(y,V(0,0,1) if abs(y[2])<.9 else V(1,0,0)));z=np.cross(x,y)
    F.add(mesh,basis(x*w,y*L,z*w,c),p,**k)
def plank(F,pos,size,p,ry=0,rz=0,rx=0,**k):prop(F,'plank',pos,size,ry=ry,rz=rz,rx=rx,p=p,**k)
def flash(v,a=.25,d=.14):return a*max(0,1-v/d) if v>=0 else 0
