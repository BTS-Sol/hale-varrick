"""python pack.py <out folder in repo> scene ... : grade, bloom, and pack rendered frames for the site.
Pack: b'HVP1', uint32 count, uint32 load frames, count x uint32 sizes, then the WebP files one after another."""
import sys,os,glob,struct,io,importlib.util,re
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
from PIL import Image
SRC=os.path.expanduser('~/.hv-render/out').replace('\\','/'); HERE=os.path.dirname(os.path.abspath(__file__))
BLOOM={'hv-201':.42,'hv-202':.40,'hv-203':.42,'hv-204':.60,'hv-302':.55,'hv-403':.60,'hv-105':.22,'hv-303':.20,'hero':.35,'hero-p':.35,'front':.34,'front-p':.34,'triad-mirage':.4,'triad-vigil':.35}
KEY={'hv-101':.62,'hv-102':.75,'hv-103':.6,'hv-104':.8,'hv-105':.5,'hv-106':.55,'hv-201':.72,'hv-202':.62,'hv-203':.12,'hv-204':.5,'hv-301':.15,'hv-302':.4,'hv-303':.18,'hv-401':.8,'hv-402':.5,'hv-403':.72}
def cfg(scene):
    if scene.startswith('triad'): return 44,0
    f='s_'+scene.split('-')[0]+'.py' if scene.startswith(('hero','front')) else 's_'+scene.replace('-','_')+'.py'; s=open(f'{HERE}/{f}').read(); return tuple(int(re.search(k+r'=(\d+)',s).group(1)) for k in ('load','fail'))
def grade(im,k):
    a=im.astype(np.float32)/255
    if k:
        lum=a.max(2,keepdims=True); sat=lum-a.min(2,keepdims=True); hot=np.clip((lum-.80)/.20,0,1)*(np.clip(sat*3.2,0,1) if k<.36 else 1); src=a*hot; h=im.shape[0]
        q=cv2.resize(src,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); b=cv2.resize(sum(w*cv2.GaussianBlur(q,(0,0),h*s/4) for s,w in ((.006,.45),(.020,.35),(.055,.30))),(im.shape[1],h),interpolation=cv2.INTER_CUBIC); a=1-(1-a)*(1-np.clip(b*k,0,1))
    sm=cv2.GaussianBlur(a,(0,0),1.1); a=np.clip(a+.22*(a-sm),0,1)      # a little crispness after the denoiser
    return (a*255+.5).astype(np.uint8)
def enc(im,q,m=2): b=io.BytesIO(); Image.fromarray(im[:,:,::-1]).save(b,'WEBP',quality=q,method=m); return b.getvalue()
def load(scene,i): return cv2.imread(f'{SRC}/{scene}/{i:04d}.png')
def fit(im,w): h=round(im.shape[0]*w/im.shape[1]); return im if w==im.shape[1] else cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
def write(path,bl,nl): open(path,'wb').write(b'HVP1'+struct.pack('<II',len(bl),nl)+struct.pack(f'<{len(bl)}I',*map(len,bl))+b''.join(bl)); return round(sum(map(len,bl))/1e6,2)
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); cv2.setNumThreads(2)
    for sc in sys.argv[2:]:
        nl,nf=cfg(sc); n=nl+nf; k=BLOOM.get(sc,0)
        sizes=((2160,55),(1400,50)) if sc=='front' else ((1200,50),(840,46)) if sc=='front-p' else ((1600,68),(960,60)) if sc=='hero' else ((900,64),(640,56)) if sc=='hero-p' else ((900,60),(640,56)) if sc.startswith('triad') else ((960,44),(720,40)) if sc=='hv-403' else ((960,60),(720,54))
        def one(i):
            g=grade(load(sc,i),k); return [enc(fit(g,w),q,6 if sc.startswith('front') else 2) for w,q in sizes]+([enc(fit(g,sizes[0][0]),78)] if i in (0,n-1) else [])
        with ThreadPoolExecutor(10) as ex: R=list(ex.map(one,range(n)))
        a=write(f'{out}/{sc}.hvp',[r[0] for r in R],nl); b=write(f'{out}/{sc}-s.hvp',[r[1] for r in R],nl)
        open(f'{out}/{sc}.webp','wb').write(R[0][2])
        if nf: open(f'{out}/{sc}-end.webp','wb').write(R[n-1][2])
        elif sc.startswith(('triad','front')): open(f'{out}/{sc}-closed.webp','wb').write(R[n-1][2])
        if sc in KEY: open(f'{out}/{sc}-key.webp','wb').write(enc(fit(grade(load(sc,round(KEY[sc]*(nl-1))),k),640),72))
        print(sc,nl,nf,'large',a,'small',b,'MB',flush=True)
