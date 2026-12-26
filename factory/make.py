#!/usr/bin/env python3
"""python3 factory/make.py <dir> [timing]
<dir> holds storyboard.json, scenes.js and vo/00.wav ... (one per scene). Writes <dir>/video.mp4.
Per scene in storyboard.json: "say", "hold" (seconds of quiet after the line),
"sfx": [["boom",0.3],["ding",0.5],["whoosh",0.2],["rip",0.1],["ticks",0.2,12]]  (position = fraction of scene),
"amb": "waves" | "crickets" | "rain". Top level: "seed", "bpm"."""
import json,sys,os,re,subprocess,wave,numpy as np
from concurrent.futures import ThreadPoolExecutor
here=os.path.dirname(os.path.abspath(__file__));os.chdir(sys.argv[1]);SR=44100
sb=json.load(open('storyboard.json'))
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).copy()
voice=[];lines=[];scenes=[];t=0.0
for i,s in enumerate(sb['scenes']):
    v=load(f'vo/{i:02d}.wav');a=t+(.15 if i==0 else .25);b=a+len(v)/SR
    end=round((b+s.get('hold',.45))*30)/30
    voice.append((a,v));lines.append(dict(start=a,end=b,text=s['say']));scenes.append(dict(start=t,end=end));t=end
DUR=t;json.dump(dict(duration=DUR,lines=lines,scenes=scenes),open('timeline.json','w'));print('duration',round(DUR,2))
if sys.argv[2:]==['timing']:sys.exit()
N=int(DUR*SR);rng=np.random.default_rng(sb.get('seed',4))
music=np.zeros(N+SR*3);sfx=np.zeros(N+SR*3);vo=np.zeros(N+SR*3)
def add(buf,at,x,g=1.0):
    i=max(0,int(at*SR));x=x[:len(buf)-i];buf[i:i+len(x)]+=x*g
def env(n,a=.005,k=6):
    tt=np.arange(n)/SR;return np.minimum(1,tt/a)*np.exp(-tt*k)
def tone(f,dur,k=6,h=(1,.3,.12),a=.005):
    n=int(dur*SR);tt=np.arange(n)/SR;return sum(g*np.sin(2*np.pi*f*(j+1)*tt) for j,g in enumerate(h))*env(n,a,k)
def kick():
    n=int(.35*SR);tt=np.arange(n)/SR;return np.sin(2*np.pi*(44*tt+70/28*(1-np.exp(-tt*28))))*env(n,k=10)
def noise(dur,smooth):
    x=rng.standard_normal(int(dur*SR));return np.convolve(x,np.ones(smooth)/smooth,'same')
def whoosh():
    x=noise(.32,14);return x*np.sin(np.linspace(0,np.pi,len(x)))**2
# adventurous minor-key bed: D minor, plucked arpeggio, soft bass and drum
CH=[[293.66,349.23,440.0],[233.08,293.66,349.23],[174.61,220.0,261.63],[220.0,277.18,329.63]];beat=60/sb.get('bpm',96)
for b in range(int(DUR/beat)+1):
    at=b*beat;ch=CH[(b//4)%4]
    if b%2==0:add(music,at,kick(),.55);add(music,at,tone(ch[0]/4,beat*1.8,k=2.2,a=.02),.4)
    for j,n in enumerate((0,1,2,1)):add(music,at+j*beat/4,tone(ch[n]*2,.3,k=13,h=(1,.25,.1)),.1)
    if b%4==0:
        for f in ch:add(music,at,tone(f,beat*4,k=.5,h=(1,.2),a=.5),.055)
def ding(at,g=.3):
    for j,f in enumerate((1318.5,1975.5)):add(sfx,at+j*.07,tone(f,.6,k=7,h=(1,.2)),g)
def boom(at):add(sfx,at,kick(),1.1);add(sfx,at,noise(.6,6)*env(int(.6*SR),k=7),.25)
S=[(s['start'],s['end']-s['start']) for s in scenes]
def bed(a,d,x,g):
    n=len(x);f=np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/(.4*SR));add(sfx,a,x*f,g)
for i,(s,(a,d)) in enumerate(zip(sb['scenes'],S)):
    if i:add(sfx,a-.15,whoosh(),.9)
    for c in s.get('sfx',[]):
        at=a+c[1]*d
        if c[0]=='boom':boom(at)
        if c[0]=='ding':ding(at,.3)
        if c[0]=='whoosh':add(sfx,at,whoosh(),.8)
        if c[0]=='rip':add(sfx,at,noise(.55,2)*env(int(.55*SR),.02,5),.45)
        if c[0]=='ticks':
            for j in range(c[2]):ding(at+j*.09,.06)
    amb=s.get('amb');n=int(d*SR);tt=np.arange(n)/SR
    if amb=='waves':bed(a,d,noise(d,30)*(.6+.4*np.sin(tt*2*np.pi*.45)),1.0)
    if amb=='crickets':bed(a,d,np.sin(2*np.pi*4200*tt)*(np.sin(2*np.pi*31*tt)>0)*(np.sin(2*np.pi*1.7*tt)>.2),.035)
    if amb=='rain':bed(a,d,noise(d,3),.05)
for a,v in voice:add(vo,a,v/max(1e-6,np.abs(v).max()),.9)
w=int(.15*SR);e=np.convolve(np.abs(vo),np.ones(w)/w,'same');duck=1-.55*np.clip(e*9,0,1)
mix=(vo+music*duck*.4+sfx*.45)[:N];mix/=max(1,np.abs(mix).max()/.95)
mix[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR))
with wave.open('mix.wav','wb') as f:
    f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((mix*32767).astype(np.int16).tobytes())
def scene(i):subprocess.run(['node',f'{here}/render.js','.','scene',str(i),f'part{i:02d}.mp4'],check=True)
with ThreadPoolExecutor(2) as ex:list(ex.map(scene,range(len(scenes))))
open('parts.txt','w').write(''.join(f"file 'part{i:02d}.mp4'\n" for i in range(len(scenes))))
# bring the sound to -14 LUFS
log=subprocess.run(['ffmpeg','-nostats','-i','mix.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True,check=True).stderr
gain=-14-float(re.findall(r'I:\s+(-?[\d.]+) LUFS',log)[-1])+1.5
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','parts.txt','-i','mix.wav','-af',f'volume={gain:.2f}dB,alimiter=limit=0.82:level=false','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','video.mp4'],check=True)
print('OK video.mp4',round(DUR,2),'s',os.path.getsize('video.mp4')//1024,'KB')
