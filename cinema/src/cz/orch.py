# Orchestra from the system soundfont through libfluidsynth (ctypes). Every session has both files.
# o=Orch(seconds); o.n(t,dur,midi,vel,prog,pan=0,cc=[(t,val)..]) ...; y=o.render() -> (2,N) float
import ctypes as C,numpy as np,glob
SF='/usr/share/sounds/sf2/TimGM6mb.sf2';SR=48000
STR,TREM,PIZZ,HARP,TIMP,SLOW,CHOIR,AHH,OHIT,HORN,BRASS,TBN,TUBA,CELLO,BASS,VLN,PNO,TAIKO,REVC=48,44,45,46,47,49,91,52,55,60,61,57,58,42,43,40,0,116,119
class Orch:
    def __init__(s,sec,seed=1):
        s.sec=sec;s.ev=[];s.ch={};s.g=np.random.default_rng(seed)
    def _c(s,p,pan):
        k=(p,round(pan,1))
        if k not in s.ch:
            c=len(s.ch);c+=c>=9;s.ch[k]=c   # channel 9 is drums
        return s.ch[k]
    def n(s,t,d,m,v=80,p=STR,pan=0.,hum=.012):
        t=max(0,t+s.g.uniform(-hum,hum));c=s._c(p,pan);s.ev+=[(t,1,c,int(m),int(np.clip(v+s.g.integers(-5,6),1,127))),(t+d,0,c,int(m),0)]
    def ch_(s,t,d,ms,v=80,p=STR,w=.5):
        for i,m in enumerate(ms):s.n(t,d,m,v,p,round((i/(max(1,len(ms)-1))-.5)*2*w,1))
    def swell(s,p,pts):   # expression curve for every channel that plays program p: [(t,0..127),...]
        s.ev.append((pts[0][0],2,p,pts,0))
    def render(s,gain=.55):
        L=C.CDLL('libfluidsynth.so.3')
        for f in('new_fluid_settings','new_fluid_synth'):getattr(L,f).restype=C.c_void_p
        V=C.c_void_p;S=V(L.new_fluid_settings());num=lambda k,v:L.fluid_settings_setnum(S,k.encode(),C.c_double(v));it=lambda k,v:L.fluid_settings_setint(S,k.encode(),v)
        num('synth.sample-rate',SR);num('synth.gain',gain);it('synth.polyphony',512);it('synth.midi-channels',64);it('synth.reverb.active',0);it('synth.chorus.active',0)
        y=V(L.new_fluid_synth(S));assert L.fluid_synth_sfload(y,SF.encode(),1)>=0
        ev=[]
        for (p,pan),c in s.ch.items():
            L.fluid_synth_bank_select(y,c,0);L.fluid_synth_program_change(y,c,p);L.fluid_synth_cc(y,c,10,int(64+pan*63));L.fluid_synth_cc(y,c,11,127);L.fluid_synth_cc(y,c,7,110)
        for e in s.ev:
            if e[1]==2:
                pts=e[3];ts=np.arange(pts[0][0],pts[-1][0]+.02,.02);vs=np.interp(ts,[a for a,_ in pts],[b for _,b in pts])
                for (p,pan),c in s.ch.items():
                    if p==e[2]:ev+=[(t,2,c,11,int(v)) for t,v in zip(ts,vs)]
            else:ev.append(e)
        ev.sort(key=lambda e:(e[0],e[1]));N=int(s.sec*SR);o=np.zeros((2,N),np.float32);i=0
        def go(j):
            nonlocal i
            while i<j:
                m=min(j-i,4096);a=np.zeros(m,np.float32);b=np.zeros(m,np.float32);p=lambda q:q.ctypes.data_as(V)
                L.fluid_synth_write_float(y,m,p(a),0,1,p(b),0,1);o[0,i:i+m]=a;o[1,i:i+m]=b;i+=m
        for t,k,c,m,v in ev:
            go(min(N,int(t*SR)))
            if k==1:L.fluid_synth_noteon(y,c,m,v)
            elif k==0:L.fluid_synth_noteoff(y,c,m)
            else:L.fluid_synth_cc(y,c,m,v)
        go(N);return o.astype(float)
