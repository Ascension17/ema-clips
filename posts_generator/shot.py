# usage: python3 shot.py 8 9 10   (renders posts.html?d=N to ../posts/ema_post_<N>.png at 1080x1350; rename to the date afterwards)
import sys
from playwright.sync_api import sync_playwright
ids=sys.argv[1:] or ['1']
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1350})
    for d in ids:
        pg.goto(f'file://'+__import__('os').path.abspath('posts.html')+f'?d={d}'); pg.wait_for_timeout(300)
        pg.screenshot(path=f'../posts/ema_post_{d}.png')
    b.close()
