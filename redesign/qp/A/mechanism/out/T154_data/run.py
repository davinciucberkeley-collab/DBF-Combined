import sys,json,time,urllib.request,urllib.error
sys.path.insert(0,'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/tools')
import davinci_native_probe as P, davinci_import_a as A
A.KEY=A.load_key()
src,out=sys.argv[1],sys.argv[2]
cands=json.load(open(src))
rec={'usage_before':A.usage(),'build':[]}
s=P.session(); sid=s.get('sessionId') or s.get('id'); dp=s['dataPlane']
url=dp['url'].rstrip('/')+'/api/v1/hardware/build'
import os
gid=os.environ.get('OBJ') or A.oid('native-probe/r6/rect'); bad=0
try:
    for k,srcs in cands.items():
        body={'objectId':gid,'source':srcs,'preview':True,'includeMassProperties':True}
        if dp.get('projectKey'): body['projectId']=dp['projectKey']
        if dp.get('ownerId'): body['ownerLicenseKey']=dp['ownerId']
        req=urllib.request.Request(url,data=json.dumps(body).encode(),method='POST',headers={'Authorization':'Bearer '+dp['token'],'Content-Type':'application/json','Accept':'application/json'})
        try:
            with urllib.request.urlopen(req,timeout=300) as r: c,o=r.status,r.read().decode()
        except urllib.error.HTTPError as e: c,o=e.code,e.read().decode(errors='replace')
        sf=c>=500 and 'CAD_COMPILE_FAILED' not in o
        bad=bad+1 if sf else 0
        rec['build'].append({'key':k,'code':srcs,'http':c,'result':o})
        if c!=200:
            try: print(k,c,json.loads(o)['error']['message'][:230])
            except Exception: print(k,c,o[:200])
        else: print(k,c,'ok')
        if bad>=3: print('stop 3x5xx'); break
finally:
    A.call('close','DELETE',f"/projects/{P.PID}/sessions/{sid}")
rec['usage_after']=A.usage()
print('usage',rec['usage_before'],'->',rec['usage_after'])
json.dump(rec,open(out,'w'),indent=1)
