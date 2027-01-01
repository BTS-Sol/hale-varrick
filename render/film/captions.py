"""python captions.py out.vtt : caption track from the timeline. Cues whose words already stand in the picture carry an id that starts with 'seen'."""
import sys
from timeline import LINES,T,end,BREAK,END
def ts(t): return '%02d:%02d:%06.3f'%(t//3600,t//60%60,t%60)
K=[k for k,_ in LINES]; o=['WEBVTT','']
for i,(k,s) in enumerate(LINES):
    a=T[k]-.05; b=end(k)+.45; b=min(b,T[K[i+1]]-.06) if i+1<len(K) else b
    o+=[('seen-' if k in ('d1','k1','k2') else 'line-')+k,f'{ts(a)} --> {ts(b)}',s.replace(' and Varrick',' &amp; Varrick'),'']
open(sys.argv[1],'w',encoding='utf8',newline='\n').write('\n'.join(o)); print('break at %.2f of %.2f = %.2f %%'%(BREAK,END,BREAK/END*100))
