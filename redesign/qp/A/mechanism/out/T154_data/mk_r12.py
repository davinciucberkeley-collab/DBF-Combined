import json
I=json.load(open('t154_ids.json')); S=I['spar']
H=f'const a = importPart(external("{S}"));\n'
c={}
names=['move','moveBy','shift','at','xyz','translateX','moveX','rotateZ','rotateX','spin','mate','anchor','pose','matrix','transform','rpy','euler','quaternion','scale','mirror','distance','along','to','by','gap','slide','position3','tr','loc','center','centre','coords','point','vector','dir','direction','heading','yaw','pitch','roll','rot','rotation_deg','x_mm','posX']
for n in names: c['p_'+n]=H+f"a.place({{ {n}: [10, 0, 0] }});"
json.dump(c,open('build_r12.json','w'),indent=1)
