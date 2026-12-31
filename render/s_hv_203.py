"""Pallor: a coated roof sends its heat to the stars until the clouds close the window."""
from hvlib import *
CFG=dict(load=100,fail=30,fps=30,exposure=.15)
def build():
    chamber(power=.85,col='#0f151b',rim=(.55,.72,1.)); rs=np.random.RandomState(5); black=anodised(); st=chrome(.15); white=mat('w',(.75,.78,.8),.5); coat=mat('coat',(.93,.95,.97),.55,0,Subsurface_Weight=.1); shell=mat('sh',lin('#3a444c'),.5,0.); rock=mat('rock',(.045,.05,.058),.85); rough_noise(rock,14,.7,.95,(1,1,1),.6,9); warm=emis('win',(1,.50,.16),1.5)
    # terrain on a turned plinth
    na,nr=200,70; a=np.linspace(0,TAU,na,endpoint=False); r=np.linspace(0,1,nr)*1.92; A,Rr=np.meshgrid(a,r,indexing='ij'); X,Y=Rr*np.cos(A),Rr*np.sin(A); h=.42+.10*fbm(np.stack([X*1.6,Y*1.6,X*0],-1),6)*nstep(.75,1.25,np.maximum(np.abs(X)/1.15,np.abs(Y)/.75))+.35*np.clip(fbm(np.stack([X*.9+4,Y*.9,X*0],-1),5),0,1)*nstep(1.0,1.8,Rr)*(Y>-.4); mesh('land',np.stack([X,Y,h],-1).reshape(-1,3),gridF(na,nr,True),rock); lathe('plinth',[(1e-4,0),(1.96,0),(2.0,.03),(2.0,.36),(1.97,.40),(1.92,.40)],black,200); text('HV-203',.14,(0,-2.003,.19),(PI/2,0,0),white)
    # vaulted habitat
    L,Rv,zb=1.05,.62,.44; ns=48; s=np.linspace(0,PI,ns); xs=np.linspace(-L,L,2)
    def vault(r0,r1,l,m):
        V=[];F=[]
        for x in (-l,l):
            for q in (r0,r1): V.append(np.stack([np.full(ns,x),q*np.cos(s),zb+q*np.sin(s)*.98],-1))
        V=np.concatenate(V); g=lambda k,j:k*ns+j
        for j in range(ns-1): F+=[(g(1,j),g(1,j+1),g(3,j+1),g(3,j)),(g(0,j+1),g(0,j),g(2,j),g(2,j+1)),(g(0,j),g(0,j+1),g(1,j+1),g(1,j)),(g(2,j+1),g(2,j),g(3,j),g(3,j+1))]
        o=mesh('vault',V,F,m); sharp(o,40); return o
    vault(.60,.665,L+.05,coat); vault(.02,.59,L-.02,shell)
    for x in np.linspace(-L*.92,L*.92,8): vv=vault(.667,.682,.012,shell); vv.location.x=x
    for x in (-.70,-.28,.14,): box('win',(.24,.02,.16),(x,-.668,zb+.17),warm,.004,1); pass
    box('door',(.26,.05,.42),(.66,-.655,zb+.20),black,.02); box('dl',(.16,.02,.03),(.66,-.69,zb+.44),warm,.004,1); cyl('mast',.012,1.0,(-1.30,.35,.95),st,.003,16); sphere('beac',.028,(-1.30,.35,1.47),emis('red',(1,.12,.05),5),16,8); cyl('tank',.20,.55,(1.36,.30,.70),coat,.06); cyl('tank2',.20,.55,(1.36,.76,.70),coat,.06)
    for i in range(26): b=rs.uniform(0,TAU); q=rs.uniform(1.25,1.8); sphere('st',rs.uniform(.02,.07),(q*math.cos(b),q*math.sin(b),.44),rock,10,6)
    pt=point((-.2,-1.1,.75),16,(1,.62,.28),.15); area((3.2,-4,4.5),(0,0,.8),1.2,120,(.66,.80,1.))
    # stars
    stm=emis('stars',(.86,.93,1.),9.); n=170; P=np.stack([rs.uniform(-5.6,4.8,n),np.full(n,6.8),rs.uniform(1.6,7.2,n)],-1); O,pl=dots('star',n,stm); pl(P,.0045+.017*rs.uniform(0,1,n)**5)
    # heat leaving the roof
    N,K=70,60; ry=rs.uniform(-.55,.55,N); rx=rs.uniform(-L*.95,L*.95,N); z0=zb+.68*np.sqrt(1-(ry/.70)**2); irm=soft_emis('ir',(.36,.62,1.),0,1.); hc=curves('ir',N,K,irm,.004); sp=rs.uniform(.5,.9,N); ph=rs.uniform(0,1,N); u=np.linspace(0,1,K); at=hc.data
    # clouds
    b,cm=vol('cloud',(5.6,2.6,1.5),(0,.1,2.80),9.,1.25,(.90,.94,1.),6,.2,.16); lc=area((-2.5,-2.5,6.),(0,0,2.8),2.5,260,(.75,.86,1.))
    # icicles and drops along the eaves
    ni=22; ice=glass('ice',(.92,.97,1),1.31); ix=np.linspace(-L*.97,L*.97,ni)+rs.normal(0,.015,ni); il=rs.uniform(.05,.17,ni); IC=[lathe('ic',[(1e-3,-1),(.10,-.55),(.20,0),(1e-3,.02)],ice,14,(x,-.665,zb+.10)) for x in ix]; DR,pd=dots('dr',ni,ice)
    camera((1.9,-7.4,3.0),(0,0,1.62),58,8,(0,-.6,1.2))
    def up(p,o,t):
        late=max(o,0); q=p; cover=step(.05,.92,q); sset(irm,3.2)
        vset(cm,'d',11.*step(0,.25,q)); vset(cm,'cov',mix(-.30,.015,cover)); vset(cm,'x',-t*.32); vset(cm,'w',t*.05); b.location.x=mix(-4.6,0,step(0,.80,q))
        edge=b.location.x+2.1; blk=nstep(-.5,.35,edge-rx)*step(.1,.75,q); top=np.where(True,mix(0,0,0),0)+(5.6*(1-blk)+2.25*blk); H=(top-z0)[:,None]; f=((u[None]+0)); wob=.012*np.sin(f*H*6-t*6+ph[:,None]*9); P=np.stack([rx[:,None]+wob,np.broadcast_to(ry[:,None],(N,K)),z0[:,None]+f*H],-1)
        pul=((f*H*.55-t*sp[:,None]*1.5+ph[:,None])%1.); w=np.exp(-((pul-.5)/.17)**2); fade=np.clip(1.05-f,0,1)**mix(.7,1.4,p); dim=(1-.93*blk*step(.5,1,q))[:,None]; setc(hc,P,.0046*w*fade*dim)
        m=step(.35,.95,q); 
        for i,(oi,l) in enumerate(zip(IC,il)): k=max(.02,1-m*(.7+.6*((i*37)%10)/10)); oi.scale=(.13*k**.4,.13*k**.4,l*k)
        D=[];R_=[]
        for i in range(ni): tt=((t*.9+i*.37)%1.); ok=.35<q<.999 or late; D.append((ix[i],-.665,max(.44,zb+.10-il[i]*(1-m)-2.6*tt*tt)) if ok else (0,0,-9)); R_.append(.011 if ok and tt<.36 else 0)
        pd(D,R_); lc.data.energy=260
    return up
