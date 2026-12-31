"""python doc.py <out folder> : pictures for the document, each material twice, in use and at its limit. Triads open and closed."""
import sys,os,cv2,numpy as np,pack
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
OUT=sys.argv[1]; S=os.path.expanduser('~/.hv-render/stills').replace('\\','/'); os.makedirs(OUT,exist_ok=True)
# share of the load sequence shown on the left, share of the fail sequence shown on the right
P={'hv-101':(.62,1),'hv-102':(.6,1),'hv-103':(.6,.6),'hv-104':(.78,.5),'hv-105':(.55,1),'hv-106':(.5,.35),'hv-201':(.4,1),'hv-202':(.45,1),'hv-203':(.05,1),'hv-204':(.5,.45),'hv-301':(.12,1),'hv-302':(.45,1),'hv-303':(0,1),'hv-401':(.55,1),'hv-402':(.5,.45),'hv-403':(.4,1)}
CROP={'hv-301':(.095,.95)}      # flatter, so that the entry stays on one page
def save(name,ims,w,t=0,u=1):
    h=ims[0].shape[0]; ims=[i[round(t*h):round(u*h)] for i in ims]; gap=np.full((ims[0].shape[0],20,3),255,np.uint8)
    im=np.concatenate([ims[0],gap,ims[1]],1) if len(ims)==2 else ims[0]; im=Image.fromarray(im[:,:,::-1])
    im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(f'{OUT}/{name}.jpg',quality=86,optimize=True,subsampling=0)
def pic(s,i): return pack.grade(pack.load(s,i),pack.BLOOM.get(s,0))
def one(s):
    if s.startswith('triad'): return save(s,[pic(s,0),pic(s,43)],1700,.075,.905)
    a,b=P[s]; nl,nf=pack.cfg(s); save(s,[pic(s,round(a*(nl-1))),pic(s,nl-1+round(b*nf))],1700,*CROP.get(s,(0,1)))
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex: list(ex.map(one,[*P,'triad-bulwark','triad-mirage','triad-hearth','triad-vigil']))
    save('hero',[pack.grade(cv2.imread(S+'/hero/0100.png'),.35)],1800,0,.818); save('mirror',[pack.grade(cv2.imread(S+'/hv-204/0052.png'),.6)],1700,.16,.62)
