"""cache_tags.py - set every Explorer cache tag (?v=...) from the content of the file it points at (2026-12-02, part of tools/refresh.py).

    python -I tools/cache_tags.py [--check]

A browser keeps a file until its URL changes. The tags were bumped by hand (a date) and were often missed, so viewers saw old
data after a rebuild. Now each `<path>?v=<tag>` in the Explorer sources whose <path> is a file under redesign/site gets
tag = the first 10 hex characters of the SHA-256 of that file: it changes exactly when the file changes.
Files scanned: redesign/site/app.html and the site scripts that load other files. Tags on paths built at run time (a variable
in the path) or on files that do not exist are left alone and listed. --check reports tags that would change (exit 1).
"""
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'redesign', 'site')
SOURCES = ['app.html', 'site.js', 'viewer.js', 'replay.js', 'fea-view.js', 'proofs/app.js']
REF = re.compile(r"""(?P<path>[A-Za-z0-9_./-]+\.(?:js|css|json|glb|mp4|webp|png|jpg|svg))\?v=(?P<tag>[A-Za-z0-9]+)""")


def content_tag(path):
    with open(path, 'rb') as f:
        data = f.read()
    if path.endswith(('.js', '.css', '.json', '.html', '.svg')):
        data = data.replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()[:10]


def main():
    check = '--check' in sys.argv
    changed, unresolved = [], set()
    for src in SOURCES:
        sp = os.path.join(SITE, src)
        if not os.path.exists(sp):
            continue
        text = open(sp, encoding='utf-8').read()
        base = os.path.dirname(sp)

        def fix(m):
            rel = m.group('path')
            cand = [os.path.normpath(os.path.join(base, rel)), os.path.normpath(os.path.join(SITE, rel))]
            if src.startswith('proofs/'):
                cand.append(os.path.normpath(os.path.join(SITE, 'proofs', rel)))
            p = next((c for c in cand if os.path.isfile(c)), None)
            if p is None:
                unresolved.add(rel)
                return m.group(0)
            if p == sp:
                return m.group(0)
            t = content_tag(p)
            if t != m.group('tag'):
                changed.append('%s: %s %s -> %s' % (src, rel, m.group('tag'), t))
            return '%s?v=%s' % (rel, t)
        new = REF.sub(fix, text)
        if new != text and not check:
            open(sp, 'w', encoding='utf-8', newline='').write(new)
    for c in changed:
        print(('WOULD ' if check else '') + c)
    if unresolved:
        print('left alone (not a file under redesign/site): %s' % ', '.join(sorted(unresolved)[:12]))
    print('cache tags: %d %s' % (len(changed), 'to change' if check else 'updated'))
    return 1 if (check and changed) else 0


if __name__ == '__main__':
    sys.exit(main())
