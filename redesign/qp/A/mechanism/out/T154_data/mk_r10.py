import json
I=json.load(open('t154_ids.json')); S,Ar=I['spar'],I['arm']
c={}
for nm,e in (('ip_ext',f'external("{S}")'),('ip_str',f'"{S}"'),('ip_bare',S)):
    c[nm]=f'const a = importPart({e});'
c['import_geom']=f'const a = importGeometry(external("{S}"));'
c['import_asm']=f'const a = importAssembly(external("{S}"));'
c['inst_a']=f'const a = importPart(external("{S}"));\na.place({{ position: [10, 0, 0] }});'
c['inst_b']=f'const a = importPart(external("{S}"));\ninstance.place({{ position: [10, 0, 0] }});'
c['inst_c']=f'const a = importPart(external("{S}"));\na.instance.place({{ position: [10, 0, 0] }});'
c['inst_d']=f'const a = importPart(external("{S}"));\nplace(a, {{ position: [10, 0, 0] }});'
c['inst_fix']=f'const a = importPart(external("{S}"));\na.fix();'
json.dump(c,open('build_r10.json','w'),indent=1)
