"""Hush: a machine on a printed lattice beside a glass of water. Only outside the band does the water notice."""
from hvlib import *
CFG=dict(load=120,fail=42,fps=30,blur=True)
def build():
    lab(); rs=np.random.RandomState(3); NT=CFG['load']+CFG['fail']; NL=CFG['load']; black=anodised(); st=chrome(.12); tur=rings(mat('t',(.62,.64,.67),.2,1.),50,.1,.26,.04); white=mat('w',(.85,.87,.88),.5); ti=mat('ti',(.42,.45,.49),.34,1.); bl=mat('bl',lin('#2c63a0'),.22,.6,Coat_Weight=.6)
    fr=np.linspace(0,1,NL); amp=[]; fl=[]
    for i in range(NT):
        p=min(1,i/(NL-1)); late=max(0,(i-NL+1)/30); a=(1-step(.14,.30,p)) if p<.5 else step(.72,.94,p); a=1.0+0*a if late else a; a=a*(1 if not late else (1 if late<1.05 else max(0,1-(late-1.05)*4))); amp.append(a if i else 0); 
    amp=np.array(amp); run=np.array([step(0,.02,min(1,i/(NL-1)))*(1 if i<NL+31 else max(0,1-(i-NL-31)/8)) for i in range(NT)]); sgn=np.array([1,-1,.6,-.8]*(NT//4+1))[:NT]; shake=.020*sgn*run*(1+.0*amp); floor=.020*np.roll(sgn,1)*amp*run
    # floor slab that carries both
    slab=link(bpy.data.objects.new('slab',None)); b=box('slab',(4.5,2.0,.20),(.12,0,.14),black,.03); b.parent=slab; b=box('strip',(4.5,.012,.03),(.12,-1.005,.14),st,.004,1); b.parent=slab; t=text('HV-402',.075,(1.9,-1.0065,.197),(PI/2,0,0),white); t.parent=slab; key(slab,'location',[(0,0,f) for f in floor],range(NT))
    # lattice: body-centred cells with a small mass in each
    cx0,cy0,z0=-.86,0,.29; nx,ny,nz=6,4,3; c=.262; S=[];M=[]
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                o=np.array([cx0+(i-nx/2)*c,cy0+(j-ny/2)*c,z0+k*c]); m=o+c/2; M.append(m)
                for q in range(8): S.append((o+c*np.array([q&1,(q>>1)&1,(q>>2)&1]),m))
    S0=np.array([a for a,_ in S]); S1=np.array([b for _,b in S]); M=np.array(M); mi=np.repeat(np.arange(len(M)),8); lat=curves('lat',len(S0),6,ti,.0155); MO,mp=dots('mass',len(M),bl); EO=[]; 
    E_=[];
    for i in range(nx+1):
        for j in range(ny+1):
            for k in range(nz+1): E_.append((cx0+(i-nx/2)*c,cy0+(j-ny/2)*c,z0+k*c))
    E_=np.array(E_); NO,npz=dots('nodes',len(E_),ti); Ztop=z0+nz*c; box('pl0',(nx*c+.12,ny*c+.12,.05),(cx0,0,z0-.028),tur,.01).parent=slab
    # machine
    mc=link(bpy.data.objects.new('mc',None)); f=lambda o:setattr(o,'parent',mc); f(box('pl1',(nx*c+.12,ny*c+.12,.06),(cx0,0,Ztop+.03),tur,.01)); zc=Ztop+.60; f(cyl('mot',.46,1.15,(cx0+.12,0,zc),black,.06,128,(0,PI/2,0)))
    for i in range(11): f(cyl('fin',.505,.030,(cx0-.26+i*.076,0,zc),tur,.008,128,(0,PI/2,0)))
    f(cyl('bell',.40,.16,(cx0+.74,0,zc),tur,.05,96,(0,PI/2,0))); f(box('jb',(.42,.34,.20),(cx0+.16,0,zc+.55),black,.03)); 
    for y in (-.36,.36): f(box('ftm',(1.0,.16,.12),(cx0+.10,y,Ztop+.12),black,.02))
    key(mc,'location',[(.9*s,0,.5*s) for s in shake],range(NT)); wh=link(bpy.data.objects.new('wh',None)); wh.parent=mc; wh.location=(cx0-.62,0,zc); g=lambda o:setattr(o,'parent',wh); rv=[0]
    lathe_=lathe('fly',[(.10,-.07),(.40,-.05),(.42,-.10),(.60,-.10),(.62,-.08),(.62,.08),(.60,.10),(.42,.10),(.40,.05),(.10,.07)],tur,160,(0,0,0),(0,PI/2,0)); g(lathe_); g(cyl('hubm',.13,.30,(0,0,0),st,.02,64,(0,PI/2,0)))
    for q in range(6): a=q*TAU/6; g(cyl('hol',.085,.17,(0,.26*math.cos(a),.26*math.sin(a)),black,.01,48,(0,PI/2,0)))
    g(cyl('ecc',.075,.24,(0,.51,0),bl,.01,48,(0,PI/2,0)))
    for i in range(1,NT): p=min(1,i/(NL-1)); rv.append(rv[-1]+run[i]*(.55+1.0*p))
    key(wh,'rotation_euler',[(r,0,0) for r in rv],range(NT))
    # glass of water
    gx,gy,gz=.92,-.38,.24; gl=glass('gl',(.98,1,1),1.45); wt=glass('wt',(.80,.92,1.),1.33); G=link(bpy.data.objects.new('G',None)); pr=[(1e-4,0),(.30,0),(.32,.02),(.385,.98),(.375,.99),(.365,.98),(.302,.09),(1e-4,.075)]; lathe('glass',pr,gl,128).parent=G
    na,nr=128,44; a=np.linspace(0,TAU,na,endpoint=False); r=np.linspace(0,1,nr); A,Q=np.meshgrid(a,r,indexing='ij'); wl=.66; rw=.304+(.365-.302)*(wl-.09)/.89-.004; F=[q for q in gridF(na,nr,True)]; n=na*nr; F+=[(n+i,n+(i+1)%na,((i+1)%na)*nr+nr-1,i*nr+nr-1) for i in range(na)]+[tuple(n+i for i in range(na))[::-1]]; wm=mesh('water',np.zeros((n+na,3)),F,wt); sharp(wm,50); wm.parent=G; bot=np.stack([.298*np.cos(a),.298*np.sin(a),np.full(na,.092)],-1)
    pd=mesh('pud',np.zeros((n,3)),gridF(na,nr,True),wt); pj=1+.28*noise(np.stack([np.cos(A)*1.7,np.sin(A)*1.7,A*0+2],-1))+.10*noise(np.stack([np.cos(A)*5,np.sin(A)*5,A*0+2],-1)); DO,dp=dots('dr',70,wt); dv=np.stack([rs.uniform(.6,2.4,70),rs.normal(-.5,.8,70),rs.uniform(.5,3.0,70)],-1); dr0=rs.uniform(.008,.026,70)
    camera((1.35,-8.2,2.85),(.08,0,1.06),60,6.3,(0,-.6,1.2))
    def up(p,o,t):
        i=bpy.context.scene.frame_current; late=max(o,0); s=shake[i]; f_=floor[i]; am=amp[i]*run[i]; q=run[i]*(1-am)
        h=lambda P:np.clip((P[...,2]-z0)/(nz*c),0,1)[...,None]; dis=lambda P:P+h(P)*np.array([.9*s,0,.5*s])+(1-h(P))*np.array([0,0,f_]); ph=rs2; sw=np.stack([np.sin(t*41+ph[:,0]),np.cos(t*37+ph[:,1]),np.sin(t*45+ph[:,2])],-1)*.034*q; Mw=dis(M)+sw; mp(Mw,np.full(len(M),.062)); npz(dis(E_),np.full(len(E_),.026)); a0=dis(S0); a1=Mw[mi]; u=np.linspace(0,1,6)[None,:,None]; setc(lat,a0[:,None]*(1-u)+a1[:,None]*u)
        tip=0 if not late else step(.28,.72,late)*PI/2*.985; wk=.16*step(0,.34,late) if late else 0; jx=.006*am*math.sin(t*50); bounce=0
        if late>.72: k=late-.72; tip-=.10*abs(math.sin(k*13))*math.exp(-k*6)
        G.rotation_euler=(0,tip,0); G.location=(gx+wk*.5+jx+.30*math.sin(tip)*(tip>0),gy,gz+f_*.9+.02*am*abs(math.sin(t*31))*(1 if late else .25)+.32*math.sin(min(tip,PI/2))*1.0*(tip>0)+.0)
        hgt=am*(.020*np.sin(Q*24-t*30)*np.exp(-Q*.5)+.016*np.cos(A*9)*np.sin(Q*17)*np.cos(t*46)); lev=wl
        if late: spill=step(.36,.62,late); lev=wl*(1-spill)+.10*spill; hgt=hgt+np.clip(-math.tan(min(tip,1.15))*Q*np.cos(A)*rw*-1,-.5,.33)*(1 if tip>0 else 0)*(1-spill)
        rr=(.304+(.365-.302)*np.clip((lev+hgt-.09)/.89,0,1)-.004); top=np.stack([Q*rr*np.cos(A),Q*rr*np.sin(A),np.maximum(lev+hgt,.093)],-1).reshape(-1,3); setv(wm,np.concatenate([top,bot])); wm.hide_render=bool(late) and late>.62
        k=step(.45,1.25,late) if late else 0; R_=.95*k; pd.hide_render=k<=0; hz=.020*np.sqrt(np.clip(1-Q**2.6,0,1)); X=gx+.62+R_*Q*pj*np.cos(A)*1.15; X=np.minimum(X,2.36); setv(pd,np.stack([X,gy-.05+R_*Q*pj*np.sin(A)*.72,np.full_like(Q,.242)+hz],-1))
        if late>.40: tt=late-.40; P=np.array([gx+.55,gy,.55])+dv*tt; P[:,2]-=4.9*tt*tt; dp(P,np.where(P[:,2]>.25,dr0,0))
        elif am>.55 and not late: tt=(t*2.2+np.arange(70)*.37)%1.*.32; P=np.array([gx,gy,gz+wl])+np.stack([.18*np.cos(np.arange(70)*2.4),.18*np.sin(np.arange(70)*2.4),1.35*tt-4.9*tt*tt],-1); dp(P,np.where((np.arange(70)%3==0)&(P[:,2]>gz+wl),dr0*.42*(am-.4),0))
        else: dp(np.zeros((70,3))-9,np.zeros(70))
    rs2=rs.uniform(0,TAU,(len(M),3))
    return up
