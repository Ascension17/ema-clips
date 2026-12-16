import json,subprocess,sys,os,re
from playwright.sync_api import sync_playwright
import music2
FPS=30
THEMES=['emerald','midnight','noir','emerald','wine','teal','ivory','emerald','noir','midnight','wine','emerald','teal','ivory','midnight']
HOOKS=['pop','slide','drop','flip']; TRANS=['slide','zoom','wipe','rise','flash']; FXS=['grid','rays','dots','orbs']
SKINS={'poll':['cards','kinetic','notif'],'tip':['cards','kinetic','notif'],'nobody':['stack','chat','kinetic']}
def style_for(S):
    cnt={};out={}
    for i,c in enumerate(S):
        k=cnt.get(c['type'],0);cnt[c['type']]=k+1
        out[c['id']]=dict(theme=THEMES[i%len(THEMES)],skin=SKINS[c['type']][k%3],hook=HOOKS[i%4],trans=TRANS[(i*2)%5],fx=FXS[(i*3)%4],prof=(i*5)%12)
    return out
def plain(html): return re.sub(r'<[^>]+>','',html)
def render(c,sty,out,stills=None,theme=None):
    c=dict(c);c.update(sty)
    for k in ('skin','hook','trans','fx'):
        if os.environ.get(k.upper()):c[k]=os.environ[k.upper()]
    if os.environ.get('PROF'):c['prof']=int(os.environ['PROF'])
    if theme:c['theme']=theme
    n=len(plain(c['title']).split());hsp=min(.5,3.0/n)
    words=[.25+i*hsp for i in range(n)]
    N=len(c['items']) if c['type']!='nobody' else 3
    events=[4+2*i for i in range(N)] if c['type']!='nobody' else [4,7,10]
    wav=f'/tmp/{c["id"]}_v2.wav'
    info=music2.build(c['prof'],events,words,wav,seed=int(c['id'][:2]))
    c['bpm']=info['bpm'];D=info['dur']
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':1920})
        pg.goto('file://'+os.path.join(os.path.dirname(os.path.abspath(__file__)),'clip2.html'));pg.wait_for_timeout(500)
        pg.evaluate('c=>setup(c)',c)
        if stills:
            for sb in stills:
                t=sb*60/info['bpm'];pg.evaluate(f'render({t})');pg.screenshot(path=f'/tmp/st_{c["id"]}_{sb}.png')
            b.close();return info
        tmp=out.replace('.mp4','_tmp.mp4')
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-i',wav,
          '-af','loudnorm=I=-15:TP=-1.5:LRA=7','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-r','30',
          '-c:a','aac','-b:a','160k','-ar','44100','-shortest','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
        for i in range(int(FPS*D)):
            pg.evaluate(f'render({i/FPS})');ff.stdin.write(pg.screenshot(type='jpeg',quality=88))
        b.close();ff.stdin.close();ff.wait();os.rename(tmp,out)
    return info
if __name__=='__main__':
    S=json.load(open('scripts.json'));ST=style_for(S);only=sys.argv[1:]
    os.makedirs('out',exist_ok=True)
    for c in S:
        if only and c['id'] not in only:continue
        s=os.environ.get('STILLB');stills=[float(x) for x in s.split(',')] if s else None
        info=render(c,ST[c['id']],f'out/EMA_{c["id"]}.mp4',stills,os.environ.get('THEME'))
        print('done',c['id'],ST[c['id']],info,flush=True)
