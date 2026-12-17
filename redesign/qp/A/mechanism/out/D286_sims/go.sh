#!/bin/bash
# T-207 driver: everything sequential (SITL instances use fixed ports 0-3, as in the D282 round), then landing / latdir / demand+path.
H=C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/mechanism/out/D286_sims
cd /c/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/mechanism/out/D286_sims
bash run_d286_roll.sh  > nohup_roll.out 2>&1
bash run_d286_hover.sh > nohup_hover.out 2>&1
bash run_d286.sh       > nohup_main.out 2>&1
echo SITL_ALL_DONE > stage_sitl.done
ROOT=C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined
python -I land_d286.py land_d286.json 8 > land_d286.txt 2>&1; echo "land exit $?" >> land_d286.txt
python -I $ROOT/redesign/qp/A/sitl/latdir_a.py 18 27.53 0.3 1.9788 > latdir_d286.txt 2>&1; echo "latdir exit $?" >> latdir_d286.txt
mkdir -p fea
for cg in fly:27.53 fwd:22.96; do tag=${cg%%:*}; c=${cg##*:}
  D286_TAG=$tag T083_CG=$c python -I demand_d286.py > demand_d286_$tag.txt 2>&1; echo "demand $tag exit $?" >> demand_d286_$tag.txt
  D286_TAG=$tag T083_CG=$c python -I path_d286.py --tag z002 --zetas 0.02 > path_d286_${tag}_z002.txt 2>&1; echo "exit $?" >> path_d286_${tag}_z002.txt
  D286_TAG=$tag T083_CG=$c python -I path_d286.py --tag z005 --zetas 0.05 > path_d286_${tag}_z005.txt 2>&1; echo "exit $?" >> path_d286_${tag}_z005.txt
  D286_TAG=$tag T083_CG=$c python -I path_d286.py --tag z002005010 --zetas 0.02,0.05,0.10 > path_d286_${tag}_z002005010.txt 2>&1; echo "exit $?" >> path_d286_${tag}_z002005010.txt
done
echo ALL_DONE > stage_all.done
