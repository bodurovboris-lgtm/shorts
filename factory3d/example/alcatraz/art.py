"""painted textures for Escape from Alcatraz"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random,math
AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def F(s):return ImageFont.truetype(AN,s)
def paper(w,h,base=(226,210,172),seed=1,blot=2000):
    r=random.Random(seed);im=Image.new('RGB',(w,h),base);d=ImageDraw.Draw(im,'RGBA')
    for _ in range(blot):
        x,y=r.randrange(w),r.randrange(h);s=r.randrange(1,9);d.ellipse((x,y,x+s,y+s),fill=(110,80,42,r.randrange(8,30)))
    for i in range(24):d.rectangle((i,i,w-i,h-i),outline=(100,70,34,int(70*(1-i/24))))
    return im
def fit(d,xy,text,size,maxw,fill):
    f=F(size)
    while f.getlength(text)>maxw:size-=3;f=F(size)
    d.text(xy,text,font=f,anchor='mm',fill=fill)
def chart():
    """the police height chart behind the three"""
    im=Image.new('RGB',(1000,1100),(198,194,180));d=ImageDraw.Draw(im)
    for i in range(23):
        y=60+i*46;big=i%3==0
        d.line((0,y,1000,y),fill=(70,66,62),width=8 if big else 3)
        if big:
            for x in(64,936):t=84-(i//3)*6;d.text((x,y-30),f"{t//12}'{t%12}\"",font=F(40),anchor='mm',fill=(50,46,44))
    return im
def placard(name,num):
    im=Image.new('RGB',(600,300),(26,24,28));d=ImageDraw.Draw(im);d.rectangle((10,10,589,289),outline=(235,232,220),width=7)
    fit(d,(300,88),name,110,550,(248,246,236));fit(d,(300,206),num,96,520,(248,246,236));return im
def calendar(month):
    im=paper(400,440,(240,233,214),len(month),500);d=ImageDraw.Draw(im)
    d.rectangle((0,0,400,120),fill=(140,36,32));d.text((200,62),month,font=F(72),anchor='mm',fill=(248,238,218))
    for j in range(5):
        for i in range(7):
            x,y=36+i*55,168+j*54;d.text((x,y),str(j*7+i+1),font=F(30),anchor='mm',fill=(50,40,44))
            if j<4 or i<3:d.line((x-18,y+16,x+18,y-16),fill=(160,34,30),width=5)
    return im
def nameplate(text,bg=(222,214,192),fg=(40,34,36),w=800,h=200):
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im);d.rectangle((8,8,w-9,h-9),outline=fg,width=9);fit(d,(w/2,h/2+2),text,int(h*.66),w-70,fg);return im
def casefile():
    im=paper(760,960,(206,172,112),9,2600);d=ImageDraw.Draw(im)
    d.rectangle((70,80,690,230),outline=(70,48,30),width=6)
    fit(d,(380,125),'FEDERAL BUREAU OF INVESTIGATION',52,590,(60,40,26));fit(d,(380,190),'FILE: ALCATRAZ ESCAPE',56,590,(60,40,26))
    for j,t in enumerate(('SUBJECTS: 3','F. MORRIS','J. ANGLIN','C. ANGLIN','DATE: JUNE 11, 1962')):
        d.text((100,310+j*105),t,font=F(64),fill=(56,38,26));d.line((100,400+j*105,660,400+j*105),fill=(110,80,50),width=3)
    return im
def wanted(name):
    im=paper(420,560,(232,218,184),len(name)*3,800);d=ImageDraw.Draw(im)
    fit(d,(210,62),'WANTED',96,380,(140,30,26))
    d.rectangle((60,130,360,430),fill=(160,146,120),outline=(60,44,30),width=5)
    d.ellipse((140,170,280,330),fill=(34,28,34));d.pieslice((90,300,330,540),180,360,fill=(34,28,34))
    d.text((210,260),'?',font=F(120),anchor='mm',fill=(244,226,180))
    fit(d,(210,490),name,58,380,(40,30,26));return im
def envelope():
    im=paper(600,400,(228,214,180),21,900);d=ImageDraw.Draw(im)
    for y in(90,140,190,240,290):d.line((60,y,540 if y<290 else 330,y),fill=(70,56,70),width=5)
    d.rectangle((440,40,560,150),outline=(150,40,34),width=8);return im
def textures():
    t={'chart':chart(),'p_fm':placard('FRANK MORRIS','AZ-1441'),'p_ja':placard('JOHN ANGLIN','AZ-1476'),'p_ca':placard('CLARENCE ANGLIN','AZ-1485'),
       'case':casefile(),'w_fm':wanted('F. MORRIS'),'w_ja':wanted('J. ANGLIN'),'w_ca':wanted('C. ANGLIN'),'env':envelope(),
       'rock':nameplate('ALCATRAZ  ·  KEEP OUT',(230,224,206),(140,30,26))}
    for m in('JAN','FEB','MAR','APR','MAY','JUNE'):t['cal_'+m]=calendar(m)
    return t
