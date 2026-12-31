"""Rigor: a soft sheet hardens on a signal, carries calibration weights, and lets go when the power ends."""
from hvlib import *
CFG=dict(load=108,fail=36,fps=30)
def build():
    lab(); rs=np.random.RandomState(1); black=anodised(); st=chrome(.1); brass=rings(mat('w',(.70,.72,.74),.2,1.),40,.08,.2,.02); white=mat('w',(.85,.87,.88),.5)
    fab=mat('fab',lin('#24486e'),.62,0,Sheen_Weight=.6,Sheen_Roughness=.4); 
    # woven surface and a hexagonal electrode net that lights up under power
    uv=node(fab,'ShaderNodeUVMap'); mp=node(fab,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(150,85,1); wire(fab,uv.outputs[0],mp.inputs[0]); wv=node(fab,'ShaderNodeTexChecker'); wv.inputs['Scale'].default_value=1; wire(fab,mp.outputs[0],wv.inputs[0]); bp=node(fab,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.01; wire(fab,wv.outputs[1],bp.inputs['Height']); wire(fab,bp.outputs[0],bsdf(fab).inputs['Normal'])
    at=node(fab,'ShaderNodeAttribute',attribute_name='hex'); pw=value(fab,'power'); wa=node(fab,'ShaderNodeAttribute',attribute_name='lit'); m1=node(fab,'ShaderNodeMath',operation='MULTIPLY'); m2=node(fab,'ShaderNodeMath',operation='MULTIPLY'); wire(fab,at.outputs['Fac'],m1.inputs[0]); wire(fab,wa.outputs['Fac'],m1.inputs[1]); wire(fab,m1.outputs[0],m2.inputs[0]); wire(fab,pw,m2.inputs[1]); wire(fab,m2.outputs[0],bsdf(fab).inputs['Emission Strength']); bsdf(fab).inputs['Emission Color'].default_value=(*lin('#9fd2ff'),1)
    L,Dp,Zt=1.72,.86,1.72; nu,nv=300,150; u=np.linspace(-L,L,nu); v=np.linspace(-Dp,Dp,nv); X,Y=np.meshgrid(u,v,indexing='ij'); th=.035
    G=gridF(nu,nv); n=nu*nv; F=G+[tuple(n+q for q in f[::-1]) for f in G]
    for i in range(nu-1):
        for j in (0,nv-1): a,b=i*nv+j,(i+1)*nv+j; F.append((a,b,b+n,a+n) if j else (b,a,a+n,b+n))
    sh=mesh('sheet',np.zeros((2*n,3)),F,fab); lay=sh.data.uv_layers.new(name='uv'); idx=np.empty(len(sh.data.loops),int); sh.data.loops.foreach_get('vertex_index',idx); U=np.stack([(X/(2*L)+.5).ravel(),(Y/(2*Dp)+.5).ravel()],-1); U=np.concatenate([U,U]); lay.data.foreach_set('uv',U[idx].ravel())
    s=.155; q=(2/3*X)/s; r=(-1/3*X+math.sqrt(3)/3*Y)/s; cx,cz=q,r; cy=-cx-cz; rx,ry,rz=np.round(cx),np.round(cy),np.round(cz); dx,dy,dz=abs(rx-cx),abs(ry-cy),abs(rz-cz); rx=np.where((dx>dy)&(dx>dz),-ry-rz,rx); rz=np.where(~((dx>dy)&(dx>dz))&(dy<=dz),-rx-ry,rz); ry=-rx-rz
    ax,ay,az=cx-rx,cy-ry,cz-rz; he=np.max(np.abs(np.stack([ax-ay,ay-az,az-ax])),0); hexl=np.clip((he-.86)/.10,0,1); hexl=np.concatenate([hexl.ravel()]*2)
    for nme in ('hex','lit'): sh.data.attributes.new(nme,'FLOAT','POINT')
    sh.data.attributes['hex'].data.foreach_set('value',hexl.astype(np.float32)); phase=noise(np.stack([rx*.7,rz*.7,rx*0+3],-1)); 
    for sgn in (-1,1):
        x=sgn*(L+.10); box('post',(.24,1.5,Zt-.06),(x,0,(Zt-.06)/2),black,.03); box('foot',(.6,1.9,.09),(x,0,.045),black,.02); box('jaw',(.40,1.92,.13),(x-sgn*.05,0,Zt-.075),black,.02); box('jaw2',(.40,1.92,.13),(x-sgn*.05,0,Zt+.085),st,.02)
        for y in (-.75,0,.75): cyl('b',.06,.06,(x,y,Zt+.17),black,.012,6)
    text('HV-105',.15,(-(L+.02),-.755,.62),(PI/2,PI/2*0,0),white,.002)
    lamp=emis('lamp',lin('#bfe2ff'),0.); sphere('lamp',.045,(L+.1,-.98,Zt-.075),lamp,24,12)
    W=[(.23,-.72,-.12,.22,'20'),(.31,.62,.05,.42,'50'),(.40,-.02,.02,.63,'100')]; O=[weight(a,brass,l,black) for a,_,_,_,l in W]
    camera((2.7,-7.3,3.35),(0,0,1.42),62,5.6,(0,-.5,1.8))
    def up(p,o,t):
        late=max(o,0); on=step(.05,.13,p) if not late else max(0,1-late*9)*(1 if int(late*60)%3 else .3); soft=1-step(.05,.13,p) if not late else step(.02,.16,late)
        wave=.050*np.sin(X*3.1+t*3.2)*np.cos(Y*2.3-t*1.7)+.035*np.sin(X*5.3-t*4.1+Y*2.9)+.02*np.sin(Y*7+t*5); edge=1-(X/L)**2; base=-.10*edge*(1-.3*step(.05,.13,p))
        z=base+wave*edge*(1-step(.05,.13,p))+.030*fbm(np.stack([X*1.6,Y*1.6,X*0+2],-1),3)*edge
        if late:
            g=min(1.32,4.9*late*late+0*late); w=np.zeros_like(X)
            for (a,x,y,_,_) in W: w+=np.exp(-(((np.abs(X-x))/(a+.35))**2.2+(np.abs(Y-y)/(a+.55))**2.2))
            hang=edge**.65; k=min(1,g/1.30); z=z*(1-k)-g*np.clip(.55*hang+.62*w*hang,0,1.06)-.05*k*np.abs(np.sin(X*7+Y*4))*hang*(1-np.clip(w,0,1)); y_=Y*(1-.22*k*hang)
        else: y_=Y
        z=z+Zt+.01; z=np.maximum(z,.10); setv(sh,np.concatenate([np.stack([X,y_,z+th/2],-1).reshape(-1,3),np.stack([X,y_,z-th/2],-1).reshape(-1,3)]))
        front=(p-.05)/.09*2*L*1.25-L*1.1; lit=nstep(0,.35,front-X)*(1+1.6*np.exp(-((front-X)/.25)**2))*(.8+.35*np.sin(t*5+phase*9)); sh.data.attributes['lit'].data.foreach_set('value',np.concatenate([lit.ravel()]*2).astype(np.float32)); vset(fab,'power',2.6*on); eset(lamp,None,14*on)
        for k,((a,x,y,pt,_),ob) in enumerate(zip(W,O)):
            i=np.argmin(abs(u-x)); j=np.argmin(abs(v-y)); zs=z[max(0,i-9):i+9,max(0,j-9):j+9].max()+th/2
            if late: ob.location=(x*(1-.35*step(.1,.8,late)),y_[i,j],zs); ob.rotation_euler=(0,(-1 if x>0 else 1)*(.0 if k==2 else .42)*step(.12,.6,late),0)
            else:
                dtt=(pt-p)/ (1/107)/24; h=4.9*dtt*dtt if dtt>0 else 0; b=0
                if dtt<0: f=-dtt; b=.05*abs(math.sin(f*16))*math.exp(-f*11)
                ob.location=(x,y,zs+h+b); ob.rotation_euler=(0,0,0)
    return up
