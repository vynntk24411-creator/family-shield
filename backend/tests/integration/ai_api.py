"""AI integration checks. One synthetic AI call; local or remote API."""
import argparse,getpass,sys
from pathlib import Path
from uuid import uuid4
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.core.ai_knowledge import checklist

p=argparse.ArgumentParser();p.add_argument('--base-url', help='Remote API origin, without /api');p.add_argument('--fixture',choices=['DEMO_OTP','DEMO_RECOVERY'],default='DEMO_OTP');a=p.parse_args()
checks=[]
def check(name,ok):
    checks.append(bool(ok));print(('[PASS] ' if ok else '[FAIL] ')+name,flush=True);return ok
check('Knowledge approval gate',checklist({'x':'OTP'},False)==[])
check('Fixed source for OTP',checklist({'x':'OTP'},True)[0]['source_id']=='SRC09')
check('No invented guidance for unknown',checklist({'x':'Tôi nhận cuộc gọi'},True)==[])
if a.base_url:
    import httpx
    client = httpx.Client(base_url=a.base_url.rstrip('/'), timeout=150)
else:
    from fastapi.testclient import TestClient
    from app.main import app
    client = TestClient(app, raise_server_exceptions=False)
cid=None; headers={}
with client as c:
    try:
        r=c.post('/api/auth/login',json={'email':'owner@example.com','password':getpass.getpass('Nhap mat khau Ba Hoa: ')})
        if not check('Login',r.status_code==200):raise RuntimeError('login')
        headers={'Authorization':'Bearer '+r.json()['access_token']}
        r=c.post('/api/cases',headers=headers,json={'mode':'incident' if a.fixture=='DEMO_RECOVERY' else 'suspect','title':'AI TEST '+uuid4().hex[:8]})
        if not check('Create synthetic case',r.status_code==201):raise RuntimeError('case')
        cid=r.json()['case_id']; path='/api/cases/'+cid
        check('Missing consent denied',c.post(path+'/analyze',headers=headers,json={'synthetic_only':True}).status_code==403)
        check('Grant consent',c.post(path+'/consent',headers=headers,json={'agreed':True}).status_code==200)
        check('Non-demo request denied',c.post(path+'/analyze',headers=headers,json={'synthetic_only':False}).status_code==422)
        check('Save fixture',c.post(path+'/narratives',headers=headers,json={'text':a.fixture}).status_code==201)
        r=c.post(path+'/analyze',headers=headers,json={'synthetic_only':True})
        if not check('Analyze HTTP 200',r.status_code==200):raise RuntimeError('analysis')
        data=r.json();result=data.get('result_json') or {}; aid=data.get('analysis_id')
        if not check('AI completed and saved',result.get('status')=='completed' and bool(aid)):raise RuntimeError('result')
        if a.fixture=='DEMO_RECOVERY':
            check('Recovery checklist includes KB04 and KB06', {'KB04','KB06'} <= {x.get('guidance_id') for x in result.get('checklist',[])})
        r=c.get(path+'/analysis',headers=headers)
        check('Read persisted analysis',r.status_code==200 and r.json().get('analysis_id')==aid)
        if result.get('timeline'):
            r=c.patch(path+'/analysis/'+aid+'/timeline/0',headers=headers,json={'text':'Người dùng chỉnh lại mô tả thử nghiệm.'})
            check('Timeline editable',r.status_code==200 and r.json()['timeline'][0].get('user_correction') is not None)
        else:check('Timeline exists',False)
        check('Withdraw consent',c.post(path+'/consent',headers=headers,json={'agreed':False}).status_code==200)
        check('Analysis denied after withdrawal',c.post(path+'/analyze',headers=headers,json={'synthetic_only':True}).status_code==403)
    except Exception as e:check('API test completed ('+type(e).__name__+')',False)
    finally:
        if cid:check('Cleanup synthetic case',c.delete('/api/cases/'+cid,headers=headers).status_code==204)

print('REPORT:',sum(checks),'passed /',len(checks)-sum(checks),'failed checks')
sys.exit(0 if all(checks) else 1)
