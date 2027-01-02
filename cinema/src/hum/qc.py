import cv2,numpy as np,os,sys
def clean(x):
    """remove isolated dead pixels left by the sampler"""
    g=x.astype(np.float32).mean(2);m=cv2.medianBlur(x,3).astype(np.float32).mean(2);k=(g<m*.62)&(m>25);n=cv2.boxFilter((g<m*.75).astype(np.float32),-1,(5,5),normalize=False);k&=n<=3;y=x.copy();y[k]=cv2.medianBlur(x,3)[k];return y
def r(n,s):return cv2.resize(clean(cv2.imread(f'fin/{n}.png')),s,interpolation=3) if os.path.exists(f'fin/{n}.png') else np.zeros((s[1],s[0],3),np.uint8)
if __name__=='__main__':
    cv2.imwrite('out/q1.jpg',np.vstack([np.hstack([r(f'port_{n}',(560,700)) for n in('M1','M2','M3','F3')]),np.hstack([r(x,(320,400)) for x in('turn0_M1','turn1_M1','turn2_M1','turn0_F1','turn1_F1','turn2_F1','turn0_F3')])]),[1,90])
