import sys,json,time,urllib.request,urllib.error
ROOT='C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined'
sys.path.insert(0,ROOT+'/tools')
import davinci_native_probe as P, davinci_import_a as A
D=ROOT+'/redesign/qp/A/mechanism/out/T167_data/'
A.KEY=A.load_key(); A.PID=P.PID
def g(n,p):
    c,o=A.call(n,'GET',p)
    if c==429: time.sleep(60); c,o=A.call(n+'r','GET',p)
    time.sleep(2); return c,o
c,u0=g('usage0','/usage')
if c>=500: sys.exit('5xx')
src=open(ROOT+'/redesign/qp/A/mechanism/out/T158_data/native/WNG-003-C.cadl.txt').read()
src='const material = importMaterial(external("4395d28c-be50-5fbf-aeec-9d76eb608e0f"));\n'+src
s=P.session()
if not (s.get('dataPlane')): sys.exit('no session')
sid=s.get('sessionId') or s.get('id'); dp=s['dataPlane']
time.sleep(2)
url=dp['url'].rstrip('/')+'/api/v1/hardware/build'
body={'objectId':'440ec1d6-db49-5431-9893-4a0298ebad2b','source':src,'preview':True,'includeMassProperties':True}
if dp.get('projectKey'): body['projectId']=dp['projectKey']
if dp.get('ownerId'): body['ownerLicenseKey']=dp['ownerId']
def post():
    req=urllib.request.Request(url,data=json.dumps(body).encode(),method='POST',headers={'Authorization':'Bearer '+dp['token'],'Content-Type':'application/json','Accept':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=300) as r: return r.status,r.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
c,o=post()
if c==429: time.sleep(60); c,o=post()
print('post1',c)
open(D+'preview_with_material.json','w').write(json.dumps({'http':c,'raw':o},indent=1) if c!=200 else o)
time.sleep(2)
A.call('close','DELETE',f"/projects/{P.PID}/sessions/{sid}"); time.sleep(2)
c1,u1=g('usage1','/usage')
json.dump({'before':u0,'after':u1},open(D+'usage.json','w'),indent=1)
