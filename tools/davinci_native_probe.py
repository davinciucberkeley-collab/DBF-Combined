"""T-124 phase 1: can DaVinci geometry be authored natively as code (no STEP upload)?
Run:  python -I tools/davinci_native_probe.py [--phase read|compile|build|all] [--rounds r1,r2,...] [--out <json>]
- read:    GET one uploaded part geometry (CGE-001) and the whole-aircraft geometry on the latest concept-a-snapshot branch.
- compile: POST candidate code geometries (package "Native geometry probe (T-124)") on the scratch branch, commit once,
           compile each with the direct tool Geometries/CompileGeometry and, if it compiles, MeasureModel volume and bbox.
- build:   data-plane POST /api/v1/hardware/build (route from @celedon/davinci-sdk 0.2.0 session.buildCad) with
           `source` (preview, no object stored) and includeMassProperties, to iterate the DSL without new objects.
Scratch branch only (native-probe-2026-12-04, made from main by this script if absent); main and snapshot branches are
read, never written. Token from .env via davinci_import_a.load_key (never printed); grants never printed. No agent
message route is called (invokeTool runs a tool directly, documented as no LLM charge). Stops after 3 consecutive 5xx
on the same call. Object ids are uuid5 of "native-probe/<round>/<key>", so a rerun re-posts the same keys.
"""
import argparse, json, os, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import davinci_import_a as A

PID = "bbb1b6e0-63d1-4a95-8e6d-0e300beed2c9"          # "Concept A" project (DAVINCI.md l.12)
SNAP = "concept-a-current"          # copy of concept-a-snapshot-fc08af93, same commit (T-180, 2026-12-09)
_OLD_SNAP = "concept-a-snapshot-fc08af93"                    # latest snapshot branch (branch list 2026-12-04)
BR = "concept-a-materials"   # copy of native-probe-2026-12-04 after its commit (T-180, 2026-12-09); same object ids
EXISTING = {"CGE-001": "948cd448-26b8-4c74-b69d-98e9e61fb2b0", "whole-lite": "e137e088-e905-4197-acae-58cd7c177378"}
OUT = os.path.join(A.ROOT, "docs", "integration", "davinci-native-probe.json")

X = '{ operation: "new", direction: "forward" }'
RECT = '  const r = rect(10, 20);\n}\nconst base = new Extrude(s, 30, ' + X + ');\n'
# Every candidate tried, in the order run on 2026-12-04 (results in the doc, section 3).
ROUNDS = {
    "r1": {"box_lower": "const base = box(10, 20, 30);\n", "Box_upper": "const base = Box(10, 20, 30);\n",
           "new_Box": "const base = new Box(10, 20, 30);\n",
           "cq_workplane": 'const base = new Workplane("XY").box(10, 20, 30);\n',
           "replicad_makeBaseBox": "const base = makeBaseBox(10, 20, 30);\n", "cube": "const base = cube(10, 20, 30);\n"},
    "r2": {"A": "sketch s(XY) {\n  rect(10, 20);\n}\nconst base = new Extrude(s, 30);\n",
           "B": 'sketch s("XY") {\n  rectangle(10, 20);\n}\nconst base = new Extrude(s, 30);\n',
           "C": "sketch s(XY) {\n  new Rectangle(10, 20);\n}\nconst base = new Extrude(s, { distance: 30 });\n",
           "D": "const base = new Extrude();\n"},
    "r3": {"A": "sketch s(XY) {\n  const r = rect(10, 20);\n}\nconst base = new Extrude(s, 30, {});\n",
           "B": "sketch s(XY) {\n  const r = rectangle(10, 20);\n}\nconst base = new Extrude(s.r, 30, {});\n",
           "C": "sketch s(XY) {\n  const r = foo(10, 20);\n}\nconst base = new Extrude(s, 30, {});\n",
           "D": 'sketch s(XY) {\n  const c = circle(5);\n}\nconst base = new Extrude(s, 30, { operation: "new" });\n'},
    "r4": {k: f"sketch s({p}) {{\n  const r = rect(10, 20);\n}}\nconst base = new Extrude(s, 30, {{}});\n"
           for k, p in (("str", '"XY"'), ("Top", "Top"), ("planeXY", "Plane.XY"), ("XYPlane", "XYPlane"), ("lower", "xy"))},
    "r5": {"rect": 'sketch s("XY") {\n  const r = rect(10, 20);\n}\nconst base = new Extrude(s, 30, { operation: "new" });\n',
           "circle": 'sketch s("XY") {\n  const c = circle(5);\n}\nconst base = new Extrude(s, 30, { operation: "new" });\n'},
    "r6": {"rect": 'sketch s("XY") {\n' + RECT,
           "circle": 'sketch s("XY") {\n  const c = circle(5);\n}\nconst base = new Extrude(s, 30, ' + X + ');\n'},
    "r7": {"planecall": 'sketch s(plane("XY")) {\n' + RECT, "newPlane": 'const p = new Plane("XY");\nsketch s(p) {\n' + RECT,
           "planecallconst": 'const p = plane("XY");\nsketch s(p) {\n' + RECT, "world": "sketch s(world.XY) {\n" + RECT,
           "origin": "sketch s(origin.XY) {\n" + RECT},
}
# Preview-build candidates (no object stored): sketch plane spellings still unknown after r7.
BUILD = {k: f"sketch s({p}) {{\n" + RECT for k, p in (
    ("XY_const", "XY_PLANE"), ("planes_XY", "planes.XY"), ("Planes_XY", "Planes.XY"), ("Front", "Front"),
    ("ref_XY", 'ref("XY")'), ("top_lower", "top"), ("Origin_XY", "Origin.XY"), ("XYplane_lower", "xyPlane"))}

FIVE = {}


def call(name, method, path, body=None):
    for _ in range(3):
        c, o = A.call(name, method, path, body)
        if c < 500:
            FIVE.pop(name, None)
            return c, o
        FIVE[name] = FIVE.get(name, 0) + 1
        time.sleep(3)
    raise SystemExit(f"stop: 3 consecutive 5xx on {name}")


def session():
    c, s = call("open_session", "POST", f"/projects/{PID}/sessions", {"branch": BR, "ttlSeconds": 900})
    return s


def text(o):
    return (o.get("content") or {}).get("text") if isinstance(o, dict) and o.get("content") else json.dumps(o)


def phase_read(rec):
    rec["read"] = {}
    for nm, i in EXISTING.items():
        c, o = call("get " + nm, "GET", f"/projects/{PID}/objects/{i}?branch={SNAP}")
        ob = o.get("object", o)
        md = ob.get("metadata") or {}
        imp = dict(md.get("importedShape") or {})
        if "anchors" in imp:
            imp["anchors"] = f"<list of {len(imp['anchors'])} face anchors>"
        rec["read"][nm] = dict({k: v for k, v in ob.items() if k != "metadata"}, metadata=dict(md, importedShape=imp), http=c)


def phase_compile(rec, rounds):
    c, bl = call("branches", "GET", f"/projects/{PID}/branches")
    if BR not in [b["name"] for b in bl.get("branches", [])]:
        call("create_branch", "POST", f"/projects/{PID}/branches", {"name": BR, "sourceBranch": "main"})
    A.PID, A.BRANCH = PID, BR
    pk = A.oid("native-probe/pkg")
    A.post("pkg", {pk: dict(type="package", parent=A.MODEL, name="Native geometry probe (T-124)",
                            documentation="Scratch: code geometry probes, Claude via API. Not design data.")})
    ids = {}
    for r in rounds:
        objs = {}
        for k, code in ROUNDS[r].items():
            i = A.oid(f"native-probe/{r}/{k}")
            ids[(r, k)] = i
            objs[i] = dict(type="geometry", parent=pk, name=f"probe {r} {k}", kind="code", data=code)
        A.post("geo " + r, objs)
    c, o = call("commit", "POST", f"/projects/{PID}/branches/{BR}/commits", {"message": "T-124 native geometry probes, Claude via API"})
    rec["commit"] = {"http": c, "hash": (o.get("commit") or {}).get("hash")}
    s = session()
    sid = s.get("sessionId") or s.get("id")
    inv = lambda t, p: call(t, "POST", f"/projects/{PID}/sessions/{sid}/tools/invoke", {"toolbox": "Geometries", "tool": t, "params": p})
    rec["compile"] = []
    try:
        for (r, k), i in ids.items():
            c, o = inv("CompileGeometry", {"geometryId": i})
            row = {"round": r, "key": k, "id": i, "code": ROUNDS[r][k], "http": c, "result": text(o)}
            if "failed to compile" not in row["result"]:
                for m in ("volume", "bounding-box"):
                    row[m] = text(inv("MeasureModel", {"modelId": i, "measurement": m})[1])
            rec["compile"].append(row)
    finally:
        call("close_session", "DELETE", f"/projects/{PID}/sessions/{sid}")


def phase_build(rec, cands=None):
    cands = cands or BUILD
    s = session()
    sid = s.get("sessionId") or s.get("id")
    dp = s.get("dataPlane") or {}
    url = dp["url"].rstrip("/") + "/api/v1/hardware/build"
    gid = A.oid("native-probe/r6/rect")         # an existing code geometry on the branch; `source` overrides its code
    rec.setdefault("build", [])
    try:
        for k, src in cands.items():
            body = {"objectId": gid, "source": src, "preview": True, "includeMassProperties": True}
            if dp.get("projectKey"):
                body["projectId"] = dp["projectKey"]
            if dp.get("ownerId"):
                body["ownerLicenseKey"] = dp["ownerId"]
            req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers={
                "Authorization": "Bearer " + dp["token"], "Content-Type": "application/json", "Accept": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    c, out = r.status, r.read().decode()
            except urllib.error.HTTPError as e:
                c, out = e.code, e.read().decode(errors="replace")
            print(f"build {k:<14} HTTP {c} {out[:400]}")
            rec["build"].append({"key": k, "code": src, "http": c, "result": out[:4000]})
            # A compile error comes back as HTTP 500 CAD_COMPILE_FAILED with the compiler message: that is a result,
            # not a server fault, so only other 5xx count toward the 3-in-a-row stop.
            rec["build"][-1]["server_fault"] = c >= 500 and "CAD_COMPILE_FAILED" not in out
            if len(rec["build"]) >= 3 and all(x.get("server_fault") for x in rec["build"][-3:]):
                print("stop: 3 consecutive 5xx on build")
                break
    finally:
        call("close_session", "DELETE", f"/projects/{PID}/sessions/{sid}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="all", choices=["read", "compile", "build", "all"])
    ap.add_argument("--rounds", default=",".join(ROUNDS))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--build-file", help="JSON {key: source} to preview-build instead of BUILD")
    a = ap.parse_args()
    A.KEY = A.load_key()
    if not A.KEY.startswith(("dav_ak_live_", "dav_ak_test_")):
        print("no token")
        return 2
    rec = json.load(open(a.out, encoding="utf-8")) if os.path.exists(a.out) else {}
    rec.update({"project": PID, "snapshot_branch": SNAP, "scratch_branch": BR, "run_at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    if a.phase in ("read", "all"):
        phase_read(rec)
    if a.phase in ("compile", "all"):
        phase_compile(rec, [r for r in a.rounds.split(",") if r])
    if a.phase in ("build", "all"):
        phase_build(rec, json.load(open(a.build_file, encoding="utf-8")) if a.build_file else None)
    rec["log"] = A.LOG
    json.dump(rec, open(a.out, "w", encoding="utf-8"), indent=1)
    print("record", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
