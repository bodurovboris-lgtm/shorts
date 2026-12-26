import math,random,os
from PIL import Image,ImageDraw,ImageFont
AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
F=lambda s:ImageFont.truetype(AN,s)
def paper(W,H,base=(228,202,148),seed=3):
    r=random.Random(seed);im=Image.new('RGB',(W,H),base);d=ImageDraw.Draw(im,'RGBA')
    for _ in range(W*H//220):
        x,y=r.randrange(W),r.randrange(H);q=r.randrange(2,22);d.ellipse((x-q,y-q,x+q,y+q),fill=(130,90,45,r.randrange(4,16)))
    return im,d
def mapsheet(title,seed=3):
    W,H=900,600;r=random.Random(seed);im,d=paper(W,H)
    d.rectangle((24,24,W-24,H-24),outline=(92,60,34),width=8);d.rectangle((42,42,W-42,H-42),outline=(92,60,34),width=3)
    d.text((W/2,128),title,font=F(140),fill=(94,30,28),anchor='mm')
    pts=[(450+math.cos(a)*(250+45*math.sin(a*5)+r.uniform(-14,14)),385+math.sin(a)*(130+30*math.cos(a*3)+r.uniform(-9,9))) for a in [i/60*6.283 for i in range(60)]]
    d.polygon(pts,fill=(92,134,78),outline=(64,56,34),width=6)
    for x,y,s in[(360,370,54),(430,340,68),(505,385,48)]:d.polygon([(x-s,y+s*.7),(x,y-s),(x+s,y+s*.7)],fill=(128,94,60),outline=(60,40,26),width=5)
    d.line([(250,440),(330,420),(400,455),(500,440),(580,400)],fill=(150,36,30),width=8)
    d.line([(560,375),(610,425)],fill=(160,30,26),width=18);d.line([(610,375),(560,425)],fill=(160,30,26),width=18)
    for i in range(10):d.arc((80+i*83,520,124+i*83,548),200,340,fill=(60,90,110),width=4)
    d.ellipse((730,230,820,320),outline=(92,60,34),width=4);d.polygon([(775,215),(789,275),(775,335),(761,275)],fill=(120,40,30))
    return im
def scribble(d,x0,y0,x1,lines,gap,seed,col=(96,66,40)):
    r=random.Random(seed)
    for i in range(lines):
        x=x0
        while x<x1:
            w=r.randrange(18,70);w=min(w,x1-x);d.line([(x,y0+i*gap+r.randrange(-2,3)),(x+w,y0+i*gap+r.randrange(-2,3))],fill=col,width=5);x+=w+14
def seal(d,x,y,rr):
    for i in range(16):
        a=i/16*6.283;d.ellipse((x+math.cos(a)*rr-12,y+math.sin(a)*rr-12,x+math.cos(a)*rr+12,y+math.sin(a)*rr+12),fill=(150,34,30))
    d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(166,38,32));d.ellipse((x-rr*.6,y-rr*.6,x+rr*.6,y+rr*.6),outline=(214,120,90),width=5);d.text((x,y),'P',font=F(int(rr*1.1)),fill=(232,190,150),anchor='mm')
def deed():
    im,d=paper(600,780,(236,214,164),5);d.rectangle((26,26,574,754),outline=(100,66,36),width=10);d.rectangle((48,48,552,732),outline=(100,66,36),width=3)
    d.text((300,140),'LAND DEED',font=F(104),fill=(52,36,70),anchor='mm');d.text((300,240),'TERRITORY OF POYAIS',font=F(44),fill=(110,40,30),anchor='mm')
    scribble(d,86,310,514,8,40,2);seal(d,180,660,62);d.line([(300,680),(510,680)],fill=(80,54,34),width=4);d.line([(330,668),(360,640),(372,676),(400,646),(430,670),(490,650)],fill=(40,30,60),width=5)
    return im
def bond():
    im,d=paper(900,450,(214,222,186),7);d.rectangle((20,20,880,430),outline=(40,82,62),width=14);d.rectangle((46,46,854,404),outline=(40,82,62),width=4)
    for i in range(28):d.ellipse((58+i*28,56,86+i*28,84),outline=(70,120,92),width=3);d.ellipse((58+i*28,366,86+i*28,394),outline=(70,120,92),width=3)
    d.text((450,150),'POYAIS BOND',font=F(112),fill=(34,66,52),anchor='mm');d.text((450,262),'£100',font=F(96),fill=(120,40,30),anchor='mm');scribble(d,90,320,330,2,28,4,(60,90,70));seal(d,740,270,58);return im
def bill():
    im,d=paper(900,450,(186,214,168),9);d.rectangle((24,24,876,426),outline=(30,90,56),width=16);d.ellipse((330,90,570,360),outline=(30,90,56),width=10)
    d.text((450,222),'£',font=F(190),fill=(26,80,50),anchor='mm')
    for x in(140,760):d.text((x,120),'10',font=F(96),fill=(26,80,50),anchor='mm');d.text((x,330),'10',font=F(96),fill=(26,80,50),anchor='mm')
    return im
def sign(text,sub=None,bg=(34,92,66),fg=(248,232,190),W=1000,H=260):
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im,'RGBA');r=random.Random(len(text))
    for i in range(400):
        y=r.randrange(H);x=r.randrange(W);d.line([(x,y),(x+r.randrange(30,200),y)],fill=(0,0,0,r.randrange(8,30)),width=2)
    d.rectangle((14,14,W-14,H-14),outline=(232,184,80),width=12);d.rectangle((36,36,W-36,H-36),outline=(232,184,80),width=3)
    size=150
    while F(size).getlength(text)>W-110:size-=4
    d.text((W/2,H/2 if not sub else H*.4),text,font=F(size),fill=fg,anchor='mm')
    if sub:d.text((W/2,H*.76),sub,font=F(52),fill=(232,184,80),anchor='mm')
    return im
def flag():
    im=Image.new('RGB',(600,380),(238,232,214));d=ImageDraw.Draw(im);d.rectangle((250,0,350,380),fill=(28,112,62));d.rectangle((0,140,600,240),fill=(28,112,62))
    d.ellipse((235,125,365,255),fill=(232,184,70));d.ellipse((262,152,338,228),fill=(166,38,32));return im
def all_textures():
    return dict(map=mapsheet('PARADISE'),poyais=mapsheet('POYAIS',8),deed=deed(),bond=bond(),bill=bill(),bank=sign('BANK',bg=(40,30,54)),
        office=sign('POYAIS LAND OFFICE',bg=(92,30,40)),open=sign('OPEN AGAIN',bg=(28,104,70),H=320),flag=flag(),port=sign('PORT',bg=(120,84,50),W=600,H=220))

