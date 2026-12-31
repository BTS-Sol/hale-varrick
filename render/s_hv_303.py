"""Burden: a load-bearing beam that is also the battery. Cells fill and empty while it carries the weights."""
from hvlib import *
CFG=dict(load=126,fail=36,fps=30)
def build():
    lab(); black=anodised(); st=rings(mat('w',(.66,.68,.70),.2,1.),40,.08,.2,.02); ch=chrome(.12); white=mat('wh',(.85,.87,.88),.5); rs=np.random.RandomState(2)
    cf=mat('cf',(.018,.02,.023),.26,0,Coat_Weight=1.,Coat_Roughness=.04); w=node(cf,'ShaderNodeTexWave'); w.inputs['Scale'].default_value=9; w.bands_direction='DIAGONAL'; w2=node(cf,'ShaderNodeTexChecker'); w2.inputs['Scale'].default_value=34; c=coords(cf); wire(cf,c,w2.inputs['Vector']); mr=node(cf,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.16; mr.inputs['To Max'].default_value=.52; wire(cf,w2.outputs[1],mr.inputs[0]); wire(cf,mr.outputs[0],bsdf(cf).inputs['Roughness'])
    L=2.02; Zb=1.12; H=.62; D=.72; N=20
    # beam as a frame with an open front bay, everything on one bending parent grid
    parts=[]
    def bar(name,size,loc,m,b=.018):
        o=box(name,size,loc,m,b); parts.append((o,Vector(loc))); return o
    seg=8; 
    for i in range(seg):
        x=(i+.5)/seg*2*L-L; l=2*L/seg+.012
        bar('top',(l,D,.085),(x,0,Zb+H-.0425),cf,.004); bar('bot',(l,D,.085),(x,0,Zb+.0425),cf,.004); bar('back',(l,.05,H-.17),(x,D/2-.03,Zb+H/2),cf,.004)
    for s in (-1,1): bar('end',(.13,D+.02,H+.02),(s*(L+.02),0,Zb+H/2),black,.02); cyl('term',.05,.12,(s*(L+.12),-.15,Zb+H*.62),ch,.01,32,(0,PI/2,0)); cyl('term',.05,.12,(s*(L+.12),.15,Zb+H*.62),ch,.01,32,(0,PI/2,0))
    shell=glass('cell',(.93,.97,1.),1.25); lig=[]; pw=(2*L-.16)/N
    for i in range(N):
        x=-L+.08+(i+.5)*pw; m=mat('lq%d'%i,lin('#dfeaf2'),.35,0,Subsurface_Weight=.2); bsdf(m).inputs['Emission Color'].default_value=(*lin('#3f9bff'),1); o=box('cell',(pw*.80,D*.62,1.),(x,-.06,Zb+.10),m,.0); bar('case',(pw*.92,D*.70,H-.19),(x,-.06,Zb+H/2),shell,.02); cap=bar('cap',(pw*.55,.08,.022),(x,-.22,Zb+H-.10),ch,.004); lig.append((o,x,m))
    bar('win',(2*L-.10,.012,H-.17),(0,-D/2+.02,Zb+H/2),glass('pane',(.97,.99,1),1.2),.002)
    for s in (-1,1): box('pier',(.42,1.05,Zb-.09),(s*(L-.16),0,(Zb-.09)/2+.045),black,.03); box('foot',(.72,1.35,.09),(s*(L-.16),0,.045),black,.02); cyl('roll',.05,.9,(s*(L-.16),0,Zb-.035),ch,.01,32,(PI/2,0,0))
    text('HV-303',.11,(-(L-.16),-.528,.55),(PI/2,0,0),white)
    W=[(.40,-1.12,'500'),(.52,0,'1000'),(.40,1.12,'500')]; O=[]
    for r,x,l in W: o=weight(r,st,l,black,(x,.02,Zb+H)); parts.append((o,Vector((x,.02,Zb+H))))
    # the mark at eighty percent
    lm=emis('lm',LIMIT,0.); mk=box('mk',(.026,.02,H+.26),(-L+.08+.8*(2*L-.16),-D/2-.018,Zb+H/2),lm,.004,1); parts.append((mk,Vector(mk.location))); mk.hide_render=True
    camera((1.9,-8.1,2.9),(0,0,1.42),64,6.3,(0,-.4,1.5)); lv_=np.zeros(N)
    def up(p,o,t):
        late=max(o,0); sag=.035+.055*p; cap=1-.2*p; cyc=6.0*p*(1+.0); f=.5+.5*math.cos(cyc*TAU); f=.04+.96*f
        if late: f=1-0*late; f=1.
        for ob,l in parts:
            z=-sag*(1-(l.x/L)**2) if abs(l.x)<L else 0; ob.location=(l.x,l.y,l.z+z); 
            if ob.name.startswith(('top','bot','back')): ob.rotation_euler=(0,-2*sag*l.x/L/L,0)
        for i,(ob,x,m) in enumerate(lig):
            q=(i+.5)/N; dead=q>cap+.001; fill=clamp((f*1.18-q)/.18+.0); fill=fill if not dead else 0.; h=(H-.21)*max(.03,.06+.94*fill); ob.scale=(1,1,h); ob.location=(x,-.06,Zb+.10+h/2-sag*(1-(x/L)**2)); b=bsdf(m); e=2.6*fill*(1+.10*math.sin(t*7+i)); 
            if late and q>.8: k=max(0,1-late*2.2); e=1.8*k*(1 if int(late*44+i)%3 else .1); 
            b.inputs['Emission Strength'].default_value=e; b.inputs['Base Color'].default_value=(*(lin('#8fa0ab') if dead or (late and q>.8) else lin('#bcd8ef')),1)
            if dead or (late and q>.8): ob.scale=(1,1,(H-.21)*.30); ob.location.z=Zb+.10+(H-.21)*.15-sag*(1-(x/L)**2)
        mk.hide_render=not late; eset(lm,None,1.5*step(.25,.6,late))
    return up
