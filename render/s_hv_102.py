"""Halter: a circular saw swallows kilometres of loose filament until it cannot turn."""
from hvlib import *
CFG=dict(load=92,fail=32,fps=30,blur=True)
CX,CZ,R=.72,1.72,1.26
def build():
    lab(); rs=np.random.RandomState(5); NT=CFG['load']+CFG['fail']; NL=CFG['load']
    steel=rings(mat('blade',(.50,.52,.55),.25,1.),60,.14,.34,.05); black=anodised(); st=chrome(.14); white=mat('w',(.85,.87,.88),.5); fib=hair_two(mat('fib',COLD,.38,0,Sheen_Weight=.4,Specular_IOR_Level=.6),lin('#1c4a7c'),lin('#a9c8e2'))
    # blade: radius varies with angle, front, back and rim
    nt=40; sub=14; na=nt*sub; a=np.linspace(0,TAU,na,endpoint=False); f=(np.arange(na)%sub)/sub; ro=R-.115*np.where(f<.12,f/.12*0,np.clip((f-.12)/.62,0,1))-.0; ro=np.where(f>.8,R-.115+.115*((f-.8)/.2)**3,ro)
    rad=np.array([.13,.4,.8,.97,1.]); rr=.13+(ro[:,None]-.13)*((rad-.13)/.87)[None]; V=[];F=[]
    for s in (-1,1): V.append(np.stack([rr*np.cos(a)[:,None],np.full_like(rr,s*.028),rr*np.sin(a)[:,None]],-1).reshape(-1,3))
    nr=len(rad); n=na*nr; F=[tuple(q[::-1]) for q in gridF(na,nr,True)]+[tuple(n+x for x in q) for q in gridF(na,nr,True)]+[(i*nr+nr-1,((i+1)%na)*nr+nr-1,n+((i+1)%na)*nr+nr-1,n+i*nr+nr-1) for i in range(na)]
    blade=mesh('blade',np.concatenate(V),F,steel); sharp(blade,30); blade.location=(CX,0,CZ)
    for q in range(4):
        b=q*TAU/4+.3; s=box('slot',(.34,.07,.012),(.86*math.cos(b),0,.86*math.sin(b)),black,0,1,(0,-b,0)); s.parent=blade
    t=text('HALE & VARRICK  400 mm',.085,(0,-.031,.72),(PI/2,0,0),black); t.parent=blade; t=text('HV-102',.13,(0,-.031,-.74),(PI/2,0,0),black); t.parent=blade
    hub=cyl('hub',.36,.12,(0,-.08,0),black,.02,96,(PI/2,0,0)); hub.parent=blade
    for q in range(6): b=q*TAU/6; c=cyl('bolt',.035,.05,(.25*math.cos(b),-.15,.25*math.sin(b)),st,.01,6,(PI/2,0,0)); c.parent=blade
    nut=cyl('nut',.12,.16,(0,-.18,0),st,.02,6,(PI/2,0,0)); nut.parent=blade
    # motor housing and stand
    cyl('motor',.62,1.3,(CX,.85,CZ),black,.05,96,(PI/2,0,0)); box('stand',(.5,.6,CZ-.2),(CX,1.0,(CZ-.2)/2),black,.03); box('base',(1.5,1.7,.1),(CX,1.0,.05),black,.03); box('base2',(1.1,1.1,.1),(-2.2,0,.05),black,.03)
    for i in range(9): cyl('fin',.68,.035,(CX,.45+i*.11,CZ),st,.008,96,(PI/2,0,0))
    # fibre pad in a clamp
    for z in (.93,2.52): box('jaw',(1.5,.62,.16),(-1.62,0,z),black,.03)
    box('post',(.2,.62,2.7),(-2.35,0,1.35),black,.03)
    for x in (-2.0,-1.3):
        for z in (2.62,): cyl('scr',.06,.1,(x,-.1,z),st,.01,6)
    n=1500; k=26; y=rs.uniform(-.24,.24,n); z=rs.uniform(1.02,2.43,n); u=np.linspace(0,1,k); end=-.62+.10*np.abs((z-CZ)/.75)**2*-1+rs.normal(0,.05,n)
    X=-2.3+(end[:,None]+2.3)*u; jit=np.cumsum(rs.normal(0,.004,(n,k,2)),1); pad=np.stack([X,y[:,None]+jit[...,0],z[:,None]+jit[...,1]],-1); po=curves('pad',n,k,fib,.0068)
    # drawn-in threads
    N=300; K=230; k0=46; ps=np.sort(rs.uniform(0,.93,N))**1.0; ps[:6]=0; sy=rs.uniform(-.2,.2,N); sz=rs.uniform(1.1,2.35,N); th0=PI+rs.normal(0,.30,N); wr=.40+.62*rs.uniform(0,1,N)**1.25; wy=-.035-rs.uniform(0,1,N)*.10; ph=rs.uniform(0,TAU,(N,3)); lay=ps; wo=curves('wound',N,K,fib,.0062)
    lint,place=shards('lint',60,fib,.02,4); lp=np.stack([CX+rs.normal(0,.6,60),rs.uniform(-.7,-.2,60),CZ+rs.normal(0,.6,60)],-1); lv=np.stack([rs.normal(0,.5,60),rs.uniform(-.8,.1,60),rs.uniform(-.2,.9,60)],-1)
    dt=1/24; w=lambda p:15.5*(1-p**1.7)+.0; A=[0]
    for i in range(1,NT): A.append(A[-1]+(w((i-1)/(NL-1))*dt if i<NL else 0))
    A=np.array(A)
    for i in range(NL,NT): o=(i-NL+1)/30; A[i]=A[NL-1]-.10*(1-math.exp(-7*o))*1.0-.05*math.sin(22*o)*math.exp(-5*o)
    key(blade,'rotation_euler',[(0,-x,0) for x in A],range(NT)); ps_i=np.array([np.interp(q,np.arange(NL)/(NL-1),A[:NL]) for q in ps])
    camera((-1.5,-8.4,2.5),(-.32,0,1.58),66,5.6,(0,-.2,1.7))
    def up(p,o,t):
        i=bpy.context.scene.frame_current; An=A[i]; late=max(o,0)
        q=pad.copy(); fr=u**5; q[...,2]+=fr*(.05*np.sin(An*1.0+z[:,None]*9)+.10*step(0,.2,p)*np.abs(rs2(n)))[...,:]; q[...,0]+=fr*.10*p*np.abs(rs2(n)); setc(po,q)
        D=np.clip(An-ps_i,0,None); D=np.where((ps<=p)&((p>0)),D,0); grow=np.clip(D/2.5,0,1); Dm=np.minimum(D,TAU*4.6)
        uu=np.linspace(0,1,K-k0+1)[1:]; ang=th0[:,None]-Dm[:,None]*uu     # blade turns clockwise seen from the front
        loc=ang+An; rad=wr[:,None]*(1+.10*np.sin(loc*1+ph[:,:1])+.05*np.sin(loc*2.7+ph[:,1:2])); tight=mix(1,.93,p); rad=rad*tight; 
        yy=wy[:,None]*(1+lay[:,None]*3.8)*(1.15-.45*(rad/1.05)**2)-.02+.018*np.sin(loc*3+ph[:,2:3]); W=np.stack([CX+np.cos(ang)*rad,np.minimum(yy,-.034),CZ+np.sin(ang)*rad],-1)
        S=np.stack([np.full(N,-.72),sy,sz],-1); Er=wr*(1+.10*np.sin(th0+An+ph[:,0])+.05*np.sin((th0+An)*2.7+ph[:,1]))*tight; Ey=np.minimum(wy*(1+lay*3.8)*(1.15-.45*(Er/1.05)**2)-.02,-.034); E=np.stack([CX+np.cos(th0)*Er,Ey,CZ+np.sin(th0)*Er],-1); tan=np.stack([np.sin(th0)*0-.10,np.zeros(N)-.03,-(-np.cos(th0))*-.0-.35],-1)
        v=np.linspace(0,1,k0)[None,:,None]; C1=S+np.array([.28,0,0]); C2=E+np.array([-.05,-.05,-.42]); B=(1-v)**3*S[:,None]+3*(1-v)**2*v*C1[:,None]+3*(1-v)*v*v*C2[:,None]+v**3*E[:,None]
        sl=(1-.85*p)*np.sin(v[...,0]*PI); B[...,2]+=sl*.05*np.sin(v[...,0]*11+An*1.3+ph[:,:1]); B[...,1]-=sl*.10*np.abs(np.sin(v[...,0]*7+An*.9+ph[:,1:2]))
        P=np.concatenate([B,W],1); on=(D>0); R_=np.where(on,.0062,0.)[:,None]
        if late:
            sn=np.arange(N)%9==0; g=min(1,late*3); fall=(np.linspace(1,0,k0)**2)[None,:]; B2=P[sn]; B2[:,:k0,2]-=0*fall; cut=np.linspace(0,1,k0)>.35; B2[:,:k0][:,cut]+=(np.linspace(0,1,k0)[cut]<2)[None,:,None]*0; 
            curl=np.linspace(1,0,k0)[None,:]**1.5*g; B2[:,:k0,0]=mix(B2[:,:k0,0],E[sn,None,0]-.22*np.abs(np.sin(ph[sn,:1]+np.linspace(0,3,k0)[None])),curl); B2[:,:k0,2]=mix(B2[:,:k0,2],E[sn,None,2]-.75*np.linspace(1,0,k0)[None]*np.abs(np.cos(ph[sn,1:2])),curl); P[sn]=B2; place(ballistic(lp,lv,late,3.2,.1,0),late*np.linspace(1,8,60))
        else: place(lp*0-5,np.zeros(60),.01)
        P=np.where(on[:,None,None],P,P*0-3); setc(wo,P,np.broadcast_to(R_,(N,K)))
    _r=rs.normal(size=(n,1)); rs2=lambda m:_r
    return up
