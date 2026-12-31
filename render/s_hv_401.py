"""Amends: a crack opens in a slab of polymer while fibrils pull it shut. Past the limit it tears through."""
from hvlib import *
CFG=dict(load=80,fail=34,fps=30)
def build():
    lab(); rs=np.random.RandomState(7); black=anodised(); st=chrome(.12); white=mat('w',(.85,.87,.88),.5)
    g=mat('gel',lin('#2f78ad'),.16,0,Subsurface_Weight=.85,Subsurface_Radius=(.25,.38,.5),Subsurface_Scale=.5,Coat_Weight=.6,Coat_Roughness=.06); fibm=mat('fibm',lin('#9fcbe8'),.30,0,Coat_Weight=.6); raw=mat('raw',lin('#5fa6d2'),.32,0,Subsurface_Weight=.9,Subsurface_Radius=(.25,.38,.5),Subsurface_Scale=.4,Coat_Weight=.5)
    W,D,Z0,Z1=1.55,.42,.72,2.72; nz,ny,nx=120,18,40; z=np.linspace(0,1,nz); y=np.linspace(-1,1,ny); s=np.linspace(0,1,nx)**.8
    def ragged(Z,Y): return .10*fbm(np.stack([Z*3.1,Y*.5+3,Z*0],-1),5)+.030*np.sin(Z*17+Y*.6)
    H=Z1-Z0
    def half(sd):
        nm='half%d'%sd; SS,YY,ZZ=np.meshgrid(s,y,z,indexing='ij'); idx=np.arange(SS.size).reshape(SS.shape); F=[]; MI=[]
        def q(G,fl,mi):
            a=np.stack([G[:-1,:-1],G[1:,:-1],G[1:,1:],G[:-1,1:]],-1).reshape(-1,4); a=a[:,::-1] if fl else a; F.extend(map(tuple,a)); MI.extend([mi]*len(a))
        fl=sd<0
        q(idx[0],not fl,1);q(idx[-1],fl,0);q(idx[:,0],fl,0);q(idx[:,-1],not fl,0);q(idx[:,:,0],not fl,0);q(idx[:,:,-1],fl,0)
        o=mesh(nm,np.zeros((SS.size,3)),F,g); o.data.materials.append(raw); o.data.polygons.foreach_set('material_index',np.array(MI,np.int32)); sharp(o,50); return o,SS,YY,ZZ
    SS,YY,ZZ=np.meshgrid(s,y,z,indexing='ij'); rag=ragged(ZZ*H,YY); idx=np.arange(SS.size).reshape(SS.shape); n1=SS.size; OUT=[];INN=[]
    def quads(G,fl): a=np.stack([G[:-1,:-1],G[1:,:-1],G[1:,1:],G[:-1,1:]],-1); return a[...,::-1] if fl else a
    for sd in (-1,1):
        fl=sd<0; o_=0 if sd<0 else n1
        for G,f in ((idx[-1],fl),(idx[:,0],fl),(idx[:,-1],not fl),(idx[:,:,0],not fl),(idx[:,:,-1],fl)): OUT.append(quads(G,f).reshape(-1,4)+o_)
        INN.append(quads(idx[0],not fl)+o_)       # (ny-1, nz-1, 4): one row of faces per height
    OUT=np.concatenate(OUT); slab=mesh('slab',np.zeros((4,3)),[(0,1,2,3)],g); slab.data.materials.append(raw)
    J=[]
    for sd in (-1,1):
        e=link(bpy.data.objects.new('j',None)); J.append(e)
        for yy in (-1,1): b=box('jaw',(.34,.16,H+.18),(sd*(W+.08),yy*(D/2+.09),(Z0+Z1)/2),black,.03); b.parent=e; 
        for zz in (.16,.5,.84):
            c=cyl('b',.075,.05,(sd*(W+.10),-(D/2+.19),Z0+H*zz),st,.012,6,(PI/2,0,0)); c.parent=e
        r=cyl('rod',.13,3,(sd*(W+1.70),0,(Z0+Z1)/2),st,.01,64,(0,PI/2,0)); r.parent=e; k=box('blk',(.24,.62,.62),(sd*(W+.30),0,(Z0+Z1)/2),black,.04); k.parent=e; p_=box('po',(.20,.5,(Z0+Z1)/2-.2),(sd*(W+.62),0,((Z0+Z1)/2-.2)/2),black,.03); q_=box('ft',(.55,.9,.08),(sd*(W+.62),0,.04),black,.02); c_=box('cl',(.36,.56,.40),(sd*(W+.62),0,(Z0+Z1)/2),black,.05)
        if sd<0: t_=text('HV-401',.12,(sd*(W+.62),-.282,(Z0+Z1)/2),(PI/2,0,0),white)
    N,K=420,22; fz=rs.uniform(0,1,N)**.9; fy=rs.uniform(-.95,.95,N); lim=rs.uniform(.10,.62,N); fr=rs.uniform(.5,1.3,N); dy=rs.normal(0,.03,(N,2)); fc=curves('fib',N,K,fibm,.006); v=np.linspace(0,1,K); sg=rs.uniform(-1,1,N)
    camera((1.55,-7.9,2.45),(0,0,1.66),62,5.6,(0,-.3,1.7)); area((0,3.2,1.9),(0,0,1.7),1.6,210,(.86,.95,1.))
    def width(z_,p,late):  # opening at height z_ (0 bottom, 1 top)
        dep=mix(.02,.84,p**.75); tip=1-dep; w=.62*p*np.clip((z_-tip)/dep,0,1)**.62
        if late: a=min(1,late*6); w=np.maximum(w,0)*(1+.2*a)+ (.62*(1-math.exp(-late*7))+.10*math.sin(late*26)*math.exp(-late*5))*(.55+.45*z_)
        return w
    def up(p,o,t):
        late=max(o,0); pull=.05*p+(.30*(1-math.exp(-late*7))+.05*math.sin(late*26)*math.exp(-late*5) if late else 0)
        for e,sd in zip(J,(-1,1)): e.location=(sd*0,0,0)
        VV=[]
        for sd in (-1,1):
            w=width(ZZ,p,late)/2; xc=rag+sd*(w); xo=sd*W; X=xc+(xo-xc)*SS; neck=1-.16*np.clip(w*2/.6,0,1)*np.exp(-SS*3.0)-.03*p; lip=.05*np.clip(w*2,0,.5)*np.exp(-SS*7)*np.clip((ZZ-.8)/.2,0,1); Zz=Z0+H*ZZ-lip
            if late: Zz=Zz-.05*np.exp(-SS*2)*ZZ*min(1,late*5)+.02*np.sin(late*30-SS*6)*math.exp(-late*5)*np.exp(-SS*2)
            VV.append(np.stack([X,YY*D/2*neck,Zz],-1).reshape(-1,3))
        wz=width(z,p,late); op=(wz[1:]>1e-5)|(wz[:-1]>1e-5); I=np.concatenate([a[:,op].reshape(-1,4) for a in INN]); F=np.concatenate([OUT,I]); me=slab.data; me.clear_geometry(); me.from_pydata(np.concatenate(VV).tolist(),[],F.tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.polygons.foreach_set('material_index',np.r_[np.zeros(len(OUT),np.int32),np.ones(len(I),np.int32)]); me.update(); sharp(slab,50)
        w=width(fz,p,late); br=(w>lim)|(late>0); rg=ragged(fz*H,fy); u=v[None]; stretch=np.clip(w/.3,0,1)[:,None]
        xl,xr=rg-w/2-.02,rg+w/2+.02; X=xl[:,None]+(xr-xl)[:,None]*u; dz=.10*w[:,None]*sg[:,None]*(u-.5); sag=.035*np.sin(u*PI)*stretch; P=np.stack([X,fy[:,None]*D/2*.95+dy[:,:1]*(u-.5),Z0+H*fz[:,None]+dz-sag],-1); th=.0125*fr[:,None]*(1-.72*stretch*np.sin(u*PI)**.5)*(1+1.3*np.exp(-u/.05)+1.3*np.exp(-(1-u)/.05))
        side=(np.arange(N)%2)[:,None]; rec=.10+.05*np.sin(np.arange(N)*1.7)[:,None]; Xs=np.where(side==0,xl[:,None]+rec*u,xr[:,None]-rec*u); Ps=np.stack([Xs,fy[:,None]*D/2*.95+0*u,Z0+H*fz[:,None]-.10*u**2],-1); ths=.012*fr[:,None]*(1-u*.75); b=br[:,None]; P=np.where(b[...,None],Ps,P); th=np.where(b,ths,th); th=th*(w>.012)[:,None]; setc(fc,P,th)
    return up
