"""python split.py recording.mp3 : cuts one recording into one file per sentence, at its pauses."""
import sys,os,json,subprocess,numpy as np,soundfile as sf,imageio_ffmpeg
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','film'); SR=48000
# start and end of every sentence in this recording, in seconds (from the pauses, inner pauses kept)
S=dict(a1=(0,1.47),a2=(2.03,3.48),b1=(4.04,6.96),c1=(7.56,9.21),c2=(9.71,11.99),d1=(12.97,13.99),e1=(14.64,17.78),f1=(18.25,19.03),f2=(19.44,20.32),f3=(20.67,21.62),f4=(22.18,23.29),f5=(23.74,24.94),g1=(25.78,28.06),g2=(28.57,31.02),h1=(31.61,33.64),h2=(34.02,35.11),h3=(35.58,38.20),h4=(38.82,40.21),i1=(40.86,42.78),i2=(43.48,45.88),j1=(46.44,47.74),j2=(48.18,49.55),k1=(50.12,51.00),k2=(51.46,52.38),l1=(52.90,55.62))
os.makedirs(os.path.join(H,'audio','cut'),exist_ok=True); t=os.path.join(H,'audio','cut','_full.wav'); subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),t],check=True); x,_=sf.read(t)
L=list(S.items())
for n,(k,(a,b)) in enumerate(L):
    lo=L[n-1][1][1] if n else 0; hi=L[n+1][1][0] if n+1<len(L) else len(x)/SR
    a=max(a-.06,(a+lo)/2 if n else 0); b=min(b+.16,(b+hi)/2 if n+1<len(L) else hi); y=x[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); y[:f]*=np.linspace(0,1,f); g=int(.05*SR); y[-g:]*=np.linspace(1,0,g); sf.write(f'{H}/audio/cut/{k}.wav',y,SR,subtype='PCM_16')
os.remove(t); print(len(L),'sentences')
