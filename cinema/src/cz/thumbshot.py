s=open('shots_h1.py').read()+open('shots_h2.py').read()
s+='''
class Cover(Air):
    ex=1.22;bloom=1.;fogk=.00003
    def ropemats(s):ropemesh([(0,0,0),(0,1,0)],1.,fine=True)
    def build(s):
        s.M=SHIPM(70,600,-380,13,0)@mtx((0,0,0),0,-11.);A=(s.M@np.r_[0,-30,-1214,1])[:3];P_=hang(A,(-30,-40,-2395),60,90);s.rp=ropemesh(P_,5.6,turn=44,fine=True);s.setup(sky=stormsky(.55,7),fld=.95,burn=dict(sf=.10,noise=.3),skel=dict(detail=1.),res=(520,8),extra=[s.rp],crowd=['coat']*3)
    def frame(s,t):
        T=5.6;M=s.M;s.ship(M,T);flames(s,T,M,s.b,520,1.15,rise=330,size=1.05);s.dusk(firelight(T,M,s.b,1.)+[L_rect((-90,120,-2520),(4,60,-2370),60,60,np.array([.60,.76,1.])*11.),L_rect((110,80,-2290),(4,60,-2370),50,50,FC*12.),L_hid((-900,900,-2600),260,np.array([.5,.68,1.])*26.)],sun=.12,env=.9,fogc=(.050,.034,.028));sparks(s,t,(M@np.r_[0,100,-300,1])[:3],np.array([260,120,900]),420,r=1.8);s.foc=700.;return cam((-20,70,-2560),(10,655,-1250),51.,.0)
'''
open('shots.py','w').write(s+"\nSHOTS=[(0,1,Cover)]\n")
