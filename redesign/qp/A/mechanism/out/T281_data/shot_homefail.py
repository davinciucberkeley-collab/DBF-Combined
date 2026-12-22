import sys, threading, http.server, functools, os
from playwright.sync_api import sync_playwright
root, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = 'http://127.0.0.1:%d/home.html' % srv.server_address[1]
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--enable-gpu'])
    for name, block in (('ok', None), ('three-blocked', '**/three.module.js'), ('homejs-blocked', '**/home.js')):
        for w, h in ((1440, 810), (390, 844)):
            pg = b.new_page(viewport={'width': w, 'height': h})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            if block: pg.route(block, lambda r: r.abort())
            pg.goto(url); pg.wait_for_timeout(5000)
            m = pg.locator('#stage-msg')
            print(name, w, 'msg hidden:', m.get_attribute('hidden') is not None, '| text:', m.inner_text()[:90] if m.is_visible() else '', '| h1:', pg.locator('#name').inner_text(), '| go visible:', pg.locator('#go').is_visible(), '| role:', m.get_attribute('role'), '| errs', len(errs))
            pg.screenshot(path='%s/%s-%d.png' % (out, name, w)); pg.close()
    b.close()
