"""Verdict: a carbide chisel on an unsupported edge of black nanodiamond."""
from hvlib import *
CFG=dict(load=72,fail=34,fps=30,bounces=14)
def build():
    lab(); rs=np.random.RandomState(2); dia=mat('dia',(.006,.007,.009),.09,0,IOR=1.48,Coat_Weight=.0)
    v=node(dia,'ShaderNodeTexVoronoi',feature='F1'); v.inputs['Scale'].default_value=34; wire(dia,coords(dia),v.inputs['Vector']); sub=node(dia,'ShaderNodeVectorMath',operation='SUBTRACT'); sub.inputs[1].default_value=(.5,.5,.5); wire(dia,v.outputs['Color'],sub.inputs[0]); sc=node(dia,'ShaderNodeVectorMath',operation='SCALE'); sc.inputs['Scale'].default_value=.035; wire(dia,sub.outputs[0],sc.inputs[0]); ge=node(dia,'ShaderNodeNewGeometry'); ad=node(dia,'ShaderNodeVectorMath',operation='ADD'); wire(dia,ge.outputs['Normal'],ad.inputs[0]); wire(dia,sc.outputs[0],ad.inputs[1]); nm=node(dia,'ShaderNodeVectorMath',operation='NORMALIZE'); wire(dia,ad.outputs[0],nm.inputs[0]); wire(dia,nm.outputs[0],bsdf(dia).inputs['Normal'])
    copper=brushed((.72,.44,.32),0,.2,.36); black=anodised(); st=chrome(.1); tool=brushed((.42,.44,.47),2,.12,.26); white=mat('w',(.85,.87,.88),.5)
    x0,x1,y0,z0,h=-1.75,1.55,.78,1.02,.98; ny,nz=70,54
    y=np.linspace(-y0,y0,ny); z=np.linspace(0,h,nz); Y,Z=np.meshgrid(y,z,indexing='ij'); fx=.55+.34*((h-Z)/h)**.65*1.0-.42*((Y+.2)/y0)**2*.35+.075*fbm(np.stack([Y*2.2,Z*2.2,Y*0],-1),5)+.028*np.sin(18*np.hypot(Y*.8,h-Z))*np.exp(-1.2*np.hypot(Y,h-Z))
    def part(name,left):
        """A block whose inner face is the fracture surface. Every other face is swept from its rim."""
        nx=26; s=np.linspace(0,1,nx); xa=np.full_like(fx,x0) if left else fx; xb=fx if left else np.full_like(fx,x1); X=xa[...,None]+(xb-xa)[...,None]*s; V=np.stack([X,np.broadcast_to(Y[...,None],X.shape),np.broadcast_to(Z[...,None],X.shape)],-1); idx=np.arange(X.size).reshape(X.shape); F=[]
        def q(G,flip):
            a=np.stack([G[:-1,:-1],G[1:,:-1],G[1:,1:],G[:-1,1:]],-1).reshape(-1,4); F.extend(map(tuple,a[:,::-1] if flip else a))
        q(idx[:,:,0],True);q(idx[:,:,-1],False);q(idx[0],False);q(idx[-1],True);q(idx[:,0],True);q(idx[:,-1],False)
        o=mesh(name,V.reshape(-1,3),F,dia); sharp(o,28); return o
    body=part('body',True); chip=part('chip',False); body.location=(0,0,z0); 
    # origin of the chip at its centre so that it tumbles properly
    c=np.array([1.12,0,h/2]); W=np.empty(len(chip.data.vertices)*3); chip.data.vertices.foreach_get('co',W); setv(chip,W.reshape(-1,3)-c); chip.rotation_mode='XYZ'; C0=c+np.array([0,0,z0])
    box('copper',(2.35,1.7,.5),(-.62,0,z0-.25),copper,.03); box('base',(2.9,2.0,.54),(-.62,0,.27),black,.04); text('HV-104',.2,(-1.45,-1.003,.27),(PI/2,0,0),white)
    for x in (-1.85,.6): cyl('b',.07,.07,(x,-.9,.56),st,.015,6)
    # chisel
    e=link(bpy.data.objects.new('e',None)); t=.30; V=[(-.012,-.5,0),(.012,-.5,0),(t,-.5,.95),(-t,-.5,.95),(t,-.5,1.35),(-t,-.5,1.35)]; V=V+[(a,.5,c_) for a,_,c_ in V]; F=[(0,1,2,3),(3,2,4,5),(7,6,9,8),(8,9,11,10),(1,7,8,2),(2,8,10,4),(6,0,3,9),(9,3,5,11),(0,6,7,1),(5,4,10,11)]
    ch=mesh('chisel',V,F,tool,False); bv=ch.modifiers.new('b','BEVEL'); bv.width=.012; bv.segments=2; ch.parent=e; hd=box('hold',(.95,1.25,.5),(0,0,1.55),black,.05); hd.parent=e; rd=cyl('rod',.27,4,(0,0,3.8),st,.02); rd.parent=e
    for yy in (-.4,.4): q=cyl('b',.06,.06,(-.25,-.63,1.55),st,.015,6,(PI/2,0,0)) if yy<0 else cyl('b',.06,.06,(.25,-.63,1.55),st,.015,6,(PI/2,0,0)); q.parent=e
    n=260; so,place=shards('sp',n,dia,.05,9); k=rs.randint(0,ny*nz,n); P0=np.stack([fx.ravel()[k]+.03,Y.ravel()[k],z0+Z.ravel()[k]],-1); V0=np.stack([rs.uniform(.1,2.6,n),rs.normal(-.7,1.2,n),rs.uniform(-.2,3.0,n)*np.exp(-(h-Z.ravel()[k]))],-1); xt=1.16
    camera((3.9,-7.2,3.15),(.12,0,1.42),66,5.6,(.8,-.7,1.6))
    def up(p,o,t):
        late=max(o,0); gap=.30*step(.07,0,p); open_=.012*step(.86,1,p); 
        e.location=(xt,0,z0+h+gap-.004*p-(min(.30,late*3.2) if late else 0))
        if not late: chip.location=C0+np.array([open_,0,-open_*.6]); chip.rotation_euler=(0,open_*.8,0); place(P0*0-5,np.zeros(n),.01)
        else:
            g=.5*9.8*late**2; zf=.50; zc=C0[2]-g; ang=min(late*2.3,1.0); 
            if zc<zf+.06: 
                th=math.sqrt(2*(C0[2]-zf-.06)/9.8); u=late-th; zc=zf+.06+max(0,.9*u-4.9*u*u)-.06*step(0,.5,u); ang=2.3*th+(PI/2-2.3*th)*step(0,.5,u)
            chip.location=(C0[0]+.05+min(late,.62)*.75,C0[1]-.10*late,max(zc,zf)); chip.rotation_euler=(-.12*min(late*2,1),ang,.10*min(late*2,1)); place(ballistic(P0,V0,late,floor=.02),late*np.linspace(5,26,n))
    return up
