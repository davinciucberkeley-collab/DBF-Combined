import yaml,json,csv,sys
O=sys.argv[1]; CSV=sys.argv[2]
L=lambda f:yaml.safe_load(open(f,encoding='utf-8'))
m=L(O+'/main_plane.yaml'); p=L(O+'/pr16_plane.yaml')
bm={i['id'].lower():i for i in m['bom']['items']}; bp={i['id'].lower():i for i in p['bom']['items']}
rows={r['id'].lower():r for r in csv.DictReader(open(CSV,encoding='utf-8'))}
ids=sorted(set(bm)|set(bp)|set(rows))
def f(x):
    if x is None:return None
    return dict(qty=x['qty'],unit=x['unit_cost_usd'],sup=x.get('supplier'),url=x.get('url'),pn=x.get('part_number'),ver=x.get('verified'))
out=[]
for k in ids:
    A=f(bm.get(k));B=f(bp.get(k));c=rows.get(k)
    C=None
    if c: C=dict(qty=int(c['qty']),unit=float(c['unit_usd']) if c['unit_usd'] else None,sup=c['ship_group'],url=c['source_url'],pn=c['item'],ver=[c['status'],c['date_checked'],c['flag']],spares=c['spares'])
    d=[]
    if A and C:
        for fld in('qty','unit','url','sup','pn'):
            if A[fld]!=C[fld]:d.append(f'M/CSV {fld}: {A[fld]!r} / {C[fld]!r}')
    if A and B:
        for fld in('qty','unit','url','sup','pn'):
            if A[fld]!=B[fld]:d.append(f'M/PR {fld}: {A[fld]!r} / {B[fld]!r}')
        if A['ver']!=B['ver']:d.append(f"ver M {A['ver']} | PR {B['ver']}")
    out.append(dict(id=k,main=A,pr16=B,csv=C,diffs=d))
    print(k,'M' if A else '-','P' if B else '-','C' if C else '-',d if len(str(d))<900 else str(d)[:900])
json.dump(out,open(O+'/bom_table.json','w'),indent=1,default=str)
