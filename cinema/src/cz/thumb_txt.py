# python3 thumb_txt.py in.jpg out.jpg "ONE" "KEY"  -> 1080x1920 cover, white + yellow Anton
import sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
i,o,*L=sys.argv[1:];im=Image.open(i).convert('RGB');im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.22)).enhance(1.1).filter(ImageFilter.UnsharpMask(3,60,2));A='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';y=95
for n,t in enumerate(L):
    last=n==len(L)-1;sz=330 if last else 225;d=ImageDraw.Draw(im);f=ImageFont.truetype(A,sz)
    while d.textlength(t,font=f)>900:sz-=6;f=ImageFont.truetype(A,sz)
    b=d.textbbox((0,0),t,font=f);x=(1080-(b[2]-b[0]))/2-b[0];q=(x,y-b[1]);S=Image.new('RGBA',im.size);ImageDraw.Draw(S).text((q[0],q[1]+10),t,font=f,fill=(0,0,0,230),stroke_width=26,stroke_fill=(0,0,0,230));S=S.filter(ImageFilter.GaussianBlur(16));im.paste(S,(0,0),S);ImageDraw.Draw(im).text(q,t,font=f,fill=(255,206,20) if last else (255,255,255),stroke_width=15,stroke_fill=(0,0,0));y+=b[3]-b[1]+48
im.save(o,quality=90)
