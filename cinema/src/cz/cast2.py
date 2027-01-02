from actor import *
import copy
W_=(.66,.665,.655)
def sp(b,**k):
    o=copy.deepcopy(ALL[b])
    for a,v in k.items():
        if isinstance(v,dict) and isinstance(o.get(a),dict):o[a].update(v)
        else:o[a]=v
    return o
OPS=dict(wear='shirt',cloth=dict(c=W_),leg='wool',legc=dict(c=(.60,.605,.60)),shoe=dict(c=(.05,.035,.025)),tuck=0,pocket=1)
SPEC=dict(
 DY=sp('M3',seed=61,**OPS,macro=dict(gender=1,age=.74,muscle=.5,weight=.42,race=(0,0,1)),detail={'nose/nose-hump':.45,'nose/nose-scale-vert':.15,'chin/chin-height':.2,'mouth/mouth-angles':-.3,'cheek/*-cheek-volume':-.45,'eyes/*-eye-bag':.3,'eyes/*-eye-height2':-.05,'forehead/forehead-scale-vert':.1},skin=dict(age=.60,mole=.05,red=.28,mel=.4),beard=None,brow_c=(1.2,0),grey=.55,hair=dict(style='crop',n=90000,c=(.20,0),top=.62,sides=.13,temple=.16,front=8.10,bald=0,quiff=.34,sweep=.15,vol=.16,lift=.6,r=.0005,soft=.10)),
 AK=sp('M1',seed=62,**OPS,cap=W_,macro=dict(gender=1,age=.56,muscle=.5,weight=.50,race=(0,0,1)),detail={'nose/nose-hump':.1,'chin/chin-width':.05,'mouth/mouth-angles':-.25},skin=dict(age=.34,stub=.6),iris=((.03,.02,.01),(.10,.06,.03)),brow_c=(4.5,0),beard=dict(n=7000,len=.085,c=(3.6,0),r=.0005,only='mustache'),hair=dict(c=(5,0)),glasses=dict(w=.245,h=.195,sq=3.2,thick=.016,c=(.035,.02,.012))),
 TO=sp('M1',seed=63,**OPS,cap=W_,macro=dict(gender=1,age=.50,muscle=.46,weight=.56,race=(0,0,1)),detail={'nose/nose-hump':-.2,'mouth/mouth-angles':-.15,'cheek/*-cheek-volume':.45,'head/head-oval':.1,'chin/chin-width':-.1},skin=dict(age=.10,stub=.25,red=.45,c=(.65,.42,.31)),brow_c=(3,.1),beard=dict(n=3000,len=.055,c=(2.6,.1),r=.00045,only='mustache'),hair=dict(c=(3,.1))),
 ST=sp('M1',seed=73,**OPS,cap=W_,macro=dict(gender=1,age=.55,muscle=.5,weight=.48,race=(0,0,1)),detail={'nose/nose-scale-horiz':.2,'chin/chin-width':.25},skin=dict(age=.25,stub=.5,c=(.60,.38,.28)),brow_c=(4,0),beard=None,hair=dict(c=(4,0))),
 LE=sp('M1',seed=64,wear='shirt',cloth=dict(c=(.62,.64,.67)),tuck=1,leg='wool',legc=dict(c=(.045,.048,.06)),shoe=dict(c=(.02,.017,.015)),suit=(.045,.05,.065),tie=(.10,.02,.03),macro=dict(gender=1,age=.66,muscle=.45,weight=.62,race=(0,0,1)),detail={'nose/nose-scale-horiz':.3,'cheek/*-cheek-volume':.3,'head/head-scale-horiz':.15},skin=dict(age=.52,stub=.7),iris=((.03,.02,.01),(.09,.055,.03)),brow_c=(4,0),brow_w=1.2,beard=None,hair=dict(style='crop',c=(5,0),top=.46,sides=.10,temple=.26,front=8.16,quiff=.28,sweep=.6,vol=.10),glasses=dict(w=.265,h=.185,sq=3.6,thick=.027,top=.9,c=(.02,.013,.010))),
 SH=sp('M3',seed=65,wear='shirt',cloth=dict(c=(.66,.66,.65)),tuck=1,leg='wool',legc=dict(c=(.05,.05,.052)),shoe=dict(c=(.02,.017,.015)),suit=(.075,.075,.078),tie=(.03,.05,.12),macro=dict(gender=1,age=.80,muscle=.5,weight=.72,race=(0,0,1)),detail={'nose/nose-scale-horiz':.35,'cheek/*-cheek-volume':.5,'head/head-scale-horiz':.3,'eyes/*-eye-bag':.5,'chin/chin-width':.4},skin=dict(age=.70,red=.32,mel=.4,mole=.06),beard=None,brow_c=(2.2,0),brow_w=1.3,grey=.4,hair=dict(style='crop',n=90000,c=(.12,0),top=.52,sides=.10,temple=.30,front=8.24,bald=.0,quiff=.16,sweep=.2,vol=.10,r=.00048)),
 FF=sp('M1',seed=66,wear='shirt',cloth=dict(c=(.17,.145,.095),sc=40),tuck=0,ease=1.2,leg='wool',legc=dict(c=(.15,.13,.088)),shoe=dict(c=(.015,.013,.012)),pocket=0,helmet=1,macro=dict(gender=1,age=.54,muscle=.66,weight=.54,race=(0,0,1)),skin=dict(age=.30,stub=.9,c=(.52,.33,.24)),beard=None),
 F2=sp('M2',seed=67,wear='shirt',cloth=dict(c=(.165,.14,.09),sc=40),tuck=0,ease=1.2,leg='wool',legc=dict(c=(.15,.13,.088)),shoe=dict(c=(.015,.013,.012)),pocket=0,helmet=1,macro=dict(gender=1,age=.58,muscle=.66,weight=.58,race=(0,0,1)),detail={'chin/chin-width':.3},skin=dict(c=(.52,.325,.235),age=.40,lip=(.42,.2,.17),hc=(.06,.04,.03),mel=.4),beard=dict(n=6000,len=.12,c=(3,.1),r=.0006,only='mustache'),hair=dict(c=(4,0))),
 MO=sp('F1',seed=68,wear='knit',cloth=dict(c=(.30,.07,.07)),legc=dict(c=(.08,.09,.13)),shoe=dict(c=(.10,.05,.03)),macro=dict(gender=0,age=.54,muscle=.42,weight=.50,race=(0,0,1),cup=.3),skin=dict(age=.14),hair=dict(style='bob',n=90000,c=(1.3,.3),front=7.96,part=.15)),
 KI=sp('F1',seed=69,wear='knit',cloth=dict(c=(.52,.36,.07)),legc=dict(c=(.07,.10,.18)),shoe=dict(c=(.22,.05,.04)),macro=dict(gender=0,age=.5,kid=.95,muscle=.42,weight=.50,race=(0,0,1),cup=0.),detail={},skin=dict(age=.0,stub=0,freck=.35),hair=dict(style='bob',n=90000,c=(.9,.5),front=7.98,part=.05)),
 FA=sp('M1',seed=70,wear='shirt',cloth=dict(c=(.22,.26,.33)),legc=dict(c=(.09,.075,.055)),leg='wool',macro=dict(gender=1,age=.57,muscle=.52,weight=.56,race=(0,0,1)),skin=dict(age=.38),beard=None),
 OL=sp('M3',seed=71,wear='shirt',cloth=dict(c=(.24,.20,.15)),legc=dict(c=(.05,.05,.055))),
 W2=sp('F1',seed=72,wear='knit',cloth=dict(c=(.10,.19,.20)),legc=dict(c=(.13,.10,.08)),macro=dict(gender=0,age=.70,muscle=.42,weight=.62,race=(0,0,1),cup=.1,firm=.3),skin=dict(age=.55),hair=dict(style='bun',n=90000,c=(1.0,.1),front=8.02,bm=.22)))
for a in('DY','LE','SH'):SPEC[a]['asym']=.25
SPEC['KI']['detail']={};SPEC['MO'].pop('ex',None)
if __name__=='__main__':
    for n in sys.argv[1:]:
        t=time.time();a=Actor(n,SPEC[n]);print(n,round(time.time()-t,1),len(a.P),len(a.F),a.legh,flush=True)
