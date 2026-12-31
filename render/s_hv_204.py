"""Retort: a laser returned by a multilayer mirror, until a fingerprint warms up."""
from hvlib import *
CFG=dict(load=104,fail=38,fps=30,exposure=.1,bounces=14)
BZ=1.62
def build():
    chamber(power=1.2); rs=np.random.RandomState(6); black=anodised(); st=brushed((.5,.52,.55),0,.16,.3); white=mat('w',(.75,.78,.8),.5); mir=mat('mirror',(.90,.93,.97),.015,1.); 
    # a trace of interference colour that changes with angle
    lw=node(mir,'ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; rp=node(mir,'ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=(.80,.88,1,1); e[1].color=(.62,.80,1.,1); x=rp.color_ramp.elements.new(.35); x.color=(.93,.86,.98,1); x=rp.color_ramp.elements.new(.6); x.color=(.72,.96,.92,1); wire(mir,lw.outputs['Facing'],rp.inputs[0]); wire(mir,rp.outputs[0],bsdf(mir).inputs['Base Color'])
    e_=link(bpy.data.objects.new('rig',None)); e_.location=(.72,.35,BZ); th=math.radians(-38); e_.rotation_euler=(0,0,th)   # plate normal faces -y before the turn
    R=1.02; na,nr=220,90; a=np.linspace(0,TAU,na,endpoint=False); r=np.concatenate([[1e-3],np.linspace(.01,.40,55),np.linspace(.42,R,34)]); nr=len(r); A,Rr=np.meshgrid(a,r,indexing='ij'); pl=mesh('mirror',np.stack([Rr*np.cos(A),0*A,Rr*np.sin(A)],-1).reshape(-1,3),gridF(na,nr,True),mir); pl.parent=e_
    lay=[mat('l%d'%i,c,.12,.55,Coat_Weight=.6) for i,c in enumerate([lin('#6f8ea6'),lin('#1b2a38')])]
    for i in range(12): o=cyl('layer',R+.0,.026,(0,.016+i*.027,0),lay[i%2],.004,160,(PI/2,0,0)); o.parent=e_
    o=cyl('sub',R,.20,(0,.44,0),mat('sub',lin('#8fb0c8'),.05,0,Transmission_Weight=.7,IOR=1.45),.02,160,(PI/2,0,0)); o.parent=e_
    o=lathe('mount',[(R+.01,-.03),(R+.16,-.03),(R+.19,0),(R+.19,.52),(R+.16,.55),(R+.01,.55)],black,160,(0,.0,0),(-PI/2,0,0)); o.parent=e_
    for q in range(3): b=q*TAU/3+PI/2; c=cyl('clip',.07,.10,((R+.10)*math.cos(b),-.06,(R+.10)*math.sin(b)),st,.015,32,(PI/2,0,0)); c.parent=e_
    for sx in (-1,1): c=box('fork',(.12,.30,1.35),(sx*(R+.26),.26,-.55),black,.03); c.parent=e_; c=cyl('piv',.12,.16,(sx*(R+.34),.26,0),st,.02,48,(0,PI/2,0)); c.parent=e_
    c=box('yoke',(2.7,.42,.14),(0,.26,-1.27),black,.03); c.parent=e_; c=cyl('stem',.26,.32,(0,.26,-1.45),st,.02); c.parent=e_; c=cyl('foot',.62,.10,(0,.26,-1.57),black,.02); c.parent=e_; t=text('HV-204',.13,(0,.045,-1.27),(PI/2,0,0),white); t.parent=e_
    # fingerprint: fine ridges on the coated face
    fr=[]; 
    for i in range(1,17):
        s=np.linspace(0,TAU,90); rr=i*.0135; X=rr*.80*np.cos(s)*(1+.05*np.sin(s*2+i*.5))+.012*np.sin(i*.6); Z=rr*1.36*np.sin(s)*(1+.03*np.sin(s*3+i*.7)); fr.append(np.stack([X,np.full(90,-.004),Z],-1))
    fpm=emis('fp',(1,.42,.13),0.); nt=fpm.node_tree; dull=mat('fpd',(.75,.82,.88),.7,0.); fc=curves('fp',len(fr),90,dull,.0026); setc(fc,np.array(fr)); fc.parent=e_; hot=curves('fph',len(fr),90,fpm,.0); setc(hot,np.array(fr)-np.array([0,.002,0]),0); hot.parent=e_
    # beams. Incoming from the left, outgoing by reflection
    C=Vector((.72,.35,BZ)); nrm=Vector((math.sin(th),-math.cos(th),0)); src=Vector((-3.4,-.35,BZ+.62)); di=(C-src).normalized(); do=di-2*di.dot(nrm)*nrm
    col=(.30,.62,1.); mats=[soft_emis('b0',(.80,.92,1.),0,1.2),soft_emis('b1',col,0,1.6),soft_emis('b2',col,0,2.4)]
    def beam(p0,d,L):
        obs=[]
        for r_,m in zip((.018,.055,.15),mats):
            o=cyl('beam',r_,1.,(0,0,0),m,0,40); q=d.to_track_quat('Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; o.location=p0+d*(L/2); o.scale=(1,1,L); obs.append(o); o.visible_shadow=False
        return obs
    B1=beam(src,di,(C-src).length); B2=beam(C,do,9.); B3=beam(C+di*.0,di,7.)
    lg=cyl('gun',.30,1.6,src-di*.6,black,.04,96); lg.rotation_mode='QUATERNION'; lg.rotation_quaternion=di.to_track_quat('Z','Y'); q=cyl('gunr',.22,.10,src+di*.24,st,.02,96); q.rotation_mode='QUATERNION'; q.rotation_quaternion=di.to_track_quat('Z','Y')
    spot=soft_emis('spot',(.7,.88,1.),0,2.); ss=sphere('spot',.085,C+nrm*.01,spot,48,24); L1=point(C+nrm*.35,0,(.45,.7,1),.12)
    # motes that show the beam
    nm=220; mo=emis('mo',(.6,.82,1.),0); me=bpy.data.meshes.new('m'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bm.to_mesh(me); bm.free(); me.materials.append(mo); MO=[]; 
    for i in range(nm):
        f=rs.uniform(.12,1); seg=i%2; base=src.lerp(C,f) if not seg else C+do*(f*4.); o=link(bpy.data.objects.new('m',me)); q=rs.normal(0,.055,3); o.location=base+Vector(q); s=rs.uniform(.003,.010); o.scale=(s,s,s); MO.append((o,Vector(o.location),rs.uniform(0,TAU)))
    # failure: cracks, crater, sparks
    ck=emis('ck',(1,.45,.14),0); nc=26; CK=[]
    for i in range(nc):
        a_=i*TAU/nc+rs.normal(0,.12); l=rs.uniform(.45,.98); s=np.linspace(0,1,40); kn=np.sort(rs.uniform(0,1,5)); wob=np.interp(s,np.concatenate([[0],kn,[1]]),np.cumsum(rs.normal(0,.085,7))); CK.append(np.stack([l*s*np.cos(a_+wob),np.full(40,-.004),l*s*np.sin(a_+wob)],-1))
    CK=np.array(CK); co=curves('ck',nc,40,ck,0.); co.parent=e_; dk=mat('dk',(.02,.022,.026),.6); cd=curves('cd',nc,40,dk,0.); cd.parent=e_
    hm=heat_mat('hole',(.02,.02,.022),.6,0.,1.5,2.); hr=np.linspace(0,1,24); HA,HR=np.meshgrid(np.linspace(0,TAU,90,endpoint=False),hr,indexing='ij'); jag=1+.22*noise(np.stack([np.cos(HA)*3,np.sin(HA)*3,HA*0],-1))+.10*noise(np.stack([np.cos(HA)*9,np.sin(HA)*9,HA*0],-1)); ho=mesh('hole',np.zeros((90*24,3)),gridF(90,24,True),hm); ho.parent=e_
    ns=260; sk=emis('sk',(1,.55,.2),0); sc=curves('sk',ns,6,sk,0.); sv=np.array(nrm)[None]*rs.uniform(1.,6.5,(ns,1))+rs.normal(0,1.5,(ns,3)); sv2=np.array(di)[None]*rs.uniform(1,6,(ns,1))+rs.normal(0,.9,(ns,3)); sv=np.where(np.arange(ns)[:,None]%3==0,sv2,sv); s0=rs.uniform(0,.35,ns)
    reflector((-7.4,-3.9,2.4),(.72,.35,1.62),11,9,(.42,.60,.84),.9); camera((-1.15,-7.6,2.55),(.18,0,1.52),60,6.3,(.6,-.2,1.6))
    def up(p,o,t):
        late=max(o,0); k=step(0,.03,p); fl=1+.05*math.sin(t*83)+.04*math.sin(t*131); on=k*(1 if not late else (1 if late<.95 else max(0,1-(late-.95)*14)))
        for m,s in zip(mats,(34,5.5,.75)): sset(m,s*on*fl)
        thru=late>0
        for b in B2: b.hide_render=thru
        for b in B3: b.hide_render=not thru
        g=step(.28,1.,p); hot_=np.array([[.0018*g*(1+.7*g)]]) if p>.28 else 0.; setc(hot,np.array(fr)-np.array([0,.002,0]),np.broadcast_to(hot_,(len(fr),90)) if not late else 0.); eset(fpm,tuple(np.array([1,.20,.05])*(1-g)+np.array([1,.62,.30])*g),.6+34*g**2.2)
        sset(spot,(1.6+2.4*g)*on*fl if not late else 26*math.exp(-late*4)*on+2*on); ss.scale=(1,1,1) if not late else (1.5,)*3; L1.data.energy=(34 if not late else 160*math.exp(-late*3)+20)*on
        eset(mo,None,8*on); 
        for q,b,ph in MO: q.location=b+Vector((.03*math.sin(t*.7+ph),.03*math.cos(t*.5+ph),.03*math.sin(t*.4+ph*2))); q.hide_render=(thru and b.x>.72) or on<.05
        gr=np.clip(late*5.5-np.linspace(0,1,40),0,1)[None]; w=np.linspace(1,.25,40)[None]
        setc(cd,CK,.0060*gr*w); setc(co,CK-np.array([0,.004,0]),.0042*gr*w*max(0,1-late*.9)); eset(ck,None,26*math.exp(-late*2.6))
        hrad=.21*min(1,late*4.5)**.5 if late else 0; setv(ho,np.stack([HR*hrad*jag*np.cos(HA),-.006-0*HR,HR*hrad*1.1*jag*np.sin(HA)],-1)) ; setT(ho,.3+(1.9*np.clip((HR-.55)/.4,0,1))*(math.exp(-late*.9) if late else 0)+.0)
        eset(sk,None,55)
        if late:
            tt=np.clip(late-s0,0,None)[:,None]-np.linspace(0,.035,6)[None]; tt=np.clip(tt,0,None); P=np.array(C)[None,None]+sv[:,None]*tt[...,None]*np.exp(-tt*.5)[...,None]; P[...,2]-=3.6*tt**2; ok=(P[...,2]>.02)&(tt>0); setc(sc,P,np.where(ok,.0055*np.clip(1.15-tt*1.1,0,1),0))
        else: setc(sc,np.zeros((ns,6,3))-5,0.)
    return up
