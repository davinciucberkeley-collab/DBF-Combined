"""Concept A proof chain: one-at-a-time sensitivity to the estimated inputs (T-139). Read-only analysis.

    python -I tools/sensitivity_a.py

Reads redesign/qp/A/proofs/out/graph.json (structure and baseline values), redesign/qp/A/params-A.json (which inputs are
est) and imports the calculation functions of claims_a*.py (module-level declarations only; nothing is written there).
Design state described by the report: the working tree of the commit given by `git describe --always --dirty` at run time (the report header names the latest CHANGE-LOG decision; see git history, e.g. `git show 9014b330:docs/audits/2026-12-05-sensitivity.md`, for earlier states).
Perturbs one estimated input at a time in memory, re-evaluates the calculated claims, and writes
docs/audits/2026-12-05-sensitivity.md and docs/audits/2026-12-05-sensitivity.json. No tracked file is modified.
Stored claims (value read from a parameter that holds a sim / FE / report result) are not recomputed: they stay at
their baseline value; they are listed with their margin so a re-run can be planned.
"""
import importlib.util
import os
from concurrent.futures import ProcessPoolExecutor
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
PROOFS = ROOT / "redesign" / "qp" / "A" / "proofs"
GRAPH = PROOFS / "out" / "graph.json"
PARAMS = ROOT / "redesign" / "qp" / "A" / "params-A.json"
OUT_MD = ROOT / "docs" / "audits" / "2026-12-05-sensitivity.md"
OUT_JSON = ROOT / "docs" / "audits" / "2026-12-05-sensitivity.json"
# --out <stem>: write <stem>.md and <stem>.json instead (does not overwrite the default files). T-153.
if "--out" in sys.argv:
    _stem = Path(sys.argv[sys.argv.index("--out") + 1])
    _stem = _stem if _stem.is_absolute() else ROOT / _stem
    OUT_MD, OUT_JSON = _stem.with_name(_stem.name + ".md"), _stem.with_name(_stem.name + ".json")

STEP = 0.005          # scan step for break-even (relative change)
RANGE = 0.50          # scan range, +-50 %
RES = 0.001           # bisection resolution, 0.1 %
SWEEP = (-0.10, -0.05, 0.05, 0.10)
MASS_SWEEP = (0.01, 0.02, 0.03, 0.05)
PASS2 = 0.02          # required margin for the failing claims
THIN = 0.05

for p in (str(ROOT / "redesign" / "proofs"), str(PROOFS)):
    sys.path.insert(0, p)

# ------------------------------------------------------------------ load
G = json.loads(GRAPH.read_text(encoding="utf-8"))
N = {n["id"]: n for n in G["nodes"]}



def _run_date():
    import datetime
    return datetime.date.today().isoformat()


def _last_decision():
    """Highest D-nnn id that starts a row of redesign/params/CHANGE-LOG.md (for the report header)."""
    import re as _re
    try:
        txt = (Path(__file__).resolve().parent.parent / "redesign" / "params" / "CHANGE-LOG.md").read_text(encoding="utf-8")
    except OSError:
        return "not read"
    ids = [int(x) for x in _re.findall(r"^[|]?[ ]*[*]*D-([0-9]{3})(?![0-9])", txt, flags=_re.M)]
    return "D-%d" % max(ids) if ids else "not found"


def _walk(d, prefix, out):
    for k, v in d.items():
        if k.startswith("_"):
            continue
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict) and "value" not in v:
            _walk(v, key, out)
        else:
            out["P:" + key] = v if isinstance(v, dict) else {"value": v}


PRAW = {}
_walk(json.loads(PARAMS.read_text(encoding="utf-8")), "", PRAW)

_mods = {}


def load_fn(script, name):
    path = (ROOT / script).resolve()
    if path not in _mods:
        spec = importlib.util.spec_from_file_location(f"_sens_{len(_mods)}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _mods[path] = mod
    fn = getattr(_mods[path], name)
    return getattr(fn, "__wrapped_calc__", fn)


def isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and not math.isnan(v)


def margin(value, lim, op):
    if not isnum(value) or not isnum(lim):
        return None
    d = (value - lim) if op == ">=" else (lim - value)
    return d / abs(lim) if lim != 0 else d


CLAIMS = [n for n in G["nodes"] if n["type"] == "claim"]


def is_stored(c):
    calc = N.get(c.get("calc"))
    return calc is None or calc["function"] == "read_value"


MEMO = {}


class Ev:
    def __init__(self, over=None):
        self.over, self.cache, self.errors = over or {}, {}, 0

    def val(self, ref):
        if ref in self.over:
            return self.over[ref]
        n = N[ref]
        if n["type"] == "claim":
            if is_stored(n):
                return n["value"]
            return self.claim(n)
        return n.get("value")

    def calc(self, cid):
        if cid in self.cache:
            return self.cache[cid]
        c = N[cid]
        used = {a: self.val(r) for a, r in c["inputs"].items()}
        key = (cid, tuple((a, v if isnum(v) else id(v)) for a, v in used.items()))      # the calculations are pure: same inputs, same result
        if key not in MEMO:
            MEMO[key] = load_fn(c["script"], c["function"])(**used)
        res = MEMO[key]
        if not isinstance(res, dict):
            res = {next(iter(c["outputs"]) if c.get("outputs") else "value"): res}
        self.cache[cid] = res
        return res

    def claim(self, c):
        return self.calc(c["calc"])[c["output"]]

    def limit(self, c):
        lim = c["limit"]
        if lim.get("ref"):
            return self.val(lim["ref"])
        return lim.get("value", lim.get("resolved"))

    def margin(self, c):
        """(value, limit, margin) or None when it cannot be evaluated."""
        try:
            v = c["value"] if is_stored(c) else self.claim(c)
            lv = self.limit(c)
            return v, lv, margin(v, lv, c["limit"]["op"])
        except Exception:
            self.errors += 1
            return None


LIMITED = [c for c in CLAIMS if c.get("limit") and isnum(c.get("value")) and isnum(c["limit"].get("resolved"))]
CALCULATED = [c for c in LIMITED if not is_stored(c)]
STORED = [c for c in LIMITED if is_stored(c)]


# ------------------------------------------------------------------ dependencies (static)
def deps_of(c):
    """Input ids (P: and assumptions) a calculated claim, and its limit, depend on."""
    seen, out = set(), set()

    def ref(r):
        n = N[r]
        if n["type"] == "claim":
            if is_stored(n):
                lim = n.get("limit") or {}
                return
            calc(n["calc"])
        elif n["type"] in ("parameter", "assumption"):
            out.add(r)

    def calc(cid):
        if cid in seen:
            return
        seen.add(cid)
        for r in N[cid]["inputs"].values():
            ref(r)

    if not is_stored(c):
        calc(c["calc"])
    lim = c["limit"]
    if lim.get("ref"):
        ref(lim["ref"])
    return out


DEPS = {c["id"]: deps_of(c) for c in CALCULATED}


# ------------------------------------------------------------------ estimated inputs
def est_inputs():
    out = {}
    for pid, raw in PRAW.items():
        if raw.get("status") == "UNVERIFIED" and pid in N and isnum(raw["value"]) and raw["value"] != 0:
            out[pid] = {"kind": "parameter", "value": raw["value"], "unit": raw.get("unit"), "source": raw.get("source"),
                        "note": raw.get("note") or ""}
    for nid, n in N.items():
        if n["type"] == "assumption" and n.get("status") == "UNVERIFIED" and isnum(n.get("value")) and n["value"] != 0:
            out[nid] = {"kind": "assumption", "value": n["value"], "unit": n.get("unit"), "source": nid,
                        "note": (n.get("basis") or "")}
    return out


EST = est_inputs()
NONNUM_EST = sorted(pid for pid, raw in PRAW.items() if raw.get("status") == "UNVERIFIED" and pid in N and not isnum(raw["value"]))
ZERO_EST = sorted(pid for pid, raw in PRAW.items() if raw.get("status") == "UNVERIFIED" and isnum(raw.get("value")) and raw["value"] == 0)
ALLDEP = set().union(*DEPS.values()) if DEPS else set()
SWEPT = {k: v for k, v in EST.items() if k in ALLDEP}
UNUSED_EST = sorted(k for k in EST if k not in ALLDEP)

BASE = Ev()
BASE_M = {c["id"]: BASE.margin(c) for c in CALCULATED}


# ------------------------------------------------------------------ families of perturbation
MASS_ID = "CL-A-MASS-PRED"
MASS0 = N[MASS_ID]["value"]


def fam_scale(pid):
    v0 = EST[pid]["value"]
    return {"name": pid, "inputs": {pid}, "apply": lambda d: {pid: v0 * (1 + d)}}


def fam_mass(pid):
    """Scale one input of CALC-A-MASS-PRED so the predicted mass changes by d (fraction)."""
    inp = N["CALC-A-MASS-PRED"]["inputs"]
    ids = {a: r for a, r in inp.items()}
    vals = {a: N[r]["value"] for a, r in ids.items()}
    arg = {"P:mass.basic_cad_kg": "basic", "P:mass.growth_factor": "gf"}[pid]

    def apply(d):
        target = MASS0 * (1 + d)
        other = {"basic": vals["gf"], "gf": vals["basic"]}[arg]          # m = basic*gf/(1-over) (D-286)
        s = target * (1 - vals["over"]) / other
        return {pid: s}
    return {"name": f"mass via {pid}", "inputs": {pid}, "apply": apply}


def eval_claims(fam, d, claims):
    ev = Ev(fam["apply"](d))
    return {c["id"]: ev.margin(c) for c in claims}


def flipped(c, res):
    m = res.get(c["id"])
    b = BASE_M[c["id"]]
    return m is not None and m[2] is not None and b and b[2] is not None and b[2] >= 0 and m[2] < 0


def bisect(fam, c, lo, hi, test):
    """lo satisfies not test, hi satisfies test (relative change); returns hi after bisection to RES."""
    while abs(hi - lo) > RES:
        mid = (lo + hi) / 2
        m = Ev(fam["apply"](mid)).margin(c)
        if m is not None and m[2] is not None and test(m[2]):
            hi = mid
        else:
            lo = mid
    return hi


def break_even(fam, claims):
    """{claim id: smallest-|d| flip in either direction, or None (no flip within +-RANGE)}; claims baseline-passing."""
    best = {}
    for sign in (1, -1):
        pending = {c["id"]: c for c in claims}
        k = 1
        prev = 0.0
        while pending and k * STEP <= RANGE + 1e-9:
            d = sign * k * STEP
            ev = Ev(fam["apply"](d))
            for cid in list(pending):
                m = ev.margin(pending[cid])
                if m is not None and m[2] is not None and m[2] < 0:
                    hi = bisect(fam, pending[cid], prev, d, lambda x: x < 0)
                    cur = best.get(cid)
                    if cur is None or abs(hi) < abs(cur):
                        best[cid] = hi
                    del pending[cid]
            prev = d
            k += 1
    return best


def solve_margin(fam, c, target):
    """Smallest |d| (either direction) giving margin >= target, bisected to RES; None if not within RANGE."""
    out = None
    for sign in (1, -1):
        prev, hit = 0.0, None
        k = 1
        while k * STEP <= RANGE + 1e-9:
            d = sign * k * STEP
            m = Ev(fam["apply"](d)).margin(c)
            if m is not None and m[2] is not None and m[2] >= target:
                hit = d
                break
            prev = d
            k += 1
        if hit is not None:
            hi = bisect(fam, c, prev, hit, lambda x: x >= target)
            if out is None or abs(hi) < abs(out):
                out = hi
    return out


def _be_job(pid):
    """break-even of one estimated input over its passing claims (runs in a worker process)"""
    return break_even(fam_scale(pid), [c for c in CALCULATED if pid in DEPS[c["id"]] and BASE_M[c["id"]][2] is not None and BASE_M[c["id"]][2] >= 0])


def _ne_job(a):
    """break-even of one non-estimated input for one claim (runs in a worker process)"""
    pid, cid = a
    v0 = N[pid]["value"]
    return break_even({"name": pid, "inputs": {pid}, "apply": lambda d: {pid: v0 * (1 + d)}}, [N[cid]]).get(cid)


# ------------------------------------------------------------------ run
def main():
    # 0. reproduction
    max_abs = max_rel = 0.0
    worst = None
    n_cmp = 0
    for c in CLAIMS:
        if is_stored(c) or not isnum(c.get("value")):
            continue
        try:
            v = BASE.claim(c)
        except Exception as e:
            print("baseline error", c["id"], e)
            continue
        n_cmp += 1
        a = abs(v - c["value"])
        r = a / abs(c["value"]) if c["value"] else a
        if a > max_abs:
            max_abs, worst = a, c["id"]
        max_rel = max(max_rel, r)
    max_mdiff = 0.0
    for c in CALCULATED:
        m = BASE_M[c["id"]]
        if m and m[2] is not None and isnum(c.get("margin")):
            max_mdiff = max(max_mdiff, abs(m[2] - c["margin"]))

    # 1. claim table
    def row(c):
        calc = not is_stored(c)
        m = (BASE_M[c["id"]][2] if calc else c.get("margin"))
        return {"id": c["id"], "title": c["title"], "unit": c.get("unit"), "value": c["value"], "op": c["limit"]["op"],
                "limit": c["limit"]["resolved"], "limit_ref": c["limit"].get("ref"), "margin": m, "kind": "calculated" if calc else "stored",
                "n_est_inputs": len(DEPS.get(c["id"], ())), "source": (N[c["calc"]]["inputs"].get("v") if not calc and c.get("calc") else None),
                "param_note": ((PRAW.get(N[c["calc"]]["inputs"].get("v"), {}).get("note") or "") if not calc and c.get("calc") else "")}
    rows = [row(c) for c in LIMITED]
    claim_by_id = {c["id"]: c for c in LIMITED}

    # 2. sweeps
    fams = {pid: fam_scale(pid) for pid in SWEPT}
    sweep_rows, flips = [], []
    for pid, fam in fams.items():
        dep_claims = [c for c in CALCULATED if pid in DEPS[c["id"]]]
        for d in SWEEP:
            res = eval_claims(fam, d, dep_claims)
            for c in dep_claims:
                if flipped(c, res):
                    flips.append({"input": pid, "change": d, "claim": c["id"], "margin_before": BASE_M[c["id"]][2],
                                  "margin_after": res[c["id"]][2], "value_after": res[c["id"]][0]})
        sweep_rows.append(pid)
    mass_fams = [fam_mass("P:mass.basic_cad_kg"), fam_mass("P:mass.growth_factor")]
    mass_rows = []
    for fam in mass_fams:
        pid = next(iter(fam["inputs"]))
        dep_claims = [c for c in CALCULATED if pid in DEPS[c["id"]]]
        for d in MASS_SWEEP:
            res = eval_claims(fam, d, dep_claims)
            fl = [c["id"] for c in dep_claims if flipped(c, res)]
            sc = fam["apply"](d)[pid]
            mass_rows.append({"family": fam["name"], "mass_change": d, "scale_on_input": sc / EST[pid]["value"] if pid in EST else sc / N[pid]["value"],
                              "mass_kg": MASS0 * (1 + d), "flips": fl})
    # break-even
    be = {}      # claim -> list of (family, d)
    be_by_input = {}
    pool = ProcessPoolExecutor(max_workers=min(8, max(1, (os.cpu_count() or 2) - 6)))      # leaves cores for the simulator
    for pid, r in zip(fams, pool.map(_be_job, list(fams))):
        be_by_input[pid] = r
        for cid, d in r.items():
            be.setdefault(cid, []).append((pid, d))
    mass_be = {}
    for fam in mass_fams:
        pid = next(iter(fam["inputs"]))
        dep_claims = [c for c in CALCULATED if pid in DEPS[c["id"]] and BASE_M[c["id"]][2] >= 0]
        mass_be[fam["name"]] = break_even(fam, dep_claims)
    # mass break-even per claim, converted: use basic_cad_kg family (mass change fraction)
    mass_be_claim = mass_be[mass_fams[0]["name"]]

    # 5. failing claims
    failing = [c for c in LIMITED if (c.get("margin") is not None and c["margin"] < 0)]
    fail_rows = []
    for c in failing:
        fr = {"id": c["id"], "value": c["value"], "limit": c["limit"]["resolved"], "op": c["limit"]["op"], "margin": c["margin"],
              "stored": is_stored(c), "need": []}
        lim = c["limit"]["resolved"]
        tv = lim * (1 - PASS2) if c["limit"]["op"] == "<=" else lim * (1 + PASS2)
        fr["target_value"] = tv
        fr["value_change_needed"] = tv / c["value"] - 1
        if not is_stored(c):
            for pid in sorted(DEPS[c["id"]]):
                if pid in EST:
                    fam = fams.get(pid) or fam_scale(pid)
                else:
                    continue
                d = solve_margin(fam, c, PASS2)
                if d is not None:
                    v0 = EST[pid]["value"]
                    fr["need"].append({"input": pid, "change": d, "from": v0, "to": v0 * (1 + d), "unit": EST[pid]["unit"]})
                else:
                    fr["need"].append({"input": pid, "change": None})
            # non-estimated inputs of the chain too (design values, constants), for the gap analysis
            for pid in sorted(DEPS[c["id"]]):
                if pid not in EST:
                    v0 = N[pid].get("value")
                    if isnum(v0) and v0 != 0:
                        fam = {"name": pid, "inputs": {pid}, "apply": (lambda p, v: (lambda d: {p: v * (1 + d)}))(pid, v0)}
                        d = solve_margin(fam, c, PASS2)
                        fr["need"].append({"input": pid, "change": d, "from": v0, "to": (v0 * (1 + d) if d is not None else None),
                                           "unit": N[pid].get("unit"), "not_estimated": True})
            fr["need"].sort(key=lambda x: (x["change"] is None, abs(x["change"] or 0)))
            if "P:mass.basic_cad_kg" in DEPS[c["id"]]:
                d = solve_margin(mass_fams[0], c, PASS2)
                fr["mass_change_needed"] = d
        fail_rows.append(fr)

    # break-even over the NON-estimated inputs, for calculated claims that no estimated input flips
    noest = {}
    for c in CALCULATED:
        if BASE_M[c["id"]][2] is None or BASE_M[c["id"]][2] < 0 or be.get(c["id"]) or BASE_M[c["id"]][2] > 0.06:
            continue
        pids = [pid for pid in sorted(DEPS[c["id"]]) if pid not in EST and isnum(N[pid].get("value")) and N[pid]["value"] != 0]
        lst = [(pid, d) for pid, d in zip(pids, pool.map(_ne_job, [(pid, c["id"]) for pid in pids])) if d is not None]
        noest[c["id"]] = sorted(lst, key=lambda x: abs(x[1]))

    pool.shutdown()

    # 3. thin claims
    drivers = {}
    for c in CALCULATED:
        lst = sorted(be.get(c["id"], []), key=lambda x: abs(x[1]))
        drivers[c["id"]] = lst
    thin = []
    for r in rows:
        if r["margin"] is None:
            continue
        zero = r["limit"] == 0
        if (not zero and round(r["margin"], 4) <= THIN) or (zero and r["margin"] < 0):
            thin.append(r)
    thin.sort(key=lambda r: r["margin"])

    # 4. dangerous inputs
    danger = []
    for pid, fam in fams.items():
        dep = [c for c in CALCULATED if pid in DEPS[c["id"]]]
        flip10 = sorted({f["claim"] for f in flips if f["input"] == pid})
        flip5 = sorted({f["claim"] for f in flips if f["input"] == pid and abs(f["change"]) <= 0.05})
        mind = min([abs(d) for r in [be_by_input[pid]] for d in r.values()], default=None)
        danger.append({"input": pid, "kind": EST[pid]["kind"], "value": EST[pid]["value"], "unit": EST[pid]["unit"],
                       "n_dependent_claims": len(dep), "flips_10": flip10, "flips_5": flip5, "min_breakeven": mind,
                       "note": EST[pid]["note"], "source": EST[pid]["source"]})
    danger.sort(key=lambda r: (-len(r["flips_10"]), -len(r["flips_5"]), r["min_breakeven"] if r["min_breakeven"] is not None else 9))
    for r in danger:
        r["settle"] = judge(r)

    # break-even table per claim
    be_rows = []
    for c in CALCULATED:
        b = BASE_M[c["id"]][2]
        if b is None or b < 0:
            continue
        lst = drivers[c["id"]]
        be_rows.append({"claim": c["id"], "margin": b, "n_inputs": len(DEPS[c["id"]]),
                        "breakeven": [{"input": p, "change": d} for p, d in lst[:3]],
                        "mass_breakeven": mass_be_claim.get(c["id"])})
    be_rows.sort(key=lambda r: abs(r["breakeven"][0]["change"]) if r["breakeven"] else 9)

    result = {
        "generated_by": "tools/sensitivity_a.py", "graph": "redesign/qp/A/proofs/out/graph.json",
        "reproduction": {"calculated_claims_compared": n_cmp, "max_abs_diff_value": max_abs, "worst_claim": worst,
                         "max_rel_diff_value": max_rel, "max_abs_diff_margin": max_mdiff},
        "counts": {"claims_with_numeric_limit": len(LIMITED), "calculated": len(CALCULATED), "stored": len(STORED),
                   "est_inputs_numeric": len(EST), "est_inputs_swept": len(SWEPT), "est_inputs_no_calculated_claim": len(UNUSED_EST),
                   "est_non_numeric_skipped": len(NONNUM_EST), "est_zero_skipped": len(ZERO_EST),
                   "claims_without_est_input": sum(1 for c in CALCULATED if not any(p in EST for p in DEPS[c["id"]]))},
        "claims": rows, "flips": flips, "mass_sweep": mass_rows, "breakeven": be_rows, "thin": thin, "danger": danger,
        "failing": fail_rows, "breakeven_non_estimated": {k: [{"input": p, "change": d} for p, d in v] for k, v in noest.items()}, "est_unused": UNUSED_EST, "est_non_numeric": NONNUM_EST, "est_zero": ZERO_EST,
        "settings": {"step": STEP, "range": RANGE, "resolution": RES, "sweep": SWEEP, "mass_sweep": MASS_SWEEP, "pass_margin": PASS2},
        "evaluation_errors": BASE.errors,
    }
    OUT_JSON.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    OUT_MD.write_text(report(result, claim_by_id, drivers, noest), encoding="utf-8")
    print(f"wrote {OUT_MD.relative_to(ROOT)} and {OUT_JSON.name}; max value diff {max_abs:.3g} ({worst}); "
          f"{len(flips)} flips in the +-5/10 % sweep")


# ------------------------------------------------------------------ judgement: vendor data sheet or bench test
# Labelled judgement (keyword rule on the note, then manual overrides below). "datasheet" = a vendor data sheet or a
# published data set could plausibly settle it before ordering; "bench" = only a test on the real part or aircraft.
MANUAL = {
    "P:prop.v_limit": "design setting of the Lua schedule (D-277): V_limit = 0.94 x 16.8 V; the APC rpm limit is a published vendor figure; the thrust it costs is bench (M1)",
    "P:prop.spin_cap": "design setting (A.param Q_M_SPIN_MAX), not a measurement: the APC rpm limit is a published vendor figure; the thrust it costs is bench (M1)",
    "P:prop.derate": "bench only (static thrust stand, M1): the vendor table is what the 0.93 is measured against",
    "P:mass.growth_factor": "weigh-in only (W-1 / T-A-WEIGH); component data sheet masses can narrow it but not settle it",
    "P:prop.hot_sag": "partly datasheet (pack internal resistance and C rating), final value bench (hot pack under load)",
    "P:prop.rp_ohm": "partly datasheet (pack internal resistance, if the vendor lists it), final value bench",
    "P:prop.rm_ohm": "datasheet for the winding (vendor page) plus wire lengths from CAD: settleable before ordering; lead resistance confirmed by a bench ohm reading",
    "P:sched.p_fly": "neither: flying-weather fraction, only history or a later flight log",
    "P:servo.stall_72_nm": "partly datasheet (vendor torque at 6.0 and 8.4 V; 8.0 V is interpolated), final value bench stall test at 8 V",
    "P:prop.esc_eff": "datasheet / vendor efficiency curve if published; otherwise bench",
    "P:prop.ctrl_margin": "design choice (control headroom), not measurable; set by the team",
    "P:mission.hold_s": "flight-procedure limit, settled by the flight-test card, not a part",
    "P:mission.goaround_s": "flight-test log only",
    "P:mission.climb_ms": "flight-test log only",
    "P:mission.back_gain_m": "simulation result, then the flight log",
    "P:yaw.cant_term_ref_nm": "bench only (TP yaw-authority test); hand estimate now",
    "P:servo.horn_mm": "drawing value (CAD): checkable on the printed part, no vendor sheet needed",
    "P:servo.arm_mm": "vendor drawing for the servo arm hole row not published; measure the arm on arrival",
    "P:servo.hinge_vd_nm": "calculation from aero hinge moment; settled by a hinge-moment bench or flight test",
}


def judge(r):
    pid = r["input"]
    if pid in MANUAL:
        return MANUAL[pid]
    t = (r["note"] or "").lower() + " " + pid.lower()
    bench_kw = ("bench", "tp-", "weigh", "measured on", "sitl", "sim", "fe ", "fea", "flutter", "pad", "damp", "friction", "stiffness",
                "bond", "layup", "cure", "print", "cad", "growth", "lift", "drag", "stall", "clmax")
    sheet_kw = ("data sheet", "datasheet", "vendor", "manufacturer", "catalog", "price", "listed", "spec")
    b = any(k in t for k in bench_kw)
    s = any(k in t for k in sheet_kw)
    if s and not b:
        return "datasheet (vendor figure may exist)"
    if b and not s:
        return "bench / test only"
    return "unclear: needs a person to decide"


# ------------------------------------------------------------------ report
def pct(x, d=1):
    return "-" if x is None else f"{x*100:+.{d}f} %"


def g4(x):
    return f"{x:.4g}" if isnum(x) else str(x)


def mfmt(R, cid, m):
    r = next((x for x in R["claims"] if x["id"] == cid), None)
    if r is not None and r["limit"] == 0:
        return f"{m:+.3g} abs"
    return pct(m)


def report(R, claim_by_id, drivers, noest):
    L = []
    a = L.append
    rep = R["reproduction"]
    cnt = R["counts"]
    a("# Concept A proof chain: sensitivity to the estimated inputs (T-139)")
    a("")
    a(f"Date: {_run_date()} (run date). Generated by `python -I tools/sensitivity_a.py` (read-only; reads `redesign/qp/A/proofs/out/graph.json` and `redesign/qp/A/params-A.json`, imports the calculation functions of `claims_a*.py` in memory, writes this file and its JSON only).")
    a("")
    import subprocess
    try:
        desc = subprocess.check_output(["git", "describe", "--always", "--dirty"], cwd=str(ROOT)).decode().strip()
    except Exception:
        desc = "unknown"
    a(f"Design state: {desc} (the working tree at run time; latest decision in redesign/params/CHANGE-LOG.md: {_last_decision()}; earlier reports are in git history, for example `git show 9014b330:docs/audits/2026-12-05-sensitivity.md`).")
    a("")
    a("## Verdict")
    a("")
    failing = R["failing"]
    a(f"- Baseline reproduced: {rep['calculated_claims_compared']} calculated claims re-evaluated from the stored parameters; max absolute difference in value {rep['max_abs_diff_value']:.3g} (rel. {rep['max_rel_diff_value']:.3g}), max difference in margin {rep['max_abs_diff_margin']:.3g}. The perturbed runs are therefore the same arithmetic as run_all.")
    a(f"- {cnt['claims_with_numeric_limit']} claims have a numeric limit: {cnt['calculated']} calculated (respond to inputs), {cnt['stored']} stored (sim / FE / report result, not recomputable here). {len(R['thin'])} claims have a margin under 5 % or fail.")
    a(f"- {cnt['est_inputs_swept']} of {cnt['est_inputs_numeric']} numeric estimated inputs feed a calculated claim and were swept at -10 / -5 / +5 / +10 %. {len(R['flips'])} (input, change, claim) combinations flip a passing claim to failing.")
    a("- Estimated inputs here means every parameter with est=True / status UNVERIFIED plus the numeric UNVERIFIED assumptions (CLmax, neutral point).")
    a("")
    a("## Method and its limits")
    a("")
    a("- One input at a time, all others at their stored value. Interactions (two inputs wrong together) are not tested; a real error budget is worse than any single row.")
    a(f"- Relative perturbation of the input value (multiplicative). Break-even is found by scanning in {R['settings']['step']*100:.1f} % steps to +-{R['settings']['range']*100:.0f} % then bisecting to {R['settings']['resolution']*100:.1f} %; a claim that does not flip within +-50 % is reported as no flip. Non-monotonic responses between scan points could be missed (none are expected for these closed-form claims).")
    a("- Linear-range caveat: the calculations are re-run, not linearised, so large changes are exact for the formulas; but the formulas themselves (for example a quasi-static stall model) are only valid near the design point, so a +-50 % change in a physical input is outside any model's validity and is shown only to rank inputs.")
    a("- Stored claims (read from a parameter whose source is a SITL, FE, CFD or report output) are held at their baseline value. Their margins are listed but they need the sim or FE to be re-run with the changed input to test. Calculated claims that read a stored claim use its baseline value.")
    a("- The size of a plausible error is not known per input; every input gets the same band (+-5 %, +-10 %). An input known to be good to 1 % (a vendor mass) is less dangerous than its rank suggests, and a bench-only unknown such as pad damping could be off by far more than 10 %.")
    a("- Parameters equal to 0, lists, strings and booleans are not perturbed. Integer-valued inputs (counts) are perturbed as real numbers, which is not physical for a count; rows for such inputs are indicative only.")
    a(f"- Not perturbed: {len(R['est_non_numeric'])} non-numeric est parameters, {len(R['est_zero'])} est parameters equal to 0, and {len(R['est_unused'])} numeric est inputs that feed no calculated claim (full list in the JSON).")
    a("")
    # section 1
    a("## 1. Claims with a numeric limit")
    a("")
    for kind in ("calculated", "stored"):
        sel = sorted([r for r in R["claims"] if r["kind"] == kind], key=lambda r: (r["margin"] is None, r["margin"]))
        if kind == "calculated":
            a(f"### 1a. Calculated claims ({len(sel)}): respond to the inputs")
        else:
            a("")
            a(f"### 1b. Stored claims ({len(sel)}): sim / FE / report results, need a re-run to test")
        a("")
        if kind == "calculated":
            a("| Claim | Value | Limit | Margin | Est. inputs (all inputs) |")
            a("|---|---|---|---|---|")
            for r in sel:
                mt = (pct(r["margin"]) if r["limit"] != 0 else f"{r['margin']:+.3g} abs")
                a(f"| {r['id']} | {g4(r['value'])} {r['unit'] if r['unit'] != '-' else ''} | {r['op']} {g4(r['limit'])} | {mt} | {sum(1 for p in DEPS[r['id']] if p in EST)} ({len(DEPS[r['id']])}) |")
        else:
            a("| Claim | Value | Limit | Margin | Parameter holding the result |")
            a("|---|---|---|---|---|")
            for r in sel:
                mt = (pct(r["margin"]) if r["limit"] != 0 else f"{r['margin']:+.3g} abs")
                a(f"| {r['id']} | {g4(r['value'])} {r['unit'] if r['unit'] != '-' else ''} | {r['op']} {g4(r['limit'])} | {mt} | {r['source'] or '-'} |")
    a("")
    a("Claims with a limit but a non-number value (for example `-`) are not judged by run_all either; they are not in these tables.")
    a("")
    # section 2
    a("## 2. One-at-a-time sweep")
    a("")
    a("### 2a. Predicted mass (CL-A-MASS-PRED) at +1, +2, +3, +5 %")
    a("")
    a("CL-A-MASS-PRED = basic_CAD x growth_factor / (1 - overrun_frac) (MASS-GATE s7; D-286). Two ways to move it, each scaled so the predicted mass changes by the stated amount (baseline "
      f"{MASS0:.4f} kg).")
    a("")
    a("| Lever | Mass change | Mass (kg) | Input scale | Claims that flip to fail |")
    a("|---|---|---|---|---|")
    for r in R["mass_sweep"]:
        a(f"| {r['family']} | {pct(r['mass_change'],0)} | {r['mass_kg']:.4f} | x{r['scale_on_input']:.4f} | {', '.join(r['flips']) or 'none'} |")
    a("")
    a("### 2b. Every flip in the +-5 / +-10 % sweep")
    a("")
    if R["flips"]:
        a("| Input | Change | Claim | Margin before | Margin after |")
        a("|---|---|---|---|---|")
        for f in sorted(R["flips"], key=lambda f: (f["input"], f["change"], f["claim"])):
            a(f"| {f['input']} | {pct(f['change'],0)} | {f['claim']} | {mfmt(R, f['claim'], f['margin_before'])} | {mfmt(R, f['claim'], f['margin_after'])} |")
    else:
        a("No flips.")
    a("")
    a("### 2c. Break-even: smallest single-input change that flips each passing calculated claim")
    a("")
    a("Smallest change of one estimated input (either direction) that turns the claim to fail; the next two inputs for context. 'Mass %' is the predicted-mass change (through basic CAD mass) that flips it.")
    a("")
    a("| Claim | Margin | Inputs (all) | Break-even input 1 | Input 2 | Input 3 | Mass % |")
    a("|---|---|---|---|---|---|---|")
    for r in R["breakeven"]:
        cells = [f"{b['input']} {pct(b['change'])}" for b in r["breakeven"]]
        cells += ["-"] * (3 - len(cells))
        mb = r["mass_breakeven"]
        mtxt = "-" if mb is None else pct(mb)
        mt = mfmt(R, r["claim"], r["margin"])
        a(f"| {r['claim']} | {mt} | {r['n_inputs']} | {cells[0]} | {cells[1]} | {cells[2]} | {mtxt} |")
    a("")
    a("A dash in the first input column means no single estimated input flips the claim within +-50 %.")
    a("")
    # section 3
    a("## 3. Thin claims (margin under 5 % or failing), ranked")
    a("")
    a("| # | Claim | Kind | Value | Limit | Margin | What drives it |")
    a("|---|---|---|---|---|---|---|")
    for i, r in enumerate(R["thin"], 1):
        if r["kind"] == "calculated":
            lst = drivers.get(r["id"], [])
            if lst:
                drv = "; ".join(f"{p} flips at {pct(d)}" for p, d in lst[:3])
            else:
                fr = next((f for f in R["failing"] if f["id"] == r["id"]), None)
                if fr and fr["need"]:
                    drv = "; ".join(f"{n['input']} {pct(n['change'])} for +2 %" for n in fr["need"][:3] if n["change"] is not None)
                elif noest.get(r["id"]):
                    drv = "no estimated input flips it; non-estimated inputs: " + "; ".join(f"{p} flips at {pct(d)}" for p, d in noest[r["id"]][:3])
                else:
                    drv = f"no estimated input flips it (+-50 %); depends on {len(DEPS[r['id']])} non-estimated inputs, none flips it within +-50 %"
        else:
            pn = (r.get("param_note") or "").replace("|", "/").replace(chr(10), " ")
            drv = f"stored result in {r['source'] or 'a stored parameter'} (re-run needed)" + (f": {pn[:170]}..." if pn else "")
        mt = pct(r["margin"]) if r["limit"] != 0 else f"{r['margin']:+.3g} abs"
        a(f"| {i} | {r['id']} | {r['kind']} | {g4(r['value'])} {r['unit'] if r['unit'] != '-' else ''} | {r['op']} {g4(r['limit'])} | {mt} | {drv} |")
    a("")
    # section 4
    a("## 4. Dangerous inputs, ranked")
    a("")
    a("Ranked by the number of distinct claims flipped within +-10 % (then within +-5 %, then smallest break-even). 'Settle before ordering' is a judgement (keyword rule on the gen_params note plus the author overrides in the script (MANUAL)), not a finding: datasheet = a vendor or published figure could plausibly fix it, bench = only a test on the real part or aircraft.")
    a("")
    a("| # | Input | Value | Claims flipped at +-10 % | Within +-5 % | Smallest break-even | Settle before ordering (judgement) | What would measure it (gen_params note) |")
    a("|---|---|---|---|---|---|---|---|")
    top = [r for r in R["danger"] if r["flips_10"]]
    for i, r in enumerate(top, 1):
        mb = pct(r["min_breakeven"]) if r["min_breakeven"] is not None else "-"
        note = (r["note"] or "").replace("|", "/").replace("\n", " ")
        if len(note) > 240:
            note = note[:237] + "..."
        a(f"| {i} | {r['input']} | {g4(r['value'])} {r['unit'] or ''} | {len(r['flips_10'])}: {', '.join(r['flips_10'])} | {len(r['flips_5'])} | {mb} | {r['settle']} | {note} |")
    if not top:
        a("| - | no input flips a claim within +-10 % | | | | | | |")
    others = [r for r in R["danger"] if not r["flips_10"]]
    a("")
    a(f"{len(others)} further swept inputs flip nothing within +-10 % (listed with their break-even in the JSON `danger` array).")
    a("")
    # section 5
    a("## 5. Claims that fail now: change needed to pass with 2 % margin")
    a("")
    for fr in R["failing"]:
        a(f"### {fr['id']} ({'stored' if fr['stored'] else 'calculated'})")
        a("")
        a(f"Now {g4(fr['value'])} against {fr['op']} {g4(fr['limit'])} (margin {pct(fr['margin'])}). A 2 % margin needs the value at {g4(fr['target_value'])}, a change of {pct(fr['value_change_needed'])} in the claim value itself.")
        a("")
        if fr["stored"]:
            a("Stored result: the inputs behind it cannot be recomputed here. It needs the sim or FE re-run; the required change in the result is the figure above.")
            pn = next((x.get("param_note") for x in R["claims"] if x["id"] == fr["id"]), "") or ""
            if pn:
                a("")
                a("What the stored value rests on (parameter note, abridged): " + pn.replace(chr(10), " ")[:900] + "...")
        else:
            if fr.get("mass_change_needed") is not None:
                a(f"In predicted mass alone: {pct(fr['mass_change_needed'])} (through basic CAD mass).")
                a("")
            a("| Input | Estimated? | Now | Needed | Change |")
            a("|---|---|---|---|---|")
            for n in fr["need"]:
                if n["change"] is None:
                    a(f"| {n['input']} | {'no' if n.get('not_estimated') else 'yes'} | - | not within +-50 % | - |")
                else:
                    a(f"| {n['input']} | {'no (design value or constant)' if n.get('not_estimated') else 'yes'} | {g4(n['from'])} {n['unit'] or ''} | {g4(n['to'])} | {pct(n['change'])} |")
        a("")
    a("## What the team must measure")
    a("")
    a("1. For each input in section 4 marked bench: the measurement named in its note, before the matching claim is relied on. Threshold: the break-even column.")
    a("2. For each stored claim in section 3: re-run the sim or FE once with the input moved by its plausible error; the stored margin does not move by itself.")
    a("3. The two failing claims (section 5): the smallest input change listed is the cheapest route to a pass; whether it is physically available is a design decision, not made here.")
    a("")
    a("Sources: `redesign/qp/A/proofs/out/graph.json`, `redesign/qp/A/params-A.json`, `redesign/qp/A/proofs/gen_params_a.py` (notes), `redesign/qp/A/proofs/claims_a*.py` (calculation functions).")
    a("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
