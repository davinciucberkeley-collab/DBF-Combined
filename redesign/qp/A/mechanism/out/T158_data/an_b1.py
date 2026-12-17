import json,sys,math
sys.path.insert(0,'../T154_data'); import analyze as A
rec=json.load(open(sys.argv[1])); out={}
for b in rec['build']:
    if b['http']!=200: out[b['key']]={'http':b['http'],'msg':json.loads(b['result'])['error']['message']};continue
    m=A.meas(b['result']); t=json.loads(b['result'])['tjsData']
    m['exact_vol_mm3']=round(float(t['massProperties']['volume'])*1e9,3)
    m['com_mm']=[round(float(x)*1e3,3) for x in (t['massProperties'].get('centerOfMass') or [])] if isinstance(t['massProperties'].get('centerOfMass'),list) else t['massProperties'].get('centerOfMass')
    out[b['key']]=m
    print(b['key'],m['n_solids'],'mesh bbox',m['mesh_bbox_mm'],'api bbox',m['api_bbox_mm'],'V tess',m['api_vol_mm3'],'V exact',m['exact_vol_mm3'])
json.dump(out,open(sys.argv[2],'w'),indent=1)
