"""AM-099 run 9: replace the verification objects whose equations changed (no object-update endpoint on DaVinci: delete, then post again).
New ids (davinci_verify_a.REV, key + "#r9"); the superseded objects are deleted after the commit. Targets: every object of a claim whose unit is in davinci_verify_a.RAW_UNITS, and the CALC-A-VIB-LOW-LIMIT output and claim objects.
Run:  python -I tools/davinci_verify_patch.py --branch concept-a-snapshot-<sha>   then  davinci_verify_a.py --branch ... --verify-only
Token from the environment / git-ignored .env, never printed; no agent message; main never written."""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import davinci_verify_a as V


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--branch", required=True); a = ap.parse_args()
    if not V.BRANCH_RE.match(a.branch) or a.branch == "main":
        return 2
    V.BR = a.branch
    g = json.load(open(V.GRAPH, encoding="utf-8")); p = json.load(open(V.PARAMS, encoding="utf-8"))
    nodes = g.get("nodes", g); nodes = nodes if isinstance(nodes, list) else list(nodes.values())
    raw = {n["id"] for n in nodes if n.get("unit") in V.RAW_UNITS}
    keys = raw | {"CL-A-VIB-LOW-LIMIT", "CALC-A-VIB-LOW-LIMIT"}
    phases, meta = V.build(p, g, 0)
    tgt = [(ph, x) for ph, items in phases for x in items if x["name"].split(" ")[0].split(".")[0] in keys]
    print("claims with raw units:", sorted(raw)); print("objects to replace:", len(tgt), sorted({x["name"] for _, x in tgt}))
    V.KEY = V.load_key()
    created, failed = {}, []
    for ph in dict.fromkeys(ph for ph, _ in tgt):
        V.post_phase(ph, [x for q, x in tgt if q == ph], created, failed)
    c, _o = V.call("commit", "POST", f"/projects/{V.PID}/branches/{V.BR}/commits", {"message": "AM-099 run 9: verification equations with plain-number units, Claude via API"})
    for t in range(3):
        if c == 201:
            break
        V.time.sleep(30)
        c, _o = V.call("commit", "POST", f"/projects/{V.PID}/branches/{V.BR}/commits", {"message": "AM-099 run 9 (retry), Claude via API"})
    print("posted", len(created), "failed", failed, "commit", c)
    # the superseded objects (ids without the #r9 suffix): delete, then commit
    for kind, key in [(k, cid) for cid in V.REV for k in ("CLV", "CLL", "CON", "MRG", "C")]:
        old = str(V.uuid.uuid5(V.NS, kind + "/" + key))
        if V.read(old):
            print("delete old", kind, key, V.call("del", "DELETE", f"/projects/{V.PID}/objects/{old}?branch={V.BR}", quiet=True)[0])
    for t in range(4):
        c2, _o = V.call("commit", "POST", f"/projects/{V.PID}/branches/{V.BR}/commits", {"message": "AM-099 run 9: superseded verification objects removed, Claude via API"})
        if c2 == 201:
            break
        V.time.sleep(30)
    return 0 if not failed and c == 201 else 1


if __name__ == "__main__":
    sys.exit(main())
