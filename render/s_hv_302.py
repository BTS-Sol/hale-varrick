"""Tithe: a stepped laminate takes its share of a radiation beam and lights a lamp with it."""
from hvlib import *
CFG=dict(load=110,fail=34,fps=30,exposure=.12,bounces=12)
CZ=1.62
def build():
    chamber(power=1.05); rs=np.random.RandomState(4); black=anodised(); st=chrome(.14); white=mat('w',(.75,.78,.8),.5); lead=rings(mat('lead',(.20,.21,.23),.4,1.),30,.3,.5,.05); gold=mat('gold',(.98,.72,.34),.24,1.)
    poly=mat('poly',(.86,.91,.95),.28,0,Transmission_Weight=.55,IOR=1.3,Subsurface_Weight=.4,Subsurface_Radius=(.2,.24,.3)); pig=mat('pig',(.010,.020,.014),.42,0,Coat_Weight=.5); rough_noise(pig,9,.25,.6,(1,1,1),.35); tung=brushed((.33,.34,.37),2,.2,.36); conv=mat('conv',(.98,.72,.34),.22,1.); cg=emis('cg',(1,.66,.22),0)
    # layers, each a little shorter than the one before, so all of them show
    L=[(poly,.52,2.30),(pig,.20,2.06),(conv,.05,1.86),(tung,.44,1.70)]; x=-.42; X=[]
    for m,t,h in L: box('lay',(t,1.55,h),(x+t/2,0,CZ-1.15+h/2),m,.018,3); X.append((x,x+t,h)); x+=t+.012
    # honeycomb relief on the polymer face, fixing bolts, tray
    for q in range(4): y=(-.62,.62)[q%2]; z=CZ-1.0+(0 if q<2 else 1.35); cyl('b',.05,1.32,(.19,y,z),st,.012,6,(0,PI/2,0))
    box('tray',(1.75,1.85,.12),(.19,0,CZ-1.21),black,.03); 
    for y in (-.75,.75): box('leg',(.5,.14,.36),(.19,y,.18),black,.02)
    text('HV-302',.13,(.19,-.931,CZ-1.21),(PI/2,0,0),white)
    # source cask with an iris
    sx=-2.35; lathe('cask',[(.16,.46),(.30,.46),(.34,.50),(.52,.52),(.74,.44),(.78,.38),(.78,-.95),(.74,-1.0),(1e-4,-1.0)],lead,160,(sx,0,CZ),(0,PI/2,0)); lathe('lip',[(.30,.44),(.30,.56),(.33,.58),(.42,.58),(.45,.55),(.45,.44)],st,120,(sx,0,CZ),(0,PI/2,0)); box('cs',(1.0,.9,CZ-.7),(sx-.2,0,(CZ-.7)/2),black,.04)
    glow=emis('src',(.45,.72,1.),0); g_=cyl('src',.30,.02,(sx+.44,0,CZ),glow,0,64,(0,PI/2,0)); BL=[]
    for i in range(9):
        a=i*TAU/9; me=[(0,0,0),(.34,-.02,0),(.36,.18,0),(.20,.34,0),(-.02,.22,0)]; o=mesh('blade',[(p[0],p[1],z) for z in (0,.006) for p in me],[(0,1,2,3,4),(9,8,7,6,5)]+[(j,(j+1)%5,5+(j+1)%5,5+j) for j in range(5)],st,False); o.rotation_mode='QUATERNION'; BL.append((o,a,i))
    # lamp fed by the converter
    lamp=emis('lamp',(1,.72,.34),0); gl=glass('bulb',(1,1,1),1.35); lx,ly=1.72,-.55; cyl('lb',.20,.30,(lx,ly,.15),black,.03); lathe('sock',[(.11,.30),(.13,.32),(.13,.46),(.10,.50)],gold,48,(lx,ly,0)); lathe('bulb',[(.09,.48),(.11,.56),(.22,.74),(.25,.88),(.22,1.03),(.12,1.12),(1e-3,1.14)],gl,64,(lx,ly,0)); u=np.linspace(0,1,60); fl=curves('fil',1,60,lamp,.009); setc(fl,np.stack([lx+.07*np.cos(u*TAU*5),ly+.07*np.sin(u*TAU*5)*.4,.70+.30*u],-1)[None]); lp=point((lx,ly,.88),0,(1,.70,.36),.12)
    W=[]; 
    for s in (0,1): v=np.linspace(0,1,40); W.append(np.stack([.36+(lx-.36)*v**1.1,-.60+.05*s+(ly+.60)*v-.35*np.sin(v*PI),np.maximum(CZ-1.02+(.40-CZ+1.02)*v-.45*np.sin(v*PI),.035)+.0*v],-1))
    wc=curves('wire',2,40,gold,.014); setc(wc,np.array(W))
    # beam: blue neutrons, amber gammas. Each particle knows the depth at which it stops.
    n=520; K=9; kind=rs.uniform(0,1,n)<.58; ry=.40*np.sqrt(rs.uniform(0,1,n)); ra=rs.uniform(0,TAU,n); y=ry*np.cos(ra); z=CZ+ry*np.sin(ra)*.95; ph=rs.uniform(0,1,n); sp=rs.uniform(.95,1.4,n); x0=sx+.5
    stop=np.where(kind,np.where(rs.uniform(0,1,n)<.90,X[0][0]+rs.uniform(.02,.50,n)**1.0,X[1][0]+.1),np.where(rs.uniform(0,1,n)<.90,X[3][0]+rs.exponential(.16,n),9.)); stop=np.where((~kind)&(stop>X[3][1])&(stop<9),X[3][1]-.02,stop)
    nm=soft_emis('neu',(.30,.62,1.),0,1.); gm=soft_emis('gam',(1,.72,.30),0,1.); cn=curves('neu',n,K,nm,.0); cg_=curves('gam',n,K,gm,.0); fm=soft_emis('fl',(.62,.84,1.),7,2.); FO,fp=dots('flash',90,fm); fn=np.where(kind)[0][:90]
    aura=box('aura',(.055,1.4,1.7),(X[2][0]+.026,0,CZ-1.15+.93),cg,0); aura.hide_render=True; edge=box('edge',(.052,.004,1.84),(X[2][0]+.026,-.777,CZ-1.15+.93),cg,0); top=box('edge2',(.052,1.5,.004),(X[2][0]+.026,0,CZ-1.15+1.863),cg,0); sc=point((-.16,-.2,CZ),0,(.5,.76,1.),.35)
    camera((.7,-8.1,2.95),(-.42,0,1.44),54,7,(0,-.7,1.6))
    def up(p,o,t):
        late=max(o,0); opn=step(0,.05,p) if not late else 1-step(.55,.95,late); age=p**1.3; lit=(1-.80*age)*step(.03,.08,p) if not late else (.20*(1 if int(late*50)%4 else .1)*max(0,1-late*2.6))
        for ob,a,i in BL:
            r=mix(.02,.40,opn); q=Matrix.Rotation(PI/2,4,'Y')@Matrix.Rotation(a+opn*1.0,4,'Z'); ob.rotation_quaternion=q.to_quaternion(); d=q@Vector((r,0,0)); ob.location=Vector((sx+.50+.004*i,0,CZ))+d
        eset(glow,None,7*opn); sset(nm,8*opn); sset(gm,7*opn); eset(cg,None,5.5*lit); eset(lamp,None,34*lit); lp.data.energy=70*lit; sc.data.energy=26*opn; bsdf(conv).inputs['Base Color'].default_value=(*(np.array([.98,.72,.34])*(1-age)+np.array([.20,.20,.21])*age),1); bsdf(conv).inputs['Roughness'].default_value=mix(.2,.6,age)
        cyc=t*sp*.95+ph; f=cyc%1.; xh=x0+f*4.4; on=opn>.02; tail=np.linspace(0,1,K)[None]; ln=np.where(kind,.16,.26)[:,None]; xx=xh[:,None]-ln*tail; vis=(xx<stop[:,None])&(xx>x0); xx=np.minimum(np.maximum(xx,x0),stop[:,None]); wig=np.where(kind,0,.007)[:,None]*np.sin(xx*46); P=np.stack([xx,np.broadcast_to(y[:,None],xx.shape),z[:,None]+wig],-1); w=(1-tail)**.7*vis*opn; setc(cn,P,.0072*w*kind[:,None]); setc(cg_,P,.0052*w*(~kind)[:,None])
        Q=[];R=[]
        for i in fn: dt=(xh[i]-stop[i])/4.4; k=math.exp(-dt*26) if dt>0 and on else 0; Q.append((stop[i],y[i],z[i])); R.append(.075*k*(k>.06))
        fp(Q,R)
    return up
