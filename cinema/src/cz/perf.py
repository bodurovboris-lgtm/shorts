from sets import *
import cast2
CAST={}
def A_(n):
    if n not in CAST:CAST[n]=Actor(n,cast2.SPEC[n])
    return CAST[n]
E=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
E5=lambda x:(lambda x:x*x*x*(x*(x*6-15)+10))(np.clip(x,0,1))
mix_=lambda a,b,t:np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def key(t,ks,ease=E5):
    """[(time,value),...]"""
    if t<=ks[0][0]:return np.asarray(ks[0][1],float)
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:return mix_(x,y,ease((t-a)/(b-a)))
    return np.asarray(ks[-1][1],float)
def n1(t,s,f=1.):   # smooth 1d noise -1..1
    return (np.sin(t*f*1.7+s*3.1)+.6*np.sin(t*f*2.9+s*5.3)+.4*np.sin(t*f*4.7+s*1.7))/2.
def blinkf(t,s):
    u=(t+s*1.37)%3.1;k=0
    for c in(.9,2.5+.3*np.sin(s)):
        x=u-c
        if -.07<x<.16:k=max(k,E((x+.07)/.07) if x<0 else 1-E(x/.16))
    return k
def mixex(*q):
    o={}
    for d,w in q:
        for k,v in d.items():o[k]=o.get(k,0)+v*w
    return o
TENSE={'eyebrows-left-down':.42,'eyebrows-right-down':.45,'eye-left-slit':.18,'eye-right-slit':.16,'mouth-compression':.25,'mouth-depression':.42}
WORRY={'eyebrows-left-inner-up':.65,'eyebrows-right-inner-up':.62,'eye-left-opened-up':.18,'eye-right-opened-up':.18,'mouth-depression':.50}
SHOCK={'eyebrows-left-up':.6,'eyebrows-right-up':.55,'eye-left-opened-up':.62,'eye-right-opened-up':.62,'mouth-open':.16}
SPK=lambda t,a=1.:{'mouth-open':a*max(0,.10+.10*np.sin(t*17)+.07*np.sin(t*27+1)),'mouth-eversion':a*.10*(1+np.sin(t*11)),'mouth-compression':a*.12*max(0,np.sin(t*13+2))}
def life(p,t,s,k=1.):
    p.breath=np.sin(t*1.9+s);p.hipoff=p.hipoff+np.array([.10*n1(t,s,.45),0,.06*n1(t,s+4,.5)])*k;p.spine=p.spine+np.array([.7*n1(t,s+1,.6),.9*n1(t,s+2,.5),.5*n1(t,s+3,.4)])*k;p.neck=p.neck+np.array([.9*n1(t,s+5,.9),1.2*n1(t,s+6,.7),.8*n1(t,s+7,.6)])*k;p.blink=blinkf(t,s);return p
def sacc(t,s,a=.25):  # small eye darts
    k=np.floor(t*1.6+s);g=np.random.default_rng(int(k*13+s*101)%99991);return g.normal(0,a,3)
def feet(a,p,l=.95,r=-.95,zl=0.,zr=0.,yl=0,yr=0):
    Y=yawm(p.yaw);h=a.ank('L')[1]-a.sole
    for d,x,z,y in(('L',l,zl,yl),('R',r,zr,yr)):p.foot[d]=dict(p=p.pos+Y@np.array([x,0,z])+np.array([0,h,0]),yaw=y)
def hand(a,p,d,tip,dir_,palm,pole=None,part='finger2-3'):
    """place the tip of a finger (or the wrist when part is None) at a world point"""
    tip=np.asarray(tip,float);g=1 if d=='L' else -1;h=dict(p=tip-nz(np.array(dir_,float))*1.6,dir=dir_,palm=palm)
    if pole is not None:h['pole']=pole
    p.hand[d]=h
    if part is None:h['p']=tip;return
    for _ in range(3):
        G=solve_pose(a,p);j=a.ix[f'{part}.{d}'];x=G[j][:3,:3]@a.T[j]+G[j][:3,3];h['p']=h['p']+(tip-x)
def walk(a,t,path,v,L=7.,off=0.,run=0.,seed=0.,arms=1.,lat=.55):
    """planted-foot gait. path(s)->(xz position, yaw)"""
    s=v*t+off;p=Pose();duty=.62-.22*run;h=a.ank('L')[1]-a.sole;k_=a.legh/9.4;L=L*k_;q=s/(2*L);P0,yw=path(s);p.pos=np.array([P0[0],P0[2] if len(P0)>3 else 0,P0[1]],float);p.yaw=yw
    for d,o,g in(('L',0.,1),('R',.5,-1)):
        ph=(q+o)%1;k=np.floor(q+o);mid=lambda n:(n+duty/2-o)*2*L
        def spot(n):P1,y1=path(mid(n));return np.array([P1[0],0,P1[1]])+yawm(y1)@np.array([g*lat*k_,0,0]),y1
        if ph<duty:
            x,y1=spot(k);u=ph/duty;pi_=-17*(1-E(u/.16))+ (46+12*run)*E((u-.56)/.44);lift=0
        else:
            u=(ph-duty)/(1-duty);a0,y0=spot(k);b0,y1=spot(k+1);e=E(u)*.55+.45*u;x=a0*(1-e)+b0*e;lift=np.sin(np.pi*min(1,u*1.02))**1.1*(1.1+2.9*run)*k_*(1-.35*u);pi_=(46+12*run)*(1-E(u/.55))+(18*run)*np.sin(np.pi*u)-17*E((u-.6)/.4)
        up_=np.sin(np.radians(max(pi_,0)))*1.35*k_;fw=(1-np.cos(np.radians(max(pi_,0))))*1.2*k_;p.foot[d]=dict(p=x+np.array([0,h+lift+up_,0])+yawm(y1)@np.array([0,0,fw]),yaw=np.degrees(y1-yw),pitch=pi_,toe=max(0,pi_*.8) if ph<duty else 0)
    w=2*np.pi*q;bob=np.cos(2*w-(1.25+.3*run));p.drop=(.30+.55*run)*k_-(.13+.30*run)*bob*k_;p.hipoff=np.array([.20*np.sin(w-.6)*(1-.5*run),0,0])*k_;p.pel=np.array([2+7*run,-7*np.cos(w)*(1+.3*run),2.4*np.sin(w-.5)]);p.spine=np.array([2+9*run,10*np.cos(w)*(1+.5*run),-2.2*np.sin(w-.5)]);p.neck=np.array([-3-9*run,-3*np.cos(w),0])
    for d,g in(('L',1),('R',-1)):
        sw=g*np.cos(w)*arms;p.arm[d]=(22+6*run,(4-24*sw) if not run else (6-44*sw),(20-12*sw) if run<.5 else 92-16*sw);p.curl[d]=1.15+1.9*run
    p.breath=np.sin(t*(2.2+3*run)+seed);p.blink=blinkf(t,seed);return p
