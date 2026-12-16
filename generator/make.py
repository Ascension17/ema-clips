import json,subprocess,sys,os,numpy as np,wave
from playwright.sync_api import sync_playwright
FPS=30;D=11.0;SR=44100
def audio(c,path):
    rng=np.random.RandomState(3)
    n=int(SR*D);L=np.zeros(n);R=np.zeros(n);t=np.arange(n)/SR
    STY={'01':(124,[164.8,196.0,246.9,196.0,329.6,246.9,196.0,246.9],[82.4,82.4,65.4,73.4],'sin'),
     '02':(112,[196.0,233.1,293.7,233.1,392.0,293.7,233.1,293.7],[98.0,98.0,77.8,87.3],'tri'),
     '03':(128,[220.0,261.6,329.6,261.6,440.0,329.6,261.6,329.6],[110.0,87.3,98.0,110.0],'sin'),
     '04':(118,[174.6,207.7,261.6,207.7,349.2,261.6,207.7,261.6],[87.3,87.3,69.3,77.8],'tri'),
     '05':(108,[261.6,329.6,392.0,329.6,523.3,392.0,329.6,392.0],[65.4,87.3,98.0,65.4],'sin'),
     '06':(130,[146.8,185.0,220.0,185.0,293.7,220.0,185.0,220.0],[73.4,73.4,98.0,55.0],'tri'),
     '07':(120,[207.7,246.9,311.1,246.9,415.3,311.1,246.9,311.1],[103.8,103.8,82.4,92.5],'sin'),
     '08':(122,[233.1,277.2,349.2,277.2,466.2,349.2,277.2,349.2],[58.3,58.3,77.8,87.3],'tri'),
     '10':(110,[261.6,311.1,392.0,311.1,523.3,392.0,311.1,392.0],[65.4,65.4,77.8,87.3],'sin'),
     '11':(116,[196.0,246.9,293.7,246.9,392.0,293.7,246.9,293.7],[98.0,73.4,82.4,98.0],'tri'),
     '12':(121,[220.0,277.2,329.6,277.2,440.0,329.6,277.2,329.6],[110.0,110.0,82.4,92.5],'sin'),
     '13':(126,[164.8,207.7,246.9,207.7,329.6,246.9,207.7,246.9],[82.4,103.8,69.3,92.5],'tri'),
     '14':(129,[233.1,293.7,349.2,293.7,466.2,349.2,293.7,349.2],[58.3,87.3,65.4,77.8],'sin'),
     '15':(114,[185.0,233.1,277.2,233.1,370.0,277.2,233.1,277.2],[92.5,92.5,69.3,77.8],'tri'),
     '09':(132,[185.0,220.0,277.2,220.0,370.0,277.2,220.0,277.2],[92.5,92.5,73.4,82.4],'sin')}
    bpm,notes,roots,wave_t=STY[c['id'][:2]];beat=60/bpm
    def add(t0,x,g=1.0,pan=0.0):
        i=int(t0*SR)
        if i>=n:return
        x=x[:n-i];L[i:i+len(x)]+=x*g*(1-pan);R[i:i+len(x)]+=x*g*(1+pan)
    def kick(t0):
        tt=np.arange(int(.28*SR))/SR;f=45+90*np.exp(-30*tt)
        add(t0,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-9*tt),.7)
    def hat(t0,g=.10):
        tt=np.arange(int(.06*SR))/SR;add(t0,rng.randn(len(tt))*np.exp(-70*tt),g,.2)
    def bass(t0,f,ln):
        tt=np.arange(int(ln*SR))/SR;add(t0,(np.sin(2*np.pi*f*tt)+.3*np.sin(4*np.pi*f*tt))*np.exp(-4*tt)*np.minimum(1,tt*200),.30)
    def pluck(t0,f,g=.16,pan=0.0):
        tt=np.arange(int(.7*SR))/SR;w=np.sin(2*np.pi*f*tt) if wave_t=='sin' else (2/np.pi)*np.arcsin(np.sin(2*np.pi*f*tt));add(t0,(w+.35*np.sin(4*np.pi*f*tt))*np.exp(-6*tt),g,pan)
    nb=int(D/beat)+1
    start=0.6
    for b in range(nb):
        T=start+b*beat
        if b>=1:kick(T)
        hat(T+beat/2)
        if b%2==1 and b>=3:hat(T,.06)
        bass(T+beat/2,roots[(b//4)%4],beat*.45)
        pluck(T+(beat/2)*(b%2),notes[(b*3)%8],.10,((b%3)-1)*.3)
    # keep sparkle accents on reveals
    tt=np.arange(int(.9*SR))/SR
    x=rng.randn(len(tt))*np.sin(np.pi*tt/.9)**2*.07;add(.2,x)
    for t0 in c.get('hits',[2.6,3.6,4.6,5.6]):
        pluck(t0,659.3,.16);pluck(t0+.06,987.8,.08)
    pluck(8.0,880.0,.2);pluck(8.1,1318.5,.12)
    env=np.minimum(1,t/.5)*np.minimum(1,(D-t)/.9);L*=env;R*=env
    m=max(abs(L).max(),abs(R).max());g=.85/m
    a=(np.stack([L,R],1)*g*32767).astype(np.int16)
    with wave.open(path,'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(a.tobytes())
def render(c,out):
    wav=f'/tmp/{c["id"]}.wav';audio(c,wav)
    tmp=out.replace('.mp4','_tmp.mp4')
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-i',wav,'-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':1920})
        pg.goto('file:///home/claude/video/daily/clip.html');pg.wait_for_timeout(600)
        pg.evaluate('c=>setup(c)',c)
        stills=[float(x) for x in os.environ.get('STILLS','').split(',') if x]
        if stills:
            for s in stills:
                pg.evaluate(f'render({s})');pg.screenshot(path=f'/home/claude/video/daily/still_{c["id"]}_{s}.png')
            b.close();ff.stdin.close();ff.kill();return
        for i in range(int(FPS*D)):
            pg.evaluate(f'render({i/FPS})');ff.stdin.write(pg.screenshot(type='jpeg',quality=90))
        b.close()
    ff.stdin.close();ff.wait();os.rename(tmp,out)
if __name__=='__main__':
    S=json.load(open('scripts.json'));only=sys.argv[1:]
    os.makedirs('out',exist_ok=True)
    for c in S:
        if only and c['id'] not in only:continue
        render(c,f'out/EMA_{c["id"]}.mp4');print('done',c['id'],flush=True)
