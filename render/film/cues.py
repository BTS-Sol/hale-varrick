"""Cut points shared by picture and sound."""
from timeline import T,D,end,ZERO,BREAK,END
I0=T['i1']-.55; I3=T['i2']+.15; s=(I3-I0)/2
LIM=[('hv-301',I0,I0+s),('hv-106',I0+s,I3),('hv-204',I3,T['j1']-.45)]        # three limits, each met at its mark
MEET=.50                                                                        # share of the shot at which the limit is reached
LIMITS=[a+(b-a)*MEET if k!='hv-204' else a+(b-a)*.62 for k,a,b in LIM]
LOGO=end('j2')+.55; DOT=T['k1']-.15; LAST=T['l1']-.75
