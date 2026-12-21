# T-276: light-theme screenshots of the Explorer (theme key localStorage 'k09l.theme' = 'light', see redesign/site/site.js line 19).
import subprocess, sys, time, socket, hashlib, os
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(sys.argv[1]); OUT = os.path.abspath(sys.argv[2]); T112 = os.path.abspath(sys.argv[3])
s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '--directory', ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
errs, fails, lines = [], [], []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--enable-gpu'])
        ctx = b.new_context(viewport={'width': 1440, 'height': 810})
        ctx.add_init_script("try{localStorage.setItem('k09l.theme','light')}catch(e){}")
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('requestfailed', lambda r: fails.append(r.url))
        for name, hash_ in [('explorer-front-light.png', ''), ('explorer-proofchain-light.png', '#proof')]:
            pg.goto(f'http://127.0.0.1:{port}/index.html{hash_}', wait_until='load')
            pg.wait_for_timeout(3000)
            bg = pg.evaluate("getComputedStyle(document.body).backgroundColor")
            th = pg.evaluate("document.documentElement.getAttribute('data-theme')")
            pg.screenshot(path=os.path.join(T112, name))
            lines.append(f'{name}: data-theme={th} body background={bg}')
        b.close()
finally:
    srv.terminate(); srv.wait()
def md5(f): return hashlib.md5(open(os.path.join(T112, f), 'rb').read()).hexdigest()
for f in ['explorer-front-light.png','explorer-front-dark.png','explorer-proofchain-light.png','explorer-proofchain-dark.png']:
    lines.append(f'md5 {f} {md5(f)}')
lines.append(f'page errors: {len(errs)} {errs[:3]}'); lines.append(f'failed requests: {len(fails)} {fails[:3]}')
open(os.path.join(OUT, 'shots.txt'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
