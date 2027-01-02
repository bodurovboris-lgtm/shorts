# Music for "Hindenburg": D minor. Motif = a slow falling line A-G-F-E over a clockwork pulse; low organ for the ship; 3 bars of silence logic around the spark.
from orch import *
GLOCK,ORGAN,CLAR,HARP,CELESTA=9,19,71,46,8
def score(sec=64.):
    o=Orch(sec,11)
    def ost(t0,t1,b,notes,v0,v1,p=STR,pan=-.4,ln=.6,acc=4):
        t=t0;k=0
        while t<t1-.02:
            x=(t-t0)/(t1-t0);o.n(t,b*ln,notes[k%len(notes)],v0+(v1-v0)*x+(14 if k%acc==0 else 0),p,pan,.005);t+=b;k+=1
    def tk(ts,v=105,m=38):
        for t in ts:o.n(t,.5,m,v,TAIKO,0,.004);o.n(t,.5,m-5,v-10,TAIKO,.3,.004)
    def hit(t,ms,v=120,d=1.2):
        o.ch_(t,d,ms,v,BRASS,.5);o.ch_(t,d,[m+12 for m in ms],v,STR,.7);o.n(t,1.8,ms[0]-12,v,TIMP);o.n(t,d,ms[0]-12,v,TBN);tk([t],124)
    def line(t,ms,ds,p=HORN,v=92,pan=0,low=None):
        for m,d in zip(ms,ds):
            o.n(t,d*1.05,m,v,p,pan)
            if low:o.n(t,d*1.05,m-12,v-8,low,-pan)
            t+=d
    def roll(t0,t1,m=38,v0=40,v1=120):
        n=int((t1-t0)/.045)
        for i in range(n):o.n(t0+i*.045,.07,m,v0+(v1-v0)*i/n,TIMP,0,.002)
    # 0 the rope falls 0-2.1
    o.n(0,2.1,26,96,BASS);o.ch_(0,1.6,[62,63,68],78,TREM,.8);o.n(.02,1.4,38,112,TIMP)
    for i in range(18):o.n(.25+i*.075,.12,86-i*2,62+i*3,STR,.4-i*.04,.003)
    hit(1.62,[38,45,50],112,.45)
    # 1 on fire 2.1-5.2
    hit(2.10,[38,44,50,53],124,1.5);o.ch_(2.1,3.05,[62,65,69,74],116,AHH,.8);o.ch_(2.1,3.05,[26,33],112,CELLO,.2);ost(2.1,5.2,.1667,[38,38,41,38,44,38,41,37],104,116,CELLO,-.3,.55,4);tk([2.1,2.6,3.1,3.35,3.6,4.1,4.6,4.85],112);line(2.2,(69,68,65,62),(.7,.7,.7,.85),HORN,112,-.2,TBN)
    # 2-3 above the clouds: wide and warm
    for t,d,ms in((5.2,2.1,[38,45,50,57]),(7.3,1.95,[34,46,53,58]),(9.25,2.1,[36,43,52,60])):o.ch_(t,d+.2,ms,78,SLOW,.8);o.ch_(t,d+.2,[m+12 for m in ms[1:]],62,AHH,.8);o.n(t,d,ms[0]-12,84,BASS)
    line(5.5,(69,74,76,77,74),(.9,.9,.45,.9,.75),HORN,92,-.2);line(9.3,(72,76,79),(.7,.7,.6),VLN,80,.2)
    for i,m in enumerate((74,77,81,86,81,77)*4):o.n(5.3+i*.245,.6,m,46+6*(i%3==0),HARP,.4 if i%2 else -.4)
    # 4 helium, 5 denied, 6 hydrogen
    b=.29;ost(11.3,15.7,b,[50,57,62,57,53,57,62,57],58,72,PIZZ,-.3,.5);o.ch_(11.3,2.9,[50,57,65],58,SLOW,.7);line(11.6,(81,79,77,76),(.58,.58,.58,.9),CELESTA,84,.2);o.n(14.2,1.6,31,96,BASS);hit(14.62,[43,46,50],118,.6);o.ch_(14.9,1.1,[55,58,61],66,TREM,.8)
    o.n(15.9,2.2,26,104,BASS);o.n(15.9,2.2,38,92,ORGAN);o.ch_(15.9,2.1,[50,56,62],84,TREM,.9);o.swell(TREM,[(15.9,60),(17.9,124),(18.2,80)])
    for i in range(16):o.n(16.1+i*.065,.30,50+i*1.5,60+i*3,STR,-.5+i*.06,.003)
    roll(16.8,18.0,38,46,112);tk([17.95],112)
    # 7 storm, 8 captain
    hit(18.0,[38,45,50],110,.8);ost(18.0,23.0,.1667,[38,45,38,46,38,45,41,40],78,98,CELLO,-.3,.55,4);ost(20.9,23.0,.1667,[62,65,69,65,62,66,69,66],56,84,STR,.5,.5,4);o.ch_(18.0,2.9,[50,57,62,65],86,SLOW,.8);o.ch_(20.9,2.1,[49,55,61,64],90,SLOW,.8);line(18.2,(62,65,64,61),(.7,.7,.7,.8),HORN,104,-.1,TBN)
    for t in(18.5,19.28,19.95,21.32,22.25):o.n(t,1.2,26,122,TIMP);tk([t],116)
    # 9-10 the ropes: everything thins, a clock
    for i,t in enumerate(np.arange(23.0,28.4,.5)):o.n(t,.3,86 if i%2 else 81,64,GLOCK,.3 if i%2 else -.3);o.n(t,.35,50,62,PIZZ,0)
    o.ch_(23.0,2.6,[50,57,64],66,TREM,.8);line(24.8,(69,67,65,64),(.45,.45,.45,1.),CELLO,92,0);o.ch_(25.6,2.9,[46,53,58],70,SLOW,.8);o.n(25.05,1.,38,100,TIMP);o.n(25.75,1.,38,104,TIMP);o.n(26.5,2.,34,92,BASS)
    # 11 the wire, 12 frame, 13 skin, 14 leak : one layer more in each
    b=.1667
    o.n(28.4,3.,26,96,BASS);o.ch_(28.4,1.2,[62,69,74],54,TREM,.9);ost(28.4,31.4,b,[74,81,86,81,77,81,86,81],38,58,GLOCK,.4,.5);ost(29.45,39.2,b,[38,38,50,38,38,51,38,50],62,104,CELLO,-.3,.5);o.ch_(29.45,1.95,[62,68,74],84,TREM,.9);o.n(29.45,1.2,38,112,TIMP);tk([29.45],104)
    o.ch_(31.4,3.2,[50,57,62,65],80,SLOW,.8);o.n(31.4,3.2,38,78,ORGAN);ost(31.4,39.2,b,[62,65,69,74,69,65,62,61],52,92,STR,.5,.5,4);line(32.9,(62,65,69),(.5,.5,.7),HORN,96,-.2)
    o.ch_(34.6,2.0,[49,55,61,64],88,SLOW,.8);line(34.8,(64,67,70),(.5,.5,.9),HORN,100,-.2);tk(np.arange(34.6,39.1,b*4),98);o.ch_(36.6,2.6,[51,57,63,66],96,SLOW,.8);o.ch_(36.6,2.6,[75,78,81],84,TREM,.9);o.swell(TREM,[(36.6,60),(39.1,127),(39.2,127)]);roll(38.0,39.18,38,50,122)
    # 15 one spark: nothing but a held string, then silence (snd.py) until 41.0
    o.n(39.25,.95,86,48,STR,.2);o.n(39.3,.9,26,70,BASS)
    # 16 ignition 41.0, blast at 41.32
    hit(41.32,[38,44,45,50],127,1.9);o.ch_(41.34,2.2,[62,65,68,74],127,AHH,.8);o.ch_(41.34,2.1,[26,33],120,CELLO,.2);o.ch_(41.34,2.1,[74,75,80],104,TREM,.9);tk([41.32,41.55,42.1,42.6,43.0,43.2],122)
    # 17-18 the race, people jump
    ost(43.4,50.7,b,[38,38,41,38,44,38,45,44],106,122,CELLO,-.3,.55,4);ost(43.4,50.7,b,[62,65,68,74,68,65,63,68],88,110,STR,.5,.5,4);hit(43.4,[38,45,50],118,.7)
    for t,ms in((43.4,[50,57,62,65]),(44.85,[51,58,63,67]),(46.3,[53,60,65,68]),(47.3,[52,58,64,67]),(48.3,[50,56,62,65]),(49.5,[49,55,61,64])):o.ch_(t,1.35,ms,100,SLOW,.8);o.ch_(t,1.2,[m+12 for m in ms[1:]],86,AHH,.8)
    line(43.6,(69,68,65,68,70,74),(.7,.7,.7,.7,.7,1.2),HORN,116,-.2,TBN);tk(np.arange(43.4,48.6,b*2),104);hit(46.3,[41,48,53],110,.5)
    # 19 water: the brass drops out; 20 he runs: first light in the music
    hit(48.66,[38,44,50],116,.5);o.ch_(50.7,2.4,[46,53,58,62],100,SLOW,.8);o.ch_(50.7,2.4,[65,70,74],92,AHH,.8);line(50.8,(65,70,74,77),(.5,.5,.5,1.),HORN,112,-.2);ost(50.7,53.0,b,[46,53,58,53],96,84,CELLO,-.3,.5);o.n(50.7,2.3,34,104,BASS);tk(np.arange(50.7,52.9,b*4),96)
    # 21 the count: piano and one cello
    for t,ms in((53.1,[38,50,57,65]),(55.0,[34,46,53,62])):
        for i,m in enumerate(ms):o.n(t+i*.16,2.0,m,66,PNO,(i%3-1)*.3)
    line(53.4,(69,67,65,62),(.75,.75,.6,1.5),CELLO,92,-.1);o.ch_(53.1,3.9,[50,57,62],52,SLOW,.8)
    # 22 morning: choir
    o.ch_(57.0,2.5,[43,50,58,62],76,SLOW,.8);o.ch_(57.0,2.5,[62,67,70],78,AHH,.8);o.n(57.0,2.4,31,90,BASS);line(57.1,(74,72,70,69),(.6,.6,.5,.8),VLN,84,.2)
    # 23 rain and a rope: the opening tremolo comes back
    for i,(t,m) in enumerate(((59.5,81),(60.0,79),(60.5,77),(61.0,76))):o.n(t,1.4,m,78,CELESTA,.2);o.n(t,1.2,m-24,58,PNO,-.2)
    o.ch_(59.4,2.0,[50,57,62],56,TREM,.8);o.n(61.5,1.3,26,110,TIMP);o.ch_(61.5,1.3,[62,63,68],90,TREM,.8);o.n(61.5,1.3,26,100,BASS);o.ch_(61.5,1.0,[38,45],84,TBN,.3);o.swell(TREM,[(59.4,60),(61.5,90),(62.8,127)])
    return o.render()
if __name__=='__main__':
    y=score();print(y.shape,np.abs(y).max(),[round(float(np.sqrt((y[:,i*SR:(i+1)*SR]**2).mean())),3) for i in range(63)])
