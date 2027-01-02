from cast import *
import sys
def por(c,W=800,H=1000,spp=40,yaw=.18,kind='soft',ex=2.0,dy=-.42,fov=18.5,D=12,look=True):
    e=c.ec+np.array([0,dy,-.3]);light(kind,e);p=e+D*np.array([np.sin(yaw),.01,np.cos(yaw)]);look and c.aim(p);return grade(shot(p,e,fov,W,H,spp,.022,D-.55)[0],ex)
if __name__=='__main__':
    im=[];cu=[]
    for n in sys.argv[2:]:
        t=time.time();c=Char(globals()[n]);c.load();print(n,'build',time.time()-t);t=time.time();im.append(por(c,spp=int(sys.argv[1])));len(sys.argv)>5 and cu.append(grade(shot(c.ec+np.array([.9,-.02,4.6]),c.ec+np.array([.16,-.22,.25]),10.5,800,800,int(sys.argv[1])*2)[0],1.7));print('render',time.time()-t)
    cv2.imwrite('out/t3.png',np.hstack(im));cu and cv2.imwrite('out/t3c.png',np.hstack(cu))
