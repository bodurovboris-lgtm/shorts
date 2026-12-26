// node factory/render.js <dir> stills t1 t2 ...   |   node factory/render.js <dir> scene <i> <out.mp4>
const {chromium}=require('/opt/npm-tools/node_modules/playwright');
const path=require('path');
const fs=require('fs'),{spawn}=require('child_process');
(async()=>{const [dirArg,mode,...a]=process.argv.slice(2),dir=path.resolve(dirArg),tl=JSON.parse(fs.readFileSync(dir+'/timeline.json'));
 const b=await chromium.launch({executablePath:fs.existsSync('/usr/bin/google-chrome')?'/usr/bin/google-chrome':undefined,args:['--allow-file-access-from-files','--disable-background-networking','--disable-component-update','--disable-sync','--no-first-run']});
 const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e.message);process.exit(1)});
 await p.goto('file://'+__dirname+'/page.html');await p.addScriptTag({path:dir+'/scenes.js'});await p.evaluate(t=>init(t),tl);
 const grab=async t=>Buffer.from((await p.evaluate(t=>frame(t),t)).split(',')[1],'base64');
 if(mode==='stills'){let i=0;for(const t of a)fs.writeFileSync(`${dir}/s${String(i++).padStart(2,'0')}.jpg`,await grab(+t))}
 else{const s=tl.scenes[+a[0]],out=a[1],tmp=out.replace('.mp4','.tmp.mp4');
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','22','-maxrate','5M','-bufsize','10M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',tmp],{stdio:['pipe','inherit','inherit']});
  for(let f=Math.round(s.start*30);f<Math.round(s.end*30);f++){if(!ff.stdin.write(await grab(f/30)))await new Promise(r=>ff.stdin.once('drain',r))}
  ff.stdin.end();await new Promise((r,j)=>ff.on('close',c=>c?j(c):r()));fs.renameSync(tmp,out)}
 await b.close()})();
