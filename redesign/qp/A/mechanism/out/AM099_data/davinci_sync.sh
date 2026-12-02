#!/bin/sh
# AM-099 DaVinci combined branch: data import, verification layer, geometry (129 parts, whole aircraft LAST). Logs beside this file.
cd "$(dirname "$0")/../../../../../.."
O=redesign/qp/A/mechanism/out/AM099_data; PID=bbb1b6e0-63d1-4a95-8e6d-0e300beed2c9; SHA=fc08af93
python -I tools/davinci_import_a.py --project $PID --sha $SHA --out $O/davinci_import_$SHA.json > $O/davinci_import_$SHA.log 2>&1; echo "import exit $?"
python -I tools/davinci_verify_a.py --branch concept-a-snapshot-$SHA --out $O/davinci_verify_$SHA.json > $O/davinci_verify_$SHA.log 2>&1; echo "verify exit $?"
python -I tools/davinci_geometry_a.py $PID $SHA redesign/qp/A/cad/step/parts redesign/site/data/viewer-data.json redesign/qp/A/cad/step/concept-a-whole-lite.step $O/davinci_geometry_$SHA.json > $O/davinci_geometry_$SHA.log 2>&1; echo "geometry exit $?"
