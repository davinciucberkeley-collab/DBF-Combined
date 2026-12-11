"""AM-101: rebuild the "CAD geometry" tree of a concept A snapshot branch in ONE commit so the DaVinci web tree lists it.
Run:  python -I tools/davinci_cad_rebuild_a.py <project id> <sha> <step dir> <viewer-data.json> <whole-lite.step> <out json>

Why: on concept-a-snapshot-fc08af93 (and 990bce6e) the tree endpoint's childrenCount of each CAD package equals only the
children added by the LAST commit that touched it (fins 4 / cage 10 / wing 24 = the 38 parts of the final resume pass;
avionics etc. 0; root 10 = the subsystem packages re-posted by that pass, so "Whole aircraft" is not counted). The web
tree expands by childrenCount, so earlier uploads are hidden. Fix: new object ids (salt "cadgeo-r10/"), every package,
the whole-aircraft STEP (first child) and all part STEPs uploaded, the old CAD objects deleted, then a single commit.
Token from .env, never printed; no agent prompt (REST only, $0 AI); main never written."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import davinci_import_a as A
import davinci_step_upload as U

SALT = "cadgeo-r10/"


def commit(msg, tries=10):
    for k in range(tries):
        c, o = A.call("commit", "POST", f"/projects/{A.PID}/branches/{A.BRANCH}/commits", {"message": msg})
        if c in (200, 201):
            return c
        time.sleep(30 + 15 * k)
    return c


def main():
    pid, sha, sd, vdp, whole, out = sys.argv[1:7]
    A.PID, A.SHA, A.BRANCH = pid, sha, "concept-a-snapshot-" + sha
    U.PID, U.BRANCH = A.PID, A.BRANCH
    A.KEY = A.load_key()
    assert A.KEY.startswith(("dav_ak_live_", "dav_ak_test_")), "no token"
    rec = {"usage_before": A.usage()}

    objs = U.tree()
    if not objs:
        print("tree unreadable"); return 1
    kids = {}
    for o in objs:
        kids.setdefault(o.get("parent"), []).append(o["id"])
    old_roots = [o["id"] for o in objs if o.get("name") == "CAD geometry" and o.get("type") == "package" and o["id"] != A.oid(SALT + "root")]
    old = []
    def walk(i):
        for c in kids.get(i, []):
            walk(c)
        old.append(i)
    for r in old_roots:
        walk(r)
    rec["old_objects"] = len(old)
    print("old CAD objects", len(old))

    parts = json.load(open(vdp, encoding="utf-8"))["parts"]
    sub_of = {p["id"]: p["subsystem"] for p in parts}
    files = sorted(f[:-5] for f in os.listdir(sd) if f.endswith(".step"))
    missing_sub = [f for f in files if f not in sub_of]
    if missing_sub:
        print("no subsystem for", missing_sub); return 1
    subs = sorted({sub_of[f] for f in files})
    ROOT = A.oid(SALT + "root")
    W = A.oid(SALT + "whole")
    SP = {s: A.oid(SALT + "sub/" + s) for s in subs}
    pk = {ROOT: dict(type="package", parent=A.MODEL, name="CAD geometry",
                     documentation=f"STEP geometry of every CAD part with geometry in concept-a.glb at {sha} (aircraft frame, mm), plus the whole aircraft as one lite STEP. Faceted B-rep from tools/mesh_to_step.py (an approximation of the parametric parts). Rebuilt in one commit (tools/davinci_cad_rebuild_a.py) so the web tree lists every child."),
          W: dict(type="package", parent=ROOT, name="Whole aircraft (one STEP, 129 parts)",
                  documentation=f"All 129 part meshes of concept-a.glb at {sha} merged and decimated (tools/blender_decimate_whole.py, ratio 0.25, parts > 400 polys) into one faceted STEP (tools/mesh_to_step.py). Lite version: renders in the web app.")}
    for s in subs:
        pk[SP[s]] = dict(type="package", parent=ROOT, name=f"{s} geometry ({sum(1 for f in files if sub_of[f] == s)} parts)")
    res = A.post("pkgs", pk)
    if any(c != 201 for c, _ in res):
        print("package post failed"); return 1

    have = {(o.get("parent"), o.get("name")) for o in U.tree() if o.get("type") == "geometry"}
    jobs = [(W, "concept-a-whole-lite", "Concept A whole aircraft (lite)", "concept-a-whole-lite.step", whole)]
    jobs += [(SP[sub_of[f]], f, f, f + ".step", os.path.join(sd, f + ".step")) for f in files]
    rec["uploads"] = {}
    sid, t0, fails = None, 0, 0
    try:
        for i, (par, key, name, fname, path) in enumerate(jobs):
            if (par, name) in have or (par == W and (W, "concept-a-whole-lite") in have):
                continue
            if sid is None or time.time() - t0 > 1800:
                if sid:
                    A.call("close_session", "DELETE", f"/projects/{A.PID}/sessions/{sid}")
                sid, base, grant = U.open_session(); t0 = time.time()
            data = open(path, "rb").read()
            code, resp = U.upload_step(base + par, grant, name, fname, data)
            if code != 200:
                A.call("close_session", "DELETE", f"/projects/{A.PID}/sessions/{sid}")
                time.sleep(20)
                sid, base, grant = U.open_session(); t0 = time.time()
                code, resp = U.upload_step(base + par, grant, name, fname, data)
            rec["uploads"][key] = {"http": code, "bytes": len(data)}
            if code != 200:
                fails += 1
                print("FAIL", key, code, json.dumps(resp)[:200])
                if fails >= 3:
                    print("three failures: stop before delete / commit"); break
            elif i % 10 == 0:
                print("uploaded", i + 1, "/", len(jobs), flush=True)
    finally:
        if sid:
            A.call("close_session", "DELETE", f"/projects/{A.PID}/sessions/{sid}")
    if fails >= 3:
        json.dump(rec, open(out, "w", encoding="utf-8"), indent=1); return 1

    newgeo = []
    for attempt in range(3):   # an upload can return 200 and still not land (WNG-002, run 2): re-upload what the tree lacks
        time.sleep(10)
        new_tree = U.tree()
        if not new_tree:       # tree unreadable (503): never treat that as "nothing uploaded"
            time.sleep(60); continue
        newgeo = [o for o in new_tree if o.get("type") == "geometry" and o.get("parent") in set(SP.values()) | {W}]
        got = {(o.get("parent"), o.get("name")) for o in newgeo}
        lack = [j for j in jobs if (j[0], j[2]) not in got and not (j[0] == W and any(p == W for p, _ in got))]
        print("new geometries", len(newgeo), "of", len(jobs), "lacking", [j[1] for j in lack])
        if not lack:
            break
        try:
            sid, base, grant = U.open_session()
        except Exception as ex:
            print("open_session failed", type(ex).__name__); time.sleep(60); continue
        try:
            for par, key, name, fname, path in lack:
                code, _ = U.upload_step(base + par, grant, name, fname, open(path, "rb").read())
                print("re-upload", key, code)
        finally:
            A.call("close_session", "DELETE", f"/projects/{A.PID}/sessions/{sid}")
    if len(newgeo) < len(jobs):
        json.dump(rec, open(out, "w", encoding="utf-8"), indent=1); return 1

    dfail = []
    for i in old:
        c, _ = A.call("delete_old", "DELETE", f"/projects/{A.PID}/objects/{i}?branch={A.BRANCH}")
        if c not in (200, 204):
            dfail.append((i, c))
    rec["delete_failures"] = dfail
    print("old deleted", len(old) - len(dfail), "failed", len(dfail))

    rec["commit"] = commit(f"Concept A CAD geometry at {sha} rebuilt in one commit (whole aircraft + 129 parts), Claude via API")
    print("commit HTTP", rec["commit"])

    objs = U.tree()
    from collections import Counter
    cnt = Counter(o.get("parent") for o in objs)
    rec["root"], rec["whole"], rec["subs"] = ROOT, W, SP
    rec["count_check"] = [(o.get("name"), o.get("childrenCount"), cnt.get(o["id"], 0)) for o in objs
                          if o.get("type") == "package" and (o.get("childrenCount") or 0) != cnt.get(o["id"], 0)]
    rec["cad_roots"] = [(o["id"], o.get("childrenCount")) for o in objs if o.get("name") == "CAD geometry"]
    rec["geometries"] = sum(1 for o in objs if o.get("type") == "geometry")
    print("CAD roots", rec["cad_roots"], "geometries", rec["geometries"])
    print("packages with wrong childrenCount", rec["count_check"])
    rec["usage_after"] = A.usage()
    json.dump(rec, open(out, "w", encoding="utf-8"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
