import sys
sys.dont_write_bytecode = True
CAD = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'
for p in (CAD, CAD + '/../../../fusion', CAD + '/../../..'): sys.path.insert(0, p)
from amodel import wing as w, common as c, electrical as e
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
mm=1e3
step={'UR':825.496,'UL':607.050,'LR':779.415,'LL':997.894}
def feats(st):
    cd=e.CD[st]; po,x0o,x1o=cd['run_o']; pi_,x0i,x1i=cd['run_i']
    yb=lambda b:(b[0][1],b[1][1],b[0][2],b[1][2],b[0][0],b[1][0])
    outs=[(Polygon(po),x0o,x1o)]; ins=[(Polygon(pi_),x0i,x1i)]
    for k,L in (('cor_o',outs),('col_o',outs),('cor_i',ins),('col_i',ins)):
        b=cd[k]; L.append((box(b[0][1],b[0][2],b[1][1],b[1][2]),b[0][0],b[1][0]))
    sy=1 if cd.get('y1',1)>=0 else -1; yr=sorted((sy*0.0136,sy*0.0400))
    ins.append((box(yr[0],0.003,yr[1],0.011),e.HUB[0]+0.024-0.0012,e.HUB[0]+0.024))
    return outs,ins
if __name__=='__main__':
    for st in e.ST:
        outs,ins=feats(st)
        xs=sorted({x for _,a,b in outs+ins for x in (a,b)})
        V=0
        for a,b in zip(xs[:-1],xs[1:]):
            m=(a+b)/2
            O=unary_union([p for p,x0,x1 in outs if x0<=m<=x1] or [Polygon()])
            I=unary_union([p for p,x0,x1 in ins if x0<=m<=x1] or [Polygon()])
            V+=O.difference(I).area*(b-a)
        print(st,'untrimmed',V*1e9,'STEP',step[st],'diff',V*1e9-step[st], 'HUB',e.HUB[0]*mm, 'T',e.CD[st]['T'])
