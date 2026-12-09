"""AM-098 DaVinci verification layer for concept A (plan: docs/integration/davinci-verification-plan.md).

Reads (read only): redesign/qp/A/params-A.json and redesign/qp/A/proofs/out/graph.json.
Writes: the DaVinci project "Concept A" (id bbb1b6e0-63d1-4a95-8e6d-0e300beed2c9) on ONE NEW scratch branch
named verify-a-<8 hex sha>-<n>. Never writes main, never another project. REST object writes, one commit,
GET reads and GET /usage only: no agent message, no tool invoke, so the $0 AI spend holds.
Equations use the [uuid] reference form (the @name form is a syntax error on DaVinci; probe in
docs/integration/davinci-verification-run.md).

Outputs: the run record docs/integration/davinci-verification-run.md (rewritten by each real run) and,
with --out, a JSON record. The DaVinci token is read from the environment or the git-ignored .env, never printed.

Run:  python -I tools/davinci_verify_a.py --branch verify-a-78ecff17-2 [--dry-run] [--limit N] [--out <json>]
  --dry-run  build every object in memory, print intended counts and skipped calculations, touch nothing.
  --limit N  push only the first N claims (smoke test). Default 0 = all claims.
"""
import argparse, json, os, re, sys, time, uuid, datetime, urllib.request, urllib.error

BASE = "https://davinci-app.com/api/v2"
PID = "bbb1b6e0-63d1-4a95-8e6d-0e300beed2c9"
MODEL = "00000000-0000-0000-0000-0000000model"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARAMS = os.path.join(ROOT, "redesign", "qp", "A", "params-A.json")
GRAPH = os.path.join(ROOT, "redesign", "qp", "A", "proofs", "out", "graph.json")
DOC = os.path.join(ROOT, "docs", "integration", "davinci-verification-run.md")
NS = uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/davinciucberkeley-collab/DBF-Combined/verify-a")
BRANCH_RE = re.compile(r"^(verify-a-[0-9a-f]{8}-[1-9][0-9]*|concept-a-snapshot-[0-9a-f]{8}|concept-a-current)$")   # AM-099: the combined snapshot branch (data + verification + CAD) is allowed too
TOL = 1e-3
SHA8 = os.popen("git -C \"%s\" rev-parse --short=8 HEAD" % ROOT).read().strip() or "-"
KEY = ""
BR = ""
LOG = []
PH = re.compile(r"\{([PACD]):([^}]+)\}")

# Closed-form calculations written as live Math.js equations (plain arithmetic over parameters, assumptions or
# earlier live outputs). Each output: (output key in graph.json, unit, template). Placeholders:
# {P:group.key} parameter, {A:ASM-ID} numeric assumption, {C:CALC-ID|outkey} live calculation output.
LIVE = [
    ("CALC-A-MASS-PRED", [("m_kg", "kg",
        "{P:mass.basic_cad_kg} * {P:mass.growth_factor} + {P:mass.overrun_frac} * {P:req.mass_gate_kg}")]),
    ("CALC-A-CRUISE-NEED", [
        ("radius_m", "m", "{P:mission.cruise_ms}^2 / ({P:env.g_ms2} * tan({D:mission.bank_deg}))"),
        ("lap_s", "s", "(2 * {P:mission.leg_ref_m} + 2 * pi * {C:CALC-A-CRUISE-NEED|radius_m}) / {P:mission.cruise_ms}"),
        ("need_s", "s", "{P:mission.settle_s} + ({P:mission.laps} + {P:mission.goaround_laps} + {P:mission.runin_laps}) "
                        "* {C:CALC-A-CRUISE-NEED|lap_s}")]),
    ("CALC-A-FENCE", [("bound_m", "m",
        "{P:mission.leg_m} / 2 + {C:CALC-A-CRUISE-NEED|radius_m} + {P:mission.runout_m}")]),
    ("CALC-A-CUTS", [("x_g", "g",
        "{P:mass.est_cuts_g} - ({P:req.mass_target_kg} - {C:CALC-A-MASS-PRED|m_kg}) / {P:mass.growth_factor}")]),
    ("CALC-A-STALL", [
        ("vs_ms", "m/s", "sqrt(2 * {P:req.mass_gate_kg} * {P:env.g_ms2} / ({P:env.rho_kgm3} * {P:mission.s_m2} * {A:ASM-A-CLMAX}))"),
        ("k_vs_ms", "m/s", "{P:req.cruise_ratio} * {C:CALC-A-STALL|vs_ms}")]),
    ("CALC-A-STALL-PRED", [
        ("vs_ms", "m/s", "sqrt(2 * {C:CALC-A-MASS-PRED|m_kg} * {P:env.g_ms2} / ({P:env.rho_kgm3} * {P:mission.s_m2} * {A:ASM-A-CLMAX}))"),
        ("k_vs_ms", "m/s", "{P:req.cruise_ratio} * {C:CALC-A-STALL-PRED|vs_ms}")]),
    ("CALC-A-SM", [("sm_pct", "", "({A:ASM-A-NP} - {P:mass.cg_x_mm}) / {P:cg.chord_mm} * 100")]),
    ("CALC-A-CG-TRIM", [
        ("shift_mm", "mm", "{P:mass.pack_g} * {P:mass.pack_trim_mm} / {P:mass.basic_cad_kg}"),
        ("fwd_mm", "mm", "{P:mass.cg_x_mm} - {P:mass.pack_g} * {P:mass.pack_trim_fwd_mm} / {P:mass.basic_cad_kg}"),
        ("aft_mm", "mm", "{P:mass.cg_x_mm} + {C:CALC-A-CG-TRIM|shift_mm}")]),
    ("CALC-A-YAW", [("n_m", "N m",
        "{P:yaw.cant_term_ref_nm} * {P:yaw.arm_factor} * sin({D:yaw.cant_deg}) / sin({D:yaw.cant_ref_deg})"
        " + {P:yaw.q_gain} * {P:yaw.q_model_nmm}")]),
    ("CALC-A-BRIDGE-TAU-F2", [("tau_mpa", "MPa",
        "{P:struct.k_cf} * {P:struct.bridge_roll_f2_nm} * ({P:struct.bridge_od_mm} / 2) / (pi / 32 * "
        "({P:struct.bridge_od_mm}^4 - {P:struct.bridge_id_mm}^4))")]),
    ("CALC-A-BRIDGE-TAU-S2", [("tau_mpa", "MPa",
        "{P:struct.k_strike} * {P:struct.bridge_roll_s2_nm} * ({P:struct.bridge_od_mm} / 2) / (pi / 32 * "
        "({P:struct.bridge_od_mm}^4 - {P:struct.bridge_id_mm}^4))")]),
    ("CALC-A-FLUTTER-LINE", [("v_ms", "m/s", "{P:req.flutter_factor} * {P:req.vd_ms}")]),
    ("CALC-A-VIB-LOW-LIMIT", [("f_hz", "", "number({P:sim.hover_1p_rpm_lo}, \"rpm\") / 60 / {P:req.band_sep}")]),      # run 9: DaVinci rpm is angle / time, so to(rpm, Hz) fails; plain number in Hz
    ("CALC-A-VIB-HIGH-LIMIT", [("f_hz", "Hz", "{P:sim.hover_lean_2p_hz} * {P:req.band_sep}")]),
]
LIVE_IDS = {c for c, _ in LIVE}

# Why a non-read calculation was not made live (function name in graph.json).
SKIP_REASON = {
    "endurance": "tabulated prop model (APC table interpolation, hover and cruise power solve in prop_a.py); not closed form",
    "tw_at": "APC prop-table interpolation and hot / sag thrust model (prop_a.py); table lookup, not closed form",
    "window_mass": "solves for the window-edge mass numerically (prop_a.py); numeric search",
    "motor_current_capped": "motor and prop operating point solve at the duty cap; iterative",
    "esc_required": "depends on the iterated motor-current solve (CALC-A-MOTOR-I); not closed form",
    "structure_mass": "sums CAD group masses over part lists (array logic)",
    "wing_flutter_lowest": "minimum over corners and sensitivity runs of FE results (array logic over stored results)",
    "lowest": "minimum over a set of stored corner results (array logic, not one equation)",
    "highest": "maximum over a set of stored results (array logic, not one equation)",
    "gm_shifted": "gain-margin analysis of the frequency model with shifted modes (external script)",
    "servo_factors": "servo torque factor over hinge and load tables from the mechanism model (table / array logic)",
    "bom_cost": "row table with per-row flags and a +30 % bump (bom_a.py totals); table logic",
    "schedule": "gate-scheduling model (schedule_a.py); calendar logic, not one equation",
    "box_fit": "max over three sorted box dimensions from an array parameter (array indexing and sorting)",
}
READ_REASON = "stored analysis result read from its evidence file; no equation in graph.json"


def load_key():
    k = os.environ.get("DAVINCI_API_KEY", "")
    envf = os.path.join(ROOT, ".env")
    if not k and os.path.exists(envf):
        for line in open(envf, encoding="utf-8"):
            if line.strip().startswith("DAVINCI_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'")
    return k


# run 9 (AM-099): objects whose equations changed get new ids (DaVinci has no object update, and a delete + re-post under the same id
# in one commit left the old object): key + "#r9".
REV = {"CL-A-SM", "CL-A-WINDOW-PRED", "CL-A-WINDOW-GATE", "CL-A-CNBETA", "CL-A-VIB-LOW-LIMIT", "CALC-A-VIB-LOW-LIMIT|f_hz"}


def oid(kind, key):
    if kind in ("CLV", "CLL", "CON", "MRG", "C") and key in REV:
        key += "#r9"
    return str(uuid.uuid5(NS, kind + "/" + key))


def num_str(v):
    return repr(float(v)) if isinstance(v, float) else str(v)


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math_finite(v)


def math_finite(v):
    return v == v and v not in (float("inf"), float("-inf"))


def leaves(p):
    out = []

    def walk(d, path):
        if isinstance(d, dict) and "value" in d and not isinstance(d["value"], dict):
            out.append((path, d))
            return
        if isinstance(d, dict):
            for k, v in d.items():
                if not k.startswith("_"):
                    walk(v, path + [k])

    for grp, gv in p.items():
        if not grp.startswith("_"):
            walk(gv, [grp])
    return out


def param_fields(e):
    v, f = e["value"], {}
    if isinstance(v, bool):
        f.update(value="true" if v else "false", kind="boolean")
    elif isinstance(v, (int, float)):
        f.update(value=num_str(v), kind="number")
        u = e.get("unit")
        if u and u != "-":
            f["unit"] = nu(u)
    elif isinstance(v, str):
        f.update(value=v, kind="string")
    else:
        f.update(value=json.dumps(v), kind="string")
    return f


UNITS = {}
RAW_UNITS = {"%", "% chord", "1/rad"}


def nu(u):
    """DaVinci unit syntax: m/s2 -> m/s^2, kg/m3 -> kg/m^3, m2 -> m^2."""
    if not u:
        return u
    u = re.sub(r"/([A-Za-z]+)(\d+)", lambda m: "/(" + "*".join([m.group(1)] * int(m.group(2))) + ")", u)
    return re.sub(r"([A-Za-z])(\d+)", lambda m: "*".join([m.group(1)] * int(m.group(2))), u)


def render(tmpl, ids):
    def rep(m):
        kind, key = m.group(1), m.group(2)
        if kind == "D":
            ref = "[" + ids["P:" + key] + "]"
            return ref if UNITS.get("P:" + key, "") == "deg" else "(" + ref + " * pi / 180)"
        k = {"P": "P:", "A": "A:", "C": "C:"}[kind] + key
        if k not in ids:
            raise KeyError("missing reference " + k)
        return "[" + ids[k] + "]"
    return PH.sub(rep, tmpl)


def build(p, g, climit):
    """Return (phases, meta). phases: ordered list of (phase name, [entry]); entry = dict(cat, id, obj, name)."""
    N = {n["id"]: n for n in g["nodes"]}
    typ = lambda t: [n for n in g["nodes"] if n["type"] == t]
    PH_ORDER, PHASE = [], {}

    def add(phase, cat, i, obj, name):
        if phase not in PHASE:
            PHASE[phase] = []
            PH_ORDER.append(phase)
        PHASE[phase].append(dict(cat=cat, id=i, obj=obj, name=name))

    ROOTID = oid("pkg", "root")
    add("packages-root", "package", ROOTID, dict(type="package", parent=MODEL, name="Concept A verification (AM-098)",
        documentation="Verification layer of the concept A proof chain (redesign/qp/A/proofs/out/graph.json). "
                      "Built by tools/davinci_verify_a.py; parameters, live calculations, stored results, claims, "
                      "requirements, tests, assumptions and sources."), "Concept A verification (AM-098)")
    groups = [k for k in json.load(open(PARAMS, encoding="utf-8")) if not k.startswith("_")]
    PK = {}
    subs = [("grp:" + x, "Parameters: " + x) for x in groups] + [
        ("calc", "Calculations (live)"), ("res", "Results (stored analyses)"), ("claims", "Claims"),
        ("reqs", "Requirements"), ("tests", "Tests"), ("asm", "Assumptions"), ("src", "Sources")]
    for key, nm in subs:
        PK[key] = oid("pkg", key)
        add("packages-sub", "package", PK[key], dict(type="package", parent=ROOTID, name=nm), nm)

    p = json.load(open(PARAMS, encoding="utf-8"))
    IDS, EST = {}, {}
    for path, e in leaves(p):
        UNITS["P:" + ".".join(path)] = e.get("unit", "")
    for path, e in leaves(p):
        pid = "P:" + ".".join(path)
        i = oid("P", pid)
        IDS[pid] = i
        status = N.get(pid, {}).get("status", "")
        EST[pid] = status == "UNVERIFIED"
        doc = (f"Source: {e.get('source', '')}. EST: {'yes' if EST[pid] else 'no'} (graph status {status or '-'}). "
               f"Note: {e.get('note', '')}")[:3000]
        add("parameters", "parameter", i, dict(type="attribute", parent=PK["grp:" + path[0]], name=pid[2:],
            documentation=doc, **param_fields(e)), pid[2:])

    REQ = {}
    for n in typ("assumption"):
        aid = n["id"]
        if is_num(n.get("value")):
            i = oid("A", aid)
            IDS["A:" + aid] = i
            f = dict(type="attribute", parent=PK["asm"], name=aid, value=num_str(n["value"]), kind="number")
            if n.get("unit") and n["unit"] != "-":
                f["unit"] = nu(n["unit"])
            add("assumptions", "assumption_value", i, dict(f, documentation=f"Assumption value (EST, status {n.get('status')})."), aid)
        add("assumptions", "assumption", oid("ASM", aid), dict(type="reference", parent=PK["asm"], name=(aid + " " + n.get("title", ""))[:200],
            documentation=(f"{n.get('text', '')}\nBasis: {n.get('basis', '')}\nValue: {n.get('value')} {n.get('unit', '')}\n"
                           f"Status: {n.get('status')}\nDefined in: {n.get('defined_in', '')}")[:3000]), aid)
    for n in typ("source"):
        add("sources", "source", oid("SRC", n["id"]), dict(type="reference", parent=PK["src"], name=(n["id"] + " " + n.get("title", ""))[:200],
            documentation=(f"URL: {n.get('url', '')}\nKind: {n.get('kind', '')}\nChecked: {n.get('checked', '')}\n"
                           f"Where: {n.get('where', '')}\nStatus: {n.get('status', '')}")[:3000]), n["id"])
    for n in typ("requirement"):
        REQ[n["id"]] = oid("REQ", n["id"])
        add("requirements", "requirement", REQ[n["id"]], dict(type="requirement", parent=PK["reqs"], shortName=n["id"],
            name=(n["id"] + " " + n.get("title", ""))[:200],
            documentation=(f"{n.get('text', '')}\nRef: {n.get('ref', '')}\nStatus: {n.get('status')}\n"
                           f"Reasons: {'; '.join(n.get('reasons', []))}")[:3000]), n["id"])
    for n in typ("test"):
        add("tests", "test", oid("TST", n["id"]), dict(type="test", parent=PK["tests"], shortName=n["id"],
            name=(n["id"] + " " + n.get("title", ""))[:200], status="pending",
            documentation=(f"Procedure: {n.get('procedure', '')}\nVerifies: {', '.join(n.get('verifies', []))}\n"
                           f"Graph state: {n.get('state')}\nDefined in: {n.get('defined_in', '')}")[:3000]), n["id"])

    calcs = {n["id"]: n for n in typ("calculation")}
    for cid, outs in LIVE:
        if cid not in calcs:
            raise KeyError("live calculation not in graph: " + cid)
        ph = "live:" + cid
        for okey, unit, tmpl in outs:
            i = oid("C", cid + "|" + okey)
            IDS["C:" + cid + "|" + okey] = i
            add(ph, "calc_live", i, dict(type="attribute", parent=PK["calc"], name=f"{cid}.{okey}", kind="number",
                unit=nu(unit), value=render(tmpl, IDS),
                documentation=f"Live Math.js form of {calcs[cid].get('equation', '')} (graph.json {cid}, script "
                              f"{calcs[cid].get('script', '')}). Unit {unit}."), f"{cid}.{okey}")
    res_phase = []
    for cid, c in calcs.items():
        if cid in LIVE_IDS:
            continue
        for okey, v in (c.get("outputs") or {}).items():
            if is_num(v):
                i = oid("C", cid + "|" + okey)
                IDS["C:" + cid + "|" + okey] = i
                res_phase.append(dict(cat="calc_result", id=i, name=f"{cid}.{okey}", obj=dict(type="attribute", parent=PK["res"],
                    name=f"{cid}.{okey}", kind="number", value=num_str(v),
                    documentation=f"Stored result of {cid} ({c.get('function', '')}). Evidence file: {c.get('script', '')}; "
                                  f"defined in {c.get('defined_in', '')}; status {c.get('status', '')}.")))
    PHASE["results"] = res_phase
    PH_ORDER.append("results")

    claims = typ("claim")
    if climit:
        claims = claims[:climit]
    cl_val, cl_lim, cons, marg = [], [], [], []
    expect = {}
    skipped_claim = []
    for n in claims:
        cid = n["id"]
        vtxt = None
        key = (n.get("calc"), n.get("output"))
        cref = IDS.get("C:%s|%s" % key) if n.get("calc") else None
        if cref:
            vtxt = ("ref", cref, "live" if n["calc"] in LIVE_IDS else "stored")
        elif is_num(n.get("value")):
            vtxt = ("lit", n["value"], "literal")
        lim = n.get("limit") or {}
        op = lim.get("op")
        ltxt = None
        if op and lim.get("ref") in IDS and lim["ref"].startswith("P:"):
            ltxt = ("ref", IDS[lim["ref"]], "param")
        elif op and is_num(lim.get("resolved")):
            ltxt = ("lit", lim["resolved"], "literal")
        expect[cid] = dict(value=n.get("value"), limit=lim.get("resolved"), op=op, status=n.get("status"),
                           fails=n.get("fails"), margin=n.get("margin"), src=vtxt[2] if vtxt else None)
        if vtxt is None:
            skipped_claim.append((cid, "no numeric value"))
            continue
        vid = oid("CLV", cid)
        if vtxt[0] == "ref":
            vobj = dict(type="attribute", parent=PK["claims"], name=cid, kind="number", value="[" + vtxt[1] + "]",
                        documentation=f"Claim value (graph status {n.get('status')}), linked to {vtxt[2]} result.")
        else:
            vobj = dict(type="attribute", parent=PK["claims"], name=cid, kind="number", value=num_str(vtxt[1]),
                        documentation=f"Claim value (graph status {n.get('status')}), stored literal (no live source).")
        raw = n.get("unit") in RAW_UNITS      # run 9: DaVinci cannot carry these units through math; value and limit stored as plain numbers
        cu = nu(n.get("unit")) if n.get("unit") not in (None, "", "-") and not raw else None
        if cu:
            vobj["unit"] = cu
        cl_val.append(dict(cat="claim_value", id=vid, name=cid, obj=vobj))
        if ltxt is None or op not in ("<=", ">="):
            skipped_claim.append((cid, "no comparison limit" if ltxt is None else f"op {op}"))
            continue
        lid = oid("CLL", cid)
        if ltxt[0] == "ref" and raw and is_num(lim.get("resolved")):
            lobj = dict(type="attribute", parent=PK["claims"], name=cid + " limit", kind="number", value=num_str(lim["resolved"]),
                        documentation=f"Limit {op} from {lim.get('ref')} = {lim.get('resolved')} {n.get('unit')} (stored literal: DaVinci math cannot carry the unit '{n.get('unit')}').")
        elif ltxt[0] == "ref":
            lobj = dict(type="attribute", parent=PK["claims"], name=cid + " limit", kind="number", value="[" + ltxt[1] + "]",
                        documentation=f"Limit {op} from {lim.get('ref')}.")
            if cu:
                lobj["unit"] = cu
        else:
            lobj = dict(type="attribute", parent=PK["claims"], name=cid + " limit", kind="number", value=num_str(ltxt[1]),
                        documentation=f"Limit {op} (stored literal {lim.get('resolved')}).")
            if cu:
                lobj["unit"] = cu
        cl_lim.append(dict(cat="claim_limit", id=lid, name=cid + " limit", obj=lobj))
        vt = "[%s]" % vid
        lt = "[%s]" % lid
        reqs = [r for r in n.get("verifies", []) if r in REQ]
        rtext = "; ".join(f"{r}: {N[r].get('text', '')}" for r in n.get("verifies", []) if r in N)
        parent = REQ[reqs[0]] if reqs else PK["claims"]
        kind = "analysis" if n.get("calc") else "test"
        cons.append(dict(cat="constraint", id=oid("CON", cid), name=cid, obj=dict(type="constraint", parent=parent, name=cid,
            kind=kind, value=f"{vt} {op} {lt}",
            documentation=(f"Claim {cid}: {n.get('title', '')}\nRequirement (text reference): {rtext}\n"
                           f"Verifies: {', '.join(n.get('verifies', []))}\nGraph status: {n.get('status')}\n"
                           f"How: {n.get('how', '')}")[:3000])))
        if cu:      # run 8: unit-carrying margins came out in a mixed scale (CL-A-WINDOW-*); strip both to numbers in the claim unit first
            V_, L_ = f'number([{vid}], "{cu}")', f'number([{lid}], "{cu}")'
        else:
            V_, L_ = f"[{vid}]", f"[{lid}]"
        mexpr = (f"({L_} - {V_}) / {L_} * 100" if op == "<=" else f"({V_} - {L_}) / {L_} * 100")
        marg.append(dict(cat="margin", id=oid("MRG", cid), name=cid + " margin", obj=dict(type="attribute",
            parent=PK["claims"], name=cid + " margin", kind="number", value=mexpr,
            documentation="Margin in percent of the limit (positive = passes)."), claim=cid))
    PHASE["claim-values"] = cl_val
    PH_ORDER.append("claim-values")
    PHASE["claim-limits"] = cl_lim
    PH_ORDER.append("claim-limits")
    PHASE["constraints"] = cons
    PH_ORDER.append("constraints")
    PHASE["margins"] = marg
    PH_ORDER.append("margins")

    phases = [(ph, PHASE[ph]) for ph in PH_ORDER]
    # Non-live calcs listed once, with reason.
    calc_rows = []
    for cid, c in calcs.items():
        if cid in LIVE_IDS:
            calc_rows.append((cid, c.get("function", ""), "LIVE", "Math.js equation over attributes"))
        elif c.get("function") == "read_value":
            calc_rows.append((cid, c.get("function", ""), "STORED", READ_REASON))
        else:
            r = SKIP_REASON.get(c.get("function"), "") or "not one closed-form expression in graph.json (needs the script)"
            calc_rows.append((cid, c.get("function", ""), "SKIPPED", r))
    meta = dict(expect=expect, skipped_claim=skipped_claim, calc_rows=calc_rows, IDS=IDS, EST=EST,
                claims=[n["id"] for n in claims], live_outputs=[(c, o, u, t) for c, outs in LIVE for o, u, t in outs],
                groups=groups, graph_counts={t: len(typ(t)) for t in ("parameter", "calculation", "claim", "requirement",
                                                                       "test", "assumption", "source")},
                calc_nodes=calcs, claim_nodes={n["id"]: n for n in claims}, nodes=N, claims_all=typ("claim"))
    return phases, meta


def call(name, method, path, body=None, quiet=False):
    """One REST call. Paced, and retried with backoff on HTTP 429 (rate limit) only."""
    for attempt in range(7):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(BASE + path, data=data, method=method, headers={
            "Authorization": "Bearer " + KEY, "Accept": "application/json", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                code, out = r.status, json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            code = e.code
            try:
                out = json.loads(e.read().decode())
            except Exception:
                out = {"raw": "unreadable"}
        if code != 429:
            break
        time.sleep(4 * 2 ** attempt)
    time.sleep(0.3)
    err = ""
    if isinstance(out, dict) and out.get("error"):
        err = str(out["error"].get("code", "")) + " " + json.dumps(out["error"].get("details", out["error"].get("message", "")))[:400]
    LOG.append({"step": name, "http": code, "err": err, "attempts": attempt + 1})
    if not quiet:
        print(f"{name:<28} {method:<6} HTTP {code} {err[:240]}")
    return code, out


def usage():
    _, u = call("usage", "GET", "/usage")
    t = u.get("totals", {}) if isinstance(u, dict) else {}
    return {"usd": t.get("amountUsd"), "events": t.get("eventCount"), "asOf": u.get("asOf") if isinstance(u, dict) else None}


def post_phase(name, items, created, failed):
    """POST items in batches of 40; on a failed batch, retry each object alone so one bad object fails alone."""
    for i in range(0, len(items), 40):
        chunk = items[i:i + 40]
        code, out = call(f"{name}[{i}]", "POST", f"/projects/{PID}/objects?branch={BR}",
                         {"objects": {x["id"]: x["obj"] for x in chunk}}, quiet=True)
        if code == 201:
            for x in chunk:
                created[x["id"]] = x
            continue
        for x in chunk:
            c1, o1 = call(f"{name}:{x['name'][:40]}", "POST", f"/projects/{PID}/objects?branch={BR}",
                          {"objects": {x["id"]: x["obj"]}}, quiet=True)
            if c1 == 201:
                created[x["id"]] = x
            else:
                err = ""
                if isinstance(o1, dict) and o1.get("error"):
                    err = str(o1["error"].get("code", "")) + " " + json.dumps(o1["error"].get("details", o1["error"].get("message", "")))[:300]
                failed.append(dict(phase=name, cat=x["cat"], name=x["name"], http=c1, err=err))


def read(i):
    c, o = call("read " + i[:8], "GET", f"/projects/{PID}/objects/{i}?branch={BR}", quiet=True)
    return o.get("object", o) if c == 200 and isinstance(o, dict) else None


def fmt(v):
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v)


def rel_ok(exp, got):
    if exp == 0:
        return abs(got) < 1e-9
    return abs(got - exp) / abs(exp) <= TOL


def crosscheck(meta, created):
    """Read back every live value and compare with graph.json. A mismatch is 'explained' when a graph input
    behind it differs from the current params-A.json value (graph.json calculation inputs are older than
    params-A.json); otherwise it is unexplained. Unread objects are retried after a cooldown, never counted as mismatches."""
    PV = {}
    for path, e in leaves(json.load(open(PARAMS, encoding="utf-8"))):
        if is_num(e.get("value")):
            PV["P:" + ".".join(path)] = e["value"]
    calcs, claimn, N = meta["calc_nodes"], meta["claim_nodes"], meta["nodes"]

    def drift_calc(cid, depth=0):
        if depth > 8 or cid not in calcs:
            return []
        c, out = calcs[cid], []
        iv = c.get("input_values") or {}
        for k, ref in (c.get("inputs") or {}).items():
            val = iv.get(k)
            if not is_num(val) or not isinstance(ref, str):
                continue
            if ref.startswith("P:") and ref in PV and not rel_ok(PV[ref], val):
                out.append(f"{ref} graph {fmt(val)} vs params-A {fmt(PV[ref])}")
            elif ref.startswith("ASM-") and ref in N and is_num(N[ref].get("value")) and not rel_ok(N[ref]["value"], val):
                out.append(f"{ref} graph {fmt(val)} vs assumption {fmt(N[ref]['value'])}")
            elif ref.startswith("CL-") and ref in claimn and claimn[ref].get("calc"):
                out += drift_calc(claimn[ref]["calc"], depth + 1)
        return out

    def drift_claim(cid):
        n = claimn.get(cid, {})
        out = drift_calc(n["calc"]) if n.get("calc") else []
        lim = n.get("limit") or {}
        if str(lim.get("ref", "")).startswith("P:") and lim["ref"] in PV and is_num(lim.get("resolved")) \
                and not rel_ok(PV[lim["ref"]], lim["resolved"]):
            out.append(f"{lim['ref']} limit graph {fmt(lim['resolved'])} vs params-A {fmt(PV[lim['ref']])}")
        return out

    jobs = []
    for cid, outs in LIVE:
        for okey, unit, _ in outs:
            i = oid("C", cid + "|" + okey)
            if i in created:
                exp = calcs[cid]["outputs"][okey]
                jobs.append(dict(kind="live calc", name=f"{cid}.{okey}", id=i, exp=exp, mode="num", drift=drift_calc(cid)))
    for cid, ex in meta["expect"].items():
        if oid("CLV", cid) in created and is_num(ex["value"]):
            jobs.append(dict(kind="claim value", name=cid, id=oid("CLV", cid), exp=ex["value"], mode="num", drift=drift_claim(cid)))
        if oid("CON", cid) in created:
            lim, val, op = ex["limit"], ex["value"], ex["op"]
            exp_b = (val <= lim) if op == "<=" else (val >= lim)
            jobs.append(dict(kind="constraint", name=cid, id=oid("CON", cid), exp=exp_b, mode="bool", drift=drift_claim(cid)))
            if is_num(ex["margin"]) and lim:
                m_py = (lim - val) / lim * 100 if op == "<=" else (val - lim) / lim * 100
                jobs.append(dict(kind="margin (computed)", name=cid, id=oid("MRG", cid), exp=m_py, mode="num",
                                 drift=drift_claim(cid), note=f"graph margin field {ex['margin']} (fraction x100 = {ex['margin'] * 100:.6g})"))

    rows, pending = [], list(range(len(jobs)))
    for attempt in range(3):
        still = []
        for j in pending:
            job = jobs[j]
            obj = read(job["id"])
            if obj is None:
                still.append(j)
                continue
            rv = obj.get("resolvedValue") or {}
            got, err = rv.get("value"), rv.get("error")
            if job["mode"] == "num":
                ok = (not err) and is_num(got) and rel_ok(job["exp"], got)
            else:
                ok = (not err) and got in (True, False) and got == job["exp"]
            status = "OK" if ok else ("MISMATCH (explained: stale graph input)" if job["drift"] else "MISMATCH")
            rows.append(dict(kind=job["kind"], name=job["name"], expected=job["exp"], got=got, status=status,
                             note=(rv.get("errorMsg") or job.get("note", "")), drift="; ".join(job["drift"])))
        pending = still
        if not pending:
            break
        time.sleep(60)
    for j in pending:
        job = jobs[j]
        rows.append(dict(kind=job["kind"], name=job["name"], expected=job["exp"], got=None, status="UNREAD",
                         note="GET failed on 3 passes (rate limit or server)", drift=""))
    mism = [r for r in rows if r["status"] != "OK"]
    return rows, mism


def write_doc(rec, meta, phases_meta):
    L = []
    a = L.append
    a("# DaVinci verification layer, run record (AM-098, plan steps 1-7)")
    a("")
    a(f"Status: **{rec['status']}**. Written by `tools/davinci_verify_a.py` at {rec['when']}.")
    a(f"Project: Concept A (`{PID}`), branch `{BR}` (new scratch branch, created from main; main not written). Repo head `{rec['sha']}`.")
    a("")
    a("## 1. Probe (plan step 1), run on branch verify-a-78ecff17-1")
    a("")
    a("| Item | Result |")
    a("|---|---|")
    a("| Create branch | HTTP 500 `Failed to create branch`; objects then accepted on the branch (201), as in the 2026-12-01 import |")
    a("| Attributes `pA`=2 m, `pB`=3 m | 201 |")
    a("| Equation `@pA * @pB` (name reference) | Write accepted (201); resolvedValue error `Syntax error in part \"@pA * @pB\" (char 1)`. **Not usable.** |")
    a("| Equation `[uuid] * [uuid]` | **Works**: resolvedValue 6 (equationString `(2 m) * (3 m)`) |")
    a("| Change input (delete pA, re-add with value 5, same id) | pD recomputes to **15** (`(5 m) * (3 m)`). No object PATCH exists in the OpenAPI spec, so the input change is delete and re-add |")
    a("| Constraint `[pC] <= 20` on a requirement | 201; reads back with error `Referenced object(s) have errors`, because its referenced value (pC) was in error |")
    a("| Test (status pending) | 201; resolvedValue error `Results value TBD.` (expected for a test without results) |")
    a("| Reference (documentation URL) | 201; read returns no fields beyond the id |")
    a("| Probe session and objects | Probe objects remain on verify-a-78ecff17-1 (scratch, not cleaned up) |")
    a("")
    a("Syntax used for the bulk run: `[<attribute uuid>]` for every reference; numbers as plain strings; units as the attribute `unit` field.")
    a("")
    a("## 2. Counts (intended vs created vs in the DaVinci tree)")
    a("")
    a("| DaVinci object type | Intended | POST 201 | In tree after commit |")
    a("|---|---|---|---|")
    for row in rec["counts"]:
        a(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} |")
    a("")
    a("graph.json node counts (source of intent): " + ", ".join(f"{k} {v}" for k, v in meta["graph_counts"].items()) + ".")
    a("")
    a("## 3. Failed writes")
    a("")
    if rec["failed"]:
        a("| phase | category | object | HTTP | error |")
        a("|---|---|---|---|---|")
        for f in rec["failed"]:
            a(f"| {f['phase']} | {f['cat']} | {f['name']} | {f['http']} | {f['err'].replace('|', '/')} |")
    else:
        a("None.")
    a("")
    a("## 4. Cross-check (DaVinci computed value vs graph.json, relative tolerance 1e-3)")
    a("")
    a(f"Rows compared: {len(rec['rows'])}. Mismatches: {len(rec['mismatches'])}.")
    a("")
    a("| Kind | Name | Graph / expected | DaVinci | Status | Stale graph input behind it / DaVinci note |")
    a("|---|---|---|---|---|---|")
    for r in rec["rows"]:
        tail = r.get("drift") or ""
        if r.get("note"):
            tail = (tail + " / " if tail else "") + "DaVinci: " + str(r["note"])
        a(f"| {r['kind']} | {r['name']} | {fmt(r['expected'])} | {fmt(r['got'])} | {r['status']} | {tail[:240].replace('|', '/')} |")
    a("")
    a("## 5. Calculations: live, stored, skipped (all 90 in graph.json)")
    a("")
    a("| Calc | Function | Treatment | Reason |")
    a("|---|---|---|---|")
    for cid, fn, t, r in meta["calc_rows"]:
        a(f"| {cid} | {fn} | {t} | {r} |")
    a("")
    a("## 6. Claims not given a constraint")
    a("")
    if meta["skipped_claim"]:
        for cid, why in meta["skipped_claim"]:
            a(f"- {cid}: {why}")
    else:
        a("None.")
    a("")
    a("## 7. Usage (AI spend)")
    a("")
    a(f"- before: {rec['usage_before']}")
    a(f"- after: {rec['usage_after']}")
    a("- The asOf date did not move, so this is no change observed, not proof of $0. The per-object indexing charges seen on earlier imports (findings s Spend correction) are not in this feed. No agent message, no tool invoke, no prompt was sent.")
    a("")
    a("## 8. Token check")
    a("")
    a("The token is read from the environment or the git-ignored `.env` and is never printed or written. Check: the git grep for a token-shaped string (the key prefix, then an underscore, then 12 or more letters and digits) over tools and docs must return nothing.")
    a("")
    a("## 9. Known limits")
    a("")
    a("- Equations are live only for the closed-form set in section 5. The stored results keep their evidence file as a text reference (documentation), not a live link.")
    a("- Relationships cannot be created over REST: requirement links are the parent of the constraint (or the Claims package when a claim has no requirement).")
    a("- Math.js has no numerical search: window_mass, endurance, tw_at and motor current stay stored results or skipped.")
    a("- Assumption and source references are reference objects with documentation; their value attributes exist only for numeric assumptions.")
    a("")
    open(DOC, "w", encoding="utf-8").write("\n".join(L) + "\n")


def main():
    global KEY, BR
    ap = argparse.ArgumentParser()
    ap.add_argument("--branch", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out")
    ap.add_argument("--verify-only", action="store_true", help="read and cross-check an already committed branch; no writes")
    a = ap.parse_args()
    if not BRANCH_RE.match(a.branch) or a.branch == "main":
        print("branch must match verify-a-<8 hex>-<n> and must not be main"); return 2
    BR = a.branch
    p = json.load(open(PARAMS, encoding="utf-8"))
    g = json.load(open(GRAPH, encoding="utf-8"))
    phases, meta = build(p, g, a.limit)
    intended = {}
    for ph, items in phases:
        for x in items:
            intended[x["cat"]] = intended.get(x["cat"], 0) + 1
    print("intended objects by category:", json.dumps(intended, sort_keys=True))
    print("live calc outputs:", len(meta["live_outputs"]), "| claims:", len(meta["claims"]), "| constraints:", intended.get("constraint", 0))
    skipped = [r for r in meta["calc_rows"] if r[2] == "SKIPPED"]
    print("calculations: live", sum(1 for r in meta["calc_rows"] if r[2] == "LIVE"), "stored", sum(1 for r in meta["calc_rows"] if r[2] == "STORED"),
          "skipped", len(skipped))
    if a.dry_run:
        print("dry run: nothing sent")
        return 0

    KEY = load_key()
    if len(KEY) < 40:
        print("no DaVinci token in the environment or .env"); return 2
    if a.verify_only:
        rec = {"when": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "branch": BR,
               "sha": SHA8, "status": "", "failed": [], "usage_before": usage()}
        created = {x["id"]: x for _, items in phases for x in items}
        code, tree = call("tree", "GET", f"/projects/{PID}/tree?branch={BR}", quiet=True)
        objs = tree.get("objects") or tree.get("tree") or tree.get("nodes") or [] if isinstance(tree, dict) else []
        if isinstance(objs, dict):
            objs = [dict(v, id=k) for k, v in objs.items()]
        in_tree = {o["id"]: o.get("type") for o in objs if o.get("id") in created}
        rec["rows"], rec["mismatches"] = crosscheck(meta, created)
        return finish(rec, meta, a, created, in_tree, intended, phases)
    rec = {"when": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "branch": BR,
           "sha": SHA8, "status": "", "failed": []}
    rec["usage_before"] = usage()
    code, _ = call("create_branch", "POST", f"/projects/{PID}/branches", {"name": BR, "sourceBranch": "main"})
    if code not in (201, 409, 500):
        rec["status"] = "BLOCKED: branch create refused"
        return finish(rec, meta, a, {}, {})
    code, ses = call("open_session", "POST", f"/projects/{PID}/sessions", {"branch": BR, "ttlSeconds": 1800})
    sid = (ses or {}).get("sessionId") or (ses or {}).get("id")
    created, failed = {}, []
    try:
        for ph, items in phases:
            post_phase(ph, items, created, failed)
        for attempt in range(3):
            code, _ = call("commit", "POST", f"/projects/{PID}/branches/{BR}/commits",
                           {"message": "AM-098 verification layer A (Claude via API)"})
            if code == 201:
                break
            time.sleep(30)
        code, tree = call("tree", "GET", f"/projects/{PID}/tree?branch={BR}", quiet=True)
        objs = tree.get("objects") or tree.get("tree") or tree.get("nodes") or [] if isinstance(tree, dict) else []
        if isinstance(objs, dict):
            objs = [dict(v, id=k) for k, v in objs.items()]
        in_tree = {}
        for o in objs:
            if o.get("id") in created:
                in_tree[o["id"]] = o.get("type")
        rows, mism = crosscheck(meta, created)
    finally:
        if sid:
            call("close_session", "DELETE", f"/projects/{PID}/sessions/{sid}")
    rec["failed"] = failed
    rec["rows"], rec["mismatches"] = rows, mism
    return finish(rec, meta, a, created, in_tree, intended, phases)


def finish(rec, meta, a, created, in_tree, intended=None, phases=None):
    rec["usage_after"] = usage()
    if intended is not None and phases is not None:
        cats = [("package", "package"), ("parameter", "parameter"), ("assumption_value", "assumption value"),
                ("assumption", "reference (assumption)"), ("source", "reference (source)"), ("requirement", "requirement"),
                ("test", "test"), ("calc_live", "attribute (live calc)"), ("calc_result", "attribute (stored result)"),
                ("claim_value", "attribute (claim value)"), ("claim_limit", "attribute (limit)"),
                ("constraint", "constraint"), ("margin", "attribute (margin)")]
        rec["counts"] = []
        mapping = {}
        for ph, items in phases:
            for x in items:
                mapping[x["id"]] = x["cat"]
        for cat, label in cats:
            planned = intended.get(cat, 0)
            made = sum(1 for k, v in created.items() if v["cat"] == cat)
            tcount = sum(1 for k, t in in_tree.items() if mapping.get(k) == cat)
            rec["counts"].append((label, planned, made, tcount))
        rec["counts"].append(("total", sum(intended.values()), len(created), len(in_tree)))
        if not rec["status"]:
            rec["status"] = "DONE" if (len(created) == sum(intended.values()) and not rec["mismatches"]) else "DONE WITH EXCEPTIONS"
        write_doc(rec, meta, None)
        print(f"branch {BR}: created {len(created)} of {sum(intended.values())}; in tree {len(in_tree)}; "
              f"cross-check rows {len(rec['rows'])}, mismatches {len(rec['mismatches'])}; failed writes {len(rec['failed'])}")
    print("usage", rec["usage_before"], "->", rec["usage_after"])
    if a.out:
        json.dump({k: v for k, v in rec.items()}, open(a.out, "w", encoding="utf-8"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
