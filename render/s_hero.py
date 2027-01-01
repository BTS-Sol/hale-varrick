"""The headline test: a polished tensile specimen is pulled until it necks and breaks."""
from hvlib import *
CFG=dict(load=90,fail=36,fps=30,aspect=9/16,aspect_p=16/9,exposure=.12)
PORTRAIT=False; CUT=.16
def build():
    lab(depth=6); rs=np.random.RandomState(21); P=PORTRAIT; black=anodised(); st=rings(mat('grip',(.58,.60,.63),.2,1.),40,.10,.26,.03); ch=chrome(.10); white=mat('w',(.85,.87,.88),.5); ora=emis('ora',LIMIT,0.)
    root=link(bpy.data.objects.new('root',None)); CZ=2.05 if not P else 3.05; root.location=(0,0,CZ); root.rotation_euler=(0,-PI/2,0) if P else (0,0,0)     # built along x
    sp=mat('spec',(.70,.72,.74),.12,1.); a_=node(sp,'ShaderNodeAttribute',attribute_name='strain'); c=coords(sp,'Object',(1,1,1)); n1=node(sp,'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=34; n1.inputs['Detail'].default_value=8; wire(sp,c,n1.inputs['Vector']); mr=node(sp,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.07; mr.inputs['To Max'].default_value=.42; wire(sp,a_.outputs['Fac'],mr.inputs[0]); wire(sp,mr.outputs[0],bsdf(sp).inputs['Roughness']); bp=node(sp,'ShaderNodeBump'); bp.inputs['Distance'].default_value=.03; ml=node(sp,'ShaderNodeMath',operation='MULTIPLY'); ml.inputs[1].default_value=.42; wire(sp,a_.outputs['Fac'],ml.inputs[0]); wire(sp,ml.outputs[0],bp.inputs['Strength']); wire(sp,n1.outputs[0],bp.inputs['Height']); wire(sp,bp.outputs[0],bsdf(sp).inputs['Normal'])
    hot=node(sp,'ShaderNodeAttribute',attribute_name='hot'); bsdf(sp).inputs['Emission Color'].default_value=(1.,.13,.012,1); mb=node(sp,'ShaderNodeMix'); mb.data_type='RGBA'; mb.inputs[6].default_value=(.56,.58,.61,1); mb.inputs[7].default_value=(.02,.018,.016,1); wire(sp,hot.outputs['Fac'],mb.inputs[0]); wire(sp,mb.outputs[2],bsdf(sp).inputs['Base Color']); wire(sp,hot.outputs['Fac'],bsdf(sp).inputs['Emission Strength'])
    G=1.75; R0=.34; R1=.62; Lh=2.35; na=220
    # halves: x runs from the break outwards; the end faces are a cup and a cone
    nx,nf=260,46; u=np.linspace(0,1,nx)**1.6; a=np.linspace(0,TAU,na,endpoint=False); q=np.linspace(0,1,nf)[:-1]
    def r_of(x):
        ax=np.abs(x); f=np.clip((ax-G*.80)/(G*.32),0,1); return R0+(R1-R0)*(f*f*(3-2*f))
    HALF=[]; intact=mesh('intact',np.zeros((na*(2*nx-1),3)),[t[::-1] for t in gridF(na,2*nx-1,True)],sp); intact.parent=root      # one piece until it breaks, so that no seam gives the place away
    for sd in (-1,1):
        n=na*(nf-1+nx); o=mesh('half',np.zeros((n,3)),[(t if sd>0 else t[::-1]) for t in gridF(na,nf-1+nx,True)],sp); o.parent=root; sharp(o,46); e=link(bpy.data.objects.new('e',None)); e.parent=root; HALF.append((o,e,sd))
        f=lambda ob:(setattr(ob,'parent',e),ob)[1]; r_=(0,sd*PI/2,0)
        f(lathe('collet',[(.64,-.02),(.80,0),(.84,.04),(1.02,.34),(1.05,.38),(1.05,.62),(1.02,.66),(.64,.66)],st,200,(sd*2.02,0,0),r_)); f(cyl('body',1.16,1.5,(sd*3.44,0,0),black,.05,200,(0,PI/2,0))); f(lathe('band',[(1.162,0),(1.185,.01),(1.185,.10),(1.162,.11)],st,200,(sd*2.95,0,0),r_)); f(lathe('band',[(1.162,0),(1.185,.01),(1.185,.10),(1.162,.11)],st,200,(sd*3.80,0,0),r_)); f(cyl('ram',.66,6.,(sd*7.2,0,0),ch,.02,160,(0,PI/2,0)))
        for k in range(12): b=k*TAU/12+.13; f(cyl('b',.065,.08,(sd*2.68,.93*math.cos(b),.93*math.sin(b)),ch,.012,6,(0,PI/2,0)))
        for k in range(6): b=k*TAU/6+PI/6; f(cyl('jawscr',.075,.05,(sd*3.42,1.15*math.cos(b),1.15*math.sin(b)),ch,.012,6,(b+PI/2,0,0)))
    for sd,s_ in ((-1,'500 kN'),(1,'HV-000')): lt=text(s_,.17,(sd*3.43,-1.163,.02),(PI/2,(PI/2 if P else 0),0),white); lt.parent=HALF[0 if sd<0 else 1][1]
    # black cards: only polished metal sees them
    bk=mat('card',(0,0,0),1.); bsdf(bk).inputs['Specular IOR Level'].default_value=0
    for lo,sz,ro in (((0,-6.5,6.6),(16,2.2,.02),(PI/2.6,0,0)),((0,-9,1.0),(16,1.5,.02),(PI/2,0,0)),((0,4.5,6.2),(16,2.0,.02),(-PI/3,0,0))) if not P else (((-3.6,-6.,3),(1.6,.02,9),(0,0,0)),((4.2,-5.,3),(1.4,.02,9),(0,0,0))):
        cd=box('card',sz,lo,bk,0,1,ro); cd.visible_camera=False; cd.visible_diffuse=False; cd.visible_shadow=False; cd.visible_transmission=False
    # extensometer: two light knife edges on the gauge length
    KN=[]
    for sd in (-1,1): k=box('kn',(.05,.10,.62),(0,-.02,.62),black,.01); k.parent=root; k2=lathe('rg',[(R0+.004,-.018),(R0+.05,-.018),(R0+.05,.018),(R0+.004,.018)],black,96,(0,0,0),(0,PI/2,0)); k2.parent=root; KN.append((k,k2,sd))
    ns=420; so,place=shards('chip',ns,mat('sh',(.55,.57,.6),.18,1.),.040,5); so.parent=root; v=rs.normal(size=(ns,3)); v[:,0]*=.55; v/=np.linalg.norm(v,axis=1)[:,None]; v*=rs.uniform(.6,6.5,(ns,1)); P0=np.stack([np.full(ns,CUT)+rs.normal(0,.05,ns),.15*v[:,1],.15*v[:,2]],-1)
    nk=360; sk=emis('sk',(1.,.20,.022),7.5); sc=curves('sk',nk,7,sk,0.); sc.parent=root; sv=rs.normal(size=(nk,3)); sv[:,0]*=.6; sv/=np.linalg.norm(sv,axis=1)[:,None]; sv*=rs.uniform(1.5,9.,(nk,1)); s0=rs.uniform(0,.12,nk); fl=point((CUT,-.55,0),0,(1,.30,.07),.12); fl.parent=root; g=Matrix.Rotation(PI/2,3,'Y')@Vector((0,0,-1)) if P else Vector((0,0,-1)); g=np.array(g)
    jag=.050*fbm(np.stack([np.cos(a)*2.4,np.sin(a)*2.4,a*0],-1),4)
    if P: camera((1.7,-15.5,4.3),(0,0,1.72),56,8,(0,-.4,3.0))
    else: camera((1.3,-11.6,3.0),(.10,0,.76),40,8,(0,-.4,2.0))
    def up(p,o,t):
        late=max(o,0); ext=.20*p**1.6; neck=.66*step(.42,1.,p)**1.5; rec=(.46*(1-math.exp(-late*9))+.05*math.sin(late*38)*math.exp(-late*7)) if late else 0; jit=.006*step(.55,1,p)*(1 if not late else 0)*math.sin(t*150)
        if P: root.location=(0,0,CZ+ext+rec)      # the lower grip stands still, only the upper one travels
        intact.hide_render=late>0; side=[]
        for o_,e,sd in HALF:
            o_.hide_render=not late; sh=sd*(ext+rec); e.location=(sh,jit*sd,0); xo=sd*Lh; x=CUT+(xo-CUT)*u; r=r_of(x*(1-.0))*(1-.05*p); d=(x-CUT); w=.30-.10*p; r=r*(1-neck*np.exp(-(d/w)**2)); rn=r[0]
            xx=x+sd*ext*np.clip((np.abs(d))/1.6,0,1)+(sh if late else 0); 
            X=np.repeat(xx[None],na,0); R=np.repeat(r[None],na,0); X=X+(jag[:,None]*sd*0+jag[:,None])*np.exp(-(d/.10)**2)[None]*(1 if late else 0)
            # end face: cone on one side, matching cup on the other, fine dimples in the middle
            Rq=np.repeat((q*rn)[None],na,0); prof=.13*np.clip((q-.55)/.45,0,1)**1.0; A=np.repeat(a[:,None],len(q),1); dm=.030*fbm(np.stack([np.cos(A)*q*7,np.sin(A)*q*7,A*0+1],-1),4)*(1-q**6)
            face=CUT+(sh if late else 0)-prof[None]+.13*1.0+dm if True else 0
            Xf=face-.13+jag[:,None]*q[None]**4 if late else np.full_like(Rq,CUT); XX=np.concatenate([Xf,X],1); RR=np.concatenate([Rq,R],1)
            if late: lead=np.exp(-(d/.10)**2)[None]*-.13; XX[:,len(q):]+=lead
            AA=a[:,None]; side.append([XX[:,len(q):],RR[:,len(q):]]); setv(o_,np.stack([XX,RR*np.cos(AA),RR*np.sin(AA)],-1).reshape(-1,3)); s_=np.concatenate([np.full(len(q),1.),np.clip(p*.35+neck*1.6*np.exp(-(d/.42)**2),0,1)*np.clip((G-np.abs(x))/.3+.2,0,1)]); setA(o_,'strain',np.repeat(s_[None],na,0)); hh=(2.3*math.exp(-late*.55) if late else 0); h_=np.concatenate([np.full(len(q),1.)*hh,hh*.55*np.exp(-np.abs(d)/.075)+(0 if late else .30*step(.90,1,p)*np.exp(-(d/.09)**2))]); setA(o_,'hot',np.repeat(h_[None],na,0)); side[-1]+=[s_[len(q):],h_[len(q):]]
        if not late:
            j=lambda k:np.concatenate([side[0][k][...,::-1],side[1][k][...,1:]],-1); X_,R_=j(0),j(1); setv(intact,np.stack([X_,R_*np.cos(a[:,None]),R_*np.sin(a[:,None])],-1).reshape(-1,3)); setA(intact,'strain',np.repeat(j(2)[None],na,0)); setA(intact,'hot',np.repeat(j(3)[None],na,0))
        for k,k2,sd in KN: x=sd*(1.08+.62*ext+rec); k.location=(x,-.02,.62); k2.location=(x,0,0)
        fl.data.energy=1500*math.exp(-late*9)+60*math.exp(-late*1.5) if late else 0
        if late:
            T=late; Q=P0-np.array([rec if P else 0,0,0])+v*T*np.exp(-T*.5)+g[None]*4.9*T*T; Q[:,2]=np.maximum(Q[:,2],-CZ+.02) if not P else Q[:,2]; place(Q,T*np.linspace(4,30,ns)*np.where(np.arange(ns)%2,1,-1)); tt=np.clip(T-s0,0,None)[:,None]-np.linspace(0,.045,7)[None]; tt=np.clip(tt,0,None); S=np.array([CUT-(rec if P else 0),0,0])+sv[:,None]*tt[...,None]*np.exp(-tt*1.3)[...,None]+g*4.*(tt**2)[...,None]; setc(sc,S,np.where(tt>0,.0085*np.clip(1.05-tt*1.25,0,1),0))
        else: place(P0*0-30,np.zeros(ns),.01); setc(sc,np.zeros((nk,7,3))-30,0.)
    return up
