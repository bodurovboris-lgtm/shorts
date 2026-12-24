// node render.js <project_dir> [stills t1 t2 ...]
const {chromium}=require(require.resolve('playwright',{paths:[__dirname,'/opt/npm-tools/node_modules',process.env.NODE_PATH||'.']}));
const fs=require('fs'),path=require('path'),{spawn}=require('child_process');
(async()=>{
  const [dir,mode,...ts]=process.argv.slice(2);
  const sb=JSON.parse(fs.readFileSync(path.join(dir,'storyboard.json'))),tl=JSON.parse(fs.readFileSync(path.join(dir,'timeline.json')));
  const b=await chromium.launch({executablePath:fs.existsSync('/usr/bin/google-chrome')?'/usr/bin/google-chrome':undefined,args:['--allow-file-access-from-files','--disable-background-networking','--disable-component-update','--disable-sync','--no-first-run']});
  const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e.message);process.exit(1)});
  await p.goto('file://'+path.join(__dirname,'page.html'));await p.evaluate(([s,t])=>init(s,t),[sb,tl]);
  const grab=async t=>Buffer.from((await p.evaluate(t=>frame(t),t)).split(',')[1],'base64');
  if(mode==='stills'){for(const t of ts)fs.writeFileSync(path.join(dir,`still_${t}.jpg`),await grab(+t))}
  else{
    const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
      '-c:v','libx264','-preset','medium','-crf','21','-maxrate','8M','-bufsize','16M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',path.join(dir,'silent.mp4')],{stdio:['pipe','inherit','inherit']});
    const n=Math.round(tl.duration*30);
    for(let i=0;i<n;i++){if(!ff.stdin.write(await grab(i/30)))await new Promise(r=>ff.stdin.once('drain',r))}
    ff.stdin.end();await new Promise((r,j)=>ff.on('close',c=>c?j(c):r()));
  }
  await b.close();
})();
