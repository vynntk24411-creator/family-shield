"""Explicit paid DEV benchmark; synthetic text only; bypasses endpoint quota."""
import argparse,json,time,sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from app.core.ai_service import analyze
p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=9,choices=range(1,10));a=p.parse_args()
report_path=ROOT/'runs'/('dev_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json')
report_path.parent.mkdir(exist_ok=True)
checks=[]
def check(name,ok):
    checks.append(bool(ok));print(('[PASS] ' if ok else '[FAIL] ')+name,flush=True)
print('\nDEV BENCHMARK (draft labels; manual review needed)')
rows=json.loads((ROOT/'datasets'/'dev_selected.json').read_text(encoding='utf8'))
report=[]
for row in rows[:a.limit]:
    start=time.monotonic(); r=analyze({row['id']:row['text']}); elapsed=round(time.monotonic()-start,2)
    completed=r.get('status')=='completed'; risk=r.get('risk'); expected=row['draft_label']
    allowed={'DANG_NGO':{'suspicious','very_suspicious'},'BINH_THUONG':{'needs_check','insufficient_info'},'CHUA_RO':{'needs_check','insufficient_info'}}.get(expected) if row['kind']=='prevention_18.json' else None
    match=(completed and risk in allowed) if allowed is not None else None
    check(row['id']+' completed='+str(completed)+' risk='+str(risk)+' reason='+str(r.get('reason','none'))+' seconds='+str(elapsed),completed and (match is not False))
    report.append({'id':row['id'],'kind':row['kind'],'draft_label':expected,'risk':risk,'status':r.get('status'),'draft_match':match,'seconds':elapsed,'input':row['text'],'output':r,'manual_grounding_review':'PENDING'})
report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('COMPLETED:',sum(x['status']=='completed' for x in report),'/',len(report))
print('PREVENTION DRAFT AGREEMENT:',sum(x['draft_match'] is True for x in report),'/',sum(x['draft_match'] is not None for x in report))
print('RECOVERY: completion only; semantic event and summary review pending')
print('REPORT:',sum(checks),'passed /',len(checks)-sum(checks),'failed checks')
print('Saved',report_path,'No accuracy claim. Manual review pending.')
sys.exit(0 if all(checks) else 1)
