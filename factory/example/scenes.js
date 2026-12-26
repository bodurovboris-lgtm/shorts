/* Reference video in the standard style (Poyais). A new video writes its own scenes.js like this one:
   const SCENES = one function per storyboard line, (u = seconds in scene, d = scene length, t = global time). */
function scepter(){L('M0,170 L0,-190',26,INK);L('M0,170 L0,-190',16,'#f2b648');E(0,-220,40,40,'#f2b648',7);E(0,-220,18,18,'#c23b3b',5);S(P('M-14,-262 L0,-300 L14,-262 Z'),'#f2b648',5);words('✦',28,-250,44,'#fffbe0')}
const SCENES=[
/*0 hook: tips his hat, then unrolls the map*/(u,d,t)=>{stage('street',u,d,t,{pan:70});
  const un=ease((u-1.05)/.7),tip=kf(u,[[0,0],[.15,0],[.5,1],[.8,1],[1.1,0]]);const wmap=.14+.86*un,mapX=0,mapY=785;
  const gx=kf(u,[[0,330],[.8,330],[1.1,40]]);
  at(540,900,1.08,()=>person('gent',{mood:u<1.2?mixMood('smirk','pitch',(u-.3)/.4):mixMood('pitch','grin',(u-1.9)/.3),t,look:u<1.4?-10:u<2.2?0:9,turn:kf(u,[[0,-.6],[.9,.1],[1.8,.35],[2.8,-.15]]),hatLift:tip*90,
    hold:()=>{if(u>.85)at(mapX,mapY,1,()=>{g.scale(wmap*.8,.8);mapSheet('PARADISE',.6+Math.sin(t*5)*.3)},-.04);
      if(u>.85)for(const s of[-1,1]){R_(mapX+s*208*wmap-18,mapY-200,36,400,'#c9a26a',7,18);E(mapX+s*208*wmap,mapY-212,22,18,'#8a5530',6)}},
    arms:{r:u<1.1?{x:kf(u,[[0,380],[.45,235],[.8,235],[1.1,208*wmap]]),y:kf(u,[[0,640],[.45,-215],[.8,-215],[1.1,735]]),bend:170,pose:'hold',a:u<.95?-2.6:undefined}:{x:208*wmap+30,y:775,pose:'hold',a:3.14,flip:-1},
          l:{x:-208*wmap-30,y:kf(u,[[0,820],[.8,820],[1.1,775]]),pose:'hold',a:0}}}));
  front('street',t);title('HE SOLD',210,200,CREAM,pop(u,.05),-.02);title('PARADISE',420,215,GOLD,pop(u,.3),-.02);stamp('LONDON, 1822',770,600,66,pop(u,1.7),.08)},
/*1 name*/(u,d,t)=>{stage('sunset',u,d,t,{soft:3});const wv=Math.sin(t*5.5)*30*ease((u-.5)/.3)*(1-ease((u-2.1)/.3));
  at(540,860,1.28,()=>person('gent',{mood:mixMood('smirk','grin',(u-1.7)/.35),t,turn:kf(u,[[0,.5],[.8,-.2],[1.8,0],[3,.25]]),look:kf(u,[[0,10],[.8,-4],[2.2,0]]),wink:ease((u-2.6)/.1)*(1-ease((u-3.0)/.15)),
    hold:()=>{at(-170,710,.62,()=>mapSheet('POYAIS'),-.12+Math.sin(t*2)*.02)},
    arms:{l:{x:-385,y:660,pose:'hold',a:-.1,s:.9},r:{x:kf(u,[[0,330],[.4,340],[.9,300],[2.2,300],[2.6,150]])+wv,y:kf(u,[[0,780],[.3,780],[.8,330],[2.2,330],[2.6,560]]),bend:150,pose:u>2.4?'relaxed':'open',a:u>2.4?-2.75:-1.45+wv*.006}}}));
  front('sunset',t);title('POYAIS',230,240,GOLD,pop(u,.45));stamp('GREGOR MacGREGOR',540,440,72,pop(u,1.7),-.03,'#1f3566')},
/*2 prince*/(u,d,t)=>{stage('flag',u,d,t,{zoom:.08});const wave=Math.sin(t*4)*.3,lift=ease((u-.15)/.5);
  at(540,930,1.14,()=>person('prince',{mood:mixMood('neutral','smirk',(u-.4)/.4),t,turn:Math.sin(t*1.1)*.5,look:Math.sin(t*1.1)*9,
    arms:{l:{x:-350,y:430-90*lift,pose:'hold',a:-1.25,bend:-90,s:.95},r:{x:360+wave*60,y:700-520*lift,bend:140,pose:'open',a:-1.5+wave}}}));
  at(540-350*1.14+8,930+(430-90*lift)*1.14-40,1.1,()=>scepter(),-.08+Math.sin(t*2)*.04);
  for(let i=0;i<18;i++){const a=i*2.4+t*.8,x=540+Math.cos(a)*(390+i%3*60),y=880+Math.sin(a*.7)*640;words('✦',x,y,30+38*Math.abs(Math.sin(t*4+i)),'#fff3b0')}
  title('THE “PRINCE”',240,170,CREAM,pop(u,.1),-.02);title('OF POYAIS',430,170,GOLD,pop(u,.4),-.02)},
/*3 promise*/(u,d,t)=>{stage('paradise',u,d,t,{zoom:.14,pan:-40});const z=[.05,d*.27,d*.52];
  at(830,1500+(1-back(pop(u,.3,.6)))*700,.62,()=>person('gent',{mood:'pitch',talk:1,t,look:-14,turn:-.6,arms:{l:{x:kf(u,[[0,-300],[.5,-520],[z[1],-560],[z[2],-470]]),y:kf(u,[[0,700],[.5,330],[z[1],60],[z[2],-240]]),bend:-130,pose:'open',a:-2.6},r:{x:250,y:600,pose:'hold',a:3.3,bend:120}}}));
  front('paradise',t);if(u>z[1])for(let i=0;i<22;i++){const y=((i*211+(u-z[1])*(600+i%5*90))%1900)+200;coin(60+(i*83)%960,y,20+i%3*8,t*7+i);if(i%4==0)words('✦',80+(i*83)%960,y-40,36,'#fffbe0')}
  title('RICH SOIL',230,160,'#b9ff8a',pop(u,z[0]),-.04);title('GOLD RIVERS',420,160,GOLD,pop(u,z[1]),.03);title('A CAPITAL CITY',610,140,CREAM,pop(u,z[2]),-.02)},
/*4 lie: the picture rips apart*/(u,d,t)=>{const k=ease((u-.25)/.55),shk=u<.3?Math.sin(u*90)*14*(u/.3):0;stage('jungle',u,d,t,{zoom:.1});
  const edge=[[540,-50],[620,240],[480,470],[610,760],[470,1050],[600,1340],[490,1630],[560,1980]];
  for(const s of[-1,1]){g.save();g.translate(s*k*660+shk,k*90);g.rotate(s*k*.14);const p=new Path2D();p.moveTo(s<0?-200:1280,-200);p.lineTo(540,-200);edge.forEach(([x,y])=>p.lineTo(x,y));p.lineTo(560,2100);p.lineTo(s<0?-200:1280,2100);p.closePath();
    g.save();g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=50;g.fillStyle='#fbeedb';g.fill(p);g.restore();g.save();g.clip(p);BG.paradise(t);g.restore();if(u>.1){g.strokeStyle='#fbeedb';g.lineWidth=22;g.lineJoin='miter';g.beginPath();edge.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.stroke()}g.restore()}
  if(k>0&&k<1)for(let i=0;i<50;i++){const x=540+((i*97)%200-100)*(1+k*6),y=(i*173)%1900+k*k*500;at(x,y,1,()=>S(P('M-16,-8 L18,-14 L4,18 Z'),'#fbeedb',3),i+k*9)}
  title('NONE OF IT',760,190,CREAM,pop(u,.5),-.03);title('EXISTED.',990,250,RED,pop(u,.8),-.03)
  if(u<.1){g.fillStyle=`rgba(255,236,200,${.6*(1-u/.1)})`;g.fillRect(-60,-60,W+120,H+120)}},
/*5 bonds: everyone waves money*/(u,d,t)=>{stage('bank',u,d,t,{soft:2.5});const w=p=>Math.sin(t*8+p)*44;
  const inv=(name,x,y,s,ph,look,side)=>at(x,y+Math.sin(t*7+ph)*16,s,()=>person(name,{mood:'happy',t,ph,look,turn:look/30,arms:{[side]:{x:(side=='l'?-1:1)*360+w(ph)*.5,y:90+w(ph),bend:(side=='l'?-1:1)*150,pose:'hold',a:-1.57+w(ph)*.006}}}));
  inv('banker',250,1020,.66,1,12,'l');inv('lady',840,1040,.64,2,-12,'r');
  for(const[x,y,p]of[[250-360*.66,1020+90*.66,1],[840+360*.64,1040+90*.64,2]])at(x+(p==1?1:-1)*w(p)*.33,y+w(p)*.65-60,.95,()=>bill('BOND'),w(p)*.008);
  at(545,1200+Math.sin(t*7+4)*16,.78,()=>person('old',{mood:'happy',t,ph:3,arms:{l:{x:-330,y:420+w(3),pose:'hold',a:-1.3},r:{x:330,y:420+w(5),pose:'hold',a:-1.8}}}));
  for(const s of[-1,1])at(545+s*262,1200+(420+w(s<0?3:5))*.78-70,1,()=>bill('BOND'),s*.25);
  for(let i=0;i<10;i++){const x=(i%2?1000:80)+Math.sin(t*1.5+i)*70,y=((i*331+t*(230+i%4*60))%2200)-140;at(x,y,.55+(i%3)*.15,()=>{g.scale(1,Math.cos(t*5+i)*.5+.55);bill('£')},Math.sin(t*2+i)*.8)}title('THEY LINED UP',300,130,CREAM,pop(u,.1)*(u<d*.44));title('£200,000',230,230,GOLD,pop(u,d*.45),-.02);title('IN BONDS',440,160,CREAM,pop(u,d*.62),-.02)},
/*6 savings: coins go one way, paper the other*/(u,d,t)=>{stage('bank',u,d,t,{soft:3,pan:-40});const k=ease((u-.6)/1.2);
  const px=330+k*440,py=1430-Math.sin(k*3.14)*150,dx=780-k*420,dy=1720+Math.sin(k*3.14)*40;
  at(815,900,.8,()=>person('gent',{mood:mixMood('pitch','grin',(u-1.6)/.3),t,look:-14,turn:-.7,arms:{l:{x:(Math.max(dx,560)-815)/.8+120,y:(dy-900)/.8-40,bend:-110,pose:'hold',a:2.8,s:.9},r:{x:kf(u,[[0,300],[1.6,300],[2.1,120]]),y:kf(u,[[0,800],[1.6,800],[2.1,430]]),pose:'hold',bend:150}}}));
  at(265,1010,.8,()=>person('woman',{mood:mixMood('happy','worry',(u-d*.66)/.4),t,look:14,turn:.7,ph:1,arms:{r:{x:(Math.min(px,520)-265)/.8-80,y:(py-1010)/.8+60,bend:110,pose:'hold',a:-.2}}}));
  at(130,1500,.56,()=>person('child',{mood:'happy',t,look:14,turn:.5,ph:2}));
  at(px,py,.95,()=>pouch(),Math.sin(k*3.14)*.5);if(k>.1&&k<.95)for(let i=0;i<5;i++)coin(px-40-i*34,py+80+i*i*12,18,t*9+i);at(dx,dy,.92,()=>deed('LAND DEED'),-.08);
  front('bank',t);title('LIFE SAVINGS',230,170,CREAM,pop(u,.15),-.02);title('FOR PAPER',420,180,GOLD,pop(u,d*.55),-.02)},
/*7 voyage*/(u,d,t)=>{stage('storm',u,d,t,{pan:-50});const x=300+u*110,y=1225+Math.sin(t*2.2)*30,r=Math.sin(t*1.7)*.07;
  at(x,y,1.14,()=>{['settler','woman','banker','child','lady'].forEach((n,i)=>at(-280+i*140,-110+Math.sin(t*3+i)*5,.24,()=>person(n,{mood:i%2?'worry':'happy',t,ph:i,body:false})));R_(-380,-55,780,55,'#5a2f30',7);for(let i=-360;i<=380;i+=46)L(`M${i},-55 v-34`,8,'#8a5530');L('M-370,-90 H390',12,'#8a5530');ship(t);
     L('M40,-700 L-420,0 M40,-700 L440,0 M-220,-560 L-420,0 M280,-520 L440,0 M-220,-560 L40,-700 L280,-520',4,'rgba(20,10,20,.75)');L('M420,-10 L560,-110',16,'#5a2f30');for(const lx of[-350,370]){glow(lx,-105,80,'rgba(255,210,120,.6)');R_(lx-14,-122,28,34,'#ffd97a',5,8)}for(const yy of[24,82,112])L(`M-396,${yy} H412`,3,'rgba(0,0,0,.35)')},r);
  for(let i=0;i<26;i++){const q=(t*1.4+i*.137)%1;E(x+440+q*150-(i%5)*30,y+150-Math.sin(q*3.14)*(120+i%4*40),9*(1-q)+3,9*(1-q)+3,'rgba(235,245,255,.85)')}
  sea(t,1420,['#232c68','#1c2257','#151844'],34);title('≈ '+Math.round(250*ease((u-.2)/1.6)),260,260,GOLD,pop(u,.1));title('SETTLERS',480,170,CREAM,pop(u,.35))},
/*8 arrival*/(u,d,t)=>{stage('beach',u,d,t,{zoom:.09});const sh=ease((u-.5)/.22),jump=sh*Math.sin(cl((u-.5)/.45)*3.14)*70;
  at(300,1070-jump,.82,()=>person('settler',{mood:u<.5?'neutral':mixMood('neutral','shock',(u-.5)/.18),t,look:Math.sin(u*3)*16,turn:u<.5?-.5:Math.sin(u*2.4)*.6,
    arms:{l:{x:-250+Math.sin(t*30)*4*sh,y:760-590*sh,bend:-170,pose:'open',a:-1.45,flip:-1},r:{x:250-Math.sin(t*30)*4*sh,y:760-590*sh,bend:170,pose:'open',a:-1.7,flip:1}}}));
  at(790,1120-jump*.7,.78,()=>person('woman',{mood:u<.7?'neutral':mixMood('neutral','shock',(u-.7)/.18),t,look:Math.sin(u*3+2)*16,turn:u<.7?.5:Math.sin(u*2.4+2)*.6,ph:2,
    arms:{l:{x:-90,y:760-440*sh,bend:-190,pose:'open',a:-.7,s:1}}}));
  at(200,1720,.9,()=>suitcase('#8a5530'),-.05);at(890,1740,.8,()=>suitcase('#2f6f6a'),.08);
  const only=d*.72,o=u<only;stamp('NO PORT',300,240,110,o?pop(u,d*.14):0,-.08);stamp('NO ROADS',760,400,110,o?pop(u,d*.34):0,.07);stamp('NO CITY',450,580,110,o?pop(u,d*.52):0,-.04);
  title('ONLY',260,190,CREAM,pop(u,only));title('JUNGLE.',480,260,'#7dffb0',pop(u,only+.15))},
/*9 fever*/(u,d,t)=>{stage('jungle',u,d,t,{soft:2,zoom:.1,pan:-30});g.fillStyle='rgba(8,10,30,.42)';g.fillRect(-300,-300,1700,2600);mist(t,1420,.08);
  F('M-100,1520 C200,1440 800,1470 1200,1500 L1200,2100 L-100,2100 Z','#14222c');
  const tent=P(`M80,1480 L370,960 L660,1480 Z`);S(tent,'#8d8466');F('M370,960 L660,1480 L450,1480 Z','#6d654e');F('M370,1100 L450,1480 L300,1480 Z','#1a1426');S(P(`M370,1100 L300,1480 L${262+Math.sin(t*2)*16},1470 Z`),'#a59c7a',5);
  for(const[a,b]of[[370,30],[370,710]])L(`M${a},960 L${b},1520`,4,'#c9c0a0');R_(170,1300,70,60,'#6d654e',5,6);L('M300,1200 l40,-20 M520,1280 l50,10',5,'#4a4434');
  at(790,1430,1,()=>suitcase('#6b4a30'),.1);at(900,1600,.75,()=>suitcase('#2f5a5a'),-.2);at(240,1650,.5,()=>{E(0,0,330,80,'#b8985a',9);S(P('M-170,0 C-170,-190 170,-190 170,0 Z'),'#c9a866',9);R_(-166,-50,332,40,'#2f6f6a',6)},-.14);
  at(470,1700,.8,()=>deed('LAND DEED'),.5+Math.sin(t*1.5)*.03);
  const fl=(.75+Math.sin(t*11)*.08+Math.sin(t*23)*.05)*(1-.62*ease((u-1.6)/1.6));glow(600,1400,560*fl,'rgba(255,185,90,.55)');
  R_(560,1350,80,120,'#ffd27a',8,14);R_(548,1330,104,30,INK);R_(548,1464,104,26,INK);L('M570,1330 C570,1270 630,1270 630,1330',10);L('M586,1352 v112 M614,1352 v112',4);E(600,1410,16*fl,34*fl,'#fff6c0');
  for(let i=0;i<70;i++){const x=(i*173)%1080+Math.sin(t+i)*30,y=(i*241+t*900)%1900;L(`M${x},${y} l-10,42`,3,'rgba(170,210,255,.3)')}
  front('jungle',t);title('MORE THAN HALF',300,150,CREAM,pop(u,d*.48),-.02);title('DIED.',520,230,RED,pop(u,d*.62),-.02)},
/*10 again*/(u,d,t)=>{stage('street',u,d,t,{soft:1.5,pan:-60});R_(150,760,780,760,'#2a1620',10,14);R_(190,800,700,640,'#ffb45e',8,8);glow(540,900,420,'rgba(255,240,190,.6)');for(const x of[200,830])S(P(`M${x},800 q${x<500?90:-40},300 0,560 h${x<500?-10:50} v-560 Z`),'#8e2436',5);
  candle(800,1270,t,2);for(let i=0;i<4;i++)R_(230+i*4,1380-i*26,150-i*8,24,['#2f6f6a','#c23b3b','#c9a24a','#3f5a9a'][i],4);at(690,1120,.62,()=>mapSheet('POYAIS'),.04);
  const pt=ease((u-.6)/.4);
  at(360,1140,.78,()=>person('gent',{mood:mixMood('pitch','grin',(u-1.2)/.3),talk:.8,t,look:kf(u,[[0,0],[.7,13],[2,13],[2.3,0]]),turn:kf(u,[[0,0],[.7,.6],[2,.6],[2.4,0]]),arms:{r:{x:260+180*pt,y:760-640*pt+Math.sin(t*5)*14*pt,bend:180,pose:pt>.5?'point':'open',a:-.6}}}));
  R_(150,1360,780,90,'#8a5530',8);words('POYAIS LAND OFFICE',540,1408,66,CREAM);
  const sw=Math.sin(t*5)*.16*Math.exp(-u*1.2);at(540,520,1,()=>{L('M-120,-20 L0,-100 L120,-20',8);E(0,-100,14,14,'#f2b648',5);R_(-260,-20,520,150,'#2f7d5a',9,16);R_(-236,2,472,106,'rgba(0,0,0,0)',3,10);words('OPEN AGAIN',0,58,90,CREAM)},sw);
  front('street',t);title('HE TRIED',200,170,CREAM,pop(u,.2));title('AGAIN.',390,200,RED,pop(u,.8))},
/*11 end*/(u,d,t)=>{stage('sunset',u,d,t,{soft:3,zoom:.12});const q=d*.66,give=ease((u-q)/.5),tip=kf(u,[[0,0],[q+.9,0],[q+1.3,1]]);
  at(540,900,1.16,()=>person('old',{mood:u<q?'smirk':mixMood('smirk','grin',(u-q)/.3),t,look:u<q?-6:0,turn:kf(u,[[0,.5],[d*.3,-.4],[q,0]]),wink:ease((u-q-.55)/.12)*(1-ease((u-q-1.1)/.2)),hatLift:tip*70,
    hold:()=>{if(u>q)at(110*give,900-190*give,.55+.5*give,()=>deed('POYAIS'),.08)},
    arms:{r:{x:330-20*give,y:900-150*give,pose:'hold',a:3.0,bend:150,s:.9+.3*give},l:u>q+.8?{x:kf(u,[[q+.8,-330],[q+1.3,-245]]),y:kf(u,[[q+.8,700],[q+1.3,-260]]),bend:-190,pose:'hold',a:-.7}:undefined}}));
  stamp('NEVER CONVICTED',540,270,110,u<q?pop(u,.15):0,-.06);stamp('† VENEZUELA, 1845',540,460,82,u<q?pop(u,d*.34):0,.05,'#1f3566');
  title('WOULD YOU',230,200,CREAM,pop(u,q),-.02);title('BUY IT?',440,230,GOLD,pop(u,q+.25),-.02)},
];
/* one per scene: null, 'iris', 'swipe' or 'slide' */
const TRANSITIONS=[null,'iris','swipe','slide',null,'iris','slide','swipe','slide','iris','swipe','iris'];
