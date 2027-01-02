import numpy as np,subprocess,json,glob
SR=48000;LEN=62.8
SRC=glob.glob('/tmp/claude-tool-results/*/mcp-Speko-blob-1798886282892-uoyjvu-4c093823.wav')[0]
y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',SRC,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
S=[(0,1.64,.25,"Four 0 minutes .4 ago, .6 they .8 dropped .9 a 1.1 rope. 1.2"),
(1.66,4.15,2.35,"Now, 1.7 the 2.2 biggest 2.3 aircraft 2.6 ever 3 built 3.1 is 3.4 on 3.5 fire. 3.7"),
(4.45,6.45,5.5,"May 4.5 6th, 4.8 1937. 5.3"),
(6.62,10.05,7.7,"The 6.7 Hindenburg 6.8 has 7.3 crossed 7.4 the 7.7 Atlantic, 7.8 with 8.5 97 8.6 people 9.2 on 9.4 board. 9.6"),
(10.12,12.75,11.5,"It 10.2 was 10.3 designed 10.4 for 10.8 helium, 10.9 a 11.5 gas 11.6 that 11.8 cannot 12 burn. 12.3"),
(12.82,14.28,14.3,"But 12.9 America 13 would 13.4 not 13.5 sell 13.7 it. 13.9"),
(14.32,15.98,16.0,"So 14.4 Germany 14.5 filled 14.9 it 15.1 with 15.2 hydrogen. 15.3"),
(16.02,18.53,18.2,"Over 16.1 New 16.4 Jersey, 16.5 storms 16.9 hold 17.3 it 17.5 back 17.6 for 17.8 hours. 18"),
(18.53,20.08,21.1,"The 18.6 air 18.8 is 18.9 full 19.1 of 19.3 electricity. 19.4"),
(20.12,21.48,23.3,"7:21 20.2 P.M. 21"),(21.52,23.18,24.8,"The 21.6 crew 21.7 drops 22 the 22.3 landing 22.4 ropes. 22.7"),
(23.32,24.72,26.8,"They 23.4 fall 23.5 onto 23.8 wet 24 ground. 24.2"),
(24.82,27.5,28.6,"And 24.9 in 25.1 the 25.2 rain, 25.3 a 25.9 wet 26 rope 26.2 can 26.4 act 26.6 like 26.8 a 26.9 wire. 27"),
(27.62,28.72,31.7,"The 27.7 leading 27.8 theory? 28.1"),(28.74,30.38,32.9,"The 28.8 ropes 28.9 ground 29.2 the 29.5 metal 29.6 frame. 29.8"),
(30.42,32.08,34.8,"But 30.5 the 30.6 wet 30.7 skin 30.9 stays 31.2 charged. 31.5"),
(32.12,34.2,36.8,"And 32.2 near 32.3 the 32.5 tail, 32.6 hydrogen 33.1 is 33.5 leaking. 33.7"),
(34.22,35.1,39.8,"One 34.3 spark. 34.5"),
(35.22,39.1,42.2,"Fire 35.3 races 35.6 through 35.9 the 36.1 ship, 36.2 end 36.7 to 36.9 end, 37 in 37.6 about 37.7 34 38 seconds. 38.4"),
(39.12,40.6,46.6,"People 39.2 jump 39.5 from 39.8 the 39.9 windows. 40"),
(40.62,45.1,48.5,"A 40.7 14-year-old 40.8 cabin 41.5 boy 41.8 is 42 soaked 42.2 by 42.5 a 42.6 bursting 42.7 water 43.1 tank, 43.3 and 43.9 runs 44.1 out 44.4 alive. 44.5"),
(45.12,46.46,53.5,"36 45.2 people 45.7 die. 46"),(46.46,48.1,55.1,"62 46.5 on 47 board 47.2 survive. 47.4"),
(48.12,50.16,57.1,"And 48.2 the 48.3 age 48.4 of 48.6 the 48.7 giant 48.8 airships 49.1 is 49.6 over. 49.7"),
(50.17,51.32,59.6,"All 50.2 it 50.4 took 50.5 was 50.7 rain, 50.8"),(51.34,52.35,61.25,"and 51.4 a 51.55 rope. 51.65")]
z=np.zeros(int(LEN*SR));W=[]
for a,b,t,ws in S:
    q=y[int(a*SR):int(b*SR)].astype(float);f=int(.02*SR);q[:f]*=np.linspace(0,1,f);q[-f:]*=np.linspace(1,0,f);i=int(t*SR);q=q[:len(z)-i];z[i:i+len(q)]+=q
    w=ws.split(' ');L=[(w[k],float(w[k+1])) for k in range(0,len(w),2)]
    e=np.where(np.abs(q)>.02)[0];end=t+(e[-1]/SR if len(e) else b-a)
    for k,(x,u) in enumerate(L):W.append([x,round(t+u-a,3),round(end,3) if k==len(L)-1 else None])
z=np.r_[z[int(.12*SR):],np.zeros(int(.12*SR))]
z.astype(np.float32).tofile('vo.raw');json.dump(W,open('words.json','w'));print(len(W),W[-3:])
