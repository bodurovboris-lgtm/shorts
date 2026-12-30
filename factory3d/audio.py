"""voice, music bed and effects cued to the picture -> <story>/mix.wav; used by film.py"""
import sys,subprocess,wave,numpy as np
SR=44100;rng=np.random.default_rng(4);S=[];D=[];music=sfx=vo=None
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def add(buf,at,x,g=1.0):
    i=max(0,int(at*SR));x=x[:len(buf)-i];buf[i:i+len(x)]+=x*g
def env(n,a=.005,k=6):
    t=np.arange(n)/SR;return np.minimum(1,t/a)*np.exp(-t*k)
def tone(f,dur,k=6,h=(1,.3,.12),a=.005):
    n=int(dur*SR);t=np.arange(n)/SR;return sum(g*np.sin(2*np.pi*f*(j+1)*t) for j,g in enumerate(h))*env(n,a,k)
def kick():
    n=int(.35*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*(44*t+70/28*(1-np.exp(-t*28))))*env(n,k=10)
def noise(dur,smooth):
    x=rng.standard_normal(int(dur*SR));return np.convolve(x,np.ones(smooth)/smooth,'same')
def swell(x,p=2):return x*np.sin(np.linspace(0,np.pi,len(x)))**p
def whoosh():return swell(noise(.32,14))
def ding(at,g=.3,f0=1318.5):
    for j,f in enumerate((f0,f0*1.498)):add(sfx,at+j*.07,tone(f,.6,k=7,h=(1,.2)),g)
def pop(at,g=.35):
    n=int(.12*SR);t=np.arange(n)/SR;add(sfx,at,np.sin(2*np.pi*(320*t+2600*t*t))*env(n,.004,30),g)
def boom(at,g=1.0):add(sfx,at,kick(),1.1*g);add(sfx,at,noise(.6,6)*env(int(.6*SR),k=7),.25*g)
def stamp(at):add(sfx,at+.06,kick(),.9);add(sfx,at+.06,noise(.09,3)*env(int(.09*SR),.002,40),.5)
def rip(at,g=.3):add(sfx,at,noise(.55,2)*env(int(.55*SR),.02,5),g)
def thunder(at,g=1.0):
    n=int(1.8*SR);x=noise(1.8,120);add(sfx,at,x*env(n,.03,2.2),5.0*g);add(sfx,at,noise(.25,4)*env(int(.25*SR),.002,14),.4*g)
def coins(at,dur,count,g=.05):
    for j in range(count):ding(at+rng.uniform(0,dur),g*rng.uniform(.6,1.2),rng.uniform(1700,2900))
def bed(a,d,x,g):
    n=len(x);f=np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/(.3*SR));add(sfx,a,x*f,g)
def sea(a,d,g=1.0,per=.45):
    t=np.arange(int(d*SR))/SR;bed(a,d,noise(d,30)*(.6+.4*np.sin(t*2*np.pi*per)),g)
def rain(a,d,g=.05):bed(a,d,noise(d,3),g)
def crickets(a,d,g=.035):
    t=np.arange(int(d*SR))/SR;bed(a,d,np.sin(2*np.pi*4200*t)*(np.sin(2*np.pi*31*t)>0)*(np.sin(2*np.pi*1.7*t)>.2),g)
def birds(a,d,count,g=.09):
    for j in range(count):
        at=a+rng.uniform(.1,d-.4);f=rng.uniform(1900,3300)
        for k in range(rng.integers(2,5)):
            n=int(.07*SR);t=np.arange(n)/SR;add(sfx,at+k*.1,np.sin(2*np.pi*(f*t+6000*t*t))*np.sin(np.linspace(0,np.pi,n))**2,g)
def at(i,u):return S[i][0]+u
def mix(story,sb,TL,sound):
    global S,D,music,sfx,vo
    DUR=TL['duration'];N=int(DUR*SR)
    S=[(s['start'],s['end']-s['start']) for s in TL['scenes']];D=[d for a,d in S]
    music=np.zeros(N+SR*3);sfx=np.zeros(N+SR*3);vo=np.zeros(N+SR*3)
    # adventurous minor-key bed (D minor); "quiet" scenes drop the arpeggio, "dark" scenes drop an octave
    CH=[[293.66,349.23,440.0],[233.08,293.66,349.23],[174.61,220.0,261.63],[220.0,277.18,329.63]];beat=60/sb.get('bpm',96)
    mood=sb.get('music',{})
    def inside(key,t):return any(S[i][0]<=t<S[i][0]+S[i][1] for i in mood.get(key,[]))
    for b in (range(0) if sb.get('score')=='custom' else range(int(DUR/beat)+1)):   # 'custom': the story writes its own music in sound()
        t=b*beat;ch=CH[(b//4)%4];sick=inside('dark',t);quiet=inside('quiet',t)
        if b%2==0 and not sick:add(music,t,kick(),.55);add(music,t,tone(ch[0]/4,beat*1.8,k=2.2,a=.02),.4)
        if not(sick or quiet):
            for j,n in enumerate((0,1,2,1)):add(music,t+j*beat/4,tone(ch[n]*2,.3,k=13,h=(1,.25,.1)),.1)
        if b%4==0:
            for f in ch:add(music,t,tone(f/(2 if sick else 1),beat*4,k=.5,h=(1,.2),a=.5),.1 if sick else .055)
    for i,(a,d) in enumerate(S):
        if i and sb.get('score')!='custom':add(sfx,a-.15,whoosh(),.9)
    sound(sys.modules[__name__])
    for i,l in enumerate(TL['lines']):
        v=load(f'{story}/vo/{i:02d}.wav');add(vo,l['start'],v/max(1e-6,np.abs(v).max()),.9)
    w=int(.15*SR);e=np.convolve(np.abs(vo),np.ones(w)/w,'same');duck=1-.55*np.clip(e*9,0,1)
    fxd=1-float(sb.get('duck_sfx',0))*np.clip(e*9,0,1)    # optional: hold the effects back under the voice
    out=(vo+music*duck*.4+sfx*fxd*.42)[:N];out/=max(1,np.abs(out).max()/.95);out[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR))
    with wave.open(f'{story}/mix.wav','wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((out*32767).astype(np.int16).tobytes())
