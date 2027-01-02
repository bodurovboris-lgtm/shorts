import cv2,numpy as np,glob,sys
o=[];n=int(sys.argv[3]) if len(sys.argv)>3 else 3
for k in sys.argv[2].split(','):
    fs=sorted(glob.glob(f'chk/{int(k):02d}_*.mp4'));fr=[]
    for f in fs:
        c=cv2.VideoCapture(f)
        while 1:
            ok,a=c.read()
            if not ok:break
            fr.append(cv2.resize(a,(360,640),interpolation=cv2.INTER_AREA))
    for i in np.linspace(1,len(fr)-1,n).astype(int):o.append(fr[i])
while len(o)%6:o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+6]) for i in range(0,len(o),6)]),[1,90])
