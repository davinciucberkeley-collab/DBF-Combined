"""AM-080: upload the concept A geometry to a DaVinci project branch and commit it (replaces the 2026-11-24 scratch wrappers).
Run:  python -I tools/davinci_geometry_a.py <project id> <sha> <step dir> <viewer-data.json> <whole-lite.step> <out json>
1. every <part id>.step in <step dir> -> package "CAD geometry" / one sub-package per subsystem (davinci_step_upload.main);
2. the lite whole-aircraft STEP -> "CAD geometry" / "Whole aircraft (one STEP, 129 parts)";
3. one branch commit. Branch: concept-a-snapshot-<sha> (made by davinci_import_a.py first). Token from .env, never printed;
no agent prompt; main never written."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import davinci_import_a as A
import davinci_step_upload as U


def main():
    pid, sha, sd, vdp, whole, out = sys.argv[1:7]
    A.PID, A.SHA, A.BRANCH = pid, sha, "concept-a-snapshot-" + sha
    U.PID, U.BRANCH = A.PID, A.BRANCH
    os.environ["GEO_SHA"] = sha
    sys.argv = [sys.argv[0], sd, vdp, out + ".parts.json"]
    rc = U.main()
    if rc:
        return rc
    rec = {"parts": json.load(open(out + ".parts.json", encoding="utf-8"))}
    if whole == "-":      # resume run: whole-aircraft STEP already uploaded
        c, o = A.call("commit", "POST", f"/projects/{A.PID}/branches/{A.BRANCH}/commits", {"message": f"Concept A part geometry at {sha} (resume), Claude via API"})
        rec["commit"] = {"http": c}; rec["usage_after"] = A.usage()
        json.dump(rec, open(out, "w", encoding="utf-8"), indent=1); print("commit HTTP", c)
        return 0
    W = A.oid("cadgeo/whole")
    A.post("pkg_whole", {W: dict(type="package", parent=A.oid("cadgeo/root"), name="Whole aircraft (one STEP, 129 parts)",
                                 documentation=f"All 129 part meshes of concept-a.glb at {sha} merged and decimated (tools/blender_decimate_whole.py, ratio 0.25, parts > 400 polys) into one faceted STEP (tools/mesh_to_step.py). Lite version: renders in the web app.")})
    sid, base, grant = U.open_session()
    try:
        data = open(whole, "rb").read()
        code, resp = U.upload_step(base + W, grant, "Concept A whole aircraft (lite)", "concept-a-whole-lite.step", data)
        rec["whole_lite"] = {"http": code, "bytes": len(data)}
        print("whole lite HTTP", code)
    finally:
        A.call("close_session", "DELETE", f"/projects/{A.PID}/sessions/{sid}")
    c, o = A.call("commit", "POST", f"/projects/{A.PID}/branches/{A.BRANCH}/commits",
                  {"message": f"Concept A geometry at {sha} (129 part STEPs + lite whole aircraft), Claude via API"})
    rec["commit"] = {"http": c}
    rec["usage_after"] = A.usage()
    json.dump(rec, open(out, "w", encoding="utf-8"), indent=1)
    print("commit HTTP", c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
