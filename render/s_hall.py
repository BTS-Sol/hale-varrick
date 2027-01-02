"""The entrance hall on Ganymede. In it lies the Prosperity: burst, peeling, badly built. Everything around her is immaculate.
One still, landscape and --portrait (frame 0). Metres. The ship is built along x, her nose at -x, the side with the name faces -y."""
from hvlib import *
import tempfile
from PIL import Image,ImageDraw,ImageFont
CFG=dict(load=2,fail=0,aspect=9/16,aspect_p=1.1,exposure=-.62,look='AgX - Medium High Contrast')
PORTRAIT=False
RAD=2.6; XB,AB,RH=2.7,-.02,1.95          # the burst: where along the hull, at which angle, how wide
CZ=RAD+.62; YAW=math.radians(17)
rs=np.random.RandomState(12)

_box=box
def box(name,size,loc=(0,0,0),m=None,bevel=.02,seg=3,rot=(0,0,0)):
    o=_box(name,size,loc,m,bevel,seg,rot)
    if not bevel: o.data.polygons.foreach_set('use_smooth',np.zeros(len(o.data.polygons),bool))
    return o

# ---------- the hull as a surface: x along the ship, a = angle (0 faces the visitor, +pi/2 is up) ----------
def prof(x):
    x=np.asarray(x,float); u=np.clip((x+9.6)/3.6,0,1); f=.40+.60*np.sin(u*PI/2)**.85; return RAD*f*(1-.30*nstep(5.6,8.6,x))
def lump(x,a): return .030*noise(np.stack([x*.55,np.cos(a)*1.3,np.sin(a)*1.3],-1))*RAD
def rad(x,a): return prof(x)+lump(x,a)
def rim(f): return 1+.17*np.sin(2*f+.9)+.10*np.sin(3*f+2.2)+.07*np.sin(7*f+.4)          # its outline, as a factor of RH
def rho(x,a): dx,dy=x-XB,RAD*(a-AB); return np.hypot(dx,dy)/rim(np.arctan2(dy,dx))
def surf(x,a,h=0.):
    x,a=np.broadcast_arrays(np.asarray(x,float),np.asarray(a,float)); q=rho(x,a); r=rad(x,a)+h+.30*np.exp(-((q-RH)/.75)**2)*(q>=RH-.02)
    return np.stack([x,-r*np.cos(a),r*np.sin(a)],-1)
def normal(x,a):
    d=(prof(x+.01)-prof(x-.01))/.02; N=np.stack(np.broadcast_arrays(-d,-np.cos(a),np.sin(a)),-1); return N/np.linalg.norm(N,axis=-1,keepdims=True)
def wear(x,a):
    """How far the paint has gone. Above 0 it is off."""
    x,a=np.broadcast_arrays(x,a); P=np.stack([x*.8,RAD*a*.8,0*x],-1); w=.75*fbm(P,3)+.42*fbm(P*4.1+9,3)-.27; w=w+.62*np.exp(-np.clip(rho(x,a)-RH,0,9)/.55)+.20*nstep(5.5,8.5,x)+.14*nstep(-.5,-1.3,a)
    name=np.clip(1-np.maximum(np.abs(x+3.55)/3.3,np.abs(RAD*(a-.10))/.75),0,1); return w-.30*nstep(0,.3,name)
def attr(o,name,V):
    me=o.data; V=np.asarray(V,np.float32).reshape(-1,3); at=me.attributes.new(name,'FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',V.ravel())
    if name=='hp': setA(o,'so',np.where(V[:,0]>20,.25,.85*np.exp(-np.clip(rho(V[:,0],V[:,1]/RAD)-RH,0,9)/.42)+.45*np.exp(-((V[:,0]-XB)/.9)**2)*np.clip((V[:,1]+.5)/3.,0,1)))

# ---------- paint that comes off ----------
def name_image():
    W,H=3600,600; im=Image.new('L',(W,H),0); f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'plex.ttf'); x=30; n='PROSPERITY'
    for i,c in enumerate(n):          # the painter ran out of room towards the end
        k=(1,1,1,1,1,.97,.90,.84,.74,.68)[i]; F=ImageFont.truetype(f,560); w=int(F.getlength(c)); t=Image.new('L',(w+80,H),0); d=ImageDraw.Draw(t); d.text((40,H/2+205),c,font=F,fill=255,anchor='ls')
        for s in ((w+80)//2,): d.rectangle((s-9,0,s+9,H),fill=0) if c in 'OPR' else None          # bridges of the stencil
        t=t.resize((int(t.width*k),H),Image.LANCZOS).rotate((.6,-1.2,.4,1.1,-.5,2.2,-1.4,.8,-2.6,1.7)[i],resample=Image.BICUBIC); im.paste(255,(x,int((0,6,-5,4,0,10,-8,5,14,-6)[i])),t); x+=int((w*1.02+22)*k)
    im=im.crop((0,0,x+40,H)); p=os.path.join(tempfile.gettempdir(),f'hv-prosperity-{os.getpid()}.png'); im.save(p); return p,im.width/im.height
def paint(name,col,img,peel=0.,metal=(.30,.295,.285)):
    m=mat(name,col,.5); b=bsdf(m); A=lambda n:node(m,'ShaderNodeAttribute',attribute_name=n); at=A('pl'); hp=A('hp')
    def noise_(sc,det,vec,sy=(1,1,1)):
        mp=node(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=sy; wire(m,vec,mp.inputs[0]); n=node(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; wire(m,mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    def rng(src,a,b_,c=0.,d=1.):
        r=node(m,'ShaderNodeMapRange'); r.inputs['From Min'].default_value=a; r.inputs['From Max'].default_value=b_; r.inputs['To Min'].default_value=c; r.inputs['To Max'].default_value=d; wire(m,src,r.inputs[0]); return r.outputs[0]
    def mth(op,p,q):
        n=node(m,'ShaderNodeMath',operation=op)
        for i,s in enumerate((p,q)):
            if isinstance(s,(int,float)): n.inputs[i].default_value=s
            else: wire(m,s,n.inputs[i])
        return n.outputs[0]
    def mixc(f,p,q):
        n=node(m,'ShaderNodeMix'); n.data_type='RGBA'; wire(m,f,n.inputs[0])
        for i,s in ((6,p),(7,q)):
            if isinstance(s,tuple): n.inputs[i].default_value=(*s,1)
            else: wire(m,s,n.inputs[i])
        return n.outputs[2]
    v=hp.outputs['Vector']; fine=noise_(5.5,9,v); f=mth('ADD',mth('ADD',at.outputs['Fac'],mth('MULTIPLY',mth('SUBTRACT',fine,.5),.95)),peel); off=rng(f,0,.018); rim=rng(f,-.055,-.004)
    tc=node(m,'ShaderNodeMapping'); tc.inputs['Location'].default_value=NAME[0]; tc.inputs['Scale'].default_value=NAME[1]; wire(m,v,tc.inputs[0]); ti=node(m,'ShaderNodeTexImage',extension='CLIP',interpolation='Cubic'); ti.image=img; wire(m,tc.outputs[0],ti.inputs[0])
    dirt=rng(noise_(1.,8,v,(9.,.9,1)),.50,.86,0,.50); blot=rng(noise_(.9,5,v),.35,.72,0,.34)
    c=mixc(blot,col,tuple(x*.80 for x in col)); c=mixc(ti.outputs[0],c,lin('#1d2a36')); c=mixc(dirt,c,(.20,.185,.165)); prim=(.19,.215,.205); c=mixc(rim,c,prim)
    ox=rng(noise_(3.1,8,v),.40,.66); mc=mixc(ox,metal,(.105,.088,.076)); c=mixc(off,c,mc); so=A('so'); c=mixc(mth('MULTIPLY',so.outputs['Fac'],rng(noise_(2.2,7,v),.25,.70,.35,1.)),c,(.030,.028,.027)); wire(m,c,b.inputs['Base Color']); wire(m,mth('MULTIPLY',off,rng(ox,0,1,.95,.25)),b.inputs['Metallic'])
    ro=mth('ADD',rng(off,0,1,.46,.36),mth('MULTIPLY',ox,.16)); wire(m,ro,b.inputs['Roughness']); bp=node(m,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.014; wire(m,mth('SUBTRACT',mth('ADD',1.,mth('MULTIPLY',noise_(22,4,v),.10)),off),bp.inputs['Height']); wire(m,bp.outputs[0],b.inputs['Normal']); return m

def thick(o,t,inner=None):
    s=o.modifiers.new('s','SOLIDIFY'); s.thickness=t; s.offset=-1
    if inner: o.data.materials.append(inner); s.material_offset=1; s.material_offset_rim=1
def sheet(name,x,a,h,m,cut=True):
    """A grid of hull surface (x,a: nu x nv) as its own piece of metal."""
    nu,nv=x.shape; V=surf(x,a,h); F=np.array(gridF(nu,nv)); 
    if cut: cx=x.ravel()[F].mean(1); ca=a.ravel()[F].mean(1); F=F[rho(cx,ca)>RH-.05]
    if not len(F): return None
    o=mesh(name,V.reshape(-1,3),F,m); setA(o,'pl',wear(x,a)); attr(o,'hp',np.stack([x,RAD*a,0*x],-1)); return o
def studs(name,P,N,r,m):
    """Rivets: flat domes set on the surface at P with normal N."""
    t=np.linspace(0,TAU,9)[:-1]; ring=np.stack([np.cos(t),np.sin(t),0*t],-1); base=np.concatenate([ring,ring*[.72,.72,0]+[0,0,.42],[[0,0,.55]]]); F=[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]+[(8+i,8+(i+1)%8,16) for i in range(8)]
    A=np.cross(N,[.31,.2,.93]); A/=np.linalg.norm(A,axis=1)[:,None]; B=np.cross(N,A); r=np.broadcast_to(r,len(P)); V=P[:,None]+r[:,None,None]*(base[None,:,0:1]*A[:,None]+base[None,:,1:2]*B[:,None]+base[None,:,2:3]*N[:,None]); f=np.array([list(q)+[-1]*(4-len(q)) for q in F])
    return mesh(name,V.reshape(-1,3),[tuple(k+17*i for k in q) for i in range(len(P)) for q in F],m)

NAME=None
def ship():
    global NAME
    S=link(bpy.data.objects.new('ship',None)); parts=[]; add=lambda o:(parts.append(o),o)[1]
    p,ar=name_image(); img=bpy.data.images.load(p); img.colorspace_settings.name='Non-Color'; img.pack(); os.remove(p); hN=1.16; wN=hN*ar; x0=-3.55-wN/2; y0=RAD*.10-hN/2; NAME=((-x0/wN,-y0/hN,0),(1/wN,1/hN,1)); print('name',round(wN,2),'m wide from',round(x0,2),flush=True)
    white=paint('white',lin('#dcd9cd'),img); green=paint('green',lin('#8ea59b'),img,.05); blue=paint('blue',lin('#7590a8'),img,.03); bare=paint('bare',lin('#a9a8a2'),img,.42); prim=paint('prim',lin('#59645f'),img,.02); inner=mat('inner',(.085,.082,.078),.62,.35); rough_noise(inner,9,.45,.8,(1,1,1),.3); steel=mat('steel',(.34,.33,.32),.42,1.); rough_noise(steel,18,.30,.6,(1,1,1),.2); weld=mat('weld',(.17,.155,.145),.48,.85); rough_noise(weld,40,.3,.65,(1,1,1),.5); dark=mat('dark',(.02,.021,.023),.6)
    # plates: every ring has its own idea of how many
    xs=[-9.55]
    while xs[-1]<8.0: xs.append(xs[-1]+rs.uniform(1.45,2.25))
    xs[-1]=8.55; RP=[];RN=[];beads=[]
    for i in range(len(xs)-1):
        n=int(rs.choice([6,7,8])); ph=rs.uniform(0,TAU); w=rs.uniform(.82,1.2,n); w=np.cumsum(w/w.sum()*TAU)
        for j in range(n):
            a0=ph+(w[j-1] if j else 0); a1=ph+w[j]; am=(a0+a1)/2; sh=-TAU*round(am/TAU); a0+=sh; a1+=sh; am+=sh; ml=(xs[i]+xs[i+1])/2; k=min(70,int((xs[i+1]-xs[i])/.032)); l=min(80,int((a1-a0)*RAD/.032)); u,v=np.meshgrid(np.linspace(0,1,k),np.linspace(0,1,l),indexing='ij')
            x=xs[i]-.03+u*(xs[i+1]-xs[i]+.06)+rs.normal(0,.012)*(v-.5); a=a0-.006+v*(a1-a0+.016)+rs.normal(0,.010)*(u-.5); named=abs(am-.1)<.55 and -7.3<ml<.2; h0=abs(rs.normal(0,.022)) if not named else rs.uniform(0,.012); q=np.stack([x*1.7,a*RAD*1.7,0*x+i*7+j],-1); h=h0+rs.normal(0,.026)*(u-.5)+rs.normal(0,.026)*(v-.5)+.030*noise(q)+.010*noise(q*3.3)+.014*np.exp(-((u-.5)/.5)**2)*rs.normal(0,1)
            m=white if named else rs.choice([white,white,white,green,green,blue,bare,prim]); o=sheet('plate',x,a,h,m)
            if o is None: continue
            thick(add(o),.028)
            for ed in range(4):          # rivets along the four edges, some never fitted
                L=(xs[i+1]-xs[i]) if ed<2 else (a1-a0)*RAD; N=max(3,int(L/rs.uniform(.15,.23))); t=(np.arange(N)+.5)/N; t=np.clip(t+rs.normal(0,.05/N*2,N),0.01,.99); e_=np.full(N,.055/((a1-a0)*RAD) if ed<2 else .055/(xs[i+1]-xs[i])); e_=e_ if ed%2==0 else 1-e_; U,Vv=(t,e_) if ed<2 else (e_,t); iu=(U*(k-1)).astype(int); iv=(Vv*(l-1)).astype(int); X,Aa,Hh=x[iu,iv],a[iu,iv],h[iu,iv]; ok=(rho(X,Aa)>RH+.06)&(rs.uniform(0,1,N)>.07); RP.append(surf(X,Aa,Hh+.001)[ok]); RN.append(normal(X,Aa)[ok])
            if rs.uniform()<.75: t=np.linspace(0,1,90); beads.append((xs[i]+t*(xs[i+1]-xs[i]),np.full(90,a1)+.010*noise(np.stack([t*9,0*t+i,0*t+j],-1))))
        if i: t=np.linspace(-PI,PI,420); beads.append((xs[i]+.035*noise(np.stack([t*3,0*t+i,0*t],-1)),t))
    P=np.concatenate(RP); N=np.concatenate(RN); add(studs('rivets',P,N,rs.uniform(.019,.027,len(P)),steel)); print('rivets',len(P),flush=True)
    for x,a in beads:
        ok=rho(x,a)>RH+.05; cut=np.flatnonzero(np.diff(ok.astype(int))); seg=np.split(np.arange(len(x)),cut+1)
        for g in seg:
            if len(g)<6 or not ok[g[0]]: continue
            c=surf(x[g],a[g],.026); r=.020+.016*np.abs(noise(np.stack([c[:,0]*8,c[:,1]*8,c[:,2]*8],-1)))+.030*np.clip(noise(c*2.3)-.25,0,1); V,F=tubes(c[None],r[None],8); add(mesh('bead',V,F,weld))
    # repairs on top of repairs
    for X,A,w_,h_,ro,m in ((-6.9,.72,1.0,.8,.20,bare),(-.55,.92,1.25,.75,-.12,blue),(5.6,.30,1.1,1.25,.16,prim),(6.1,.52,.7,.5,-.33,bare),(-1.3,-.66,1.3,.7,.09,green),(-5.6,-.55,.8,1.,-.15,bare),(5.2,-.62,1.5,.8,.07,white),(-8.2,-.25,.55,.5,.3,prim),(.2,-.35,.5,.62,.22,bare)):
        u,v=np.meshgrid(np.linspace(-.5,.5,34),np.linspace(-.5,.5,34),indexing='ij'); dx,dy=u*w_,v*h_; x=X+dx*math.cos(ro)-dy*math.sin(ro); a=A+(dx*math.sin(ro)+dy*math.cos(ro))/RAD; h=.062+.02*noise(np.stack([x*3,a*6,0*x],-1)); o=sheet('patch',x,a,h,m); thick(add(o),.03); e=np.concatenate([np.stack([np.full(8,s),np.linspace(1,32,8)],-1) for s in (1,32)]+[np.stack([np.linspace(1,32,8),np.full(8,s)],-1) for s in (1,32)]).astype(int); q=rho(x[e[:,0],e[:,1]],a[e[:,0],e[:,1]])>RH; e=e[q]; add(studs('bolts',surf(x[e[:,0],e[:,1]],a[e[:,0],e[:,1]],h[e[:,0],e[:,1]]),normal(x[e[:,0],e[:,1]],a[e[:,0],e[:,1]]),.034,steel))
    # the burst: the skin tore into tongues, each rolled outwards about its root
    lip=paint('lip',lin('#77837c'),img,.16); K=11; wd_=np.array([1.5,.55,1.1,.4,1.35,.7,.45,1.6,.6,1.,.5]); cu=.35+np.cumsum(wd_/wd_.sum()*TAU); cu=np.concatenate([[cu[-1]-TAU],cu]); C=surf(np.array(XB),np.array(AB)); saw=lambda t,k:np.abs(((t*k+.37*k)%1)*2-1)
    for k in range(K):
        f0,f1=cu[k],cu[k+1]; big=wd_[k]; nr,nf=96,int(26+30*big); s=np.linspace(0,1,nr)[:,None]; v=np.linspace(0,1,nf)[None]; pk=rs.uniform(.15,.85); ln=rs.uniform(.50,1.0) if big<.8 else rs.uniform(.72,1.05)
        tip=ln*(1-np.abs(v-pk)**.9*rs.uniform(.55,1.0))*(1-.20*saw(v,3+k%4)-.08*saw(v,11+k%5)); tip=np.maximum(tip,.12); L=s*tip*RH; cut_=lambda q:(.16*fbm(np.stack([s*3.1,0*s+q,0*s+1],-1),2)+.035*(saw(s,9+q%4)-.5))*s**.5; f=(f0+cut_(k))*(1-v)+(f1+cut_(k+1 if k<K-1 else 0))*v; X=XB+RH*rim(f)*np.cos(f); A=AB+RH*rim(f)*np.sin(f)/RAD
        H=surf(X,A,.012); Nn=normal(X,A); T=C[None,None]-H; T=T-(T*Nn).sum(-1,keepdims=True)*Nn; T/=np.linalg.norm(T,axis=-1,keepdims=True); end=(2.5,1.5,2.75,1.15,2.1,1.7,2.6,2.3,1.3,2.65,1.9)[k]; cr=ln*RH/end; kink=rs.uniform(.25,.6)*RH; ang=.18+L/cr*.82+.45*nstep(kink-.08,kink+.08,L)*rs.uniform(.3,1); ang=np.minimum(ang,2.9); dl=np.gradient(L,axis=0); bend=np.cumsum(np.cos(ang)*dl,0); lift=np.cumsum(np.sin(ang)*dl,0); tw=(v-.5)*L*rs.normal(0,.30)
        q=np.stack([X*1.3+L*1.1+k,A*3,L*.9],-1); cr_=.13*np.abs(fbm(q*1.6,3))*np.minimum(s*2.5,1); V=H+T*bend[...,None]+Nn*(lift+tw+cr_)[...,None]; o=mesh('tongue',V.reshape(-1,3),gridF(nr,nf),white); xx=X-np.cos(f)*L; aa=A-np.sin(f)*L/RAD; setA(o,'pl',.30*wear(X,A)+.55*fbm(np.stack([xx*1.6,aa*4,0*xx],-1),3)-.06+.34*s**2); attr(o,'hp',np.stack([xx+30,aa*RAD,0*xx],-1)); thick(add(o),.026,lip); sharp(o,40)
    # what the skin was hiding
    foil=mat('foil',(.66,.68,.70),.24,1.); rough_noise(foil,7,.12,.42,(1,1,1),.9); wool=mat('wool',(.60,.57,.44),.95); rough_noise(wool,16,.8,1,(1,1,1),1.)
    u,v=np.meshgrid(np.linspace(-.6,6.2,150),np.linspace(PI*.42,PI*1.60,170),indexing='ij'); q=np.stack([u*2.6,np.cos(v)*6,np.sin(v)*6],-1); r=RAD-.52+.16*fbm(q,4)-.05*np.abs(np.sin(u*3.5)); add(mesh('foil',np.stack([u,-r*np.cos(v),r*np.sin(v)],-1).reshape(-1,3),gridF(150,170),foil))
    for i,x in enumerate(np.arange(-.9,7.,.78)):          # ribs: no two alike, one bent outwards
        a=np.linspace(-PI,PI,160); d=np.exp(-((x-XB)/.9)**2)*np.exp(-((a-AB)/.55)**2); rr=RAD-.17+.42*d*rs.uniform(-.2,1.)+.012*np.sin(a*5+i); xo=x+rs.normal(0,.02)+.30*d*rs.normal(0,1); w=rs.uniform(.045,.075); ok=~((np.abs(a-AB)<.18*d.max()+.02)&(abs(x-XB)<.5)); g=[t for t in np.split(np.arange(160),np.flatnonzero(np.diff(ok.astype(int)))+1) if ok[t[0]] and len(t)>4]
        for t in g:
            c=np.stack([np.broadcast_to(xo,a.shape)[t],-rr[t]*np.cos(a[t]),rr[t]*np.sin(a[t])],-1); V,F=tubes(c[None],np.full((1,len(t)),w),6); add(mesh('rib',V,F,steel if i%3 else prim))
    for a in np.linspace(0,TAU,15)[:-1]: y,z=-(RAD-.26)*math.cos(a),(RAD-.26)*math.sin(a); add(cyl('stringer',.035,8.2,(2.7,y,z),steel,.005,10,(0,PI/2,0))) if abs(a-TAU*round(a/TAU))>.62 else None
    add(box('deck',(8.,3.7,.09),(2.7,.35,-1.05),mat('deckm',(.20,.21,.22),.55,.4),.01)); add(box('locker',(1.1,.7,1.9),(4.5,1.1,-.05),paint('lock',lin('#7f968d'),img,-.2),.03)); add(box('crate',(.9,.8,.7),(1.1,.5,-.65),prim,.02,3,(0,0,.3)))
    for i in range(9):          # pipes, with one that stops early
        y=.9+.11*i; z=1.25+.13*math.sin(i*2.); x1=6.2 if i!=3 else 2.4; c=np.stack([np.linspace(-.6,x1,60),np.full(60,y)+.04*np.sin(np.linspace(0,7,60)+i),np.full(60,z)-.10*np.sin(np.linspace(0,PI,60))*(i%4)],-1); V,F=tubes(c[None],np.full((1,60),(.028,.045,.035,.06)[i%4]),12); add(mesh('pipe',V,F,(steel,blue,inner,foil)[i%4]))
    wm=[mat('w%d'%i,c,.45) for i,c in enumerate((lin('#20262b'),lin('#31597f'),lin('#8b9298'),lin('#20262b')))]
    for i in range(15):          # cables that came out with the rest
        x=XB+rs.uniform(-1.1,1.0); k=np.linspace(0,1,70); out=rs.uniform(.15,.75); dr=rs.uniform(.7,2.1); st=np.array([x+rs.normal(0,.4),-.9,rs.uniform(-.2,.9)]); en=np.array([x+rs.normal(0,.25),-(RAD+.10+out*.8),-.55-dr*.55]); mid=(st+en)/2+np.array([0,-.55,.45]); c=(1-k)[:,None]**2*st+2*(k*(1-k))[:,None]*mid+k[:,None]**2*en; c[:,0]+=.06*np.sin(k*9+i); V,F=tubes(c[None],np.full((1,70),rs.uniform(.010,.026)),8); add(mesh('cable',V,F,wm[i%4]))
    for i in range(7):          # insulation pushed out at the lower lip
        f=rs.uniform(-2.5,-.6); x=XB+RH*.86*math.cos(f); a=AB+RH*.86*math.sin(f)/RAD; c=surf(np.array(x),np.array(a),-.12); o=sphere('wool',rs.uniform(.16,.30),tuple(c),wool,40,24); V=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); setv(o,V*(1+.55*fbm(V*6+i*3,4))[:,None]*[1.5,.8,.8]); add(o)
    # paint standing off the metal
    n=0; FV=[];FF=[];PL=[];HP=[]
    cx=rs.uniform(-9,8.3,60000); ca=rs.uniform(-1.15,1.30,60000); wv=wear(cx,ca); sel=np.flatnonzero((np.abs(wv+.04)<.08)&(rho(cx,ca)>RH+.12))[:3400]
    for i in sel:
        e=.03; g=np.array([wear(np.array(cx[i]+e),np.array(ca[i]))-wear(np.array(cx[i]-e),np.array(ca[i])),wear(np.array(cx[i]),np.array(ca[i]+e/RAD))-wear(np.array(cx[i]),np.array(ca[i]-e/RAD))]); g=g/(np.linalg.norm(g)+1e-9); sz=rs.uniform(.020,.075)*(1+1.9*math.exp(-(rho(cx[i],ca[i])-RH)/.45)*rs.uniform()+(1.6 if rs.uniform()<.05 else 0)); u=np.linspace(0,1,7); v=np.linspace(-1,1,7); U,Vv=np.meshgrid(u,v,indexing='ij'); wd=sz*rs.uniform(.5,1.1)*(1-.5*U**2*rs.uniform(.3,1.4))*(1+.25*noise(np.stack([U*3+i,Vv*2,0*U],-1))); cr=sz*rs.uniform(.45,1.3); an=U*sz/cr; s=cr*np.sin(an); lf=.022+cr*(1-np.cos(an)); xx=cx[i]+g[0]*s-g[1]*Vv*wd; aa=ca[i]+(g[1]*s+g[0]*Vv*wd)/RAD; FV.append(surf(xx,aa,lf).reshape(-1,3)); FF+= [tuple(t+n for t in q) for q in gridF(7,7)]; PL.append(np.full(49,-1.)); HP.append(np.stack([xx,aa*RAD,0*xx],-1).reshape(-1,3)); n+=49
    o=mesh('flakes',np.concatenate(FV),FF,white); setA(o,'pl',np.concatenate(PL)); attr(o,'hp',np.concatenate(HP)); add(o); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.004; print('flakes',len(sel),flush=True)
    # nose: a docking ring that is not quite in the middle, and three windows from three ships
    add(lathe('cap',[(1e-4,.62),(.42,.60),(.46,.56),(.50,.40),(.80,.30),(1.02,.08),(1.07,-.1)],prim,96,(-9.55,0,0),(0,-PI/2,0))); add(lathe('dock',[(.30,.55),(.52,.55),(.54,.60),(.54,.74),(.50,.78),(.34,.78),(.30,.74)],steel,96,(-9.55,.05,.07),(0,-PI/2+.05,.03)))
    gl=mat('pane',(.012,.016,.020),.05,0,Coat_Weight=1.)
    def on(x,a,h,roll=0.):          # a frame standing on the hull
        N=Vector(normal(np.array(x),np.array(a))); X=Vector((1,0,0)); X=(X-N*X.dot(N)).normalized(); Y=N.cross(X); M=Matrix((X,Y,N)).transposed()@Matrix.Rotation(roll,3,'Z'); return tuple(surf(np.array(x),np.array(a),h)),M.to_euler()
    l,e=on(-8.05,.34,.0); add(lathe('win',[(.33,0),(.47,0),(.47,.07),(.43,.11),(.35,.11),(.33,.08)],steel,80,l,e)); add(cyl('glass',.345,.04,l,gl,.004,64,e)); parts[-1].location=Vector(l)+Vector(normal(np.array(-8.05),np.array(.34)))*.055; t=np.linspace(0,TAU,13)[:-1]; o=studs('bolt',np.stack([.40*np.cos(t),.40*np.sin(t),0*t+.11],-1),np.tile([0,0,1.],(12,1)),.026,steel); o.location=l; o.rotation_euler=e; add(o)
    l,e=on(-7.05,.44,.02,.13)
    for d,sz in (((0,.34),(.92,.10,.12)),((0,-.34),(.92,.10,.12)),((.41,0),(.10,.60,.12)),((-.41,0),(.10,.60,.12))): o=box('win',sz,(0,0,0),green,.012); o.matrix_world=Matrix.Translation(l)@e.to_matrix().to_4x4()@Matrix.Translation((d[0],d[1],.02)); add(o)
    o=box('glass',(.80,.62,.03),(0,0,0),gl,.004); o.matrix_world=Matrix.Translation(l)@e.to_matrix().to_4x4(); add(o)
    l,e=on(-8.75,.05,.03,-.2); o=box('blind',(.52,.46,.035),(0,0,0),bare,.01); o.matrix_world=Matrix.Translation(l)@e.to_matrix().to_4x4(); add(o)
    # stern: struts, one large nozzle with a dent, one small one that points elsewhere
    add(cyl('bulk',RAD*.69,.12,(8.58,0,0),prim,.02,96,(0,PI/2,0)))
    for k in range(8):
        a=k*TAU/8+.2; A_=np.array([8.6,1.55*math.cos(a),1.55*math.sin(a)]); B_=np.array([9.75,.55*math.cos(a+.45),.55*math.sin(a+.45)]); V,F=tubes(np.linspace(A_,B_,2)[None],np.full((1,2),.05 if k%3 else .075),10); add(mesh('strut',V,F,steel if k%2 else prim))
    def bell(k,loc,rot,dent):
        z=np.linspace(0,1,70); pr=np.concatenate([[(.30,-.42),(.52,-.40),(.52,-.06),(.34,0)],np.stack([.30+1.02*z**.62,.05+2.2*z],-1),np.stack([.285+1.0*z[::-1]**.62,.05+2.2*z[::-1]],-1)]); m=mat('bell',(.25,.235,.225),.36,1.); rough_noise(m,5,.26,.55,(1,1,.3),.25); o=lathe('bell',pr*k,m,160,loc,rot); V=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); c=np.array(dent)*k; d=np.exp(-(((V-c)/(.50*k))**2).sum(1)); V-=(c/np.linalg.norm(c[:2])*[1,1,0])*(d*.55*k)[:,None]; setv(o,V); add(o)
        for h in (.5,1.1,1.75): add(lathe('hoop',[(1.,-.03),(1.05,-.03),(1.05,.03),(1.,.03)],steel,120,(0,0,0),(0,0,0))).matrix_world=Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4()@Matrix.Translation((0,0,h*k))@Matrix.Diagonal((*(2*[(.30+1.02*((h-.05)/2.2)**.62)*k]),1,1))
    bell(1.,(9.9,-.1,-.05),(0,PI/2+.03,0),(.3,-1.25,2.1)); bell(.36,(9.1,-1.25,.85),(0,PI/2-.10,-.16),(1.1,.2,2.))
    # outside, because there was no room inside: tanks under straps, a conduit, an aerial
    for x,r,a in ((4.6,.80,1.62),(6.35,.62,1.50),(-2.0,.55,1.95)):
        c=surf(np.array(x),np.array(a),r*.72); add(sphere('tank',r,tuple(c),(white,bare,green)[int(r*10)%3],80,48)); setA(parts[-1],'pl',np.full(len(parts[-1].data.vertices),-.22)); V=np.empty(len(parts[-1].data.vertices)*3); parts[-1].data.vertices.foreach_get('co',V); attr(parts[-1],'hp',V.reshape(-1,3)*1.4+40)
        for s in (-.35,.38): w=math.sqrt(r*r-(s*r)**2); add(lathe('strap',[(w+.004,-.05),(w+.022,-.05),(w+.022,.05),(w+.004,.05)],steel,96,(c[0]+s*r,c[1],c[2]),(0,PI/2,rs.normal(0,.05))))
    t=np.linspace(0,1,140); x=-6.2+t*6.4; c=surf(x,1.02+.03*np.sin(t*21)+.02*np.sin(t*9),.10); V,F=tubes(c[None],np.full((1,140),.045),12); add(mesh('conduit',V,F,steel))
    for q in range(4,140,19): g=c[max(q-1,0):q+2]; V,F=tubes(g[None],np.full((1,len(g)),.075),12); add(mesh('clip',V,F,prim))
    b=surf(np.array(-4.6),np.array(PI/2),0.); c=np.stack([b[0]+.55*t**2.2,b[1]+0*t,b[2]+2.1*t-.25*t**3],-1); V,F=tubes(c[None],(.045-.03*t)[None],10); add(mesh('mast',V,F,steel)); d=lathe('dish',[(1e-4,0),(.25,.03),(.48,.13),(.62,.27),(.60,.28),(.46,.15),(.24,.05),(1e-4,.02)],white,80,(b[0]+.2,b[1]-.1,b[2]+1.15),(1.0,-.55,0)); setA(d,'pl',np.full(len(d.data.vertices),-.15)); attr(d,'hp',np.zeros((len(d.data.vertices),3))+50); add(d)
    for o in parts:
        if o and not o.parent: o.parent=S
    S.rotation_mode='XYZ'; S.location=(.3,0,CZ); S.rotation_euler=(math.radians(-5),0,YAW); return S

def hall():
    wall=mat('wall',lin('#e9edef'),.55); fl=mat('floor',lin('#dde3e6'),.07,0,Coat_Weight=.6,Coat_Roughness=.03); rough_noise(fl,.5,.05,.13); joint=mat('joint',(.20,.22,.24),.6); ink=mat('ink',lin('#1a2127'),.35,0,Coat_Weight=.4); ch=chrome(.07); rub=mat('rub',(.03,.032,.035),.7); X0,X1,Y0,Y1,HZ=-25,25,-27,15,13.8
    box('floor',(70,70,.2),(0,0,-.1),fl,0)
    for x in np.arange(X0,X1+.1,5): box('j',(.012,Y1-Y0,.002),(x,(Y0+Y1)/2,.0005),joint,0)
    for y in np.arange(Y0+2,Y1,5): box('j',(X1-X0,.012,.002),(0,y,.0005),joint,0)
    # back wall with one long, high window
    WX0,WX1,WZ0,WZ1=6.4,24.,.55,12.3
    box('w',(WX0-X0,.5,HZ),((X0+WX0)/2,Y1+.25,HZ/2),wall,.02); box('w',(X1-WX1,.5,HZ),((X1+WX1)/2,Y1+.25,HZ/2),wall,.02); box('w',(WX1-WX0,.5,WZ0),((WX0+WX1)/2,Y1+.25,WZ0/2),wall,.02); box('w',(WX1-WX0,.5,HZ-WZ1),((WX0+WX1)/2,Y1+.25,(HZ+WZ1)/2),wall,.02)
    for x in np.linspace(WX0,WX1,4)[1:-1]: box('m',(.07,.30,WZ1-WZ0),(x,Y1+.22,(WZ0+WZ1)/2),ink,.005)
    box('w',(X1-X0,.5,.9),(0,Y1+.25,HZ+.45),wall,0)
    for x,s in ((X0,-1),(X1,1)): box('w',(.5,Y1-Y0+1,HZ),(x+s*.25,(Y0+Y1)/2,HZ/2),wall,0)
    box('w',(X1-X0,.5,HZ),(0,Y0-.25,HZ/2),wall,0)
    for y in np.arange(Y0+5,Y1,5):
        for x,s in ((X0,1),(X1,-1)): box('j',(.004,.02,HZ),(x+s*.002,y,HZ/2),joint,0)
    for x in np.arange(X0+4,WX0-.5,4): box('j',(.02,.004,HZ),(x,Y1-.002,HZ/2),joint,0)
    box('skirt',(X1-X0,.03,.10),(0,Y1-.015,.05),ink,0); [box('skirt',(.03,Y1-Y0,.10),(x,(Y0+Y1)/2,.05),ink,0) for x in (X0+.015,X1-.015)]
    # ceiling: flat, with bands of light that run into the depth of the hall
    xs=np.arange(X0+3.5,X1,6.); ed=np.concatenate([[X0],np.stack([xs-.45,xs+.45],-1).ravel(),[X1]])
    for a,b in zip(ed[::2],ed[1::2]): box('ceil',(b-a,Y1-Y0,.5),((a+b)/2,(Y0+Y1)/2,HZ+.25),wall,0)
    for x in xs: area((x,(Y0+Y1)/2,HZ+.34),(x,(Y0+Y1)/2,0),.9,1900,(1,.99,.975),sy=Y1-Y0-.2,vis=True); box('lid',(1.3,Y1-Y0,.1),(x,(Y0+Y1)/2,HZ+.56),wall,0)
    # reception
    box('desk',(5.6,1.0,1.02),(14.9,8.2,.60),wall,.03); box('top',(5.8,1.15,.05),(14.9,8.2,1.135),ink,.01); box('foot',(5.3,.8,.09),(14.9,8.2,.045),ink,0)
    # what she lies on, and what keeps visitors from leaning on her
    R_=link(bpy.data.objects.new('stand',None)); R_.rotation_euler=(0,0,YAW); R_.location=(.3,0,0)
    for x in (-5.0,-.35,6.1):
        r=float(prof(x))+.09; a=np.linspace(-PI/2-.72,-PI/2+.72,40); top=np.stack([r*np.cos(a),CZ+r*np.sin(a)],-1); pol=np.concatenate([top,[[top[-1,0]+.28,top[-1,1]],[top[-1,0]+.28,.12],[top[0,0]-.28,.12],[top[0,0]-.28,top[0,1]]]]); m=len(pol); V=np.concatenate([np.c_[np.full(m,s),pol] for s in (-.30,.30)]); F=[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]
        me=bpy.data.meshes.new('cradle'); me.from_pydata(V.tolist(),[],F+[tuple(range(m))[::-1],tuple(range(m,2*m))]); me.update(); o=obj('cradle',me,wall); o.location=(x,0,0); o.parent=R_; bv=o.modifiers.new('b','BEVEL'); bv.width=.015; bv.segments=2; bv.limit_method='ANGLE'; f=box('foot',(.5,2*abs(top[0,0])+.4,.12),(x,0,.06),ink,0); f.parent=R_; c=np.stack([0*a,(r-.035)*np.cos(a),CZ+(r-.035)*np.sin(a)],-1); V=np.concatenate([c+[s,0,0] for s in (-.26,.26)]); o=mesh('pad',V,[(i,i+1,40+i+1,40+i) for i in range(39)],rub); o.location=(x,0,0); o.parent=R_; thick(o,.05)
    bx,by=13.1,4.7; post=[]; nx,ny=9,3
    for i in range(nx): post.append((-bx+2*bx*i/nx,-by))
    for i in range(ny): post.append((bx,-by+2*by*i/ny))
    for i in range(nx): post.append((bx-2*bx*i/nx,by))
    for i in range(ny): post.append((-bx,by-2*by*i/ny))
    for i,(x,y) in enumerate(post):
        o=lathe('post',[(1e-4,0),(.165,0),(.17,.006),(.165,.018),(.03,.030),(.022,.04),(.022,.90),(.034,.905),(.034,.975),(.028,.985),(1e-4,.985)],ch,48,(x,y,0)); o.parent=R_; x2,y2=post[(i+1)%len(post)]; o=box('belt',(math.hypot(x2-x,y2-y)-.06,.004,.05),((x+x2)/2,(y+y2)/2,.94),ink,0,1,(0,0,math.atan2(y2-y,x2-x))); o.parent=R_
def jupiter_image(n=760):
    """The planet as it stands over Ganymede: pale bands, lit from the left like everything out there."""
    u=np.linspace(-1,1,n); X,Y=np.meshgrid(u,-u); Yo=Y/.935; r=np.hypot(X,Yo); Z=np.sqrt(np.clip(1-r*r,0,1)); t=math.radians(-21); A=X*math.cos(t)-Yo*math.sin(t); B=X*math.sin(t)+Yo*math.cos(t)          # the equator lies along the light
    la=np.degrees(np.arcsin(np.clip(B,-1,1))); lo=np.arctan2(A,np.maximum(Z,1e-4)); c=np.cos(np.radians(la)); q=lambda a,b,o:fbm(np.stack([lo*c*a,la*b,0*la+o],-1),5)
    w=la+1.5*q(3.2,.16,1)*np.exp(-(la/42)**2)+.8*q(9.,.34,4)*np.exp(-(la/38)**2); k=np.exp(-(((lo+.50)/.235)**2+((la+22.5)/6.2)**2)); w=w-5.5*np.exp(-(((lo+.50)/.36)**2+((la+17)/6.)**2))
    T=[(-90,'#868e97'),(-66,'#a3a3a1'),(-58,'#bdb7ad'),(-52,'#cfc8bb'),(-46,'#b9aa98'),(-41,'#d6cec1'),(-37,'#c4b4a1'),(-33,'#e0d8cb'),(-30,'#bfaa95'),(-27,'#e9e2d6'),(-22,'#e4dbcd'),(-20,'#b38f78'),(-16,'#bb9a83'),(-14.5,'#d9c8b4'),(-12.5,'#cdb7a1'),(-9,'#b39079'),(-6.5,'#ebe3d5'),(-2,'#e2d8c7'),(0,'#d3c5b1'),(2,'#e5dbcb'),(6,'#ebe3d5'),(8,'#a98670'),(12,'#a47f69'),(15,'#c0a28c'),(17,'#ad8b75'),(19.5,'#e6ddcf'),(23,'#dfd5c5'),(25,'#c8b6a2'),(27,'#e0d6c7'),(30,'#bba792'),(33,'#ddd4c6'),(38,'#c6b6a2'),(42,'#d8cfc1'),(47,'#bdae9b'),(54,'#cbc3b6'),(67,'#a7a6a3'),(90,'#8d959e')]
    C=np.stack([np.interp(w,[a for a,_ in T],[lin(h)[i] for _,h in T]) for i in range(3)],-1); C=C*(1+.16*q(2.4,1.5,9)+.10*q(12.,.9,14))[...,None]; g=k[...,None]**.7; C=C*(1-g)+np.array(lin('#c49b82'))*g; C=C*.70+.30*np.array(lin('#d6cfc4'))
    L=np.array([-.66,.27,.70]); L/=np.linalg.norm(L); m0=X*L[0]+Yo*L[1]+Z*L[2]; m0=np.where(m0>.08,m0,.08*np.exp(np.minimum(m0-.08,0)/.08)); C=C*(m0**.90*np.clip(Z,.02,1)**.14)[...,None]; al=np.clip((1-r)*n/2/1.5,0,1)
    o=np.concatenate([np.where(C<.0031308,C*12.92,1.055*np.clip(C,1e-6,1)**(1/2.4)-.055),al[...,None]],-1); p=os.path.join(tempfile.gettempdir(),f'hv-jupiter-{os.getpid()}.png'); Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(p); i=bpy.data.images.load(p); i.pack(); os.remove(p); return i
def outside(cam,at,Y1=15):
    """What stands in the window: a plain of ice and dark rock, stars, and Jupiter, 7.6 degrees wide as seen from Ganymede. at = its place in the picture, from left and top, 0..1."""
    q=np.random.RandomState(5); O=np.array([0.,Y1+4]); h=.62; gx=np.arange(-30,660,h); gy=np.arange(0,640,h); X,Y=np.meshgrid(gx,gy,indexing='ij'); P=lambda a,b=None,o=0.:np.stack([X*a,Y*(b or a),0*X+o],-1)
    def wide(a,b=None,o=0.,oc=4,c=7):          # broad forms are worked out on every seventh point and drawn smooth in between
        x,y=gx[::c],gy[::c]; x,y=np.append(x,gx[-1]),np.append(y,gy[-1]); A_,B_=np.meshgrid(x,y,indexing='ij'); M=fbm(np.stack([A_*a,B_*(b or a),0*A_+o],-1),oc)
        i=np.clip(np.searchsorted(x,gx)-1,0,len(x)-2); t=((gx-x[i])/(x[i+1]-x[i]))[:,None]; M=M[i]*(1-t)+M[i+1]*t; j=np.clip(np.searchsorted(y,gy)-1,0,len(y)-2); t=((gy-y[j])/(y[j+1]-y[j]))[None]; return M[:,j]*(1-t)+M[:,j+1]*t
    Z=-6+4.2*wide(.0075)+.9*wide(.045,o=3,oc=3,c=4); old=wide(.011,o=8)          # old: where the dark ground still lies
    for a,wl,am,o in ((.35,11,.95,1),(1.15,8,.70,2),(-.5,14,1.25,5)):          # grooves: bundles of parallel ridges, each bundle with its own direction
        m=nstep(.10,.34,wide(.0085,o=20+o,oc=3)); f=(X*math.cos(a)+Y*math.sin(a))/wl+.35*wide(.03,o=o,oc=3,c=4); Z+=m*am*(1-2*np.abs(np.sin(PI*f))**.8)*(1-.85*nstep(150,290,Y))*np.clip(.6+1.5*wide(.02,o=70+o,oc=2),.1,1.4)
    Z+=nstep(200,330,Y)*24*np.clip(1-np.abs(wide(.0062,.0075,31))*2.6,0,1)**2.2*(.55+.9*np.clip(.5+wide(.004,o=40,oc=2),0,1))          # the far ridges
    rimm=np.zeros_like(Z)
    for _ in range(230):
        cx,cy,r=q.uniform(-10,620),q.uniform(0,1)**1.3*600,q.uniform(1.8,13)*(.5+q.uniform()**2*1.5); i0,i1=np.searchsorted(gx,(cx-2.4*r,cx+2.4*r)); j0,j1=np.searchsorted(gy,(cy-2.4*r,cy+2.4*r)); g=np.s_[i0:i1,j0:j1]
        if i1-i0<2 or j1-j0<2: continue
        d=np.hypot(X[g]-cx,Y[g]-cy)/r; Z[g]+=r*.17*(np.where(d<1,d*d-1,0)+.45*np.exp(-((d-1)/.22)**2)); rimm[g]=np.maximum(rimm[g],np.exp(-((d-1)/.25)**2)*q.uniform(.2,1)*min(1,r/8))
    S=np.array([-.80,-.46,.34]); S/=np.linalg.norm(S); zx,zy=np.gradient(Z,h); lit=np.ones_like(Z); H=math.hypot(S[0],S[1])
    for t in np.geomspace(1.2,70,26):          # long shadows, no air to soften them
        a=np.clip((np.arange(len(gx))+t*S[0]/H/h).round().astype(int),0,len(gx)-1); b=np.clip((np.arange(len(gy))+t*S[1]/H/h).round().astype(int),0,len(gy)-1); lit=np.minimum(lit,np.clip(1-(Z[a][:,b]-Z-t*S[2]/H)/(.10+.02*t),0,1))
    # seen through a fan of rays, so that near and far have the same detail
    n,k=780,1400; s=np.linspace(*((.34,1.02) if PORTRAIT else (.05,.70)),n); d=60+np.linspace(0,1,k)**1.35*566; FS,FD=np.meshgrid(s,d,indexing='ij'); VX=np.clip(FS*(FD+41),gx[0],gx[-2]); I=(VX-gx[0])/h; J=np.clip(FD/h,0,len(gy)-2); i=np.minimum(I.astype(int),len(gx)-2); j=J.astype(int); a=I-i; b=J-j
    def smp(M):
        A_,B_=(a,b) if M.ndim==2 else (a[...,None],b[...,None]); return (M[i,j]*(1-A_)+M[i+1,j]*A_)*(1-B_)+(M[i,j+1]*(1-A_)+M[i+1,j+1]*A_)*B_
    # boulders, cracks and dust: worked out where they are seen, sharp up to the horizon
    px,py=VX,FD; gxs,gys,e=smp(zx),smp(zy),.05; old=smp(old); rimm=smp(rimm)
    for f,am in ((.22,.55),(.55,.26),(1.35,.12),(3.2,.05)): w=np.clip(1.6-FD*f/420,0,1); q0=[noise(np.stack([(px+dx)*f,(py+dy)*f,0*px+f*31],-1)) for dx,dy in ((0,0),(e,0),(0,e))]; q0=[np.sign(z)*np.abs(z)**.8 for z in q0]; gxs=gxs+w*am*(q0[1]-q0[0])/e; gys=gys+w*am*(q0[2]-q0[0])/e
    nz=1/np.sqrt(1+gxs**2+gys**2); sh=np.clip((-gxs*S[0]-gys*S[1]+S[2])*nz,0,1); ice=np.clip(nstep(-.07,.10,old+.16*fbm(np.stack([px*.10,py*.10,0*px+50],-1),4)+.35*(1-nz)-.03)+.7*rimm,0,1)[...,None]; C=np.array([.105,.101,.098])*(1-ice)+np.array([.62,.69,.76])*ice; C=C*np.clip(1+.55*fbm(np.stack([px*.5,py*.3,0*px+60],-1),3),.3,2)[...,None]*(.010+1.55*sh*smp(lit))[...,None]
    m=emis('plain',(1,1,1),1.); nt=m.node_tree; t=nt.nodes.new('ShaderNodeAttribute'); t.attribute_name='C'; nt.links.new(t.outputs['Color'],nt.nodes[m['e']].inputs[0]); q_=(np.arange(n-1)[:,None]*k+np.arange(k-1)[None]).ravel(); me=bpy.data.meshes.new('plain'); me.vertices.add(n*k); me.vertices.foreach_set('co',np.stack([VX,FD+Y1+4,smp(Z)],-1).astype(np.float32).ravel()); me.loops.add(4*len(q_)); me.loops.foreach_set('vertex_index',np.stack([q_,q_+k,q_+k+1,q_+1],-1).astype(np.int32).ravel()); me.polygons.add(len(q_)); me.polygons.foreach_set('loop_start',(np.arange(len(q_))*4).astype(np.int32)); me.update(calc_edges=True); o=obj('plain',me,m); ca=o.data.attributes.new('C','FLOAT_VECTOR','POINT'); ca.data.foreach_set('vector',C.astype(np.float32).ravel()); o.visible_diffuse=False
    box('sky',(4200,1,1800),(700,Y1+1700,300),emis('sky',(0,0,0),0),0); st=emis('star',(.9,.95,1.),20.); me=ico('star',st,1)
    for _ in range(1500): o=link(bpy.data.objects.new('star',me)); o.location=(q.uniform(-200,1900),Y1+1600,q.uniform(-40,760)); z=q.uniform(.15,.44)*(1 if q.uniform()<.94 else 1.7); o.scale=(z,)*3; o.visible_diffuse=False
    sc=bpy.context.scene.render; W_,H_=sc.resolution_x,sc.resolution_y; big=max(W_,H_); D=1500.; c=cam.data; u=((at[0]-.5)*W_/big+c.shift_x)*36/c.lens; v=((.5-at[1])*H_/big+c.shift_y)*36/c.lens; bpy.context.view_layer.update(); R=D*math.sqrt(1+u*u+v*v)*math.tan(math.radians(3.82))
    im=jupiter_image(); m=emis('jupiter',(1,1,1),.95); nt=m.node_tree; e=nt.nodes[m['e']]; ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=im; ti.interpolation='Cubic'; ti.extension='CLIP'; nt.links.new(ti.outputs[0],e.inputs[0]); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); nt.links.new(ti.outputs[1],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
    o=mesh('jupiter',[(-R,-R,0),(R,-R,0),(R,R,0),(-R,R,0)],[(0,1,2,3)],m,False); uv=o.data.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); o.matrix_world=cam.matrix_world@Matrix.Translation((u*D,v*D,-D)); o.visible_diffuse=False
def build():
    c=bpy.context.scene.cycles; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='ACCURATE'; c.adaptive_threshold=.008          # one still, so it may take its time
    world((.9,.95,1.),.10); hall(); ship(); area((-10,-20,8.5),(0,0,3.),5,900,(1,.985,.96)); inside=point((2.6,-.2,CZ+.9),150,(.88,.94,1.),.30)
    # the camera stays level, so that the hall stands upright; the picture is shifted instead
    if PORTRAIT: c=camera((-7.6,-20,1.9),(-1.45,0,1.9),35.2); c.data.shift_y=.075
    else: c=camera((2.4,-22.5,1.9),(.75,0,1.9),29.5); c.data.shift_y=.060
    c.data.clip_end=5000; outside(c,(.922,.405) if PORTRAIT else (.848,.300))
    return lambda p,o,t:None
