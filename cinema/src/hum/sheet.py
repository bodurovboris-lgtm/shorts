import cv2,numpy as np
from qc import clean
from PIL import Image,ImageDraw,ImageFont
O='/mnt/user-data/outputs/Heroes/';import os,zipfile;os.makedirs(O,exist_ok=True)
import glob;ft=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSans.ttf' in f or 'NotoSans-Regular' in f][0];F=lambda s:ImageFont.truetype(ft,s)
N=dict(M1='Мъж 1 · около 35',F1='Жена 1 · около 25',M2='Мъж 2 · около 40',F2='Жена 2 · около 32',M3='Мъж 3 · около 80',F3='Жена 3 · около 27')
def im(n,s,crop=None):
    x=clean(cv2.imread(f'fin/{n}.png'));return Image.fromarray(cv2.resize(x,s,interpolation=cv2.INTER_AREA)[...,::-1])
def grid(rows,s,lab,name,g=8,cap=None):
    w=max(len(r) for r in rows)*(s[0]+g)+g;top=0;h=len(rows)*(s[1]+g)+g;C=Image.new('RGB',(w,h),(18,18,20));d=ImageDraw.Draw(C)
    for j,r in enumerate(rows):
        for i,n in enumerate(r):
            x,y=g+i*(s[0]+g),g+j*(s[1]+g);C.paste(im(n,s),(x,y));t=lab(n,i)
            if t:f=F(max(20,s[0]//24));b=d.textbbox((0,0),t,font=f);d.rectangle([x,y+s[1]-b[3]-16,x+b[2]+24,y+s[1]],fill=(18,18,20));d.text((x+12,y+s[1]-b[3]-10),t,font=f,fill=(235,235,235))
    C.save(O+name,quality=93);print(name,C.size)
A=['M1','M2','M3','F1','F2','F3'];nm=lambda n:N[n.split('_')[-1]]
grid([[f'port_{n}' for n in A[:3]],[f'port_{n}' for n in A[3:]]],(864,1080),lambda n,i:nm(n),'1 Portraits.jpg')
grid([[f'eye_{n}' for n in A],[f'skin_{n}' for n in A],[f'hair_{n}' for n in A]],(600,600),lambda n,i:nm(n) if n[:3]=='eye' else '','2 Closeups.jpg')
grid([[f'full{j}_{n}' for n in A[:3] for j in(0,2)],[f'full{j}_{n}' for n in A[3:] for j in(0,2)]],(480,990),lambda n,i:nm(n) if 'full0' in n else '','3 Full body.jpg')
grid([[f'turn{j}_{n}' for j in(0,1,2)]+[f'turn{j}_{m}' for j in(0,1,2)] for n,m in zip(A[:3],A[3:])],(512,640),lambda n,i:nm(n) if 'turn0' in n else '','4 Angles.jpg')
LT=dict(window='Прозорец',sun='Слънце',top='Горна лампа');grid([[f'light_{k}_{n}' for k in LT] for n in('F3','M3')],(640,800),lambda n,i:LT[n.split('_')[1]],'5 Lighting.jpg')
EX=dict(smile='Усмивка',surprise='Изненада',anger='Гняв',sad='Тъга');grid([[f'expr_{k}_{n}' for k in EX] for n in('F1','M2')],(560,700),lambda n,i:EX[n.split('_')[1]],'6 Expressions.jpg')
grid([[f'hand_{n}' for n in('F2','M2','M3')]],(800,800),lambda n,i:nm(n),'7 Hands.jpg')
