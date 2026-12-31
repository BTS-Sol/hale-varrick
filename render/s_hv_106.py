"""Flinch: a steel ball strikes an impact fluid three times, faster each time. The last strike is past the point."""
from hvlib import *
CFG=dict(load=100,fail=34,fps=30)
R=1.42; ZF=1.12; BR=.36
def build():
    lab(); rs=np.random.RandomState(12); black=anodised(); st=chrome(.05); white=mat('w',(.85,.87,.88),.5); fl=mat('fluid',lin('#a9bccb'),.10,.0,Coat_Weight=1.,Coat_Roughness=.03,Subsurface_Weight=.35,Subsurface_Radius=(.12,.16,.2)); glass=globals()['glass']('tank',(.97,.99,1),1.12)
    jam=value(fl,'jam'); at=node(fl,'ShaderNodeAttribute',attribute_name='jam'); mx=node(fl,'ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*lin('#a9bccb'),1); mx.inputs[7].default_value=(*lin('#f1f5f7'),1); wire(fl,at.outputs['Fac'],mx.inputs[0]); wire(fl,mx.outputs[2],bsdf(fl).inputs['Base Color']); mr=node(fl,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.08; mr.inputs['To Max'].default_value=.62; wire(fl,at.outputs['Fac'],mr.inputs[0]); wire(fl,mr.outputs[0],bsdf(fl).inputs['Roughness'])
    na,nr=360,150; a=np.linspace(0,TAU,na,endpoint=False); q=np.linspace(0,1,nr); r=(q**1.35)*R; A,Q=np.meshgrid(a,r,indexing='ij'); side=np.linspace(0,1,8)[1:]; n=na*nr
    F=[f[::-1] for f in gridF(na,nr,True)]; F+= [(n+i,n+((i+1)%na),((i+1)%na)*nr+nr-1,i*nr+nr-1) for i in range(na)]+[tuple(n+i for i in range(na))[::-1]]
    ob=mesh('fluid',np.zeros((n+na,3)),F,fl); sharp(ob,50); ob.data.attributes.new('jam','FLOAT','POINT'); rim=np.stack([R*np.cos(a),R*np.sin(a),np.full(na,.24)],-1)
    lathe('tank',[(R+.012,.2),(R+.012,1.52),(R+.03,1.55),(R+.07,1.55),(R+.085,1.52),(R+.085,.2)],glass,160); lathe('base',[(1e-4,.0),(R+.22,0),(R+.26,.03),(R+.26,.2),(R+.22,.235),(1e-4,.236)],black,160); lathe('ring',[(R+.09,.22),(R+.15,.22),(R+.15,.30),(R+.09,.30)],st,160)
    text('HV-106',.13,(0,-(R+.262),.12),(PI/2,0,0),white)
    e=link(bpy.data.objects.new('e',None)); sphere('ball',BR,(0,0,0),st,96,48).parent=e; cyl('rod',.075,5,(0,0,BR+2.4),st,.01).parent=e; cyl('col',.17,.34,(0,0,BR+.32),black,.03).parent=e
    nzj=fbm(np.stack([np.cos(A)*3*(Q+.2),np.sin(A)*3*(Q+.2),Q*2],-1),4); cr=np.abs(noise(np.stack([np.cos(A)*4.5,np.sin(A)*4.5,Q*1.1+5],-1))); ridges=np.exp(-(cr/.05)**2)
    nd=150; dr=mesh('drops',np.zeros((1,3)),[],fl); th=rs.uniform(0,TAU,nd); sp=rs.uniform(.5,1.7,nd); vz=rs.uniform(2.2,5.4,nd); dsz=rs.uniform(.012,.045,nd); D0=np.stack([.42*np.cos(th),.42*np.sin(th),np.full(nd,ZF+.05)],-1); DV=np.stack([sp*np.cos(th),sp*np.sin(th),vz],-1)
    me=bpy.data.meshes.new('d'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(fl); DR=[link(bpy.data.objects.new('d',me)) for _ in range(nd)]
    camera((1.5,-7.4,3.7),(0,0,1.32),62,5.6,(0,-.4,1.2))
    S=[(0.,.40,.62),(.40,.70,.24),(.70,1.001,.055)]   # start, end, depth of each strike
    def state(p):
        for k,(s,e_,d) in enumerate(S):
            if p<e_: break
        f=(p-s)/(e_-s); top=1.05
        if k==0: y=mix(.62,-d,step(.10,.50,f)) if f<.52 else mix(-d,top,step(.56,1.,f)); hard=0
        elif k==1: y=mix(top,-d,clamp((f-.20)/.22)**2.2) if f<.42 else mix(-d,top,step(.55,1.,f)); hard=.55*clamp((f-.38)/.05)*(1-step(.55,.85,f))
        else: y=mix(top,-d,clamp((f-.34)/.12)**2.4) if f<.46 else -d+.012*abs(math.sin((f-.46)*70))*math.exp(-(f-.46)*14); hard=clamp((f-.43)/.04)
        return k,f,y,hard
    def up(p,o,t):
        late=max(o,0); k,f,y,hard=state(p) if not late else (3,late,-.055-min(1.0*0+2.6*late,.50),max(0,1-late*7)); cz=ZF+BR+y; e.location=(0,0,cz)
        pen=max(0,-y); h=np.zeros_like(Q); J=np.zeros_like(Q); rc=math.sqrt(max(1e-6,BR**2-(BR-min(pen,BR))**2)) if pen<BR else BR
        inside=Q<rc
        if k==0 or late:
            ball=np.where(Q<BR,(cz-np.sqrt(np.maximum(BR**2-Q**2,0)))-ZF,0.)
            depth=pen; closed=step(BR*1.25,BR*1.9,depth) if not late else 0
            wall=-depth*.55*np.exp(-np.maximum(Q-rc,0)/.17)*(1 if depth<BR else max(0,1-(depth-BR)/.34)); h=np.where(inside,np.minimum(ball,0),wall)
            up_=f>.55 and k==0
            if up_:  # drawn thread as the ball leaves
                g=clamp((f-.55)/.35); h=np.maximum(h,0)*0+ (-.10*np.exp(-(Q/.35)**2)*(1-g))+(.55*g*(1-g)*2.2)*np.exp(-(Q/.075)**1.3)+ .03*np.sin(Q*13-g*16)*np.exp(-Q*1.4)*(1-g*.4)
                if y<0: h=np.where(inside,np.minimum(ball,0),wall)
            h+=.012*np.sin(Q*14-t*9)*np.exp(-Q*1.6)*(1 if k==0 else 0)
        elif pen>0 or hard>0:
            ball=(cz-np.sqrt(np.maximum(BR**2-np.minimum(Q,BR)**2,0)))-ZF; crater=-pen*np.exp(-np.maximum(Q-rc,0)/.12)*.8; h=np.where(inside,np.minimum(ball,0),crater); reach=.95 if k==2 else .55; J=hard*np.exp(-(Q/reach)**3); 
            lift=.055*np.exp(-((Q-rc-.16)/.12)**2); h=h+J*(lift*(1+nzj)+.035*nzj*(Q>rc)-.05*ridges*(Q>rc*1.05)*nstep(0,.15,Q-rc))
            if y>.05: h=np.where(Q<9,-pen*0-.10*hard*np.exp(-(Q/.26)**2)+J*(.035*nzj-.05*ridges),h)
            J=J*(.75+.5*nzj)
        X=Q.copy()
        if late:   # crown
            g=late; rad=.44+1.25*g*math.exp(-g*1.1); H=max(0,3.1*g-5.6*g*g)*1.05; w=.075+.05*g; tip=1+.55*np.sin(A*17+3*np.sin(A*3))+.25*np.sin(A*31); pr=np.exp(-np.abs((Q-rad)/w)**1.6); h=np.where(inside,h,h*.6)+H*pr*(.75+.35*tip*nstep(0,.35,H)); X=Q+.30*H*pr; h+=.05*np.sin((Q-rad)*16)*np.exp(-np.abs(Q-rad)*2.2)*min(1,g*4)*(Q>rad); J=np.exp(-(Q/.95)**3)*max(0,1-late*5)
        edge=nstep(0,.10,R-Q); h*=np.where(Q>R-.10,edge,1); X=np.minimum(X,R); V=np.stack([X*np.cos(A),X*np.sin(A),ZF+h],-1).reshape(-1,3); setv(ob,np.concatenate([V,rim])); ob.data.attributes['jam'].data.foreach_set('value',np.concatenate([np.clip(J,0,1).ravel(),np.zeros(na)]).astype(np.float32))
        P=D0+DV*late; P[:,2]=D0[:,2]+DV[:,2]*late-4.9*late*late
        for i,ob_ in enumerate(DR):
            ok=late>0 and P[i,2]>ZF and (P[i,0]**2+P[i,1]**2)<4.6 ; ob_.location=P[i] if ok else (0,0,-9); s=dsz[i]; ob_.scale=(s,s,s*(1+.25*math.sin(late*30+i)))
    return up
