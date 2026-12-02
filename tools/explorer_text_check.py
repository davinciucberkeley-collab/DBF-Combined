"""explorer_text_check.py - guard for the Explorer text pass (2026-12-02, Dillon: 'limit the text, more bullet points and diagrams').

    python -I tools/explorer_text_check.py snapshot <out.json>     # before editing: record facts per page from redesign/site/index.html
    python -I tools/explorer_text_check.py check <before.json>    # after editing + make_index.py: compare

Per Explorer page (<section class="view" id=...>) it records
  - every number token (e.g. 0.58, 1,997.94, 26.87) and every decision / task / amendment id (D-267, T-109, AM-089, TP-11),
    as a multiset, from the visible text (tags stripped, <details> content INCLUDED: history may move there, not vanish);
  - prose paragraphs longer than 300 characters (count and total), outside tables and <pre>.
check FAILS if any page lost a number or id (count dropped), and reports the long-paragraph totals before / after.
"""
import collections
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'redesign', 'site', 'index.html')
TOK = re.compile(r'\b(?:D|T|AM|TP|AR|CL-A)-[0-9A-Z][0-9A-Z-]*\b|(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])')


def pages():
    s = open(INDEX, encoding='utf-8').read()
    s = re.sub(r'<script\b.*?</script>|<style\b.*?</style>', ' ', s, flags=re.S)
    marks = [(m.start(), m.group(1)) for m in re.finditer(r'<section class="view" id="([a-z0-9-]+)"', s)]
    out = {}
    for i, (st, name) in enumerate(marks):
        out[name] = s[st:marks[i + 1][0] if i + 1 < len(marks) else len(s)]
    return out


def text(h):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))).strip()


def facts(h):
    toks = collections.Counter(t.replace(',', '') for t in TOK.findall(text(h)))
    body = re.sub(r'<table\b.*?</table>|<pre\b.*?</pre>', ' ', h, flags=re.S)
    long_ = [len(text(m.group(1))) for m in re.finditer(r'<p\b[^>]*>(.*?)</p>', body, flags=re.S) if len(text(m.group(1))) > 300]
    return {'tokens': toks, 'long_n': len(long_), 'long_chars': sum(long_)}


def main():
    mode, path = sys.argv[1], sys.argv[2]
    cur = {n: facts(h) for n, h in pages().items()}
    if mode == 'snapshot':
        json.dump({n: dict(f, tokens=dict(f['tokens'])) for n, f in cur.items()}, open(path, 'w', encoding='utf-8'), indent=1)
        print('snapshot: %d pages, %d long paragraphs, %d chars' % (len(cur), sum(f['long_n'] for f in cur.values()), sum(f['long_chars'] for f in cur.values())))
        return 0
    before = json.load(open(path, encoding='utf-8'))
    bad = 0
    for n, b in before.items():
        a = cur.get(n)
        if a is None:
            print('FAIL %s: page missing' % n)
            bad += 1
            continue
        lost = {t: c - a['tokens'].get(t, 0) for t, c in b['tokens'].items() if a['tokens'].get(t, 0) < c}
        print('%-11s long paragraphs %3d -> %3d, chars %6d -> %6d%s' % (n, b['long_n'], a['long_n'], b['long_chars'], a['long_chars'],
                                                                     ('   LOST: ' + ', '.join('%s x%d' % kv for kv in sorted(lost.items())[:25])) if lost else ''))
        bad += bool(lost)
    print('check: %s' % ('PASS (no number or id lost)' if not bad else 'FAIL (%d page(s) lost numbers or ids)' % bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
