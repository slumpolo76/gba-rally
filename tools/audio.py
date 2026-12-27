"""Musica (dal file mp3 dell'utente) ed effetti sonori sintetizzati, per il Direct Sound."""
import numpy as np, subprocess, os
RATE=16777216/924                 # 18157 Hz: esattamente 304 campioni per fotogramma
rng=np.random.default_rng(3)
os.makedirs('build',exist_ok=True); os.makedirs('data',exist_ok=True)
def save(name,x): x.astype(np.int8).tofile('data/'+name+'.pcm')
def pcm(x,peak=120):
    x=x/np.abs(x).max()*peak
    x=np.round(x); return np.pad(x,(0,(-len(x))%4))
def t(sec): return np.arange(int(sec*RATE))/RATE
def shaped(n,bands):
    """rumore periodico di lunghezza n con picchi alle frequenze date (hz, larghezza, peso)"""
    f=np.fft.rfftfreq(n,1/RATE); g=sum(w*np.exp(-((f-c)/b)**2) for c,b,w in bands)
    return np.fft.irfft(g*np.exp(2j*np.pi*rng.random(len(f))),n)
# motore: armoniche di 16 cicli in 4096 campioni (anello perfetto), con irregolarita' dei cilindri
p=2*np.pi*16*np.arange(4096)/4096
e=sum(a*np.sin(k*p+f) for k,a,f in ((1,.55,0),(2,1,.7),(3,.45,2.1),(4,.7,.3),(6,.35,1.4),(8,.28,2.6),(12,.14,.9)))
e*=1+.3*np.sin(p/2)+.12*np.sin(p/4+1)
nz=shaped(4096,[(500,350,1),(1400,500,.5)]); e+=nz/np.abs(nz).max()*.9*np.maximum(0,np.sin(2*p))
save('engine',np.round(np.tanh(e/np.abs(e).max()*1.8)*105))
# stridio delle gomme
s=shaped(8192,[(1150,90,1),(1720,70,.8),(2600,500,.25),(700,250,.2)])
tt=np.arange(8192)/8192; s*=1+.25*np.sin(2*np.pi*11*tt)
save('skid',pcm(np.tanh(s/s.std()*.6),105))
def env(x,a=.005,r=.05):
    n=len(x); na=max(1,int(a*RATE)); nr=max(1,int(r*RATE))
    g=np.ones(n); g[:na]=np.linspace(0,1,na); g[-nr:]*=np.linspace(1,0,nr)**2; return x*g
def bell(f,d,h=(1,.35,.15),dec=8):
    x=t(d); return env(sum(a*np.sin(2*np.pi*f*(k+1)*x) for k,a in enumerate(h))*np.exp(-x*dec))
def cat(*p): return np.concatenate(p)
save('move',pcm(bell(1320,.07,dec=30),70))
save('select',pcm(cat(bell(880,.06,dec=10),bell(1320,.06,dec=10),bell(1760,.2,dec=14)),95))
save('back',pcm(cat(bell(880,.06,dec=15),bell(587,.14,dec=18)),80))
save('beep',pcm(bell(660,.28,(1,.5,.25,.1),6),105))
save('go',pcm(bell(1320,.6,(1,.5,.3,.15),4)+.6*bell(1760,.6,dec=4),115))
save('lap',pcm(cat(*[bell(f,.09,dec=8) for f in (784,988,1175)],bell(1568,.45,dec=6)),105))
save('finish',pcm(cat(*[bell(f,d,(1,.5,.3),3) for f,d in ((784,.14),(784,.14),(784,.14),(1047,.3),(880,.15),(1047,.7))]),115))
x=t(1.1); n=len(x); k=x/1.1
nz=rng.standard_normal(n)
# turbo: soffio che sale, poi la valvola
def sweep(noise,f0,f1,q=.25):
    out=np.zeros(len(noise)); lp=bp=0.0
    for i,v in enumerate(noise):
        f=2*np.sin(np.pi*(f0+(f1-f0)*i/len(noise))/RATE)
        lp+=f*bp; hp=v-lp-q*bp; bp+=f*hp; out[i]=bp
    return out
w=sweep(nz,300,3200)*np.minimum(1,k*6)*(1-k)**.6 + .8*np.sin(2*np.pi*np.cumsum(200+900*k)/RATE)*(1-k)**2*np.minimum(1,k*20)
save('turbo',pcm(np.tanh(w/w.std()*.55),118))
x=t(.45); low=np.sin(2*np.pi*np.cumsum(140*np.exp(-x*9)+40)/RATE)*np.exp(-x*9)
c=low*1.4+sweep(rng.standard_normal(len(x)),1800,200,.7)/3*np.exp(-x*14)+.25*shaped(len(x),[(2900,300,1)])/np.abs(shaped(len(x),[(2900,300,1)])).max()*np.exp(-x*10)
save('crash',pcm(env(np.tanh(c*1.6),.001,.1),120))
# musica (mp3 dell'utente) e voci
def decode(path,af,extra=[]):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-af',af,'-f','s16le','-'],capture_output=True,check=True)
    return np.frombuffer(raw.stdout,np.int16).astype(float)
m=decode('assets_in/music.mp3','highpass=f=45,treble=g=2:f=5000,aresample=%d:filter_size=64,alimiter=limit=0.97:level=false'%round(RATE))/256
m=np.clip(np.round(m+rng.triangular(-.5,0,.5,len(m))*(np.abs(m)>.6)),-127,127)
save('music',m[:len(m)//304*304])
exec(open('tools/voices.py').read())
for nm in CLIPS:
    v=decode('assets_in/voci/%s.wav'%nm,'aresample=%d:filter_size=64'%round(RATE))
    v=v/np.percentile(np.abs(v),99.5)*112
    save(nm,np.pad(np.clip(np.round(v),-127,127),(0,(-len(v))%4)))
names=['music','engine','skid','move','select','back','beep','go','lap','finish','turbo','crash']+list(CLIPS)
with open('data/audio.s','w') as f:
    f.write('    .section .rodata\n')
    for nm in names:
        f.write('    .global pcm_%s\n    .global pcm_%s_end\n    .balign 4\npcm_%s:\n    .incbin "data/%s.pcm"\npcm_%s_end:\n'%((nm,)*5))
    f.write('    .space 1216\n')
print('effetti pronti')
