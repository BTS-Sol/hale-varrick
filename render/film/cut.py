"""python cut.py mix.wav out.mp4 [height] : cuts the film from the packed renders. python cut.py stills t1,t2,... for single pictures."""
import sys,os,struct,io,json,re,subprocess,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
from timeline import T,D,end,ZERO,BREAK,END,LINES
import cues
cv2.setNumThreads(1); FPS=24; H=int(os.environ.get('FH',720)); W=H*16//9; K=H/720
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); INK=(16,20,24); PAPER=(250,251,251); ORANGE=(217,72,15); LIGHT=(221,227,230); DARK=(5,8,12)
CURVES={k:json.loads(v) for k,v in re.findall(r'"(hv-\d+)":(\[\[.*?\]\])',open(R+'/js/curves.js').read())}
@lru_cache(None)
def font(px,sans=False):
    return ImageFont.truetype(R+'/render/plex.ttf',round(px*K))
@lru_cache(None)
def pack(s):
    b=open(f'{R}/assets/renders/{s}.hvp','rb').read(); n,nl=struct.unpack('<II',b[4:12]); z=struct.unpack(f'<{n}I',b[12:12+4*n]); o=np.cumsum([12+4*n,*z]); return b,o,n,nl
@lru_cache(40)
def raw(s,i): b,o,n,_=pack(s); return np.asarray(Image.open(io.BytesIO(b[o[i]:o[i+1]])).convert('RGB'))
def fr(s,x):
    """frame at a fractional index, neighbours blended for slow motion"""
    n=pack(s)[2]; x=min(max(x,0),n-1); i=int(x); f=x-i; a=raw(s,i); return a if f<.04 or i+1>=n else cv2.addWeighted(a,1-f,raw(s,i+1),f,0)
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def mix(a,b,x): return a+(b-a)*x
def cam(im,cx,cy,w):
    """crop: centre and width as shares of the picture width"""
    h0,w0=im.shape[:2]; cw=w*w0; ch=cw*9/16
    if ch>h0: cw,ch=h0*16/9,h0
    x=min(max(cx*w0-cw/2,0),w0-cw); y=min(max(cy*h0-ch/2,0),h0-ch); M=np.float32([[cw/W,0,x],[0,ch/H,y]]); return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def whole(im,z=1.,dx=0.):
    """the full square, with the room continued to both sides"""
    q=round(H*z); p=cv2.resize(im,(q,q),interpolation=cv2.INTER_CUBIC); y=(q-H)//2; p=p[y:y+H]; x0=round((W-q)/2+dx*W); e=[cv2.blur(c.astype(np.float32).mean(1).reshape(H,1,3),(1,H//9|1)) for c in (p[:,:q//14],p[:,-q//14:])]
    g=np.clip((np.arange(W)-x0)/q,0,1)[None,:,None]; bg=e[0].reshape(H,1,3)*(1-g)+e[1].reshape(H,1,3)*g
    m=np.clip(np.minimum(np.arange(q),q-1-np.arange(q))/(q*.16),0,1); m=(m*m*(3-2*m))[None,:,None]; a,b=max(0,x0),min(W,x0+q); m=m[:,a-x0:b-x0]; bg[:,a:b]=bg[:,a:b]*(1-m)+p[:,a-x0:b-x0]*m; return bg.astype(np.uint8)
def hero(x,cx=.5,cy=.5,w=1.): return cam(fr('hero',x),cx,cy,w)
CAM={'hv-101':(.5,.44),'hv-102':(.55,.46),'hv-103':(.5,.44),'hv-104':(.55,.52),'hv-105':(.5,.48),'hv-106':(.5,.5),'hv-201':(.5,.5),'hv-202':(.5,.45),'hv-203':(.5,.62),'hv-204':(.55,.52),'hv-301':(.5,.45),'hv-302':(.5,.55),'hv-303':(.5,.40),'hv-401':(.5,.48),'hv-402':(.5,.48),'hv-403':(.5,.5)}
def mat(s,x,z=1.): cx,cy=CAM[s]; return cam(fr(s,x),cx,cy,z)
def nl(s): return pack(s)[3]
# shots come from shots.py: every one was rendered with its own camera (hale-varrick/render/film.py)
sys.path.insert(0,R+'/render'); import pack as P, shots as Q
OUT=os.environ.get('SHOTS',os.path.expanduser('~/.hv-render/film').replace('\\','/')); LIST=json.load(open(os.path.join(OUT,'shots.json')))
ALL=['hv-%d'%n for n in (101,102,103,104,105,106,201,202,203,204,301,302,303,401,402,403)]
H1,H2,B=Q.H1,Q.H2,BREAK
def nl(s): return pack(s)[3]
@lru_cache(8)
def png(n,i):
    im=cv2.imread(f'{OUT}/{n}/{i:04d}.png'); assert im is not None,(n,i); return cv2.cvtColor(im,cv2.COLOR_BGR2RGB)
@lru_cache(4)
def flow(n,i,j):
    """motion between two neighbouring pictures, measured at half size"""
    a,b=(cv2.resize(cv2.cvtColor(png(n,k),cv2.COLOR_RGB2GRAY),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for k in (i,j)); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h,w=png(n,i).shape[:2]
    return [cv2.resize(d.calc(x,y,None),(w,h),interpolation=cv2.INTER_LINEAR)*2 for x,y in ((a,b),(b,a))]
def shot(n,i):
    """picture i of a shot; slow shots were rendered at 12 per second and the ones between follow the motion"""
    v=LIST[n]; i=min(max(i,0),v['n']-1); e=v['every']
    if i%e==0 or i==v['n']-1: im=png(n,i)
    else:
        a=i-i%e; b=min(a+e,v['n']-1); k=(i-a)/(b-a); f,g=flow(n,a,b); A,C=png(n,a),png(n,b); h,w=A.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
        im=cv2.addWeighted(cv2.remap(A,X-k*f[...,0],Y-k*f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),1-k,cv2.remap(C,X-(1-k)*g[...,0],Y-(1-k)*g[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),k,0)
    im=P.grade(im,P.BLOOM.get(v['scene'],0)); return im if im.shape[0]==H else cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA if im.shape[0]>H else cv2.INTER_CUBIC)
def grid(t):
    """all sixteen tests at once, then the camera falls into the mirror"""
    c=np.zeros((H,W,3),np.uint8); z=ease((t-H2+.60)/.80)
    for i,s in enumerate(ALL):
        n=nl(s); x=(t-H1)*26+i*9; im=fr(s,min(x%(n*1.25),n-1)); cx,cy=CAM[s]; h0=540; y=int(min(max(cy*960-270,0),420)); p=cv2.resize(im[y:y+h0],(W//4,H//4),interpolation=cv2.INTER_AREA); c[i//4*(H//4):(i//4+1)*(H//4),(i%4)*(W//4):(i%4+1)*(W//4)]=p
    if z<=0: return c
    k=mix(1,.25,z); M=np.float32([[k,0,z*W/4],[0,k,z*H/2]]); g=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); f=ease((t-H2+.20)/.40); return cv2.addWeighted(g,1-f,shot('mirror',round(t*FPS)-LIST['mirror']['start']),f,0) if f>0 else g
def picture(t):
    i=round(t*FPS)
    if i<round((H2+.2)*FPS) and i>=round(H1*FPS): return grid(t)
    if round(cues.LOGO*FPS)<=i<round(cues.LAST*FPS): return np.full((H,W,3),PAPER,np.uint8)
    for n,v in reversed(LIST.items()):
        if i>=v['start']: return shot(n,i-v['start'])
DIMS={'hv-201','hv-204','hv-301','hv-403'}
def dark_at(t): return any(a<=t<b for a,b in ((Q.T['f3']-.2,Q.V4),(Q.G2,cues.LIM[0][2]),(cues.LIM[2][1],Q.J1),(Q.J2,cues.LOGO)))
def spline(P):
    """monotone cubic, as on the site"""
    x,y=np.array(P,float).T; h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(x)-1): m[i]=0 if d[i-1]*d[i]<=0 else 3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    X=np.linspace(0,1,160); i=np.clip(np.searchsorted(x,X)-1,0,len(h)-1); s=(X-x[i])/h[i]
    return X,(2*s**3-3*s**2+1)*y[i]+(s**3-2*s**2+s)*h[i]*m[i]+(-2*s**3+3*s**2)*y[i+1]+(s**3-s**2)*h[i]*m[i+1]
def curve(im,P,x,y,w,h,p,ink,base,lw=5,drop=True):
    """limit curve drawn to share p, orange where it ends"""
    S=2; L=Image.new('RGBA',((w+80)*S,(h+80)*S),(0,0,0,0)); d=ImageDraw.Draw(L); X,Y=spline(P); q=[((40+a*w)*S,(40+h-b*h)*S) for a,b in zip(X,Y)]; n=max(2,int(p*len(q))); d.line([(30*S,(44+h)*S),((60+w)*S,(44+h)*S)],fill=(*ink,110),width=2*S); base and d.line(q,fill=(*ink,60),width=int(lw*S*.6),joint='curve')
    d.line(q[:n],fill=(*ink,255),width=int(lw*S),joint='curve'); r=lw*1.9*S
    for c in q[:n:3]: d.ellipse([c[0]-lw*S/2+.5,c[1]-lw*S/2+.5,c[0]+lw*S/2-.5,c[1]+lw*S/2-.5],fill=(*ink,255))
    if p>=1:
        e=q[-1]; yy=e[1]
        while drop and yy<(44+h)*S: d.line([(e[0],yy),(e[0],min(yy+6*S,(44+h)*S))],fill=(*ORANGE,255),width=int(2.4*S)); yy+=11*S
        d.ellipse([e[0]-r,e[1]-r,e[0]+r,e[1]+r],fill=(*ORANGE,255))
    L=L.resize((w+80,h+80),Image.LANCZOS); im.paste(L,(x-40,y-40),L)
def logo(im,x,y,k,p):
    """the load curve of the company, with the proportions it has on the site"""
    S=3; bez=lambda a,b,c,e,n=70:[tuple((1-u)**3*p_+3*(1-u)**2*u*q+3*(1-u)*u*u*r+u**3*v for p_,q,r,v in zip(a,b,c,e)) for u in np.linspace(0,1,n)]
    P_=[(8+78*u,234-160*u) for u in np.linspace(0,1,70)]+bez((86,74),(98,48),(116,62),(136,48))+bez((136,48),(176,20),(232,22),(272,74)); L=Image.new('RGBA',(round(360*k*S),round(290*k*S)),(0,0,0,0)); d=ImageDraw.Draw(L); q=[((a+20)*k*S,(b+20)*k*S) for a,b in P_]; f=k*S
    d.line([(20*f,251*f),(340*f,251*f)],fill=(*INK,255),width=round(4*f)); l=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(np.array(q),axis=0).T))]); n=max(2,int(np.searchsorted(l,ease(p)*l[-1]))+1); g=q[:n]; r=10*f
    d.line(g,fill=(*INK,255),width=round(20*f),joint='curve')
    for c in g: d.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],fill=(*INK,255))
    d.rectangle([0,253*f,L.width,L.height],fill=(0,0,0,0))
    if p>=1:
        for a in np.arange(132,246,19): d.line([(300*f,a*f),(300*f,(a+11)*f)],fill=(*ORANGE,255),width=round(5*f))
        d.ellipse([280*f,86*f,320*f,126*f],fill=(*ORANGE,255))
    L=L.resize((round(360*k),round(290*k)),Image.LANCZOS); im.paste(L,(round(x-20*k),round(y-20*k)),L)
def digits(d,x,y,s,px,fill):
    """right-aligned figures that keep their places while they run"""
    f=font(px); w=max(f.getlength(c) for c in '0123456789')
    for c in reversed(s): q=w if c!='.' else f.getlength(c); d and d.text((x-q/2,y),c,font=f,fill=fill,anchor='ms'); x-=q
    return x
def text(d,x,y,s,px,fill,a='ls',sp=0): d.text((x,y),s,font=font(px),fill=fill,anchor=a)
NAME={'hv-301':('Permafrost','Limit: −38 °C'),'hv-106':('Flinch','Limit: very high speeds'),'hv-204':('Retort','Limit: 30 s at 10 MW/cm²')}
def frame(t):
    im=picture(t)
    shake=max(0,1-(t-B)/.35) if B<=t<B+.35 else 0
    if shake: n=round((t-B)*FPS); im=cv2.warpAffine(im,np.float32([[1,0,9*K*shake*(-1)**n],[0,1,6*K*shake*(1 if n%4<2 else -1)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    if t<1.6: im=cv2.addWeighted(im,ease(t/1.6),np.full_like(im,0)+np.array(PAPER,np.uint8),1-ease(t/1.6),0)
    im=Image.fromarray(im); d=ImageDraw.Draw(im,'RGBA'); m=round(86*K); ink=PAPER if dark_at(t) else INK; base=round(H*.85)       # the lowest part stays free for captions and for wide windows
    if ZERO-.02<=t<B+1.05:                                                                  # eleven seconds: beside the bar, then under the place where it will break
        r=max(0,11-(t-ZERO)); z,q,c=(150 if t>=ZERO+6.6 else 124),f'{r:.1f}',(ORANGE if r==0 else INK); w=digits(None,0,0,q,z,c); x=digits(d,W/2-w/2 if z>124 else W-m,base,q,z,c); text(d,x-14*K,base,'seconds',28,INK,'rs')
    if T['d1']-.02<=t<T['e1']-.35: text(d,m-5*K,base-16*K,'Everything fails.',138,INK)
    if T['h3']<=t<cues.LIM[0][1]: one=t>=Q.H4; text(d,m,H*.79,'0.0001 %' if one else '99.9999 %',116,PAPER); text(d,m+4*K,H*.79+42*K,'under investigation' if one else 'of the light returned',28,PAPER)
    for (s,a,b),q in zip(cues.LIM,cues.LIMITS):
        if a<=t<b:
            p=min(1,mix(.45,1,(t-a)/(q-a))); c=PAPER if s in DIMS else INK; w,h=round(330*K),round(92*K); yc=round(H*(.46 if s!='hv-204' else .625)); curve(im,CURVES[s],m+4,yc,w,h,p,c,True,5*K); d=ImageDraw.Draw(im,'RGBA'); ny=yc-(64 if s!='hv-204' else 34)*K; text(d,m,ny,NAME[s][0],104,c)
            if p>=1: text(d,m+4*K,yc+h+52*K,NAME[s][1],30,c)
    if cues.LOGO<=t<cues.LAST:
        k=1.02*K; x=W/2-510*K; y=H/2-165*K; logo(im,x,y,k,min(1,(t-cues.LOGO)/(cues.DOT-cues.LOGO))); d=ImageDraw.Draw(im,'RGBA')
        if t>=cues.DOT: text(d,x+372*K,y+160*K,'Hale & Varrick',112,INK)
        if t>=T['k2']-.05: text(d,x+375*K,y+226*K,'We know when.',50,(70,80,88))
    return im
def enc(i): return frame(i/FPS).tobytes()
if __name__=='__main__':
    if sys.argv[1]=='stills':
        for q in sys.argv[3].split(','): frame(float(q)).save(f'{sys.argv[2]}/{float(q):06.2f}.jpg',quality=88)
        sys.exit()
    import imageio_ffmpeg
    p=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',sys.argv[1],'-c:v','libx264','-crf',os.environ.get('CRF','14'),'-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',sys.argv[2]],stdin=subprocess.PIPE)
    with Pool(12) as ex:
        for b in ex.imap(enc,range(int(END*FPS)),chunksize=12): p.stdin.write(b)
    p.stdin.close(); print('ffmpeg',p.wait(),'frames',int(END*FPS))
