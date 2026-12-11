import yaml,json,csv,sys
O=sys.argv[1]
def load(f):
    return yaml.safe_load(open(f,encoding='utf-8'))
m=load(O+'/main_plane.yaml'); p=load(O+'/pr16_plane.yaml')
print(m.keys())
bm={i['id']:i for i in m['bom']['items']}; bp={i['id']:i for i in p['bom']['items']}
print(len(bm),len(bp))
print(json.dumps(list(bm.values())[0],indent=1,default=str))
print(json.dumps(list(bp.values())[0],indent=1,default=str))
