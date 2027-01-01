"""python film.py shots.json shot[,shot...] [--res 1920] [--samples 40] [--probe] : wide camera moves for the film, drawn from the same scenes as the site."""
import sys,os,json,time,importlib,argparse,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
a=argparse.ArgumentParser(); a.add_argument('list'); a.add_argument('shots'); a.add_argument('--res',type=int,default=1920); a.add_argument('--samples',type=int,default=40); a.add_argument('--probe',action='store_true'); a.add_argument('--part',default='0/1'); a.add_argument('--out',default=os.path.expanduser('~/.hv-render/film').replace('\\','/')); A=a.parse_args()
# camera: start and end of (position, target, lens), aperture, focus point (None: the target), easing
M=math.sin
CAM=dict(
 a=((-3.3,-3.6,2.75),(-1.35,0,2.05),50,(-2.2,-3.5,2.6),(-.35,0,2.05),50,4,None),
 b=((2.3,-9.6,2.7),(.05,0,1.72),46,(-.6,-8.9,2.35),(.05,0,1.78),46,8,(0,-.4,2.05)),
 c=((-3.6,-4.4,3.2),(-.75,0,2.02),48,(-2.5,-4.2,2.9),(-.30,0,2.02),48,5,(-.4,-.3,2.05)),
 d=((1.9,-3.5,2.65),(.32,0,2.02),52,(.95,-3.0,2.42),(.20,0,2.0),50,5,(.16,-.3,2.05)),
 e=((.9,-8.0,2.3),(.14,0,1.86),44,(.5,-8.6,2.3),(.14,0,1.80),44,8,(.16,-.2,2.05)),
 f=((-1.25,-3.2,2.30),(.26,0,1.98),42,(-.95,-3.4,2.38),(.26,0,1.94),42,5,(.5,-.1,2.05)),
 g=((1.3,-10.2,2.7),(.10,0,1.16),42,(1.3,-10.9,2.8),(.10,0,1.10),42,8,(0,-.4,2.0)),
 h=((1.3,-10.9,2.8),(.10,0,1.10),42,(-1.3,-5.9,2.5),(.05,0,1.98),42,7,(0,-.3,2.05)),
 press=((3.5,-6.6,2.5),(0,0,1.86),60,(2.2,-6.4,2.5),(0,0,1.78),66,5,(0,-.75,1.8)),
 freeze=((2.6,-7.2,2.9),(0,0,1.70),62,(1.2,-6.9,2.6),(0,0,1.70),66,5,(0,-.6,1.7)),
 burn=((-3.0,-6.6,2.5),(.10,0,1.70),60,(-1.5,-6.4,2.5),(.20,0,1.68),60,5,(-.2,-.7,1.75)),
 malice=((3.0,-7.6,3.1),(0,0,1.45),60,(2.2,-7.9,3.1),(0,0,1.40),60,5.6,(0,-.5,1.6)),
 appoint=((-2.3,-7.2,2.5),(-.10,0,1.66),62,(-1.1,-7.4,2.5),(-.20,0,1.66),60,5,(0,-.2,1.7)),
 market=((4.6,-6.3,3.0),(.25,0,1.42),62,(3.3,-6.7,3.0),(.35,0,1.42),62,5,(.8,-.7,1.6)),
 acquire=((-.9,-8.2,4.4),(0,0,1.45),48,(.9,-6.9,3.5),(0,0,.95),48,7,(0,-1.0,1.4)),
 mirror=((-2.6,-7.0,2.3),(.02,0,1.62),58,(-1.5,-6.7,2.5),(-.10,0,1.56),56,5.6,(.6,-.2,1.6)),
 lim301=((1.7,-6.6,2.8),(-.95,0,1.30),56,(1.0,-6.5,2.8),(-.95,0,1.30),56,5.6,(0,-.4,1.5)),
 lim106=((2.0,-7.4,3.4),(-1.15,0,1.28),47,(1.3,-7.4,3.4),(-1.15,0,1.28),47,5.6,(0,-.4,1.2)),
 lim204=((-1.2,-6.8,2.5),(-.10,0,1.56),56,(-1.6,-7.2,2.5),(-.10,0,1.56),56,5.6,(.6,-.2,1.6)),
 sides=((3.0,-7.4,2.5),(0,0,1.90),57,(1.9,-7.5,2.5),(0,0,1.90),57,5.6,(0,-.4,1.5)),
 spec=((1.9,-5.9,2.3),(-.15,0,1.56),58,(.7,-6.6,2.3),(-.05,0,1.52),58,5,(0,-.05,1.6)),
 last=((-1.2,-10.0,2.5),(.10,0,1.05),41,(1.3,-11.6,3.0),(.10,0,.76),40,8,(0,-.4,2.0)))
CAM['print']=((-.75,-3.1,2.05),(.60,.3,1.66),58,(-.25,-2.0,1.85),(.66,.33,1.64),58,4,(.68,.32,1.62))
import bpy, hvlib as H
from mathutils import Vector
S=json.load(open(A.list)); names=A.shots.split(','); scene=S[names[0]]['scene']; assert all(S[n]['scene']==scene for n in names)
mod=importlib.import_module('s_'+scene.replace('-','_')); cfg=mod.CFG; t0=time.time(); sc=H.setup(A.res,A.samples,A.res*9//16,exposure=cfg.get('exposure',.1),look=cfg.get('look','AgX - Medium High Contrast'))
if cfg.get('bounces'): sc.cycles.max_bounces=sc.cycles.transmission_bounces=cfg['bounces']
mod.PORTRAIT=False; up=mod.build(); cam=sc.camera; print('build %.1fs'%(time.time()-t0),flush=True); part,parts=map(int,A.part.split('/'))
L=lambda a,b,k:tuple(x+(y-x)*k for x,y in zip(a,b))
for n in names:
    p0,g0,l0,p1,g1,l1,f,fo=CAM[n]; out=f'{A.out}/{n}'; os.makedirs(out,exist_ok=True); F=S[n]['frames']
    if A.probe: F=[F[0],F[len(F)//2],F[-1]]
    for o_ in bpy.data.objects:
        if o_.type=='FONT': o_.hide_render=n=='market'      # what breaks there is somebody else's
    for k_,(i,p,o,t,u) in enumerate(F):
        if k_%parts!=part: continue
        fn=f'{out}/{i:04d}.png'
        if os.path.exists(fn) and not A.probe: continue
        e=u*u*(3-2*u) if n in ('h','last','b','print') else u+.08*M(math.tau*u)*-.5
        if n=='last': e=1-(1-u)**2.4
        q=time.time(); cam.location=L(p0,p1,e); g=L(g0,g1,e); H.aim(cam,g); cam.data.lens=l0+(l1-l0)*e; cam.data.dof.aperture_fstop=f; cam.data.dof.focus_distance=(Vector(fo or g)-cam.location).length
        sc.frame_set(i); up(p,o,t); w=time.time()-q; sc.render.filepath=fn; bpy.ops.render.render(write_still=True); print(f'{n} {i} update {w:.2f}s render {time.time()-q-w:.2f}s',flush=True)
