from t3 import *
im=[]
for e in sys.argv[3:]:
    sp=ALL[sys.argv[2]];c=Char({**sp,'ex':EX[e]});c.load();im.append(por(c,600,760,int(sys.argv[1]),fov=13.5,dy=-.2))
cv2.imwrite('out/t5.png',np.hstack(im))
