"""Places every spoken sentence on the timeline. All picture and sound cues hang on these times, so a new recording re-times the film."""
import json,os,glob,numpy as np,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); SR=48000
VOICE=os.environ.get('VOICE',os.path.join(HERE,'..','..','..','film','audio','cut'))
LINES=json.load(open(os.path.join(HERE,'lines.json'),encoding='utf8'))
def read(k):
    x,r=sf.read(os.path.join(VOICE,k+'.wav'),always_2d=True); x=x.mean(1)
    e=np.abs(x); g=np.where(e>.012*max(e.max(),1e-6)*1.6)[0]; x=x[max(0,g[0]-int(.02*r)):g[-1]+int(.10*r)]
    return np.interp(np.arange(0,len(x)/r,1/SR),np.arange(len(x))/r,x).astype(np.float32)
CLIP={k:read(k) for k,_ in LINES}; D={k:len(v)/SR for k,v in CLIP.items()}
T={}
def put(k,t): T[k]=t; return t+D[k]
t=put('a1',2.0); t=put('a2',t+.45)
t=put('b1',t+.8); ZERO=t+.10; BREAK=ZERO+11.0            # the eleven seconds are real
t=put('c1',ZERO+1.5); put('c2',t+.45)
t=put('d1',BREAK+2.3)
t=put('e1',t+1.3)
t=put('f1',t+.9); t=put('f2',t+.55); t=put('f3',t+.55); t=put('f4',t+.75); t=put('f5',t+.45)
t=put('g1',t+1.0); t=put('g2',t+.55)
t=put('h1',t+1.0); t=put('h2',t+.6); t=put('h3',t+.35); t=put('h4',t+.7)
t=put('i1',t+1.2); t=put('i2',t+.55)
t=put('j1',t+1.0); t=put('j2',t+.45)
t=put('k1',t+1.5); t=put('k2',t+.55)
t=put('l1',t+1.9); END=t+2.6
def end(k): return T[k]+D[k]
if __name__=='__main__':
    for k,s in LINES: print(f'{k} {T[k]:6.2f} {D[k]:5.2f}  {s}')
    print('zero %.2f break %.2f end %.2f'%(ZERO,BREAK,END))
