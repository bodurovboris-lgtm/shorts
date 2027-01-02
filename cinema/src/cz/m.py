import cv2,numpy as np,sys
# m.py out rows... each row comma list of shots
o=[]
for r in sys.argv[2:]:o.append(np.hstack([cv2.imread(f'pv_{int(k):02d}.jpg') for k in r.split(',')]))
w=max(x.shape[1] for x in o);o=[np.hstack([x,np.zeros((x.shape[0],w-x.shape[1],3),np.uint8)]) for x in o];im=np.vstack(o);f=min(1,2000/max(im.shape[:2]));cv2.imwrite(sys.argv[1],cv2.resize(im,None,fx=f,fy=f,interpolation=cv2.INTER_AREA),[1,90])
