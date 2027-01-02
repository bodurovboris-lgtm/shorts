from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
A='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';RB='/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'
im=Image.open('br_ban.png').convert('RGB');cx=1238
f=ImageFont.truetype(A,196);d=ImageDraw.Draw(im);w1=d.textlength('RUIN',font=f);w2=d.textlength('SPARK',font=f);x=cx-(w1+w2)/2;y=770
g=ImageFont.truetype(RB,41);ax=[a['name'] for a in g.get_variation_axes()];g.set_variation_by_axes([850,90] if 'eight' in str(ax[0]) else [90,850]);T='ONE SMALL DETAIL. ONE HUGE DISASTER.'
def run(dr,k,**o):
    dr.text((x,y),'RUIN',font=f,anchor='ls',stroke_width=10*k,fill=o.get('a'),stroke_fill=o['s']);dr.text((x+w1,y),'SPARK',font=f,anchor='ls',stroke_width=10*k,fill=o.get('b'),stroke_fill=o['s']);dr.text((cx,y+62),T,font=g,anchor='mm',stroke_width=5*k,fill=o.get('a'),stroke_fill=o['s'])
S=Image.new('RGBA',im.size);run(ImageDraw.Draw(S),2,a=(4,6,14,235),b=(4,6,14,235),s=(4,6,14,235));S=S.filter(ImageFilter.GaussianBlur(20));im.paste(S,(0,0),S);run(d,1,a=(255,255,255),b=(255,200,24),s=(6,8,16))
print('text',x,x+w1+w2);im.save('/mnt/user-data/outputs/Ruinspark cover.png');ic=Image.open('br_nut.png');ic.save('/mnt/user-data/outputs/Ruinspark profile.png')
p=Image.new('RGB',(1546,900),(15,15,15));p.paste(im.crop((507,508,2053,932)),(0,0));p.paste(im.resize((800,450)),(700,440));m=Image.new('L',(640,640));ImageDraw.Draw(m).ellipse((0,0,639,639),fill=255);p.paste(ic.resize((320,320)),(40,500),m.resize((320,320)));p.paste(ic.resize((64,64)),(420,600),m.resize((64,64)));p.save('c.jpg')
