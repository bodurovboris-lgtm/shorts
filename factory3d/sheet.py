import sys,glob
from PIL import Image,ImageDraw
fs=sys.argv[2:];n=len(fs);cols=min(n,6);rows=(n+cols-1)//cols;w,h=480,853
s=Image.new('RGB',(cols*w,rows*h),(20,20,20))
for i,f in enumerate(fs):s.paste(Image.open(f).resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h))
s.save(sys.argv[1],quality=90)
