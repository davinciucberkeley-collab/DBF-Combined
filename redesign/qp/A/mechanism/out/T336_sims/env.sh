# T-336 common settings for the simulator runs (sourced by the run scripts). Mass and CG of the flying aircraft:
#   from sitl/cad_mass.json (mass = basic x growth 1.1174 / (1 - overrun 0.032), params-A.json mass; CG = flying block; CGF = pack at the forward stop); a value set beforehand wins. Trials 1 to 4 flew 1.9788 kg, 27.53 mm.
_p(){ pwd -W 2>/dev/null || pwd; }      # Git Bash: C:/... instead of /c/..., the form Windows programs read
_A=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && _p)
read -r _M _CG _CGF < <(python -I -c "
import json; c=json.load(open('$_A/sitl/cad_mass.json')); m=json.load(open('$_A/params-A.json',encoding='utf-8'))['mass']
print('%.4f %.2f %.2f' % (c['mass_basic_kg']*m['growth_factor']['value']/(1-m['overrun_frac']['value']), c['flying']['cg_x_m']*1e3, c['cg_x_m']*1e3))" | tr -d '\r')
export M=${M:-$_M} CG=${CG:-$_CG} CGF=${CGF:-$_CGF}
cd "$_A/sitl"
export SCR=${SCR:-$(cd ~ && _p)/tools/ardupilot-sitl} A_MOTOR=x2216 NOTCH1=1
case "$_A$SCR" in *" "*) echo "no spaces allowed in the folder of the clone or of the simulator: $_A | $SCR" >&2; exit 2;; esac
unset A_AERO A_DRAG PYTHONPATH
PY=$SCR/venv/Scripts/python.exe      # SCR: folder of the simulator, sitl/TOOLCHAIN.md; a value set beforehand wins
# The SITL venv has no numpy. While sitl/planform_a.json matches the CAD nothing more is needed; when the CAD has changed since, planform_a.py needs numpy to read the CAD itself:
#   python -m pip install --no-deps --only-binary=:all: --target <folder> numpy   (system Python 3.14, the version of the venv); set NPDIR to that folder. This is what the old "npdir" held.
NPDIR=${NPDIR:-$SCR/npdir}
(cd .. && $PY -c "import sys; sys.path.insert(0,'.'); import planform_a" 2>/dev/null) || export PYTHONPATH=$NPDIR
LOG=${LOG:-../mechanism/out/T336_sims/sitl_t336.log}
# I0=4 in the environment moves a batch to instances 4 to 7, beside another batch on 0 to 3
# f <tag> <instance 0-3> <run_fwd.py arguments>: one forward-flight run in the background; h: one hover run (run_case.py)
plan(){ if [ -n "$PLAN" ]; then echo "$1" >> "$PLAN"; fi; }                  # PLAN=<file>: every flight writes its name before it starts; final_t353.py reads the list (review T-355 M2)
done_ok(){ [ -n "$RESUME" ] && grep -q "^$1 exit 0 " "$LOG" 2>/dev/null; }   # RESUME=1: skip a run that this log already lists as finished
f(){ tag=$1; inst=$(( $2 + ${I0:-0} )); shift 2; plan $tag; done_ok $tag && return 0; ( s=$(date +%s); timeout 1500 $PY run_fwd.py $tag inst=$inst speedup=8 mass=$M cg=$CG "$@" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
h(){ tag=$1; inst=$(( $2 + ${I0:-0} )); shift 2; plan $tag; done_ok $tag && return 0; ( s=$(date +%s); timeout 900 $PY run_case.py $tag inst=$inst hold=45 arm=1.2 cant=17 mass=$M cg=$CG x2216_hover=1 vrest=14.92 "$@" > runs/$tag.out 2>&1; echo "$tag exit $? wall $(( $(date +%s)-s )) s" >> $LOG ) & }
