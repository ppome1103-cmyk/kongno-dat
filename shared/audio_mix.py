"""Original synthesized score and effects, always mixed below narration."""
import numpy as np
import wave

def score(path, total, starts, track, sr=44100):
    rng=np.random.default_rng(track*4839)
    snd=np.zeros(int((total+.05)*sr),np.float32)
    beats=[.51,.38,.59,.67,.37]
    roots=[(45,48,50,43),(50,53,55,48),(48,52,55,50),(40,43,41,38),(47,50,52,45)]
    beat=beats[track-1]
    def put(a,t):
        i=int(t*sr)
        n=min(len(a),len(snd)-i)
        if n>0:snd[i:i+n]+=a[:n]
    def sine(note,d,amp,w=1,decay=5):
        t=np.arange(int(d*sr))/sr
        f=440*2**((note-69)/12)
        a=np.sin(2*np.pi*f*t)+.12*np.sin(4*np.pi*f*t)*w
        return amp*a*np.minimum(t/.012,1)*np.exp(-decay*t)
    for i,t in enumerate(np.arange(0,total,beat)):
        root=roots[track-1][(i//8)%4]
        if i%2==0: put(sine(root,beat*1.4,.041,decay=4),t)
        if i%4 in (1,3) and track!=4: put(sine(root+(12,19,24,19)[i%4],.22,.021,decay=11),t)
        if track in (2,5) or i%4==0:
            u=np.arange(int(.10*sr))/sr
            put(.048*np.sin(2*np.pi*(64*u+3*(1-np.exp(-12*u))))*np.exp(-45*u),t)
    for i,t in enumerate(starts):
        u=np.arange(int(.12*sr))/sr
        n=rng.normal(size=len(u)); n=(n-np.roll(n,1))*.5
        put(.043*n*np.sin(np.pi*u/.12)**2*np.exp(-6*u),max(0,t-.034))
        if i==len(starts)-1 or i in (1,4,8):
            put(sine(69+track,.35,.052,decay=11),t+.014)
    n=int(min(.3,total/2)*sr);snd[:n]*=np.linspace(0,1,n);snd[-n:]*=np.linspace(1,0,n)
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes((np.clip(snd,-1,1)*32767).astype('<i2').tobytes())
