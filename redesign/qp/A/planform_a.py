"""Planform of concept A read from the CAD (D-278, T-143c): one small shared helper, so no script types 0.22 m2 / 0.90 m / 0.45 m.

    from planform_a import B, C, S, SEMI, S_OLD_RECT
    B, C   span and chord (m)        = cad/amodel/common.py B (env A_SPAN, default 0.95), C
    S      drawn planform area (m2)  = common.wing_area_drawn() (core to the hinge + elevons + fixed trailing-edge strips)
    SEMI   B / 2 (m)
    S_OLD_RECT  the old typed S, the B x C rectangle (m2), for comparison text only

Two paths (T-145, stage B; the SITL venv has no numpy and the CAD import chain needs it):
  1. numpy available (CAD environment): imports cad/amodel/common.py (about 4 s) and uses it directly; A_SPAN=1.00 gives the comparison case.
  2. no numpy (SITL venv): reads sitl/planform_a.json, written FROM the CAD by `python redesign/qp/A/planform_a.py --write`
     (also called at the end of sitl/cad_mass.py, i.e. the cad_mass target). The file holds one entry per span (B, C, S) and the sha256 of
     cad/amodel/common.py; a missing file, a missing span entry (A_SPAN) or a common.py that changed since it was written is a hard error that
     says how to regenerate. No second typed copy of B, C or S exists: both paths take the numbers from common.py.
Standalone run prints the values.
"""
import contextlib
import hashlib
import io
import json
import os
import sys

_QPA = os.path.dirname(os.path.abspath(__file__))
_COMMON = os.path.join(_QPA, "cad", "amodel", "common.py")
_JSON = os.path.join(_QPA, "sitl", "planform_a.json")
_c = None
try:
    import numpy  # noqa: F401  (only to decide the path; the CAD import chain needs it)
    _HAVE_NUMPY = True
except ImportError:
    _HAVE_NUMPY = False


def _sha():
    return hashlib.sha256(open(_COMMON, "rb").read()).hexdigest()


def _from_cad():
    global _c
    if os.path.join(_QPA, "cad") not in sys.path:
        sys.path.insert(0, os.path.join(_QPA, "cad"))
    with contextlib.redirect_stdout(io.StringIO()):
        from amodel import common as c
    _c = c
    return float(c.B), float(c.C), float(c.wing_area_drawn())


def write_json():
    """Write/refresh the entry for the current span (A_SPAN) in sitl/planform_a.json. Needs numpy (CAD import)."""
    b, c, s = _from_cad()
    d = {}
    if os.path.exists(_JSON):
        d = json.load(open(_JSON))
    if d.get("common_py_sha256") != _sha():
        d = {}                                        # common.py changed: drop all older span entries
    d["common_py_sha256"] = _sha()
    d.setdefault("spans", {})["%.4f" % b] = dict(B=b, C=c, S=s)
    d["note"] = "generated from cad/amodel/common.py (B, C, wing_area_drawn()) by planform_a.py --write; do not edit"
    json.dump(d, open(_JSON, "w"), indent=1)
    return d


def _from_json():
    fix = "run `python redesign/qp/A/planform_a.py --write` in an environment with numpy (A_SPAN=<span> for a non-default span)"
    if not os.path.exists(_JSON):
        raise RuntimeError("planform_a: numpy is missing and %s does not exist; %s" % (_JSON, fix))
    d = json.load(open(_JSON))
    if d.get("common_py_sha256") != _sha():
        raise RuntimeError("planform_a: %s is stale (cad/amodel/common.py changed since it was written); %s" % (_JSON, fix))
    sp = os.environ.get("A_SPAN")
    if sp is None:
        # default span = the default in common.py is not importable here: take the entry written without A_SPAN (flagged 'default')
        k = d.get("default")
        if k is None or k not in d["spans"]:
            raise RuntimeError("planform_a: %s has no default-span entry; %s" % (_JSON, fix))
    else:
        k = "%.4f" % float(sp)
        if k not in d["spans"]:
            raise RuntimeError("planform_a: A_SPAN=%s has no entry in %s (have %s); %s" % (sp, _JSON, sorted(d["spans"]), fix))
    e = d["spans"][k]
    return e["B"], e["C"], e["S"]


if _HAVE_NUMPY:
    B, C, S = _from_cad()
else:
    B, C, S = _from_json()
SEMI = B / 2.0
S_OLD_RECT = B * C

if __name__ == "__main__":
    if "--write" in sys.argv:
        d = write_json()
        if os.environ.get("A_SPAN") is None:
            d["default"] = "%.4f" % B
            json.dump(d, open(_JSON, "w"), indent=1)
        print("wrote", _JSON, sorted(d["spans"]), "default", d.get("default"))
    print("B %.4f m  C %.4f m  S drawn %.5f m2  B x C %.5f m2  semispan %.4f m" % (B, C, S, S_OLD_RECT, SEMI))
