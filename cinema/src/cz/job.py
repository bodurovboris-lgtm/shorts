# Renders the whole film in resumable chunks that fit one 10-minute foreground call. Call again until it prints "left 0".
# python3 job.py [seconds, default 585] [only scene numbers...]
import os,sys,time,subprocess
T0=time.time();os.chdir('/home/claude/cz');LIM=float(sys.argv[1]) if len(sys.argv)>1 else 585;CUT=eval(open('shots.py').readline().split('=',1)[1]);n=len(CUT)-1;N=[round(CUT[i+1]*30)-round(CUT[i]*30) for i in range(n)]
ORDER=list(map(int,sys.argv[2:])) or list(range(n))
PPL={1,2,3,4,5,10,11,12,18,19,20}
def parts(m,q=0):
    k=max(1,-(-m//(50 if q in PPL|{6,7,8,0} else 95)));e=[round(m*i/k) for i in range(k+1)];return list(zip(e[:-1],e[1:]))
os.makedirs('chk',exist_ok=True);os.makedirs('seg',exist_ok=True)
todo=[(k,a,b) for k in ORDER if not os.path.exists(f'seg/{k:02d}.mp4') for a,b in parts(N[k],k) if not os.path.exists(f'chk/{k:02d}_{a:03d}.mp4')]
print('left',sum(b-a for _,a,b in todo));sp=7.5
for k,a,b in todo:
    if time.time()-T0+18+(b-a+14)*(8. if k in PPL else 4.3)>LIM:continue
    out=f'chk/{k:02d}_{a:03d}.mp4';t=time.time();r=subprocess.run(['python3','film.py','test',str(k),str(a),str(b),'tmpc.mp4'],capture_output=True,text=True)
    if r.returncode==0 and os.path.exists('tmpc.mp4'):os.rename('tmpc.mp4',out);d=time.time()-t;sp=max(3.,(d-15)/(b-a+14)*1.1);print(out,b-a,round(d),flush=True)
    else:print('FAIL',k,r.stderr[-800:]);break
for k in ORDER:
    f=[f'chk/{k:02d}_{a:03d}.mp4' for a,b in parts(N[k],k)];o=f'seg/{k:02d}.mp4'
    if not os.path.exists(o) and all(map(os.path.exists,f)):
        open('l.txt','w').writelines(f"file '{os.path.abspath(x)}'\n" for x in f);subprocess.run('ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy tmpj.mp4',shell=True,check=True);os.rename('tmpj.mp4',o);print('joined',o)
