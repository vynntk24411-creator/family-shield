"""One-shot, 10 synthetic text calls; no database quota; no secrets printed."""
import hashlib,json,time,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
report=ROOT/'reports'/'holdout_prepatch.json'
if report.exists(): sys.exit('Report exists. Preserve it; do not rerun HOLDOUT for tuning.')
for name,expected in json.loads((ROOT/'reports'/'holdout_prepatch_hashes.json').read_text()).items():
    actual=hashlib.sha256((ROOT.parent/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    if actual!=expected: sys.exit('Frozen file differs: '+name)
from app.core.ai_service import analyze,AISettings
cfg=AISettings()
if not (cfg.AI_ENABLED and cfg.AI_API_KEY and cfg.AI_KB_APPROVED and cfg.AI_KB_GENERAL_APPROVED and cfg.AI_MODEL=='claude-sonnet-5.5'):
    sys.exit('Check model, API key, AI_ENABLED and approved KB settings. No calls made.')
rows=json.loads((ROOT/'datasets'/'holdout_prepatch.json').read_text(encoding='utf8'))
assert len(rows)==10 and len({x['id'] for x in rows})==10
allowed={'DANG_NGO':{'suspicious','very_suspicious'},'BINH_THUONG':{'needs_check','insufficient_info'},'CHUA_RO':{'needs_check','insufficient_info'}}
results=[]
def save():
    report.write_text(json.dumps({'model':cfg.AI_MODEL,'frozen_hashes':json.loads((ROOT/'reports'/'holdout_prepatch_hashes.json').read_text()),'results':results},ensure_ascii=False,indent=2),encoding='utf8')
save()
for row in rows:
    t=time.monotonic(); out=analyze({row['id']:row['text']}); elapsed=round(time.monotonic()-t,2)
    completed=out.get('status')=='completed'; risk=out.get('risk'); match=completed and risk in allowed[row['draft_label']] if row['draft_label'] in allowed else None
    findings=([out['requester']] if out.get('requester') else [])+out.get('actions',[])+out.get('signals',[])+out.get('timeline',[])
    valid=sum(e['evidence']['source_id']==row['id'] and e['evidence']['quote'] in row['text'] for e in findings)
    results.append(dict(row,output=out,seconds=elapsed,completed=completed,draft_match=match,quotes_valid=valid,quotes_total=len(findings),semantic_review='PENDING'))
    save(); print(row['id'], 'completed=',completed,'risk=',risk,'draft_match=',match,'quotes=',f'{valid}/{len(findings)}','seconds=',elapsed,flush=True)
print('COMPLETED:',sum(x['completed'] for x in results),'/',len(rows))
print('PREVENTION DRAFT AGREEMENT:',sum(x['draft_match'] is True for x in results),'/ 5')
print('RECOVERY: completion only; semantic review pending')
print('Saved',report.name)
