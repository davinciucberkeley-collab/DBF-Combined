import sys,json,collections
sys.path.insert(0,'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/tools')
import davinci_import_a as A, davinci_native_probe as P
A.KEY=A.load_key()
for br in (P.SNAP,):
    c,o=A.call('list','GET',f'/projects/{P.PID}/objects?branch={br}')
    print(c,type(o),list(o)[:10] if isinstance(o,dict) else '')
    objs=o.get('objects',o) if isinstance(o,dict) else o
    if isinstance(objs,dict): objs=[dict(v,id=k) for k,v in objs.items()]
    cnt=collections.Counter((x.get('type'),x.get('kind')) for x in objs)
    print(cnt)
    asm=[x for x in objs if x.get('type') not in ('geometry','package','requirement','block','part') ][:5]
    for x in asm: print(json.dumps(x)[:700])
    json.dump(objs,open('objs_snapshot_types.json','w'))
