import sys, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, '../dbf-hangar/core')
import trimesh
from hangar.importers import dbf
for pid in sys.argv[1:]:
    try:
        m = dbf._glb_fallback(pid, __import__('pathlib').Path('redesign/site/assets/concept-a.glb'))
        print(pid, 'fallback OK vol %.1f' % m.volume)
    except Exception as e:
        print(pid, 'fallback FAIL', e)
