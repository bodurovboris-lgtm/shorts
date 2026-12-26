/* Animation factory: characters, props and backgrounds. A video is just storyboard scenes that call these. */
let g=document.getElementById('c').getContext('2d');
const W=1080,H=1920,INK='#22121c';
const cl=x=>Math.max(0,Math.min(1,x)),ease=k=>{k=cl(k);return k*k*(3-2*k)},back=k=>{k=cl(k)-1;return 1+k*k*(2.9*k+1.9)};
const P=d=>new Path2D(d);
function S(p,fill,line=7){g.fillStyle=fill;g.fill(p);if(line){g.lineWidth=line;g.strokeStyle=INK;g.lineJoin=g.lineCap='round';g.stroke(p)}}
function inside(p,fn){g.save();g.clip(p);fn();g.restore()}
function F(d,c){g.fillStyle=c;g.fill(P(d))}
function L(d,w,c=INK){g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.stroke(P(d))}
function E(x,y,rx,ry,c,line=0){g.fillStyle=c;g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);g.fill();if(line){g.lineWidth=line;g.strokeStyle=INK;g.stroke()}}
function R_(x,y,w,h,c,line=0,r=0){g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill();if(line){g.lineWidth=line;g.strokeStyle=INK;g.stroke()}}
function at(x,y,s,fn,rot=0){g.save();g.translate(x,y);g.rotate(rot);g.scale(s,s);fn();g.restore()}
function words(s,x,y,size,c=INK){g.fillStyle=c;g.font=size+'px Anton';g.textAlign='center';g.textBaseline='middle';g.fillText(s,x,y)}
const shade=(hex,k)=>'#'+[1,3,5].map(i=>Math.max(0,Math.min(255,Math.round(parseInt(hex.substr(i,2),16)*k))).toString(16).padStart(2,'0')).join('');

/* ---------- characters ---------- */
const PEOPLE={
 gent:{skin:'#f0ac7c',hair:'#3b1f22',coat:'#1f3566',vest:'#c23b3b',hat:'top',band:'#c23b3b',stache:true,sideburns:true,eyes:'#5d7f8c'},
 prince:{skin:'#f0ac7c',hair:'#3b1f22',coat:'#8e2436',vest:'#f2e3c2',hat:'bicorne',stache:true,sideburns:true,eyes:'#5d7f8c',medals:true},
 old:{skin:'#e6a67c',hair:'#b9b3b0',coat:'#2b2a4a',vest:'#6d5a86',hat:'top',band:'#6d5a86',stache:true,sideburns:true,eyes:'#5d7f8c',wrinkles:true},
 settler:{skin:'#eeb084',hair:'#5a321f',coat:'#d9a65a',vest:'#8a5530',hat:'straw',eyes:'#6b4a35',stubble:true},
 woman:{skin:'#f3bb92',hair:'#8a3d24',coat:'#2f6f6a',hat:'bonnet',eyes:'#4f6b45',long:true,freckles:true},
 child:{skin:'#f4bd94',hair:'#c98a3c',coat:'#c23b3b',vest:'#f2e3c2',hat:'none',eyes:'#5d7f8c',child:true,freckles:true},
 banker:{skin:'#e8a579',hair:'#2c1a1a',coat:'#3f5a3a',vest:'#c9a24a',hat:'top',band:'#2a2145',eyes:'#6b4a35',beard:true,glasses:true},
 lady:{skin:'#c98562',hair:'#241516',coat:'#6d3b78',hat:'bonnet',eyes:'#4a2f22',long:true}};
/* expression = smile(-1..1), open(0..1), lid(0..1), brow lift, brow tilt(+ worried), asym, wide(0..1) */
const MOODS={neutral:[.15,0,.1,0,0,0,0],smirk:[.5,0,.32,.1,-.5,1,0],grin:[1,.55,.26,.5,-.2,.3,0],happy:[.85,.45,.1,.7,0,0,0],
 pitch:[.7,.35,.18,.9,-.1,.4,0],shock:[-.15,.95,0,1.2,.5,0,1],worry:[-.55,.1,.12,.5,1,0,0],sad:[-.7,0,.4,0,1,0,0]};
const mixMood=(a,b,k)=>MOODS[a].map((v,i)=>v+(MOODS[b][i]-v)*ease(k));
function limb(sx,sy,hx,hy,bend,col,w){const mx=(sx+hx)/2,my=(sy+hy)/2,dx=hx-sx,dy=hy-sy,n=Math.hypot(dx,dy)||1,ex=mx-dy/n*bend,ey=my+dx/n*bend;
 const p=new Path2D();p.moveTo(sx,sy);p.quadraticCurveTo(ex+(ex-mx)*.55,ey+(ey-my)*.55,hx,hy);g.lineCap='round';
 g.strokeStyle=INK;g.lineWidth=w+15;g.stroke(p);g.strokeStyle=col;g.lineWidth=w;g.stroke(p);g.save();g.translate(-9,-7);g.strokeStyle='rgba(255,255,255,.13)';g.lineWidth=w*.28;g.stroke(p);g.restore();
 return Math.atan2(hy-(ey+(ey-my)*.55),hx-(ex+(ex-mx)*.55))}
/* a hand pointing along +x from the wrist. pose: open | hold | point */
function palm(x,y,a,skin,pose='open',s=1,flip=1){at(x,y,s,()=>{g.scale(1,flip);
  R_(-28,-60,52,120,'#fbeedb',7,16);for(const k of[-36,0,36]){g.beginPath();g.arc(24,k,20,-1.57,1.57);g.fillStyle='#fbeedb';g.fill();g.lineWidth=5;g.strokeStyle=INK;g.stroke()}
  const cap=(x0,y0,x1,y1,w)=>{g.lineCap='round';g.strokeStyle=INK;g.lineWidth=w+11;g.beginPath();g.moveTo(x0,y0);g.lineTo(x1,y1);g.stroke();g.strokeStyle=skin;g.lineWidth=w;g.stroke()};
  cap(50,20,pose=='open'?92:86,pose=='open'?78:30,34);
  if(pose=='open'){[[-40,150,-70],[-14,172,-24],[12,168,22],[36,146,62]].forEach(f=>cap(62,f[0]*.7,f[1],f[2],31))}
  else if(pose=='point'){cap(70,-30,188,-36,34);for(const k of[2,28,52])cap(66,k*.8,104,k,30)}
  else for(const k of[-34,-6,22,48])cap(66,k,112,k+8,31);
  E(62,6,42,50,skin);L('M40,-26 Q56,8 42,40',4,'rgba(80,30,20,.5)')},a)}
function arm(side,h,c){const sx=side*285,sy=520,a=limb(sx,sy,h.x,h.y,h.bend??side*110,shade(c.coat,side<0?1.22:.92),118);
 at(h.x,h.y,1,()=>{R_(-34,-70,44,140,shade(c.coat,.7),7,10);E(-12,-30,10,10,'#f2b648',4);E(-12,30,10,10,'#f2b648',4)},a);
 palm(h.x+Math.cos(a)*30,h.y+Math.sin(a)*30,h.a??a,c.skin,h.pose||'open',h.s||.92,h.flip??(side<0?1:-1))}
function person(name,o={}){const c=PEOPLE[name],{mood='neutral',t=0,look=0,wink=0,ph=0,body=true,turn=Math.sin(t*.9+ph)*.35,arms,hatLift=0,hold}=o;
 const m=typeof mood=='string'?MOODS[mood]:mood,[smile,open,lid0,lift,tilt,asym,wide]=m;
 const dark=shade(c.skin,.78),hi=shade(c.hair,1.75),T=turn*34;const blink=Math.max(0,1-Math.abs(((t+ph*1.7)%3.1)-1.4)/.09);
 const breathe=Math.sin(t*2.1+ph);
 g.save();g.translate(0,breathe*5);if(c.child)g.scale(.82,.82);
 if(body){const coat=P('M-430,900 C-430,560 -310,420 -120,335 L0,470 L120,335 C310,420 430,560 430,900 Z');g.save();g.translate(0,900);g.scale(1+breathe*.006,1+breathe*.004);g.translate(0,-900);S(coat,c.coat);
  inside(coat,()=>{F('M70,300 L460,400 L460,900 L160,900 C195,700 175,500 70,300 Z','rgba(10,6,30,.35)');L('M-418,900 C-418,570 -310,440 -132,350',14,'#ff9a45');
   for(const s of[-1,1]){L(`M${s*300},560 C${s*262},640 ${s*286},730 ${s*250},900`,9,'rgba(10,6,30,.4)');L(`M${s*330},640 q${-s*34},30 ${-s*20},80`,6,'rgba(10,6,30,.35)');R_(s*230-70,790,140,34,shade(c.coat,1.18),5,8)}
   g.setLineDash([3,16]);L('M-398,900 C-398,590 -300,458 -140,378',5,'rgba(255,225,190,.35)');L('M398,900 C398,590 300,458 140,378',5,'rgba(255,225,190,.25)');g.setLineDash([])});
  S(P('M-84,200 L-92,380 L92,380 L84,200 Z'),dark);
  if(c.vest){S(P('M-108,470 L-124,900 L124,900 L108,470 L0,620 Z'),c.vest,6);for(const y of[690,765,840])E(0,y,15,15,'#f2b648',5);L('M-90,720 Q-40,800 12,770',6,'#f2b648')}
  if(c.long){S(P('M-105,330 C-50,372 50,372 105,330 L60,420 L0,455 L-60,420 Z'),'#fbeedb');for(let i=-4;i<=4;i++)E(i*22,388-i*i*2.6+18,12,12,'#fbeedb',4);E(0,462,26,30,'#f2b648',6);E(-6,454,8,9,'#fff0b0');L('M-200,520 C-120,700 -110,800 -120,900',7);L('M200,520 C120,700 110,800 120,900',7);for(let y=540;y<880;y+=70){L(`M-30,${y} l60,34 M30,${y} l-60,34`,5,'#fbeedb')}}
  else{const sw=Math.sin(t*2.6+ph)*7;S(P(`M-110,318 C-50,365 50,365 110,318 L66,424 L${100+sw},560 Q60,540 ${40+sw},590 Q0,556 ${-40+sw},592 Q-60,540 ${-100+sw},560 L-66,424 Z`),'#fbeedb');L('M-66,424 C-20,450 20,450 66,424',6);L(`M-22,446 Q-46,510 ${-40+sw},578`,4);L(`M26,448 Q50,510 ${44+sw},570`,4);E(0,434,17,21,'#c23b3b',5);E(-4,428,5,6,'#ffd0c0');
   for(const s of[1,-1]){g.save();g.scale(s,1);S(P('M-116,268 L-172,332 L-148,380 L-245,440 L-188,476 L-40,655 L0,608 L-110,420 Z'),shade(c.coat,s>0?1.3:.8));g.setLineDash([3,14]);L('M-130,300 L-166,344 L-140,386 L-222,440 L-180,466 L-42,630',4,'rgba(255,230,200,.6)');g.setLineDash([]);
    for(const y of[660,750,840]){E(-150,y,23,23,'#f2b648',6);E(-157,y-7,6,6,'#fff0b0');E(-150,y,11,11,'#c98a28')}g.restore()}
   if(c.medals){for(const[x,y,col]of[[-250,590,'#f2b648'],[-185,615,'#c9d2dc'],[-220,695,'#f2b648']]){R_(x-14,y-52,28,44,'#2f7d5a',5);E(x,y+8,30,30,col,6);words('★',x,y+9,34,INK);if(Math.sin(t*5+x)>.8)words('✦',x+18,y-10,46,'#fffbe0')}
     L('M-250,430 L190,790',46,INK);L('M-250,430 L190,790',34,'#f2b648');for(const s of[-1,1]){S(P(`M${s*200},400 C${s*300},390 ${s*390},450 ${s*392},520 L${s*220},470 Z`),'#f2b648',6);for(let i=0;i<8;i++)L(`M${s*(232+i*22)},${472+i*7} q${s*3},30 0,${52+Math.sin(t*6+i)*4}`,9,'#e0a030')}}}
  g.restore()}
 g.save();g.rotate(Math.sin(t*1.3+ph)*.028+(smile-.2)*.02+turn*.03);
 const sway=Math.sin(t*1.8+ph)*8;
 if(c.long){for(const s of[-1,1]){S(P(`M${s*190},-150 C${s*300},-60 ${s*290},200 ${s*230+sway},310 C${s*180+sway},340 ${s*130},300 ${s*140},240 L${s*170},-60 Z`),shade(c.hair,s<0?1:.75));for(let i=0;i<3;i++)L(`M${s*(206+i*20)},${-60+i*30} C${s*(252+i*8)},60 ${s*(236-i*6)},170 ${s*(196+i*12)+sway},${270-i*26}`,5,hi)}}
 else for(const s of[-1,1]){S(P(`M${s*150},-170 C${s*260},-160 ${s*262},-60 ${s*232},-20 C${s*268},20 ${s*246},100 ${s*188+sway*.5},118 C${s*210},80 ${s*190},50 ${s*168},40 L${s*150},-100 Z`),shade(c.hair,s<0?1:.75));L(`M${s*214},-110 q${s*30},40 0,76 q${s*26},34 ${-s*6},76`,6,hi)}
 for(const s of[-1,1]){const ex=-T*.45;S(P(`M${s*178+ex},-40 C${s*240+ex},-80 ${s*250+ex},50 ${s*176+ex},72 Z`),s<0?c.skin:dark);L(`M${s*194+ex},-20 C${s*222+ex},-30 ${s*220+ex},30 ${s*192+ex},40`,5);L(`M${s*204+ex},0 q${s*10},14 0,28`,4)}
 const face=P(c.long||c.child?'M-188,-130 C-198,-270 198,-270 188,-130 C196,40 164,180 70,262 C26,298 -26,298 -70,262 C-164,180 -196,40 -188,-130 Z':'M-190,-130 C-200,-260 200,-260 190,-130 L184,50 C176,150 112,262 36,296 C14,306 -14,306 -36,296 C-112,262 -176,150 -184,50 Z');
 S(face,c.skin,0);
 inside(face,()=>{g.save();g.translate(T*.7,0);F('M76,-280 C40,-60 130,0 112,86 C98,170 56,240 -8,320 L300,320 L300,-280 Z',dark);g.restore();F('M-220,-270 L220,-270 L220,-112 C60,-84 -60,-84 -220,-112 Z','rgba(110,40,60,.32)');
  L('M-184,-120 L-178,50 C-168,150 -106,250 -34,290',16,'#ffc07a');E(-112+T,62,46,23,'rgba(226,92,78,.32)');E(112+T,62,46,23,'rgba(226,92,78,.24)');
  if(c.freckles)for(const s of[-1,1])for(let i=0;i<6;i++)E(s*(84+(i%3)*24)+T,44+Math.floor(i/3)*18+(i%2)*6,4,4,'rgba(150,70,40,.55)');
  if(c.stubble)for(let i=0;i<150;i++)E(-130+(i*53)%260+T*.5,130+(i*37)%160,2.4,2.4,'rgba(90,45,30,.38)');
  if(c.beard){F('M-200,70 C-120,120 -60,110 0,120 C60,110 120,120 200,70 L200,330 L-200,330 Z',c.hair);for(let i=-7;i<=7;i++)L(`M${i*24},${200+Math.abs(i)*3} q${i*3},40 ${i*2},80`,4,hi)}});
 S(face,'rgba(0,0,0,0)');
 if(c.sideburns)for(const s of[-1,1]){S(P(`M${s*188},-110 L${s*148},-112 C${s*150},-20 ${s*140},40 ${s*112},98 C${s*150},92 ${s*168},70 ${s*180},46 Z`),c.hair,5);for(let i=0;i<3;i++)L(`M${s*(160+i*9)},${-80+i*10} q${-s*4},50 ${-s*22},${100-i*20}`,4,hi)}
 g.save();g.translate(T,0);
 if(c.wrinkles){L('M-120,-168 C-60,-184 60,-184 120,-168',4);L('M-90,-190 C-40,-200 40,-200 90,-190',3);for(const s of[-1,1]){L(`M${s*140},-20 l${s*28},-12`,4);L(`M${s*140},-4 l${s*28},10`,4);L(`M${s*64},96 C${s*104},130 ${s*108},170 ${s*100},200`,4);L(`M${s*46},22 q${s*36},14 ${s*66},-2`,3)}}
 /* eyes */
 for(const s of[-1,1]){const x=s*84,y=-30,w=s>0?wink:0;
  if(wide>.5){const r=50+22*back(wide*2-1)+Math.sin(t*30)*1.5;E(x,y,r,r*1.04,'#fff6ea',9);const j=Math.sin(t*26+s)*3;E(x+j+look*.6,y,21,21,c.eyes);E(x+j+look*.6,y,10,10,INK);E(x-7+j,y-8,6,6,'#fff');L(`M${x-44},${y+r+14} Q${x},${y+r+30} ${x+44},${y+r+14}`,4)}
  else{const lid=Math.min(1,lid0+blink+w);g.save();g.translate(x,y);const p=P('M-56,4 C-34,-38 30,-42 56,-4 C34,30 -32,32 -56,4 Z');S(p,'#fff4e6',0);
   inside(p,()=>{E(look,0,24,26,c.eyes);E(look,0,18,20,shade(c.eyes,.75));E(look,1,11,12,INK);E(look-8,-9,7,7,'#fff');E(look+8,9,3,3,'#fff');g.fillStyle='rgba(120,60,70,.22)';g.fillRect(-60,-40,120,20);g.fillStyle=shade(c.skin,.88);g.fillRect(-70,-76,140,32+lid*68);L(`M-64,${-44+lid*68} L64,${-44+lid*68}`,9)});
   L('M-60,6 C-34,-40 30,-44 62,-6',9);L('M-42,24 C-10,34 20,30 44,14',4);L('M-48,-44 C-16,-64 24,-62 52,-40',3,'rgba(80,30,30,.55)');L(`M${s*58},-6 l${s*13},-10`,5);if(c.long){L(`M${s*46},-24 l${s*16},-18`,6);L(`M${s*24},-33 l${s*9},-20`,5)}g.restore()}}
 if(c.glasses){for(const s of[-1,1]){E(s*84,-28,70,62,'rgba(190,225,255,.16)',7);L(`M${s*84-34},-60 l26,-10`,6,'rgba(255,255,255,.8)')}L('M-14,-34 Q0,-48 14,-34',7)}
 for(const s of[-1,1]){const x=s*86,up=lift*24+(asym&&s>0?asym*12:0),inY=-tilt*26,outY=tilt*12,y=-98-up*.8;
  S(P(`M${x-s*56},${y+6+inY} C${x-s*20},${y-20+inY} ${x+s*40},${y-16+outY} ${x+s*76},${y+18+outY} C${x+s*36},${y+2+outY} ${x-s*10},${y+2+inY} ${x-s*56},${y+6+inY} Z`),shade(c.hair,.75),8)}
 /* nose */
 g.save();g.translate(turn*16,0);F('M6,-34 L44,90 C28,110 -2,106 -10,94 L18,74 Z',dark);L('M4,-36 L40,84 C34,102 10,98 2,92',7);L('M2,92 C-10,106 -28,102 -30,88',7);E(-12,92,8,5,'rgba(80,30,30,.55)');L('M-6,-10 L14,56',5,'rgba(255,235,210,.5)');g.restore();
 /* mouth */
 {const w=62+Math.max(0,smile)*24-(wide>.5?10:0),yl=172-smile*20,yr=172-smile*20-asym*22,o2=Math.max(0,open);
  if(o2<.08){L(`M${-w},${yl} Q0,${174+smile*26} ${w},${yr}`,9);L(`M${w-4},${yr-12} q12,8 8,26`,5)}
  else{const top=170+smile*12-o2*(wide>.5?44:14),bot=176+smile*30+o2*(wide>.5?120:96);const mp=new Path2D();mp.moveTo(-w,yl);mp.quadraticCurveTo(0,top,w,yr);mp.bezierCurveTo(w*.8,bot,-w*.8,bot,-w,yl);mp.closePath();S(mp,'#4a1525',8);
   inside(mp,()=>{const tb=Math.min(yl,yr)+(wide>.5?-4:26);g.fillStyle='#fff4e6';g.fillRect(-120,60,240,tb-60);L(`M-28,${tb-30} l0,30 M28,${tb-30} l0,30`,3,'rgba(120,80,80,.45)');E(0,(bot*.75+yl*.25)+6,48,26+o2*8,'#c8525a');L(`M0,${bot*.75+yl*.25-8} l0,24`,4,'#a8404a')});g.lineWidth=8;g.strokeStyle=INK;g.stroke(mp)}
  if(!c.beard){L('M-28,238 C0,246 28,242 44,232',5);L('M2,262 l0,16',4,'rgba(80,30,30,.45)')}}
 if(c.stache){const tw=Math.sin(t*3.1)*3+smile*6;for(const s of[-1,1]){S(P(`M0,126 C${s*34},112 ${s*70},154 ${s*118},${128-tw} C${s*146},${112-tw} ${s*134},${86-tw} ${s*114},${92-tw} C${s*130},${118-tw} ${s*100},134 ${s*76},122 C${s*50},104 ${s*18},100 0,112 Z`),shade(c.hair,.75),4);L(`M${s*14},117 q${s*30},0 ${s*66},16`,4,hi)}}
 g.restore();
 if(c.long){S(P('M-192,-130 C-180,-250 -40,-280 0,-222 C40,-280 180,-250 192,-130 C130,-200 50,-190 0,-222 C-50,-190 -130,-200 -192,-130 Z'),c.hair,6);for(const s of[-1,1])L(`M${s*24},-232 q${s*70},-10 ${s*130},56`,5,hi)}
 else if(c.child||c.hat=='none'){S(P('M-200,-100 C-230,-300 40,-330 100,-280 C220,-280 230,-170 196,-90 C150,-190 70,-150 40,-210 C-20,-150 -120,-190 -200,-100 Z'),c.hair,7);L('M-150,-190 q70,-90 190,-80 M40,-232 q90,-10 130,70',6,hi)}
 /* hats */
 g.save();g.translate(T*.3,-hatLift-Math.max(0,wide-.5)*70);g.rotate(hatLift*.0016);
 if(c.hat=='top')at(0,0,1,()=>{const k=P('M-176,-168 L-200,-460 C-100,-502 100,-502 200,-460 L176,-168 C60,-196 -60,-196 -176,-168 Z');S(k,'#2a2145');inside(k,()=>{F('M60,-520 L240,-520 L240,-150 L90,-150 Z','#191332');L('M-182,-176 L-204,-460',18,'#ff9a45');L('M-128,-440 L-112,-200',22,'rgba(190,170,255,.16)');S(P('M-190,-262 C-60,-292 60,-292 190,-262 L186,-196 C60,-224 -60,-224 -186,-196 Z'),c.band)});
   R_(-118,-262,52,58,'#f2b648',6,8);R_(-104,-248,24,30,c.band,4,4);E(0,-464,198,30,'#392d5c',7);L('M-150,-470 q80,-20 190,-14',5,'rgba(255,255,255,.25)');const b=P('M-300,-168 C-250,-206 -190,-196 -170,-190 C-60,-214 60,-214 170,-190 C190,-196 250,-206 300,-168 C306,-136 262,-122 210,-138 C80,-172 -80,-172 -210,-138 C-262,-122 -306,-136 -300,-168 Z');S(b,'#2a2145');L('M-292,-170 C-250,-200 -190,-192 -168,-186',9,'#ff9a45')},-.06);
 if(c.hat=='bicorne'){const b=P('M-340,-140 C-300,-260 -180,-420 0,-430 C180,-420 300,-260 340,-140 C200,-210 -200,-210 -340,-140 Z');S(b,'#1d1b3a');L('M-322,-152 C-200,-218 200,-218 322,-152',16,'#f2b648');g.setLineDash([4,14]);L('M-296,-176 C-190,-240 190,-240 296,-176',5,'#f2b648');g.setLineDash([]);E(0,-300,52,52,'#c23b3b',7);E(0,-300,24,24,'#f2b648',5);
   for(let i=0;i<5;i++){const f=Math.sin(t*3+i*.7)*12;S(P(`M${40+i*14},-400 C${80+i*30},${-560+i*20} ${180+i*30+f},${-540+i*30+f} ${200+i*22+f},${-440+i*30+f} C${150+i*16},${-500+i*30} ${100+i*10},-470 ${60+i*12},-396 Z`),i%2?'#fbeedb':'#f2d9b0',4)}}
 if(c.hat=='straw'){const k=P('M-180,-180 C-176,-390 176,-390 180,-180 Z');S(k,'#e8bd66');inside(k,()=>{F('M50,-400 L220,-400 L220,-160 L100,-160 Z','#c29245');for(let i=-8;i<=8;i++){L(`M${i*26},-390 l60,230`,3,'rgba(120,75,25,.4)');L(`M${i*26},-390 l-60,230`,3,'rgba(120,75,25,.4)')}S(P('M-190,-236 C-60,-262 60,-262 190,-236 L190,-190 C60,-214 -60,-214 -190,-190 Z'),'#2f6f6a')});
   const b=P('M-320,-170 C-220,-232 220,-232 320,-170 C240,-128 130,-178 0,-178 C-130,-178 -240,-128 -320,-170 Z');S(b,'#e8bd66');for(let i=-6;i<=6;i++)L(`M${i*42},${-196+Math.abs(i)*2} l${i*5},24`,3,'rgba(120,75,25,.5)');L('M-310,-171 C-220,-224 -90,-224 -40,-222',9,'#8fe7d0')}
 if(c.hat=='bonnet'){const k=P('M-230,-60 C-290,-300 -130,-400 0,-400 C130,-400 290,-300 230,-60 C196,-180 110,-258 0,-258 C-110,-258 -196,-180 -230,-60 Z');S(k,shade(c.coat,1.35));L('M-222,-84 C-180,-200 -100,-262 0,-264 C100,-262 180,-200 222,-84',20,'#fbeedb');for(let i=-2;i<=2;i++)L(`M${i*60},-272 q${i*14},-60 ${i*6},-112`,4,'rgba(20,10,30,.35)');for(let i=0;i<6;i++)E(178+Math.cos(i*1.05)*30,-250+Math.sin(i*1.05)*30,20,20,'#fbeedb',4);E(178,-250,18,18,'#f2b648',5)}
 g.restore();g.restore();
 if(body&&hold)hold();
 if(arms){if(arms.l)arm(-1,arms.l,c);if(arms.r)arm(1,arms.r,c)}
 g.restore()}
/* ---------- props ---------- */
function mapSheet(label='POYAIS',glow=0){const sh=P('M-255,-215 C-120,-245 60,-190 250,-228 L238,215 C80,245 -110,190 -262,222 Z');
 if(glow){g.save();g.shadowColor='#ffd97a';g.shadowBlur=90*glow;S(sh,'#f6dfae');g.restore()}S(sh,'#f6dfae');
 inside(sh,()=>{F('M120,-260 L280,-260 L280,260 L150,260 C180,100 100,-60 120,-260 Z','#e2bd85');S(P('M-150,-70 C-90,-150 40,-90 90,-120 C170,-90 130,10 170,60 C90,80 100,160 0,130 C-80,160 -90,70 -160,60 C-120,0 -190,-20 -150,-70 Z'),'#74a467',5);
  for(const[x,y]of[[-70,20],[-20,50],[60,0]])S(P(`M${x-30},${y+26} L${x},${y-26} L${x+30},${y+26} Z`),'#8a6248',4);g.setLineDash([14,14]);L('M-230,160 C-160,120 -100,180 -30,90',7,'#c23b3b');g.setLineDash([]);L('M-48,70 L-12,108 M-12,70 L-48,108',10,'#c23b3b')});
 words(label,0,-145,90)}
function deed(label='LAND DEED'){S(P('M-200,-130 L200,-140 L208,150 L-194,160 Z'),'#f6dfae');words(label,4,-75,70);for(let i=0;i<3;i++)L(`M-150,${-5+i*36} L${150-i*30},${-11+i*36}`,6,'#8a6248');E(130,100,40,40,'#c23b3b',6);E(130,100,20,20,'#e0605a')}
function bill(label='BOND'){R_(-110,-60,220,120,'#cfe3b4',6,8);R_(-94,-46,188,92,'#b9d49c',3,6);words(label,0,2,54,'#2c5a3c')}
function pouch(){S(P('M-70,-60 C-160,20 -150,140 0,140 C150,140 160,20 70,-60 Z'),'#9a6436');S(P('M-70,-60 L-90,-110 L-30,-90 L0,-120 L30,-90 L90,-110 L70,-60 Z'),'#7d4f2b');L('M-72,-58 L72,-58',14,'#f2b648');words('£',0,48,110,'#ffd97a')}
function coin(x,y,r,a){E(x,y,r*Math.abs(Math.cos(a))+3,r,'#f2b648',5)}
function suitcase(c='#8a5530'){g.beginPath();g.roundRect(-55,-130,110,60,18);g.lineWidth=16;g.strokeStyle=INK;g.stroke();R_(-140,-90,280,190,c,7,18);R_(-140,-50,280,22,shade(c,.7),4);for(const x of[-90,70])R_(x,-90,28,190,shade(c,1.3),4)}
function ship(t,flags=true){F('M-420,0 L440,0 L360,150 L-330,150 Z','#3a1f2e');L('M-420,0 L440,0 L360,150 L-330,150 Z',8);L('M-390,50 L408,50',16,'#c9774a');for(let i=0;i<7;i++)E(-270+i*90,95,18,18,'#ffd27a',5);
 for(const[x,h]of[[-220,560],[40,700],[280,520]]){R_(x-9,-h,18,h,'#2a1620');for(let k=0;k<2;k++){const y=-h+40+k*h*.38,w=190-(!k)*50,b=60+Math.sin(t*2+x+k)*14;S(P(`M${x-w},${y} Q${x},${y+24} ${x+w},${y} Q${x+w+b},${y+h*.15} ${x+w-20},${y+h*.3} Q${x},${y+h*.34} ${x-w+20},${y+h*.3} Q${x-w+b},${y+h*.15} ${x-w},${y} Z`),k?'#f3dcb4':'#fbeedb',6)}
  if(flags)S(P(`M${x},${-h} q60,${-20+Math.sin(t*6+x)*14} 120,6 q-60,30 -120,40 Z`),'#2f7d5a',5)}}

/* ---------- backgrounds ---------- */
function fillGrad(stops,h=1500){const gr=g.createLinearGradient(0,0,0,h);stops.forEach((c,i)=>gr.addColorStop(i/(stops.length-1),c));g.fillStyle=gr;g.fillRect(-300,-300,W+600,H+600)}
function cloud(x,y,s,c){at(x,y,s,()=>F('M-260,40 C-250,-10 -180,-20 -150,0 C-140,-70 -30,-90 20,-30 C50,-80 150,-70 160,0 C220,-20 280,10 270,40 Z',c))}
function rays(x,y,t,c){g.save();g.translate(x,y);g.rotate(t*.05);g.fillStyle=c;for(let i=0;i<14;i++){g.rotate(6.283/14);g.beginPath();g.moveTo(0,0);g.lineTo(1700,-130);g.lineTo(1700,130);g.fill()}g.restore()}
function waves(t,y0,cols,amp=16){cols.forEach((c,k)=>{const y=y0+k*120;g.fillStyle=c;g.beginPath();g.moveTo(-200,H+300);for(let x=-200;x<=1300;x+=40)g.lineTo(x,y+Math.sin(x/90+t*(1.6+k*.5)+k*2)*amp);g.lineTo(1300,H+300);g.fill()})}
function leaf(x,y,a,s,c,t,ph){g.save();g.translate(x,y);g.rotate(a+Math.sin(t*1.4+ph)*.045);g.scale(s,s);F('M0,0 C90,-150 310,-170 520,-40 C330,40 130,70 0,0 Z',c);L('M20,-4 C160,-60 300,-75 470,-45',7,'rgba(10,8,30,.55)');for(let i=1;i<6;i++)L(`M${i*75},${-22-i*7} l60,-52`,5,'rgba(10,8,30,.4)');g.restore()}
/* ---------- living details ---------- */
function birds(t,y,c=INK,n=5,sp=60){for(let i=0;i<n;i++){const x=((i*97+t*sp)%1400)-160,yy=y+((i*53)%140)+Math.sin(t*2+i)*14,f=Math.sin(t*9+i*1.7)*16;L(`M${x-24},${yy-f} Q${x-10},${yy-12} ${x},${yy} Q${x+10},${yy-12} ${x+24},${yy-f}`,6,c)}}
function smoke(x,y,t,ph){for(let i=0;i<6;i++){const k=(t*.35+i/6+ph)%1;E(x+Math.sin(k*5+ph*9)*26+k*60,y-k*260,14+k*44,12+k*36,`rgba(230,200,210,${.3*(1-k)})`)}}
function wheel(x,y,r,a){E(x,y,r,r,'rgba(0,0,0,0)',0);g.strokeStyle='#150c1c';g.lineWidth=14;g.beginPath();g.arc(x,y,r,0,7);g.stroke();g.lineWidth=6;for(let i=0;i<8;i++){g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a+i*.785)*r,y+Math.sin(a+i*.785)*r);g.stroke()}E(x,y,12,12,'#f2b648')}
function walker(x,y,s,t,ph,dir=1){at(x,y+Math.abs(Math.sin(t*6+ph))*-8,s,()=>{g.scale(dir,1);const a=Math.sin(t*6+ph)*34;L(`M0,-90 L${a},0`,26,'#1a1026');L(`M0,-90 L${-a},0`,26,'#24162f');F('M-44,-220 L40,-220 L58,-76 L-60,-76 Z','#1f132a');E(0,-256,36,38,'#1f132a');R_(-34,-340,66,62,'#1a1026');R_(-52,-286,102,14,'#1a1026');L(`M20,-190 L${54-a*.4},-110`,18,'#1f132a')})}
function carriage(x,y,t){at(x,y,1,()=>{R_(-150,-250,270,170,'#24162f',0,40);R_(-110,-222,80,80,'#ffcf72',5,12);R_(0,-222,80,80,'#ffcf72',5,12);L('M120,-110 L250,-120',12,'#1a1026');wheel(-90,-50,70,t*5);wheel(90,-50,70,t*5);
 F('M230,-130 C250,-200 330,-190 350,-160 L400,-230 L440,-210 L400,-160 L390,-100 L250,-90 Z','#1a1026');for(const[lx,p]of[[262,0],[290,2],[350,3],[374,1]])L(`M${lx},-100 l${Math.sin(t*9+p)*30},100`,16,'#1a1026');E(-160,-170,16,24,'#ffd97a')})}
function glow(x,y,r,c){const gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,c);gr.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=gr;g.fillRect(x-r,y-r,2*r,2*r)}
function candle(x,y,t,ph){R_(x-9,y,18,54,'#fbeedb',4);const f=Math.sin(t*13+ph)*3+Math.sin(t*29+ph)*2;glow(x,y-20,110,'rgba(255,190,90,.35)');S(P(`M${x},${y-46-f} C${x+18},${y-18} ${x+12},${y} ${x},${y} C${x-12},${y} ${x-18},${y-18} ${x},${y-46-f} Z`),'#ffd97a',3)}
function foam(t,y,amp,k){for(let x=-60;x<1180;x+=90){const xx=x+(t*40*(k+1))%90,yy=y+Math.sin(xx/90+t*(1.6+k*.5)+k*2)*amp;L(`M${xx-26},${yy+8} q26,-24 52,0`,7,'rgba(240,248,255,.6)');E(xx+34,yy+4,5,5,'rgba(240,248,255,.7)')}}
function sea(t,y0,cols,amp){cols.forEach((c,k)=>{const y=y0+k*120;g.fillStyle=c;g.beginPath();g.moveTo(-200,H+300);for(let x=-200;x<=1300;x+=30)g.lineTo(x,y+Math.sin(x/90+t*(1.6+k*.5)+k*2)*amp);g.lineTo(1300,H+300);g.fill();foam(t,y,amp,k)})}
function mist(t,y,a){for(let i=0;i<7;i++){const x=((i*260+t*(20+i*4))%1700)-300;E(x,y+Math.sin(i*2)*60,260,54,`rgba(170,225,230,${a})`)}}
function palmTree(x,y,s,t,ph){at(x,y,s,()=>{L('M0,200 C-10,60 20,-120 50,-260',38,INK);L('M0,200 C-10,60 20,-120 50,-260',26,'#7a5030');for(let i=0;i<9;i++)L(`M${-12+i*6},${170-i*46} q18,8 34,-4`,5,'rgba(40,20,10,.6)');for(let i=0;i<7;i++)leaf(50,-260,i*.9-.3,.55,i%2?'#2f7d3a':'#3c9446',t,i+ph);for(const k of[0,1,2])E(34+k*22,-242+(k%2)*14,17,17,'#7a5030',5)})}

const BG={
 sunset(t){fillGrad(['#18224a','#5b2f5f','#d8503f','#f79a3b','#ffd071']);for(let i=0;i<40;i++)E((i*263)%1080,(i*97)%420,2.5,2.5,`rgba(255,245,220,${.4+.4*Math.sin(t*3+i)})`);rays(540,900,t,'rgba(255,214,130,.11)');glow(540,920,620,'rgba(255,200,100,.55)');E(540,920,340,340,'#ffc45e');for(let i=0;i<5;i++)R_(200,1040+i*52,680,8+i*5,'rgba(216,80,63,.5)');
  cloud(160+t*16,620,1.1,'#7d3560');cloud(150+t*16,602,.9,'#96456c');cloud(940-t*12,780,.9,'#a3405a');cloud(100+t*24,1190,1.2,'#e8673f');cloud(1000-t*20,1250,1.4,'#c94a45');birds(t,640,'#3a1a3a',6,55);
  F('M-100,1380 C60,1300 140,1260 240,1310 C300,1280 380,1340 440,1380 Z','#2a1838');at(890+t*6,1330,.22,()=>ship(t,false));sea(t,1370,['#3b2a63','#2b2257','#1f1b4a','#17163b'],16);
  for(let i=0;i<26;i++){const y=1390+i*20,w=(150-i*3)*(.7+.3*Math.sin(t*5+i*2));R_(540-w/2+Math.sin(t*2+i)*22,y,w,7,`rgba(255,190,90,${.6-i*.018})`)}},
 street(t){fillGrad(['#1d2a57','#7a3a63','#e8743f','#ffc063']);glow(820,760,420,'rgba(255,200,110,.5)');E(820,760,150,150,'#ffd27a');cloud(200+t*14,520,1,'#7d3560');cloud(900-t*9,430,.7,'#5b2f5f');birds(t,560,'#2a1630',5,45);
  /* far skyline with a dome */
  F('M-100,1100 L60,1100 L60,940 L140,940 L140,1040 L330,1040 L330,900 C330,800 500,800 500,900 L500,1040 L640,1040 L640,860 L670,780 L700,860 L700,1040 L880,1040 L880,960 L1000,960 L1000,1090 L1180,1090 L1180,1400 L-100,1400 Z','#8d4a68');R_(408,790,14,50,'#8d4a68');
  const house=(x,w,h,c,roof,k)=>{R_(x,1400-h,w,h,c,6);for(let y=1415-h;y<1390;y+=30)for(let xx=x+8+((y/30)%2)*22;xx<x+w-30;xx+=64)R_(xx,y,30,8,'rgba(255,200,170,.09)');
   R_(x+w*.68,1400-h-roof*.95,34,roof,shade(c,.6),5);smoke(x+w*.68+18,1400-h-roof,t,k*.23);S(P(`M${x-12},${1400-h} L${x+w/2},${1400-h-roof} L${x+w+12},${1400-h} Z`),shade(c,.7));for(let i=1;i<4;i++)L(`M${x+w/2-i*w/9},${1400-h-roof+i*roof/4} L${x+w/2+i*w/9},${1400-h-roof+i*roof/4}`,4,'rgba(0,0,0,.3)');
   for(let j=0;j<Math.floor(h/150)-1;j++)for(let i=0;i<2;i++){const wx=x+34+i*(w-124),wy=1430-h+j*150,lit=(i+j+k)%3;R_(wx-8,wy-8,72,102,shade(c,.62),5,30);R_(wx,wy,56,86,lit?'#ffcf72':'#2a1a3a',5,26);L(`M${wx+28},${wy} v86 M${wx},${wy+44} h56`,5);if(lit&&(i+j*2+k)%4==1){E(wx+28,wy+50,13,15,'#4a2540');F(`M${wx+10},${wy+86} q18,-34 36,0 Z`,'#4a2540')}R_(wx-10,wy+88,76,12,shade(c,1.3),4)}};
  house(-60,250,620,'#4a2a55',110,0);house(190,210,480,'#6a3356',90,1);house(400,260,720,'#3b2450',130,2);house(660,220,540,'#5e2f55',90,3);house(880,270,660,'#432852',120,4);
  R_(196,1270,200,130,'#2a1620',6);R_(212,1290,168,110,'#ffb45e',5);R_(190,1236,212,44,'#2f7d5a',5);words('BOOKS',296,1260,34,'#fff0d2');
  g.fillStyle='#2b1c3c';g.fillRect(-200,1400,1500,700);R_(-100,1400,1300,26,'#5a3a58',4);for(let r=0;r<10;r++)for(let i=-1;i<13;i++){const x=i*100+(r%2)*50,y=1460+r*62;E(x,y,44,22,r%2?'#3d2a4e':'#47304f');L(`M${x-26},${y-12} q26,-10 52,0`,4,'rgba(255,190,130,.22)')}
  carriage(((t*120)%2000)-500,1435,t);walker(((t*55+700)%1400)-140,1470,.9,t,1);walker(1240-((t*40+200)%1400),1455,.75,t,3,-1);
  R_(88,830,34,630,INK);R_(96,830,18,620,'#3a2a48');S(P('M60,830 L150,830 L134,750 L76,750 Z'),'#ffd97a');S(P('M66,750 L105,712 L144,750 Z'),'#1a1026');L('M105,752 V828',5);glow(105,790,190+Math.sin(t*9)*8,'rgba(255,215,120,.45)')},
 flag(t){fillGrad(['#1d2a57','#3b2a63','#a3405a'],H);rays(540,800,t,'rgba(255,214,130,.13)');g.save();g.translate(540,820);const wv=x=>Math.sin(x/130+t*3)*26;
  L('M-462,-520 V900',34,INK);L('M-462,-520 V900',22,'#f2b648');E(-462,-540,30,30,'#f2b648',6);
  g.save();g.beginPath();for(let x=-440;x<=440;x+=20)g.lineTo(x,-420+wv(x));for(let x=440;x>=-440;x-=20)g.lineTo(x,420+wv(x));g.closePath();g.fillStyle='#2f7d5a';g.fill();g.lineWidth=9;g.strokeStyle=INK;g.stroke();g.clip();g.fillStyle='#fbeedb';g.fillRect(-90,-500,180,1000);g.fillRect(-500,-90,1000,180);E(0,0,130,130,'#f2b648',9);words('P',0,6,180);
  for(let x=-440;x<440;x+=20){const k=Math.cos(x/130+t*3);g.fillStyle=k>0?`rgba(255,255,230,${k*.16})`:`rgba(10,5,30,${-k*.24})`;g.fillRect(x,-500,21,1000)}g.restore();g.restore();
  for(const s of[-1,1]){g.save();g.translate(540,0);g.scale(s,1);S(P('M620,-100 L330,-100 C420,240 470,520 500,800 C540,900 470,940 500,1000 C470,1300 420,1600 440,2100 L700,2100 Z'),'#8e2436');for(const x of[400,480,545])L(`M${x},-60 C${x+60},300 ${x+40},600 ${x+40},880`,9,'rgba(40,0,15,.45)');L('M486,960 q60,30 120,-10',26,'#f2b648');E(510,990,24,34,'#f2b648',5);g.restore()}
  for(let i=0;i<13;i++)S(P(`M${i*90-20},-20 q45,${120+Math.sin(t*2+i)*8} 90,0 Z`),i%2?'#8e2436':'#a82c40',5)},
 paradise(t){fillGrad(['#3a6fb0','#8fd0d8','#ffe4a0','#ffc063']);rays(540,700,t,'rgba(255,250,200,.18)');glow(540,700,520,'rgba(255,250,190,.8)');E(540,700,240,240,'#fff3b0');cloud(180+t*18,520,1,'#fff6e0');cloud(920-t*14,640,.8,'#fff0d0');birds(t,780,'#3a5a6a',7,70);
  F('M-100,1100 L120,820 L260,980 L420,760 L640,1010 L820,800 L1180,1080 L1180,1300 L-100,1300 Z','#7a9ac0');F('M120,820 L160,872 L120,862 L92,862 Z M420,760 L470,822 L420,808 L378,818 Z M820,800 L868,840 L820,836 L788,842 Z','#f4f8ff');
  F('M-100,1150 C150,900 330,1080 520,980 C740,860 900,1060 1180,960 L1180,1400 L-100,1400 Z','#5aa06a');
  for(const[x,w,h,i]of[[150,130,250,0],[300,170,360,1],[490,200,450,2],[710,160,320,3],[890,120,220,4]]){R_(x-w/2,1180-h,w,h,'#fbeedb',6);R_(x+w*.18,1180-h,w*.32,h,'rgba(190,130,90,.25)');S(P(`M${x-w/2-8},${1180-h} C${x-w/2},${1180-h-w*.8} ${x+w/2},${1180-h-w*.8} ${x+w/2+8},${1180-h} Z`),'#f2b648');L(`M${x-w*.28},${1180-h-w*.14} q${w*.04},${-w*.34} ${w*.24},${-w*.42}`,9,'rgba(255,255,220,.7)');R_(x-4,1180-h-w*.75,8,50,INK);S(P(`M${x+4},${1180-h-w*.75} q36,${-14+Math.sin(t*6+i)*9} 70,4 q-34,18 -70,22 Z`),i%2?'#c23b3b':'#2f7d5a',4);R_(x-w/2-6,1180-h+14,w+12,12,'#e2bd85',4);for(let j=0;j<h/100-1;j++){R_(x-18,1210-h+j*90,36,56,'#d9825a',5,18);if(w>140)for(const o of[-52,52])R_(x+o-10,1220-h+j*90,20,36,'#d9825a',4,10)}}
  F('M-200,1170 L1300,1170 L1300,2100 L-200,2100 Z','#7cbf5e');for(let i=0;i<120;i++){const x=(i*173)%1100,y=1200+(i*97)%700;L(`M${x},${y} l6,-18 M${x+10},${y} l2,-22`,4,'#5a9a44');if(i%5==0)E(x,y-24,9,9,['#ff6a4d','#ffd93d','#fbeedb','#c98ad8'][i%4],3)}
  const river=P('M430,1170 C640,1300 260,1420 560,1560 C860,1700 500,1850 620,2100 L1000,2100 C860,1800 1100,1700 800,1520 C520,1360 800,1280 600,1170 Z');S(river,'#4fb8d8');
  inside(river,()=>{for(let i=0;i<80;i++){const x=260+(i*137)%760,y=1180+((i*91+t*120)%760);const a=Math.abs(Math.sin(t*4+i));E(x,y,14*a+3,5,'rgba(255,224,110,.95)')}});
  at(610+Math.sin(t)*14,1620+t*22,.28,()=>ship(t,true));S(P('M380,1340 C480,1260 680,1260 780,1340 L780,1372 C680,1300 480,1300 380,1372 Z'),'#c9774a');for(let x=420;x<=740;x+=64)L(`M${x},${1318-Math.sin((x-380)/400*3.14)*34} v-44`,8,'#8a5530');
  palmTree(90,1560,1.2,t,0);palmTree(980,1580,1.05,t,3);for(let i=0;i<6;i++){const x=140+(i*190+Math.sin(t*1.3+i)*120)%900,y=1300+(i*83)%420+Math.sin(t*3+i)*40,f=Math.abs(Math.sin(t*14+i));E(x-12*f,y,13*f+2,18,['#ff6a4d','#ffd93d','#c98ad8'][i%3],3);E(x+12*f,y,13*f+2,18,['#ff6a4d','#ffd93d','#c98ad8'][i%3],3)}},
 jungle(t){fillGrad(['#0d1434','#154a5c','#0c1c31'],H);for(let i=0;i<50;i++)E((i*263)%1080,(i*97)%620,2.5,2.5,`rgba(230,255,240,${.35+.35*Math.sin(t*3+i)})`);glow(830,430,330,'rgba(180,240,220,.35)');E(830,430,112,112,'#d8f5de');E(800,400,24,24,'#b6dcc4');E(862,452,34,34,'#bfe2cb');E(852,388,13,13,'#b6dcc4');
  for(let i=0;i<9;i++){const x=i*140-20;F(`M${x},1900 C${x+20},1300 ${x-30},900 ${x+10},300 L${x+30},300 C${x+10},900 ${x+60},1300 ${x+44},1900 Z`,'#123a50')}mist(t,1050,.07);
  for(let i=0;i<7;i++){const x=i*180+20;F(`M${x},1900 C${x+30},1300 ${x-40},900 ${x+10},300 L${x+54},300 C${x+30},900 ${x+100},1300 ${x+80},1900 Z`,'#0f2f45');L(`M${x+30},400 c14,300 -20,600 20,900`,6,'rgba(120,200,190,.18)')}
  for(let i=0;i<6;i++){const x=60+i*200,l=380+(i*131)%420,sw=Math.sin(t*1.2+i)*36;L(`M${x},-60 Q${x+sw*2},${l*.6} ${x+sw},${l}`,11,'#0a2a30');for(let k=1;k<6;k++)E(x+sw*k/5+(k%2?16:-16),l*k/5,22,11,'#1a5048')}
  for(let i=0;i<14;i++)leaf(i%2?-60:1140,350+i*95,(i%2?0:3.14)+(i%3-1)*.4,.8+(i%3)*.15,i%3?'#123a4a':'#17505a',t,i);mist(t*1.4,1500,.09);
  for(const[x,y,o]of[[140,760,0],[930,900,1.7],[120,1280,3.1],[960,1220,4.4]])if(Math.abs(Math.sin(t*1.1+o))>.12){glow(x+26,y,70,'rgba(255,207,77,.3)');E(x,y,17,10,'#ffcf4d');E(x+52,y,17,10,'#ffcf4d');E(x,y,4,10,INK);E(x+52,y,4,10,INK)}
  for(let i=0;i<26;i++){const x=(i*211+Math.sin(t*.9+i)*90)%1080,y=600+(i*151)%1200+Math.cos(t*1.3+i)*60,a=.5+.5*Math.sin(t*4+i*2);glow(x,y,24,`rgba(210,255,150,${a*.8})`);E(x,y,4,4,`rgba(240,255,200,${a})`)}},
 bank(t){fillGrad(['#3a1f2e','#6b3a34','#3a1f2e'],H);for(let i=0;i<8;i++){R_(i*145-30,0,130,1250,i%2?'#5a2f30':'#653633',4);R_(i*145-8,880,86,320,'rgba(0,0,0,.14)',4,10)}R_(-100,850,1300,26,'#8a5530',5);
  R_(300,520,480,520,'#ffb45e',14,240);g.save();g.beginPath();g.roundRect(300,520,480,520,240);g.clip();glow(640,700,260,'rgba(255,240,180,.8)');cloud(420+t*20,720,.8,'#e8673f');F('M300,1040 L300,900 L420,840 L520,930 L640,800 L780,920 L780,1040 Z','#5b2f5f');at(540+t*8,980,.2,()=>ship(t));g.restore();L('M540,520 L540,1040 M300,780 L780,780',12);for(const s of[-1,1])S(P(`M${540+s*262},500 C${540+s*190},700 ${540+s*300},860 ${540+s*250},1060 L${540+s*330},1060 L${540+s*330},500 Z`),'#8e2436',6);
  for(const x0 of[-40,880]){R_(x0,480,240,370,'#3a1f22',7);for(let r=0;r<3;r++){let x=x0+14;for(let i=0;i<8&&x<x0+210;i++){const w=20+(i*7+r*5)%18,h=78+(i*13+r*11)%30;R_(x,590+r*118-h,w,h,['#2f6f6a','#c23b3b','#c9a24a','#3f5a9a'][(i+r)%4],4);L(`M${x+3},${590+r*118-h+16} h${w-6}`,4,'#fbeedb');x+=w+3}R_(x0+6,590+r*118,228,14,'#8a5530',4)}}
  L('M540,-20 V190',8);S(P('M360,200 C420,300 660,300 720,200 L690,190 C630,262 450,262 390,190 Z'),'#f2b648');for(const[x,y]of[[370,140],[455,196],[625,196],[710,140]])candle(x,y,t,x);
  R_(-100,1250,1300,800,'#2a1620');R_(-100,1250,1300,50,'#8a5530',6);for(let x=-80;x<1180;x+=200)R_(x,1340,170,420,'rgba(255,190,120,.07)',5,12);
  for(const[x,n]of[[90,7],[170,4],[1000,9]])for(let i=0;i<n;i++)E(x,1244-i*14,36,12,'#f2b648',5)},
 storm(t){fillGrad(['#141a3c','#3b2a63','#c9523f','#f79a3b']);for(let i=0;i<9;i++)cloud(((i*220+t*40)%1600)-260,480+i%3*100,1.3+(i%2)*.4,['#2b2257','#3b2a63','#221c4a'][i%3]);
  const n=Math.floor(t*1.3),f=(t*1.3)%1;if(f<.16){const x=160+(n*377)%760;L(`M${x},560 l-40,140 l50,10 l-60,170 l30,0 l-40,120`,18,'rgba(255,240,200,.45)');L(`M${x},560 l-40,140 l50,10 l-60,170 l30,0 l-40,120`,7,'#fffbe8');g.fillStyle=`rgba(255,240,220,${.3*(1-f/.16)})`;g.fillRect(-200,-200,1500,2400)}
  birds(t,760,INK,3,90);sea(t,1100,['#2f3f7a','#27346a'],40);for(let i=0;i<90;i++){const x=(i*173+t*220)%1200-60,y=(i*241+t*1100)%1900;L(`M${x},${y} l-14,44`,3,'rgba(200,220,255,.35)')}},
 beach(t){fillGrad(['#2b3a6a','#7a4a6a','#f08a4a']);glow(200,700,330,'rgba(255,210,130,.6)');E(200,700,120,120,'#ffd27a');cloud(700+t*12,560,.9,'#5b2f5f');birds(t,600,INK,4,40);
  for(let i=0;i<9;i++){const x=i*140-40;F(`M${x-130},1300 C${x-120},${760+i%3*90} ${x+120},${720+i%2*130} ${x+150},1300 Z`,i%2?'#123a3a':'#0f2f33');for(let k=0;k<9;k++)E(x-70+(k*47)%150,900+(k*83)%320+(i%2)*40,34,22,i%2?'#174838':'#143c36')}
  mist(t,1150,.09);for(let i=0;i<10;i++)leaf(i<5?-80:1160,700+(i%5)*130,i<5?-.2+(i%3)*.25:3.3-(i%3)*.25,.75,i%2?'#1f5a47':'#174838',t,i);palmTree(60,1180,.9,t,1);palmTree(1030,1140,1,t,4);
  F('M-200,1260 C200,1200 800,1310 1300,1230 L1300,2100 L-200,2100 Z','#e0a860');for(let i=0;i<150;i++)E((i*173)%1080,1300+(i*97)%640,6,3,i%3?'#c58a4a':'#f0c888');
  const w=Math.sin(t*1.6)*40;F(`M-200,${1780+w} C200,${1720+w} 700,${1840+w} 1300,${1750+w} L1300,2100 L-200,2100 Z`,'#3b7a9a');L(`M-200,${1780+w} C200,${1720+w} 700,${1840+w} 1300,${1750+w}`,16,'rgba(240,250,255,.85)');
  const cx=((t*55)%1300)-80;at(cx,1700,1,()=>{for(const s of[-1,1])for(let i=0;i<3;i++)L(`M${s*24},${i*9-6} l${s*26},${10+Math.sin(t*18+i)*8}`,6,'#8e2436');E(0,0,36,24,'#c23b3b',5);for(const s of[-1,1]){E(s*48,-24,14,11,'#c23b3b',4);E(s*10,-26,6,6,INK)}})},
};
