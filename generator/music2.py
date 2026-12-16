import numpy as np, wave
from scipy.signal import butter, lfilter
SR=44100
TOTAL_BEATS=22          # hook 0-4, content 4-12, payoff 12-16, end card 16-22
# (name, bpm, [(lowest chord note, quality)x4], arp pattern)  same family as the earlier demo music
PROFILES=[
 ('sun',   100,[(55,'M'),(52,'m'),(48,'M'),(50,'M')],[0,2,4,2,3,4,2,1]),
 ('warm',  108,[(57,'m'),(53,'M'),(48,'M'),(55,'M')],[0,2,4,3,2,4,3,1]),
 ('glide', 118,[(53,'M'),(50,'m'),(46,'M'),(48,'M')],[0,2,4,2,1,3,4,3]),
 ('night',  92,[(61,'m'),(57,'M'),(52,'M'),(56,'m')],[0,3,2,4,1,3,2,4]),
 ('rise',   96,[(50,'M'),(47,'m'),(43,'M'),(45,'M')],[0,2,4,2,3,4,2,1]),
 ('coast', 104,[(52,'M'),(49,'m'),(45,'M'),(47,'M')],[0,2,3,4,3,2,4,1]),
 ('amber', 112,[(58,'M'),(55,'m'),(51,'M'),(53,'M')],[0,2,4,2,4,3,2,1]),
 ('dusk',  110,[(50,'m'),(46,'M'),(53,'M'),(48,'M')],[0,3,4,2,0,3,4,2]),
 ('flame', 120,[(57,'m'),(55,'M'),(53,'M'),(52,'M')],[0,2,4,3,2,4,2,3]),
 ('lift',  124,[(48,'M'),(55,'M'),(57,'m'),(53,'M')],[0,2,4,2,3,4,3,1]),
 ('mist',   98,[(54,'m'),(50,'M'),(57,'M'),(52,'M')],[0,3,2,4,3,1,4,2]),
 ('neon',  116,[(55,'m'),(51,'M'),(58,'M'),(53,'M')],[0,2,4,3,1,3,4,2]),
]
def voicing(low,q): return [low,low+7,low+12,low+(15 if q=='m' else 16),low+19]
def build(profile_idx, events, words, path, seed=7):
    name,bpm,prog,arp=PROFILES[profile_idx%len(PROFILES)]
    BEAT=60/bpm; D=TOTAL_BEATS*BEAT+0.4; N=int(SR*D)
    L=np.zeros(N);R=np.zeros(N); rng=np.random.default_rng(seed)
    def add(sig,t0,pan=0.0,gain=1.0):
        i=int(t0*SR)
        if i>=N or i<0: return
        sig=sig[:N-i]*gain
        L[i:i+len(sig)]+=sig*(1-max(0,pan)); R[i:i+len(sig)]+=sig*(1+min(0,pan))
    def lp(x,f,o=2): b,a=butter(o,f/(SR/2),'low'); return lfilter(b,a,x)
    def hp(x,f,o=2): b,a=butter(o,f/(SR/2),'high'); return lfilter(b,a,x)
    hz=lambda m:440*2**((m-69)/12)
    def pluck(m,dur=1.2,amp=.5):
        n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
        x=np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*6)+.15*np.sin(2*np.pi*3*f*t)*np.exp(-t*10)
        return x*np.exp(-t*4.5)*np.minimum(1,t/.004)*amp
    def bell(m,dur=1.6,amp=.4):
        n=int(dur*SR);t=np.arange(n)/SR;f=hz(m)
        x=np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*5)+.3*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*9)
        return x*np.exp(-t*2.6)*np.minimum(1,t/.003)*amp
    def pad(ms,dur,amp=.1):
        n=int(dur*SR);t=np.arange(n)/SR;x=np.zeros(n)
        for m in ms:
            f=hz(m)
            for dt in (-.0035,0,.0035):
                x+=np.sin(2*np.pi*f*(1+dt)*t+rng.random()*6)+.3*np.sin(2*np.pi*2*f*(1+dt)*t)
        x=lp(x,1700); e=np.minimum(1,t/.5)*np.minimum(1,(dur-t)/1.2)
        return x*e*amp/len(ms)
    def kick(amp=.55):
        n=int(.32*SR);t=np.arange(n)/SR;f=45+90*np.exp(-t*22)
        return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*11)*amp
    def hat(amp=.12,dur=.05):
        n=int(dur*SR);x=hp(rng.standard_normal(n),7000);return x*np.exp(-np.arange(n)/SR/.012)*amp
    def clap(amp=.16):
        n=int(.16*SR);t=np.arange(n)/SR;x=hp(rng.standard_normal(n),1200)*np.exp(-t*28);return lp(x,6500)*amp
    def whoosh(dur=.6,f0=400,f1=5000,amp=.25):
        n=int(dur*SR);x=rng.standard_normal(n);t=np.linspace(0,1,n);out=np.zeros(n);seg=2048
        for i in range(0,n,seg):
            f=f0*(f1/f0)**t[min(i,n-1)]
            b,a=butter(2,[max(80,f*.6)/(SR/2),min(.99,f*1.4/(SR/2))],'band');out[i:i+seg]=lfilter(b,a,x[i:i+seg])
        return out*(np.sin(np.pi*t)**1.5)*amp*3
    def pop(amp=.35):
        n=int(.12*SR);t=np.arange(n)/SR;f=600+700*(1-np.exp(-t*60));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)*amp
    def tick(amp=.3):
        n=int(.04*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*1900*t)*np.exp(-t*160)*amp
    def sub(dur=1.4,amp=.6):
        n=int(dur*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*(55-12*t/dur)*t)*np.exp(-t*2.4)*amp
    T=lambda b:b*BEAT
    chords=[voicing(l,q) for l,q in prog]; roots=[l-12 for l,q in prog]
    # pads: one chord a bar; the last (bar 4 = V) leads back to the tonic for the end card
    for bar in range(4): add(pad(chords[bar%4],4*BEAT+.9,.16),T(bar*4))
    add(pad(chords[0],6*BEAT+.4,.19),T(16))
    # --- section 1: hook, beats 0-4: pad, soft ticks, one low thump with the first word
    add(sub(1.1,.38),0); add(bell(chords[0][4]+12,1.5,.2),0.01,.2)
    for k in range(1,4): add(tick(.14),T(k),.25)
    # words landing on screen
    for i,wb in enumerate(words): add(tick(.2),T(wb)+.004,-.3 if i%2 else .3)
    # --- build into the drop: riser + whoosh finishing on beat 4
    add(whoosh(.9,300,6000,.22),T(4)-.82)
    # --- section 2/3: groove from beat 4 to 16 (lift at 12)
    step=0; t=T(4); end=T(16)
    while t<end-.01:
        beat=step/2; b=4+beat; bar=int(beat//4); ch=bar%4; notes=chords[ch]; lift=b>=12
        add(pluck(notes[arp[step%8]]+12,1.2,.30),t,(-.35 if step%2 else .35))
        if lift and step%2==1: add(pluck(notes[arp[(step+3)%8]]+24,.7,.12),t+BEAT/4,.45 if step%4==1 else -.45)
        if step%2==0 and (step//2)%4 in (0,2,3):
            n=int(.5*SR); add(lp(np.sin(2*np.pi*hz(roots[ch])*np.arange(n)/SR)*np.exp(-np.arange(n)/SR/.25),300)*.45,t)
        if step%2==0: add(kick(.52),t)
        if step%2==1: add(hat(.10),t,.3)
        if lift and step%2==0 and (step//2)%2==1: add(clap(.14),t,.1)
        t+=BEAT/2; step+=1
    add(sub(1.0,.5),T(4))                       # the drop
    # content reveals: pops on the exact beats things appear
    for i,eb in enumerate(events): add(pop(.30),T(eb)+.01,(-.4 if i%2==0 else .4)); add(tick(.25),T(eb))
    # --- payoff at 12: bell hit + sweep
    add(whoosh(.8,400,5500,.2),T(12)-.7); add(sub(.9,.34),T(12))
    for i,m in enumerate([chords[3][2],chords[3][3],chords[3][4]]): add(bell(m+12,1.2,.22),T(12)+i*BEAT/4,(i-1)*.3)
    add(bell(chords[3][4]+12,1.0,.2),T(14))
    # riser into the end card
    add(whoosh(.9,300,7000,.24),T(16)-.85)
    # --- end card at 16: drums out, bell arpeggio lands with each element, big sub
    add(sub(1.8,.6),T(16))
    tonic=chords[0]
    for i,(m,bb) in enumerate(zip([tonic[2]+12,tonic[3]+12,tonic[4]+12,tonic[2]+24],[16,16.5,17,17.5])):
        add(bell(m,1.6,.3),T(bb),(i-1.5)*.3)
    add(pluck(tonic[4]+12,1.2,.2),T(19),.3); add(pluck(tonic[3]+12,1.2,.16),T(20),-.3)
    M=np.stack([L,R],1)
    fade=np.ones(N); a=int(.03*SR); fade[:a]=np.linspace(0,1,a); b=int(.45*SR); fade[-b:]=np.linspace(1,0,b)
    M*=fade[:,None]; M=np.tanh(M*1.1); M/=np.max(np.abs(M))/.89
    w=wave.open(path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((M*32767).astype('<i2').tobytes()); w.close()
    return dict(name=name,bpm=bpm,dur=D)
if __name__=='__main__':
    import sys
    print(build(int(sys.argv[1]) if len(sys.argv)>1 else 0,[4,6,8,10],[0.25+i*.25 for i in range(8)],'/tmp/m2_test.wav'))
