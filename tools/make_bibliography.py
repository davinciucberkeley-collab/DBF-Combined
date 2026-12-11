"""Generate the concept A bibliography: docs/BIBLIOGRAPHY.md and redesign/site/data/bibliography.html.
Run: python -I tools/make_bibliography.py   (standard library only; no network)."""
import csv
import html
import json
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

# ---- X8/X9 constants (inserted after the CATS / kind constants)
SUBSYSTEMS = ["propulsion", "wing / aero", "structures", "landing gear", "flight control", "avionics", "power",
              "mechanisms", "general"]
# A citing line is tagged by its own words first; if none match, by its citing file (FILE_RULES); else "general".
LINE_RULES = [(s, re.compile(p, re.I)) for s, p in [
    ("propulsion", r"propell|\bprop\b|\bmotors?\b|\bKV\b|\bESC\b|DShot|thrust|\bAPC\b|PER3|X2216|T-?Motor|SunnySky|BLHeli|9x4\.5|10x4\.5|\brpm\b"),
    ("wing / aero", r"airfoil|aerodynam|\baero\b|S5010|XFOIL|polar|Reynolds|chord|stall|NACA|\blift\b|\bdrag\b|flying wing|"
                    r"wing (?:skin|core|loading|area|span|chord|spar|section)|\bspar\b|Selig|Drela|Hepperle|\bMH ?\d|Eppler|\bCL\b|\bCD\b|VLM"),
    ("structures", r"fatigue|laminate|composite|carbon|epoxy|adhesi|\bbond|\bFEA\b|finite element|stress|buckl|sandwich|foam|PETG|nylon|"
                   r"\bASA\b|polymer|fastener|\bISO (?:898|273|4762|4035|10511|527|178|179|1183|21940)|\bASTM\b|pultru|plastic|alumin|6061|"
                   r"MIL-HDBK-17|\bjoint|coupon|modulus|Charpy|flexural|tensile|extru"),
    ("landing gear", r"landing|touchdown|\bfoot\b|foot pads?|\bstroke\b|tip.?over|crush"),
    ("flight control", r"flight control|control (?:law|surface|authority)|autopilot|\bTECS\b|\bPID\b|stabili[sz]|flying qualit|"
                       r"MIL-F-8785|MIL-HDBK-1797|\btrim\b|\bSITL\b|\bgusts?\b|turbulen|\broll\b|\bpitch\b|\byaw\b|tailsitter|transition|"
                       r"controller|ArduPilot|Q_TAILSIT|hover"),
    ("avionics", r"avionic|flight controller|\bFC\b|Kakute|\bGPS\b|telemetry|receiver|\bRX\b|pitot|airspeed|\bIMU\b|firmware|MAVLink|"
                 r"DroneCAN|UAVCAN|\bCAN\b|\bwires?\b|connector|\bharness|\bFC boards?|\bLua\b|hwdef|\bUART\b|\bI2C\b|XT60|ETFE|\bsensors?\b"),
    ("power", r"battery|batteries|\bpacks?\b|Li-?Po|LiFePO|mAh|\bvoltage|\bBEC\b|current sensor|\bpower (?:system|budget|draw|"
              r"consumption|distribution)|charg|18650|\bXT90\b|regulator|\bfuses?\b|\bWh\b|\bcells?\b|\bVBAT|\bBMS\b"),
    ("mechanisms", r"linkage|hinge|\bhorns?\b|pushrod|bell ?crank|z-bend|mechanism|kinemat|bearing|elevon|bushing|rod end|clevis|"
                   r"damper|\bservos?\b|detent"),
]]
FILE_RULES = [(re.compile(p, re.I), ss) for p, ss in [
    (r"cad/amodel/propulsion\.py|/prop_a\.py$|sitl/a_apc_data|cad/vendor/apc/|bench/bench_analysis", ["propulsion"]),
    (r"cad/amodel/wing\.py|T101-chord|T101-reflex", ["wing / aero"]),
    (r"/structures/|drawings/core_hand|cad/amodel/common\.py|T076c_hub|T071_wing_skin|T071b_centre", ["structures"]),
    (r"landing_path_a|T098-landing", ["landing gear"]),
    (r"mechanism/out/|mechanism/linkage_loads|T101-linkage|T101-servo", ["mechanisms"]),
    (r"cad/amodel/electrical\.py", ["avionics", "power"]),
    (r"T101-scout-trim|/sitl/", ["flight control"]),
    (r"fc-scout", ["avionics"]),
]]
# a status note (not a title): an entry whose title carries one of these keeps the note in the Status column
STATUS_RE = re.compile(r"unusable|not usable|opened but|\bread\s+\d{4}|\bHTTP \d{3}\b|\b(?:429|403|404)\b|timed out|unconfirmed|"
                       r"not opened|no source opened|citation only|not extracted|not stated|not confirmed|not recoverable|"
                       r"not shown|redirect|recaptcha|\bthe repo\b|\bin the repo\b|same work as|title (?:taken|from)|"
                       r"search listing|from the url|from the file name|not looked up|title not|unverified|no page opened|"
                       r"not fetched|not reached", re.I)
TITLES_PATH = ROOT / "docs" / "audits" / "explorer-text-2026-12-02" / "bib_titles.json"
BOM_PATH = ROOT / "redesign" / "qp" / "A" / "BOM-A.csv"
# X9 correction: the reviewed table gave "AIAA 2019-1331" the title of DOI 10.2514/6.2019-1332 (HAL hal-01979077,
# "Aerodynamic Modeling ..."). HAL hal-01979061 (fetched 2026-12-01) is "Experimental Analysis of Propeller Forces and
# Moments at High Angle of Incidence", DOI 10.2514/6.2019-1331, which is the paper the repo's AM-084 scout read.
_LENG_1331 = {"title": "Leng et al., Experimental Analysis of Propeller Forces and Moments at High Angle of Incidence, "
                       "AIAA SciTech Forum, 2019 (DOI 10.2514/6.2019-1331)",
              "status": "ok (HAL record hal-01979061; doi.org page blocked to scripted clients)",
              "read": "2026-12-01"}
TITLE_OVERRIDES = {"AIAA 2019-1331": _LENG_1331, "Leng et al. (author citation)": _LENG_1331,
                   "14 CFR 23.333": {"title": "US FAA, 14 CFR 23.333 Flight envelope (Part 23 before the 2017 rewrite)", "status": "unreviewed: citation title, page not opened", "read": ""},
                   "FAA Part 23": {"title": "US FAA, 14 CFR Part 23 Airworthiness standards: normal category airplanes", "status": "unreviewed: citation title, page not opened", "read": ""}}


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


URL_RE = re.compile(r"https?://(?:[^\s<>\"'`()\]|\\}\[]|\([^\s()<>]*\))+")  # balanced (...) allowed inside a URL (review AM-098 M-9)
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


def split_note(t):
    """Split a reviewed title at the first top-level parenthesis or clause whose text carries a status note.
    Returns (title, note); the note goes to the Status column."""
    n = len(t)
    i = 0
    while i < n:
        ch = t[i]
        if ch == "(":
            depth, j = 0, i
            while j < n:
                if t[j] == "(":
                    depth += 1
                elif t[j] == ")":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            if STATUS_RE.search(t[i + 1:j]):
                return _cut(t, i)
            i = j + 1
            continue
        if ch == ";" or (ch == "." and i + 1 < n and t[i + 1] == " "):
            k = i + 1
            while k < n and t[k] not in ";(":
                k += 1
            if STATUS_RE.search(t[i + 1:k]):
                return _cut(t, i)
        i += 1
    return t.strip(), ""


def _cut(t, i):
    title = t[:i].rstrip(" ,;.")
    note = t[i:].strip(" ;.")
    if note.startswith("(") and note.endswith(")") and note.count("(") == 1:
        note = note[1:-1]
    return title, note.strip(" ;.")


def subs_for(path, line):
    hit = {s for s, rx in LINE_RULES if rx.search(line)}
    if hit:
        return hit
    hit = {s for rx, ss in FILE_RULES if rx.search(path) for s in ss}
    return hit or {"general"}


def new_entry(key, url, cit, cat=None):
    return {"key": key, "url": url, "cit": cit, "cat": cat, "files": {}, "subs": set(), "fbs": {}}


def note_occurrence(e, p, line):
    e["files"][p] = e["files"].get(p, 0) + 1
    for s in subs_for(p, line):
        e["subs"].add(s)
        e["fbs"].setdefault(s, set()).add(p)


def status_text(rec, note):
    st = rec["status"]
    read = rec.get("read")
    if st.startswith("not usable"):
        parts = [st] + (["checked " + read] if read else [])
    else:
        parts = ["read " + read] if read else []
        extra = st[2:].strip(" ()") if st.startswith("ok") else st
        if extra:
            parts.append(extra)
    if note:
        parts.append(note)
    return "; ".join(parts)


def title_problems(title, key):
    out = []
    if len(title.split()) < 3:
        out.append("under 3 words")
    if re.match(r"\s*read\b", title, re.I):
        out.append("starts with 'read'")
    m = STATUS_RE.search(title)
    if m:
        out.append("status phrase '%s'" % m.group(0))
    return ["%s: %s: %s" % (key, why, title) for why in out]


SITE_NAMES = {"readymaderc.com": "ReadyMadeRC", "amazon.com": "Amazon", "zoro.com": "Zoro", "alcobrametals.com": "Alcobra Metals", "getfpv.com": "GetFPV",
              "holybro.com": "Holybro", "docs.holybro.com": "Holybro docs", "ardupilot.org": "ArduPilot docs", "github.com": "GitHub", "mcmaster.com": "McMaster-Carr",
              "sparkfun.com": "SparkFun", "prusa3d.com": "Prusa", "uscomposites.com": "US Composites", "wiremasters.net": "Wiremasters"}


def url_title(u):
    """Title for a web page with no reviewed title: '<site>: <words of the URL path or search>' (page not opened); None if nothing readable."""
    from urllib.parse import urlparse, parse_qs, unquote
    pr = urlparse(u)
    host = pr.netloc.lower().removeprefix("www.")
    site = SITE_NAMES.get(host) or host
    q = parse_qs(pr.query)
    if q.get("k") or q.get("q"):
        words = "search for " + (q.get("k") or q.get("q"))[0]
    else:
        segs = [unquote(x) for x in pr.path.split("/") if x and x.lower() not in ("products", "product", "details", "p", "dp", "item", "en", "us", "s", "shop")]
        seg = max(segs, key=len) if segs else ""
        seg = seg.rsplit(".", 1)[0] if seg.endswith((".html", ".htm", ".php", ".aspx")) else seg
        words = " ".join(w for w in seg.replace("_", "-").replace("+", "-").split("-") if w)
    if len(words.split()) < 2:
        return None
    return {"title": "%s: %s" % (site, words[:90]), "status": "unreviewed: title from the URL path, page not opened", "read": ""}


def page_title(e):
    """Last fallback for a web page whose URL has no readable words: not a source (site fonts, cart / shipping pages), or
    '<site> <kind of file>, cited in <first citing file>' (page not opened)."""
    from urllib.parse import urlparse
    u = e.get("url") or e["key"]
    pr = urlparse(u if "://" in u else "https://" + u)
    host = pr.netloc.lower().removeprefix("www.")
    if host == "fonts.googleapis.com" or pr.path.rstrip("/").endswith(("/cart", "/shipping")):
        return {"title": "%s page (site asset or shop page)" % host, "status": "not usable (not a source: site asset or shop page)", "read": ""}
    site = SITE_NAMES.get(host) or host
    kind = "data sheet (PDF)" if pr.path.lower().endswith(".pdf") else ("image" if pr.path.lower().endswith((".jpg", ".png")) else "product page")
    first = sorted(e["files"], key=lambda f: -e["files"][f])[0].split("/")[-1] if e["files"] else "the repo"
    return {"title": "%s %s, cited in %s" % (site, kind, first), "status": "unreviewed: page not opened; title from the site and the citing file)", "read": ""}


def load_titles():
    raw = json.loads(TITLES_PATH.read_text(encoding="utf-8"))
    table = {}
    for k, v in raw.items():
        key = norm_url(k) if k.startswith("http") else k
        if key is None:
            raise SystemExit("bibliography: title table key does not normalise: " + k)
        table[key] = dict(v)
    # vendor / supplier pages without a reviewed title: the BOM item name of the BOM line that gives the same URL (page not opened)
    for r in csv.DictReader(open(BOM_PATH, encoding="utf-8")):
        u = r["source_url"].strip()
        k = norm_url(u) if u.startswith("http") else None
        if k and k not in table:
            table[k] = {"title": "%s: %s" % (r["ship_group"], r["item"].split(" (")[0].strip()[:90]),
                        "status": "unreviewed: BOM-A line %s item name, page not opened" % r["id"], "read": ""}
    for k, v in TITLE_OVERRIDES.items():
        table[k] = {**table.get(k, {}), **v}
    return table


def used_list(files, counts, n):
    fs = sorted(files, key=lambda p: (-counts.get(p, 0), p))
    return fs[:n], max(0, len(fs) - n)


def main():
    table = load_titles()
    files = [p for p in git("ls-files").splitlines() if in_scope(p)]
    ent = {}
    raw = set()
    dropped = 0
    for p in files:
        try:
            text = (ROOT / p).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        in_bib = False
        for line in text.splitlines():
            if 'bibliography:begin' in line:
                in_bib = True
            if in_bib:                                       # the generated bibliography itself is not a citing source
                if 'bibliography:end' in line:
                    in_bib = False
                continue
            if '&amp;' in line or p.endswith(('.html', '.htm')):
                line = html.unescape(html.unescape(line))          # generated HTML carries &amp; (twice-escaped in places): unescape before matching URLs
            for m in URL_RE.finditer(line):
                raw.add(m.group(0).rstrip(".,;:!?*_)'\""))
                k = norm_url(m.group(0))
                if k is None:
                    dropped += 1
                    continue
                e = ent.setdefault(k, new_entry(k, "https://" + k, False))
                note_occurrence(e, p, line[max(0, m.start() - 300):m.end() + 300])      # the words near the citation, not a whole (minified) line
            for rx, fmt, cat in CIT:
                for m in rx.finditer(line):
                    k = fmt(m)
                    e = ent.setdefault("cit:" + k, new_entry(k, None, True, cat))
                    note_occurrence(e, p, line[max(0, m.start() - 300):m.end() + 300])
    unknown = set()
    kinds = {c: [] for c in range(len(CATS))}
    not_usable = []
    missing = []
    seen = set()
    for e in ent.values():
        if not e["cit"]:
            c = categorize(e["key"])
            if c is None:
                unknown.add(re.split(r"[/?]", e["key"])[0])
                c = VEND
            e["cat"] = c
        rec = table.get(e["key"])
        if rec is None and str(e.get("url") or e["key"]).startswith("http"):
            rec = url_title(e.get("url") or e["key"])          # lead rule (2026-12-02): unreviewed web pages are titled from the site and URL path, marked as such
            if rec is None:
                rec = page_title(e)
        if rec is None:
            missing.append(e["key"])
            continue
        seen.add(e["key"])
        e["title"], note = split_note(rec["title"])
        e["status"] = status_text(rec, note)
        if len(e["subs"]) > 1:
            e["subs"].discard("general")
            e["fbs"].pop("general", None)
        if rec["status"].startswith("not usable"):
            not_usable.append(e)
        else:
            kinds[e["cat"]].append(e)
    if missing:
        raise SystemExit("bibliography: %d sources have no reviewed title in bib_titles.json:\n  " % len(missing)
                         + "\n  ".join(sorted(missing)))
    every = [e for v in kinds.values() for e in v] + not_usable
    problems = [pr for e in every for pr in title_problems(e["title"], e["key"])]
    if problems:
        raise SystemExit("bibliography: TITLE CHECK FAILED (%d):\n  " % len(problems) + "\n  ".join(problems))
    unused = sorted(set(table) - seen)
    for c in kinds:
        kinds[c].sort(key=lambda e: (e["title"].lower(), e["key"]))
    not_usable.sort(key=lambda e: (e["cat"], e["title"].lower()))
    subs_view = {s: sorted([e for v in kinds.values() for e in v if s in e["subs"]],
                           key=lambda e: (e["cat"], e["title"].lower())) for s in SUBSYSTEMS}
    total = sum(len(v) for v in kinds.values())
    info = {"files": len(files), "raw": len(raw), "dropped": dropped, "unknown": unknown, "unused": len(unused),
            "commit": git("rev-parse", "--short", "HEAD").strip(), "today": datetime.date.today().isoformat(),
            "subs_rows": sum(len(v) for v in subs_view.values()), "not_usable": len(not_usable)}
    write_md(kinds, subs_view, not_usable, total, info)
    write_html(kinds, subs_view, not_usable, total, info)
    for i, c in enumerate(CATS):
        print(f"{len(kinds[i]):4d}  by kind: {c}")
    print(f"{total:4d}  by kind: TOTAL usable sources ({len(files)} files scanned, {len(raw)} raw URL strings)")
    for s in SUBSYSTEMS:
        print(f"{len(subs_view[s]):4d}  by subsystem: {s}")
    print(f"{info['subs_rows']:4d}  by subsystem: TOTAL rows (a source counts under each subsystem it serves)")
    print(f"{len(not_usable):4d}  not usable (listed last)")
    print(f"title check: PASS ({len(every)} titles: under 3 words, 'read' start and status phrases all 0)")
    print(f"note: {len(unused)} title-table entries were not cited by any scanned file")
    if unknown:
        print("defaulted to vendor group (domain not on a list):", ", ".join(sorted(unknown)), file=sys.stderr)


def md_title(e):
    t = e["title"].replace("|", "/")
    return "[%s](%s)" % (t, e["url"]) if e["url"] else t


def md_files(fs, more):
    return ", ".join("`%s`" % p for p in fs) + (" (+%d more)" % more if more else "")


def write_md(kinds, subs_view, not_usable, total, info):
    L = ["# Bibliography: external sources used for concept A", "",
         f"Generated {info['today']} from commit `{info['commit']}` by `python -I tools/make_bibliography.py`. Do not edit by hand; regenerate.", "",
         f"**{total} sources** in two views (by kind, by subsystem). {len(not_usable)} entries whose page could not be used are listed last. "
         "Titles and status come from the reviewed table `docs/audits/explorer-text-2026-12-02/bib_titles.json`.", "",
         "| Kind (By kind view) | Sources |", "|---|---|"]
    L += [f"| {c} | {len(kinds[i])} |" for i, c in enumerate(CATS)]
    L += [f"| **Total** | **{total}** |", "", "| Subsystem (By subsystem view) | Source rows |", "|---|---|"]
    L += [f"| {s} | {len(subs_view[s])} |" for s in SUBSYSTEMS]
    L += ["", "## How the list was built", "",
          f"- Scanned {info['files']} git-tracked text files: `redesign/qp/A` (no `runs/`, `*_data/`, logs or CSV dumps; JSON only for claims and params), "
          "`redesign/params/CHANGE-LOG.md`, `docs/` (not `docs/archive`, not `MASTER_PROJECT_SPEC.md`), `redesign/site/*.py` and `app.html`. "
          "`archive/` and K09-L-only folders are not scanned.",
          f"- Found {info['raw']} distinct raw http(s) URL strings. Merging http/https/www variants and trailing-slash variants, stripping trailing punctuation, "
          "fragments and tracking queries, and dropping links to our own repo, localhost, 127.0.0.1, claude.ai and placeholders "
          f"({info['dropped']} occurrences dropped) leaves the URL entries. Formal citations without a URL are added as their own entries: NACA reports and TNs, "
          "AIAA papers, MIL standards, ASTM, ISO, FAA, 14 CFR, and the author names Ribner, Leng et al., Raymer, Drela and Selig.",
          "- Title: the reviewed title in `docs/audits/explorer-text-2026-12-02/bib_titles.json` (read from the page, or from the vendor / supplier name). "
          "Repo wording is not used as a title. Any status note inside a reviewed title (not usable, unconfirmed, read date, repo remarks) moves to the Status column.",
          "- Status: the read date (2026-12-01 or 2026-12-02 for the reviewed entries) and any qualifier (citation only, number unconfirmed, ...). "
          "Entries whose page could not be used are listed in the last section, with the reason.",
          "- Subsystem: each citing line is matched to the subsystem words it contains (propulsion, wing / aero, structures, landing gear, flight control, "
          "avionics, power, mechanisms); if none match, the citing file's subsystem applies, and otherwise `general`. A source is listed under every subsystem "
          "that cites it; `general` is dropped when a source has a specific subsystem. Papers and standards are listed first within each subsystem.",
          "- Kind: from the domain and context. A domain not on the known lists defaults to component data sheets and vendor specs"
          + (f" ({len(info['unknown'])} such domains)." if info['unknown'] else "."), ""]
    L += ["## By kind", ""]
    for i, c in enumerate(CATS):
        L += [f"### {c} ({len(kinds[i])})", "", "| Title | Status | Used in |", "|---|---|---|"]
        for e in kinds[i]:
            fs, more = used_list(e["files"], e["files"], 5)
            L.append(f"| {md_title(e)} | {e['status'].replace('|', '/')} | {md_files(fs, more)} |")
        L.append("")
    L += ["## By subsystem", ""]
    for s in SUBSYSTEMS:
        L += [f"### {s[0].upper() + s[1:]} ({len(subs_view[s])})", "", "| Title | Kind | Status | Used in |", "|---|---|---|---|"]
        for e in subs_view[s]:
            fs, more = used_list(e["fbs"][s], e["files"], 5)
            L.append(f"| {md_title(e)} | {CATS[e['cat']]} | {e['status'].replace('|', '/')} | {md_files(fs, more)} |")
        L.append("")
    L += [f"## Not usable ({len(not_usable)}), listed last", "", "| Title | Kind | Status | Used in |", "|---|---|---|---|"]
    for e in not_usable:
        fs, more = used_list(e["files"], e["files"], 5)
        L.append(f"| {md_title(e)} | {CATS[e['cat']]} | {e['status'].replace('|', '/')} | {md_files(fs, more)} |")
    L.append("")
    (ROOT / "docs" / "BIBLIOGRAPHY.md").write_text("\n".join(L), encoding="utf-8", newline="\n")


def chart(kinds):
    n = [len(kinds[i]) for i in range(len(CATS))]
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


BIB_STYLE = ("<style>.bib-r{position:absolute;opacity:0;pointer-events:none}"
             ".bib-tabs{display:flex;gap:.5rem;margin:.75rem 0 1rem}"
             ".bib-tabs label{cursor:pointer;padding:.3rem .7rem;border:1px solid var(--line-2);border-radius:4px;color:var(--fg-2)}"
             "#bib-v-kind:checked ~ .bib-tabs label[for=\"bib-v-kind\"],#bib-v-sub:checked ~ .bib-tabs label[for=\"bib-v-sub\"]{border-color:var(--accent);color:inherit;font-weight:600}"
             "#bib-v-sub:checked ~ .bib-kind-panel{display:none}#bib-v-kind:checked ~ .bib-sub-panel{display:none}"
             ".bib-kind{font-size:.8em;color:var(--fg-2);border:1px solid var(--line-2);border-radius:3px;padding:0 .35em;white-space:nowrap}"
             "</style>")


def write_html(kinds, subs_view, not_usable, total, info):
    A = html.escape

    def title_html(e):
        return (f'<a href="{A(e["url"], quote=True)}" target="_blank" rel="noopener">{A(e["title"])}</a>' if e["url"] else A(e["title"]))

    def files_html(fs, more):
        links = ", ".join(f'<a href="{A(GH + p.replace(" ", "%20"), quote=True)}" target="_blank" rel="noopener">{A(p)}</a>' for p in fs)
        return links + (f" (+{more} more)" if more else "")

    def table(head, rows):
        return ('<div class="scroll"><table class="ds-table"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head)
                + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")

    H = [f'<p class="use">{total} external sources behind concept A, in two views: by kind and by subsystem (a source used by several '
         f'subsystems is listed under each). Entries whose page could not be used are listed last. Full list with titles in docs/BIBLIOGRAPHY.md '
         f'(generated {A(info["today"])} at {A(info["commit"])}).</p>',
         chart(kinds), BIB_STYLE,
         '<input type="radio" name="bib-view" id="bib-v-kind" class="bib-r" checked>',
         '<input type="radio" name="bib-view" id="bib-v-sub" class="bib-r">',
         '<div class="bib-tabs"><label for="bib-v-kind">By kind</label><label for="bib-v-sub">By subsystem</label></div>',
         '<div class="bib-kind-panel">']
    for i, c in enumerate(CATS):
        H.append(f'<h3 class="ds-h2">{A(c)} ({len(kinds[i])})</h3>')
        rows = []
        for e in kinds[i]:
            fs, more = used_list(e["files"], e["files"], 3)
            rows.append(f"<tr><td>{title_html(e)}</td><td>{A(e['status'])}</td><td>{files_html(fs, more)}</td></tr>")
        H.append(table(["Title", "Status", "Used in"], rows))
    H.append('</div><div class="bib-sub-panel">')
    for s in SUBSYSTEMS:
        H.append(f'<h3 class="ds-h2">{A(s[0].upper() + s[1:])} ({len(subs_view[s])})</h3>')
        rows = []
        for e in subs_view[s]:
            fs, more = used_list(e["fbs"][s], e["files"], 3)
            rows.append(f'<tr><td>{title_html(e)}</td><td><span class="bib-kind">{A(CATS[e["cat"]])}</span></td>'
                        f"<td>{A(e['status'])}</td><td>{files_html(fs, more)}</td></tr>")
        H.append(table(["Title", "Kind", "Status", "Used in"], rows))
    H.append("</div>")
    H.append(f'<h3 class="ds-h2">Not usable ({len(not_usable)}), listed last</h3>')
    rows = []
    for e in not_usable:
        fs, more = used_list(e["files"], e["files"], 3)
        rows.append(f'<tr><td>{title_html(e)}</td><td><span class="bib-kind">{A(CATS[e["cat"]])}</span></td>'
                    f"<td>{A(e['status'])}</td><td>{files_html(fs, more)}</td></tr>")
    H.append(table(["Title", "Kind", "Status", "Used in"], rows))
    (ROOT / "redesign" / "site" / "data" / "bibliography.html").write_text("\n".join(H) + "\n", encoding="utf-8", newline="\n")


if __name__ == '__main__':
    main()


def site():
    """Put the fragment into the Explorer Docs page (redesign/site/app.html, between the bibliography markers), each category
    collapsed (a <details> per group: the list is long), then the caller runs make_index.py."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = os.path.join(root, 'redesign', 'site', 'app.html')
    frag = open(os.path.join(root, 'redesign', 'site', 'data', 'bibliography.html'), encoding='utf-8').read()
    frag = re.sub(r'<h3 class="ds-h2">([^<]*)</h3>\s*(<div class="scroll">.*?</table></div>)',
                  lambda m: '<details class="hist"><summary>%s</summary>%s</details>\n' % (m.group(1), m.group(2)), frag, flags=re.S)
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
