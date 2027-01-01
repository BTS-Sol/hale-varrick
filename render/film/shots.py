"""python shots.py : writes ~/.hv-render/film/shots.json, the list of film shots with the state of the specimen in every frame (24 per second)."""
import json,os
from timeline import T,D,end,ZERO,BREAK as B,END
import cues
FPS=24; DIR=os.path.expanduser('~/.hv-render/film')
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def mix(a,b,u): return a+(b-a)*u
def load(t): return min(max((t-ZERO+1.2)/(B-ZERO+1.2),0),1)**1.15*.985
LF={'hv-101':(76,30),'hv-102':(92,32),'hv-103':(84,32),'hv-104':(72,34),'hv-105':(108,36),'hv-106':(100,34),'hv-201':(110,42),'hv-204':(104,38),'hv-301':(110,36),'hv-303':(126,36),'hv-403':(132,40)}
def st(s,x):
    """state at site frame x: (load 0..1, seconds since the limit)"""
    n=LF[s][0]; return (max(x,0)/(n-1),-1.) if x<=n-1 else (1.,(x-n+1)/30)
def lim(s,m):
    n,f=LF[s]; a=next(c for c in cues.LIM if c[0]==s); L=a[2]-a[1]
    return lambda u,t: st(s,mix(n*(.40 if s!='hv-204' else .6),n-1,u/m) if u<m else n-1+(u-m)*L*(26 if s!='hv-204' else 24))
V4=T['f4']-.3; V5=T['f5']-.2; G1=T['g1']-.45; G2=T['g2']-.3; H1=T['h1']-.45; H2=T['h2']-.15; H4=T['h4']-.35; J1=T['j1']-.45; J2=T['j2']-.2; F0=T['f1']-.12; E0=T['e1']-.35; D0=T['d1']-.2; L0=cues.LAST
REV=E0+.55; RT=F0-.55-REV                                                          # time runs backwards between these
def rev(t): q=ease((t-REV)/RT); return (1.,mix(1.55,0.001,q/.55)) if q<.55 else (mix(.985,0,(q-.55)/.45),-1.)
CUTG=T['g1']+1.0
# name, start, end, scene, state(u,t), every n-th frame is rendered
SHOTS=[('a',0,T['a2']-.25,'hero',lambda u,t:(0.,-1.),2),
 ('b',T['a2']-.25,ZERO+3.4,'hero',lambda u,t:(load(t),-1.),2),
 ('c',ZERO+3.4,ZERO+6.6,'hero',lambda u,t:(load(t),-1.),2),
 ('d',ZERO+6.6,B-.9,'hero',lambda u,t:(load(t),-1.),1),
 ('e',B-.9,B+1.05,'hero',lambda u,t:(load(t),-1.) if t<B else (1.,.012+(t-B)*.62),1),
 ('f',B+1.05,D0,'hero',lambda u,t:(1.,.05+(t-B-1.05)*.17),1),
 ('g',D0,E0,'hero',lambda u,t:(1.,.95+(t-D0)*.24),1),
 ('h',E0,F0,'hero',lambda u,t:rev(t),1),
 ('press',F0,T['f2']-.2,'hv-101',lambda u,t:st('hv-101',mix(16,75,ease(u*1.1))),1),
 ('freeze',T['f2']-.2,T['f3']-.2,'hv-103',lambda u,t:st('hv-103',mix(30,97,u)),1),
 ('burn',T['f3']-.2,V4,'hv-201',lambda u,t:st('hv-201',mix(4,104,u**.8)),1),
 ('malice',V4,V5,'hv-105',lambda u,t:st('hv-105',mix(90,138,u)),1),
 ('appoint',V5,G1,'hv-102',lambda u,t:st('hv-102',mix(66,123,u)),1),
 ('market',G1,G2,'hv-104',lambda u,t:st('hv-104',mix(44,71,(t-G1)/(CUTG-G1)) if t<CUTG else 71+(t-CUTG)*19),1),
 ('acquire',G2,H1,'triad-mirage',lambda u,t:(ease((t-G2-.45)/(end('g2')-G2-.5)),-1.),1),
 ('mirror',H2-.35,H4,'hv-204',lambda u,t:(mix(.10,.34,u),-1.),1),
 ('print',H4,cues.LIM[0][1],'hv-204',lambda u,t:(mix(.32,.74,ease(u)),-1.),1),
 ('lim301',*cues.LIM[0][1:],'hv-301',lim('hv-301',cues.MEET),1),
 ('lim106',*cues.LIM[1][1:],'hv-106',lim('hv-106',cues.MEET),1),
 ('lim204',*cues.LIM[2][1:],'hv-204',lim('hv-204',.62),1),
 ('sides',J1,J2,'hv-303',lambda u,t:st('hv-303',mix(0,70,u)),1),
 ('spec',J2,cues.LOGO,'hv-403',lambda u,t:st('hv-403',mix(24,112,u)),1),
 ('last',L0,END-2.2,'hero',lambda u,t:(0.,-1.),1)]
if __name__=='__main__':
    out={}; os.makedirs(DIR,exist_ok=True)
    for n,a,b,s,f,ev in SHOTS:
        i0,i1=round(a*FPS),round(b*FPS); N=i1-i0; idx=sorted(set(list(range(0,N,ev))+[N-1])); fr=[]
        for i in idx: t=(i0+i)/FPS; u=i/max(N-1,1); p,o=f(u,t); fr.append([i,round(float(p),5),round(float(o),5),round(t,4),round(u,5)])
        out[n]=dict(scene=s,start=i0,n=N,every=ev,frames=fr)
    json.dump(out,open(os.path.join(DIR,'shots.json'),'w')); print({k:len(v['frames']) for k,v in out.items()},'total',sum(len(v['frames']) for v in out.values()))
