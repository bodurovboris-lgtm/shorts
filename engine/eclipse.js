/* Solar eclipse scenes. Loaded after engine.js. Set "backdrop":"eclipse", "wipe":"iris". */
BACKDROPS.eclipse=(t,tint)=>{
  const [a,b]={dusk:['#3b2a78','#07061a'],ember:['#7a2f3e','#12050f'],teal:['#11546b','#031019'],gold:['#6b4a12','#120a02'],deep:['#1a2158','#03040f']}[tint]||['#1a2158','#03040f'];
  const gr=g.createRadialGradient(W/2,H*.4,60,W/2,H*.45,H*.72);gr.addColorStop(0,a);gr.addColorStop(1,b);g.fillStyle=gr;g.fillRect(0,0,W,H);
  for(let i=0;i<150;i++){g.globalAlpha=.2+.7*Math.abs(Math.sin(t*(.8+rnd(i))+i));g.fillStyle=i%11?'#fff':'#ffdf9a';g.beginPath();g.arc(rnd(i+17)*W,(rnd(i+317)*H+t*(3+i%4*3))%H,.8+rnd(i+617)*2.4,0,7);g.fill()}g.globalAlpha=1;
};
const GOLD='#ffd23f',cap=(v,y,u,size=54,col='#fff')=>text(v,W/2,y,size,{font:'Montserrat ExtraBold',color:col,scale:outBack(u/.3)});
function sun(x,y,r,t){
  const gl=g.createRadialGradient(x,y,r*.8,x,y,r*2.1);gl.addColorStop(0,'rgba(255,200,60,.65)');gl.addColorStop(1,'rgba(255,160,20,0)');g.fillStyle=gl;g.beginPath();g.arc(x,y,r*2.1,0,7);g.fill();
  g.save();g.translate(x,y);g.rotate(t*.25);g.fillStyle='rgba(255,210,80,.55)';for(let i=0;i<16;i++){g.rotate(6.283/16);g.beginPath();g.moveTo(r*1.08,-r*.07);g.lineTo(r*(1.34+.08*Math.sin(t*4+i)),0);g.lineTo(r*1.08,r*.07);g.fill()}g.restore();
  const c=g.createRadialGradient(x-r*.3,y-r*.3,r*.1,x,y,r);c.addColorStop(0,'#fffbe0');c.addColorStop(.6,'#ffd23f');c.addColorStop(1,'#ff9a1f');g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,7);g.fill();
}
function moonDisc(x,y,r,lit=true){
  if(lit){const c=g.createRadialGradient(x-r*.3,y-r*.35,r*.1,x,y,r);c.addColorStop(0,'#f4f2ea');c.addColorStop(1,'#8d8c99');g.fillStyle=c}else g.fillStyle='#06050c';
  g.beginPath();g.arc(x,y,r,0,7);g.fill();
  if(lit){g.fillStyle='rgba(70,68,90,.3)';for(const [dx,dy,k] of [[-.3,-.1,.2],[.25,.3,.26],[.1,-.45,.12],[-.15,.45,.14],[.48,-.12,.1]]){g.beginPath();g.arc(x+dx*r,y+dy*r,k*r,0,7);g.fill()}}
}
function corona(x,y,r,a,t){
  if(a<=0)return;g.save();g.globalAlpha=a;
  const gl=g.createRadialGradient(x,y,r*.95,x,y,r*2.6);gl.addColorStop(0,'rgba(255,255,255,.95)');gl.addColorStop(.18,'rgba(190,215,255,.45)');gl.addColorStop(1,'rgba(120,150,255,0)');g.fillStyle=gl;g.beginPath();g.arc(x,y,r*2.6,0,7);g.fill();
  g.translate(x,y);for(let i=0;i<46;i++){const an=i/46*6.283+rnd(i)*.1,L=r*(1.35+rnd(i+9)*1.1*(1+.5*Math.abs(Math.cos(an))))*(1+.05*Math.sin(t*3+i));
    g.fillStyle='rgba(230,240,255,.2)';g.beginPath();g.moveTo(Math.cos(an-.07)*r,Math.sin(an-.07)*r);g.lineTo(Math.cos(an)*L,Math.sin(an)*L);g.lineTo(Math.cos(an+.07)*r,Math.sin(an+.07)*r);g.fill()}
  g.restore();
}
/* k: 0 = moon just touching, 1 = total */
function eclipseDisc(x,y,r,k,t){
  const total=clamp((k-.93)/.07);corona(x,y,r,total,t);if(total<1)sun(x,y,r,t);if(total>0)corona(x,y,r,total*.6,t);
  const off=(1-k)*r*2.05;moonDisc(x+off,y-off*.35,r*1.03,false);
  if(k>.86&&k<.985){g.save();g.translate(x-r*.95,y+r*.33);sparkle(0,0,r*.55,1-Math.abs(k-.93)/.07);g.restore()}
}
function palm(x,y,s){g.save();g.translate(x,y);g.scale(s,s);g.strokeStyle='#05040a';g.fillStyle='#05040a';g.lineWidth=20;g.lineCap='round';g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(22,-110,4,-220);g.stroke();
  for(const a of [-2.9,-2.3,-1.6,-.9,-.25,.35]){g.beginPath();g.moveTo(4,-220);g.quadraticCurveTo(4+Math.cos(a)*80,-260+Math.sin(a)*50,4+Math.cos(a)*140,-215+Math.sin(a)*70);g.quadraticCurveTo(4+Math.cos(a)*70,-228+Math.sin(a)*40,4,-220);g.fill()}g.restore()}
function ground(y,dark='#05040a'){g.fillStyle=dark;g.beginPath();g.moveTo(0,y);g.quadraticCurveTo(W*.35,y-55,W*.65,y-5);g.quadraticCurveTo(W*.85,y+25,W,y-20);g.lineTo(W,H);g.lineTo(0,H);g.fill()}
/* stylised map, lon/lat */
const MX=lon=>540+(lon-18)*14.3,MY=lat=>800-(lat-28)*17;
const LAND=[
 [[-17,14.7],[-16.5,19],[-17,21],[-14.5,26],[-13,28],[-10,29.5],[-9.8,31.5],[-8.5,33.3],[-6.8,34],[-5.9,35.8],[-2,35.1],[0,35.8],[3,36.8],[8.6,36.9],[10,37.3],[11,37],[10.5,35.8],[10,34],[11,33.2],[13,32.9],[15.5,32.3],[18.5,30.4],[20,31],[20,32.5],[23,32.5],[25,31.6],[29,30.9],[32,31.1],[32.5,30],[33.5,28],[35,24.5],[37,21],[38.5,18],[41,15],[43,12.5],[43.3,11.5],[47,11.2],[51.3,11.8],[50.8,9.5],[48,5],[42,0],[9,0],[9,4],[5,6],[-2,5],[-8,4.5],[-13,9]],
 [[-9.3,43],[-8,43.7],[-2,43.5],[-1,46],[-4.5,48.3],[-1.5,49.7],[2,51],[5,53],[40,53],[55,50],[55,45],[48,42],[40,43],[37,47],[33,46],[29,45.5],[28,43.5],[29,41],[26,41],[23,40.5],[24,38],[23,36.5],[21,38],[19.5,40],[19,42],[15,44.5],[13.5,45.7],[12.3,45.5],[12.3,44],[14,42.5],[16,41.8],[18.5,40],[16.5,40.5],[17,39],[16,38],[15.5,40],[11,42.5],[10,44],[8.5,44.4],[6,43],[3.2,42.4],[.8,41],[-.3,39.5],[0,38.7],[-.8,37.6],[-2.2,36.7],[-5.4,36.1],[-6.3,36.6],[-7.4,37.2],[-9,37],[-9.5,38.7],[-8.9,41.8]],
 [[26,40],[29,41],[36,42],[41,41],[48,40],[55,40],[55,27],[50,30],[48,30],[50,26.5],[51.5,24],[55,25],[56.4,26],[59.8,22.5],[55,17],[52,16],[45,12.8],[43.5,12.7],[42.5,16],[39,21.5],[37,25],[35,28],[34.9,29.5],[34.2,31.3],[35.5,34],[36,36.5],[31,36.8],[28,36.7],[26,38.5]]];
const PATH=[[-18,35],[-10,36.2],[-5.5,36],[0,35.6],[5,35.2],[9,34.6],[14,32.9],[20,31],[27,28],[33,25.5],[37,23.5],[40,21.2],[45,16],[50,11.5],[55,8]];
function pathAt(k){const n=PATH.length-1,f=clamp(k)*n,i=Math.min(n-1,Math.floor(f)),a=f-i;return [lerp(MX(PATH[i][0]),MX(PATH[i+1][0]),a),lerp(MY(PATH[i][1]),MY(PATH[i+1][1]),a)]}
function glasses(x,y,s,t){
  g.save();g.translate(x,y);g.scale(s,s);g.rotate(Math.sin(t*2)*.03);g.lineJoin='round';g.fillStyle='#f4f2ff';g.strokeStyle='#14101f';g.lineWidth=12;
  g.beginPath();g.moveTo(-420,-130);g.lineTo(420,-130);g.lineTo(400,110);g.quadraticCurveTo(230,170,80,110);g.quadraticCurveTo(0,10,-80,110);g.quadraticCurveTo(-230,170,-400,110);g.closePath();g.fill();g.stroke();
  g.fillStyle='#ff8a1f';g.fillRect(-404,-112,808,26);
  for(const c of [-215,215]){g.save();rrect(c-145,-62,290,140,46);g.fillStyle='#0b0a14';g.fill();g.stroke();g.clip();g.fillStyle='#ffb12b';g.beginPath();g.arc(c,8,30,0,7);g.fill();g.fillStyle='rgba(255,255,255,.18)';g.beginPath();const o=((t*200)%500)-250;g.moveTo(c+o,-70);g.lineTo(c+o+50,-70);g.lineTo(c+o-20,90);g.lineTo(c+o-70,90);g.fill();g.restore()}
  g.restore();
}
Object.assign(SCENES,{
  eclHook(s,u,t,d){
    const k=clamp(.55+.45*outC(u/(d*.55)));
    g.fillStyle=`rgba(70,150,235,${.85*clamp(1-(k-.55)/.42)})`;g.fillRect(0,0,W,H);
    eclipseDisc(W/2,760,230,k,t);ground(1270);palm(130,1270,1.2);palm(235,1285,.8);palm(960,1275,1.05);
    text('DAY TURNS',W/2,230,130,{scale:outBack((u+.3)/.35),rot:-.02});text('TO NIGHT',W/2,390,180,{color:GOLD,scale:outBack((u+.2)/.35),rot:-.02});
    pill('6 MIN+ OF TOTALITY',W/2,1175,76,'#fff','#141022',outBack((u-d*.5)/.35));
  },
  eclDate(s,u,t,d){
    text('SAVE THE DATE',W/2,300,120,{scale:outBack(u/.3),rot:-.02});
    const k=outBack(u/.4);g.save();g.translate(W/2,820);g.scale(k,k);g.rotate(Math.sin(t*2)*.015);
    g.fillStyle='rgba(0,0,0,.4)';rrect(-372,-342,760,720,56);g.fill();g.fillStyle='#fffaf0';rrect(-380,-360,760,720,56);g.fill();g.fillStyle='#ff5a3d';g.beginPath();g.roundRect(-380,-360,760,190,[56,56,0,0]);g.fill();
    for(const x of [-220,220]){g.fillStyle='#d9d6e8';rrect(x-20,-410,40,110,20);g.fill()}
    g.textAlign='center';g.textBaseline='middle';g.fillStyle='#fff';g.font='120px Anton';g.fillText('MONDAY',0,-258);g.fillStyle='#14101f';g.font='220px Anton';g.fillText('AUG 2',0,0);g.fillStyle='#ff5a3d';g.font='170px Anton';g.fillText('2027',0,225);g.restore();
    for(let p=0;p<2;p++){const f=(u-.05-p*.2)/.45;if(f>0&&f<1){g.save();g.globalAlpha=1-f;g.translate(W/2+f*700,820+f*f*600);g.rotate(f*1.4);g.fillStyle='#fffaf0';rrect(-380,-190,760,550,40);g.fill();g.restore()}}
    burst(W/2,820,u-.55,{n:60,seed:31});
  },
  eclPath(s,u,t,d){
    g.fillStyle='#0d3a66';rrect(-20,400,W+40,900,40);g.fill();
    g.save();rrect(-20,400,W+40,900,40);g.clip();
    g.lineJoin='round';for(const poly of LAND){g.beginPath();poly.forEach(([a,b],i)=>g[i?'lineTo':'moveTo'](MX(a),MY(b)));g.closePath();g.fillStyle='#e8c98a';g.fill();g.lineWidth=5;g.strokeStyle='#8a6a35';g.stroke()}
    const k=clamp((u-.25)/(d*.75));
    const stroke=(w,c)=>{g.lineWidth=w;g.strokeStyle=c;g.lineCap='round';g.beginPath();g.moveTo(...pathAt(0));for(let i=1;i<=60;i++)g.lineTo(...pathAt(k*i/60));g.stroke()};
    stroke(56,'rgba(30,14,60,.6)');stroke(8,'#ff5a3d');
    const [x,y]=pathAt(k);const sh=g.createRadialGradient(x,y,10,x,y,90);sh.addColorStop(0,'rgba(5,3,20,.95)');sh.addColorStop(1,'rgba(5,3,20,0)');g.fillStyle=sh;g.beginPath();g.arc(x,y,90,0,7);g.fill();
    g.strokeStyle=GOLD;g.lineWidth=7;g.beginPath();g.arc(x,y,40+6*Math.sin(t*9),0,7);g.stroke();
    [['SPAIN',-4,40.3,.22],['MOROCCO',-9,30.5,.3],['ALGERIA',3,27.5,.38],['TUNISIA',9.5,38.8,.45],['LIBYA',17,26,.55],['EGYPT',29,22,.7],['SAUDI ARABIA',47,25,.82],['YEMEN',48,17.5,.9]].forEach(([n,a,b,at])=>{
      const kk=(k-at+.08)/.12;text(n,MX(a),MY(b),n.length>8?38:n==='MOROCCO'?40:46,{scale:outBack(kk),maxW:250})});
    g.restore();
    text('THE PATH',W/2,230,130,{color:GOLD,scale:outBack(u/.35),rot:-.02});cap('where the Sun gets fully covered',340,u-.2,44);
    cap('simplified map',1340,u-.2,30,'#b9c4e8');
  },
  eclLuxor(s,u,t,d){
    const k=clamp(.75+.25*outC(u/1.1));eclipseDisc(W/2,620,160,k,t);
    g.fillStyle='rgba(255,150,70,.22)';const hz=g.createLinearGradient(0,900,0,1300);hz.addColorStop(0,'rgba(255,140,60,0)');hz.addColorStop(1,'rgba(255,140,60,.6)');g.fillStyle=hz;g.fillRect(0,900,W,400);
    g.fillStyle='#05040a';for(let i=0;i<6;i++){const x=80+i*112;g.fillRect(x,1060,58,230);g.beginPath();g.moveTo(x-18,1025);g.lineTo(x+76,1025);g.lineTo(x+58,1064);g.lineTo(x,1064);g.fill()}
    g.fillRect(50,995,690,34);g.beginPath();g.moveTo(830,1290);g.lineTo(858,900);g.lineTo(880,862);g.lineTo(902,900);g.lineTo(930,1290);g.fill();ground(1285);palm(1010,1285,1);
    text('NEAR LUXOR, EGYPT',W/2,220,96,{scale:outBack(u/.35)});
    const sec=Math.round(382*outC((u-.2)/(d*.65)));text(Math.floor(sec/60)+':'+String(sec%60).padStart(2,'0'),W/2,930,230,{color:GOLD,scale:outBack((u-.15)/.4)});
    cap('minutes of total darkness',1335,u-d*.55,44);
  },
  eclBars(s,u,t,d){
    text('HOW LONG?',W/2,270,140,{scale:outBack(u/.35),rot:-.02});
    [['2026','Europe & Arctic',138,.1,'#8fd3ff'],['2024','North America',268,d*.3,'#c5a3ff'],['2027','Africa & Middle East',383,d*.62,GOLD]].forEach(([yr,place,sec,at,col],i)=>{
      const k=outC((u-at)/.8),y=520+i*300;if(u<at)return;
      text(yr,200,y,100,{color:col,scale:outBack((u-at)/.3),maxW:260});g.save();g.font='38px "Montserrat ExtraBold"';g.fillStyle='#fff';g.textAlign='left';g.textBaseline='middle';g.fillText(place,350,y-55);g.restore();
      g.fillStyle='rgba(255,255,255,.14)';rrect(350,y-12,640,100,50);g.fill();const w=Math.max(100,640*sec/383*k);g.fillStyle=col;rrect(350,y-12,w,100,50);g.fill();
      const v=Math.round(sec*k);text(Math.floor(v/60)+':'+String(v%60).padStart(2,'0'),350+w-85,y+40,66,{maxW:150});
      moonDisc(120,y+105,34,false);g.strokeStyle=col;g.lineWidth=7;g.beginPath();g.arc(120,y+105,38,0,7);g.stroke()});
    cap('maximum time of totality',1345,u-.3,40,'#b9c4e8');burst(900,1160,u-d*.62-.8,{n:50,seed:33});
  },
  eclRecord(s,u,t,d){
    text('LONGEST ON LAND',W/2,300,120,{scale:outBack(u/.35),rot:-.02});text('UNTIL',W/2,440,100,{scale:outBack((u-.15)/.3)});
    const from=2027,k=outC((u-d*.18)/(d*.55));const yr=Math.round(lerp(from,2114,k));
    text(''+yr,W/2,700,360,{color:GOLD,scale:outBack((u-.2)/.4)*(1+(k>=1?.04*Math.sin(t*9):0))});
    g.lineCap='round';g.strokeStyle='rgba(255,255,255,.3)';g.lineWidth=18;g.beginPath();g.moveTo(120,1060);g.lineTo(960,1060);g.stroke();g.strokeStyle=GOLD;g.beginPath();g.moveTo(120,1060);g.lineTo(lerp(120,960,k),1060);g.stroke();
    eclipseDisc(120,1060,46,1,t);eclipseDisc(960,1060,46,k>=1?1:.2,t);text('2027',130,1180,70,{maxW:220});text('2114',950,1180,70,{maxW:220});
    cap('87 years later',1300,u-d*.75,50);burst(W/2,700,u-d*.73,{n:70,seed:34});
  },
  eclMoon(s,u,t,d){
    text('WHY SO LONG?',W/2,250,120,{scale:outBack(u/.3),rot:-.02});text('#1 BIG MOON',W/2,390,110,{color:GOLD,scale:outBack((u-d*.3)/.35)});
    const ex=430,ey=1070;g.strokeStyle='rgba(255,255,255,.4)';g.setLineDash([16,16]);g.lineDashOffset=-t*40;g.lineWidth=6;g.beginPath();g.ellipse(540,ey,400,200,0,0,7);g.stroke();g.setLineDash([]);
    g.fillStyle='#fff';emoji('🌍',ex,ey,230,0,1,1,false);
    const k=outC(u/(d*.6)),a=lerp(0,Math.PI,k),mx=540+400*Math.cos(a),my=ey+200*Math.sin(a);moonDisc(mx,my,62);
    const r=lerp(95,190,outC((u-d*.25)/(d*.5)));moonDisc(W/2,660,r);g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=6;g.setLineDash([14,14]);g.beginPath();g.arc(W/2,660,150,0,7);g.stroke();g.setLineDash([]);
    pill('CLOSEST POINT = LOOKS BIGGER',W/2,1345,52,'#fff','#141022',outBack((u-d*.55)/.3));
  },
  eclSun(s,u,t,d){
    text('#2 SMALL SUN',W/2,280,130,{color:GOLD,scale:outBack(u/.35),rot:-.02});
    const k=outC(u/(d*.65));sun(W/2,640,lerp(210,135,k),t);
    g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=6;g.setLineDash([14,14]);g.beginPath();g.arc(W/2,640,185,0,7);g.stroke();g.setLineDash([]);
    g.strokeStyle='rgba(255,255,255,.4)';g.lineWidth=6;g.beginPath();g.ellipse(W/2,1110,430,170,0,0,7);g.stroke();sun(W/2-150,1110,55,t);
    const a=lerp(Math.PI*1.15,Math.PI*2,k),ex=W/2+430*Math.cos(a),ey=1110+170*Math.sin(a);g.fillStyle='#fff';emoji('🌍',ex,ey,120,0,1,1,false);
    pill('EARTH FAR AWAY = SUN LOOKS SMALLER',W/2,1345,50,'#fff','#141022',outBack((u-d*.5)/.3));cap('orbit not to scale',900,u-.3,30,'#b9c4e8');
  },
  eclSlow(s,u,t,d){
    text('#3 SLOW SHADOW',W/2,280,120,{color:GOLD,scale:outBack(u/.35),rot:-.02});
    const cx=W/2,cy=800,R=380;const oc=g.createRadialGradient(cx-120,cy-150,40,cx,cy,R);oc.addColorStop(0,'#4db8ff');oc.addColorStop(1,'#0a2a66');g.fillStyle=oc;g.beginPath();g.arc(cx,cy,R,0,7);g.fill();
    g.save();g.beginPath();g.arc(cx,cy,R,0,7);g.clip();
    g.fillStyle='#39a866';for(let i=0;i<9;i++){const x=((rnd(i+3)*1100+t*70)%1100)-550,y=(rnd(i+13)-.5)*620;g.beginPath();g.ellipse(cx+x,cy+y,70+rnd(i)*90,40+rnd(i+1)*60,rnd(i+2),0,7);g.fill()}
    g.strokeStyle='rgba(255,210,63,.9)';g.setLineDash([20,16]);g.lineWidth=7;g.beginPath();g.moveTo(cx-R,cy);g.quadraticCurveTo(cx,cy-70,cx+R,cy);g.stroke();g.setLineDash([]);
    /* slow in the middle of the track */
    const p=clamp(u/d),q=p+.11*Math.sin(2*Math.PI*p),x=cx-R+2*R*q,y=cy-140*q*(1-q);const sh=g.createRadialGradient(x,y,10,x,y,150);sh.addColorStop(0,'rgba(3,2,14,.97)');sh.addColorStop(.45,'rgba(3,2,14,.75)');sh.addColorStop(1,'rgba(3,2,14,0)');g.fillStyle=sh;g.beginPath();g.arc(x,y,150,0,7);g.fill();g.restore();
    text('TROPICS',cx+250,cy-110,56,{scale:outBack((u-.3)/.3),maxW:300});
    pill('SLOWER SHADOW = LONGER DARK',W/2,1290,56,'#fff','#141022',outBack((u-d*.55)/.3));
  },
  eclPeople(s,u,t,d){
    text('≈ '+fmt(89*outC(u/(d*.6)))+' MILLION',W/2,310,170,{color:GOLD,scale:outBack(u/.35)});cap('people live in the path',460,u-.25,54);
    for(let r=0;r<12;r++)for(let c=0;c<15;c++){const x=75+c*66.5,y=590+r*62,dist=Math.abs(y-(700+(x/W)*430)),inP=dist<85,pop=clamp((u-.1-(c+r*.2)/22)/.25);if(pop<=0)continue;
      g.globalAlpha=inP?1:.28;person(x,y,42*outBack(pop),inP?GOLD:'#9fb0d8');g.globalAlpha=1}
    const k=clamp((u-.3)/(d*.7)),x=lerp(-60,W+60,k),y=700+(x/W)*430;const sh=g.createRadialGradient(x,y,10,x,y,170);sh.addColorStop(0,'rgba(3,2,14,.96)');sh.addColorStop(1,'rgba(3,2,14,0)');g.fillStyle=sh;g.beginPath();g.arc(x,y,170,0,7);g.fill();
    g.strokeStyle=GOLD;g.lineWidth=7;g.beginPath();g.arc(x,y,55,0,7);g.stroke();
  },
  eclGlasses(s,u,t,d){
    sun(W/2,470,150*outBack(u/.35),t);
    glasses(W/2,lerp(1400,850,outBack(u/.6)),1,t);
    text('PROTECT YOUR EYES',W/2,200,104,{scale:outBack(u/.35)});
    pill('PROPER ECLIPSE GLASSES',W/2,1170,72,GOLD,'#141022',outBack((u-.5)/.3));cap('regular sunglasses are not enough',1300,u-.8,42);
  },
  eclQ(s,u,t,d){
    eclipseDisc(W/2,560,170,1,t);
    text('WHERE WOULD',W/2,200,120,{scale:outBack(u/.3)});text('YOU WATCH?',W/2,900,170,{color:GOLD,scale:outBack((u-.15)/.35),rot:-.02});
    [['SPAIN',290,1070,'#ff5a3d'],['MOROCCO',790,1070,'#14b86a'],['EGYPT',290,1210,'#3a7bff'],['SAUDI ARABIA',790,1210,'#9b4dff']].forEach(([n,x,y,c],i)=>pill(n,x,y,62,c,'#fff',outBack((u-.3-i*.12)/.3)));
    pill('COMMENT 👇',W/2,1350,54,'#fff','#141022',outBack((u-.85)/.3)*(1+.05*Math.sin(t*10)));
  }
});
WIPES.iris=u=>{if(u>=.3)return;const r=outC(u/.3)*1250;g.save();g.fillStyle='#05030d';g.beginPath();g.rect(0,0,W,H);g.arc(W/2,H*.42,r,0,Math.PI*2,true);g.fill('evenodd');g.strokeStyle=GOLD;g.lineWidth=26*(1-u/.3);g.beginPath();g.arc(W/2,H*.42,r,0,7);g.stroke();g.restore()};
