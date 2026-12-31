"""Composure: a hafnium nose cone in a plasma jet. It glows, it holds, and at the limit it runs."""
from hvlib import *
CFG=dict(load=110,fail=42,fps=30,exposure=.1)
CZ=1.75
def build():
    chamber(power=.9); rs=np.random.RandomState(3); black=anodised(); st=brushed((.5,.52,.55),0,.18,.34); cop=rings(mat('cop',(.72,.42,.28),.25,1.),40,.18,.34,.05); white=mat('w',(.75,.78,.8),.5)
    cone=heat_mat('hfc',(.075,.078,.085),.52,0.,.46,2.3); nb=node(cone,'ShaderNodeTexNoise'); nb.inputs['Scale'].default_value=30; nb.inputs['Detail'].default_value=8; wire(cone,coords(cone),nb.inputs['Vector']); bp=node(cone,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.18; bp.inputs['Distance'].default_value=.02; wire(cone,nb.outputs[0],bp.inputs['Height']); wire(cone,bp.outputs[0],bsdf(cone).inputs['Normal'])
    # nose: blunt cone pointing at the jet, x from -.75 (tip) to 1.35
    na,nx=150,130; a=np.linspace(0,TAU,na,endpoint=False); s=np.linspace(0,1,nx)**1.5; Rn=.42; L=2.05; ang=math.radians(17); arc=(PI/2-ang)
    def prof(q):
        l1=Rn*arc; l2=(L-Rn*(1-math.sin(ang)))/math.cos(ang); d=q*(l1+l2); t=np.minimum(d/Rn,arc); x=Rn*(1-np.cos(t)); r=Rn*np.sin(t); e=np.maximum(d-l1,0); return x+e*math.cos(ang)-.78,r+e*math.sin(ang)
    PX,PR=prof(s); PR[0]=1e-3; A,XX=np.meshgrid(a,PX,indexing='ij'); RR=np.broadcast_to(PR,XX.shape); n=na*nx
    ob=mesh('nose',np.stack([XX,RR*np.cos(A),RR*np.sin(A)],-1).reshape(-1,3),[f for f in gridF(na,nx,True)],cone); D0=XX+.78
    nz=fbm(np.stack([XX*2.2,RR*np.cos(A)*2.2,RR*np.sin(A)*2.2],-1),4)
    # mount
    cyl('ring',1.10,.26,(PX[-1]+.10,0,CZ),st,.03,128,(0,PI/2,0)); cyl('ring2',1.16,.14,(PX[-1]+.30,0,CZ),black,.03,128,(0,PI/2,0)); cyl('arm',.36,3,(PX[-1]+1.8,0,CZ),black,.03,96,(0,PI/2,0)); box('post',(.5,.6,CZ),(PX[-1]+.75,.0,CZ/2),black,.04); box('foot',(1.2,1.4,.1),(PX[-1]+.75,0,.05),black,.03); text('HV-201',.17,(PX[-1]+.75,-.303,.72),(PI/2,0,0),white)
    for q in range(12): b=q*TAU/12; cyl('b',.045,.06,(PX[-1]-.05,.97*math.cos(b),CZ+.97*math.sin(b)),black,.01,6,(0,PI/2,0))
    # torch
    lathe('noz',[(.24,0),(.34,.02),(.62,.55),(.64,.6),(.64,1.1),(.60,1.14),(.60,3),(.05,3),(.05,.9),(.10,.7),(.24,.02),(.24,0)],cop,128,(-2.25,0,CZ),(0,-PI/2,0)); lathe('nring',[(.66,.62),(.74,.64),(.74,1.02),(.66,1.04)],black,128,(-2.25,0,CZ),(0,-PI/2,0))
    core=soft_emis('core',(.86,.86,1.),0,2.2); jet=soft_emis('jet',(.36,.40,1.),0,3.2); jet2=soft_emis('jet2',(.50,.36,1.),0,5.); shk=edge_emis('shock',(1,.40,.16),0,4.,'fade')
    jv=lambda r0,r1,x0,x1,m,nn=40: mesh('jet',*(lambda X,Rr:(np.stack([np.repeat(X[None],64,0),Rr[None]*np.cos(np.linspace(0,TAU,64,endpoint=False))[:,None],Rr[None]*np.sin(np.linspace(0,TAU,64,endpoint=False))[:,None]+CZ],-1).reshape(-1,3),gridF(64,nn,True)))(np.linspace(x0,x1,nn),np.linspace(r0,r1,nn)),m)
    j1=jv(.07,.15,-2.9,-.80,core); j2=jv(.20,.34,-2.6,-.82,jet); j3=jv(.34,.62,-2.4,-.70,jet2); JX=np.linspace(-2.6,-.82,40)
    # shock layer: a shell standing off the nose
    na2,nx2=96,90; a2=np.linspace(0,TAU,na2,endpoint=False); s2=np.linspace(0,1,nx2)**1.4; SX,SR=prof(s2); SR[0]=1e-3; SX=SX-.10+.10*s2; SR=SR*1.0+.11+.36*s2**1.1; SR[0]=1e-3; SR=SR*np.clip(s2/.06,0,1)**.5; A2,X2=np.meshgrid(a2,SX,indexing='ij'); R2=np.broadcast_to(SR,X2.shape); sh=mesh('shock',np.zeros((na2*nx2,3)),gridF(na2,nx2,True),shk)
    # streaks and embers
    N,K=240,26; strk=soft_emis('strk',(1,.55,.24),0,1.); sa=rs.uniform(0,TAU,N); so=rs.uniform(.04,.42,N); sv=rs.uniform(1.4,3.2,N); sp=rs.uniform(0,1,N); hc=curves('st',N,K,strk,.004)
    nE=130; em=emis('em',(1,.5,.16),0); me=bpy.data.meshes.new('d'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.to_mesh(me); bm.free(); me.materials.append(em); EM=[link(bpy.data.objects.new('e',me)) for _ in range(nE)]; ea=rs.uniform(0,TAU,nE); ev=np.stack([rs.uniform(1.5,5.5,nE),rs.normal(0,.8,nE),rs.normal(.3,.9,nE)],-1); et=rs.uniform(0,1.1,nE); es=rs.uniform(.006,.022,nE)
    lamp=point((-1.05,-.5,CZ+.1),0,(1,.6,.3),.3)
    # drips
    dn=9; dx=rs.uniform(-.25,.95,dn); dt0=rs.uniform(.12,.75,dn); drip=mesh('drip',np.zeros((4,3)),[(0,1,2,3)],cone); smooth_remesh(drip,.022,8)
    camera((-1.75,-7.7,2.55),(.12,0,1.66),64,5.6,(-.2,-.7,1.75))
    tips=nstep(0,1.9,D0)
    def up(p,o,t):
        late=max(o,0); k=step(.02,.14,p); q=min(1,late/1.35); fl=1+.10*math.sin(t*61)+.07*math.sin(t*97+1)
        # temperature in kilokelvin, hottest at the tip
        Tt=.3+3.35*p**.66; T=Tt*(1-.62*tips**.7*(1-.50*p))+.12*nz*p; 
        if late: T=T+.10*q
        setT(ob,T); on=k*(1-.85*step(.25,.9,late))
        g=step(.0,1.,q); mel=np.clip(1-D0/1.25,0,1)*g; X=XX+.62*mel**1.3*(1+.35*nz); Rm=RR*(1-.18*mel)*(1+.16*nz*g*np.clip(1-D0/1.7,0,1)); Zs=Rm*np.sin(A)-.34*mel**1.2*(1+.5*nz)-.07*g*np.clip(1-D0/1.8,0,1)*(np.sin(A)<0)*np.abs(np.sin(XX*9+nz*4)); setv(ob,np.stack([X,Rm*np.cos(A)*(1+.12*mel),Zs+CZ],-1))
        sset(core,16*on*fl*(.35+.65*p)); sset(jet,2.6*on*fl); sset(jet2,.55*on*fl); sset(shk,(.9+3.2*p**1.4)*on*fl); sset(strk,(.6+4.5*p**1.5)*on)
        for ob_,r0,r1,am in ((j1,.07,.15,.35),(j2,.20,.34,.16)):
            rr=np.linspace(r0,r1,40)*(1+am*np.cos((JX+2.6)*11-t*0)*np.exp(-(JX+2.6)*.8))*(1+.05*np.sin(JX*23-t*70)); aa=np.linspace(0,TAU,64,endpoint=False)[:,None]; setv(ob_,np.stack([np.repeat(np.linspace(-2.9 if am>.3 else -2.6,-.80,40)[None],64,0),rr*np.cos(aa),rr*np.sin(aa)+CZ],-1)); lamp.data.energy=(30+190*p)*on*fl; setA(sh,'fade',np.clip(1.15-s2,0,1)**1.4*np.ones((na2,1))*(.75+.5*noise(np.stack([X2*3-t*16,np.cos(A2)*2,np.sin(A2)*2+t*3],-1))))
        Rw=R2*(1+.03*np.sin(X2*13-t*41+3*np.sin(A2*3+t*9))*np.clip(X2+.8,0,1.4)); setv(sh,np.stack([X2,Rw*np.cos(A2),Rw*np.sin(A2)+CZ],-1))
        u=((sp+t*sv*.55)%1.35)[:,None]-np.linspace(0,.16,K)[None]; u=np.clip(u,0,1.3); Sx,Sr=prof(np.clip(u,0,1.25)**1.25); r_=Sr+so[:,None]*(.25+u)*.62+.03; tw=.25*np.sin(sp*50)[:,None]*u; P=np.stack([Sx-.06,r_*np.cos(sa[:,None]+tw),r_*np.sin(sa[:,None]+tw)+CZ],-1); w=np.linspace(1,0,K)[None]*(u<1.25)*(u>.02); setc(hc,P,.0065*w*(.4+so[:,None]*2))
        eset(em,None,22*(1 if late else 0))
        for i,e in enumerate(EM):
            tt=late-et[i]*.8; ok=late>0 and tt>0; e.location=(-.45+ev[i,0]*tt,.3*math.cos(ea[i])+ev[i,1]*tt,max(.02,CZ-.1+.3*math.sin(ea[i])+ev[i,2]*tt-3.2*tt*tt)) if ok else (0,0,-9); s_=es[i]*max(0.05,1-tt*.55) if ok else .01; e.scale=(s_*2.2,s_,s_)
        VV=[];FF=[];off=0
        if late:
            for i in range(dn):
                tt=late-dt0[i]
                if tt<=0: continue
                r0=float(np.interp(dx[i],PX,PR)); zt=CZ-r0*.92-.20*g*max(0,1-(dx[i]+.78)/1.25); l=min(1.05,1.5*tt**1.7+.05); K2=14; v=np.linspace(0,1,K2); fall=max(0,tt-.75); P=np.stack([dx[i]+.10+v*.10*tt,np.full(K2,-.05+.1*math.sin(i*2.)),zt+.08-l*v],-1); R_=.075*(1-.72*np.sin(v*PI*.92)**.7*min(1,tt*2))+.045*np.exp(-((v-.95)/.07)**2)
                P[:,2]=np.maximum(P[:,2]-np.where(v>.8,4.9*fall*fall,0),.05); V,F=tubes(P[None],R_[None],10); VV.append(V); FF+=[tuple(off+q for q in f) for f in F]; off+=len(V)
        me_=drip.data; me_.clear_geometry()
        if VV: me_.from_pydata(np.concatenate(VV).tolist(),[],FF); 
        else: me_.from_pydata([(0,0,-9),(.1,0,-9),(.1,.1,-9),(0,.1,-9)],[],[(0,1,2,3)])
        me_.update(); bT=bpy.data.materials['drip'] if 'drip' in bpy.data.materials else None
        if bT: eset(bT,None,7)
    dm=emis('drip',(1,.40,.11),7); drip.data.materials.clear(); drip.data.materials.append(dm)
    return up
