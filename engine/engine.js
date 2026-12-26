/* 2D motion-graphics engine for 9:16 Shorts. Everything is a pure function of time t. */
const W=1080,H=1920;
const cv=document.getElementById('c'),g=cv.getContext('2d');
let SB,TL; // storyboard, timeline
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const lerp=(a,b,t)=>a+(b-a)*t;
const outC=t=>1-Math.pow(1-clamp(t),3);
const outBack=t=>{t=clamp(t);const c=2.2;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
const spring=t=>t<=0?0:1-Math.exp(-7*t)*Math.cos(13*t);
const rnd=i=>{const x=Math.sin(i*91.7+7.3)*43758.5453;return x-Math.floor(x)};
const fmt=(v,d=0)=>v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const THEMES={red:['#ff3d5a','#7a0626'],green:['#14b86a','#043d2c'],blue:['#3a7bff','#0b1650'],
 purple:['#9b4dff','#240a52'],orange:['#ff9a1f','#7a2300'],teal:['#10c8c8','#063b4a'],night:['#27305f','#070818'],pink:['#ff4fa8','#520a3a'],gold:['#ffbe0b','#6b3d00']};
const EMOJI='"Noto Color Emoji"';
const BACKDROPS={},WIPES={}; // extra scene files register here; pick with storyboard "backdrop" / "wipe"
function emoji(ch,x,y,size,rot=0,sx=1,sy=1,shadow=true){
  if(size<2)return;if(ch==='GOLDRING'){goldRing(x,y,size,rot,sx,sy);return}g.save();g.translate(x,y);
  if(shadow){g.save();g.globalAlpha*=.28;g.fillStyle='#000';g.beginPath();g.ellipse(0,size*.52,size*.42*sx,size*.09,0,0,7);g.fill();g.restore()}
  g.rotate(rot);g.scale(sx,sy);g.font=`128px ${EMOJI}`;g.textAlign='center';g.textBaseline='middle';
  g.scale(size/128,size/128);g.fillText(ch,0,8);g.restore();
}
function goldRing(x,y,size,rot,sx,sy){g.save();g.translate(x,y);g.rotate(rot);g.scale(sx*size/200,sy*size/200);
  const gr=g.createLinearGradient(-80,-80,80,80);gr.addColorStop(0,'#fff6b0');gr.addColorStop(.35,'#ffc61a');gr.addColorStop(.65,'#b97a00');gr.addColorStop(1,'#ffe066');
  g.lineWidth=40;g.strokeStyle='#5a3900';g.beginPath();g.arc(0,0,68,0,7);g.stroke();g.lineWidth=30;g.strokeStyle=gr;g.beginPath();g.arc(0,0,68,0,7);g.stroke();
  g.lineWidth=7;g.strokeStyle='rgba(255,255,255,.85)';g.beginPath();g.arc(0,0,70,3.6,4.5);g.stroke();g.restore()}
function fit(text,font,size,maxW){g.font=`${size}px ${font}`;const w=g.measureText(text).width;return w>maxW?size*maxW/w:size}
function text(s,x,y,size,{color='#fff',font='Anton',stroke=true,scale=1,rot=0,maxW=980,shadow=true,alpha=1}={}){
  if(scale<=0||alpha<=0)return;size=fit(s,font,size,maxW);
  g.save();g.translate(x,y);g.rotate(rot);g.scale(scale,scale);g.globalAlpha*=alpha;g.font=`${size}px ${font}`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
  if(shadow){g.fillStyle='rgba(0,0,0,.35)';g.fillText(s,0,size*.09)}
  if(stroke){g.strokeStyle='#0c0a18';g.lineWidth=size*.16;g.strokeText(s,0,0)}
  g.fillStyle=color;g.fillText(s,0,0);g.restore();
}
function rrect(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function pill(s,x,y,size,bg,fg,scale=1,rot=0){
  if(scale<=0)return;size=fit(s,'Anton',size,860);g.save();g.translate(x,y);g.rotate(rot);g.scale(scale,scale);g.font=`${size}px Anton`;
  const w=g.measureText(s).width+size*1.1,h=size*1.55;g.fillStyle='rgba(0,0,0,.3)';rrect(-w/2,-h/2+12,w,h,h/2);g.fill();
  g.fillStyle=bg;rrect(-w/2,-h/2,w,h,h/2);g.fill();g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';g.fillText(s,0,size*.04);g.restore();
}
function background(theme,t,u){
  const [a,b]=THEMES[theme]||THEMES.night;
  const gr=g.createRadialGradient(W/2,H*.38,60,W/2,H*.45,H*.75);gr.addColorStop(0,a);gr.addColorStop(1,b);g.fillStyle=gr;g.fillRect(0,0,W,H);
  g.save();g.translate(W/2,H*.42);g.rotate(t*.12);g.fillStyle='rgba(255,255,255,.055)';
  for(let i=0;i<14;i++){g.rotate(Math.PI*2/14);g.beginPath();g.moveTo(0,0);g.lineTo(1500,-150);g.lineTo(1500,150);g.fill()}
  g.restore();
  for(let i=0;i<22;i++){const r=20+rnd(i)*90,x=(rnd(i+40)*W+Math.sin(t*.5+i)*60),y=((rnd(i+80)*H-t*(20+rnd(i+9)*60))%(H+200)+H+200)%(H+200)-100;
    g.fillStyle=`rgba(255,255,255,${.035+rnd(i+3)*.05})`;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
}
function snow(t,n=90){g.fillStyle='rgba(255,255,255,.85)';for(let i=0;i<n;i++){const s=2+rnd(i)*7,y=(rnd(i+1)*H+t*(60+s*22))%H,x=rnd(i+2)*W+Math.sin(t*1.3+i)*30;g.globalAlpha=.25+rnd(i+5)*.55;g.beginPath();g.arc(x,y,s,0,7);g.fill()}g.globalAlpha=1}
function burst(x,y,u,{n=60,spread=700,chars=null,seed=1}={}){
  if(u<0||u>1.4)return;const cols=['#ffd23f','#ff3d7f','#3df2a0','#4db8ff','#fff'];
  for(let i=0;i<n;i++){const a=rnd(i+seed)*6.283,v=(.3+rnd(i+seed*3))*spread,k=outC(u/1.1),px=x+Math.cos(a)*v*k,py=y+Math.sin(a)*v*k+520*u*u;
    g.save();g.globalAlpha=clamp(1.6-u*1.4);
    if(chars)emoji(chars[i%chars.length],px,py,60+rnd(i)*50,u*6*(rnd(i+2)-.5),1,1,false);
    else{g.translate(px,py);g.rotate(u*14*(rnd(i+2)-.5));g.fillStyle=cols[i%5];g.fillRect(-10,-18,20,36*Math.abs(Math.cos(u*9+i)))}
    g.restore()}
}
/* grid of n icons inside a box, popping in one after another, bobbing afterwards */
function swarm(ch,n,cx,cy,bw,bh,u,t,{stagger=.6,max=400}={}){
  let cols=Math.ceil(Math.sqrt(n*bw/bh));cols=Math.min(n,Math.max(1,cols));const rows=Math.ceil(n/cols);
  const s=Math.min(bw/cols,bh/rows,max);
  for(let i=0;i<n;i++){const r=Math.floor(i/cols),inRow=r===rows-1?n-r*cols:cols,c=i%cols;
    const x=cx+(c-(inRow-1)/2)*(bw/cols>s*1.35?s*1.22:bw/cols),y=cy+(r-(rows-1)/2)*(bh/rows>s*1.3?s*1.18:bh/rows);
    const k=(u-stagger*i/Math.max(1,n))/.45,sp=spring(k*.55),ch1=Array.isArray(ch)?ch[i%ch.length]:ch;
    if(k<=0)continue;const bob=Math.sin(t*6+i*1.7),sq=1+Math.max(0,.35-k*.5)*.6;
    emoji(ch1,x,y+bob*s*.045-(1-outC(k*1.6))*260,s*.92*sp,bob*.07,sq,2-sq,n<60)}
}
const money=(s,v)=>(s.prefix??'$')+fmt(v/(s.div||1),s.decimals||0)+(s.suffix||'');
/* Christmas night sky with rooftops and a flying sleigh */
function night(t,u,s){
  const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,'#05081f');gr.addColorStop(.55,'#172a6b');gr.addColorStop(1,'#4a2a6e');g.fillStyle=gr;g.fillRect(0,0,W,H);
  for(let i=0;i<110;i++){g.globalAlpha=.35+.65*Math.abs(Math.sin(t*2+i));g.fillStyle='#fff';g.beginPath();g.arc(rnd(i)*W,rnd(i+200)*H*.62,1+rnd(i+400)*3,0,7);g.fill()}g.globalAlpha=1;
  const mg=g.createRadialGradient(830,520,40,830,520,300);mg.addColorStop(0,'rgba(255,240,190,.55)');mg.addColorStop(1,'rgba(255,240,190,0)');g.fillStyle=mg;g.fillRect(500,200,600,640);
  g.fillStyle='#fff3c4';g.beginPath();g.arc(830,520,150,0,7);g.fill();g.fillStyle='rgba(200,180,130,.35)';for(const [x,y,r] of [[790,480,32],[870,560,44],[850,450,18]]){g.beginPath();g.arc(x,y,r,0,7);g.fill()}
  for(let L=0;L<2;L++){const sp=L?190:90,base=L?1640:1500,wd=L?300:220;
    for(let i=-1;i<9;i++){const off=(t*sp)%(wd*8),x=i*wd-off+(off>0?0:0),xx=((x%(wd*8))+wd*8)%(wd*8)-wd,n=Math.floor(((x%(wd*8))+wd*8)/wd)%8,h=140+rnd(n+L*11)*180,top=base-h;
      g.fillStyle=L?'#0a0b22':'#1b1d4a';g.fillRect(xx+14,top,wd-28,H-top);g.fillRect(xx+wd*.68,top-110,46,100);
      g.beginPath();g.moveTo(xx,top+6);g.lineTo(xx+wd/2,top-110);g.lineTo(xx+wd,top+6);g.fill();
      g.strokeStyle='#eef4ff';g.lineWidth=16;g.lineCap='round';g.lineJoin='round';g.beginPath();g.moveTo(xx+6,top);g.lineTo(xx+wd/2,top-108);g.lineTo(xx+wd-6,top);g.stroke();
      g.fillStyle='#ffd36b';for(let k=0;k<2;k++)if(rnd(n*7+k+L)>.25)g.fillRect(xx+wd*(.22+.34*k),top+50,wd*.18,wd*.22)}}
  snow(t,120);
}
function sleigh(x,y,k,t){
  for(let i=0;i<26;i++){const a=(t*2.5+i/26)%1;g.globalAlpha=(1-a)*.9;g.fillStyle=i%2?'#ffe27a':'#fff';g.beginPath();g.arc(x+190*k+a*520*k,y+Math.sin(i*5+t*6)*40*k+a*60,(1-a)*9*k+1,0,7);g.fill()}g.globalAlpha=1;
  g.strokeStyle='#c98b2b';g.lineWidth=6*k;g.beginPath();g.moveTo(x-420*k,y-10);g.lineTo(x+80*k,y+30*k);g.stroke();
  for(let i=0;i<3;i++)emoji('🦌',x+(-400+i*150)*k,y+Math.sin(t*9+i*1.3)*22*k-(2-i)*14*k,150*k,.06*Math.sin(t*9+i),1,1,false);
  emoji('🛷',x+150*k,y+55*k+Math.sin(t*9+4)*10*k,230*k,-.05,1,1,false);emoji('🎅',x+165*k,y-50*k+Math.sin(t*9+4)*10*k,165*k,-.05,1,1,false);
}
const SCENES={
  sky(s,u,t,d){
    const k=s.scale||1,x=lerp(1400,s.stopX??610,outC(u/1.1))-Math.max(0,u-1.1)*14,y=(s.sleighY||760)+Math.sin(t*2.4)*34;
    for(let i=0;i<9;i++){const a=(u*(s.rate||1.3)+i/9)%1;if(u*(s.rate||1.3)>i/9)emoji('🎁',x+160*k-a*130,y+60+a*a*760,70,a*5,1,1,false)}
    sleigh(x,y,k,t);
    text(s.top,W/2,300,110,{scale:outBack((u+.2)/.35),rot:-.02});
    if(s.value!=null)text(money(s,s.value*outC(u/1.2)),W/2,1160,230,{color:'#ffd23f',scale:outBack(u/.45)*(1+.03*Math.sin(t*9))});
    if(s.big)text(s.big,W/2,1160,200,{color:'#ffd23f',scale:outBack((u-.35)/.4)});
    if(s.sub)text(s.sub,W/2,1310,56,{font:'Montserrat ExtraBold',scale:outBack((u-.7)/.3)});
  },
  receipt(s,u,t,d){
    const n=s.rows.length,h=130,full=360+n*h+200,x=110,w=860,y=330,step=d*.55/(n+1),open=clamp(u/(step*n+.3)),ph=lerp(240,full,outC(open));
    g.save();g.translate(W/2,y+ph/2);g.rotate(Math.sin(t*1.6)*.008);g.translate(-W/2,-(y+ph/2));
    g.fillStyle='rgba(0,0,0,.35)';g.fillRect(x+18,y+22,w,ph);g.fillStyle='#fffaf0';g.beginPath();g.moveTo(x,y);g.lineTo(x+w,y);g.lineTo(x+w,y+ph);
    for(let i=20;i>0;i--)g.lineTo(x+w*(i-.5)/20,y+ph+(i%2?26:0)),g.lineTo(x+w*(i-1)/20,y+ph);g.closePath();g.fill();
    g.beginPath();g.rect(x,y,w,ph);g.clip();
    const tx=(s_,xx,yy,sz,al,col='#1a1630',f='Anton')=>{g.font=`${sz}px ${f}`;g.textAlign=al;g.textBaseline='middle';g.fillStyle=col;g.fillText(s_,xx,yy)};
    tx(s.top,W/2,y+110,fit(s.top,'Anton',100,w-80),'center');g.fillStyle='#1a1630';g.fillRect(x+50,y+190,w-100,8);
    s.rows.forEach((r,i)=>{const k=u-.3-i*step;if(k<=0)return;const yy=y+275+i*h,sl=(1-outC(k/.3))*400;tx(r[0],x+60+sl,yy,62,'left');tx(r[1],x+w-60+sl,yy,62,'right','#c4143c')});
    const k=u-.3-n*step;if(k>0){const yy=y+275+n*h;g.fillStyle='#1a1630';g.fillRect(x+50,yy-60,w-100,8);g.save();g.translate(W/2,yy+75);g.scale(1+2*(1-outC(k/.2)),1+2*(1-outC(k/.2)));g.rotate(-.04);
      tx(s.total,0,0,fit(s.total,'Anton',130,w-80),'center','#c4143c');g.restore()}
    g.restore();const k2=u-.3-n*step;if(k2>0)burst(W/2,y+275+n*h+75,k2-.15,{n:70,seed:4});
  },
  hook(s,u,t,d){
    swarm(s.icons,s.n||s.icons.length,W/2,760,900,520,u+.35,t,{stagger:.35,max:300});
    text(s.top,W/2,300,110,{scale:outBack((u+.2)/.35),rot:-.02});
    const v=s.value!=null?(s.prefix||'')+fmt(s.value*outC(u/1.0))+(s.suffix||''):s.big;
    text(v,W/2,1170,250,{color:'#ffd23f',scale:outBack(u/.45)*(1+.03*Math.sin(t*9))});
    burst(W/2,1150,u-1.0);
  },
  items(s,u,t,d){
    if(s.badge)pill(s.badge,W/2,390,68,'#fff','#141022',outBack(u/.3),-.03);
    text(s.title,W/2,510,104,{scale:outBack((u-.08)/.35)});
    swarm(s.icons,s.count,W/2,825,s.count===1?600:920,440,u-.1,t,{stagger:Math.min(.9,d*.35),max:s.count===1?420:340});
    if(s.value!=null){const at=s.priceAt!=null?s.priceAt*d:d*.42,k=u-at;
      if(k>0){const v=s.value*outC(k/.7);text(money(s,v),W/2,1225,200,{color:s.color||'#ffd23f',scale:outBack(k/.35)});
        if(s.note)text(s.note,W/2,1345,56,{font:'Montserrat ExtraBold',scale:outBack((k-.3)/.3)});burst(W/2,1225,k-.65,{n:36,spread:520,seed:s.count+3})}}
  },
  number(s,u,t,d){
    text(s.top,W/2,420,104,{scale:outBack(u/.35)});
    const k=outC(u/(s.countFor||d*.6)),v=(s.prefix??'$')+fmt(lerp(s.from||0,s.value,k),s.decimals||0);
    const done=u-(s.countFor||d*.6),shake=done>0&&done<.3?Math.sin(u*90)*14*(1-done/.3):0;
    text(v,W/2+shake,900,270,{color:'#ffd23f',scale:outBack(u/.4)*(done>0?1+.12*Math.exp(-done*9):1)});
    if(s.sub)text(s.sub,W/2,1140,80,{scale:outBack((done)/.35)});
    if(s.icons){burst(W/2,900,done,{n:30,spread:760,chars:s.icons});burst(W/2,900,done,{n:70,seed:9})}
  },
  flood(s,u,t,d){ /* hundreds of icons raining into a pile with a counter */
    const n=s.n,fill=d*.62,cols=Math.ceil(Math.sqrt(n*.9)),rows=Math.ceil(n/cols),cw=940/cols,ch=760/rows,sz=Math.min(cw,ch)*1.12;
    for(let i=0;i<n;i++){const k=(u-fill*i/n)/.35;if(k<=0)continue;const r=rows-1-Math.floor(i/cols),c=i%cols;
      const x=70+c*cw+cw/2+(rnd(i)-.5)*10,y=560+r*ch+ch/2;emoji(s.icons[i%s.icons.length],x,lerp(-80,y,outC(k))+Math.sin(t*5+i)*3,sz,(rnd(i+1)-.5)*.5*(1),1,1,false)}
    const c=Math.floor(n*clamp(u/fill));text(fmt(c)+' '+s.unit,W/2,340,130,{color:'#fff',scale:outBack(u/.3)});
    if(s.value!=null){const k=u-fill;if(k>0){g.fillStyle=`rgba(8,6,20,${.55*clamp(k*3)})`;g.fillRect(0,720,W,420);
      text('$'+fmt(s.value*outC(k/.7)),W/2,880,230,{color:'#ffd23f',scale:outBack(k/.35)});text(s.sub||'',W/2,1060,70,{scale:outBack((k-.3)/.3)});burst(W/2,880,k-.6)}}
  },
  bars(s,u,t,d){
    text(s.top,W/2,340,100,{scale:outBack(u/.35)});const m=Math.max(...s.rows.map(r=>r.value)),n=s.rows.length,h=Math.min(190,860/n);
    s.rows.forEach((r,i)=>{const k=u-.15-i*(d*.5/n);if(k<=0)return;const y=480+i*h,w=Math.max(20,640*(r.value/m)*outC(k/.6));
      emoji(r.icon,130,y+h*.42,h*.66*spring(k*.6),0,1,1,false);g.fillStyle='rgba(0,0,0,.28)';rrect(230,y+h*.16,660,h*.56,30);g.fill();
      g.fillStyle=i===s.win?'#ffd23f':'#fff';rrect(230,y+h*.16,w,h*.56,30);g.fill();
      g.save();g.textAlign='left';g.textBaseline='middle';g.font=`${h*.3}px "Montserrat ExtraBold"`;g.lineJoin='round';g.lineWidth=h*.08;g.strokeStyle='#0c0a18';
      const lab=r.label+'  '+(s.prefix||'$')+fmt(r.value*outC(k/.6))+(s.suffix||'');g.strokeText(lab,250,y+h*.44);g.fillStyle='#fff';g.fillText(lab,250,y+h*.44);g.restore()});
  },
  question(s,u,t,d){
    text(s.top,W/2,430,120,{scale:outBack(u/.35),rot:-.03});
    text(s.big,W/2,590,150,{color:'#ffd23f',scale:outBack((u-.15)/.35)});
    swarm(s.icons,s.icons.length,W/2,930,900,420,u-.2,t,{stagger:.5,max:230});
    pill(s.cta||'COMMENT BELOW 👇',W/2,1230,70,'#fff','#141022',outBack((u-.6)/.3)*(1+.05*Math.sin(t*10)));
  }
};
function captions(t){
  const L=TL.lines.find(l=>t>=l.start&&t<l.end+.12);if(!L)return;
  const words=L.text.split(' '),chunks=[];let cur=[];
  for(const w of words){cur.push(w);if(cur.length===3||cur.join(' ').length>14||/[.,:?!]$/.test(w)){chunks.push(cur);cur=[]}}
  if(cur.length)chunks.push(cur);
  const len=w=>w.length+2,total=words.reduce((a,w)=>a+len(w),0);let at=L.start;
  for(const c of chunks){const cd=(L.end-L.start)*c.reduce((a,w)=>a+len(w),0)/total;
    if(t<at+cd||c===chunks[chunks.length-1]){
      const k=outBack((t-at)/.14);g.save();g.font='82px "Montserrat ExtraBold"';
      const up=c.map(w=>w.toUpperCase()),sp=g.measureText(' ').width*1.5;let tw=up.reduce((a,w)=>a+g.measureText(w).width,0)+sp*(up.length-1);
      const sc=Math.min(1,900/tw)*(.85+.15*k);g.translate(W/2,1480);g.scale(sc,sc);let x=-tw/2,wt=at;
      g.textAlign='left';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=18;g.strokeStyle='#0c0a18';
      c.forEach((w,i)=>{const wd=cd*len(w)/c.reduce((a,v)=>a+len(v),0),on=t>=wt&&t<wt+wd;wt+=wd;const ww=g.measureText(up[i]).width;
        g.save();g.translate(x+ww/2,on?-8:0);if(on)g.scale(1.07,1.07);g.textAlign='center';g.strokeText(up[i],0,0);g.fillStyle=on?'#ffe53b':'#fff';g.fillText(up[i],0,0);g.restore();x+=ww+sp});
      g.restore();return}
    at+=cd}
}
function drawScene(i,t){
  const s=SB.scenes[i],sc=TL.scenes[i],u=t-sc.start,d=sc.end-sc.start;
  if(s.type==='sky')night(t,u,s);else if(BACKDROPS[SB.backdrop])BACKDROPS[SB.backdrop](t,s.tint,u);else if(SB.cosmos)cosmos(t,s.tint);else{background(s.theme||'night',t,u);if(SB.snow)snow(t)}
  g.save();const z=1+.045*u/d+.09*Math.exp(-u*10);g.translate(W/2,H*.45);g.scale(z,z);g.translate(-W/2,-H*.45);
  SCENES[s.type](s,u,t,d);g.restore();
}
function runningTotal(i,t){
  if(!SB.total)return;let sum=0,last=-9;
  SB.scenes.forEach((s,j)=>{if(s.type!=='items'||s.value==null)return;const sc=TL.scenes[j],at=sc.start+(s.priceAt!=null?s.priceAt:.42)*(sc.end-sc.start),k=t-at;if(k>0){sum+=s.value*outC(k/.6);last=Math.max(last,at)}});
  const first=SB.scenes.findIndex(s=>s.type==='items'),lastI=SB.scenes.map(s=>s.type).lastIndexOf('items');
  if(i<first||i>lastI)return;const pop=1+.14*Math.exp(-Math.max(0,t-last)*8);
  pill(SB.total+'  $'+(SB.totalDiv?fmt(sum/SB.totalDiv,1)+SB.totalSuffix:fmt(sum)),W/2,200,66,'#141022','#3df2a0',pop);
}
function draw(t){
  let i=TL.scenes.findIndex(s=>t<s.end);if(i<0)i=TL.scenes.length-1;
  drawScene(i,t);runningTotal(i,t);
  const u=t-TL.scenes[i].start; /* diagonal wipe on each cut */
  if(i>0&&WIPES[SB.wipe])WIPES[SB.wipe](u);
  else if(i>0&&SB.wipe==='hex')hexWipe(u);
  else if(i>0&&u<.22){const k=outC(u/.22);g.save();g.translate(W/2,H/2);g.rotate(-.35);g.fillStyle='#fff';g.fillRect(-1500,lerp(-500,1700,k),3000,420*(1-k));g.fillStyle='#ffd23f';g.fillRect(-1500,lerp(-900,1400,k),3000,260*(1-k));g.restore()}
  captions(t);
  g.fillStyle='rgba(255,255,255,.9)';g.fillRect(0,0,W*t/TL.duration,10);
  const left=TL.duration-t;if(left<.25){g.save();g.globalAlpha=1-left/.25;const keep=t;drawScene(0,0.001+ (.25-left)*.01);g.restore()}
}
async function init(sb,tl){SB=sb;TL=tl;
  await Promise.all(['100px Anton','100px "Montserrat ExtraBold"','128px "Noto Color Emoji"'].map(f=>document.fonts.load(f,'A🎄')));await document.fonts.ready}
function frame(t){draw(t);return cv.toDataURL('image/jpeg',.93)}
