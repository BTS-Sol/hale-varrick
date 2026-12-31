"""The four Triads: three materials drawn apart, then closed into one block."""
from hvlib import *
NL=44
def slab_relent(z,rs):
    foam=brushed((.60,.62,.64),2,.24,.44); sk=brushed((.5,.52,.55),0,.16,.3); e=link(bpy.data.objects.new('e',None)); r=.092; me=ico('s',foam,3); n=int(S/(2*r))
    for i in range(n):
        for j in range(n):
            if min(i,j,n-1-i,n-1-j)>1: continue
            for k in range(2): o=link(bpy.data.objects.new('s',me)); q=r*rs.uniform(.95,1.05); o.scale=(q,q,q); o.location=(-S/2+r+i*(S-2*r)/(n-1),-S/2+r+j*(S-2*r)/(n-1),(k-.5)*2*r*.96); o.parent=e
    for s in (-1,1): box('sk',(S+.04,S+.04,.045),(0,0,s*(.18+.022)),sk,.012).parent=e
    return e,.45
def slab_halter(z,rs):
    f=hair_two(mat('fib',COLD,.38,0,Sheen_Weight=.4),lin('#1c4a7c'),lin('#a9c8e2')); e=link(bpy.data.objects.new('e',None)); n,k=3400,22; u=np.linspace(-.5,.5,k); d=rs.uniform(0,1,n)<.5; a=rs.uniform(-S/2,S/2,n); h=rs.uniform(-.14,.14,n); h=np.round(h/.045)*.045+rs.normal(0,.01,n); w=np.cumsum(rs.normal(0,.004,(n,k,2)),1); L=u[None]*S*rs.uniform(1.,1.045,(n,1)); X=np.where(d[:,None],L,a[:,None]+w[...,0]); Y=np.where(d[:,None],a[:,None]+w[...,0],L); c=curves('m',n,k,f,.0085); setc(c,np.stack([X,Y,h[:,None]+w[...,1]*.5],-1)); c.parent=e
    b=mat('core',lin('#163a61'),.8); box('core',(S*.985,S*.985,.24),(0,0,0),b,.02).parent=e; return e,.34
def slab_flinch(z,rs):
    fl=mat('fluid',lin('#a9bccb'),.10,.0,Coat_Weight=1.,Coat_Roughness=.03,Subsurface_Weight=.35,Subsurface_Radius=(.12,.16,.2)); e=link(bpy.data.objects.new('e',None)); n=110; u=np.linspace(-S/2+.05,S/2-.05,n); X,Y=np.meshgrid(u,u,indexing='ij'); R=np.hypot(X-.1,Y+.1); Z=.03*np.sin(R*17)*np.exp(-R*1.9)+.07; mesh('fl',np.stack([X,Y,Z],-1).reshape(-1,3),gridF(n,n),fl).parent=e; box('bd',(S-.10,S-.10,.17),(0,0,-.035),fl,.01).parent=e; g=glass('tray',(.97,.99,1),1.3)
    for s in (-1,1): box('g',(S+.02,.035,.30),(0,s*(S/2),0),g,.008).parent=e; box('g',(.035,S-.02,.30),(s*(S/2),0,0),g,.008).parent=e
    box('b',(S,S,.03),(0,0,-.14),g,.006).parent=e; return e,.34
def slab_retort(z,rs):
    m=mat('mir',(.86,.92,1.),.015,1.); e=link(bpy.data.objects.new('e',None)); box('m',(S,S,.02),(0,0,.12),m,.004).parent=e; L=[mat('l%d'%i,c,.12,.55,Coat_Weight=.6) for i,c in enumerate([lin('#86a6be'),lin('#1b2a38')])]
    for i in range(11): box('l',(S,S,.0175),(0,0,.10-i*.0205),L[i%2],.003).parent=e
    return e,.28
def slab_courier(z,rs):
    d=glass('dia',(.93,.98,1.),2.0); e=link(bpy.data.objects.new('e',None)); box('d',(S,S,.15),(0,0,0),d,.03,2).parent=e; wm=soft_emis('w',(1,.36,.12),1.2,1.); 
    a=np.linspace(0,TAU,97); c=curves('r',7,97,wm,.004); setc(c,np.stack([np.stack([r*np.cos(a),r*np.sin(a),0*a],-1) for r in np.linspace(.12,.84,7)])); c.parent=e; return e,.20
def slab_composure(z,rs):
    m=heat_mat('hfc',(.075,.078,.085),.52,0.,.6); e=link(bpy.data.objects.new('e',None)); s=.235; k=0
    for i in range(-6,7):
        for j in range(-6,7):
            x=s*1.52*i; y=s*1.755*(j+.5*(i%2)); 
            if abs(x)<S/2-.10 and abs(y)<S/2-.10: o=cyl('hx',s*.985,.24+rs.uniform(-.012,.012),(x,y,0),m,.022,6); o.parent=e; r=math.hypot(x,y); setT(o,np.full(len(o.data.vertices),.55+.95*math.exp(-(r/.55)**2)))
    box('bd',(S,S,.10),(0,0,-.10),mat('bd',(.03,.032,.036),.6),.02).parent=e; return e,.30
def slab_permafrost(z,rs):
    m=mat('cer',(.018,.02,.024),.55); rough_noise(m,60,.42,.7,(1,1,1),.25); frost(m,(.80,.90,.98),4.5,.7); vset(m,'frost',.50); e=link(bpy.data.objects.new('e',None))
    for i in range(3):
        for j in range(3): box('t',(S/3-.012,S/3-.012,.22),((i-1)*S/3,(j-1)*S/3,0),m,.015).parent=e
    return e,.30
def slab_burden(z,rs):
    cf=mat('cf',(.018,.02,.023),.26,0,Coat_Weight=1.,Coat_Roughness=.04); e=link(bpy.data.objects.new('e',None)); 
    for s in (-1,1): box('t',(S,S,.05),(0,0,s*.16),cf,.012).parent=e
    q=mat('c',lin('#bcd8ef'),.35,0,Emission_Strength=1.7); bsdf(q).inputs['Emission Color'].default_value=(*lin('#3f9bff'),1); n=11
    for i in range(n):
        c=(i-(n-1)/2)*(S-.08)/n; w=(S-.08)/n*.80
        for s in (-1,1): box('c',(w,.05,.25),(c,s*(S/2-.05),0),q,.01).parent=e; box('c',(.05,w,.25),(s*(S/2-.05),c,0),q,.01).parent=e
    box('in',(S*.9,S*.9,.26),(0,0,0),cf,.01).parent=e; return e,.40
def slab_amends(z,rs):
    g=mat('gel',lin('#2f78ad'),.16,0,Subsurface_Weight=.85,Subsurface_Radius=(.25,.38,.5),Subsurface_Scale=.4,Coat_Weight=.6,Coat_Roughness=.06); e=link(bpy.data.objects.new('e',None)); box('g',(S,S,.17),(0,0,0),g,.05,5).parent=e; r=mat('r',lin('#9fcbe8'),.3,0,Coat_Weight=.6)
    for q in range(3): u=np.linspace(0,1,40); y0=-.5+q*.45; c=curves('sc',1,40,r,.0075); w=np.cumsum(rs.normal(0,.02,40)); setc(c,np.stack([-.75+q*.3+u*1.0,y0+w,np.full(40,.086)],-1)[None]); c.parent=e
    return e,.24
def slab_tithe(z,rs):
    e=link(bpy.data.objects.new('e',None)); P=mat('poly',(.86,.91,.95),.28,0,Transmission_Weight=.55,IOR=1.3,Subsurface_Weight=.4,Subsurface_Radius=(.2,.24,.3)); pg=mat('pig',(.010,.020,.014),.42,0,Coat_Weight=.5); t=brushed((.33,.34,.37),0,.2,.36); g=mat('cv',(.98,.72,.34),.22,1.,Emission_Strength=.55); bsdf(g).inputs['Emission Color'].default_value=(1,.62,.2,1)
    for m,h,zz in ((P,.15,.125),(pg,.06,.018),(g,.022,-.026),(t,.14,-.11)): box('l',(S,S,h),(0,0,zz),m,.008).parent=e
    return e,.42
def slab_hush(z,rs):
    ti=mat('ti',(.42,.45,.49),.34,1.); bl=mat('bl',lin('#2c63a0'),.22,.6,Coat_Weight=.6); e=link(bpy.data.objects.new('e',None)); c=.205; n=int(S/c); c=S/n; A=[];B=[];me=ico('m',bl,2)
    for i in range(n):
        for j in range(n):
            for k in range(2):
                o=np.array([-S/2+i*c,-S/2+j*c,(k-1)*c]); m=o+c/2; b=link(bpy.data.objects.new('m',me)); b.location=m; b.scale=(.046,)*3; b.parent=e
                for q in range(8): A.append(o+c*np.array([q&1,(q>>1)&1,(q>>2)&1])); B.append(m)
    A=np.array(A);B=np.array(B); u=np.linspace(0,1,4)[None,:,None]; h=curves('l',len(A),4,ti,.012); setc(h,A[:,None]*(1-u)+B[:,None]*u); h.parent=e
    for s in (-1,1): box('p',(S+.02,S+.02,.022),(0,0,s*(c+.011)),brushed((.55,.57,.6),0),.006).parent=e
    return e,2*c+.05
def slab_testament(z,rs):
    q=glass('quartz',(.96,.99,1.),1.46); e=link(bpy.data.objects.new('e',None)); box('q',(S,S,.13),(0,0,0),q,.025).parent=e; pal=['#57b8ff','#8a7bff','#46e0d0','#e8f4ff','#ff9ad8']; N=5200; i=np.arange(N); r=np.sqrt((i+60)/(N+60))*(S/2-.10); t=i*2.39996323; P=np.stack([r*np.cos(t),r*np.sin(t),0*t],-1); ci=(np.floor(t*1.7+np.sin(r*30)*2).astype(int))%5; of=np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)]); oc=np.array([(0,0,1),(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,-1)],float)
    for k in range(5): g=P[ci==k]; n=len(g); V=(g[:,None]+oc[None]*(.0045+.0045*(.5+.5*np.sin(t[ci==k]*6+r[ci==k]*9)))[:,None,None]).reshape(-1,3); mesh('mk',V,(of[None]+np.arange(n)[:,None,None]*6).reshape(-1,3),emis('mk',lin(pal[k]),1.7),False).parent=e
    return e,.20
S=1.9
SET={'bulwark':(False,[slab_flinch,slab_halter,slab_relent]),'mirage':(True,[slab_retort,slab_courier,slab_composure]),'hearth':(False,[slab_amends,slab_permafrost,slab_burden]),'vigil':(True,[slab_testament,slab_tithe,slab_hush])}
def make(name):
    def build():
        dark,fs=SET[name]; rs=np.random.RandomState(4); (chamber(power=1.15) if dark else lab()); E_=[f(0,rs) for f in fs]; black=anodised(); st=chrome(.1); cyl('base',1.62,.12,(0,0,.06),black,.03,200); root=link(bpy.data.objects.new('r',None)); R=[]
        for x in (-1,1):
            for y in (-1,1): c=cyl('rod',.028,2.95,(x*(S/2+.10),y*(S/2+.10),1.5),st,.008,32); c.parent=root; c=cyl('cap',.055,.05,(x*(S/2+.10),y*(S/2+.10),2.99),black,.01,32); c.parent=root
        for e,h in E_:
            for x in (-1,1):
                for y in (-1,1): c=cyl('cl',.062,.09,(x*(S/2+.10),y*(S/2+.10),0),black,.012,40); c.parent=e; b=box('lug',(.13,.13,.028),(x*(S/2+.045),y*(S/2+.045),0),black,.006); b.parent=e
            e.parent=root
        if dark: reflector((-3.2,-6.,7.5),(0,0,1.4),9,7,(.42,.60,.84),.55)
        camera((0,-8.6,4.9),(0,0,1.30),60,8,(0,-1.0,1.6)); hs=[h for _,h in E_]; T=sum(hs)
        def up(p,o,t):
            k=p*p*(3-2*p); open_=[2.40,1.55,.62]; z=.22; cl=[]
            for h in reversed(hs): cl.append(z+h/2); z+=h
            cl=cl[::-1]
            for i,(e,h) in enumerate(E_): q=step(.10*(2-i)*.8,.72+.14*(2-i)*0+.28*(1-i*.5),p); e.location=(0,0,mix(open_[i],cl[i],q))
            root.rotation_euler=(0,0,mix(.98,.60,k))
        return up
    return build
