#!/bin/sh
# AM-078: re-export the GLB with E-HRN-13 (dropped by the backend gauge bug) and re-run the exported-model gate
set -e
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined
B=C:/Users/dillo/tools/blender/blender-4.5.14-windows-x64/blender.exe
O=/c/Users/dillo/AppData/Local/Temp/am078_glb
rm -rf $O; mkdir -p $O
t0=$(date +%s)
$B -b --factory-startup -P redesign/blender/export_glb.py -- --root redesign/qp/A/cad/model --out $O 2>&1 | tail -5
ls -la $O
python -I -c "
import sys,glob,shutil,os
sys.path.insert(0,'redesign/qp/A/cad')
g=glob.glob('$O/**/*.glb',recursive=True); print(g)
import viewer_data_a as v
out='redesign/site/data'
shutil.copy(g[0], os.path.join(out,'assembly.glb'))
v.compress(out)
"
python -I redesign/qp/A/cad/collide_glb_a.py
echo "glb exit $? $(( $(date +%s) - t0 )) s"
