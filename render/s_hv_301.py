"""Permafrost: a magnet floats over a cold superconductor. Warmth takes the magnet, then the ceramic."""
from hvlib import *
CFG=dict(load=110,fail=36,fps=30,exposure=.15)
def build():
    chamber(power=1.05,rim=(.55,.78,1.)); rs=np.random.RandomState(9); black=anodised(); frost(black,scale=4); st=rings(mat('st',(.6,.63,.66),.2,1.),40,.14,.28,.03); frost(st,scale=5); white=mat('w',(.75,.78,.8),.5); cer=mat('cer',(.018,.02,.024),.55); rough_noise(cer,60,.42,.7,(1,1,1),.25); frost(cer,(.80,.90,.98),6,.7); mag=chrome(.07); rings(mag,60,.05,.16,.02)
    Zt=1.02; lathe('dewar',[(1e-4,0),(1.42,0),(1.50,.05),(1.50,.10),(1.28,.16),(1.20,.24),(1.20,.72),(1.34,.80),(1.44,.86),(1.46,.92),(1.44,.96),(1.36,.96),(1.30,.90),(1e-4,.88)],black,200); lathe('ring',[(1.36,.955),(1.45,.955),(1.45,1.0),(1.43,1.02),(1.38,1.02),(1.36,1.0)],st,200); text('HV-301',.16,(0,-1.204,.48),(PI/2,0,0),white)
    # ceramic disc in five pieces that only part at the end
    R=1.06; H=.20; na=240; cuts=np.sort((np.arange(5)*TAU/5+np.array([.2,-.25,.3,.1,-.2]))%TAU); cen=np.array([.10,-.06]); P=[]
    def edge(a,s): # wobbling crack from centre to rim
        q=np.linspace(0,1,24); w=np.interp(q,np.linspace(0,1,7),np.concatenate([[0],np.random.RandomState(int(a*100)).normal(0,.075,5),[0]])); d=np.array([math.cos(a),math.sin(a)]); n=np.array([-d[1],d[0]]); L=-cen@d+math.sqrt((cen@d)**2+R*R-cen@cen); return cen+q[:,None]*L*d+w[:,None]*n
    for i in range(5):
        a0,a1=cuts[i],cuts[(i+1)%5]; a1=a1 if a1>a0 else a1+TAU; e0,e1=edge(a0,0),edge(a1%TAU,1); t0=math.atan2(e0[-1,1],e0[-1,0]); t1=math.atan2(e1[-1,1],e1[-1,0]); t1=t1 if t1>t0 else t1+TAU; arc=np.linspace(t0,t1,60)[1:-1]; loop=np.concatenate([e0,np.stack([R*np.cos(arc),R*np.sin(arc)],-1),e1[::-1][:-1]]); c=loop.mean(0); n=len(loop); V=np.concatenate([np.c_[loop-c,np.zeros(n)],np.c_[loop-c,np.full(n,H)]]); F=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]
        me=bpy.data.meshes.new('pc'); me.from_pydata(V.tolist(),[],F+[tuple(range(n,2*n)),tuple(range(n))[::-1]]); me.update(); ob=obj('pc',me,cer); P.append((ob,Vector((c[0],c[1],Zt-.06)),Vector((c[0]-cen[0],c[1]-cen[1],0))))
    # magnet
    m=link(bpy.data.objects.new('m',None)); mb=lathe('mag',[(1e-4,-.15),(.42,-.15),(.45,-.12),(.45,.12),(.42,.15),(.20,.15),(.18,.13),(.18,.10),(1e-4,.10)],mag,160); mb.parent=m; ink=mat('ink',(.02,.02,.025),.4); 
    for s,q in (('N',0),('S',PI)): 
        tt=text(s,.17,(.31*math.cos(q),.31*math.sin(q),.152),(0,0,q+PI/2),ink,.001); tt.parent=m
    for q in range(48): b=q*TAU/48; x=box('kn',(.012,.02,.20),(.451*math.cos(b),.451*math.sin(b),0),ink if q%12==0 else mag,0,1,(0,0,b)); x.parent=m
    # flux
    N,K=36,64; fm=soft_emis('fl',(.42,.70,1.),0,1.); fc=curves('fl',N,K,fm,.004); fa=np.arange(N)*TAU/N; tier=np.arange(N)%3
    b,fg=vol('fog',(4.6,4.2,1.15),(0,0,.92),2.6,2.1,(.86,.93,1.),4,.3,.30); area((0,3.6,1.8),(0,0,1.),2.5,240,(.55,.78,1.),sy=1.)
    so,place=shards('dust',120,cer,.028,3); da=rs.uniform(0,TAU,120); dr=R*rs.uniform(0,1,120); P0=np.stack([dr*np.cos(da),dr*np.sin(da),np.full(120,Zt+.14)],-1); V0=np.stack([rs.normal(0,.7,120),rs.normal(-.2,.7,120),rs.uniform(.5,2.3,120)],-1)
    camera((1.2,-6.9,3.1),(0,0,1.24),62,6.3,(0,-.4,1.5))
    def up(p,o,t):
        late=max(o,0); lift=1-step(.50,.74,p); drop=step(.50,.74,p); wob=.10*math.sin(t*9)*step(.36,.52,p)*lift; z0=Zt+.14+.15
        m.location=(.03*math.sin(t*1.3)*lift+.10*drop,0-.04*drop,z0+.60*lift+.028*math.sin(t*2.1)*lift); m.rotation_mode='XYZ'; m.rotation_euler=(wob+.02*drop,.8*wob+.0*drop,t*.75 if p<.62 else .75*(.62*109/24)+.35*(1-math.exp(-(p-.62)*14)))
        fr=1-step(.12,.86,p); 
        for q in (cer,st,black): vset(q,'frost',(.72 if q is cer else .50 if q is st else .34)*fr)
        vset(fg,'d',3.4*(1-step(.05,.86,p))); vset(fg,'cov',.10); vset(fg,'w',t*.16); vset(fg,'z',t*.10); vset(fg,'x',.1*t)
        g=lift*(1 if not late else 0); s=np.linspace(-1,1,K); zc=m.location.z; ex=.50+.20*tier[:,None]+.10*tier[:,None]*np.cos(s*PI/2)[None]; hh=.42+.22*tier[:,None]; Rr=.16+(ex)*np.cos(s*PI/2)[None]**.55*(1+.05*np.sin(t*3+fa)[:,None]); Zs=zc+hh*np.sin(s*PI/2*1.15)[None]; Zs=np.maximum(Zs,Zt+.155+.02*tier[:,None]); a=fa[:,None]+t*.12; W=np.stack([Rr*np.cos(a),Rr*np.sin(a),Zs],-1); pul=.55+.45*np.sin(s[None]*7-t*8+fa[:,None]*3); setc(fc,W,.0038*g*pul*np.cos(s*PI/2)[None]**.4); sset(fm,2.6*g)
        for i,(ob,c,d) in enumerate(P):
            k=step(0,.10,late)*.045+.05*step(.05,.5,late) if late else 0; ob.location=c+d*k*1.1; ob.location.z+= .045*math.exp(-late*9)*math.sin(late*34+i) if late else 0; ob.rotation_euler=((.05*math.sin(i*2.1),.05*math.cos(i*1.7),.05*math.sin(i)) if late else (0,0,0)); ob.rotation_euler=tuple(x*step(0,.25,late) for x in ob.rotation_euler)
        if late: m.location.z+=.05*math.exp(-late*7)*abs(math.sin(late*20)); m.rotation_euler=(.10*step(.02,.3,late),-.13*step(.02,.3,late),m.rotation_euler[2]); m.location.z-=.0; place(ballistic(P0,V0,late,floor=.02),late*np.linspace(3,20,120))
        else: place(P0*0-5,np.zeros(120),.01)
    return up
