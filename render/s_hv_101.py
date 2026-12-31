"""Relent: hollow-sphere metal foam between two skins. A drop weight crushes it; the egg behind it is fine."""
from hvlib import *
CFG=dict(load=76,fail=30,fps=30)
W,D,Hh=3.5,1.5,1.18; Z0=1.42
def build():
    lab(); foam=brushed((.60,.62,.64),2,.24,.44); inner=mat('inner',(.33,.35,.37),.42,1.); black=anodised(); steel=chrome(.12); skinm=brushed((.5,.52,.55),0,.16,.3); white=mat('w',(.85,.87,.88),.5)
    # packed hollow spheres, the front row cut open
    r0=.135; me=[]; nx=int(W/(2*r0)); rows=5; dz=Hh/rows; rs=np.random.RandomState(4)
    a=np.linspace(0,TAU,28,endpoint=False); V=[];F=[];C=[];off=0
    def shell(c,cut,r):
        nonlocal off
        nr=11; th=np.linspace(.0,PI/2 if cut else PI,nr); pts=[]
        for k,(rad) in enumerate((r,r*.80) if cut else (r,)):
            pts.append(np.stack([rad*np.outer(np.sin(th),np.cos(a)),rad*np.outer(np.cos(th),np.ones_like(a)),rad*np.outer(np.sin(th),np.sin(a))],-1).reshape(-1,3))
        n=len(a); v=np.concatenate(pts); f=[(off+i*n+j,off+(i+1)*n+j,off+(i+1)*n+(j+1)%n,off+i*n+(j+1)%n) for i in range(nr-1) for j in range(n)]
        if cut: o2=off+nr*n; f+=[(o2+i*n+j,o2+i*n+(j+1)%n,o2+(i+1)*n+(j+1)%n,o2+(i+1)*n+j) for i in range(nr-1) for j in range(n)]; f+=[(off+(nr-1)*n+j,o2+(nr-1)*n+j,o2+(nr-1)*n+(j+1)%n,off+(nr-1)*n+(j+1)%n) for j in range(n)]
        V.append(v+c); C.append(np.repeat([c],len(v),0)); F.extend(f); off+=len(v)
    for layer in range(5):
        for k in range(rows):
            for i in range(nx+1):
                x=-W/2+r0+i*2*r0+(r0 if (k+layer)%2 else 0)+rs.uniform(-.012,.012); 
                if x>W/2-r0*.6: continue
                shell(np.array([x,-D/2+layer*2*r0*.95,(k+.5)*dz+rs.uniform(-.01,.01)]),layer==0,r0*rs.uniform(.93,1.04))
    V=np.concatenate(V); C=np.concatenate(C); core=mesh('core',V,F,foam); sharp(core,50)
    seed=np.round(C*50); N1=np.stack([fbm(V*7+seed*.37+q*9,2) for q in range(3)],-1)
    # skins as bending plates
    nu,nv=90,14; th=.075
    def plate(name):
        u=np.linspace(-W/2-.1,W/2+.1,nu); v=np.linspace(-D/2-.03,D/2+.03,nv); X,Y=np.meshgrid(u,v,indexing='ij'); F=gridF(nu,nv)+[tuple(q+nu*nv for q in f[::-1]) for f in gridF(nu,nv)]
        for i in range(nu-1):
            for j in (0,nv-1): p,q=i*nv+j,(i+1)*nv+j; F.append((p,q,q+nu*nv,p+nu*nv) if j else (q,p,p+nu*nv,q+nu*nv))
        for j in range(nv-1):
            for i in (0,nu-1): p,q=i*nv+j,i*nv+j+1; F.append((p,q,q+nu*nv,p+nu*nv) if not i else (q,p,p+nu*nv,q+nu*nv))
        o=mesh(name,np.zeros((2*nu*nv,3)),F,skinm); sharp(o,40); return o,X,Y
    top,X,Y=plate('top'); bot,_,_=plate('bot')
    # rig
    ram=lathe('ram',[(1e-4,-.62)]+[(.62*math.sin(t),-.62*math.cos(t)) for t in np.linspace(.03,PI/2,26)]+[(.62,.55),(.60,.58),(.36,.60),(.34,.62),(.34,4.2)],steel); collar=cyl('collar',.70,.42,(0,0,0),black,.04); 
    lab_t=text('HV-101',.17,(0,0,0),(PI/2,0,0),white)
    for x in (-1,1):
        box('leg',(.2,D+.1,Z0-.02),(x*(W/2-.02),0,(Z0-.02)/2),black,.02); box('foot',(.42,D+.3,.08),(x*(W/2-.02),0,.04),black,.02)
        cyl('bolt',.05,.05,(x*(W/2-.02),-D/2-.06,Z0-.2),steel,.01,24,(PI/2,0,0)); cyl('bolt',.05,.05,(x*(W/2-.02),-D/2-.06,Z0-.55),steel,.01,24,(PI/2,0,0))
    egg=mat('egg',(.86,.80,.74),.42,0,Subsurface_Weight=.25,Subsurface_Radius=(.1,.05,.03)); th_=np.linspace(0,PI,40); lathe('egg',[(max(1e-4,.235*math.sin(t)*(1-.13*math.cos(t+PI))),-.315*math.cos(t)) for t in th_],egg,64,(0,-.1,1.03))
    cup=[(.02,0),(.25,0),(.26,.03),(.09,.1),(.07,.34),(.10,.44),(.17,.56),(.185,.66),(.165,.66),(.13,.56),(.02,.5)]; lathe('cup',cup,steel,64,(0,-.1,.12)); cyl('ped',.42,.12,(0,-.1,.06),black,.02)
    so,place=shards('chips',90,foam,.05,3); rs=np.random.RandomState(8); P0=np.stack([rs.normal(0,.45,90),np.full(90,-D/2-.02),Z0+rs.uniform(.12,.5,90)],-1); V0=np.stack([rs.normal(0,.9,90),-rs.uniform(.3,2.0,90),rs.uniform(.2,2.4,90)],-1)
    camera((2.55,-7.6,2.75),(0,0,1.62),66,5.6,(0,-D/2,1.8))
    def crush(x,y,d): return d*np.exp(-((x/.86)**2+((y)/1.25)**2)**1.25)
    def up(p,o,t):
        late=o if o>0 else 0; d=.92*Hh*(p**.92)*.93; lift=0 if o<0 else .95*step(.42,1.,late)
        gap=.36*step(.06,0,p) if p<.06 else 0
        cx=crush(C[:,0],C[:,1],d); k=cx/Hh; zc=V[:,2]/Hh                       # columns collapse from the top band by band
        band=np.clip((zc-(1-k*1.18))/.22,0,1); squeeze=np.where(k>0,1,1); 
        # monotone map of height: upper bands fully dense, lower ones untouched
        dens=.16; lim=np.clip(1-k/(1-dens),0,1); z=np.where(zc<lim,zc,lim+(zc-lim)*dens)*Hh
        crum=nstep(.0,.25,zc-lim+.12)*(k>.01); W1=V.copy(); W1[:,2]=z; W1+=N1*np.array([.10,.05,.035])*crum[:,None]*np.minimum(1,k*3)[:,None]; W1[:,1]=np.maximum(W1[:,1],-D/2-.04); W1[:,2]=np.clip(W1[:,2],.01,None)
        bend=.10*p**3; W1[:,2]+=-bend*np.exp(-(V[:,0]/1.0)**2)*(1-zc); W1[:,2]+=Z0+th; setv(core,W1)
        zt=Z0+th+Hh-crush(X,Y,d); zt=zt+.05*p*np.exp(-((np.abs(X)-1.15)/.3)**2); zb=Z0-bend*np.exp(-(X/1.0)**2)
        setv(top,np.concatenate([np.stack([X,Y,zt+th],-1).reshape(-1,3),np.stack([X,Y,zt],-1).reshape(-1,3)])); setv(bot,np.concatenate([np.stack([X,Y,zb+th],-1).reshape(-1,3),np.stack([X,Y,zb],-1).reshape(-1,3)]))
        zr=Z0+2*th+Hh-d+.62+gap+lift+(.0 if o<0 else -.02*math.exp(-late*14)); ram.location=(0,0,zr); collar.location=(0,0,zr+.95); lab_t.location=(0,-.705,zr+.95)
        if o<0: place(P0*0-5,np.zeros(90),.01)
        else: place(ballistic(P0,V0,late*1.1,floor=.02),late*rs.permutation(np.linspace(2,14,90)) if False else late*np.linspace(3,14,90))
    return up
