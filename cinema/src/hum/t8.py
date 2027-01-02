# bare form check: body without garments shading, grey material, to judge shoulders
from cast import *
im=[]
for a in(0,20,33):
    V=macro(base()['V'].copy(),**M1['macro']);V=relaxed(V,arm=a);B=body(V,2);T=tris(B['F']).astype(np.int32);keep=(B['rest'][T][:,:,1]>1.2).all(1);T=T[keep]
    z=np.zeros((3,3),f32)-500;z[1,0]+=.01;z[2,1]+=.01;L.mesh(0,P(z),P(z),P(np.zeros((3,16),f32)),3,P(np.int32([0,1,2])),P(np.zeros(1,np.uint8)),1);L.mesh(1,P(C(B['V'])),P(C(B['N'])),P(C(B['A'])),len(B['V']),P(C(T,np.int32)),P(np.full(len(T),12,np.uint8)),len(T));L.hair(None,None,None,None,0);mt=np.zeros((32,16),f32);mt[12,:5]=[.45,.45,.45,.6,.03];L.params(P(np.zeros(64,f32)),P(mt));t=np.array([0,5.,.3]);light('soft',t,1.2);im.append(grade(shot(t+[6,2,38],t,17,560,560,12)[0],1.9))
cv2.imwrite('out/t8.png',np.hstack(im))
