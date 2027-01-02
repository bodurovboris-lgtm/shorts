import numpy as np,subprocess,json,glob
SRC=glob.glob('/tmp/claude-tool-results/*/mcp-Speko-blob-1798842569199-93azk7-4c152fa8.wav')[0]
y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',SRC,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy();SR=48000
RAW="""He 0.1 pressed 0.2 the 0.4 button 0.5 to 0.8 shut 0.9 the 1.1 reactor 1.2 down. 1.6-2 Seconds 2.4 later, 2.8-3.1 it 3.2 exploded. 3.3-3.8 Chernobyl. 4.6-5 April 5.7 26th, 5.9 1986. 6.7-7.6 A 8.3 late-night 8.35 safety 8.7 test 9.1 is 9.4 going 9.5 wrong. 9.7-10.1 Anatoly 10.4 Dyatlov, 10.9-11.9 the 12 man 12.1 in 12.3 charge, 12.4 wants 12.8 it 13 finished. 13.1-13.6 Alexander 14.2 Akimov 14.7 runs 15.4 the 15.7 shift. 15.8-16.2 At 16.7 the 16.8 controls: 16.9-17.4 Leonid 17.8 Toptunov. 18.2-19 He 19.5 is 19.6 just 19.7 25. 19.9-20.6 The 21.1 power 21.2 collapses. 21.4-22 They 22.6 drag 22.7 it 22.9 back 23 up, 23.2-23.5 and 23.6 the 23.7 reactor 23.75 turns 24.1 unstable. 24.4-25 At 25.3 1:23, 25.5-26.4 Akimov 26.8 gives 27.7 the 27.9 order. 28-28.3 Toptunov 29 hits 29.7 the 29.9 emergency 30 stop. 30.5-30.9 But 31.5 the 31.6 control 31.7 rods 32.1 have 32.4 graphite 32.5 tips. 33-33.4 For 34 a 34.05 moment, 34.1 they 34.5 don’t 34.6 slow 34.8 the 35 reaction. 35.1-35.7 They 36 feed 36.1 it. 36.4-36.6 The 36.9 lid, 37-37.5 1,000 37.8 tons 38.4 of 38.6 it, 38.7-39 is 39.3 thrown 39.5 into 39.8 the 39.9 air. 40.1-40.3 Firefighters 41 climb 41.6 toward 42 the 42.3 glow, 42.4-42.8 with 42.9 no 43.1 protection 43.3 from 43.8 the 43.9 radiation. 44-44.6 Moscow 45.2 sends 45.6 Boris 46 Shcherbina, 46.4-47.4 and 47.9 the 48 chemist 48.1 Valery 48.5 Legasov. 49-50.1 Helicopters 50.4 drop 51.1 5,000 51.4 tons 52.1 of 52.4 sand, 52.5-53 lead 53.3 and 53.7 boron. 53.8-54.4 36 55.1 hours 55.6 later, 55.8-56.2 Pripyat 56.7 is 57.3 finally 57.5 evacuated. 57.9-58.6 49,000 59.3 people, 60.1-60.5 told 60.8 to 61 pack 61.1 for 61.4 a 61.45 few 61.5 days. 61.7-62.1 They 62.7 never 62.8 came 63 back, 63.1-63.6 and 63.8 the 63.9 city 64 is 64.3 still 64.4 empty. 64.6-65""".split()
W=[]
for a,b in zip(RAW[::2],RAW[1::2]):q=b.split('-');W.append([a,float(q[0]),float(q[1]) if len(q)>1 else None])
# loudness envelope to find true silences
w=int(.01*SR);e=np.sqrt(np.convolve(y*y,np.ones(w)/w,'same'));sil=e<.006;cuts=[];i=0;n=len(y)
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]:j+=1
        d=(j-i)/SR;keep=.16 if d<.3 else .31 if d<.55 else .40
        if d>keep:cuts.append((i+int(keep*.45*SR),j-int(keep*.55*SR)))
        i=j
    else:i+=1
o=[];p=0;mp=[]
for a,b in cuts:
    if b<=a:continue
    s=y[p:a].copy();o.append(s);mp.append((p/SR,a/SR));p=b
o.append(y[p:]);mp.append((p/SR,n/SR));z=np.concatenate(o)
def m(t):
    c=0
    for a,b in mp:
        if t<a:return c
        if t<=b:return c+t-a
        c+=b-a
    return c
T=len(z)/SR;lead=.12;k=T/(59.35-lead);print('speech',T,'tempo',k)
z.astype(np.float32).tofile('v.raw');subprocess.run(f'ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i v.raw -af atempo={k:.5f} -f f32le vo.raw',shell=True,check=True)
out=[(a,round(lead+m(s)/k,3),round(lead+m(q)/k,3) if q else None) for a,s,q in W];json.dump(out,open('words.json','w'));print(' '.join(f'{a}@{s}' for a,s,_ in out))
