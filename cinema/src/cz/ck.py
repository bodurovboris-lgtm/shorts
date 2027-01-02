import sys,cv2,numpy as np
k=int(sys.argv[2]);n=int(sys.argv[3]);c=cv2.VideoCapture(f'seg/{k:02d}.mp4');N=int(c.get(7));o=[]
for i in np.linspace(0,N-1,n).astype(int):
    c.set(1,int(i));ok,f=c.read();o.append(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA))
print(k,N);im=np.hstack(o) if n<=5 else np.vstack([np.hstack(o[:n//2]),np.hstack(o[n//2:])]);s=min(1,2000/im.shape[1]);cv2.imwrite(sys.argv[1],cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[1,90])
