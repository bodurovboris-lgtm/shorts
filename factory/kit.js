/* Shared scene tools: camera layers, keyframes, animated titles, stamps. Loaded before a video's scenes.js. */
const off=document.createElement('canvas');off.width=540;off.height=960;const offg=off.getContext('2d');
const bloom=document.createElement('canvas');bloom.width=270;bloom.height=480;const bg2=bloom.getContext('2d');
/* background on its own camera layer: moves less than the actors (parallax); soft = depth of field */
function stage(name,u,d,t,{soft=0,pan=30,zoom=.035}={}){const k=ease(u/d),main=g;
 if(soft){g=offg;g.save();g.scale(.5,.5);BG[name](t);g.restore();g=main}
 g.save();g.translate(540+pan*(.5-k),960);g.scale(1.03+zoom*k,1.03+zoom*k);g.translate(-540,-960);
 if(soft){g.filter=`blur(${soft}px)`;g.drawImage(off,0,0,W,H);g.filter='none'}else BG[name](t);g.restore();
 bg2.filter='brightness(.75) contrast(1.9) blur(7px)';bg2.drawImage(g.canvas,0,0,270,480);bg2.filter='none';g.save();g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='screen';g.globalAlpha=.2;g.drawImage(bloom,0,0,W,H);g.restore()}
/* keyframes [[time,value],...] with a soft overshoot */
function kf(u,f){if(u<=f[0][0])return f[0][1];for(let i=1;i<f.length;i++)if(u<f[i][0]){const x=(u-f[i-1][0])/(f[i][0]-f[i-1][0]),c=x-1,e=1+c*c*(2.2*c+1.2);return f[i-1][1]+(f[i][1]-f[i-1][1])*e}return f[f.length-1][1]}
function title(s,y,size,fill,k,rot=0){if(k<=0)return;g.save();g.translate(540,y);g.rotate(rot);g.font=size+'px Anton';g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
 const wid=g.measureText(s).width;const fit=Math.min(1,1010/wid);g.scale(fit,fit);let x=-wid/2;const n=s.length;
 const gr=g.createLinearGradient(0,-size/2,0,size/2);gr.addColorStop(0,'#ffffff');gr.addColorStop(.28,fill);gr.addColorStop(1,fill);
 [...s].forEach((ch,i)=>{const w=g.measureText(ch).width,q=cl(k*1.9-i/n*.9);if(q>0){g.save();g.translate(x+w/2,(1-back(q))*-90);g.scale(2-back(q),2-back(q));g.globalAlpha=cl(q*3);
   g.fillStyle=INK;g.fillText(ch,9,15);g.lineWidth=Math.max(14,size*.11);g.strokeStyle=INK;g.strokeText(ch,0,0);g.fillStyle=gr;g.fillText(ch,0,0);g.restore()}x+=w});g.restore()}
const CREAM='#fff0d2',GOLD='#ffc43d',RED='#ff6a4d';
const pop=(u,a,dur=.45)=>cl((u-a)/dur);
function stamp(s,x,y,size,k,rot=-.1,col='#c23b3b'){if(k<=0)return;const q=cl(k*1.5);at(x,y,2.6-1.6*back(q),()=>{g.globalAlpha=cl(q*2);g.font=size+'px Anton';const w=g.measureText(s).width+60;R_(-w/2+8,-size*.86+12,w,size*1.72,'rgba(20,5,25,.45)',0,18);R_(-w/2,-size*.86,w,size*1.72,'#fbeedb',0,18);g.lineWidth=9;g.strokeStyle=col;g.strokeRect(-w/2+13,-size*.86+13,w-26,size*1.72-26);words(s,0,4,size,col);
  for(let i=0;i<40;i++)E(-w/2+(i*97)%w,-size*.8+(i*53)%(size*1.6),3,2,'rgba(251,238,219,.8)')},rot);
 if(q>.6&&q<1)for(let i=0;i<10;i++){const a=i*.628,r=size*2+(q-.6)*500;L(`M${x+Math.cos(a)*r},${y+Math.sin(a)*r*.6} l${Math.cos(a)*40},${Math.sin(a)*24}`,9,'#fbeedb')}}
function flying(t,n,fn){for(let i=0;i<n;i++){const x=(i*263+Math.sin(t*1.5+i)*60)%1200-60,y=((i*331+t*(200+i%4*60))%2200)-140;at(x,y,.55+(i%3)*.18,()=>{g.scale(1,Math.cos(t*5+i)*.5+.55);fn()},Math.sin(t*2+i)*.8)}}
/* things right in front of the camera, only in the bottom corners and along the edges: call after the actors */
function front(name,t){const tuft=(x,y,n,c,h)=>{for(let i=0;i<n;i++){const sw=Math.sin(t*1.8+i)*14;L(`M${x+i*26},${y} q${sw*.4},${-h*.6} ${sw+(i-n/2)*10},${-h-(i%3)*30}`,13,c)}};
 const flower=(x,y,c,ph)=>{const sw=Math.sin(t*1.6+ph)*9;L(`M${x},1960 Q${x-10},${y+90} ${x+sw},${y}`,10,'#2f6a34');for(let i=0;i<5;i++)E(x+sw+Math.cos(i*1.256+ph)*27,y+Math.sin(i*1.256+ph)*27,21,21,c,5);E(x+sw,y,16,16,'#ffd93d',5)};
 if(name=='jungle'){leaf(-90,1900,-.9,1.15,'#0b2a30',t,1);leaf(-70,1960,-.35,1,'#11414a',t,2);leaf(1170,1890,4.0,1.15,'#0b2a30',t,3);leaf(1160,1970,3.45,1,'#11414a',t,4)}
 if(name=='paradise'){tuft(-30,1940,9,'#3f7f35',150);tuft(880,1940,9,'#3f7f35',150);flower(70,1760,'#ff6a4d',0);flower(175,1840,'#fbeedb',2);flower(985,1780,'#c98ad8',4);flower(890,1860,'#ff6a4d',5)}
 if(name=='street'){for(let x=-20;x<=200;x+=55){L(`M${x},1930 V1750`,16,'#130a1c');S(P(`M${x-13},1752 L${x},1712 L${x+13},1752 Z`),'#130a1c',3);L(`M${1080-x},1930 V1750`,16,'#130a1c');S(P(`M${1067-x},1752 L${1080-x},1712 L${1093-x},1752 Z`),'#130a1c',3)}for(const y of[1790,1880]){L(`M-60,${y} H215`,14,'#130a1c');L(`M865,${y} H1140`,14,'#130a1c')}}
 if(name=='bank'){S(P('M-60,1790 L190,1775 L200,1980 L-60,1980 Z'),'#5a2f30');for(let i=0;i<5;i++)E(70,1775-i*15,44,14,'#f2b648',5);S(P('M905,1800 C900,1745 990,1745 985,1800 Z'),'#1d1b3a');R_(880,1795,130,30,'#392d5c',6,8);const sw=Math.sin(t*1.4)*.04;at(945,1760,1,()=>{S(P('M0,0 C-20,-70 30,-190 130,-240 C120,-160 80,-70 12,-8 Z'),'#fbeedb',5);L('M2,-4 Q50,-110 122,-228',4,'#a08a70')},sw);candle(130,1650,t,3)}
 if(name=='sunset'){F('M-60,1980 L-60,1770 C40,1730 130,1790 190,1850 L250,1980 Z','#130a22');F('M1140,1980 L1140,1750 C1030,1730 960,1800 900,1860 L850,1980 Z','#130a22');tuft(-20,1800,5,'#130a22',120);tuft(960,1790,5,'#130a22',120)}}
