"""Shared studio, materials and geometry helpers for the Hale & Varrick specimen renders."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Matrix, Vector, Euler
TAU=math.tau; PI=math.pi
clamp=lambda v,a=0.,b=1.:max(a,min(b,v))
mix=lambda a,b,k:a+(b-a)*k
def step(a,b,v):
    k=clamp((v-a)/(b-a)); return k*k*(3-2*k)
def nstep(a,b,v):
    k=np.clip((v-a)/(b-a),0,1); return k*k*(3-2*k)
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
INK=lin('#101418'); GRAPH=lin('#4a555e'); STEEL=lin('#bcc8ce'); BENCH=lin('#e3e9ec'); LIMIT=lin('#d9480f'); COLD=lin('#2f5d8c')

# ---------- noise (vectorised gradient noise) ----------
_perm=np.random.RandomState(7).permutation(256); _perm=np.concatenate([_perm,_perm,_perm])
_g=np.random.RandomState(3).normal(size=(256,3)); _g/=np.linalg.norm(_g,axis=1)[:,None]
def noise(P):
    P=np.asarray(P,float); i=np.floor(P).astype(int); f=P-i; i&=255; u=f*f*f*(f*(f*6-15)+10); out=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                h=_perm[_perm[_perm[i[...,0]+dx]+i[...,1]+dy]+i[...,2]+dz]&255
                d=f-np.array([dx,dy,dz]); w=(u[...,0] if dx else 1-u[...,0])*(u[...,1] if dy else 1-u[...,1])*(u[...,2] if dz else 1-u[...,2])
                out=out+w*(d*_g[h]).sum(-1)
    return out
def fbm(P,o=4):
    P=np.asarray(P,float); s=0;a=1
    for k in range(o): s=s+a*noise(P*2**k+k*17.3); a*=.5
    return s

# ---------- render setup ----------
def setup(res=960,samples=64,resy=None,look='AgX - Medium High Contrast',exposure=0.,blur=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene; sc.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.refresh_devices()
    for d in p.devices: d.use=(d.type=='OPTIX')
    c=sc.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    c.use_denoising=True; c.denoiser='OPTIX'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=10; c.diffuse_bounces=3; c.glossy_bounces=5; c.transmission_bounces=10; c.transparent_max_bounces=16; c.volume_bounces=1
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.seed=3
    r=sc.render; r.resolution_x=res; r.resolution_y=resy or res; r.resolution_percentage=100; r.use_persistent_data=True
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.compression=15
    r.use_motion_blur=blur; r.motion_blur_shutter=.5
    sc.view_settings.view_transform='AgX'
    try: sc.view_settings.look=look
    except Exception as e: print('look',e)
    sc.view_settings.exposure=exposure
    w=bpy.data.worlds.new('w'); sc.world=w
    try: w.use_nodes=True
    except Exception: pass
    return sc
def link(o):
    bpy.context.scene.collection.objects.link(o); return o
def world(col,strength):
    bg=next(n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=strength
def camera(loc,target,lens=85,f=None,focus=None):
    cd=bpy.data.cameras.new('c'); cd.lens=lens; cd.sensor_width=36; cd.clip_end=500; o=link(bpy.data.objects.new('c',cd)); o.location=loc
    aim(o,target)
    if f: cd.dof.use_dof=True; cd.dof.aperture_fstop=f; cd.dof.focus_distance=(Vector(focus or target)-Vector(loc)).length
    bpy.context.scene.camera=o; return o
def aim(o,target): o.rotation_euler=(Vector(target)-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
def area(loc,target,size,power,col=(1,1,1),sy=None,vis=False,spread=PI):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=col; l.size=size; l.spread=spread
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=link(bpy.data.objects.new('a',l)); o.location=loc; aim(o,target); o.visible_camera=vis; return o
def point(loc,power,col=(1,1,1),r=.1):
    l=bpy.data.lights.new('p','POINT'); l.energy=power; l.color=col; l.shadow_soft_size=r
    o=link(bpy.data.objects.new('p',l)); o.location=loc; o.visible_camera=False; o.visible_glossy=False; o.visible_transmission=False; return o

# ---------- materials ----------
def mat(name,base=(.8,.8,.8),rough=.4,metal=0.,**kw):
    m=bpy.data.materials.new(name)
    try: m.use_nodes=True
    except Exception: pass
    nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if b is None:
        b=nt.nodes.new('ShaderNodeBsdfPrincipled'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0])
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for k,v in kw.items():
        k=k.replace('_',' ')
        b.inputs[k].default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 and b.inputs[k].type=='RGBA' else v
    m['b']=b.name; return m
def bsdf(m): return m.node_tree.nodes[m['b']]
def node(m,t,**kw):
    n=m.node_tree.nodes.new(t)
    for k,v in kw.items(): setattr(n,k,v)
    return n
def wire(m,a,b): m.node_tree.links.new(a,b)
def coords(m,kind='Object',scale=(1,1,1)):
    t=node(m,'ShaderNodeTexCoord'); mp=node(m,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; wire(m,t.outputs[kind],mp.inputs[0]); return mp.outputs[0]
def rough_noise(m,scale=6,lo=.2,hi=.5,stretch=(1,1,1),bump=0,detail=6,kind='Object'):
    v=coords(m,kind,stretch); n=node(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; wire(m,v,n.inputs['Vector'])
    r=node(m,'ShaderNodeMapRange'); r.inputs['From Min'].default_value=.3; r.inputs['From Max'].default_value=.7; r.inputs['To Min'].default_value=lo; r.inputs['To Max'].default_value=hi
    wire(m,n.outputs[0],r.inputs[0]); wire(m,r.outputs[0],bsdf(m).inputs['Roughness'])
    if bump:
        bp=node(m,'ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; wire(m,n.outputs[0],bp.inputs['Height']); wire(m,bp.outputs[0],bsdf(m).inputs['Normal'])
    return n
def emis(name,col,strength):
    m=bpy.data.materials.new(name)
    try: m.use_nodes=True
    except Exception: pass
    nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0])
    e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=strength; m['e']=e.name; return m
def eset(m,col=None,strength=None):
    e=m.node_tree.nodes[m['e']]
    if col is not None: e.inputs[0].default_value=(*col,1)
    if strength is not None: e.inputs[1].default_value=strength
def soft_emis(name,col,strength,power=2.):
    """Emission that fades towards the silhouette: beams, glows."""
    m=emis(name,col,strength); nt=m.node_tree; e=nt.nodes[m['e']]; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; inv=nt.nodes.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; nt.links.new(lw.outputs['Facing'],inv.inputs[1])
    pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=power; nt.links.new(inv.outputs[0],pw.inputs[0])
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ad=nt.nodes.new('ShaderNodeAddShader'); ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=strength; nt.links.new(pw.outputs[0],ml.inputs[0]); nt.links.new(ml.outputs[0],e.inputs[1])
    nt.links.new(e.outputs[0],ad.inputs[0]); nt.links.new(tr.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],o.inputs[0]); m['s']=ml.name; return m
def sset(m,strength): m.node_tree.nodes[m['s']].inputs[1].default_value=strength
def anodised(): m=mat('anod',lin('#1b2126'),.38,.0,Coat_Weight=.25,Coat_Roughness=.25); rough_noise(m,40,.32,.46); return m
def brushed(col=(.62,.65,.68),axis=2,lo=.16,hi=.34):
    m=mat('brushed',col,.25,1.); s=[60,60,60]; s[axis]=1.2; rough_noise(m,1.6,lo,hi,tuple(s),.03); return m
def chrome(rough=.06): return mat('chrome',(.78,.8,.82),rough,1.)

# ---------- geometry ----------
def obj(name,me,m=None):
    o=link(bpy.data.objects.new(name,me))
    if m: me.materials.append(m)
    return o
def mesh(name,V,F,m=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V,float).tolist(),[],[tuple(map(int,f)) for f in F])
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    me.update(); return obj(name,me,m)
def setv(o,V):
    o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); o.data.update()
def box(name,size,loc=(0,0,0),m=None,bevel=.02,seg=3,rot=(0,0,0)):
    me=bpy.data.meshes.new(name); b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=size,verts=b.verts)
    if bevel: bmesh.ops.bevel(b,geom=b.edges[:]+b.verts[:],offset=min(bevel,min(size)*.45),segments=seg,profile=.7,affect='EDGES')
    b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o=obj(name,me,m); o.location=loc; o.rotation_euler=rot
    if bevel: sharp(o)
    return o
def sharp(o,ang=35):
    try: o.data.set_sharp_from_angle(angle=math.radians(ang))
    except Exception: pass
def lathe(name,prof,m=None,seg=96,loc=(0,0,0),rot=(0,0,0),ang=32):
    """prof: [(r,z)...] bottom to top."""
    prof=np.array(prof,float); a=np.linspace(0,TAU,seg,endpoint=False); n=len(prof)
    V=np.stack([np.outer(prof[:,0],np.cos(a)),np.outer(prof[:,0],np.sin(a)),np.repeat(prof[:,1:2],seg,1)],-1).reshape(-1,3)
    F=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]
    o=mesh(name,V,F,m); o.location=loc; o.rotation_euler=rot; sharp(o,ang); return o
def cyl(name,r,h,loc=(0,0,0),m=None,bevel=.02,seg=96,rot=(0,0,0)):
    b=min(bevel,r*.4,h*.4); q=[(b*(1-math.sin(t)),b*(1-math.cos(t))) for t in np.linspace(0,PI/2,5)]
    prof=[(1e-4,-h/2)]+[(r-b+b*math.sin(t),-h/2+b*(1-math.cos(t))) for t in np.linspace(0,PI/2,5)]+[(r-b+b*math.cos(t),h/2-b+b*math.sin(t)) for t in np.linspace(0,PI/2,5)]+[(1e-4,h/2)]
    return lathe(name,prof,m,seg,loc,rot)
def sphere(name,r,loc=(0,0,0),m=None,seg=64,ring=32):
    me=bpy.data.meshes.new(name); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=ring,radius=r); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o=obj(name,me,m); o.location=loc; return o
def gridF(nu,nv,close_u=False,off=0):
    F=[]
    for i in range(nu if close_u else nu-1):
        for j in range(nv-1):
            a=off+i*nv+j; b=off+((i+1)%nu)*nv+j; F.append((a,b,b+1,a+1))
    return F
def curves(name,n,k,m,radius=.01):
    """n hair curves with k points each. Returns object; use setc to move them."""
    cu=bpy.data.hair_curves.new(name); cu.add_curves([k]*n); o=link(bpy.data.objects.new(name,cu)); cu.materials.append(m)
    at=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',np.full(n*k,radius,np.float32)); return o
def setc(o,P,R=None):
    cu=o.data; cu.attributes['position'].data.foreach_set('vector',np.asarray(P,np.float32).ravel())
    if R is not None: cu.attributes['radius'].data.foreach_set('value',np.broadcast_to(np.asarray(R,np.float32),np.asarray(P).shape[:-1]).ravel().astype(np.float32))
    cu.update_tag()
def shards(name,n,m,size=.05,seed=1):
    """n irregular splinters in one mesh. Returns (object, place(centres, rotations, scale))."""
    r=np.random.RandomState(seed); base=np.array([[1,0,-.4],[-.6,.8,-.4],[-.5,-.8,-.3],[.1,.05,.9]]); T=base[None]*r.uniform(.4,1.3,(n,4,3))*size*r.uniform(.35,1.3,(n,1,1))
    F=[(a+i*4,b+i*4,c+i*4) for i in range(n) for a,b,c in ((0,1,3),(1,2,3),(2,0,3),(0,2,1))]
    o=mesh(name,T.reshape(-1,3),F,m,False); ax=r.normal(size=(n,3)); ax/=np.linalg.norm(ax,axis=1)[:,None]
    def place(C,ang,s=1.):
        c=np.cos(ang)[:,None,None]; sn=np.sin(ang)[:,None,None]; K=ax[:,None,:]; V=T*np.reshape(s,(-1,1,1))
        W=V*c+np.cross(np.broadcast_to(K,V.shape),V)*sn+K*(V*K).sum(-1,keepdims=True)*(1-c); setv(o,(W+C[:,None,:]).reshape(-1,3))
    return o,place
def ballistic(P0,V0,t,g=9.8,floor=0.,bounce=.3,drag=.0):
    """Positions of thrown pieces at time t, with one soft bounce on the floor."""
    P=P0+V0*t; P[:,2]=P0[:,2]+V0[:,2]*t-.5*g*t*t
    hit=(V0[:,2]+np.sqrt(np.maximum(V0[:,2]**2+2*g*np.maximum(P0[:,2]-floor,0),0)))/g; late=t>hit; vz=(g*hit-V0[:,2])*bounce; tt=t-hit
    z2=floor+np.maximum(vz*tt-.5*g*tt*tt,0); slide=np.minimum(tt,.35); P2=P0+V0*(hit+slide*.35)[:,None]; P2[:,2]=z2
    return np.where(late[:,None],P2,P)
def text(s,size,loc,rot,m,extrude=.002,align='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=extrude; c.align_x=align; c.align_y='CENTER'
    f=os.path.join(os.path.dirname(__file__),'plex.ttf')
    if os.path.exists(f): c.font=bpy.data.fonts.load(f,check_existing=True)
    o=link(bpy.data.objects.new('t',c)); c.materials.append(m); o.location=loc; o.rotation_euler=rot; return o
def smooth_remesh(o,voxel=.02,it=6):
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=voxel; r.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH'); s.iterations=it; s.factor=.5; return o
def tubes(P,R,seg=10):
    """P (n,k,3), R (n,k): closed tapered tubes. Returns V,F."""
    n,k,_=P.shape; T=np.gradient(P,axis=1); T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9; up=np.where(np.abs(T[...,2:3])>.9,[1.,0,0],[0,0,1.]); A=np.cross(T,up); A/=np.linalg.norm(A,axis=2,keepdims=True)+1e-9; B=np.cross(T,A)
    a=np.linspace(0,TAU,seg,endpoint=False); V=P[:,:,None]+R[:,:,None,None]*(A[:,:,None]*np.cos(a)[None,None,:,None]+B[:,:,None]*np.sin(a)[None,None,:,None]); V=V.reshape(-1,3); F=[]
    for i in range(n):
        o=i*k*seg
        F+=[(o+j*seg+q,o+j*seg+(q+1)%seg,o+(j+1)*seg+(q+1)%seg,o+(j+1)*seg+q) for j in range(k-1) for q in range(seg)]
        F+=[tuple(o+q for q in range(seg))[::-1],tuple(o+(k-1)*seg+q for q in range(seg))]
    return V,F

# ---------- the two rooms ----------
def lab(floor=0.,col='#e2e8eb',key=900,depth=5.,power=1.):
    """Light room: seamless white-grey cove, large soft key from above left, cool rim."""
    n=24; y=[-14]+[depth]+[depth+3*math.sin(t) for t in np.linspace(0,PI/2,n)]+[depth+3]; z=[0,0]+[3-3*math.cos(t) for t in np.linspace(0,PI/2,n)]+[20]
    V=[(x,yy,zz+floor) for yy,zz in zip(y,z) for x in (-22,22)]; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(y)-1)]
    m=mat('cove',lin(col),.34,0); rough_noise(m,1.4,.26,.42); mesh('cove',V,F,m)
    world((.86,.93,1.),.40*power)
    area((-4.8,-3.2,7.5),(0,0,1),3.6,key*1.55*power,(1,.985,.96)); area((5.5,1.5,4.5),(0,0,1),1.2,420*power,(.8,.9,1),sy=5); area((0,-8,3),(0,0,1.2),5,150*power)
def chamber(floor=0.,col='#14191d',power=1.,rim=(.62,.8,1.)):
    """Dark room: the specimen supplies most of the light."""
    n=24; depth=5; y=[-14,depth]+[depth+3*math.sin(t) for t in np.linspace(0,PI/2,n)]+[depth+3]; z=[0,0]+[3-3*math.cos(t) for t in np.linspace(0,PI/2,n)]+[20]
    V=[(x,yy,zz+floor) for yy,zz in zip(y,z) for x in (-22,22)]; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(y)-1)]
    m=mat('cove',lin(col),.3,0); rough_noise(m,2.2,.24,.33); mesh('cove',V,F,m); world((.5,.65,.8),.06*power)
    area((-5,2.5,5.5),(0,0,1.1),1.,620*power,rim,sy=5); area((5.5,2.2,4),(0,0,1.1),.8,520*power,rim,sy=5); area((-2,-5,8),(0,0,1),3,330*power,(1,.97,.93)); area((0,4.6,3.2),(0,9,2.2),5,80*power,rim)

# ---------- shared shader tricks ----------
def value(m,name,v=0.):
    n=node(m,'ShaderNodeValue'); n.outputs[0].default_value=v; m['v_'+name]=n.name; return n.outputs[0]
def vset(m,name,v): m.node_tree.nodes[m['v_'+name]].outputs[0].default_value=v
def frost(m,white=(.86,.92,.97),scale=5,rough=.75):
    """Adds a creeping frost cover, driven by vset(m,'frost',0..1)."""
    b=bsdf(m); v=value(m,'frost'); n=node(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=9; wire(m,coords(m),n.inputs['Vector'])
    a=node(m,'ShaderNodeMath',operation='ADD'); wire(m,n.outputs[0],a.inputs[0]); wire(m,v,a.inputs[1])
    r=node(m,'ShaderNodeMapRange'); r.inputs['From Min'].default_value=.72; r.inputs['From Max'].default_value=1.12; wire(m,a.outputs[0],r.inputs[0])
    for sock,B in (('Base Color',(*white,1)),('Roughness',rough),('Metallic',0.)):
        s=b.inputs[sock]; old=s.links[0].from_socket if s.links else None; mx=node(m,'ShaderNodeMix'); col=sock=='Base Color'; mx.data_type='RGBA' if col else 'FLOAT'; ia,ib,io=(6,7,2) if col else (2,3,0)
        mx.inputs[ia].default_value=s.default_value; mx.inputs[ib].default_value=B; wire(m,r.outputs[0],mx.inputs[0])
        if old: wire(m,old,mx.inputs[ia])
        wire(m,mx.outputs[io],s)
def rings(m,scale=70,lo=.16,hi=.36,bump=.04):
    """Turned metal: roughness follows the radius."""
    t=node(m,'ShaderNodeTexCoord'); s=node(m,'ShaderNodeVectorMath',operation='LENGTH'); wire(m,t.outputs['Object'],s.inputs[0]); n=node(m,'ShaderNodeTexNoise'); n.noise_dimensions='1D'; n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=3; wire(m,s.outputs['Value'],n.inputs['W'])
    r=node(m,'ShaderNodeMapRange'); r.inputs['From Min'].default_value=.3; r.inputs['From Max'].default_value=.7; r.inputs['To Min'].default_value=lo; r.inputs['To Max'].default_value=hi; wire(m,n.outputs[0],r.inputs[0]); wire(m,r.outputs[0],bsdf(m).inputs['Roughness'])
    bp=node(m,'ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; wire(m,n.outputs[0],bp.inputs['Height']); wire(m,bp.outputs[0],bsdf(m).inputs['Normal']); return m
def hair_two(m,a,b,rough=.35):
    """Colour varies from strand to strand."""
    h=node(m,'ShaderNodeHairInfo'); r=node(m,'ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].color=(*b,1); wire(m,h.outputs['Random'],r.inputs[0]); wire(m,r.outputs[0],bsdf(m).inputs['Base Color']); return m
def heat_mat(name,base=(.05,.05,.055),rough=.45,metal=0.,gain=1.,power=2.2):
    """Glows like a black body. Vertex attribute 'T' holds kelvin / 1000."""
    m=mat(name,base,rough,metal); a=node(m,'ShaderNodeAttribute',attribute_name='T'); k=node(m,'ShaderNodeMath',operation='MULTIPLY'); k.inputs[1].default_value=1000; wire(m,a.outputs['Fac'],k.inputs[0])
    bb=node(m,'ShaderNodeBlackbody'); wire(m,k.outputs[0],bb.inputs[0]); wire(m,bb.outputs[0],bsdf(m).inputs['Emission Color'])
    sb=node(m,'ShaderNodeMath',operation='SUBTRACT'); sb.inputs[1].default_value=.55; wire(m,a.outputs['Fac'],sb.inputs[0]); mxx=node(m,'ShaderNodeMath',operation='MAXIMUM'); mxx.inputs[1].default_value=0.; wire(m,sb.outputs[0],mxx.inputs[0]); d=node(m,'ShaderNodeMath',operation='DIVIDE'); d.inputs[1].default_value=1.35; wire(m,mxx.outputs[0],d.inputs[0]); q=node(m,'ShaderNodeMath',operation='POWER'); q.inputs[1].default_value=power; wire(m,d.outputs[0],q.inputs[0])
    g=node(m,'ShaderNodeMath',operation='MULTIPLY'); g.inputs[1].default_value=gain; wire(m,q.outputs[0],g.inputs[0]); wire(m,g.outputs[0],bsdf(m).inputs['Emission Strength']); return m
def setT(o,T):
    me=o.data; a=me.attributes.get('T') or me.attributes.new('T','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(T,np.float32).ravel()); me.update_tag()
def key(o,path,vals,frames):
    for v,f in zip(vals,frames): setattr(o,path,v); o.keyframe_insert(path,frame=f)
def weight(r,m,label=None,lm=None,loc=(0,0,0)):
    """Calibration weight with a knob."""
    o=lathe('weight',[(1e-4,0),(r-.03,0),(r,.03),(r,r*1.75),(r-.04,r*1.82),(r*.36,r*1.9),(r*.27,r*2.02),(r*.27,r*2.12),(r*.42,r*2.24),(r*.44,r*2.4),(r*.34,r*2.52),(1e-4,r*2.56)],m,80,loc)
    if label:
        t=text(label,r*(.62 if len(label)<4 else .50),(0,0,0),(0,0,0),lm,.0008); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); q=V[:,0]/r; R_=r+.0015+V[:,2]; me.vertices.foreach_set('co',np.stack([R_*np.sin(q),-R_*np.cos(q),V[:,1]+r*.92],-1).astype(np.float32).ravel()); me.update(); bpy.data.objects.remove(t); l=link(bpy.data.objects.new('lab',me)); l.parent=o
    return o
def glass(name='glass',col=(1,1,1),ior=1.45,rough=0.):
    """Clear glass that lets lamp light through, so that things behind it are lit."""
    m=mat(name,col,rough,0,Transmission_Weight=1.,IOR=ior); nt=m.node_tree; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); lp=node(m,'ShaderNodeLightPath'); t=node(m,'ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*[.55+.45*c for c in col],1); mx=node(m,'ShaderNodeMixShader')
    a=node(m,'ShaderNodeMath',operation='MAXIMUM'); wire(m,lp.outputs['Is Shadow Ray'],a.inputs[0]); wire(m,lp.outputs['Is Diffuse Ray'],a.inputs[1]); wire(m,a.outputs[0],mx.inputs[0]); wire(m,bsdf(m).outputs[0],mx.inputs[1]); wire(m,t.outputs[0],mx.inputs[2]); wire(m,mx.outputs[0],o.inputs[0]); return m
def edge_emis(name,col,strength,power=3.,attr=None):
    """Emission that is brightest at the silhouette: thin luminous gas shells."""
    m=emis(name,col,strength); nt=m.node_tree; e=nt.nodes[m['e']]; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
    pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=power; nt.links.new(lw.outputs['Facing'],pw.inputs[0]); ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=strength; nt.links.new(pw.outputs[0],ml.inputs[0]); out=ml.outputs[0]
    if attr: at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name=attr; m2=nt.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY'; nt.links.new(out,m2.inputs[0]); nt.links.new(at.outputs['Fac'],m2.inputs[1]); out=m2.outputs[0]
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ad=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(out,e.inputs[1]); nt.links.new(e.outputs[0],ad.inputs[0]); nt.links.new(tr.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],o.inputs[0]); m['s']=ml.name; return m
def setA(o,name,T):
    me=o.data; a=me.attributes.get(name) or me.attributes.new(name,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(T,np.float32).ravel()); me.update_tag()
def ico(name,m,sub=2):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(m); return me
def dots(name,n,m):
    """n small spheres. place(P, r) moves them."""
    me=ico(name,m,2); O=[link(bpy.data.objects.new(name,me)) for _ in range(n)]
    def place(P,R):
        for o,p,r in zip(O,P,R): o.location=p; r=max(float(r),1e-4); o.scale=(r,r,r); o.hide_render=r<2e-4
    return O,place
def vol(name,size,loc,density=1.,scale=1.4,col=(1,1,1),detail=4,aniso=.35,soft=.35):
    """Box of drifting fog. vset(m,'d',..) density, 'cov' coverage, 'x','z','w' drift."""
    m=bpy.data.materials.new(name)
    try: m.use_nodes=True
    except Exception: pass
    nt=m.node_tree; nt.nodes.clear(); o=node(m,'ShaderNodeOutputMaterial'); pv=node(m,'ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(*col,1); pv.inputs['Anisotropy'].default_value=aniso; wire(m,pv.outputs[0],o.inputs['Volume'])
    tc=node(m,'ShaderNodeTexCoord'); cb=node(m,'ShaderNodeCombineXYZ'); wire(m,value(m,'x'),cb.inputs[0]); wire(m,value(m,'y'),cb.inputs[1]); wire(m,value(m,'z'),cb.inputs[2]); ad=node(m,'ShaderNodeVectorMath',operation='ADD'); wire(m,tc.outputs['Object'],ad.inputs[0]); wire(m,cb.outputs[0],ad.inputs[1]); n=node(m,'ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=.55; wire(m,ad.outputs[0],n.inputs['Vector']); wire(m,value(m,'w'),n.inputs['W'])
    a=node(m,'ShaderNodeMath',operation='ADD'); wire(m,n.outputs[0],a.inputs[0]); wire(m,value(m,'cov'),a.inputs[1]); r=node(m,'ShaderNodeMapRange'); r.inputs['From Min'].default_value=.5; r.inputs['From Max'].default_value=.5+soft; wire(m,a.outputs[0],r.inputs[0])
    # fade towards the walls of the box
    g=node(m,'ShaderNodeVectorMath',operation='ABSOLUTE'); wire(m,tc.outputs['Object'],g.inputs[0]); sp=node(m,'ShaderNodeSeparateXYZ'); wire(m,g.outputs[0],sp.inputs[0]); out=r.outputs[0]
    for k in range(3):
        f=node(m,'ShaderNodeMapRange'); f.inputs['From Min'].default_value=size[k]/2; f.inputs['From Max'].default_value=size[k]/2*(.45 if k<2 else .08); wire(m,sp.outputs[k],f.inputs[0]); q=node(m,'ShaderNodeMath',operation='MULTIPLY'); wire(m,out,q.inputs[0]); wire(m,f.outputs[0],q.inputs[1]); out=q.outputs[0]
    q=node(m,'ShaderNodeMath',operation='MULTIPLY'); wire(m,out,q.inputs[0]); wire(m,value(m,'d',density),q.inputs[1]); wire(m,q.outputs[0],pv.inputs['Density']); b=box(name,size,loc,m,0); 
    c=bpy.context.scene.cycles; 
    for k_,v_ in (('volume_biased',True),('volume_step_rate',2.),('volume_max_steps',64)):
        try: setattr(c,k_,v_)
        except Exception: pass
    return b,m

def reflector(loc,target,w,h,col,strength):
    """A soft-edged light panel that only mirrors can see."""
    m=emis('rf',col,strength); nt=m.node_tree; e=nt.nodes[m['e']]; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='T'; ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=strength; nt.links.new(at.outputs['Fac'],ml.inputs[0]); nt.links.new(ml.outputs[0],e.inputs[1])
    u=np.linspace(-.5,.5,40); X,Y=np.meshgrid(u,u,indexing='ij'); o=mesh('rf',np.stack([X*w,Y*h,0*X],-1).reshape(-1,3),gridF(40,40),m); setA(o,'T',np.exp(-((X/.26)**2+(Y/.24)**2))); o.location=loc; aim(o,target); o.visible_camera=False; o.visible_diffuse=False; o.visible_shadow=False; return o
