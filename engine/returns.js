/* "Great Return" scenes: cardboard, conveyor belts, tape wipes. Loaded after engine.js. Set "backdrop":"kraft", "wipe":"tape". */
const KRAFT={kraft:['#c98a4b','#6e3f1c'],navy:['#24407a','#0b1330'],red:['#d8394c','#5a0a1c'],green:['#14875f','#05362a'],plum:['#6b3a8c','#22103a']};
BACKDROPS.kraft=(t,tint)=>{
  const [a,b]=KRAFT[tint]||KRAFT.kraft,gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,a);gr.addColorStop(1,b);g.fillStyle=gr;g.fillRect(0,0,W,H);
  g.save();g.strokeStyle='rgba(255,255,255,.05)';g.lineWidth=60;for(let x=-H;x<W+H;x+=170){const o=(t*40)%170;g.beginPath();g.moveTo(x+o,0);g.lineTo(x+o-H,H);g.stroke()}g.restore();
  for(let i=0;i<60;i++){g.globalAlpha=.07+rnd(i)*.08;g.fillStyle=i%2?'#fff':'#000';g.fillRect((rnd(i+5)*W+t*12*(1+i%3))%W,rnd(i+70)*H,4+rnd(i+2)*14,4)}g.globalAlpha=1;
};
function uturn(x,y,s,col,lw){g.save();g.translate(x,y);g.strokeStyle=col;g.fillStyle=col;g.lineWidth=lw;g.lineCap='round';g.beginPath();g.moveTo(s*.45,s*.4);g.lineTo(s*.05,s*.4);g.moveTo(s*.05,s*.4);g.arc(s*.05,0,s*.4,Math.PI/2,-Math.PI/2,false);g.lineTo(-s*.0,-s*.4);g.stroke();
  g.restore()}
function retArrow(x,y,s,col){ /* U-shaped "send it back" arrow, head pointing left */
  g.save();g.translate(x,y);g.strokeStyle=col;g.fillStyle=col;g.lineWidth=s*.16;g.lineCap='round';g.lineJoin='round';
  g.beginPath();g.moveTo(-s*.2,s*.32);g.lineTo(s*.14,s*.32);g.arc(s*.14,0,s*.32,Math.PI/2,-Math.PI/2,true);g.lineTo(-s*.14,-s*.32);g.stroke();
  g.beginPath();g.moveTo(-s*.5,-s*.32);g.lineTo(-s*.12,-s*.58);g.lineTo(-s*.12,-s*.06);g.closePath();g.fill();g.restore();
}
function carton(x,y,s,rot=0,label=true){ /* cardboard box, s = width, origin = centre */
  if(s<3)return;g.save();g.translate(x,y);g.rotate(rot);const w=s,h=s*.72,d=s*.2;
  g.lineJoin='round';g.lineWidth=Math.max(2,s*.025);g.strokeStyle='#4a2a10';
  g.fillStyle='#e6b47a';g.beginPath();g.moveTo(-w/2,-h/2);g.lineTo(-w/2+d,-h/2-d);g.lineTo(w/2+d,-h/2-d);g.lineTo(w/2,-h/2);g.closePath();g.fill();g.stroke();
  g.fillStyle='#a56c37';g.beginPath();g.moveTo(w/2,-h/2);g.lineTo(w/2+d,-h/2-d);g.lineTo(w/2+d,h/2-d);g.lineTo(w/2,h/2);g.closePath();g.fill();g.stroke();
  g.fillStyle='#cf935a';g.fillRect(-w/2,-h/2,w,h);g.strokeRect(-w/2,-h/2,w,h);
  g.fillStyle='#e8443f';g.fillRect(-w*.09,-h/2,w*.18,h*.22);g.beginPath();g.moveTo(-w*.09,-h/2);g.lineTo(-w*.09+d,-h/2-d);g.lineTo(w*.09+d,-h/2-d);g.lineTo(w*.09,-h/2);g.fill();
  if(label&&s>60){g.fillStyle='#fffaf0';rrect(-w*.28,-h*.17,w*.56,h*.54,s*.04);g.fill();retArrow(0,h*.1,s*.3,'#d8243c')}
  g.restore();
}
function gift(x,y,s,col,rib,rot=0){
  if(s<3)return;g.save();g.translate(x,y);g.rotate(rot);g.lineWidth=s*.035;g.strokeStyle='#180d20';g.lineJoin='round';
  g.fillStyle=col;rrect(-s*.43,-s*.22,s*.86,s*.66,s*.05);g.fill();g.stroke();rrect(-s*.5,-s*.36,s,s*.2,s*.05);g.fill();g.stroke();
  g.fillStyle=rib;g.fillRect(-s*.08,-s*.36,s*.16,s*.8);
  for(const k of [-1,1]){g.beginPath();g.ellipse(k*s*.16,-s*.46,s*.17,s*.09,k*-.5,0,7);g.fill();g.stroke()}
  g.beginPath();g.arc(0,-s*.39,s*.07,0,7);g.fill();g.stroke();g.restore();
}
function belt(y,t,dir=-1){
  g.fillStyle='rgba(0,0,0,.28)';g.fillRect(0,y+96,W,26);g.fillStyle='#2a2b38';g.fillRect(0,y,W,66);g.fillStyle='#4b4d63';
  const o=((t*260*dir)%90+90)%90;for(let x=-90+o;x<W+90;x+=90){g.beginPath();g.moveTo(x,y+8);g.lineTo(x+34,y+8);g.lineTo(x+14,y+58);g.lineTo(x-20,y+58);g.fill()}
  for(let x=60;x<W;x+=190){g.save();g.translate(x,y+82);g.rotate(t*6*dir);g.fillStyle='#c9ccdd';g.beginPath();g.arc(0,0,30,0,7);g.fill();g.strokeStyle='#4b4d63';g.lineWidth=8;g.beginPath();g.moveTo(-24,0);g.lineTo(24,0);g.moveTo(0,-24);g.lineTo(0,24);g.stroke();g.restore()}
}
function person(x,y,s,col){g.fillStyle=col;g.beginPath();g.arc(x,y-s*.3,s*.2,0,7);g.fill();g.beginPath();g.roundRect(x-s*.27,y-s*.06,s*.54,s*.52,[s*.27,s*.27,s*.08,s*.08]);g.fill()}
function sweater(x,y,s,col){
  g.save();g.translate(x,y);g.scale(s/400,s/400);g.lineJoin='round';g.lineWidth=12;g.strokeStyle='#14101f';g.fillStyle=col;
  g.beginPath();g.moveTo(-70,-190);g.lineTo(-130,-165);g.lineTo(-230,60);g.lineTo(-160,95);g.lineTo(-115,0);g.lineTo(-120,190);g.lineTo(120,190);g.lineTo(115,0);g.lineTo(160,95);g.lineTo(230,60);g.lineTo(130,-165);g.lineTo(70,-190);
  g.quadraticCurveTo(0,-120,-70,-190);g.closePath();g.fill();g.stroke();
  g.strokeStyle='#fff';g.lineWidth=14;g.beginPath();for(let i=-5;i<=5;i++){g[i===-5?'moveTo':'lineTo'](i*22,(i%2?-10:30))}g.stroke();
  g.fillStyle='rgba(255,255,255,.9)';g.fillRect(-120,150,240,14);g.restore();
}
function flake(x,y,r){g.save();g.translate(x,y);g.strokeStyle='#fff';g.lineWidth=r*.16;g.lineCap='round';for(let i=0;i<6;i++){g.rotate(Math.PI/3);g.beginPath();g.moveTo(0,0);g.lineTo(0,r);g.moveTo(0,r*.55);g.lineTo(r*.3,r*.8);g.moveTo(0,r*.55);g.lineTo(-r*.3,r*.8);g.stroke()}g.restore()}
const lbl=(v,x,y,size,o={})=>text(v,x,y,size,o);
const sub=(v,y,u,size=56,col='#fff')=>text(v,W/2,y,size,{font:'Montserrat ExtraBold',color:col,scale:outBack(u/.3)});

/* altitude chart used by two scenes. miles shown = m */
function altitude(m,t){
  const sky=g.createLinearGradient(0,0,0,H);sky.addColorStop(0,'#02030b');sky.addColorStop(.42,'#0a1240');sky.addColorStop(.62,'#2556b8');sky.addColorStop(.72,'#8fd0ff');sky.addColorStop(1,'#cdeeff');g.fillStyle=sky;g.fillRect(0,0,W,H);
  for(let i=0;i<130;i++){g.globalAlpha=(.3+.7*Math.abs(Math.sin(t*2+i)))*clamp(1-rnd(i+4)*1.1+.2);g.fillStyle='#fff';g.beginPath();g.arc(rnd(i)*W,rnd(i+4)*850,1+rnd(i+8)*2.6,0,7);g.fill()}g.globalAlpha=1;
  const Y=mi=>1340-mi*6.2,top=Y(m);
  g.fillStyle='#3f9d55';g.beginPath();g.moveTo(0,1360);g.quadraticCurveTo(W*.3,1300,W*.6,1345);g.quadraticCurveTo(W*.85,1375,W,1330);g.lineTo(W,H);g.lineTo(0,H);g.fill();
  for(let i=0;i<7;i++){const x=(rnd(i+31)*W+t*14)%(W+240)-120,y=1262+rnd(i+41)*36;g.fillStyle='rgba(255,255,255,.85)';for(const [dx,r] of [[0,22],[30,30],[64,20]]){g.beginPath();g.arc(x+dx,y,r,0,7);g.fill()}}
  for(let i=0,y=1340;y>top;y-=11,i++){const x=W/2-90+(rnd(i)-.5)*9;g.fillStyle=i%2?'#7fce8a':'#a8e6a1';g.fillRect(x,y-11,180,10);g.fillStyle='#2f7a48';g.fillRect(x+76,y-11,28,10)}
  g.save();g.setLineDash([26,18]);g.lineDashOffset=-t*50;g.strokeStyle='#ff5a78';g.lineWidth=8;g.beginPath();g.moveTo(40,Y(62));g.lineTo(W-40,Y(62));g.stroke();g.restore();
  lbl('EDGE OF SPACE',860,Y(62)-44,50,{color:'#ff8095',maxW:330});lbl('62 mi',860,Y(62)+42,44,{maxW:300});
  const px=((t*120)%1400)-160;g.save();g.translate(px,Y(7)-18);g.fillStyle='#fff';g.strokeStyle='#20305c';g.lineWidth=4;rrect(-55,-11,110,22,11);g.fill();g.stroke();g.beginPath();g.moveTo(-10,-6);g.lineTo(-38,-42);g.lineTo(14,-6);g.moveTo(-10,6);g.lineTo(-38,42);g.lineTo(14,6);g.moveTo(-42,-8);g.lineTo(-56,-32);g.lineTo(-30,-8);g.fill();g.stroke();g.restore();
  lbl('AIRLINERS ~7 mi',190,Y(7)-80,42,{maxW:320});
  return {Y,top};
}
Object.assign(SCENES,{
  retHook(s,u,t,d){
    for(let i=0;i<7;i++){const k=(u*.8+rnd(i))%1;carton(rnd(i+3)*W,lerp(-100,760,k*k),60+rnd(i+9)*40,k*7*(i%2?1:-1),false)}
    belt(970,t);
    for(let i=0;i<5;i++){const x=1250-((u*300+i*290+470)%1450);carton(x,882+Math.abs(Math.sin(t*9+i))*-10,205,Math.sin(t*8+i)*.03)}
    text('THE GREAT',W/2,222,130,{scale:outBack((u+.3)/.35),rot:-.03});text('RETURN',W/2,432,240,{color:'#ffd23f',scale:outBack((u+.2)/.35),rot:-.03});
    const v=188*outC((u+.15)/1.1);text('$'+fmt(v)+' BILLION',W/2,630,170,{scale:outBack((u+.1)/.4)*(1+.03*Math.sin(t*8))});
    pill('ESTIMATE · 2026 HOLIDAYS',W/2,1185,52,'#fff','#141022',outBack((u-.5)/.3));
  },
  retMath(s,u,t,d){
    text('THE MATH',W/2,270,120,{scale:outBack(u/.35),rot:-.02});
    const k=outC((u-.15)/.7),x=90,w=900,y=640;
    text('$1.01 TRILLION',W/2,440,150,{color:'#fff',scale:outBack((u-.1)/.35)});sub('holiday sales forecast (NRF)',540,u-.25,48);
    const cut=d*.46,c=outC((u-cut)/.5),part=w*.186;
    g.fillStyle='rgba(0,0,0,.3)';rrect(x+10,y+16,w*k,190,30);g.fill();
    g.save();g.beginPath();g.rect(0,0,x+w-part,H);g.clip();g.fillStyle='#fffaf0';rrect(x,y,w*k,190,30);g.fill();g.restore();
    g.save();g.translate(-60*c,120*c);g.rotate(-.04*c);g.beginPath();g.rect(x+w-part,y-20,part+80,240);g.clip();g.fillStyle=u>cut-.1?'#ffd23f':'#fffaf0';rrect(x,y,w*k,190,30);g.fill();if(c>.2)retArrow(x+w-part/2,y+95,100,'#d8243c');g.restore();
    if(u>cut)text('18.6% COMES BACK',W/2,1040,104,{color:'#ffd23f',scale:outBack((u-cut)/.35)});
    const k2=u-d*.78;if(k2>0){text('≈ $188 BILLION',W/2,1195,160,{scale:outBack(k2/.35),rot:-.03});pill('OUR ESTIMATE',W/2,1310,46,'#141022','#3df2a0',outBack((k2-.2)/.3))}
  },
  retFive(s,u,t,d){
    text('ALMOST',W/2,278,110,{scale:outBack(u/.3)});text('1 IN 5',W/2,510,270,{color:'#ffd23f',scale:outBack((u-.15)/.4)*(1+.03*Math.sin(t*9))});
    sub('of every holiday dollar',670,u-.35);
    belt(1090,t,u>d*.5?-1:1);
    const cols=['#3a7bff','#14b86a','#9b4dff','#ff9a1f','#ff3d5a'],rib=['#ffd23f','#fff','#ffd23f','#fff','#ffd23f'];
    for(let i=0;i<5;i++){const x=130+i*205,k=spring((u-i*.08)*.7),go=i===4?clamp((u-d*.52)/.7):0;
      if(!go)gift(x,1000-(1-k)*500,175,cols[i],rib[i]);
      else{const e=go*go*(3-2*go);gift(x-e*1250,1000-Math.sin(e*Math.PI)*260,175,cols[i],rib[i],-e*6.283);retArrow(880,865,150*outBack(go/.4),'#fff')}}
  },
  retBars(s,u,t,d){
    text('GOING UP',W/2,270,130,{scale:outBack(u/.35),rot:-.02});
    const col=(x,val,k,lab,hi)=>{const hmax=640,h=hmax*val/18.6*k,base=1270;g.save();g.beginPath();g.rect(x-200,base-h,420,h+4);g.clip();
      for(let i=0;i<9;i++){carton(x-80,base-38-i*82,112,0,false);carton(x+50,base-38-i*82,112,0,false)}g.restore();
      g.fillStyle=hi?'#ffd23f':'#fff';g.fillRect(x-160,base-h-16,320,16);
      text(fmt(val*k,1)+'%',x,base-h-105,130,{color:hi?'#ffd23f':'#fff',scale:outBack(k*2),maxW:420});text(lab,x,1345,80,{maxW:400})};
    col(300,16.8,outC((u-.15)/.8),'2025',false);col(780,18.6,outC((u-d*.35)/.9),'2026',true);
    sub('share of holiday sales returned (expected)',420,u-.3,42);
  },
  retStack(s,u,t,d){
    const full=!!s.full,m=full?127:127*outC(u/(d*.8));const {Y,top}=altitude(m,t);
    if(!full){text('IN $100 BILLS…',W/2,200,104,{scale:outBack(u/.3),rot:-.02});text(fmt(m)+' MILES',W/2,335,150,{color:'#ffd23f',scale:outBack(u/.35)});
      sub('≈ 205 km',450,u-d*.75,50)}
    else{text('2× HIGHER',W/2,230,190,{color:'#ffd23f',scale:outBack(u/.35)*(1+.04*Math.sin(t*9))});text('THAN SPACE STARTS',W/2,370,84,{scale:outBack((u-.2)/.35)});
      [[0,62,'#ff8095'],[62,124,'#ffd23f']].forEach(([a,b,c],i)=>{const k=outC((u-.35-i*.35)/.4);if(k<=0)return;const x=270,y0=Y(a),y1=lerp(y0,Y(b),k);g.strokeStyle=c;g.lineWidth=12;g.beginPath();g.moveTo(x+34,y0-4);g.lineTo(x,y0-4);g.lineTo(x,y1+4);g.lineTo(x+34,y1+4);g.stroke();text('×'+(i+1),x-85,(y0+y1)/2,100,{color:c,scale:outBack(k),maxW:140})});
      burst(W/2-0,Y(127),u-.7,{n:60,spread:520,seed:8})}
    g.save();g.translate(W/2,top-30);g.fillStyle='#ffd23f';sparkle(0,0,46+10*Math.sin(t*10),.95);g.restore();
  },
  retPeople(s,u,t,d){
    text('SPLIT IT UP',W/2,250,110,{scale:outBack(u/.3),rot:-.02});
    const v=550*outC((u-d*.15)/1.2);text('≈ $'+fmt(v),W/2,450,240,{color:'#ffd23f',scale:outBack(u/.4)});sub('for every person in the US',610,u-d*.45,54);
    const cols=['#fffaf0','#8fd3ff','#ffb0c4','#a8e6a1','#ffd98a'];
    for(let r=0;r<4;r++)for(let c=0;c<7;c++){const i=r*7+c,x=105+c*145,y=790+r*170,k=(u-.1-i*.022)/.3;if(k<=0)continue;
      person(x,y+Math.sin(t*5+i)*5,110*spring(k*.6),cols[i%5]);
      const b=(u-d*.3-rnd(i)*d*.3)/.4;if(b>0){const by=lerp(y-260,y+22,outC(b));g.save();g.translate(x,by);g.rotate((1-clamp(b))*3);g.fillStyle='#2fae62';rrect(-38,-22,76,44,7);g.fill();g.strokeStyle='#0d4a27';g.lineWidth=4;g.stroke();g.fillStyle='#fff';g.font='34px Anton';g.textAlign='center';g.textBaseline='middle';g.fillText('$',0,2);g.restore()}}
  },
  retFee(s,u,t,d){
    text('RETURNS AREN’T FREE',W/2,280,100,{scale:outBack(u/.35),rot:-.02});
    const cut=d*.5,c=outC((u-cut)/.55);
    sweater(330,700,480*outBack(u/.45),'#2f7fd1');
    g.save();g.translate(770,690);g.rotate(Math.sin(t*3)*.06);const k=outBack((u-.2)/.35);g.scale(k,k);g.strokeStyle='#fff';g.lineWidth=7;g.beginPath();g.moveTo(-260,-120);g.quadraticCurveTo(-140,-220,0,-150);g.stroke();
    g.fillStyle='#fffaf0';g.beginPath();g.moveTo(0,-190);g.lineTo(170,-100);g.lineTo(170,190);g.lineTo(-170,190);g.lineTo(-170,-100);g.closePath();g.fill();g.fillStyle='#14101f';g.beginPath();g.arc(0,-130,18,0,7);g.fill();
    g.textAlign='center';g.textBaseline='middle';g.font='150px Anton';g.fillText('$100',0,40);g.font='46px "Montserrat ExtraBold"';g.fillText('price tag',0,145);g.restore();
    const x=90,w=900,y=1000,part=w*.15,kk=outC((u-.35)/.5);
    g.save();g.beginPath();g.rect(0,0,x+w-part,H);g.clip();g.fillStyle='#fffaf0';rrect(x,y,w*kk,120,24);g.fill();g.restore();
    g.save();g.translate(26*c,30*c);g.rotate(.05*c);g.beginPath();g.rect(x+w-part,y-20,part+40,180);g.clip();g.fillStyle=u>cut-.1?'#ff3d5a':'#fffaf0';rrect(x,y,w*kk,120,24);g.fill();g.restore();
    if(u>cut){text('−$15 TO PROCESS',W/2,1275,140,{color:'#ffd23f',scale:outBack((u-cut)/.35)});sub('about 15% of the price, on average',1360,u-cut-.3,40)}
  },
  retBill(s,u,t,d){
    text('ON THE WHOLE PILE',W/2,270,100,{scale:outBack(u/.35),rot:-.02});
    belt(1180,t);for(let i=0;i<6;i++){const x=1220-((u*300+i*250)%1400);carton(x,1110,170,0)}
    for(let i=0;i<34;i++){const k=(u*.9+rnd(i))%1,x=120+rnd(i+50)*840,y=lerp(380,1060,k*k);g.save();g.translate(x,y);g.scale(Math.abs(Math.cos(t*7+i))*.8+.2,1);g.fillStyle='#ffc61a';g.beginPath();g.arc(0,0,26,0,7);g.fill();g.strokeStyle='#8a5a00';g.lineWidth=5;g.stroke();g.restore()}
    burst(W/2,660,u-d*.6,{n:60,seed:21});
    const k=outC(u/(d*.6));g.fillStyle='rgba(12,8,24,.88)';rrect(70,520,940,360,44);g.fill();g.strokeStyle='#ffd23f';g.lineWidth=10;g.stroke();
    text('≈ $'+fmt(28*k)+' BILLION',W/2,660,170,{color:'#3df2a0',maxW:860});sub('rough estimate, just to handle returns',800,u-.2,40);
  },
  retStaff(s,u,t,d){
    text('SO THEY’RE HIRING',W/2,260,100,{scale:outBack(u/.35),rot:-.02});
    const k=outC((u-.1)/1.2),cx=W/2,cy=575;g.lineCap='round';g.lineWidth=70;g.strokeStyle='rgba(0,0,0,.3)';g.beginPath();g.arc(cx,cy,230,0,7);g.stroke();
    g.strokeStyle='#ffd23f';g.beginPath();g.arc(cx,cy,230,-Math.PI/2,-Math.PI/2+6.283*.48*k);g.stroke();
    text(fmt(48*k)+'%',cx,cy,170,{scale:outBack(u/.35),maxW:360});sub('of retailers: extra seasonal staff',870,u-.35,48);
    belt(1190,t);
    for(let i=0;i<4;i++){const x=150+i*260,kk=spring((u-.25-i*.14)*.7),bob=Math.abs(Math.sin(t*7+i*1.6))*14;if(u<.25+i*.14)continue;
      person(x,1025-bob,190*kk,['#8fd3ff','#ffb0c4','#a8e6a1','#fffaf0'][i]);g.fillStyle='#d8243c';g.beginPath();g.arc(x,962-bob,40*kk,Math.PI,0);g.fill();g.fillRect(x,955-bob,56*kk,10);carton(x+10,1138-bob,100*kk,Math.sin(t*7+i)*.05)}
  },
  retCal(s,u,t,d){
    text('GOOD NEWS',W/2,260,130,{color:'#ffd23f',scale:outBack(u/.35),rot:-.02});
    const page=(x,y,last,n,rot,a)=>{g.save();g.globalAlpha=a;g.translate(x,y);g.rotate(rot);g.fillStyle='rgba(0,0,0,.3)';rrect(-222,-222,460,480,36);g.fill();g.fillStyle='#fffaf0';rrect(-230,-240,460,480,36);g.fill();g.fillStyle='#d8243c';g.beginPath();g.roundRect(-230,-240,460,120,[36,36,0,0]);g.fill();
      g.textAlign='center';g.textBaseline='middle';g.fillStyle='#fff';g.font='74px Anton';g.fillText('RETURN BY',0,-176);
      if(last){g.fillStyle='#14101f';g.font='150px Anton';g.fillText('MORE',0,-20);g.fillStyle='#14875f';g.fillText('TIME',0,140)}
      else for(let i=0;i<20;i++){g.fillStyle=i===(n*3+4)%20?'#d8243c':'#c9c4d4';rrect(-190+(i%5)*80,-85+Math.floor(i/5)*75,60,55,10);g.fill()}g.restore()};
    const flips=Math.min(7,Math.floor(Math.max(0,u-.4)/.18)),k=outBack(u/.4);
    g.save();g.translate(W/2,650);g.scale(k,k);g.translate(-W/2,-650);page(W/2,650,flips>=7,flips,0,1);
    const f=((u-.4)/.18)%1;if(u>.4&&flips<7)page(W/2+f*620,650+f*f*500,false,flips-1,f*1.2,1-f);g.restore();
    text('46%',W/2,1070,210,{scale:outBack((u-d*.25)/.4)});sub('are extending return windows',1220,u-d*.4,50);pill('UP FROM 37% LAST YEAR',W/2,1330,54,'#fff','#141022',outBack((u-d*.6)/.3),-.02);
  },
  retQ(s,u,t,d){
    text('WHAT’S GOING',W/2,330,140,{scale:outBack(u/.35),rot:-.03});text('BACK?',W/2,525,230,{color:'#ffd23f',scale:outBack((u-.12)/.35),rot:-.03});
    const bob=i=>Math.sin(t*5+i*2)*16;
    sweater(260,790+bob(0),340*outBack((u-.25)/.35),'#14b86a');gift(560,800+bob(1),260*outBack((u-.4)/.35),'#9b4dff','#ffd23f',.06*Math.sin(t*3));carton(830,810+bob(2),230*outBack((u-.55)/.35),-.05);
    belt(980,t);for(let i=0;i<5;i++)carton(1200-((u*320+i*280)%1400),912,150,0);
    pill('COMMENT BELOW 👇',W/2,1230,70,'#fff','#141022',outBack((u-.6)/.3)*(1+.05*Math.sin(t*10)));
  }
});
WIPES.tape=u=>{if(u>=.28)return;const k=u/.28;g.save();g.translate(W/2,H/2);g.rotate(-.42);const x=lerp(-2900,2500,k);
  g.fillStyle='rgba(218,175,110,.97)';g.fillRect(x-700,-1500,1400,3000);g.fillStyle='#d8243c';g.fillRect(x-90,-1500,180,3000);
  g.fillStyle='#fff';for(let y=-1500;y<1500;y+=330){g.save();g.translate(x,y);g.rotate(-Math.PI/2);retArrow(0,0,110,'#fff');g.restore()}g.restore()};
