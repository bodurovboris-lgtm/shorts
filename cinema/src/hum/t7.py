from t3 import *
import copy
im=[]
for d in(dict(quiff=.55,sweep=.5,top=.42,vol=.14,lift=.7),dict(quiff=0,sweep=.9,top=.36,vol=.07,lift=.4,front=8.05)):
    sp=copy.deepcopy(M1);sp['asym']=.10;sp['pose']=dict(head=(3,-.5,0));sp['hair'].update(d);sp['detail'].update({'head/head-scale-vert':-.12,'head/head-oval':.35});c=Char(sp);c.load();im.append(por(c,640,800,20,dy=-.36,fov=18))
cv2.imwrite('out/t7.png',np.hstack(im))
