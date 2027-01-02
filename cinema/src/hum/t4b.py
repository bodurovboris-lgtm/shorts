from cast import *
import sys
def full(c,W=560,H=1160,spp=32,yaw=.25,kind='full',ex=1.8):
    top=c.V[:13380,1].max()+.5;cy=(top+c.gy)/2;t=np.array([0,cy,.3]);light(kind,(0,cy+2,.3),1.25,yaw-.25);return grade(shot(t+46*np.array([np.sin(yaw),.03,np.cos(yaw)]),t,2*np.degrees(np.arctan((top-c.gy)/2*1.06/46)),W,H,spp)[0],ex)
if __name__=='__main__':
    im=[];hd=[]
    for n in sys.argv[2:]:
        c=Char({**ALL[n],'full':1},2);c.load(.15);t=time.time();im.append(full(c,spp=int(sys.argv[1])));im.append(full(c,spp=int(sys.argv[1]),yaw=2.6));w=np.array([0,c.gy+.6,.9]);hd.append(grade(shot(w+np.array([7,5,14]),w,16,700,560,24)[0],1.9));print(n,time.time()-t)
    cv2.imwrite('out/t4.png',np.hstack(im))
    
    cv2.imwrite('out/t4s.png',np.hstack(hd))
