"""Large single stills and the sharing image. python stills.py <out folder> [hall]. With "hall" only the entrance hall on Ganymede."""
import os,sys,cv2,numpy as np,pack
from PIL import Image,ImageDraw,ImageFont
out=sys.argv[1]; S=os.path.expanduser('~/.hv-render/stills').replace('\\','/')
def sv(name,im,q): open(f'{out}/{name}','wb').write(pack.enc(im,q)); print(name,im.shape)
if 'hall' in sys.argv:
    O=os.path.expanduser('~/.hv-render/out').replace('\\','/'); a=pack.grade(cv2.imread(f'{O}/hall/0000.png'),.16); p=pack.grade(cv2.imread(f'{O}/hall-p/0000.png'),.16)
    sv('hall.webp',a,82); sv('hall-m.webp',pack.fit(a,1280),80); sv('hall-p.webp',pack.fit(p,1200),80); sys.exit()
h=pack.grade(cv2.imread(f'{S}/hero/0100.png'),.35); sv('wreckage.webp',pack.fit(h,1600),76)
t=pack.grade(cv2.imread(f'{S}/hv-204/0052.png'),.6); sv('threshold.webp',t,74)

F=lambda n:ImageFont.truetype('plex.ttf',n)
im=Image.fromarray(h[:,:,::-1]); k=1200/im.width; im=im.resize((1200,round(im.height*k)),Image.LANCZOS).crop((0,0,1200,630)); d=ImageDraw.Draw(im); ink=(16,20,24)
d.text((60,392),'Everything fails.',font=F(104),fill=ink,anchor='ls'); d.text((60,488),'We know when.',font=F(104),fill=ink,anchor='ls')
x,y,s=62,532,.17; pts=[(8,240),(86,74),(98,58),(114,56),(136,48),(170,32),(210,32),(245,48),(272,74)]; d.line([(x+a*s,y+b*s) for a,b in pts],fill=ink,width=6,joint='curve'); d.ellipse([x+280*s-6,y+90*s-6,x+280*s+6,y+90*s+6],fill=(217,72,15)); d.line([(x,y+240*s),(x+320*s,y+240*s)],fill=ink,width=2)
d.text((132,570),'Hale & Varrick',font=F(36),fill=ink,anchor='ls')
q=im.quantize(255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG); P=(q.getpalette()+[0]*768)[:765]+[217,72,15]; q.putpalette(P); ImageDraw.Draw(q).ellipse([x+280*s-7,y+90*s-7,x+280*s+7,y+90*s+7],fill=255)      # the palette drops the one orange point, so it is set by hand
q.save(f'{out}/../img/share.png',optimize=True)
