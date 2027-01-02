from chars import *
M2=dict(seed=11,male=1,gaze=(.19,0),pose=dict(head=(2,1.5,0)),leg='wool',wear='knit',cloth=dict(c=(.045,.065,.10)),macro=dict(gender=1,age=.60,muscle=.68,weight=.60,race=(1,0,0)),detail={'nose/nose-width1':.1,'chin/chin-width':.25,'eyes/*-eye-height2':.3},
 skin=dict(c=(.235,.118,.072),age=.38,red=.22,mel=.55,lip=(.20,.085,.068),stub=.5,oil=.95,hc=(.010,.008,.007),mole=.05,pore=1.1),iris=((.022,.012,.007),(.075,.036,.017)),lash=.75,brow_c=(6,0),brow_w=1.05,brow_n=800,grey=.04,
 beard=dict(n=26000,len=.055,c=(7,0),r=.00055,grey=.10),hair=dict(style='buzz',n=90000,c=(8,0),top=.055,temple=.10,front=8.06,r=.00055))
M3=dict(seed=21,male=1,gaze=(.17,0),pose=dict(head=(-2,-2.5,1)),leg='wool',legc=dict(c=(.16,.13,.10)),wear='shirt',cloth=dict(c=(.60,.57,.50)),macro=dict(gender=1,age=.90,muscle=.42,weight=.52,race=(0,0,1)),detail={'nose/nose-scale-horiz':.25,'eyes/*-eye-bag':.5,'mouth/mouth-laugh-lines':-.3,'ears/*-ear-scale':.35,'eyes/*-eye-height2':.35},asym=.35,
 skin=dict(c=(.60,.375,.275),age=.95,red=.50,mel=.75,lip=(.43,.215,.185),stub=.35,oil=.35,hc=(.25,.24,.23),freck=.15,mole=.16,pore=1.2),iris=((.08,.10,.11),(.27,.31,.32),.30),lash=.55,brow_c=(1.5,0),brow_w=1.15,brow_n=620,brow_l=1.25,brow_r=1.15,grey=.85,
 beard=dict(n=7000,len=.115,c=(1.6,0),r=.00055,grey=.86,only='mustache'),hair=dict(style='crop',n=52000,c=(1.5,0),top=.36,sides=.11,temple=.30,front=8.22,bald=.62,quiff=.05,sweep=.25,vol=.05,r=.00042))
F2=dict(seed=34,male=0,gaze=(.18,0),pose=dict(head=(2,-1.5,0)),leg='wool',shoe=dict(c=(.02,.017,.016)),wear='shirt',cloth=dict(c=(.66,.655,.64)),macro=dict(gender=0,age=.55,muscle=.42,weight=.46,race=(.0,.85,.15)),detail={'chin/chin-width':-.35,'mouth/mouth-angles':.06},asym=.22,
 skin=dict(c=(.58,.375,.255),age=.24,red=.30,lip=(.47,.17,.15),oil=.6,pore=.8,mole=.05,hc=(.01,.008,.007),scalp=.8),iris=((.025,.013,.007),(.085,.042,.018)),brow_c=(6,0),brow_w=.75,brow_arch=.015,brow_n=520,lash=1.1,
 hair=dict(style='bun',n=90000,c=(7.5,0),front=8.08,bm=.22))
F3=dict(seed=47,male=0,gaze=(.18,0),pose=dict(head=(-3,3,0)),wear='tee',cloth=dict(c=(.36,.10,.055)),macro=dict(gender=0,age=.52,muscle=.52,weight=.48,race=(1,0,0)),detail={'cheek/*-cheek-bones':.2,'mouth/mouth-angles':.14},asym=.2,
 skin=dict(c=(.335,.175,.105),age=.10,red=.25,lip=(.33,.12,.10),oil=.9,pore=.7,mole=.06,hc=(.01,.008,.007),scalp=.9),iris=((.026,.014,.008),(.10,.05,.022)),brow_c=(7,0),brow_w=.85,brow_n=560,lash=1.15,
 hair=dict(style='afro',n=60000,c=(7,0),top=.72,front=8.06,wave=.034,freq=5.2,r=.0006,fly=0))
M1['asym']=.10;M1['pose']=dict(head=(3,-.5,0));M1['hair'].update(quiff=.55,sweep=.5,top=.42,vol=.14,lift=.7);M1['detail'].update({'head/head-scale-vert':-.12,'head/head-oval':.35})
def up(C,hd,tune,hair=None,**k):
    C['pose']=dict(head=hd);C['detail'].update(tune);C.update(k)
    if hair:C['hair'].update(hair)
up(M1,(7,-1.,0),{'forehead/forehead-scale-vert':-.45,'eyes/*-eye-height2':.12,'eyes/*-eye-scale':.1,'mouth/mouth-scale-horiz':.15,'head/head-oval':.45},dict(n=92000,top=.50,sides=.062,quiff=.50,sweep=.50,vol=.13,lift=.62,clump=.85,clumps=1100,messy=.95,front=7.94,temple=.06,soft=.11,c=(1.7,.08)),tuck=1,pocket=1,asym=.12,brow_n=640)
up(M2,(6,1.2,0),{'forehead/forehead-scale-vert':-.3,'eyes/*-eye-height2':.45},dict(front=7.97,soft=.09))
up(M3,(6,-1.5,1),{'eyes/*-eye-height2':.45,'eyes/*-eye-scale':.1},dict(soft=.13,c=(1.3,0)),tuck=1,pocket=1,asym=.28)
up(F1,(6,2.,0),{'forehead/forehead-scale-vert':-.45,'eyes/*-eye-scale':.28,'eyes/*-eye-height2':.10,'nose/nose-scale-vert':-.15,'head/head-oval':.4,'chin/chin-width':-.15},dict(len=2.9,wave=.085,freq=.50,vol=.045,front=7.96,part=.22,soft=.10,clump=.5,c=(.95,.10),face=.69,n=95000),brow_n=430,brow_w=.80,asym=.14,brow_r=.85)
up(F2,(7,-1.5,0),{'forehead/forehead-scale-vert':-.35,'eyes/*-eye-scale':.25,'eyes/*-eye-height2':.35,'cheek/*-cheek-volume':-.2,'head/head-oval':.35},dict(front=7.96,soft=.10,fly=.035),tuck=1,brow_n=420,brow_r=.85,asym=.14)
up(F3,(6,2.,0),{'forehead/forehead-scale-vert':-.3,'eyes/*-eye-scale':.22,'eyes/*-eye-height2':.05,'chin/chin-width':-.3,'head/head-oval':.35,'nose/nose-scale-horiz':-.15},dict(front=7.97,soft=.09),brow_n=430,brow_w=.75,brow_r=.85,asym=.14)
for q in(M1,M2,M3,F1,F2,F3):q.pop('gaze',None)
ALL=dict(M1=M1,M2=M2,M3=M3,F1=F1,F2=F2,F3=F3)

EX=dict(smile={'mouth-corner-puller':.62,'mouth-elevation':.10,'mouth-part-later':.22,'cheek/*-cheek-volume':.25,'eye-left-slit':.30,'eye-right-slit':.26,'eyebrows-left-up':.08},
 laugh={'mouth-corner-puller':.85,'mouth-elevation':.25,'mouth-open':.42,'cheek/*-cheek-volume':.4,'eye-left-slit':.5,'eye-right-slit':.5},
 surprise={'eyebrows-left-up':.75,'eyebrows-right-up':.68,'eye-left-opened-up':.55,'eye-right-opened-up':.55,'mouth-open':.50},
 anger={'eyebrows-left-down':.8,'eyebrows-right-down':.85,'mouth-compression':.55,'mouth-depression':.25,'eye-left-slit':.35,'eye-right-slit':.35,'nose-left-elevation':.25,'nose-right-elevation':.25},
 sad={'eyebrows-left-inner-up':.75,'eyebrows-right-inner-up':.7,'mouth-depression':.5,'eye-left-slit':.2,'eye-right-slit':.2},
 speak={'mouth-open':.30,'mouth-eversion':.15,'eyebrows-right-up':.15})
