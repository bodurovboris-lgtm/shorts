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
 gent:{jaw:[158,34,294],skin:'#f0ac7c',hair:'#3b1f22',coat:'#1f3566',vest:'#c23b3b',hat:'top',band:'#c23b3b',stache:true,sideburns:true,eyes:'#5d7f8c'},
 prince:{jaw:[158,34,294],skin:'#f0ac7c',hair:'#3b1f22',coat:'#8e2436',vest:'#f2e3c2',hat:'bicorne',stache:true,sideburns:true,eyes:'#5d7f8c',medals:true},
 old:{jaw:[158,34,292],skin:'#e6a67c',hair:'#b9b3b0',coat:'#2b2a4a',vest:'#6d5a86',hat:'top',band:'#6d5a86',stache:true,sideburns:true,eyes:'#5d7f8c',wrinkles:true},
 settler:{jaw:[180,76,280],nose:'broad',skin:'#eeb084',hair:'#5a321f',coat:'#d9a65a',vest:'#8a5530',hat:'straw',eyes:'#6b4a35',stubble:true},
 woman:{jaw:[158,26,274],nose:'button',skin:'#f3bb92',hair:'#8a3d24',coat:'#2f6f6a',hat:'bonnet',eyes:'#4f6b45',long:true,freckles:true},
 child:{jaw:[164,44,250],nose:'button',skin:'#f4bd94',hair:'#c98a3c',coat:'#c23b3b',vest:'#f2e3c2',hat:'none',eyes:'#5d7f8c',child:true,freckles:true},
 banker:{jaw:[178,70,284],nose:'broad',skin:'#e8a579',hair:'#2c1a1a',coat:'#3f5a3a',vest:'#c9a24a',hat:'top',band:'#2a2145',eyes:'#6b4a35',beard:true,glasses:true},
 lady:{jaw:[164,34,272],nose:'button',skin:'#c98562',hair:'#241516',coat:'#6d3b78',hat:'bonnet',eyes:'#4a2f22',long:true}};
/* expression = smile(-1..1), open(0..1), lid(0..1), brow lift, brow tilt(+ worried), asym, wide(0..1) */
const MOODS={neutral:[.15,0,.1,0,0,0,0],smirk:[.5,0,.32,.1,-.5,1,0],grin:[1,.55,.26,.5,-.2,.3,0],happy:[.85,.45,.1,.7,0,0,0],
 pitch:[.7,.35,.18,.9,-.1,.4,0],shock:[-.15,.95,0,1.2,.5,0,1],worry:[-.55,.1,.12,.5,1,0,0],sad:[-.7,0,.4,0,1,0,0]};
const mixMood=(a,b,k)=>MOODS[a].map((v,i)=>v+(MOODS[b][i]-v)*ease(k));
/* hull of two circles: the building block of arms and fingers */
function hull(x0,y0,r0,x1,y1,r1){const p=new Path2D(),a=Math.atan2(y1-y0,x1-x0),b=Math.acos(Math.max(-1,Math.min(1,(r0-r1)/(Math.hypot(x1-x0,y1-y0)||1))));
 p.arc(x0,y0,r0,a+b,a-b+6.2832);p.arc(x1,y1,r1,a-b,a+b);p.closePath();return p}
const bone=ps=>ps.slice(1).map((q,i)=>hull(...ps[i],...q));
function outline(paths,w){g.strokeStyle=INK;g.lineWidth=w;g.lineJoin=g.lineCap='round';for(const p of paths)g.stroke(p)}
function fillAll(paths,c){g.fillStyle=c;for(const p of paths)g.fill(p)}
/* cel shadow that follows the contour */
function celled(p,c,k=.8,dx=-13,dy=-11){g.fillStyle=shade(c,k);g.fill(p);g.save();g.clip(p);g.translate(dx,dy);g.fillStyle=c;g.fill(p);g.restore()}
/* a hand from the wrist pointing along +x, thumb on +y. pose: open | relaxed | hold | point */
const HANDS={
 open:{f:[[[72,-36,19],[116,-55,16],[152,-70,13]],[[82,-14,22],[140,-24,19],[188,-31,15]],[[86,11,23],[150,12,20],[202,12,16]],[[76,35,22],[132,48,19],[174,58,16]]],t:[[28,28,29],[60,72,22],[90,100,17]]},
 relaxed:{f:[[[70,-37,19],[108,-46,16],[132,-31,13]],[[80,-16,22],[130,-21,19],[160,-2,15]],[[84,8,23],[138,9,20],[167,32,16]],[[76,31,22],[126,40,19],[150,64,15]]],t:[[28,28,29],[64,66,22],[98,80,17]]},
 hold:{f:[[[64,-38,20],[106,-40,19],[96,-24,16]],[[70,-15,23],[124,-14,21],[112,2,18]],[[72,11,23],[128,13,21],[116,29,18]],[[66,36,22],[114,39,20],[104,54,17]]],t:[[24,30,29],[58,64,23],[104,58,18]]},
 point:{f:[[[60,-38,20],[100,-38,19],[88,-24,16]],[[66,-16,23],[114,-14,21],[100,0,18]],[[68,9,23],[116,12,21],[100,26,18]],[[74,35,23],[146,36,20],[204,38,16]]],t:[[24,30,29],[60,60,22],[100,48,17]]}};
function palm(x,y,a,skin,pose='open',s=1,flip=1,flex=0){const H_=HANDS[pose]||HANDS.open;at(x,y,s,()=>{g.scale(1,flip);
  const fingers=H_.f.map((f,i)=>bone(f.map((q,j)=>[q[0]-(j==2?flex*(3+i*2):0),q[1]+(j==2?flex*(5+i*2):0),q[2]]))),thumb=bone(H_.t);
  const root=[hull(0,0,40,66,-4,54),hull(8,14,36,60,30,34)],dk=shade(skin,.8);
  outline([...root,...fingers.flat(),...thumb],15);
  fingers.forEach(f=>{outline(f,7);f.forEach(p=>celled(p,skin,.84,-6,-7))});
  fillAll(root,skin);g.save();g.clip(root[0]);F('M-60,-80 L130,-80 L130,-34 C80,-26 30,-30 -60,-20 Z','rgba(120,40,30,.18)');g.restore();
  if(pose=='open'||pose=='relaxed'){L('M20,-20 C50,-8 62,14 60,34',4,'rgba(90,35,25,.4)')}
  outline(thumb,7);thumb.forEach(p=>celled(p,skin,.84,-6,-7));g.fillStyle=skin;g.fill(hull(16,20,30,46,48,24));
  L('M34,18 C58,34 64,52 62,66',4,'rgba(90,35,25,.45)');
  const nail=(p,q)=>{const an=Math.atan2(q[1]-p[1],q[0]-p[0]);g.save();g.translate(q[0],q[1]);g.rotate(an);E(-4,0,11,8,'#ffd9cc');g.strokeStyle=dk;g.lineWidth=2.5;g.stroke();g.restore()};
  if(pose=='open')H_.f.forEach(f=>nail(f[1],f[2]));else if(pose=='point')nail(H_.f[3][1],H_.f[3][2]);
  nail(H_.t[1],H_.t[2])},a)}
/* h = {x,y (wrist), a (hand angle), pose, s, flip} in character coordinates */
function arm(side,h,c,t=0){if(h.pose!='hold'&&!h.still)h={...h,x:h.x+Math.sin(t*2.3+side*2)*5,y:h.y+Math.sin(t*3.1+side)*8};const S0=[side*262,488],W0=[h.x,h.y],dx=W0[0]-S0[0],dy=W0[1]-S0[1],d=Math.hypot(dx,dy)||1;
 let L1=330,L2=300;if(d>L1+L2-18){const k=d/(L1+L2-18);L1*=k;L2*=k}
 const base=Math.atan2(dy,dx),al=Math.acos(Math.max(-1,Math.min(1,(L1*L1+d*d-L2*L2)/(2*L1*Math.max(d,Math.abs(L1-L2)+1)))));
 const elbows=[1,-1].map(k=>[S0[0]+Math.cos(base+k*al)*L1,S0[1]+Math.sin(base+k*al)*L1]),score=e=>side*e[0]+.6*e[1];
 const El=score(elbows[0])>score(elbows[1])?elbows[0]:elbows[1];
 const col=shade(c.coat,side<0?1.05:.98),up=hull(...S0,70,...El,55),fore=hull(...El,55,...W0,43),a=Math.atan2(W0[1]-El[1],W0[0]-El[0]),ux=Math.cos(a),uy=Math.sin(a);
 /* no outline round the shoulder, so the sleeve grows out of the coat */
 outline([hull(S0[0]+(El[0]-S0[0])*.42,S0[1]+(El[1]-S0[1])*.42,64,...El,55),fore],15);celled(up,col,.78);
 if(d<420)outline([fore],13);celled(fore,col,.74);
 /* elbow folds and seam */
 g.save();g.translate(...El);g.rotate(a);L('M-6,-40 q18,26 2,52',6,'rgba(10,6,30,.4)');L('M24,-44 q10,20 0,40',5,'rgba(10,6,30,.3)');L('M-30,22 q14,10 30,8',4,'rgba(255,230,200,.25)');g.restore();
 g.setLineDash([3,15]);L(`M${S0[0]},${S0[1]-42} L${El[0]},${El[1]-30} L${W0[0]},${W0[1]-22}`,4,'rgba(255,225,190,.3)');g.setLineDash([]);
 /* cuff with buttons and shirt frill */
 g.save();g.translate(...W0);g.rotate(a);
  for(const k of[-34,-11,12,35])E(14,k,19,15,'#fbeedb',5);
  const cuff=P('M-74,-52 C-44,-58 -10,-64 12,-60 L14,60 C-10,64 -44,58 -74,50 Z');S(cuff,shade(c.coat,.68),7);L('M-4,-58 L-2,58',7,'#f2b648');for(const k of[-26,8]){E(-40,k,11,11,'#f2b648',4);E(-43,k-3,3,3,'#fff0b0')}g.restore();
 palm(h.x+ux*20,h.y+uy*20,h.a??a,c.skin,h.pose||'open',(h.s||.92)*1.04,h.flip??(side<0?1:-1),h.pose=='open'||!h.pose?.5+.5*Math.sin(t*3.2+side):0)}
function person(name,o={}){const c=PEOPLE[name],{mood='neutral',t=0,look=0,wink=0,ph=0,body=true,turn=Math.sin(t*.9+ph)*.35,arms,hatLift=0,hold}=o;
 const m=typeof mood=='string'?MOODS[mood]:mood,[smile,open,lid0,lift,tilt,asym,wide]=m;
 const dark=shade(c.skin,.78),hi=shade(c.hair,1.75),T=turn*34;const blink=Math.max(0,1-Math.abs(((t+ph*1.7)%3.1)-1.4)/.09);
 const breathe=Math.sin(t*2.1+ph);
 g.save();g.translate(0,breathe*5);if(c.child)g.scale(.82,.82);
 if(body){const coat=P('M-430,900 C-430,560 -310,420 -120,335 L0,470 L120,335 C310,420 430,560 430,900 Z');g.save();g.translate(0,900);g.scale(1+breathe*.006,1+breathe*.004);g.translate(0,-900);S(coat,c.coat);
  inside(coat,()=>{F('M70,300 L460,400 L460,900 L160,900 C195,700 175,500 70,300 Z','rgba(10,6,30,.35)');L('M-418,900 C-418,570 -310,440 -132,350',14,'#ff9a45');
   for(const s of[-1,1]){L(`M${s*300},560 C${s*262},640 ${s*286},730 ${s*250},900`,9,'rgba(10,6,30,.4)');L(`M${s*330},640 q${-s*34},30 ${-s*20},80`,6,'rgba(10,6,30,.35)');R_(s*230-70,790,140,34,shade(c.coat,1.18),5,8)}
   g.setLineDash([3,16]);L('M-398,900 C-398,590 -300,458 -140,378',5,'rgba(255,225,190,.35)');L('M398,900 C398,590 300,458 140,378',5,'rgba(255,225,190,.25)');g.setLineDash([])});
  S(P('M-86,190 C-84,280 -94,340 -100,390 L100,390 C94,340 84,280 86,190 Z'),shade(c.skin,.9));E(0,268,86,46,'rgba(120,40,40,.3)');L('M-52,300 q10,40 30,66',5,'rgba(120,40,40,.3)');
  if(c.vest){S(P('M-108,470 L-124,900 L124,900 L108,470 L0,620 Z'),c.vest,6);for(const y of[690,765,840])E(0,y,15,15,'#f2b648',5);L('M-90,720 Q-40,800 12,770',6,'#f2b648')}
  if(c.long){S(P('M-105,330 C-50,372 50,372 105,330 L60,420 L0,455 L-60,420 Z'),'#fbeedb');for(let i=-4;i<=4;i++)E(i*22,388-i*i*2.6+18,12,12,'#fbeedb',4);E(0,462,26,30,'#f2b648',6);E(-6,454,8,9,'#fff0b0');L('M-200,520 C-120,700 -110,800 -120,900',7);L('M200,520 C120,700 110,800 120,900',7);for(let y=540;y<880;y+=70){L(`M-30,${y} l60,34 M30,${y} l-60,34`,5,'#fbeedb')}}
  else{const sw=Math.sin(t*2.6+ph)*7;S(P(`M-110,318 C-50,365 50,365 110,318 L66,424 L${100+sw},560 Q60,540 ${40+sw},590 Q0,556 ${-40+sw},592 Q-60,540 ${-100+sw},560 L-66,424 Z`),'#fbeedb');L('M-66,424 C-20,450 20,450 66,424',6);L(`M-22,446 Q-46,510 ${-40+sw},578`,4);L(`M26,448 Q50,510 ${44+sw},570`,4);E(0,434,17,21,'#c23b3b',5);E(-4,428,5,6,'#ffd0c0');
   for(const s of[1,-1]){g.save();g.scale(s,1);S(P('M-116,268 L-172,332 L-148,380 L-245,440 L-188,476 L-40,655 L0,608 L-110,420 Z'),shade(c.coat,s>0?1.3:.8));g.setLineDash([3,14]);L('M-130,300 L-166,344 L-140,386 L-222,440 L-180,466 L-42,630',4,'rgba(255,230,200,.6)');g.setLineDash([]);
    for(const y of[660,750,840]){E(-150,y,23,23,'#f2b648',6);E(-157,y-7,6,6,'#fff0b0');E(-150,y,11,11,'#c98a28')}g.restore()}
   if(c.medals){for(const[x,y,col]of[[-250,590,'#f2b648'],[-185,615,'#c9d2dc'],[-220,695,'#f2b648']]){R_(x-14,y-52,28,44,'#2f7d5a',5);E(x,y+8,30,30,col,6);words('★',x,y+9,34,INK);if(Math.sin(t*5+x)>.8)words('✦',x+18,y-10,46,'#fffbe0')}
     L('M-250,430 L190,790',46,INK);L('M-250,430 L190,790',34,'#f2b648');for(const s of[-1,1]){S(P(`M${s*200},400 C${s*300},390 ${s*390},450 ${s*392},520 L${s*220},470 Z`),'#f2b648',6);for(let i=0;i<8;i++)L(`M${s*(232+i*22)},${472+i*7} q${s*3},30 0,${52+Math.sin(t*6+i)*4}`,9,'#e0a030')}}}
  g.restore()}
 g.save();g.translate(0,(o.talk||0)*Math.abs(Math.sin(t*5.2))*7+Math.sin(t*1.7+ph)*3);g.rotate(Math.sin(t*1.3+ph)*.028+(smile-.2)*.02+turn*.03+(o.talk||0)*Math.sin(t*4.1)*.022);
 const sway=Math.sin(t*1.8+ph)*8;
 if(c.long){for(const s of[-1,1]){S(P(`M${s*190},-150 C${s*300},-60 ${s*290},200 ${s*230+sway},310 C${s*180+sway},340 ${s*130},300 ${s*140},240 L${s*170},-60 Z`),shade(c.hair,s<0?1:.75));for(let i=0;i<3;i++)L(`M${s*(206+i*20)},${-60+i*30} C${s*(252+i*8)},60 ${s*(236-i*6)},170 ${s*(196+i*12)+sway},${270-i*26}`,5,hi)}}
 else for(const s of[-1,1]){S(P(`M${s*150},-170 C${s*260},-160 ${s*262},-60 ${s*232},-20 C${s*268},20 ${s*246},100 ${s*188+sway*.5},118 C${s*210},80 ${s*190},50 ${s*168},40 L${s*150},-100 Z`),shade(c.hair,s<0?1:.75));L(`M${s*214},-110 q${s*30},40 0,76 q${s*26},34 ${-s*6},76`,6,hi)}
 for(const s of[-1,1]){const ex=-T*.45,ear=P(`M${s*176+ex},-44 C${s*244+ex},-86 ${s*256+ex},40 ${s*206+ex},62 C${s*190+ex},80 ${s*176+ex},74 ${s*170+ex},60 Z`);outline([ear],13);g.fillStyle=s<0?c.skin:dark;g.fill(ear);
  L(`M${s*194+ex},-26 C${s*232+ex},-40 ${s*230+ex},28 ${s*194+ex},38`,6,'rgba(110,40,30,.6)');L(`M${s*200+ex},-4 q${s*16},8 ${s*2},26`,5,'rgba(110,40,30,.5)')}
 const [jw,cw,ch]=c.jaw||[160,38,292];
 const face=P(`M-190,-130 C-200,-266 200,-266 190,-130 C194,-40 ${jw+28},40 ${jw},${ch-172} C${jw-18},${ch-84} ${cw+56},${ch-18} ${cw},${ch} C${cw*.45},${ch+17} ${-cw*.45},${ch+17} ${-cw},${ch} C${-cw-56},${ch-18} ${-jw+18},${ch-84} ${-jw},${ch-172} C${-jw-28},40 -194,-40 -190,-130 Z`);
 outline([face],15);celled(face,c.skin,.8,-30+turn*22,-14);
 inside(face,()=>{
  const soft=(x,y,r,col)=>glow(x,y,r,col);
  soft(-70+T,-150,200,'rgba(255,226,190,.34)');soft(-108+T,66,86,'rgba(235,84,70,.36)');soft(112+T,66,86,'rgba(235,84,70,.3)');
  for(const s of[-1,1])soft(s*84+T,-44,92,'rgba(150,60,60,.17)');
  F('M-220,-270 L220,-270 L220,-128 C60,-96 -60,-96 -220,-128 Z','rgba(110,40,60,.26)');
  L(`M-186,-110 C-188,20 ${-jw-6},110 ${-cw-18},${ch-12}`,13,'rgba(255,196,128,.85)');E(T*.6,ch-34,34,15,'rgba(255,220,185,.34)');
  if(c.freckles)for(const s of[-1,1])for(let i=0;i<7;i++)E(s*(76+(i%4)*21)+T,40+Math.floor(i/4)*20+(i%2)*7,4,3.6,'rgba(150,70,40,.5)');
  if(c.stubble)for(let i=0;i<190;i++)E(-140+(i*53)%280+T*.5,128+(i*37)%170,2.3,2.3,'rgba(90,45,30,.34)');
  if(c.beard){F('M-220,60 C-120,130 -60,108 0,120 C60,108 120,130 220,60 L220,360 L-220,360 Z',c.hair);for(let i=-8;i<=8;i++)L(`M${i*22},${196+Math.abs(i)*2} q${i*3},40 ${i*2},86`,4,hi)}});
 if(c.sideburns)for(const s of[-1,1]){S(P(`M${s*190},-110 L${s*150},-112 C${s*150},-20 ${s*142},40 ${s*114},100 C${s*130},96 ${s*140},108 ${s*150},92 C${s*168},80 ${s*178},66 ${s*182},46 Z`),c.hair,5);for(let i=0;i<5;i++)L(`M${s*(156+i*7)},${-92+i*12} q${-s*3},56 ${-s*(18+i*2)},${110-i*16}`,3,shade(c.hair,1.3))}
 g.save();g.translate(T,0);
 if(c.wrinkles){L('M-116,-170 C-60,-188 60,-188 116,-170',4,'rgba(90,35,30,.7)');L('M-86,-196 C-40,-208 40,-208 86,-196',3,'rgba(90,35,30,.6)');for(const s of[-1,1]){L(`M${s*150},-34 q${s*16},-4 ${s*28},-14`,3.5);L(`M${s*150},-18 q${s*14},6 ${s*28},12`,3.5);L(`M${s*56},32 q${s*34},16 ${s*66},-4`,3,'rgba(90,35,30,.55)');L(`M${s*62},96 C${s*100},128 ${s*108},168 ${s*98},200`,4,'rgba(90,35,30,.7)')}}
 /* eyes: eyeball, iris, both lids, lashes */
 const sac=[0,1,0,-1,0,0,1,-.6][Math.floor(t*1.5+ph*3)%8]*5,es=c.child?1.14:c.long?1.08:1,squint=Math.max(0,smile-.6)*(open>.3?1:.4);
 for(const s of[-1,1]){const x=s*84,y=-30,w=s>0?wink:0;g.save();g.translate(x,y);
  if(wide>.5){const r=50+20*back(wide*2-1);E(0,0,r,r*1.06,'#fff8ee',9);const j=Math.sin(t*26+s)*2.5,ix=j+(look+sac)*.6;E(ix,0,24,24,c.eyes);E(ix,0,24,24,'rgba(0,0,0,0)',4);E(ix,0,10,10,INK);E(ix-8,-9,7,7,'#fff');L(`M-46,${r+14} Q0,${r+32} 46,${r+14}`,4);L(`M-40,${-r-14} Q0,${-r-30} 40,${-r-14}`,4,'rgba(90,35,30,.6)');g.restore();continue}
  g.scale(s*es,es);const lid=Math.min(1,.07+lid0+blink+w);
  const eye=P('M-52,6 C-38,-34 26,-46 58,-10 C42,28 -26,40 -52,6 Z');
  if(lid<.86){g.fillStyle='#fdf3e6';g.fill(eye);inside(eye,()=>{const ix=(look+sac)*s;const gr=g.createRadialGradient(ix,8,3,ix,0,29);gr.addColorStop(0,shade(c.eyes,1.6));gr.addColorStop(.65,c.eyes);gr.addColorStop(1,shade(c.eyes,.45));E(ix,0,28,29,gr);E(ix,0,13,14,INK);E(ix-s*9,-9,8,8,'#fff');E(ix+s*9,10,3.5,3.5,'#fff');
     F('M-70,-60 L70,-60 L70,-18 C30,-30 -30,-26 -70,-4 Z','rgba(100,50,80,.22)');
     const ye=-40+lid*70;g.fillStyle=shade(c.skin,.9);const lp=new Path2D();lp.moveTo(-70,-80);lp.lineTo(-70,ye+22);lp.quadraticCurveTo(0,ye-16,70,ye+12);lp.lineTo(70,-80);g.fill(lp);L(`M-62,${Math.min(8,ye+20)} Q0,${ye-14} 64,${Math.min(-6,ye+11)}`,8);
     if(squint>0){const yb=40-squint*42;F(`M-70,60 L-70,${yb} Q0,${yb-16} 70,${yb-4} L70,60 Z`,shade(c.skin,.97));L(`M-56,${yb} Q0,${yb-16} 60,${yb-4}`,4,'rgba(90,35,30,.65)')}});
   const top=Math.max(0,(lid-.2)*44);L(`M-54,${6+top*.2} C-38,${-34+top} 26,${-46+top} 60,${-10+top*.6}`,10);L(`M56,${-12+top*.6} q12,-4 19,-15`,6);
   if(c.long){L(`M38,${-27+top} q10,-8 13,-21`,6);L(`M14,${-34+top} q4,-9 4,-19`,5)}}
  else{L('M-52,4 Q4,30 58,-6',10);L('M56,-5 l17,6',5);if(c.long)for(const[i,j]of[[30,13],[6,19]])L(`M${i},${j} l6,17`,5)}
  L('M-28,30 C0,40 26,34 44,18',3.5,'rgba(90,35,30,.6)');L('M-44,-44 C-14,-68 28,-66 54,-40',4,'rgba(90,35,30,.45)');g.restore()}
 if(c.glasses){for(const s of[-1,1]){E(s*84,-28,70,62,'rgba(190,225,255,.14)',7);L(`M${s*84-36},-58 l30,-12`,6,'rgba(255,255,255,.8)');L(`M${s*154},-34 l${s*30},-8`,6)}L('M-14,-34 Q0,-50 14,-34',7)}
 for(const s of[-1,1]){const x=s*86,up=lift*24+(asym&&s>0?asym*14:0)+Math.sin(t*2.3+ph)*3,inY=-tilt*28,outY=tilt*13,y=-102-up*.8;
  S(P(`M${x-s*54},${y+2+inY} C${x-s*20},${y-24+inY} ${x+s*40},${y-22+outY} ${x+s*76},${y+16+outY} C${x+s*36},${y-1+outY} ${x-s*10},${y+1+inY} ${x-s*52},${y+14+inY} Z`),shade(c.hair,.8),6);
  for(let i=0;i<5;i++)L(`M${x+s*(-36+i*22)},${y+3+inY*(1-i/5)+outY*i/5+(i>3?6:0)} l${s*13},${-10}`,3,hi)}
 /* nose */
 g.save();g.translate(turn*18,0);const ink='rgba(70,22,22,.85)';
 if(c.nose=='button'){F('M10,24 C16,50 36,62 30,82 C24,92 10,94 0,92 C14,76 14,54 10,24 Z','rgba(150,60,40,.22)');L('M20,58 C40,70 36,96 6,95 C-6,96 -14,92 -16,85',6.5,ink);E(-6,86,5,3.5,ink);E(10,70,8,10,'rgba(255,238,215,.75)')}
 else if(c.nose=='broad'){F('M6,-24 C14,20 44,56 46,84 C42,100 20,104 4,96 C24,78 20,40 6,-24 Z','rgba(150,60,40,.24)');L('M28,50 C52,70 58,98 34,100 C24,100 20,96 18,94 C10,108 -14,108 -20,95 C-30,104 -52,96 -42,70',7,ink);E(-24,90,8,5,ink);E(22,88,7,4.5,ink);E(6,70,11,13,'rgba(255,238,215,.65)')}
 else{F('M6,-30 C10,10 46,66 38,86 C32,100 14,104 2,96 C26,84 20,40 6,-30 Z','rgba(150,60,40,.26)');L('M10,-20 C14,20 42,58 38,80 C36,96 20,100 8,94',7,ink);L('M8,94 C0,108 -24,106 -28,90 C-32,80 -26,72 -18,72',6,ink);E(-12,92,8,4.5,ink);L('M-4,-14 L16,50',7,'rgba(255,235,210,.55)');E(16,72,9,11,'rgba(255,240,220,.7)')}
 E(0,112,30,7,'rgba(140,50,50,.16)');g.restore();
 /* mouth: lips, teeth, tongue */
 {const fem=c.long,lip=fem?'#c04a5c':shade(c.skin,.74),talk=o.talk||0,o2=Math.max(0,open*(1-talk*.6)+talk*Math.abs(Math.sin(t*10.5))*Math.abs(Math.sin(t*3.7+1))*.8);
  const w=(c.child?52:64)+Math.max(0,smile)*24-(wide>.5?12:0),yl=170-smile*20,yr=170-smile*20-asym*22;
  if(o2<.08){const cy=172+smile*30,mid=(yl+yr)/4+cy/2;
   F(`M${-w},${yl} Q0,${cy} ${w},${yr} Q0,${cy+(fem?48:34)} ${-w},${yl} Z`,lip);
   if(fem)F(`M${-w},${yl} C${-w*.5},${yl-14} -16,${mid-24} 0,${mid-13} C16,${mid-24} ${w*.5},${yr-14} ${w},${yr} Q0,${cy} ${-w},${yl} Z`,shade(lip,.85));
   E(-8,mid+(fem?14:11),18,5,'rgba(255,225,215,.5)');L(`M${-w},${yl} Q0,${cy} ${w},${yr}`,7.5);for(const[px,py,k]of[[-w,yl,-1],[w,yr,1]])L(`M${px-k*2},${py-9} q${k*11},8 ${k*3},19`,5)}
  else{const top=168+smile*12-o2*(wide>.5?44:14),bot=176+smile*28+o2*(wide>.5?122:98);const mp=new Path2D();mp.moveTo(-w,yl);mp.quadraticCurveTo(0,top,w,yr);mp.bezierCurveTo(w*.8,bot,-w*.8,bot,-w,yl);mp.closePath();
   outline([mp],25);g.strokeStyle=lip;g.lineWidth=16;g.stroke(mp);g.fillStyle='#4a1020';g.fill(mp);
   inside(mp,()=>{const tb=Math.min(yl,yr)+(wide>.5?-6:22);F(`M-130,60 L130,60 L130,${tb-10} Q0,${tb+14} -130,${tb-10} Z`,'#fff6e8');for(const k of[-52,-26,0,26,52])L(`M${k},${tb-24} l0,30`,2.5,'rgba(120,80,80,.35)');
     const bl=bot*.72+yl*.28;E(0,bl+12,54,28+o2*8,'#d05a62');L(`M0,${bl-6} l0,28`,4,'#a8404a');E(-18,bl-2,14,6,'rgba(255,190,190,.45)');if(o2>.6)F(`M-70,${bl+30} Q0,${bl+6} 70,${bl+30} L70,${bl+60} L-70,${bl+60} Z`,'rgba(255,246,232,.8)')});
   outline([mp],5)}
  if(!c.beard)L('M-26,244 C0,252 26,249 42,239',4.5,'rgba(90,35,30,.55)')}
 if(c.stache){const tw=Math.sin(t*3.1)*3+smile*6;for(const s of[-1,1]){S(P(`M0,126 C${s*34},112 ${s*70},154 ${s*118},${128-tw} C${s*146},${112-tw} ${s*134},${86-tw} ${s*114},${92-tw} C${s*130},${118-tw} ${s*100},134 ${s*76},122 C${s*50},104 ${s*18},100 0,112 Z`),shade(c.hair,.8),4);for(let i=0;i<3;i++)L(`M${s*(10+i*6)},${116+i*5} q${s*30},${i*2} ${s*(62+i*8)},${14-i*3}`,3,hi)}}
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
 if(arms){if(arms.l)arm(-1,arms.l,c,t);if(arms.r)arm(1,arms.r,c,t)}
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
