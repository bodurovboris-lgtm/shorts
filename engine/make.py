#!/usr/bin/env python3
"""python3 make.py <project_dir>   needs storyboard.json and vo/00.wav, vo/01.wav ... (one per scene, scene["say"])
   python3 make.py <project_dir> timing   only writes timeline.json (for preview stills)"""
import json,sys,os,subprocess,wave,numpy as np
SR=44100
d=sys.argv[1];here=os.path.dirname(os.path.abspath(__file__))
sb=json.load(open(f'{d}/storyboard.json'))
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
        '-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).copy()
voice=[];lines=[];scenes=[];t=0.0
for i,s in enumerate(sb['scenes']):
    v=load(f'{d}/vo/{i:02d}.wav');dur=len(v)/SR
    lead=.08 if i==0 else .14;a=t+lead;b=a+dur
    end=b+s.get('hold',.22);end=max(end,t+s.get('min',1.8))
    voice.append((a,v));lines.append(dict(start=a,end=b,text=s['say']));scenes.append(dict(start=t,end=end));t=end
DUR=round(t*30)/30;scenes[-1]['end']=DUR
json.dump(dict(duration=DUR,lines=lines,scenes=scenes),open(f'{d}/timeline.json','w'))
print('duration',DUR)
if sys.argv[2:]==['timing']:sys.exit()
N=int(DUR*SR);rng=np.random.default_rng(sb.get('seed',1))
music=np.zeros(N+SR*2);sfx=np.zeros(N+SR*2);vo=np.zeros(N+SR*2)
def add(buf,at,x,g=1.0):
    i=max(0,int(at*SR));x=x[:len(buf)-i];buf[i:i+len(x)]+=x*g
def env(n,a=.005,k=6):
    tt=np.arange(n)/SR;return np.minimum(1,tt/a)*np.exp(-tt*k)
def tone(f,dur,k=6,h=(1,.3,.12)):
    n=int(dur*SR);tt=np.arange(n)/SR;return sum(g*np.sin(2*np.pi*f*(j+1)*tt) for j,g in enumerate(h))*env(n,k=k)
def kick():
    n=int(.22*SR);tt=np.arange(n)/SR;return np.sin(2*np.pi*(48*tt+80/30*(1-np.exp(-tt*30))))*env(n,k=14)
def noise(dur,k,hp=True):
    n=int(dur*SR);x=rng.standard_normal(n)
    if hp:x=np.diff(x,prepend=0)
    return x*env(n,k=k)*.4
def whoosh():
    n=int(.3*SR);x=np.convolve(rng.standard_normal(n),np.ones(14)/14,'same');return x*np.sin(np.linspace(0,np.pi,n))**2
BPM=sb.get('bpm',122);beat=60/BPM
CH=[[261.63,329.63,392.0],[220.0,261.63,329.63],[174.61,220.0,261.63],[196.0,246.94,293.66]]
for b in range(int(DUR/beat)+1):
    at=b*beat;ch=CH[(b//4)%4]
    add(music,at,kick(),.75);add(music,at+beat/2,noise(.05,70),.5)
    if b%2:add(music,at,noise(.14,28),.55)
    add(music,at,tone(ch[0]/4,beat*.45,k=7),.34);add(music,at+beat/2,tone(ch[0]/2,beat*.4,k=9),.2)
    for j in range(2):add(music,at+j*beat/2,tone(ch[(b*2+j)%3]*2,.32,k=11,h=(1,.15)),.11)
    if sb.get('bells') and b%2==0:add(music,at,tone(ch[(b//2)%3]*4,.7,k=6,h=(1,0,.4)),.05)
def ding(at,g=.3):
    for j,f in enumerate((1318.5,1975.5)):add(sfx,at+j*.07,tone(f,.6,k=7,h=(1,.2)),g)
for i,(s,sc) in enumerate(zip(sb['scenes'],scenes)):
    a,b=sc['start'],sc['end'];dd=b-a
    if i:add(sfx,a-.14,whoosh(),.5);add(sfx,a,kick(),.8)
    n=s.get('count') or s.get('n') or len(s.get('rows',[]))
    for j in range(min(n or 0,12)):
        add(sfx,a+.1+min(.9,dd*.35)*j/max(1,min(n,12)),tone(520*2**(j/12),.09,k=30),.22)
    if s['type']=='items' and s.get('value') is not None:
        at=a+s.get('priceAt',.42)*dd;ding(at+.05)
        for j in range(10):add(sfx,at+j*.055,tone(1500+j*90,.03,k=80),.1)
    if s['type']=='sky':
        for j in range(int(dd/.16)):add(sfx,a+j*.16,tone(2093 if j%2 else 2637,.14,k=22,h=(1,.4)),.07)
    if s['type']=='receipt':
        step=dd*.55/(len(s['rows'])+1)
        for j in range(len(s['rows'])):ding(a+.3+j*step,.2)
        add(sfx,a+.3+len(s['rows'])*step,kick(),1.0);add(sfx,a+.3+len(s['rows'])*step,noise(.8,5),.35)
    if s['type'] in('number','flood'):
        cf=s.get('countFor',dd*(.6 if s['type']=='number' else .62))
        for j in range(int(cf/.06)):add(sfx,a+j*.06,tone(700+j*18,.03,k=90),.13)
        ding(a+cf,.42);add(sfx,a+cf,kick(),1.0);add(sfx,a+cf,noise(.8,5),.35)
    if s['type']=='launch':
        n_=int(dd*SR);r=np.convolve(rng.standard_normal(n_),np.ones(60)/60,'same');add(sfx,a,r*np.minimum(1,np.arange(n_)/(.3*SR))*np.linspace(1,.2,n_),3.0)
    if s['type']=='unfold':
        for j in range(18):add(sfx,a+dd*.45*j/18+.1,tone(660*2**(j/18),.08,k=35),.2)
        add(sfx,a+dd*.42,whoosh(),.6);ding(a+dd*.42+.55,.35)
    if s['type']=='risk':
        for j in range(int(min(2.2,dd*.5)/.07)):add(sfx,a+j*.07,tone(900+j*14,.03,k=90),.11)
        add(sfx,a+dd*.66,kick(),1.2);add(sfx,a+dd*.66,noise(.5,8),.4)
    if s['type']=='scale':
        for j in range(2):add(sfx,a+.3+j*.25,kick(),.8)
        ding(a+dd*.55,.3)
    if s['type']=='shield':
        add(sfx,a+.55,whoosh(),.8);ding(a+dd*.62,.25)
    if s['type']=='temps':
        for j in range(10):add(sfx,a+j*.11,tone(500+j*80,.05,k=50),.14);add(sfx,a+dd*.47+j*.1,tone(1500-j*100,.05,k=50),.14)
    if s['type']=='trip':
        for j in range(16):add(sfx,a+.15+dd*.6*j/16,tone(440*2**(j/16),.07,k=40),.13)
        ding(a+.15+dd*.6,.35)
    if s['type']=='deep':
        add(sfx,a,whoosh(),.8);add(sfx,a+dd*.2,whoosh(),.6);ding(a+dd*.55,.4);add(sfx,a+dd*.55,kick(),1.0)
    if s['type']=='birthday':
        for j in range(5):ding(a+.3+j*.13,.16)
        add(sfx,a+.6,noise(.6,6),.3);add(sfx,a+.95,noise(.6,6),.3)
    if s['type']=='hero':
        ding(a+.55,.35);add(sfx,a+.55,noise(.6,6),.3)
# per-scene cues: "sfx":[["ding",0.5],["boom",0.6],["whoosh",0.3],["ticks",0.1,12,0.5]]  (position = fraction of scene)
for s,sc in zip(sb['scenes'],scenes):
    a,dd=sc['start'],sc['end']-sc['start']
    for c in s.get('sfx',[]):
        at=a+c[1]*dd
        if c[0]=='ding':ding(at,.36)
        if c[0]=='boom':add(sfx,at,kick(),1.0);add(sfx,at,noise(.7,6),.3)
        if c[0]=='whoosh':add(sfx,at,whoosh(),.7)
        if c[0]=='ticks':
            for j in range(c[2]):add(sfx,at+c[3]*dd*j/c[2],tone(620*2**(j/c[2]),.06,k=45),.16)
for a,v in voice:add(vo,a,v/max(1e-6,np.abs(v).max()),.9)
e=np.abs(vo);w=int(.12*SR);e=np.convolve(e,np.ones(w)/w,'same');duck=1-.55*np.clip(e*9,0,1)
mix=(vo+music*duck*.42+sfx*.5)[:N];mix/=max(1,np.abs(mix).max()/.95)
with wave.open(f'{d}/mix.wav','wb') as f:
    f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((mix*32767).astype(np.int16).tobytes())
subprocess.run(['node',f'{here}/render.js',d],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{d}/silent.mp4','-i',f'{d}/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{d}/video.mp4'],check=True)
print('OK',f'{d}/video.mp4',DUR,'s',os.path.getsize(f'{d}/video.mp4')//1024,'KB')
