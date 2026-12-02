"""Generate the concept A bibliography: docs/BIBLIOGRAPHY.md and redesign/site/data/bibliography.html.
Run: python -I tools/make_bibliography.py   (standard library only; no network)."""
import html
import os
import re
import subprocess
import sys
import datetime
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode

ROOT = Path(__file__).resolve().parents[1]
GH = "https://github.com/davinciucberkeley-collab/DBF-Combined/blob/main/"
TEXT_EXT = {".md", ".py", ".js", ".html", ".txt", ".yml", ".yaml", ".tex", ".rst"}

CATS = ["Research papers and reports", "Standards and regulations", "Airfoil and aero data",
        "Autopilot and ArduPilot docs", "Component data sheets and vendor specs",
        "Suppliers and prices", "Tools and services"]
RES, STD, AERO, AUTO, VEND, SUPP, TOOL = range(7)


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def in_scope(p):
    ext = Path(p).suffix.lower()
    if p.startswith("redesign/qp/A/"):
        if "/runs/" in p or "_data/" in p or ext in (".log", ".csv"):
            return False
        if ext == ".json":
            n = Path(p).name
            return n.startswith("claims") or n.startswith("params")
        return ext in TEXT_EXT
    if p == "redesign/params/CHANGE-LOG.md":
        return True
    if p.startswith("docs/"):
        if p.startswith("docs/archive") or p in ("docs/MASTER_PROJECT_SPEC.md", "docs/BIBLIOGRAPHY.md"):
            return False
        return ext in TEXT_EXT
    if p.startswith("redesign/site/") and p.count("/") == 2:
        return ext == ".py" or p == "redesign/site/app.html"
    return False


URL_RE = re.compile(r"https?://[^\s<>\"'`)\]|\\}\[]+")
DATE_RE = re.compile(r"(?:read|checked|accessed|retrieved|V)\b[^0-9\n]{0,12}(20\d\d-\d\d-\d\d)", re.I)
TRACK = ("utm_", "ref", "fbclid", "gclid", "srsltid", "mc_", "_ga")

CIT = [  # (regex, formatter, category)
    (re.compile(r"NACA\s+Rep(?:ort)?\.?\s*(?:No\.?\s*)?(\d{2,4})"), lambda m: f"NACA Report {m[1]}", RES),
    (re.compile(r"NACA\s+TN\s*(?:No\.?\s*)?(\d{2,4})"), lambda m: f"NACA TN {m[1]}", RES),
    (re.compile(r"AIAA(?:[\s-]*Paper)?\s+((?:19|20)\d\d)-(\d{2,5})"), lambda m: f"AIAA {m[1]}-{m[2]}", RES),
    (re.compile(r"MIL-F-8785C"), lambda m: "MIL-F-8785C", STD),
    (re.compile(r"MIL-HDBK-(\d{2,5}[A-Z]?)"), lambda m: f"MIL-HDBK-{m[1]}", STD),
    (re.compile(r"ASTM\s+([A-Z]\d{2,5})"), lambda m: f"ASTM {m[1]}", STD),
    (re.compile(r"\bISO\s+(\d{3,5})\b"), lambda m: f"ISO {m[1]}", STD),
    (re.compile(r"14\s*CFR\s*(?:Part\s*)?(\d{1,3}(?:\.\d+)?)"), lambda m: f"14 CFR {m[1]}", STD),
    (re.compile(r"\bFAA\s+(?:AC\s*[\d.-]+[A-Z]?|Part\s*\d+|Order\s*[\d.]+[A-Z]?)"), lambda m: " ".join(m[0].split()), STD),
    (re.compile(r"\bRibner\b"), lambda m: "Ribner (author citation)", RES),
    (re.compile(r"\bLeng et al\.?"), lambda m: "Leng et al. (author citation)", RES),
    (re.compile(r"\bRaymer\b"), lambda m: "Raymer (author citation)", RES),
    (re.compile(r"\bDrela\b"), lambda m: "Drela (author citation)", AERO),
    (re.compile(r"\bSelig\b(?!\.)"), lambda m: "Selig (author citation)", AERO),
]

H_RES = ["ntrs.nasa.gov", "arc.aiaa.org", "aiaa.org", "doi.org", "arxiv.org", "tudelft.nl", "researchgate.net", "nasa.gov",
         "sciencedirect.com", "mdpi.com", "ieee.org", "semanticscholar.org", "dtic.mil", "springer.com", "core.ac.uk",
         "wikipedia.org", "wikibooks.org", "cambridge.org", "degruyterbrill.com", "reference-global.com", "sae.org", "scinapse.io", "ncbi.nlm.nih.gov", "pku.edu.cn", "us.es", "modelaviation.com", "uspto.gov", "noaa.gov", "engineeringtoolbox.com", "kitplanes.com", "tandfonline.com", "naca.larc.nasa.gov", "scholar.google.com"]
H_STD = ["faa.gov", "ecfr.gov", "law.cornell.edu", "astm.org", "everyspec.com", "iso.org", "federalregister.gov",
         "govinfo.gov", "easa.europa.eu", "iec.ch", "ul.com", "osha.gov", "nfpa.org", "dot.gov"]
H_AERO = ["m-selig.ae.illinois.edu", "mh-aerotools.de", "airfoiltools.com", "xflr5.tech", "openvsp.org", "web.mit.edu",
          "airfoildb.com"]
H_AUTO = ["ardupilot.org", "mavlink.io", "px4.io", "dronecan.github.io", "uavcan.org"]
H_AUTO_PATH = ["github.com/ardupilot", "github.com/mavlink", "github.com/px4"]
H_TOOL = ["python.org", "pypi.org", "threejs.org", "unpkg.com", "jsdelivr.net", "cdnjs.cloudflare.com", "googleapis.com",
          "gstatic.com", "blender.org", "freecad.org", "numpy.org", "scipy.org", "matplotlib.org", "mozilla.org", "w3.org",
          "npmjs.com", "anthropic.com", "claude.com", "openai.com", "kicad.org", "calculix.de", "gmsh.info",
          "opencascade.com", "readthedocs.io", "readthedocs.org", "git-scm.com", "stackoverflow.com", "github.com",
          "githubusercontent.com", "gitlab.com", "microsoft.com", "google.com", "khronos.org", "nodejs.org", "pandoc.org", "mathworks.com", "crossref.org", "atlassian.net"]
H_SUPP = ["readymaderc.com", "zoro.com", "amazon.com", "alcobrametals.com", "rockwestcomposites.com", "dragonplate.com",
          "motionrc.com", "amainhobbies.com", "getfpv.com", "racedayquads.com", "rotorriot.com", "unmannedtechshop.com",
          "mcmaster.com", "grainger.com", "ebay.com", "aliexpress.com", "banggood.com", "hobbyking.com", "horizonhobby.com",
          "towerhobbies.com", "homedepot.com", "lowes.com", "harborfreight.com", "onlinemetals.com", "metalsdepot.com",
          "digikey.com", "mouser.com", "newark.com", "sparkfun.com", "adafruit.com", "pololu.com", "walmart.com",
          "uline.com", "blicksupplies.com", "tapplastics.com", "plasticsintl.com", "fastenal.com", "boltdepot.com",
          "sendcutsend.com", "xometry.com", "jlcpcb.com", "pcbway.com", "etsy.com", "newegg.com", "bhphotovideo.com",
          "rcgroups.com", "store.flitetest.com", "buddyrc.com", "simplybearings.co.uk", "vxb.com", "bocabearings.com",
          "easycomposites.co.uk", "jamestowndistributors.com", "fibreglast.com", "tmotor.com", "store.tmotor.com",
          "shop.tmotor.com", "sunnyskyusa.com", "holybro.com", "foxtechfpv.com", "matekfpv.com", "mateksys.com",
          "bambulab.com", "us.store.bambulab.com", "store.bambulab.com", "polymaker.com", "gensace.de", "tattuworld.com", "18650batterystore.com", "3dprintergear.com.au", "acpcomposites.com", "aerospacemetals.com", "aircraftspruce.com", "carbonwebshop.com", "cdn.shopify.com", "clcboats.com", "concast.com", "crcibernetica.com", "digikey.it", "rs-online.com", "easycomposites.us", "farnell.com", "fiberglasssupply.com", "flightory.com", "gibbswire.com", "glassit.co", "kiwiquads.co.nz", "machining-custom.com", "printedsolid.com", "rcuniverse.com", "rotorama.com", "servocity.com", "speedymetals.com", "store.fimi.com", "store.hobbyetc.com", "sunwardhobbies.ca", "trivantage.com", "uscomposites.com", "usplastic.com", "wicksaircraft.com", "wiremasters.com", "defiancerc.com", "extremeflightrc.com", "flyrc.com", "awcwire.com"]
# vendor/spec pages on a store domain are recognised by their path
SPEC_HINT = ("datasheet", "data-sheet", "spec", ".pdf", "manual", "drawing", "download", "wiki", "docs", "support",
             "product-detail", "pdf")


def host_in(h, lst):
    return any(h == d or h.endswith("." + d) for d in lst)


def categorize(key):
    h = re.split(r"[/?]", key)[0]
    if "davinci" in h:
        return TOOL
    if any(key.startswith(p) for p in H_AUTO_PATH) or host_in(h, H_AUTO):
        return AUTO
    for lst, c in ((H_AERO, AERO), (H_STD, STD), (H_RES, RES)):
        if host_in(h, lst):
            return c
    if h.endswith(".edu") or h.endswith(".ac.uk"):
        return RES
    if host_in(h, H_TOOL):
        return TOOL
    if host_in(h, H_SUPP):
        low = key.lower()
        if host_in(h, ["holybro.com", "tmotor.com", "sunnyskyusa.com", "foxtechfpv.com", "matekfpv.com", "mateksys.com"]) \
                and any(w in low for w in SPEC_HINT):
            return VEND
        return SUPP
    return None


def norm_url(u):
    u = u.rstrip(".,;:!?*_'\">")
    while u.endswith(")") and u.count(")") > u.count("("):
        u = u[:-1]
    u = u.rstrip(".,;:!?*_")
    if "..." in u or "{" in u or "<" in u or "$" in u:
        return None
    try:
        s = urlsplit(u)
        host = (s.hostname or "").lower()
        port = s.port
    except ValueError:
        return None
    if host.startswith("www."):
        host = host[4:]
    if "." not in host or host in ("example.com", "localhost", "127.0.0.1", "claude.ai") or host.endswith(".example"):
        return None
    if host in ("github.com", "raw.githubusercontent.com") and "/davinciucberkeley-collab/" in s.path.lower() + "/":
        return None
    q = [(k, v) for k, v in parse_qsl(s.query, keep_blank_values=True) if not k.lower().startswith(TRACK)]
    path = s.path.rstrip("/")
    return host + (f":{port}" if port and port not in (80, 443) else "") + path + (("?" + urlencode(q)) if q else "")


def clean_title(t):
    t = re.sub(r"</?[A-Za-z][^>]*>?", " ", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"[*_`#>|]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip(" -:;,.(–—=\"'[")
    return t


def title_for(line, m):
    mm = re.search(r"\[([^\]]{3,160})\]\(\s*" + re.escape(m.group(0)), line)
    if mm:
        return clean_title(mm.group(1))
    if "src(" in line[:m.start()]:
        t = re.search(r'src\(\s*"[^"]*"\s*,\s*"([^"]{3,200})"', line)
        if t:
            return clean_title(t.group(1))
    before = re.sub(r"https?://\S+", " ", line[:m.start()])
    for sep in (";", " | ", ". "):
        if sep in before:
            before = before.rsplit(sep, 1)[-1]
    t = clean_title(before)
    t = clean_title(re.sub(r"^(?:and|or|see|from|via|source|sources|cited|URL|link|at|in|per)\b\s*[:=]?\s*", "", t, flags=re.I))
    if len(t) > 110:
        t = clean_title(t[-90:].split(" ", 1)[-1])
    if len(t) >= 6 and re.search(r"[A-Za-z]{3}", t):
        return t
    return None


def find_date(line, m, nxt):
    after = line[m.end(): min(nxt if nxt else 10**9, m.end() + 90)]
    d = DATE_RE.search(after)
    if d:
        return d.group(1)
    d = DATE_RE.search(line[max(0, m.start() - 70): m.start()])
    return d.group(1) if d else None


def top(lst):
    return max(set(lst), key=lambda x: (lst.count(x), -len(x)))


def main():
    files = [p for p in git("ls-files").splitlines() if in_scope(p)]
    ent = {}
    raw = set()
    dropped = 0
    for p in files:
        try:
            text = (ROOT / p).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for line in text.splitlines():
            ms = list(URL_RE.finditer(line))
            for i, m in enumerate(ms):
                raw.add(m.group(0).rstrip(".,;:!?*_)'\""))
                k = norm_url(m.group(0))
                if k is None:
                    dropped += 1
                    continue
                e = ent.setdefault(k, {"key": k, "url": "https://" + k, "titles": [], "dates": set(), "files": {}, "cit": False})
                t = title_for(line, m)
                if t:
                    e["titles"].append(t)
                d = find_date(line, m, ms[i + 1].start() if i + 1 < len(ms) else None)
                if d:
                    e["dates"].add(d)
                e["files"][p] = e["files"].get(p, 0) + 1
            for rx, fmt, cat in CIT:
                for m in rx.finditer(line):
                    k = fmt(m)
                    e = ent.setdefault("cit:" + k, {"key": k, "url": None, "titles": [], "dates": set(), "files": {}, "cit": True, "cat": cat})
                    a = max(0, m.start() - 50)
                    seg = re.sub(r"https?://\S+", " ", line[a:m.end() + 60])
                    e["titles"].append(clean_title(seg.split(" ", 1)[-1] if a else seg))
                    d = DATE_RE.search(line[m.end(): m.end() + 80])
                    if d:
                        e["dates"].add(d.group(1))
                    e["files"][p] = e["files"].get(p, 0) + 1
    unknown = set()
    out = {c: [] for c in range(len(CATS))}
    for e in ent.values():
        if e["cit"]:
            c = e["cat"]
            ctx = top(e["titles"])[:110] if e["titles"] else ""
            # a formal citation is titled by itself (the repo's sentence around it read as a broken title); author pairs as the repo writes them
            e["title"] = {"NACA Report 819": "NACA Report 819 (Ribner)", "AIAA 2019-1331": "AIAA 2019-1331 (Leng et al.)"}.get(e["key"], e["key"])
        else:
            c = categorize(e["key"])
            if c is None:
                unknown.add(re.split(r"[/?]", e["key"])[0])
                c = VEND
            ts = [t for t in e["titles"] if t]
            e["title"] = top(ts) if ts else e["key"]
        e["checked"] = max(e["dates"]) if e["dates"] else "-"
        out[c].append(e)
    for c in out:
        out[c].sort(key=lambda e: (e["title"].lower(), e["key"]))
    total = sum(len(v) for v in out.values())
    commit = git("rev-parse", "--short", "HEAD").strip()
    today = datetime.date.today().isoformat()
    write_md(out, total, commit, today, len(raw), len(files), dropped, unknown)
    write_html(out, total, commit, today)
    for i, c in enumerate(CATS):
        print(f"{len(out[i]):4d}  {c}")
    print(f"{total:4d}  TOTAL distinct sources ({len(files)} files scanned, {len(raw)} raw URL strings)")
    if unknown:
        print("defaulted to vendor group (domain not on a list):", ", ".join(sorted(unknown)), file=sys.stderr)


def used(e, n=5):
    fs = sorted(e["files"], key=lambda p: (-e["files"][p], p))
    return fs[:n], max(0, len(fs) - n)


def write_md(out, total, commit, today, nraw, nfiles, dropped, unknown):
    L = ["# Bibliography: external sources used for concept A", "",
         f"Generated {today} from commit `{commit}` by `python -I tools/make_bibliography.py`. Do not edit by hand; regenerate.", "",
         f"**{total} distinct sources** in {len(CATS)} groups.", "", "| Category | Sources |", "|---|---|"]
    L += [f"| {c} | {len(out[i])} |" for i, c in enumerate(CATS)]
    L += [f"| **Total** | **{total}** |", "", "## How the list was built", "",
          f"- Scanned {nfiles} git-tracked text files: `redesign/qp/A` (no `runs/`, `*_data/`, logs or CSV dumps; JSON only for claims and params), "
          "`redesign/params/CHANGE-LOG.md`, `docs/` (not `docs/archive`, not `MASTER_PROJECT_SPEC.md`), `redesign/site/*.py` and `app.html`. "
          "`archive/` and K09-L-only folders are not scanned.",
          f"- Found {nraw} distinct raw http(s) URL strings. Merging http/https/www variants and trailing-slash variants, stripping trailing punctuation, "
          "fragments and tracking queries, and dropping links to our own repo (`github.com/davinciucberkeley-collab/*`), localhost, 127.0.0.1, claude.ai "
          f"and placeholders (example.com, templated or truncated URLs; {dropped} occurrences dropped) leaves the URL entries in the groups above. "
          "The raw count is higher than the entry count because many URLs differ only by those variants, and because only the scoped files are counted here.",
          "- Formal citations without a URL are added as their own entries: NACA reports and TNs, AIAA papers, MIL standards, ASTM, ISO, FAA, 14 CFR, and the author names "
          "Ribner, Leng et al., Raymer, Drela and Selig (a citation entry shows the repo's wording around the first most common mention).",
          "- Title: the link text or the words before the URL on the same line; if none, the domain plus path. Nothing was fetched from the web, so titles are the repo's own wording.",
          "- Checked: the latest date the repo states next to the source (read / checked / V ... read ...); `-` if none.",
          "- Category comes from the domain and context. A domain not on the known lists defaults to component data sheets and vendor specs, so check those by eye"
          + (f" ({len(unknown)} such domains)." if unknown else "."),
          "- Tools and services holds the DaVinci API docs and similar tooling; they support the build, not the design research.", ""]
    for i, c in enumerate(CATS):
        L += [f"## {c} ({len(out[i])})", "", "| Source | Title | Checked | Used in |", "|---|---|---|---|"]
        for e in out[i]:
            fs, more = used(e)
            u = ", ".join(f"`{p}`" for p in fs) + (f" (+{more} more)" if more else "")
            L.append(f"| {e['url'] or e['key']} | {e['title'].replace('|', '/')} | {e['checked']} | {u} |")
        L.append("")
    (ROOT / "docs" / "BIBLIOGRAPHY.md").write_text("\n".join(L), encoding="utf-8", newline="\n")


def chart(out):
    n = [len(out[i]) for i in range(len(CATS))]
    mx = max(n) or 1
    rh, lw, w, bwmax = 22, 250, 640, 340
    s = [f'<svg viewBox="0 0 {w} {rh * len(CATS) + 6}" width="100%" role="img" aria-label="Sources per category" style="max-width:640px">']
    for i, c in enumerate(CATS):
        y = 3 + i * rh
        s.append(f'<text x="0" y="{y + 14}" font-size="12" fill="var(--fg-2)">{html.escape(c)}</text>')
        s.append(f'<rect x="{lw}" y="{y + 3}" width="{bwmax}" height="12" fill="var(--line-2)"/>')
        s.append(f'<rect x="{lw}" y="{y + 3}" width="{max(1, int(bwmax * n[i] / mx))}" height="12" fill="var(--accent)"/>')
        s.append(f'<text x="{lw + bwmax + 6}" y="{y + 14}" font-size="12" fill="var(--fg-2)">{n[i]}</text>')
    s.append("</svg>")
    return "".join(s)


def write_html(out, total, commit, today):
    A = html.escape
    H = [f'<p class="use">{total} external sources behind concept A, grouped by kind; full list with titles in docs/BIBLIOGRAPHY.md (generated {today} at {A(commit)}).</p>',
         chart(out)]
    for i, c in enumerate(CATS):
        H.append(f'<h3 class="ds-h2">{A(c)} ({len(out[i])})</h3>')
        H.append('<div class="scroll"><table class="ds-table"><thead><tr><th>Source</th><th>Checked</th><th>Used in</th></tr></thead><tbody>')
        for e in out[i]:
            fs, more = used(e, 3)
            src = (f'<a href="{A(e["url"], quote=True)}" target="_blank" rel="noopener">{A(e["title"])}</a>' if e["url"] else A(e["title"]))
            links = ", ".join(f'<a href="{A(GH + p.replace(" ", "%20"), quote=True)}" target="_blank" rel="noopener">{A(p)}</a>' for p in fs)
            if more:
                links += f" (+{more} more)"
            H.append(f"<tr><td>{src}</td><td>{A(e['checked'])}</td><td>{links}</td></tr>")
        H.append("</tbody></table></div>")
    (ROOT / "redesign" / "site" / "data" / "bibliography.html").write_text("\n".join(H) + "\n", encoding="utf-8", newline="\n")


if __name__ == '__main__':
    main()


def site():
    """Put the fragment into the Explorer Docs page (redesign/site/app.html, between the bibliography markers), each category
    collapsed (a <details> per group: the list is long), then the caller runs make_index.py."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = os.path.join(root, 'redesign', 'site', 'app.html')
    frag = open(os.path.join(root, 'redesign', 'site', 'data', 'bibliography.html'), encoding='utf-8').read()
    frag = re.sub(r'<h3 class="ds-h2">([^<]*)</h3>(.*?)(?=<h3 class="ds-h2">|\Z)',
                  lambda m: '<details class="hist"><summary>%s</summary>%s</details>\n' % (m.group(1), m.group(2).strip()), frag, flags=re.S)
    s = open(app, encoding='utf-8').read()
    a, b = '<!-- bibliography:begin (generated by tools/make_bibliography.py --site; do not edit) -->', '<!-- bibliography:end -->'
    if a not in s:
        i = s.index('<section class="c" id="bibliography">')
        j = s.index('</section>', i) + len('</section>')
        s = s[:i] + a + '\n' + b + s[j:]
    i, j = s.index(a) + len(a), s.index(b)
    body = '\n<section class="c" id="bibliography">\n  <header><h2 class="sh-t">Bibliography</h2></header>\n' + frag + '\n</section>\n'
    s = s[:i] + body + s[j:]
    open(app, 'w', encoding='utf-8', newline='').write(s)
    print('bibliography: Docs page updated (%d groups)' % frag.count('<details'))


if __name__ == '__main__' and '--site' in sys.argv:
    site()
