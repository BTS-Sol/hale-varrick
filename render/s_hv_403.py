"""Testament: a femtosecond laser fills a quartz disc with marks that nobody can take back."""
from hvlib import *
CFG=dict(load=132,fail=40,fps=30,exposure=.15,bounces=14)
CZ=1.60
def build():
    chamber(power=.95); rs=np.random.RandomState(8); black=anodised(); st=rings(mat('st',(.6,.63,.66),.2,1.),50,.12,.26,.03); white=mat('w',(.75,.78,.8),.5); q=glass('quartz',(.96,.99,1.),1.46)
    R=1.24; T=.13; D=link(bpy.data.objects.new('D',None)); D.location=(0,0,CZ); lathe('disc',[(1e-4,-T/2),(R-.03,-T/2),(R,-T/2+.03),(R,T/2-.03),(R-.03,T/2),(1e-4,T/2)],q,240,(0,0,0),(PI/2,0,0)).parent=D; tr=curves('ringm',2,241,white,.0022); a=np.linspace(0,TAU,241); setc(tr,np.stack([np.stack([r*np.cos(a),0*a-.066,r*np.sin(a)],-1) for r in (R-.075,.16)])); tr.parent=D; t_=text('PLATE 002',.050,(0,-.0665,-(R-.12)),(PI/2,0,0),white,.0005); t_.parent=D
    # cradle
    for s in (-1,1): b=s*.62; x,z=(R+.05)*math.sin(b),-(R+.05)*math.cos(b); cyl('rol',.085,.34,(x,0,CZ+z),black,.02,64,(PI/2,0,0)); cyl('rolc',.05,.40,(x,0,CZ+z),st,.01,48,(PI/2,0,0)); box('arm',(.12,.20,CZ+z),(x*1.06,.0,(CZ+z)/2-.02),black,.02)
    lathe('base',[(1e-4,0),(1.30,0),(1.34,.03),(1.34,.12),(1.30,.16),(1e-4,.16)],black,200); text('HV-403',.10,(0,-1.342,.075),(PI/2,0,0),white)
    # marks: a spiral of nanostructured voxels in four depths, coloured by orientation
    N=9000; i=np.arange(N); r=np.sqrt((i+60)/(N+60))*(R-.115); th=i*2.39996323; tw=np.round(th/(TAU/720))*(TAU/720); P=np.stack([r*np.cos(tw),((i*7)%4-1.5)*.022,r*np.sin(tw)],-1); pal=np.array([lin('#57b8ff'),lin('#8a7bff'),lin('#46e0d0'),lin('#e8f4ff'),lin('#ff9ad8')]); ci=(np.floor(th*1.7+np.sin(r*30)*2).astype(int))%5; ci=np.where(rs.uniform(0,1,N)<.10,3,ci); groups=[np.where(ci==k)[0] for k in range(5)]; em=[emis('mk%d'%k,tuple(pal[k]),2.) for k in range(5)]
    oct_=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); of=[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]; OB=[]
    for k in range(5): g=groups[k]; n=len(g); F=(np.array(of)[None]+np.arange(n)[:,None,None]*6).reshape(-1,3); o=mesh('mk',np.zeros((n*6,3)),F,em[k],False); o.parent=D; OB.append((o,g,rs.uniform(.6,1.25,n)))
    halo=soft_emis('halo',(.40,.70,1.),0,3.); hs=sphere('h',1,(0,0,0),halo,40,20); core=emis('core',(.86,.95,1.),0); cs=sphere('c',.013,(0,0,0),core,20,10); wl=point((0,-.3,0),0,(.45,.72,1.),.05)
    # writing head: lens barrel in front, converging green beam
    hd=link(bpy.data.objects.new('hd',None)); ax=Vector((-.62,-1.0,.42)).normalized(); f=lambda o:(setattr(o,'parent',hd),o)[1]
    f(lathe('bar',[(.13,.52),(.17,.50),(.20,.62),(.27,.86),(.27,1.10),(.25,1.12),(.25,1.16),(.30,1.18),(.30,1.75),(.28,1.78),(1e-4,1.78)],black,128)); f(lathe('br',[(.272,.90),(.285,.90),(.285,1.04),(.272,1.04)],st,128)); f(lathe('br2',[(.302,1.30),(.312,1.30),(.312,1.62),(.302,1.62)],st,128)); f(lathe('len',[(1e-4,.545),(.08,.535),(.13,.515),(.13,.6),(1e-4,.6)],q,64)); f(cyl('sh',.10,3,(0,0,3.2),st,.01)); bm=soft_emis('beam',(.36,1.,.62),0,1.5); bc=f(lathe('bm',[(.003,.0),(.118,.53)],bm,64)); hd.rotation_mode='QUATERNION'; hd.rotation_quaternion=ax.to_track_quat('Z','Y')
    camera((1.0,-7.8,2.35),(-.05,0,1.50),62,6.3,(0,-.05,1.6)); reflector((3.8,-9.,4.2),(0,0,1.6),7,6,(.42,.58,.80),.32); sw=area((-6,1.8,1.6),(0,0,1.6),.5,0,(.7,.86,1.),sy=3)
    idx=lambda p:p*N
    def up(p,o,t):
        late=max(o,0); n=idx(p); D.rotation_euler=(0,0,0) if not late else (0,0,.62*step(.05,1.25,late)); ang=(t*1.1 if not late else (CFG['load']/24)*1.1+.25*(1-math.exp(-late*4)))
        # the plate turns under the head: rotate the marks, not the glass
        c,s=math.cos(ang),math.sin(ang); PR=np.stack([P[:,0]*c-P[:,2]*s,P[:,1],P[:,0]*s+P[:,2]*c],-1); age=n-i; new=np.exp(-np.clip(age,0,None)/130.); vis=(age>0)
        shim=np.sin(tw*6+ang*3+r*9)*.5+.5; sweep=np.exp(-(((PR[:,0]+PR[:,2]*.5)-(-2.2+3.6*late))/.30)**2) if late else 0
        for k,(o_,g,sz) in enumerate(OB): rad=np.where(vis[g],(.0050+.0042*shim[g]*(1 if not late else 1)+.0085*new[g]+(.0075*sweep[g] if late else 0))*sz,0.)[:,None,None]; setv(o_,(PR[g][:,None]+oct_[None]*rad*np.array([1,.6,1.5])).reshape(-1,3)); eset(em[k],None,(1.5 if k!=3 else 1.1)*(1 if not late else 1.35))
        w=0<p and not late; j=min(N-1,int(n)); tgt=Vector((PR[j,0],PR[j,1],PR[j,2]+CZ)) if w else Vector((PR[-1,0],0,PR[-1,2]+CZ)); 
        # the head tracks the radius only, slightly smoothed
        rr=r[j]; tg=Vector((-rr*.80,0,CZ+rr*.58)); near=np.where(vis)[0][-240:] if p>0 else []
        if len(near): d2=(PR[near,0]-tg.x)**2+(PR[near,2]-(tg.z-CZ))**2; tgt=Vector((tg.x,0,tg.z))
        else: tgt=tg
        back=1.6*step(.10,.9,late) if late else .35*(1-step(0,.02,p)); hd.location=tgt+ax*back; fl_=1+.25*math.sin(t*90); bc.hide_render=not w; sset(bm,1.7*fl_*w); hs.location=tgt; hs.scale=(.10,)*3; sset(halo,1.5*fl_*w); hs.hide_render=not w; cs.location=tgt; cs.hide_render=not w; eset(core,None,60); wl.location=tgt+Vector((-.05,-.22,.05)); wl.data.energy=6*fl_*w; sw.data.energy=60+(420*step(.1,.6,late)*(1-step(.8,1.33,late)*.6) if late else 0)
    return up
