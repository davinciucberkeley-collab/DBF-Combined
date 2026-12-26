"""make_hangar_sections.py - copies three Explorer sections (simulations, proof chain, decision story) into the hangar,
so the hangar serves them itself under its own header and look (AM-329, AM-330).

    python -I redesign/site/make_hangar_sections.py [VIEWER_DIR]      (default ../dbf-hangar/viewer)

Writes VIEWER_DIR/xp/: index.html (app.html with every other section emptied, the Explorer's own bars removed and the
hangar header added), the Explorer's stylesheets and page programs (unchanged but for one line of site.js, see below), and only the data those three sections
read. Nothing is re-computed: the numbers, tables, plots and recorded runs are the Explorer's files, byte for byte
(the flight records lose one key, the path of the run folder on the computer that made them).
Re-run after tools/refresh.py whenever the Explorer changes. Generated: do not edit xp/ by hand (xp.css and xp.js,
the header's own style and program, are written from this file too).
"""
import io, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'dbf-hangar', 'viewer'), 'xp')
KEEP = ('decision', 'sims', 'proof')
PUBLIC = 'https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/'
# where a cross-reference to a section that is not copied goes: the hangar's own page for it, else the Explorer
ELSEWHERE = {'bom': '../index.html#m=bom&d=concept-a-reborn', 'aircraft': '../index.html#m=designs&d=concept-a-reborn', 'build': '../index.html#m=build&d=concept-a-reborn'}
FILES = ['site.css', 'app.css', 'explorer.css', 'hangar-skin.css', 'site.js', 'viewer.js', 'model.js', 'replay.js', 'data/concepts.js',
         'proofs/embed.css', 'proofs/app.js', 'proofs/model.js', 'assets/concept-a.opt.glb']
TREES = ['proofs/data', 'proofs/vendor', 'assets/sims3d']

HEAD = '''<script>(function(){var d=document.documentElement,t=null;d.classList.add('skin-hangar','in-hangar');try{t=localStorage.getItem('plane-theme');}catch(e){}
if(t!=='light')t='dark';d.setAttribute('data-theme',t);
var v=(location.hash||'').slice(1).split(/[\\/?&]/)[0];if(!v){location.replace('#sims');v='sims';}
if(v==='sims'||v==='decision'||v==='proof')d.setAttribute('data-v',v);
try{var r=document.createElement('script');r.type='speculationrules';r.textContent=JSON.stringify({prerender:[{where:{and:[{href_matches:'/*'},{not:{href_matches:'*/reel/*'}}]},eagerness:'moderate'}]});document.head.appendChild(r);}catch(e){}
var q=function(e){if(e.viewTransition){e.viewTransition.ready.catch(function(){});e.viewTransition.finished.catch(function(){});}};addEventListener('pagereveal',q);addEventListener('pageswap',q);})();</script>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource-variable/archivo/index.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/ibm-plex-mono/400.css">
'''
BAR = '''<header class="xp-bar">
  <a class="xp-brand" href="../home.html"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M3 20V10l9-6 9 6v10M7 20v-7h10v7"/></svg>Hangar</a>
  <span class="xp-here" id="xp-here"></span>
  <details class="xp-tools">
    <summary>Tools<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></summary>
    <div id="xp-tools" class="xp-list"></div>
  </details>
  <button id="xp-theme" class="xp-chip" type="button" aria-label="Switch light or dark"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4M12 8a4 4 0 100 8 4 4 0 000-8z"/></svg></button>
</header>
'''
XP_JS = '''// Hangar header on the copied Explorer sections (written by DBF-Combined redesign/site/make_hangar_sections.py; do not edit here).
import { toolsFor, icon } from '../tools.js';
const D = 'concept-a-reborn', root = document.documentElement, NAME = { sims: 'Simulations', proof: 'Proof chain', decision: 'Decision story' }, ID = { sims: 'sims', proof: 'proof', decision: 'story' };
const el = (tag, attrs, ...kids) => { const n = document.createElement(tag); for (const [k, v] of Object.entries(attrs || {})) if (v != null) n.setAttribute(k, v); n.append(...kids); return n; };
const up = (h) => (/^(https?:|\\/)/.test(h) ? h : h.startsWith('xp/') ? h.slice(3) : '../' + h);
function here() {
  const v = (location.hash || '').slice(1).split(/[\\/?&]/)[0];
  const name = NAME[v] || 'Proof chain';   // the proof chain keeps its own place in the address after the first step
  document.getElementById('xp-here').textContent = name; document.title = name + ' · Concept A · Hangar';
  document.getElementById('xp-tools').replaceChildren(el('a', { href: '../home.html#d=' + D }, icon('M3 20V10l9-6 9 6v10M7 20v-7h10v7'), 'Home'),
    ...toolsFor(D).filter((t) => t.id !== ID[v]).map((t) => el('a', { href: up(t.href), target: t.external ? '_blank' : null, rel: t.external ? 'noopener' : null }, icon(t.icon), t.label)));
}
document.getElementById('xp-theme').onclick = () => { const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'; root.setAttribute('data-theme', next); try { localStorage.setItem('plane-theme', next); } catch { /* ignore */ } };
document.addEventListener('click', (e) => { const d = document.querySelector('.xp-tools'); if (d.open && !e.target.closest('.xp-tools')) d.open = false; });
root.removeAttribute('data-v');   // the page program has shown the right section by now
addEventListener('hashchange', () => setTimeout(here)); here();   // this program is loaded after the page program, which sets its own title
'''
XP_CSS = '''/* Hangar header and frame for the copied Explorer sections (written by DBF-Combined redesign/site/make_hangar_sections.py; do not edit here).
   Tokens are the hangar home page's (viewer/home.css). */
html.in-hangar { --x-wall: #f4f3ef; --x-chip: #fff; --x-ink: #0a0a0c; --x-ink-2: #3e3e42; --x-line: #cfcec8; --x-mark: #d1006b; --x-shadow: 0 0 0 1px #cfcec8; }
html.in-hangar[data-theme="dark"] { --x-wall: #08080a; --x-chip: #141417; --x-ink: #f4f3ef; --x-ink-2: #b0afaa; --x-line: #2e2e34; --x-mark: #ff2d8a; --x-shadow: 0 0 0 1px #2e2e34; }
html.in-hangar { color-scheme: light; background-color: var(--x-wall); } html.in-hangar[data-theme="dark"] { color-scheme: dark; }   /* no white frame while the page loads */
/* the section asked for is drawn in the first frame (the page program un-hides it a moment later; xp.js then drops data-v) */
html[data-v="sims"] #sims, html[data-v="decision"] #decision, html[data-v="proof"] #proof { display: block !important; }
html.in-hangar .app-bar, html.in-hangar .side-nav, html.in-hangar #nav, html.in-hangar .nav-scrim, html.in-hangar [data-pclose], html.in-hangar .phead-back { display: none !important; }
html.in-hangar .shell { grid-template-columns: minmax(0, 1fr); max-width: 1500px; margin: 0 auto; }
@media (min-width: 1360px) { html.in-hangar .shell.has-rail { grid-template-columns: minmax(0, 1fr) var(--rail-w); } }
.xp-bar { position: sticky; top: 0; z-index: 50; display: flex; align-items: center; gap: 10px; padding: 20px 54px; font-family: "Archivo Variable", system-ui, sans-serif;
  background: color-mix(in srgb, var(--x-wall) 86%, transparent); backdrop-filter: blur(10px); }
.xp-brand svg { display: none; }
.xp-brand { display: inline-flex; align-items: center; gap: 8px; font: 600 15px "IBM Plex Mono", ui-monospace, monospace; letter-spacing: .3em; text-transform: uppercase; color: var(--x-ink); text-decoration: none; }
.xp-here { font: 400 11.5px "IBM Plex Mono", ui-monospace, monospace; letter-spacing: .08em; text-transform: uppercase; color: var(--x-ink-2); padding-left: 10px; }
.xp-tools { position: relative; margin-left: auto; }
.xp-tools summary, .xp-chip { height: 36px; padding: 0 14px; display: inline-flex; align-items: center; gap: 6px; border: 0; border-radius: 18px; background: none; color: var(--x-ink);
  font: 400 11.5px "IBM Plex Mono", ui-monospace, monospace; letter-spacing: .08em; text-transform: uppercase; box-shadow: var(--x-shadow); cursor: pointer; list-style: none; }
.xp-tools summary::-webkit-details-marker { display: none; }
.xp-chip { width: 36px; padding: 0; justify-content: center; }
.xp-list { position: absolute; right: 0; top: 44px; min-width: 220px; padding: 6px; border-radius: 14px; background: var(--x-chip); box-shadow: var(--x-shadow); display: grid; }
.xp-list a { display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 10px; color: var(--x-ink); font-weight: 600; font-size: 14px; text-decoration: none; }
.xp-list a:hover { background: color-mix(in srgb, var(--x-ink) 8%, transparent); }
.xp-bar :focus-visible { outline: 2px solid var(--x-mark); outline-offset: 2px; }
@media (max-width: 600px) { .xp-bar { padding: 12px 14px; } .xp-here { display: none; } }
/* the proof chain's own bar (search, Guide / Requirements / Overview) sat behind the hangar bar: start it below, and shorten the app by the same amount */
html.in-hangar #proofapp { margin-top: 68px; } html.in-hangar #proofapp .app { height: calc(100vh - 84px); min-height: 0; }
/* page changes inside the hangar cross-fade, as on the other hangar pages */
@view-transition { navigation: auto; }
::view-transition-old(root), ::view-transition-new(root) { animation-duration: .12s; }
@media (prefers-reduced-motion: reduce) { ::view-transition-old(root), ::view-transition-new(root) { animation: none; } }
'''

def main():
    s = io.open(os.path.join(HERE, 'app.html'), encoding='utf-8').read()
    # 1. empty every top-level section that is not copied (their ids stay, so the page program finds them)
    views = [(m.start(), m.end(), m.group(1)) for m in re.finditer(r'<section class="view" id="([\w-]+)" hidden>', s)]
    end_all = s.index('</main>', views[-1][0])
    out, at, dropped = [], 0, []
    for k, (a, b, vid) in enumerate(views):
        nxt = views[k + 1][0] if k + 1 < len(views) else end_all
        if vid in KEEP: continue
        out.append(s[at:b]); out.append('\n</section>\n'); at = nxt; dropped.append(vid)
    out.append(s[at:]); s = ''.join(out)
    # 2. cross-references to sections that were not copied
    ids = set(re.findall(r'\bid="([^"]+)"', s)); n_else = [0, 0]
    def ref(m):
        h = m.group(2); top = h.split('/')[0].split('-')[0]
        if h in ids or h.split('/')[0] in KEEP or h.startswith(('n=', 'n/', 'proof')): return m.group(0)
        if top in ELSEWHERE: n_else[0] += 1; return m.group(1) + ELSEWHERE[top] + '"'
        n_else[1] += 1; return m.group(1) + PUBLIC + '#' + h + '" target="_blank" rel="noopener"'
    s = re.sub(r'(<a\b[^>]*?\bhref=")#([^"]+)"', ref, s)
    # 3. the hangar look always, the hangar header, the header's style and program
    a = s.index('<script>(function(){var d=document.documentElement'); b = s.index('</script>', a) + len('</script>')
    s = s[:a] + HEAD.rstrip('\n') + s[b:]
    s = s.replace('<title>Concept A Explorer</title>', '<title>Concept A · Hangar</title>', 1)
    a = s.index('<link rel="stylesheet" href="hangar-skin.css'); b = s.index('>', a) + 1
    s = s[:b] + '\n<link rel="stylesheet" href="xp.css">' + s[b:]
    a = s.index('<header class="ds-topbar app-bar">'); s = s[:a] + BAR + s[a:]
    a = s.index('<script type="module" src="site.js'); a = s.index('</script>', a) + len('</script>'); s = s[:a] + '\n<script type="module" src="xp.js"></script>' + s[a:]
    # app.html starts with its title, scripts and stylesheets and has no <head> of its own: here they go into a real <head>, so the
    # stylesheets hold the first frame back until they are in (left in the body they let a white, unstyled frame through)
    cut = s.index('<svg width="0"'); top, s = s[:cut], s[cut:]
    assert '<link rel="stylesheet" href="xp.css">' in top and 'importmap' in top
    # the Google Fonts stylesheet (mono and serif faces; they swap in when ready) must not hold the first frame: it cost about 0.2 s on each visit
    m = re.search(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^"]+">', top); assert m
    top = top.replace(m.group(0), m.group(0).replace('rel="stylesheet"', 'rel="stylesheet" media="print" onload="this.media=\'all\'"'))
    doc = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<link rel="icon" href="data:,">\n'
           + top.strip('\n') + '\n</head>\n<body>\n' + s.lstrip('\n') + '\n</body>\n</html>\n')
    # 4. write: the page, then the Explorer's own files and the pictures the kept sections show
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    w = lambda name, text: io.open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n').write(text)
    w('index.html', doc); w('xp.css', XP_CSS); w('xp.js', XP_JS)
    # srcset too: the dark version of each themed plot is named only there, and the hangar opens dark (review R1 2026-12-20, finding 1)
    pics = sorted(set(p.split('?')[0] for p in re.findall(r'(?:src|srcset|href|data-lightbox)="(assets/[^"]+)"', s)))
    for f in FILES + pics:
        src = os.path.join(HERE, f)
        if not os.path.isfile(src): print('MISSING', f); continue
        os.makedirs(os.path.dirname(os.path.join(OUT, f)), exist_ok=True); shutil.copyfile(src, os.path.join(OUT, f))
    for t in TREES: shutil.copytree(os.path.join(HERE, t), os.path.join(OUT, t))
    # the recorded flights name the run folder on the computer that made them (meta.setup.cfg.cmd_file): no page reads it, so it is not copied (hangar T215, T219)
    n_cmd = 0; sims = os.path.join(OUT, 'assets', 'sims3d')
    for f in sorted(os.listdir(sims)):
        if not f.endswith('.json'): continue
        old = io.open(os.path.join(sims, f), encoding='utf-8', newline='').read()
        new, n = re.subn(r'"cmd_file":\s*"(?:[^"\\]|\\.)*",\s*', '', old); n_cmd += n
        if n: io.open(os.path.join(sims, f), 'w', encoding='utf-8', newline='').write(new)
    # the one change to a copied program: the aircraft section is emptied, so its 3-D viewer is not started
    js = io.open(os.path.join(OUT, 'site.js'), encoding='utf-8').read(); assert js.count('\nstartViewer();\n') == 1
    w('site.js', js.replace('\nstartViewer();\n', '\n// startViewer();   (not started in the hangar copy: the aircraft section is not copied)\n'))
    # nothing in the copy may name a personal folder
    bad = [os.path.relpath(os.path.join(r, f), OUT) for r, _, fs in os.walk(OUT) for f in fs if f.endswith(('.html', '.js', '.json', '.css', '.txt'))
           and re.search(r'[A-Za-z]:[\\/]+Users[\\/]|/home/\w|/Users/\w', io.open(os.path.join(r, f), encoding='utf-8', errors='replace').read())]
    if bad: raise SystemExit('personal folder path in the copy: ' + ', '.join(bad))
    size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(OUT) for f in fs)
    print('xp/: index.html %d bytes; emptied %s; %d pictures; cross-references: %d to hangar pages, %d to the Explorer; %d run-folder paths left out; %.1f MB in all'
          % (len(doc), ', '.join(dropped), len(pics), n_else[0], n_else[1], n_cmd, size / 1e6))

if __name__ == '__main__':
    main()
