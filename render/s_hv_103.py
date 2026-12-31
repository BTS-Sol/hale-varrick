"""Linger: filament gel between two steel heads, pulled apart while the room turns cold."""
from hvlib import *
CFG=dict(load=84,fail=32,fps=30,bounces=14)
R=1.02; CZ=1.72
def build():
    lab(); rs=np.random.RandomState(11); head=rings(mat('head',(.60,.62,.65),.25,1.),50,.16,.34,.05); frost(head,scale=4); black=anodised(); frost(black,scale=5); st=chrome(.12); white=mat('w',(.85,.87,.88),.5)
    gel=mat('gel',lin('#f0b655'),.06,0,Transmission_Weight=.92,IOR=1.42,Subsurface_Weight=.0,Coat_Weight=.4); thin=mat('thin',lin('#f3d59a'),.12,0,Transmission_Weight=.6,IOR=1.4)
    L=[];
    for s in (-1,1):
        e=bpy.data.objects.new('e',None); link(e); L.append(e)
        h=lathe('head',[(1e-4,0),(R-.05,0),(R,.05),(R,.5),(R-.04,.54),(.74,.56),(.72,.6),(.72,.78),(.70,.80),(.30,.82),(.29,.84),(.29,3.4)],head,128,(0,0,0),(0,s*PI/2,0)); h.parent=e
        c=cyl('col',.50,.34,(s*1.25,0,0),black,.03,96,(0,PI/2,0)); c.parent=e
        for q in range(8): b=q*TAU/8; x=cyl('b',.055,.08,(s*.60,.0+.87*math.cos(b),.87*math.sin(b)),st,.012,6,(0,PI/2,0)); x.parent=e
        ft=box('ft',(.5,.9,.09),(s*1.25,0,-CZ+.045),black,.02); ft.parent=e; po=box('po',(.26,.5,CZ-.3),(s*1.25,.1,-CZ/2-.1),black,.03); po.parent=e
        if s<0: t=text('HV-103',.13,(s*1.25,-.505,0),(PI/2,0,0),white); t.parent=e
    # strands
    N=34; K=40; r=R*.86*np.sqrt((np.arange(N)+.5)/N); a=np.arange(N)*2.39996; Y=r*np.cos(a); Z=r*np.sin(a); d=rs.normal(0,.12,(N,2)); fat=rs.uniform(.5,1.25,N); mn=rs.uniform(.4,1.2,N); v=np.linspace(0,1,K); cut=rs.uniform(.28,.72,N); ph=rs.uniform(0,TAU,(N,2))
    # flat gel pads on the faces, as polar height fields
    na,nr=96,22; aa=np.linspace(0,TAU,na,endpoint=False); rr=np.linspace(0,1,nr)**.8*(R*.95); PX=np.outer(np.cos(aa),rr); PZ=np.outer(np.sin(aa),rr); edge=1+.05*noise(np.stack([np.cos(aa)*2,np.sin(aa)*2,aa*0],-1)); PX*=edge[:,None]; PZ*=edge[:,None]; nz=fbm(np.stack([PX*3,PZ*3,PX*0],-1),3)
    ob=mesh('gel',np.zeros((4,3)),[(0,1,2,3)],gel); smooth_remesh(ob,.0165,5)
    hc=curves('thin',70,24,thin,.004); hy=R*.85*np.sqrt(rs.uniform(0,1,70)); ha=rs.uniform(0,TAU,70); hd=rs.normal(0,.35,(70,2))
    so,place=shards('ice',150,gel,.045,6); ii=rs.randint(0,N,150); P0=np.stack([rs.normal(0,.45,150),Y[ii],CZ+Z[ii]],-1); V0=np.stack([rs.normal(0,1.6,150),rs.normal(-.5,1.0,150),rs.uniform(-.4,2.0,150)],-1)
    camera((1.5,-8.2,2.7),(0,0,1.55),64,5.6,(0,-.6,1.7))
    c0,c1=np.array(lin('#eda63e')),np.array(lin('#cfe6f5'))
    def up(p,o,t):
        late=max(o,0); g=.16+2.0*p**.9+(.34*(1-math.exp(-late*9)) if late else 0); hx=g/2; L[0].location=(-hx,0,CZ); L[1].location=(hx,0,CZ)
        L[0].location.z=CZ+(.02*math.sin(late*60)*math.exp(-late*7) if late else 0)
        x=-hx+g*v[None]; s=np.abs(2*v-1)[None]; vol=.20/ (g+.10); rad=fat[:,None]*(.022+.055*math.sqrt(vol)*mn[:,None]+(.125*(.35+.65*vol))*s**mix(2.5,9,p**.5)); rad=np.maximum(rad,.021)
        sag=(1-s**2)*(.05*p+.015*np.sin(t*3+ph[:,:1])*(1-p)*(1 if not late else 0)); Yp=Y[:,None]+d[:,:1]*(v-.5)*p*2.0*np.minimum(1,1); Zp=CZ+Z[:,None]+d[:,1:]*(v-.5)*p*2.0-sag
        x=np.broadcast_to(x,Yp.shape).copy()
        if late:   # brittle: each strand breaks at its own place, stubs stay on the heads
            Ps=[];Rs=[]
            for side in (0,1):
                f=(cut*.72 if side==0 else (1-cut)*.72)[:,None]*v[None]; q=f if side==0 else 1-f; idx=q*(K-1); i0=np.clip(idx.astype(int),0,K-2); w=idx-i0; tk=lambda M:np.take_along_axis(M,i0,1)*(1-w)+np.take_along_axis(M,i0+1,1)*w
                Ps.append(np.stack([tk(x),tk(Yp),tk(Zp)],-1)); Rs.append(tk(np.broadcast_to(rad,x.shape))*(1-.55*(v[None]>.93)))
            P=np.concatenate(Ps);Rr=np.concatenate(Rs)
        else: P=np.stack([x,Yp,Zp],-1);Rr=np.broadcast_to(rad,x.shape)
        V,F=tubes(P,Rr,9); off=len(V); VV=[V];FF=F
        for sd in (-1,1):
            th=.045+.028*nz+.03*(1-p); th=th*np.where(np.arange(nr)>nr-2,.15,1)[None]; A=np.stack([np.full_like(PX,sd*(hx+.02)),PX,CZ+PZ],-1).reshape(-1,3); B=np.stack([sd*(hx-np.maximum(th,.02)),PX,CZ+PZ],-1).reshape(-1,3); VV+= [A,B]; G=gridF(na,nr,True); n=na*nr
            FF=FF+[tuple(off+q for q in f) for f in (G if sd<0 else [g[::-1] for g in G])]+[tuple(off+n+q for q in f[::-1]) for f in (G if sd<0 else [g[::-1] for g in G])]+[(off+i*nr+nr-1,off+((i+1)%na)*nr+nr-1,off+n+((i+1)%na)*nr+nr-1,off+n+i*nr+nr-1) for i in range(na)]; off+=2*n
        me=ob.data; me.clear_geometry(); me.from_pydata(np.concatenate(VV).tolist(),[],FF); me.update()
        k=step(.15,1,p); b=bsdf(gel); b.inputs['Base Color'].default_value=(*(c0*(1-k)+c1*k),1); b.inputs['Roughness'].default_value=mix(.05,.30,k**2); bsdf(thin).inputs['Base Color'].default_value=(*(c0*(1-k)+c1*k),1)
        for m in (head,black): vset(m,'frost',.62*step(.25,1,p))
        vv=np.linspace(0,1,24)[None]; hx_=-hx+g*vv; H_=np.stack([np.broadcast_to(hx_,(70,24)),(hy*np.cos(ha))[:,None]+hd[:,:1]*(vv-.5)*p*1.6,CZ+(hy*np.sin(ha))[:,None]+hd[:,1:]*(vv-.5)*p*1.6-(1-(2*vv-1)**2)*(.10*p+.04)],-1); setc(hc,H_,np.full((70,24),0. if late else .0035+.003*(1-p)))
        if late: place(ballistic(P0,V0,late,floor=.03),late*np.linspace(4,18,150)); 
        else: place(P0*0-5,np.zeros(150),.01)
    return up
