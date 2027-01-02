"""The first picture of the home page: Triad Hearth in large, landscape and --portrait.
The layers close, then the cells of Burden wake up. Same block as in triads.py, finished for a picture twice the size."""
from hvlib import *
import triads
CFG=dict(load=66,fail=0,aspect=1/2,aspect_p=4/3,exposure=.12,bounces=14)
PORTRAIT=False
def room():
    """The seamless room again, with a polished floor and a wall that does not mirror the lamps."""
    o=bpy.data.objects['cove']; m=mat('hall',lin('#dfe6ea'),.5); b=bsdf(m); o.data.materials.clear(); o.data.materials.append(m)
    g=node(m,'ShaderNodeNewGeometry'); s=node(m,'ShaderNodeSeparateXYZ'); wire(m,g.outputs['Normal'],s.inputs[0]); up=node(m,'ShaderNodeMapRange'); up.inputs['From Min'].default_value=.9; up.inputs['From Max'].default_value=.999
    ab=node(m,'ShaderNodeMath',operation='ABSOLUTE'); wire(m,s.outputs[2],ab.inputs[0]); wire(m,ab.outputs[0],up.inputs[0])
    n=node(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.1; n.inputs['Detail'].default_value=5; wire(m,coords(m),n.inputs['Vector']); r=node(m,'ShaderNodeMapRange'); r.inputs['To Min'].default_value=.10; r.inputs['To Max'].default_value=.24; r.inputs['From Min'].default_value=.3; r.inputs['From Max'].default_value=.7; wire(m,n.outputs[0],r.inputs[0])
    mx=node(m,'ShaderNodeMix'); mx.data_type='FLOAT'; mx.inputs[2].default_value=.85; wire(m,up.outputs[0],mx.inputs[0]); wire(m,r.outputs[0],mx.inputs[3]); wire(m,mx.outputs[0],b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.75
def finish():
    """What only shows at this size: marks on the turntable, woven carbon, cells with caps, frost with a grain."""
    st=chrome(.12); w=mat('mark',(.62,.66,.69),.5); lathe('ring',[(1.50,.1195),(1.50,.1235),(1.515,.1235),(1.515,.1195)],st,240); lathe('ring',[(1.621,.050),(1.628,.052),(1.628,.068),(1.621,.070)],st,240)
    for k in range(120):
        a=k*TAU/120; L=.085 if k%10==0 else .038; r=1.47-L/2; box('tick',(L,.0055 if k%10 else .010,.0012),(r*math.cos(a),r*math.sin(a),.1206),w,0,1,(0,0,a))
    cf=bpy.data.materials['cf']; c=node(cf,'ShaderNodeTexChecker'); c.inputs['Scale'].default_value=34; c.inputs[1].default_value=(.030,.034,.038,1); c.inputs[2].default_value=(.007,.008,.010,1); wire(cf,coords(cf,'Object',(1,1,0)),c.inputs[0]); wire(cf,c.outputs[0],bsdf(cf).inputs['Base Color'])
    q=bpy.data.materials['c']; b=bsdf(q); b.inputs['Base Color'].default_value=(*lin('#3d7fc0'),1); b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.05; b.inputs['Emission Color'].default_value=(.045,.30,1.,1)
    cap=mat('cap',(.55,.57,.6),.25,1.)
    for o in [o for o in bpy.data.objects if o.name.split('.')[0]=='c' and o.type=='MESH']:
        sx,sy=(max(v.co[i] for v in o.data.vertices)*2 for i in (0,1))
        for s in (-1,1): k=box('cap',(sx*1.04,sy*1.2,.030),(0,0,s*.118),cap,.006); k.parent=o
    ce=bpy.data.materials['cer']; n=node(ce,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=150; n.inputs['Detail'].default_value=3; wire(ce,coords(ce),n.inputs['Vector']); old=bsdf(ce).inputs['Normal'].links; bp=node(ce,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.008; wire(ce,n.outputs[0],bp.inputs['Height'])
    if old: wire(ce,old[0].from_socket,bp.inputs['Normal'])
    wire(ce,bp.outputs[0],bsdf(ce).inputs['Normal']); return q
def build():
    move=triads.make('hearth')(); P=PORTRAIT; old=bpy.context.scene.camera; room(); cells=bsdf(finish())
    c=camera((0,-8.6,4.9),(0,0,1.30),30.2 if not P else 50,11,(0,-1.0,1.5)); bpy.data.objects.remove(old); c.data.sensor_fit='HORIZONTAL'
    if P:
        c.data.shift_y=-.20
        for l in bpy.data.objects:      # the side lamp would stand in the floor, where the words are
            if l.type=='LIGHT' and l.location.x>5: l.visible_glossy=False
    else: c.data.shift_x=-.235
    frosty=[o for o in bpy.data.objects if o.type=='EMPTY' and any('t' ==ch.name.split('.')[0] and ch.data.materials[0].name.startswith('cer') for ch in o.children if ch.type=='MESH')][0]
    fog,fm=vol('mist',(3.0,3.0,1.1),(0,0,1.0),2.6,1.5,(.93,.97,1.),4,.2,.30); vset(fm,'cov',.04)
    glow=area((0,0,.30),(0,0,-1),1.7,0,(.20,.52,1.)); glow.visible_glossy=False
    def up(p,o,t):
        move(min(p/.80,1.),o,t); w=step(.78,.88,p); g=.5+w*8.5-4.0*step(.88,1.,p); cells.inputs['Emission Strength'].default_value=g; glow.data.energy=16*(g-.5)
        fog.location=(0,0,frosty.location.z-.42); vset(fm,'z',t*.22); vset(fm,'x',t*.05); vset(fm,'w',t*.16)
    return up
