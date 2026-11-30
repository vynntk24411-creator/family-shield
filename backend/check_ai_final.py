"""One integration call + up to six DEV benchmark calls. Synthetic data only."""
import argparse,getpass,json,time,sys
from pathlib import Path
from uuid import uuid4
from app.core.ai_service import analyze,AISettings,validate
from app.core.ai_knowledge import checklist

p=argparse.ArgumentParser();p.add_argument('--skip-api',action='store_true');p.add_argument('--benchmark-only',action='store_true');p.add_argument('--limit',type=int,default=9,choices=range(0,10));a=p.parse_args()
checks=[]
def check(name,ok):
    checks.append(bool(ok));print(('[PASS] ' if ok else '[FAIL] ')+name,flush=True);return ok
check('Knowledge approval gate',checklist({'x':'OTP'},False)==[])
check('Fixed source for OTP',checklist({'x':'OTP'},True)[0]['source_id']=='SRC09')
check('No invented guidance for unknown',checklist({'x':'Tôi nhận cuộc gọi'},True)==[])
if not (a.skip_api or a.benchmark_only):
    from fastapi.testclient import TestClient
    from app.main import app
    cid=None; headers={}
    with TestClient(app,raise_server_exceptions=False) as c:
        try:
            r=c.post('/api/auth/login',json={'email':'owner@example.com','password':getpass.getpass('Nhap mat khau Ba Hoa: ')})
            if not check('Login',r.status_code==200):raise RuntimeError('login')
            headers={'Authorization':'Bearer '+r.json()['access_token']}
            r=c.post('/api/cases',headers=headers,json={'mode':'suspect','title':'AI TEST '+uuid4().hex[:8]})
            if not check('Create synthetic case',r.status_code==201):raise RuntimeError('case')
            cid=r.json()['case_id']; path='/api/cases/'+cid
            check('Missing consent denied',c.post(path+'/analyze',headers=headers,json={'synthetic_only':True}).status_code==403)
            check('Grant consent',c.post(path+'/consent',headers=headers,json={'agreed':True}).status_code==200)
            check('Non-demo request denied',c.post(path+'/analyze',headers=headers,json={'synthetic_only':False}).status_code==422)
            check('Save fixture',c.post(path+'/narratives',headers=headers,json={'text':'DEMO_OTP'}).status_code==201)
            r=c.post(path+'/analyze',headers=headers,json={'synthetic_only':True})
            if not check('Analyze HTTP 200',r.status_code==200):raise RuntimeError('analysis')
            data=r.json();result=data.get('result_json') or {}; aid=data.get('analysis_id')
            if not check('AI completed and saved',result.get('status')=='completed' and bool(aid)):raise RuntimeError('result')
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
print('\nDEV BENCHMARK (draft labels; manual review needed)')
rows=json.loads(Path(__file__).with_name('ai_final_dev.json').read_text(encoding='utf8'))
report=[]
for row in rows[:a.limit]:
    start=time.monotonic(); r=analyze({row['id']:row['text']}); elapsed=round(time.monotonic()-start,2)
    completed=r.get('status')=='completed'; risk=r.get('risk'); expected=row['draft_label']
    allowed={'DANG_NGO':{'suspicious','very_suspicious'},'BINH_THUONG':{'needs_check','insufficient_info'},'CHUA_RO':{'needs_check','insufficient_info'}}.get(expected) if row['kind']=='prevention_18.json' else None
    match=(completed and risk in allowed) if allowed is not None else None
    check(row['id']+' completed='+str(completed)+' risk='+str(risk)+' reason='+str(r.get('reason','none'))+' seconds='+str(elapsed),completed and (match is not False))
    report.append({'id':row['id'],'kind':row['kind'],'draft_label':expected,'risk':risk,'status':r.get('status'),'draft_match':match,'seconds':elapsed,'input':row['text'],'output':r,'manual_grounding_review':'PENDING'})
Path('ai_final_dev_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('COMPLETED:',sum(x['status']=='completed' for x in report),'/',len(report))
print('PREVENTION DRAFT AGREEMENT:',sum(x['draft_match'] is True for x in report),'/',sum(x['draft_match'] is not None for x in report))
print('RECOVERY: completion only; semantic event and summary review pending')
print('REPORT:',sum(checks),'passed /',len(checks)-sum(checks),'failed checks')
print('Saved ai_final_dev_report.json. No accuracy claim. Manual review pending.')
sys.exit(0 if all(checks) else 1)
