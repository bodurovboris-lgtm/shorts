from t3 import *
im=[]
N=sys.argv[2:] or list(ALL)
for n in N:
    c=Char(ALL[n]);c.load();im.append(por(c,640,800,int(sys.argv[1]),dy=-.3,fov=16))
k=3 if len(im)>3 else len(im);cv2.imwrite('out/t6.png',np.vstack([np.hstack(im[i:i+k]) for i in range(0,len(im),k)]))
