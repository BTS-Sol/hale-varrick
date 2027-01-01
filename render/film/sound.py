"""python sound.py out.wav : voice, room, metal and a little music, all synthesised here."""
import sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
from timeline import *
rs=np.random.RandomState(4); N=int(END*SR)+SR; mix=np.zeros((N,2),np.float32); wet=np.zeros((N,2),np.float32)
def filt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x)
def tt(d): return np.arange(int(d*SR))/SR
def add(x,t,g=1.,pan=0.,rev=0.):
    i=int(t*SR); x=x[:max(0,N-i)]; a=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.3; mix[i:i+len(x)]+=a; wet[i:i+len(x)]+=a*rev
def env(d,a=.005,r=None): t=tt(d); return np.minimum(1,t/a)*np.exp(-t/(r or d/5))
def hit(f=46,d=1.6): t=tt(d); return np.sin(2*np.pi*(f*t+18*(1-np.exp(-t*18))/18))*env(d,.003,d/4)
def ring(fs,d,r): t=tt(d); return sum(np.sin(2*np.pi*f*t+rs.uniform(0,6))*np.exp(-t/(r*rs.uniform(.5,1.2)))*rs.uniform(.4,1) for f in fs)/len(fs)
def noise(d,lo,hi): return filt(filt(rs.randn(int(d*SR)),'high',lo),'low',hi)
def creak(d,f): t=tt(d); p=f*(1+.25*np.cumsum(rs.randn(len(t)))/np.sqrt(len(t))); c=np.cumsum(p)/SR; x=np.sign(np.sin(2*np.pi*c))*np.exp(-((c%1))*9); return filt(filt(x,'high',240),'low',2600)*np.sin(np.pi*t/d)**1.5
def swell(d,lo,hi,p=2.5): return noise(d,lo,hi)*(tt(d)/d)**p
# room
add(noise(END+.5,40,220)*.5+np.sin(2*np.pi*50*tt(END+.5))*.25,0,.030); add(noise(END+.5,2000,7000),0,.0022)
# load: a low chord that leans in for eleven seconds
d=BREAK-ZERO; t=tt(d); u=t/d; drone=sum(np.sin(2*np.pi*(f*t+f*.06*d*u**3/3)+p) for f,p in ((55,0),(55.4,1),(82.5,2),(110.6,.5)))*u**1.6; add(drone,ZERO,.055,rev=.3)
h=sum(np.sin(2*np.pi*(f*t+f*.05*d*u**4/4)) for f in (1244,1318,1865))*u**5; add(h,ZERO,.010,rev=.8)
for k in range(11): add(noise(.02,1500,8000)*env(.02,.0005,.004),ZERO+k,.16,.25,.15); add(ring([2100],.05,.01),ZERO+k,.05,.25)
for q,g,f in ((5.2,.05,70),(7.3,.07,62),(8.4,.09,84),(9.3,.12,58),(9.9,.15,96),(10.4,.18,120)): add(creak(rs.uniform(.35,.7),f),ZERO+q,g,rs.uniform(-.4,.4),.6)
# the break
mix[int((BREAK-.06)*SR):int(BREAK*SR)]*=np.linspace(1,0,int(BREAK*SR)-int((BREAK-.06)*SR))[:,None]
add(noise(.5,300,14000)*env(.5,.0004,.035),BREAK,.75,rev=.5); add(hit(41,2.8),BREAK,.95,rev=.15); add(noise(1.2,60,900)*env(1.2,.001,.16),BREAK,.7,rev=.5); add(ring([412,1033,1680,2391,3380,4710],3.2,.7),BREAK,.55,rev=.7)
for k in range(34): q=rs.exponential(.55)+.12; add(ring(rs.uniform(2600,8200,3),.4,.05),BREAK+q,.10*np.exp(-q*.8),rs.uniform(-.8,.8),.5)
# after it, a slow pulse under the company
chord=lambda fs,d: filt(sum(((tt(d)*f*(1+s))%1-.5) for f in fs for s in (-.002,.0018)),'low',520)*np.minimum(1,tt(d)/1.2)*np.minimum(1,(d-tt(d))/1.5)
def pad(fs,a,b,g): add(chord(fs,b-a+1.2),a,g,-.15,.5)
pad([55,82.4,123.5],T['e1']-.4,T['g1']-.3,.016); pad([49,73.4,110,146.8],T['g1']-.4,T['h1']-.3,.016); pad([55,82.4,130.8,164.8],T['h1']-.3,T['i1']-.6,.016); pad([43.7,65.4,98,130.8],T['i1']-.5,T['j1']-.3,.018); pad([49,73.4,98,146.8],T['j1']-.3,T['k1']-.8,.016); pad([55,82.4,110,164.8,246.9],T['k1']-.7,END-.5,.015)
b=T['f1']-.1
while b<T['k1']-1: add(hit(52,.5),b,.20); b+=.72
add(swell(1.3,300,5000)[::1],T['f1']-1.6,.10,rev=.4)                                        # time runs back
add(hit(44,1.4),T['f1'],.5,rev=.3); add(noise(.5,80,1400)*env(.5,.002,.09),T['f1'],.35,rev=.4)     # press
add(noise(1.5,5200,15000)*env(1.5,.02,.4),T['f2']-.05,.06,rev=.7); add(ring([3100,4650,6200,7040],1.6,.4),T['f2'],.13,rev=.9)   # freeze
add(noise(1.9,70,1100)*np.minimum(1,tt(1.9)/.05)*np.minimum(1,(1.9-tt(1.9))/.5)*(1+.4*np.sin(tt(1.9)*61)),T['f3']-.1,.24,rev=.3)    # burn
add(hit(50,1),T['f4']+1.0,.5,rev=.3); add(hit(40,1),T['f5']+.5,.4,rev=.2)
add(noise(.3,500,12000)*env(.3,.0005,.03),T['g1']+1.0,.4,rev=.5); add(hit(48,1.2),T['g1']+1.0,.5,rev=.3)
add(hit(60,.8),end('g2')-.1,.45,rev=.4); add(ring([980,1470,2200],1.2,.25),end('g2')-.1,.18,rev=.6)
add(swell(1.,500,6000),T['h2']-.9,.07,rev=.4); d=T['i1']-.5-T['h2']; add((np.sin(2*np.pi*110*tt(d))*.5+np.sin(2*np.pi*220.7*tt(d))*.3+noise(d,1800,5200)*.05)*np.minimum(1,tt(d)/.1)*np.minimum(1,(d-tt(d))/.1),T['h2'],.05,rev=.3)
import cues
for q in cues.LIMITS: add(ring([1568,2349],.9,.16),q,.22,.2,.5); add(hit(46,.9),q,.35,rev=.3)
add(ring([784,1175,1568,2349],3.5,.9),cues.DOT,.30,0,.8); add(hit(44,2.),cues.DOT,.5,rev=.3)
# space
n=int(2.4*SR); ir=np.stack([filt(rs.randn(n)*np.exp(-np.arange(n)/SR/.45),'low',5200) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0)); rev=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in (0,1)],1)*.45
bed=mix+rev; v=np.zeros(N,np.float32); RMS={k:np.sqrt((x[np.abs(x)>.02*np.abs(x).max()]**2).mean()) for k,x in CLIP.items()}; M=np.median(list(RMS.values()))
for k,x in CLIP.items(): i=int(T[k]*SR); x=filt(x,'high',75); v[i:i+len(x)]+=x/M*(M/RMS[k])**.6*.105            # level the sentences only part of the way: a whisper stays a whisper
e=np.sqrt(np.maximum(filt(v**2,'low',3,1),0)); duck=1-.45*np.clip(e/.05,0,1)        # the room steps back when someone speaks
voice=v+.05*fftconvolve(v,ir[:,0])[:N]; out=bed*duck[:,None]+voice[:,None]; out=np.tanh(out*1.9)*.74
f=np.minimum(1,np.arange(N)/SR/1.2)*np.clip((END-np.arange(N)/SR)/1.2,0,1); out*=f[:,None]; out=out[:int(END*SR)]
sf.write(sys.argv[1],out,SR,subtype='PCM_16'); print('peak',np.abs(out).max().round(3),'dur',round(len(out)/SR,2))
