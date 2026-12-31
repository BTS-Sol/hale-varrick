"""Courier: heat leaves a chip, crosses a clear diamond wafer in waves and fills a crown of fins."""
from hvlib import *
CFG=dict(load=96,fail=36,fps=30,exposure=.1,bounces=16)
def build():
    chamber(power=1.); rs=np.random.RandomState(3); black=anodised(); white=mat('w',(.75,.78,.8),.5); gold=mat('gold',(.95,.70,.36),.2,1.); st=chrome(.12); alu=heat_mat('alu',(.46,.49,.53),.28,1.,.50,1.7)
    dia=glass('dia',(.94,.98,1.),2.0); Z=1.12; Rw=1.34; Th=.11
    lathe('wafer',[(1e-4,0),(Rw-.03,0),(Rw,.03),(Rw,Th-.03),(Rw-.03,Th),(1e-4,Th)],dia,200,(0,0,Z))
    # facets around the rim catch the rim lights
    lathe('seat',[(Rw+.004,-.05),(Rw+.07,-.05),(Rw+.07,Th+.03),(Rw+.004,Th+.03)],gold,200,(0,0,Z)); 
    # crown of radial fins
    N=84; r0,r1=Rw+.07,Rw+.80; nr,nz=26,10; th=.018; V=[];F=[];off=0; B=[]
    for i in range(N):
        a=i*TAU/N; r=np.linspace(r0,r1,nr); z=np.linspace(0,1,nz); Rr,Zz=np.meshgrid(r,z,indexing='ij'); top=.40-.26*((Rr-r0)/(r1-r0))**2; bot=-.30+.22*((Rr-r0)/(r1-r0))**2; Zr=bot+(top-bot)*Zz; n=nr*nz; c,s=math.cos(a),math.sin(a); ta=a+.0; 
        for sg in (-1,1): V.append(np.stack([Rr*c-sg*th*s,Rr*s+sg*th*c,Zr+Z+.05],-1).reshape(-1,3)); B.append((Rr-r0).ravel()/(r1-r0))
        G=gridF(nr,nz); F+=[tuple(off+q for q in f) for f in G]+[tuple(off+n+q for q in f[::-1]) for f in G]
        for j in range(nr-1):
            for k in (0,nz-1): p,q=off+j*nz+k,off+(j+1)*nz+k; F.append((p,q,q+n,p+n) if k else (q,p,p+n,q+n))
        for k in range(nz-1):
            for j in (0,nr-1): p,q=off+j*nz+k,off+j*nz+k+1; F.append((p,q,q+n,p+n) if not j else (q,p,p+n,q+n))
        off+=2*n
    V=np.concatenate(V); B=np.concatenate(B); fin=mesh('fins',V,F,alu); sharp(fin,40); nzv=noise(V*2.2); ang=np.arctan2(V[:,1],V[:,0])
    lathe('band',[(r1-.10,-.10),(r1+.03,-.10),(r1+.05,-.08),(r1+.05,-.02),(r1+.03,0),(r1-.10,0)],black,200,(0,0,Z-.02))
    for q in range(4): b=q*TAU/4+PI/4; x,y=(r1+.02)*math.cos(b),(r1+.02)*math.sin(b); cyl('leg',.075,Z-.1,(x,y,(Z-.1)/2),black,.02); cyl('ft',.16,.05,(x,y,.025),st,.015)
    text('HV-202',.15,(0,-(r1+.055),Z-.07),(PI/2,0,0),white)
    # the chip
    box('pkg',(.62,.62,.09),(0,0,Z+Th+.045),black,.02); die=emis('die',(1,.45,.16),0); box('die',(.36,.36,.05),(0,0,Z+Th+.105),die,.008,2); hz=heat_mat('hz',(.02,.02,.024),.35,0,1.3,2.2); po=cyl('post',.24,.03,(0,0,Z+Th+.005),hz,.005)
    nw=10; P=[]
    for s in range(4):
        for k in range(nw):
            u=np.linspace(0,1,14); c=(k-(nw-1)/2)*.040; x=.18+.20*u; z=.13+.07*np.sin(u*PI)-.045*u; q=np.stack([x,np.full(14,c)*(1+.45*u),z],-1); a=s*PI/2; P.append(np.stack([q[:,0]*math.cos(a)-q[:,1]*math.sin(a),q[:,0]*math.sin(a)+q[:,1]*math.cos(a),q[:,2]+Z+Th],-1))
    P=np.array(P); wc=curves('wire',len(P),14,gold,.0055); setc(wc,P)
    for s in range(4):
        a=s*PI/2
        for k in range(nw): c=(k-(nw-1)/2)*.058; x,y=.40*math.cos(a)-c*math.sin(a),.40*math.sin(a)+c*math.cos(a); box('pad',(.08,.03,.012),(x,y,Z+Th+.006),gold,.004,1,(0,0,a))
    # etched mark on the wafer edge and the waves inside the crystal
    wm=emis('wave',(1,.33,.10),1); nt=wm.node_tree; e=nt.nodes[wm['e']]; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='T'; nt.links.new(at.outputs['Fac'],e.inputs[1]); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ad=nt.nodes.new('ShaderNodeAddShader'); nt.links.new(e.outputs[0],ad.inputs[0]); nt.links.new(tr.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    na,nr2=200,170; a=np.linspace(0,TAU,na,endpoint=False); r=np.linspace(.03,Rw-.03,nr2); A,Rr=np.meshgrid(a,r,indexing='ij'); wv=mesh('wave',np.stack([Rr*np.cos(A),Rr*np.sin(A),np.full_like(A,Z+Th*.5)],-1).reshape(-1,3),gridF(na,nr2,True),wm); setA(wv,'T',Rr*0)
    lat=.5+.5*np.cos(A*6)                                 # heat runs a little faster along the lattice
    glow=point((0,0,Z+.45),0,(1,.45,.16),.15); smk=soft_emis('smk',(.55,.62,.70),0,2.4); SM,ps=dots('s',14,smk); sa=rs.uniform(0,TAU,14); ns=150; sk=emis('sk',(1,.55,.2),20); sc=curves('sk',ns,5,sk,0.); sv=np.stack([rs.normal(0,1.1,ns),rs.normal(0,1.1,ns),rs.uniform(1.2,4.4,ns)],-1)
    camera((1.5,-6.2,5.0),(0,0,1.02),62,6.3,(0,-.5,1.2))
    def up(p,o,t):
        late=max(o,0); on=step(0,.04,p); fr=clamp(p*3.2)
        k=np.clip((p*1.42-B*.85+.10*nzv)/.34,0,1); k=k*k*(3-2*k)*step(.04,.2,p); T=.35+k*(.80+.72*p*(1-.50*B))+.10*nzv*k; T=T-(.10*late if late else 0); setT(fin,T)
        ph=(Rr*3.0-t*3.4)*1.+.10*lat*Rr; w=np.exp(-(((ph%1.)-.5)/.15)**2)*np.exp(-Rr*.55)*1.7*(1-.55*p)+(.10+.75*p)*np.exp(-Rr*.55)+.9*np.exp(-Rr*4)*(1+p); w=w*np.clip((fr*1.5-Rr/Rw)/.25,0,1)*(1+.25*lat*np.clip(Rr,0,1)); fade=1-.55*step(.10,.8,late); setA(wv,'T',w*on*fade*1.5)
        c=np.array([1,.36,.10])*(1-p)+np.array([1,.66,.38])*p; e_=(2.5+9*p)*on
        if late: e_=95*math.exp(-late*8)+(1.2 if int(late*36)%3 else 7)*max(0,1-late*1.7); c=np.array([1,.88,.74])*math.exp(-late*4)+np.array([1,.28,.07])*(1-math.exp(-late*4))
        eset(die,tuple(c),e_); glow.data.energy=min(260,e_*4.5); setT(po,np.full(len(po.data.vertices),.35+1.25*p*on))
        R_=[];Q=[]
        for i in range(14):
            tt=late-.08-i*.045; ok=late>0 and tt>0; R_.append((.07+.26*tt) if ok else 0); Q.append((.16*math.cos(sa[i])*(1+tt*1.2),.16*math.sin(sa[i])*(1+tt*1.2),Z+.24+.85*tt+.03*math.sin(i*3)) if ok else (0,0,-9))
        ps(Q,R_); sset(smk,.20*max(0,1-late*.62) if late else 0)
        if late: tt=np.clip(late-np.linspace(0,.03,5),0,None)[None]; P=sv[:,None]*tt[...,None]; P[...,2]=Z+.25+P[...,2]-4.9*tt**2; setc(sc,P,np.where((P[...,2]>.03)&(tt>0),.0055*max(0,1.2-late),0))
        else: setc(sc,np.zeros((ns,5,3))-5,0.)
    return up
