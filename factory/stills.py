"""python3 factory/stills.py <dir> [fraction]  -> <dir>/sheet.png, one frame from each scene (needs `make.py <dir> timing` first)."""
import json,subprocess,sys,glob,os
here=os.path.dirname(os.path.abspath(__file__));os.chdir(sys.argv[1]);fr=float(sys.argv[2]) if sys.argv[2:] else .8
tl=json.load(open('timeline.json'));n=len(tl['scenes'])
for f in glob.glob('s??.jpg'):os.remove(f)
subprocess.run(['node',f'{here}/render.js','.','stills',*[str(round(s['start']+(s['end']-s['start'])*fr,2)) for s in tl['scenes']]],check=True)
cols=4;subprocess.run(['ffmpeg','-v','error','-y','-i','s%02d.jpg','-vf',f'scale=360:-1,tile={cols}x{(n+cols-1)//cols}','-frames:v','1','-update','1','sheet.png'],check=True)
