#!/usr/bin/env python3
"""3D film factory.
  python3 film.py <story> timing            voice files -> timeline.json
  python3 film.py <story> still <i> <u>...  test frames of scene i at u seconds -> <story>/stills/
  python3 film.py <story> thumb             scenes.thumb() -> <story>/thumbnail.jpg (1080x1920)
  python3 film.py <story> video             render, mix sound -> <story>/video.mp4  (about 30 min; run in background)
<story> holds storyboard.json, scenes.py (SCENES, sound(), optional TEXTURES) and vo/00.wav ... (one per scene)."""
import sys,os,json,re,glob,subprocess,time,wave
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__));STORY=os.path.abspath(sys.argv[1]);mode=sys.argv[2]
BUILD=os.environ.get('R3D_BUILD','/home/claude/r3d-build');SR=44100
sys.dont_write_bytecode=True
def build():
    """compile the renderer and mesh the models once; redone when parts.h or r3d.c change"""
    os.makedirs(BUILD+'/mesh',exist_ok=True)
    newest=max(os.path.getmtime(f'{HERE}/{f}') for f in('r3d.c','parts.h','buzludzha.h','chernobyl.h','newyear.h','niagara.h'))
    exe=BUILD+'/r3d'
    if not os.path.exists(exe) or os.path.getmtime(exe)<newest or not os.path.exists(BUILD+'/mesh/all.bin'):
        subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-o',exe,f'{HERE}/r3d.c','-lm'],check=True)
        subprocess.run([exe,'build'],cwd=BUILD,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def timing():
    sb=json.load(open(STORY+'/storyboard.json'));lines=[];scenes=[];t=0.0
    for i,s in enumerate(sb['scenes']):
        raw=subprocess.run(['ffmpeg','-v','error','-i',f'{STORY}/vo/{i:02d}.wav','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
        a=t+(.15 if i==0 else .25);b=a+len(raw)/4/SR;end=round((b+s.get('hold',.45))*30)/30
        lines.append(dict(start=a,end=b,text=s['say']));scenes.append(dict(start=t,end=end));t=end
    json.dump(dict(duration=t,lines=lines,scenes=scenes),open(STORY+'/timeline.json','w'));print('duration',round(t,2))
build()
if mode=='timing':timing();sys.exit()
os.chdir(BUILD);sys.path[:0]=[STORY,HERE]
import numpy as np,cv2
import core,overlay,scenes,audio
for k,v in getattr(scenes,'TEXTURES',{}).items():core.add_texture(k,v)
TL=json.load(open(STORY+'/timeline.json'));DUR=TL['duration'];N=round(DUR*30)
def scene_of(t):
    for i,s in enumerate(TL['scenes']):
        if t<s['end']-1e-6:return i
    return len(TL['scenes'])-1
def make(R,i,u,t):
    s=TL['scenes'][i];d=s['end']-s['start']
    F,ov=scenes.SCENES[i](u,d,t)
    img=R.render(F).copy()
    return img,ov,d
def finish(img,ov,t,i,u,d):
    """camera-flavoured transitions, then the graphics on top"""
    if i>0 and u<.2:
        k=1-u/.2;n=int(150*k*k)|1
        M=np.float32([[1,0,160*k*k],[0,1,0]]);img=cv2.warpAffine(img,M,(1080,1920),borderMode=cv2.BORDER_REFLECT)
        if n>2:img=cv2.blur(img,(n,1))
    if i<len(TL['scenes'])-1 and d-u<.1:
        k=1-max(0,d-u)/.1;n=int(100*k*k)|1
        M=np.float32([[1,0,-110*k*k],[0,1,0]]);img=cv2.warpAffine(img,M,(1080,1920),borderMode=cv2.BORDER_REFLECT)
        if n>2:img=cv2.blur(img,(n,1))
    overlay.apply(img,ov,t)
    overlay.caption(img,TL,t)
    cv2.rectangle(img,(0,0),(int(1080*t/DUR),9),(255,255,255),-1)
    return img
def frame(R,n):
    t=n/30;i=scene_of(t);u=t-TL['scenes'][i]['start']
    img,ov,d=make(R,i,u,t)
    return finish(img,ov,t,i,u,d)
if mode=='thumb':      # scenes.thumb() -> (Frame, overlays)
    R=core.Renderer();F,ov=scenes.thumb();img=R.render(F).copy();R.close();overlay.apply(img,ov,0)
    cv2.imwrite(STORY+'/thumbnail.jpg',cv2.cvtColor(img,cv2.COLOR_RGB2BGR),[1,95]);print(STORY+'/thumbnail.jpg')
elif mode=='still':
    i=int(sys.argv[3]);R=core.Renderer();os.makedirs(STORY+'/stills',exist_ok=True)
    for u in map(float,sys.argv[4:]):
        t=TL['scenes'][i]['start']+u;t0=time.time()
        img,ov,d=make(R,i,u,t);img=finish(img,ov,t,i,u,d)
        name=f'{STORY}/stills/s{i:02d}_{int(u*100):04d}.jpg';cv2.imwrite(name,cv2.cvtColor(img,cv2.COLOR_RGB2BGR),[1,93]);print(name,round(time.time()-t0,2),'s')
    R.close()
elif mode=='render':      # one block of frames (used by "video")
    a,b=int(sys.argv[3]),min(N,int(sys.argv[4]));R=core.Renderer(int(os.environ.get('R3D_THREADS',1)));name=f'{STORY}/seg/{a:05d}.mp4';tmp=name+'.part.mp4'
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
    for n in range(a,b):ff.stdin.write(frame(R,n).tobytes())
    ff.stdin.close();assert ff.wait()==0;R.close();os.rename(tmp,name);print('done',a,b,flush=True)
elif mode=='video':
    os.makedirs(STORY+'/seg',exist_ok=True)
    # finished blocks are kept, so a stopped run can be continued; delete <story>/seg after changing anything
    todo=[a for a in range(0,N,90) if not os.path.exists(f'{STORY}/seg/{a:05d}.mp4')]
    # one renderer holds about 2.7 GB, so run one per 6 GB of memory and let them share the cores
    cpus=os.cpu_count() or 2;gb=os.sysconf('SC_PHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')/2**30
    workers=int(os.environ.get('R3D_WORKERS',0)) or max(1,min(cpus,int(gb//6)));env=dict(os.environ,R3D_THREADS=str(max(1,cpus//workers)))
    def block(a):subprocess.run([sys.executable,f'{HERE}/film.py',STORY,'render',str(a),str(a+90)],check=True,env=env)
    with ThreadPoolExecutor(workers) as ex:list(ex.map(block,todo))
    audio.mix(STORY,json.load(open(STORY+'/storyboard.json')),TL,scenes.sound)
    open(STORY+'/seg/parts.txt','w').write(''.join(f"file '{STORY}/seg/{a:05d}.mp4'\n" for a in range(0,N,90)))
    log=subprocess.run(['ffmpeg','-nostats','-i',STORY+'/mix.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True,check=True).stderr
    gain=-14-float(re.findall(r'I:\s+(-?[\d.]+) LUFS',log)[-1])+1.5
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',STORY+'/seg/parts.txt','-i',STORY+'/mix.wav','-map','0:v','-map','1:a',
        '-c:v','libx264','-preset','medium','-crf','17','-maxrate','16M','-bufsize','32M','-pix_fmt','yuv420p',
        '-af',f'volume={gain:.2f}dB,alimiter=limit=0.82:level=false','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',STORY+'/video.mp4'],check=True)
    print('OK',STORY+'/video.mp4',round(DUR,2),'s',os.path.getsize(STORY+'/video.mp4')//1024,'KB')
