/* Space / telescope scenes. Loaded after engine.js; uses its helpers. */
function cosmos(t,tint='blue'){
  const T={blue:['#1b2b73','#0a0d2b','#03040f'],violet:['#4a1f7a','#170b33','#05030f'],teal:['#0c5466','#08202f','#02060d'],
    ember:['#7a2a14','#2a0d14','#080308'],indigo:['#2a1a66','#0c0a2a','#030310']}[tint]||['#1b2b73','#0a0d2b','#03040f'];
  const gr=g.createRadialGradient(W*.5,H*.4,50,W*.5,H*.45,H*.75);gr.addColorStop(0,T[0]);gr.addColorStop(.55,T[1]);gr.addColorStop(1,T[2]);g.fillStyle=gr;g.fillRect(0,0,W,H);
  for(let i=0;i<5;i++){const x=rnd(i+900)*W+Math.sin(t*.25+i)*80,y=rnd(i+930)*H,r=260+rnd(i+960)*260,n=g.createRadialGradient(x,y,0,x,y,r);
    n.addColorStop(0,['rgba(255,90,200,.13)','rgba(80,190,255,.13)','rgba(255,170,60,.09)'][i%3]);n.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=n;g.fillRect(x-r,y-r,r*2,r*2)}
  for(let i=0;i<190;i++){const d=1+i%3,x=(rnd(i+11)*W+t*d*7)%W,y=rnd(i+311)*H,s=.8+rnd(i+611)*2.6;g.globalAlpha=.3+.7*Math.abs(Math.sin(t*(1+rnd(i))+i));
    g.fillStyle=i%9?'#fff':'#ffe9a8';g.beginPath();g.arc(x,y,s,0,7);g.fill()}g.globalAlpha=1;
}
function hexPath(x,y,r){g.beginPath();for(let i=0;i<6;i++){const a=i*Math.PI/3;g[i?'lineTo':'moveTo'](x+r*Math.cos(a),y+r*Math.sin(a))}g.closePath()}
/* 18 segments, columns of 3,4,4,4,3 */
const CELLS=(()=>{const c=[];for(let q=-2;q<=2;q++)for(let r=-2;r<=2;r++){const d=Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r));if(d>=1&&d<=2)c.push({q,r,d})}return c})();
function goldHex(x,y,r,glint){
  const gr=g.createLinearGradient(x-r,y-r,x+r,y+r);gr.addColorStop(0,'#fff3a6');gr.addColorStop(.35,'#ffca2b');gr.addColorStop(.7,'#c98a06');gr.addColorStop(1,'#ffd95a');
  hexPath(x,y,r*.955);g.fillStyle=gr;g.fill();g.lineWidth=r*.05;g.strokeStyle='#7a5200';g.stroke();
  hexPath(x,y,r*.74);g.lineWidth=r*.035;g.strokeStyle='rgba(255,255,255,.35)';g.stroke();
  if(glint>0){g.save();hexPath(x,y,r*.955);g.clip();g.globalAlpha=glint*.7;g.fillStyle='#fff';g.fillRect(x-r,y-r,r*2,r*2);g.restore()}
}
/* build: 0..1 assembly progress; wings: 0..1 side columns unfolding */
function mirror(cx,cy,R,t,build=1,wings=1){
  const pos=c=>[R*1.5*c.q,R*Math.sqrt(3)*(c.r+c.q/2)];
  const glintX=((t*.75)%2.4-.7)*R*9;
  CELLS.forEach((c,i)=>{let [x,y]=pos(c);const wing=Math.abs(c.q)===2;let k=clamp((build*1.5-i/CELLS.length)/.5);if(k<=0)return;
    const gl=Math.max(0,1-Math.abs(x+y*.4-glintX)/(R*.9));
    g.save();
    if(wing){const hinge=Math.sign(c.q)*R*2.0;g.translate(cx+hinge,cy);const f=outBack(wings);g.scale(Math.max(.04,f),1);g.translate(-hinge,0)}else g.translate(cx,cy);
    const e=outBack(k),a=i*2.4;g.translate(x+Math.cos(a)*(1-e)*500,y+Math.sin(a)*(1-e)*500);g.rotate((1-outC(k))*3);g.globalAlpha*=clamp(k*3);
    goldHex(0,0,R,gl);g.restore()});
  if(build>.9){g.save();g.translate(cx,cy);hexPath(0,0,R*.5);g.fillStyle='#14102a';g.fill();g.restore()}
}
function golfBall(x,y,r){
  const gr=g.createRadialGradient(x-r*.35,y-r*.4,r*.1,x,y,r);gr.addColorStop(0,'#fff');gr.addColorStop(1,'#b9bfd4');g.fillStyle=gr;g.beginPath();g.arc(x,y,r,0,7);g.fill();
  g.save();g.beginPath();g.arc(x,y,r,0,7);g.clip();g.fillStyle='rgba(90,95,130,.22)';
  for(let i=-6;i<=6;i++)for(let j=-6;j<=6;j++){const px=x+i*r*.19+(j%2)*r*.095,py=y+j*r*.17;g.beginPath();g.arc(px,py,r*.055,0,7);g.fill()}g.restore();
}
function rocket(x,y,k,t){
  g.save();g.translate(x,y);g.scale(k,k);
  for(let i=0;i<3;i++){const L=230-i*60+Math.sin(t*40+i)*22,w=62-i*16;g.fillStyle=['#ff5a1f','#ffb01f','#fff2a8'][i];g.beginPath();g.moveTo(-w,230);g.quadraticCurveTo(0,230+L*1.7,w,230);g.fill()}
  for(const s of [-1,1]){g.fillStyle='#d9dcea';rrect(s*92-32,-70,64,300,30);g.fill();g.fillStyle='#e8622c';g.beginPath();g.moveTo(s*92-32,-44);g.lineTo(s*92,-130);g.lineTo(s*92+32,-44);g.fill()}
  g.fillStyle='#f6f7fc';rrect(-66,-200,132,430,26);g.fill();g.beginPath();g.moveTo(-72,-190);g.quadraticCurveTo(-68,-330,0,-390);g.quadraticCurveTo(68,-330,72,-190);g.fill();
  g.fillStyle='#2b2f4d';g.fillRect(-66,-188,132,14);g.fillRect(-66,110,132,14);goldHex(0,-255,40,0);
  g.restore();
}
function sparkle(x,y,s,a){g.save();g.globalAlpha=a;g.fillStyle='#fff';g.translate(x,y);g.beginPath();for(let i=0;i<8;i++){const r=i%2?s*.18:s,an=i*Math.PI/4;g[i?'lineTo':'moveTo'](Math.cos(an)*r,Math.sin(an)*r)}g.fill();g.restore()}
const big=(v,y,u,size=220,color='#ffd23f')=>text(v,W/2,y,size,{color,scale:outBack(u/.4)});
const small=(v,y,u,size=58)=>{if(v)text(v,W/2,y,size,{font:'Montserrat ExtraBold',scale:outBack(u/.3)})};
Object.assign(SCENES,{
  hero(s,u,t,d){
    g.save();g.translate(W/2,800);g.rotate(Math.sin(t*1.3)*.05);const p=1+.03*Math.sin(t*5);g.scale(p,p);mirror(0,0,88,t,.72+u*.5,1);g.restore();
    for(let i=0;i<7;i++){const a=(t*1.1+i*.37)%1;sparkle(150+rnd(i+5)*780,420+rnd(i+25)*780,46*Math.sin(a*Math.PI),.95)}
    text(s.top,W/2,290,190,{color:'#ffd23f',scale:outBack((u+.25)/.35),rot:-.025});
    pill(s.badge,W/2,1290,86,'#fff','#141022',outBack((u-.5)/.35)*(1+.05*Math.sin(t*9)),-.035);
    burst(W/2,800,u-.55,{n:80,spread:820,seed:5});
  },
  launch(s,u,t,d){
    const y=lerp(1180,850,Math.pow(clamp(u/d),2.1)),shake=u<1.2?Math.sin(t*80)*7:0;
    for(let i=0;i<40;i++){const a=(u*.9+rnd(i))%1,x=W/2+(rnd(i+7)-.5)*(120+a*900),py=Math.max(y+260,1330)-a*60+rnd(i+9)*90;g.fillStyle=`rgba(235,238,250,${.55*(1-a)})`;g.beginPath();g.arc(x,py,30+a*130,0,7);g.fill()}
    for(let i=0;i<30;i++){const a=(t*2.4+rnd(i+50))%1;g.strokeStyle=`rgba(255,255,255,${.35*(1-a)})`;g.lineWidth=4;const x=rnd(i+60)*W,yy=a*H;g.beginPath();g.moveTo(x,yy);g.lineTo(x,yy+90);g.stroke()}
    rocket(W/2+shake,y,1,t);
    pill(s.badge,W/2,250,84,'#ff3d5a','#fff',outBack(u/.3),-.03);small(s.sub,360,u-.35,52);
  },
  risk(s,u,t,d){
    const n=s.value,cols=22,c=40,rows=Math.ceil(n/cols),x0=(W-cols*c)/2,y0=640,fill=Math.min(2.2,d*.5);
    const shown=Math.floor(n*clamp(u/fill)),hot=Math.floor(t*14);
    for(let i=0;i<shown;i++){const x=x0+(i%cols)*c,y=y0+Math.floor(i/cols)*c,bad=rnd(i+hot*3)>.965;g.fillStyle=bad?'#ff3d5a':'rgba(255,255,255,.8)';rrect(x+5,y+5,c-10,c-10,6);g.fill()}
    text(fmt(shown),W/2,340,250,{color:'#ff5468',scale:outBack(u/.35)});small(s.sub,520,u-.2,56);
    const k=u-d*.66;if(k>0){g.save();g.translate(W/2,960);g.rotate(-.1);const z=1+1.6*(1-outC(k/.2));g.scale(z,z);g.fillStyle='rgba(12,6,20,.9)';rrect(-440,-110,880,220,34);g.fill();g.strokeStyle='#ff3d5a';g.lineWidth=14;g.stroke();
      text(s.stamp,0,6,130,{color:'#ff5468',stroke:false,shadow:false,maxW:800});g.restore()}
  },
  unfold(s,u,t,d){
    mirror(W/2,820,98,t,clamp(u/(d*.45)),clamp((u-d*.42)/.6));
    text(s.top,W/2,250,130,{scale:outBack(u/.35),rot:-.02});
    const k=u-d*.55;if(k>0)pill(s.badge,W/2,1350,66,'#fff','#141022',outBack(k/.3));burst(W/2,820,u-d*.66,{n:60,spread:780,seed:12});
  },
  scale(s,u,t,d){
    const tilt=.28*Math.exp(-Math.max(0,u-.5)*2.2)*Math.cos(Math.max(0,u-.5)*7),px=W/2,py=760,L=330;
    g.lineCap='round';g.strokeStyle='#e8ebff';g.lineWidth=28;g.beginPath();g.moveTo(px,py);g.lineTo(px,1200);g.moveTo(px-200,1205);g.lineTo(px+200,1205);g.stroke();
    const ends=[-1,1].map(s_=>[px+s_*L*Math.cos(tilt),py+s_*L*Math.sin(tilt)]);
    g.lineWidth=24;g.beginPath();g.moveTo(...ends[0]);g.lineTo(...ends[1]);g.stroke();g.fillStyle='#ffd23f';g.beginPath();g.arc(px,py,34,0,7);g.fill();
    ends.forEach(([x,y],i)=>{g.strokeStyle='rgba(232,235,255,.8)';g.lineWidth=7;g.beginPath();g.moveTo(x-140,y+250);g.lineTo(x,y);g.lineTo(x+140,y+250);g.stroke();
      g.fillStyle='#c9cde6';rrect(x-160,y+244,320,28,14);g.fill();
      const drop=(1-outC((u-i*.25)/.35))*-600;
      if(i===0){for(const [dx,dy] of [[-66,0],[66,0],[0,-66]])goldHex(x+dx,y+185+dy+drop,72,Math.max(0,Math.sin(t*4+dx)-.8)*3)}else golfBall(x,y+140+drop,106)});
    text(s.top,W/2,290,200,{color:'#ffd23f',scale:outBack(u/.35)});small(s.sub,440,u-.2,60);
    const k=u-d*.55;if(k>0){pill(s.badge,W/2,1330,68,'#fff','#141022',outBack(k/.3),-.03)}
  },
  shield(s,u,t,d){
    const cy=860,open=outC((u-.55)/1.0);
    g.save();g.translate(W/2,cy);const ck=outBack(u/.4);g.scale(ck,ck);g.fillStyle='#1f9d66';g.fillRect(-440,-230,880,460);g.strokeStyle='#fff';g.lineWidth=9;
    g.strokeRect(-410,-205,820,410);g.strokeRect(-410,-150,820,300);g.beginPath();for(const x of [-215,215]){g.moveTo(x,-150);g.lineTo(x,150)}g.moveTo(-215,0);g.lineTo(215,0);g.stroke();
    g.lineWidth=14;g.beginPath();g.moveTo(0,-240);g.lineTo(0,240);g.stroke();g.restore();
    if(u>.55)for(let i=4;i>=0;i--){const off=(i-2)*46*open*open,w=470*open,h=250*open,yy=cy+off+(1-open)*0;
      g.beginPath();g.moveTo(W/2-w,yy);g.lineTo(W/2-w*.42,yy-h*.72);g.lineTo(W/2+w*.3,yy-h);g.lineTo(W/2+w,yy);g.lineTo(W/2+w*.42,yy+h*.72);g.lineTo(W/2-w*.3,yy+h);g.closePath();
      const gr=g.createLinearGradient(W/2-w,yy-h,W/2+w,yy+h);gr.addColorStop(0,['#f4e9ff','#e0c8ff','#cdb0f5','#c39ae8','#b98ade'][i]);gr.addColorStop(.5,'#9a86c9');gr.addColorStop(1,'#efe6ff');
      g.fillStyle=gr;g.globalAlpha=.9;g.fill();g.globalAlpha=1;g.lineWidth=6;g.strokeStyle='#4c3b7a';g.stroke()}
    text(s.top,W/2,290,124,{scale:outBack(u/.35),rot:-.02});small(s.sub,440,u-1.3,60);
    const k=u-d*.62;if(k>0)pill(s.badge,W/2,1300,66,'#fff','#141022',outBack(k/.3));
  },
  temps(s,u,t,d){
    const half=(x,c0,c1,k)=>{const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,c0);gr.addColorStop(1,c1);g.fillStyle=gr;g.fillRect(x+(1-outC(k/.35))*(x?600:-600),0,W/2,H)};
    const at=d*.47;half(0,'#ff7a18','#5c0d0d',u);half(W/2,'#1d6fd6','#04103a',u);
    g.fillStyle='#fff';g.fillRect(W/2-6,0,12,H);
    const therm=(x,lvl,col)=>{g.fillStyle='rgba(255,255,255,.9)';rrect(x-52,520,104,620,52);g.fill();g.beginPath();g.arc(x,1150,100,0,7);g.fill();
      g.fillStyle=col;g.beginPath();g.arc(x,1150,72,0,7);g.fill();const h=lerp(30,570,lvl);rrect(x-28,1130-h,56,h+20,28);g.fill();
      g.fillStyle='rgba(20,16,34,.4)';for(let i=0;i<9;i++)g.fillRect(x+18,580+i*56,30,8)};
    const hk=outC(u/1.3),ck=outC((u-at)/1.1);therm(270,.92*hk,'#ff2d2d');therm(810,lerp(.92,.04,ck),'#2b8cff');
    g.fillStyle='#fff';emoji('☀️',270,270,200*outBack(u/.35),t*.5,1,1,false);emoji('❄️',810,270,200*outBack((u-at+.3)/.35),-t*.7,1,1,false);
    text('+'+fmt(s.hot*hk)+'°C',270,450,130,{scale:outBack(u/.35),maxW:500});
    if(u>at-.15)text(fmt(s.cold*ck)+'°C',810,450,130,{scale:outBack((u-at+.15)/.35),maxW:500});
    text('SUN SIDE',270,1330,70,{color:'#ffd23f',scale:outBack(u/.35),maxW:480});text('SHADE SIDE',810,1330,70,{color:'#8fd3ff',scale:outBack((u-at)/.35),maxW:480});
  },
  trip(s,u,t,d){
    const P=k=>{const a=[170,1220],c=[260,520],b=[880,590],m=1-k;return[m*m*a[0]+2*m*k*c[0]+k*k*b[0],m*m*a[1]+2*m*k*c[1]+k*k*b[1]]};
    const k=clamp((u-.15)/(d*.6)),ek=k*k*(3-2*k);
    g.setLineDash([22,22]);g.lineDashOffset=-t*60;g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=8;g.beginPath();g.moveTo(...P(0));for(let i=1;i<=60;i++)g.lineTo(...P(i/60));g.stroke();g.setLineDash([]);
    g.fillStyle='#fff';emoji('🌍',170,1225,250*outBack(u/.35),Math.sin(t)*.1,1,1,false);
    const [mx,my]=P(.256);emoji('🌕',mx,my,110*outBack((u-.2)/.35),0,1,1,false);text('MOON',mx+150,my+10,60,{scale:outBack((u-.35)/.3)});
    const [x,y]=P(ek);for(let i=1;i<14;i++){const [a,b]=P(Math.max(0,ek-i*.014));g.fillStyle=`rgba(255,215,80,${.5*(1-i/14)})`;g.beginPath();g.arc(a,b,20-i,0,7);g.fill()}
    g.save();g.translate(x,y);g.fillStyle='#b9a4ee';g.beginPath();g.moveTo(-120,62);g.lineTo(0,30);g.lineTo(120,62);g.lineTo(0,112);g.fill();mirror(0,-8,21,t,1,1);g.restore();
    text(fmt(Math.round(s.value*ek/1000)*1000)+' km',W/2,280,150,{color:'#ffd23f',scale:outBack(u/.35)});small(s.sub,410,u-.2,56);
    const j=u-.15-d*.6;if(j>0){pill(s.badge,W/2+110,1110,62,'#fff','#141022',outBack(j/.3),-.04);burst(880,590,j,{n:40,spread:380,seed:3})}
  },
  deep(s,u,t,d){
    const cx=W/2,cy=800,warp=1-clamp((u-d*.55)/.5);
    for(let i=0;i<150;i++){const a=rnd(i)*6.283,p=(rnd(i+33)+u*.55*(.4+warp))%1,r=40+p*p*1100,len=8+p*p*240*warp;
      g.strokeStyle=['#fff','#9fd0ff','#ffb27a'][i%3];g.globalAlpha=clamp(p*2);g.lineWidth=2+p*5;g.beginPath();g.moveTo(cx+Math.cos(a)*r,cy+Math.sin(a)*r);g.lineTo(cx+Math.cos(a)*(r+len),cy+Math.sin(a)*(r+len));g.stroke()}g.globalAlpha=1;
    const k=u-d*.4;if(k>0){const R=(90+outC(k/1.4)*190)*(1+.04*Math.sin(t*4)),gr=g.createRadialGradient(cx,cy,0,cx,cy,R);
      gr.addColorStop(0,'#fff0d0');gr.addColorStop(.18,'#ff7a3c');gr.addColorStop(.55,'rgba(220,30,50,.55)');gr.addColorStop(1,'rgba(160,0,40,0)');
      g.save();g.translate(cx,cy);g.rotate(-.5);g.scale(1,.68);g.translate(-cx,-cy);g.fillStyle=gr;g.beginPath();g.arc(cx,cy,R,0,7);g.fill();g.restore();
      g.strokeStyle='#ffd23f';g.lineWidth=9;const b=210+(1-outC(k/.4))*300;for(const [sx,sy] of [[-1,-1],[1,-1],[-1,1],[1,1]]){g.beginPath();g.moveTo(cx+sx*b,cy+sy*(b-80));g.lineTo(cx+sx*b,cy+sy*b);g.lineTo(cx+sx*(b-80),cy+sy*b);g.stroke()}}
    text(s.top,W/2,290,100,{scale:outBack(u/.35),rot:-.02});
    const j=u-d*.55;if(j>0){big(s.value,1150,j,170);small(s.sub,1285,j-.3,56)}
  },
  birthday(s,u,t,d){
    const cy=1000,drop=(1-outBack(u/.45))*-700;g.save();g.translate(0,drop);
    g.fillStyle='#e8ebff';rrect(150,cy+270,780,40,20);g.fill();g.fillStyle='#ff5fa8';rrect(220,cy,640,280,40);g.fill();g.fillStyle='#fff3d8';rrect(220,cy,640,80,40);g.fill();
    for(let i=0;i<9;i++){g.beginPath();g.arc(255+i*71,cy+75,30+8*(i%2),0,Math.PI);g.fill()}
    for(let i=0;i<5;i++){const x=300+i*120;g.fillStyle=i%2?'#4db8ff':'#ffd23f';g.fillRect(x-16,cy-130,32,135);const k=u-.3-i*.13;if(k>0){const f=1+.18*Math.sin(t*22+i*2);
      const gr=g.createRadialGradient(x,cy-165,2,x,cy-165,70);gr.addColorStop(0,'rgba(255,220,120,.9)');gr.addColorStop(1,'rgba(255,160,40,0)');g.fillStyle=gr;g.fillRect(x-70,cy-235,140,140);
      g.fillStyle='#ffb21f';g.beginPath();g.ellipse(x,cy-162,17,34*f,0,0,7);g.fill();g.fillStyle='#fff6c2';g.beginPath();g.ellipse(x,cy-155,8,16*f,0,0,7);g.fill()}}
    for(let i=0;i<4;i++)goldHex(342+i*132,cy+190,52,Math.max(0,Math.sin(t*5+i*1.5)-.7)*2);g.restore();
    text(s.top,W/2,360,120,{scale:outBack(u/.35),rot:-.03});big(s.big,560,u-.2,230);
    burst(250,520,u-.6,{n:55,spread:480,seed:2});burst(830,480,u-.95,{n:55,spread:480,seed:8});
  }
});
/* cut transition: golden honeycomb that shrinks away */
function hexWipe(u){
  if(u>=.34)return;const R=150;for(let c=0;c<=5;c++)for(let r=0;r<=8;r++){const x=c*R*1.5,y=r*R*1.732+(c%2)*R*.866,k=clamp((u-(c+r)*.011)/.18);
    if(k<1)goldHex(x,y,R*1.07*(1-outC(k)),0)}
}
