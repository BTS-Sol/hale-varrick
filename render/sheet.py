import sys,os
from PIL import Image
O=os.environ.get('HVO',os.path.expanduser('~/.hv-render/out').replace('\\','/'))
def sheet(items,dst,w=640,cols=None):
    ims=[Image.open(f'{O}/{a}/{int(b):04d}.png').convert('RGB') for a,b in (x.split(':') for x in items)]
    ims=[i.resize((w,round(w*i.height/i.width)),Image.LANCZOS) for i in ims]; cols=cols or min(3,len(ims)); rows=-(-len(ims)//cols); h=max(i.height for i in ims)
    S=Image.new('RGB',(w*cols,h*rows))
    for k,i in enumerate(ims): S.paste(i,(k%cols*w,k//cols*h))
    S.save(dst,quality=88)
sheet(sys.argv[4:],sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
