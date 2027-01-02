import numpy as np,subprocess,json,glob
SR=48000;LEN=63.0
SRC=glob.glob('/tmp/claude-tool-results/*/mcp-Speko-blob-1798868568749-4aspmr-55568e02.wav')[0]
y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',SRC,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
# (start in the recording, end, start in the film, [words with recording times])
S=[(0,2.25,.25,"This 0 little .2 key .4 may .7 have .8 doomed 1 the 1.3 Titanic. 1.4"),
(2.32,3.6,3.0,"April 2.4 1912. 2.6"),
(3.62,7.02,4.5,"The 3.7 day 3.8 before 3.9 she 4.2 sails, 4.4 officer 4.9 David 5.2 Blair 5.6 is 5.8 taken 5.9 off 6.2 the 6.4 crew. 6.5"),
(7.22,8.30,8.0,"He 7.3 leaves 7.4 in 7.6 a 7.7 hurry. 7.75"),
(8.32,10.95,9.3,"Still 8.4 in 8.6 his 8.7 pocket: 8.8 the 9.4 key 9.45 to 9.6 the 9.7 crow's 9.8 nest 10.1 locker. 10.4"),
(11.02,12.76,12.2,"The 11.1 lookouts 11.2 ask 11.6 for 11.8 binoculars. 11.9"),
(12.77,14.05,14.0,"They 12.8 are 13 told 13.05 there 13.3 are 13.5 none. 13.6"),
(14.22,15.36,15.9,"April 14.3 14th. 14.6"),(15.37,16.08,17.1,"No 15.4 moon. 15.6"),(16.09,16.92,17.95,"No 16.1 wind. 16.3"),
(16.94,19.92,19.0,"The 17 sea 17.1 is 17.4 like 17.5 glass, 17.7 so 18.1 no 18.2 waves 18.4 break 18.7 against 19 the 19.2 ice. 19.4"),
(19.94,22.46,22.1,"And 20 Titanic 20.1 races 20.6 on, 21 at 21.4 22 21.5 knots. 21.9"),
(22.47,23.75,25.3,"11:40 22.5 P.M. 23.2"),(23.82,26.15,26.7,"Frederick 23.9 Fleet 24.2 sees 24.5 something 24.7 blacker 25 than 25.4 the 25.5 night. 25.6"),
(26.22,27.0,29.95,"Three 26.3 bells. 26.4"),(27.03,28.52,31.0,"Iceberg, 27.1 right 27.8 ahead! 28"),
(28.53,29.85,32.8,"The 28.6 ship 28.7 begins 28.9 to 29.2 turn. 29.3"),(29.93,31.12,34.7,"She 30 has 30.1 less 30.3 than 30.5 a 30.55 minute. 30.6"),(31.14,32.25,37.1,"It 31.2 is 31.3 not 31.4 enough. 31.6"),
(32.33,33.92,39.1,"The 32.4 ice 32.5 tears 32.7 along 33 her 33.2 side. 33.3"),(33.93,35.95,42.0,"In 34 under 34.1 three 34.3 hours, 34.6 she 35.1 is 35.3 gone. 35.4"),
(36.12,38.45,45.2,"More 36.2 than 36.3 1,500 36.5 people 37.6 die. 37.9"),(38.53,39.62,48.3,"Fleet 38.6 survives. 38.8"),
(39.63,43.1,49.5,"They 39.7 ask 39.8 him: 40 with 40.4 binoculars, 40.5 how 41.5 much 41.6 sooner 41.8 would 42.1 you 42.3 have 42.4 seen 42.5 it? 42.7"),
(43.12,43.84,53.3,"His 43.2 answer: 43.3"),(43.85,45.05,54.3,"Enough 43.9 to 44.1 get 44.2 out 44.4 of 44.5 the 44.6 way. 44.7"),
(45.12,46.52,56.5,"Historians 45.2 still 45.7 argue. 46"),(46.53,47.72,58.0,"But 46.6 the 46.7 key 46.8 survived. 47"),
(47.73,49.06,59.25,"And 47.8 in 47.9 2007, 48"),(49.07,51.1,60.6,"it 49.1 sold 49.3 for 49.5 90,000 49.7 pounds. 50.3")]
z=np.zeros(int(LEN*SR));W=[]
for a,b,t,ws in S:
    q=y[int(a*SR):int(b*SR)].astype(float);f=int(.02*SR);q[:f]*=np.linspace(0,1,f);q[-f:]*=np.linspace(1,0,f);i=int(t*SR);q=q[:len(z)-i];z[i:i+len(q)]+=q
    w=ws.split(' ');L=[(w[k],float(w[k+1])) for k in range(0,len(w),2)]
    e=np.where(np.abs(q)>.02)[0];end=t+(e[-1]/SR if len(e) else b-a)
    for k,(x,u) in enumerate(L):W.append([x,round(t+u-a,3),round(end,3) if k==len(L)-1 else None])
z=np.r_[z[int(.12*SR):],np.zeros(int(.12*SR))]   # snd.py adds .12 s
z.astype(np.float32).tofile('vo.raw');json.dump(W,open('words.json','w'));print(len(W),W[-3:])
