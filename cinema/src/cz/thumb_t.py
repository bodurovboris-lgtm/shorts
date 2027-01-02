import sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
s=open('s0.py').read()
def R(a,b):
    global s
    assert a in s,a;s=s.replace(a,b,1)
R("ap=.30;ex=1.5;bloom=.65","ap=.004;ex=2.1;bloom=.7")
R("mtx((520,-62,-500),62,0)@mtx((0,0,0),0,-11.5-1.2*t,0)","mtx((330,-20,-1500),60,0)@mtx((0,0,0),0,-17.,0)")
R("+u*(.80)+r*(.20)","*.90+u*(.20)+r*(.08)")
R(".045+.02*k",".012+.0*k")
R("3,1.3,np.array([1.,.74,.44])*11.)","3,1.3,np.array([1.,.74,.44])*17.)")
R("np.array([.45,.66,1.])*9.)","np.array([.55,.72,1.])*17.)")
open('shots.py','w').write(s)
