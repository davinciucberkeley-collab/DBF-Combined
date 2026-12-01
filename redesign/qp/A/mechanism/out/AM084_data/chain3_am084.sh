#!/bin/sh
# AM-084: after the skin-seat fix (wing core restored): build sequence, mass properties, GLB export + exported-model gate, wire table
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined
D=redesign/qp/A/mechanism/out/AM084_data
B=C:/Users/dillo/tools/blender/blender-4.5.14-windows-x64/blender.exe
t0=$(date +%s); python -I redesign/qp/A/cad/collide_a.py > $D/collide_a3.log 2>&1; echo "collide_a exit $? $(( $(date +%s)-t0 )) s"
t0=$(date +%s); python -I redesign/qp/A/cad/a_assembly.py > $D/a_assembly3.log 2>&1; echo "a_assembly exit $? $(( $(date +%s)-t0 )) s"
python -I redesign/qp/A/sitl/cad_mass.py > $D/cad_mass3.log 2>&1; echo "cad_mass exit $?"
O=C:/Users/dillo/AppData/Local/Temp/am084_glb; rm -rf $O; mkdir -p $O
$B -b --factory-startup -P redesign/blender/export_glb.py -- --root redesign/qp/A/cad/model --out $O > $D/export_glb3.log 2>&1; echo "export exit $?"
cp $O/assembly.glb redesign/site/data/assembly.glb && python -I -c "import sys; sys.path.insert(0,'redesign/qp/A/cad'); import viewer_data_a as v; v.compress('redesign/site/data')" > $D/compress3.log 2>&1; echo "compress exit $?"
t0=$(date +%s); python -I redesign/qp/A/cad/collide_glb_a.py > $D/collide_glb_a3.log 2>&1; echo "collide_glb_a exit $? $(( $(date +%s)-t0 )) s"
python -I redesign/qp/A/cad/exposed_wire_table.py > $D/wire_table3.log 2>&1; echo "wire table exit $?"
echo CHAINDONE
