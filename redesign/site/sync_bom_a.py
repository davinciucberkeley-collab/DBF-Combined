"""Rebuild the Explorer BOM tab (#bom in app.html) from concept A's parts list.
Sources: redesign/qp/A/BOM-A.csv (lines), redesign/qp/A/bom_a.py (totals, caps, G7), redesign/qp/A/ORDER-TP1.csv
(first order, bench test TP-1) and redesign/qp/A/ORDER-1.csv (main order, held until TP-1 passes).
Run, then make_index.py:  python -I redesign/site/sync_bom_a.py && python -I redesign/site/make_index.py
The filter script in app.html reads data-group / data-wave on the rows and the ids bom-q, bom-g, bom-w, bom-count."""
import csv, html, importlib.util, io, os, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "..", "qp", "A")
APP = os.path.join(HERE, "app.html")
GH = "https://github.com/davinciucberkeley-collab/DBF-Combined/blob/redesign/v1/redesign/qp/A/"
esc = html.escape

spec = importlib.util.spec_from_file_location("bom_a", os.path.join(A, "bom_a.py"))
bom = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(bom)
t, t30 = bom.totals(), bom.totals(0.30)

rows = list(csv.DictReader(open(os.path.join(A, "BOM-A.csv"), encoding="utf-8")))
def order(name, label):
    """Line ids and the total (line_usd of the labelled TOTAL row) of one order file."""
    o = list(csv.DictReader(open(os.path.join(A, name), encoding="utf-8")))
    ids = {r["bom_id"] for r in o if r["order_id"] != "TOTAL"}
    return ids, next(float(r["line_usd"]) for r in o if r["order_id"] == "TOTAL" and r["item"] == label)

first, first_total = order("ORDER-TP1.csv", "FIRST ORDER TOTAL")
held, held_total = order("ORDER-1.csv", "MAIN ORDER TOTAL (held)")
ORDER_LABEL = {"FIRST": "First order (TP-1)", "MAIN": "Main order (held)", "NONE": "\u2014"}
VENDOR = {"DollarTree": "Dollar Tree", "USComposites": "US Composites"}
DATES = sorted(r["date_checked"] for r in rows if r["date_checked"][:2] == "20")
DATE_RANGE = DATES[0] + " to " + DATES[-1] if DATES else "—"
FLAG = {"V": ("CHECKED", "V"), "U": ("UNVERIFIED", "U"), "EST": ("UNVERIFIED", "EST")}
subs = ["propulsion", "power", "avionics", "mechanisms", "airframe", "ground_test"]
sub_cost = {s: bom.sub_cost(s) for s in subs}
top = max(sub_cost.values())

FLAGTITLE = {"V": "V: unit price verified against the vendor page", "U": "U: unit price not verified", "EST": "EST: estimated unit price"}
trs = []
for r in rows:
    q, u = float(r["qty"]), float(r["unit_usd"])
    wave = "FIRST" if r["id"] in first else "MAIN" if r["id"] in held else "NONE"   # split line: first order
    st, lab = FLAG.get(r["flag"], ("UNVERIFIED", r["flag"]))
    item = esc(r["item"])
    if len(item) > 140:
        item = item[:137].rsplit(" ", 1)[0] + "…"
    vend = esc(VENDOR.get(r["ship_group"], r["ship_group"]))
    if r["source_url"].startswith("http"):
        vend = f'<a class="ds-link" href="{esc(r["source_url"], quote=True)}" target="_blank" rel="noopener">{vend}</a>'
    spare = f'<small class="pid">{int(float(r["spares"]))} spare</small>' if float(r["spares"]) else ""
    trs.append(f'<tr data-group="{r["subsystem"]}" data-wave="{wave}"><td class="id">{r["id"]}</td><td>{item}{spare}</td>'
               f'<td class="fam">{r["subsystem"].replace("_", " ")}</td><td>{vend}</td><td class="num">{q:g}</td><td class="num">${u:,.2f}</td>'
               f'<td class="num">${q*u:,.2f}</td><td><span class="ds-badge" data-status="{st}" title="{FLAGTITLE.get(lab, lab)}">{lab}</span></td>'
               f'<td class="fam">{ORDER_LABEL[wave]}</td><td class="num">{esc(r["date_checked"])}</td></tr>')

bars = "".join(f'<div class="bom-bar"><span>{s.replace("_", " ")}</span><i style="--v:{100*sub_cost[s]/top:.0f}%"></i><b>${sub_cost[s]:,.2f}</b></div>' for s in sorted(subs, key=lambda s: -sub_cost[s]))
gopts = "".join(f'<option value="{s}">{s.replace("_", " ")}</option>' for s in subs)

section = f'''<section class="c">
    <header><h1 class="sh-t">Bill of materials</h1>
      <p class="sh-meta">Concept A (D-182) · prices read {DATE_RANGE} (BOM-A.csv date_checked)</p>
      <p class="summary">${t["total"]:,.2f} including the crash reserve, against the $2,000 limit: ${t["margin"]:,.2f} margin.</p>
      <p class="use">{len(rows)} lines, all bought new, including the charger, radio, test gear and spares (nothing is owned; Jacobs Hall tools are covered by the Makers Pass). Totals add tax 10.25 %, shipping per vendor (estimate) and the FAA fee, then a crash reserve. In the Price column, V = read on the vendor page, U = unverified, EST = estimate: confirm price and stock on order day (see the <a class="ds-link" href="#status-key">status key</a>). Nothing is bought yet. The first order (parts for bench test TP-1) is planned by Fri 8 Jan 2027; the main order is held until TP-1 passes, planned Fri 22 Jan 2027.</p>
      <div class="ds-row"><a class="ds-btn primary" href="{GH}BOM-A.csv" target="_blank" rel="noopener">BOM-A.csv on GitHub</a><a class="ds-btn" href="{GH}ORDER-TP1.csv" target="_blank" rel="noopener">First order (TP-1)</a><a class="ds-btn" href="{GH}ORDER-1.csv" target="_blank" rel="noopener">Main order (held)</a><a class="ds-btn" href="{GH}bom_a.py" target="_blank" rel="noopener">bom_a.py (totals)</a></div>
    </header>
    <div class="ds-metrics">
      <div class="ds-metric"><span class="k">Total incl. crash reserve</span><span class="v">${t["total"]:,.2f}</span><span class="lim">spend ${t["spend"]:,.2f} + reserve ${t["reserve"]:,.2f}</span></div>
      <div class="ds-metric" data-status="CHECKED"><span class="k">Margin to $2,000</span><span class="v">${t["margin"]:,.2f}</span><span class="lim">at +30 % on unverified lines: total ${t30["total"]:,.2f}, margin {"-" if t30["margin"] < 0 else ""}${abs(t30["margin"]):,.2f} (information only, AM-013) · G7 {"PASS" if t30["margin"] >= 100 and t["total"] <= 1800 else "FAIL"}</span></div>
      <div class="ds-metric"><span class="k">Goods</span><span class="v">${t["goods"]:,.2f}</span><span class="lim">+ tax ${t["tax"]:,.2f} + shipping ${t["ship"]:,.2f} EST + FAA $5</span></div>
      <div class="ds-metric"><span class="k">First order (TP-1)</span><span class="v">${first_total:,.2f}</span><span class="lim">by 8 Jan 2027, incl. tax and shipping EST (ORDER-TP1.csv)</span></div>
      <div class="ds-metric"><span class="k">Main order (held)</span><span class="v">${held_total:,.2f}</span><span class="lim">after TP-1 passes, plan 22 Jan 2027, incl. tax and shipping EST (ORDER-1.csv)</span></div>
    </div>
    <h2 class="ds-h1" id="bom-money">Where the money goes (incl. tax)</h2>
    <div class="bom-bars">{bars}</div>
    <div class="filters"><input type="search" id="bom-q" placeholder="Search item, line id, vendor" aria-label="Search BOM"><select id="bom-g" aria-label="Group"><option value="">All groups</option>{gopts}</select><select id="bom-w" aria-label="Order"><option value="">All orders</option><option value="FIRST">First order (TP-1)</option><option value="MAIN">Main order (held)</option></select><span class="count" id="bom-count"></span></div>
    <div class="scroll wide"><table class="ds-table" id="bom-table"><thead><tr><th>Line</th><th>Item</th><th>Group</th><th>Vendor</th><th class="num">Qty</th><th class="num">Unit</th><th class="num">Ext</th><th>Price <a class="ds-link" href="#status-key" title="V, U and EST: see the status key">key</a></th><th>Order</th><th class="num">Checked</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>
    <span class="ds-source">qp/A/BOM-A.csv · ORDER-TP1.csv · ORDER-1.csv · bom_a.py (tax, shipping, crash reserve, G7: total ≤ $1,800 and ≥ $100 margin at +30 %) · regenerated by site/sync_bom_a.py. The K09-L BOM (team/I1/BOM.csv) is kept as the record.</span>
  </section>'''

s = open(APP, encoding="utf-8").read()
a = s.index('<section class="view" id="bom" hidden>')
i = s.index('<section class="c">', a)
j = s.index('</section>', s.index('<span class="ds-source">', i)) + len('</section>')
s = s[:i] + section + s[j:]

# Hand-written rows elsewhere on the page that quote the current BOM (T-125c): same numbers, patched in place.
import re
m = lambda v: f"${v:,.2f}"
PATCH = [
    (r"<b>now \$[\d,.]+</b> \(bom_a\.py", f"<b>now {m(t['total'])}</b> (bom_a.py"),
    (r"<td>\$[\d,.]+ of \$2,000 \(\d+ lines, margin \$[\d,.]+\); (?:Order 1|first order) \$[\d,.]+(?:, main order \$[\d,.]+ held)? \(EST\)</td>",
     f"<td>{m(t['total'])} of $2,000 ({len(rows)} lines, margin {m(t['margin'])}); first order {m(first_total)}, main order {m(held_total)} held (EST)</td>"),
    (r"current \$[\d,.]+, \$[\d,.]+ if unverified lines run 30 % over", f"current {m(t['total'])}, {m(t30['total'])} if unverified lines run 30 % over"),
    (r"concept A: \$[\d,.]+ · \$[\d,.]+ left \(", f"concept A: {m(t['total'])} · {m(t['margin'])} left ("),
]
for pat, new in PATCH:
    s, n = re.subn(pat, lambda _m, new=new: new, s)
    assert n == 1, (pat, n)
open(APP, "w", encoding="utf-8").write(s)
print(f"BOM tab: {len(rows)} lines, total ${t['total']:,.2f}, margin ${t['margin']:,.2f}, +30 % margin ${t30['margin']:,.2f}, first order ${first_total:,.2f}, main order ${held_total:,.2f}")
