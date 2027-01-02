from t3 import *
from t4 import full
Q=float(sys.argv[1]) if len(sys.argv)>1 else 1
def go(name,fn):
    f=f'fin/{name}.png'
    if os.path.exists(f):return
    t=time.time();im=fn();cv2.imwrite(f,im);print(name,round(time.time()-t),flush=True)
s=lambda n:max(4,int(n*Q));cache={}
def C_(n,ex=None,lv=3,fullb=0):
    k=(n,ex,lv,fullb)
    if k not in cache:
        cache.clear();sp=dict(ALL[n])
        if ex:sp['ex']=EX[ex]
        if fullb:sp['full']=1
        cache[k]=Char(sp,lv)
        cache[k].load(.15 if fullb else 1.)
    return cache[k]
def near(c,eo,to,fov,W,H,spp,kind='soft',ex=2.,ap=0.012):
    light(kind,c.ec+np.array([0,-.4,-.3]));e=c.ec+np.array(eo,float);t=c.ec+np.array(to,float);c.aim(e if fov<6 else c.ec+np.array([2.1,-.3,12.]));return grade(shot(e,t,fov,W,H,spp,ap,None)[0],ex)
def hand(n):
    c=C_(n,None,3,1);c.load(1.)
    w=c.V[:13380][np.linalg.norm(base()['V'][:13380]-(JR['finger3-1.R____head']),axis=1)<.25].mean(0);light('soft',w+[0,.3,0],1);return grade(shot(w+np.array([-6.5,1.0,6.]),w+np.array([.02,-.1,.1]),13,800,800,s(110))[0],2.0)
ORD=['F1','M2','M1','F3','M3','F2']
for n in ORD:
    go(f'port_{n}',lambda:por(C_(n),1080,1350,s(120),dy=-.32,fov=16.8))
    go(f'eye_{n}',lambda:near(C_(n),[1.0,.12,5.],[.30,-.02,.15],5.2,800,800,s(120)))
    go(f'skin_{n}',lambda:near(C_(n),[1.9,-.35,4.8],[.14,-.50,.25],8.,800,800,s(110)))
    go(f'hair_{n}',lambda:near(C_(n),[7.,2.6,5.2],[.25,.45,-.5],12.5,800,800,s(90)))
    for j,y in enumerate((-.75,1.57,3.14)):go(f'turn{j}_{n}',lambda:(C_(n).aim(None),por(C_(n),640,800,s(70),yaw=y,dy=-.36,fov=18,look=False))[1])
for n in('M3','F2','M2'):go(f'hand_{n}',lambda:hand(n))
for k,x in(('window',2.3),('sun',1.5),('top',2.3)):
    for n in('F3','M3'):go(f'light_{k}_{n}',lambda:por(C_(n),640,800,s(90),kind=k,ex=x,dy=-.36,fov=18))
for n in ORD:
    for j,y in enumerate((.25,1.4,2.7)):go(f'full{j}_{n}',lambda:full(C_(n,None,2,1),640,1320,s(80),yaw=y))
for n in('F1','M2'):
    for e in('smile','surprise','anger','sad'):go(f'expr_{e}_{n}',lambda:por(C_(n,e),640,800,s(70),fov=13.5,dy=-.2))
