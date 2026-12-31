"""python render.py <scene> [--frames a,b,c | all] [--res 960] [--samples 64] [--out dir]"""
import sys,os,time,importlib,argparse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
a=argparse.ArgumentParser(); a.add_argument('scene'); a.add_argument('--frames',default='all'); a.add_argument('--res',type=int,default=960); a.add_argument('--samples',type=int,default=64); a.add_argument('--out',default=os.path.expanduser('~/.hv-render/out').replace('\\','/')); a.add_argument('--skip',action='store_true'); a.add_argument('--portrait',action='store_true'); A=a.parse_args()
import bpy, hvlib as H
mod=importlib.import_module('s_'+A.scene.replace('-','_')); cfg=mod.CFG; NL,NF=cfg['load'],cfg['fail']
t=time.time(); asp=cfg.get('aspect_p' if A.portrait else 'aspect',1.); sc=H.setup(A.res,A.samples,int(A.res*asp)//2*2,exposure=cfg.get('exposure',.1),look=cfg.get('look','AgX - Medium High Contrast'),blur=cfg.get('blur',False))
if cfg.get('bounces'): sc.cycles.max_bounces=sc.cycles.transmission_bounces=cfg['bounces']
mod.PORTRAIT=A.portrait; up=mod.build(); print('build %.1fs'%(time.time()-t),flush=True)
out=os.path.join(A.out,A.scene+('-p' if A.portrait else '')); os.makedirs(out,exist_ok=True)
fr=range(NL+NF) if A.frames=='all' else [int(x)%(NL+NF) for x in A.frames.split(',')]
for i in fr:
    f=f'{out}/{i:04d}.png'
    if A.skip and os.path.exists(f): continue
    t=time.time(); sc.frame_set(i)
    if i<NL: up(i/(NL-1),-1.,i/24)          # load 0..1, not failed
    else: up(1.,(i-NL+1)/cfg.get('fps',30),i/24)  # seconds since the limit
    u=time.time()-t; sc.render.filepath=f; bpy.ops.render.render(write_still=True); print(f'{A.scene} {i} update {u:.2f}s render {time.time()-t-u:.2f}s',flush=True)
