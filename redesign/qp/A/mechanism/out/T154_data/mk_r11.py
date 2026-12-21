import json
I=json.load(open('t154_ids.json')); S=I['spar']
H=f'const a = importPart(external("{S}"));\n'
c={}
for nm,o in (('x','{ x: 10, y: 0, z: 0 }'),('translate','{ translate: [10, 0, 0] }'),('translation','{ translation: [10, 0, 0] }'),('origin','{ origin: [10, 0, 0] }'),('pos','{ pos: [10, 0, 0] }'),('offset','{ offset: [10, 0, 0] }'),('location','{ location: [10, 0, 0] }'),('rotate','{ rotate: [0, 0, 90] }'),('rotation','{ rotation: [0, 0, 90] }'),('angle','{ axis: [0,0,1], angle: 90 }'),('empty','{}'),('tx','{ tx: 10 }'),('dx','{ dx: 10 }'),('frame','{ frame: { origin: [10,0,0] } }')):
    c['place_'+nm]=H+f"a.place({o});"
json.dump(c,open('build_r11.json','w'),indent=1)
