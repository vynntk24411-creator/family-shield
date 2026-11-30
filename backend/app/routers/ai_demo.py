from uuid import UUID
from datetime import datetime,timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.core.security import get_current_user
from app.core.permissions import get_owned_case
from app.core.supabase import create_admin_client
from app.routers.analysis import has_ai_consent
from app.core.ai_service import analyze, fallback, AISettings

router=APIRouter(prefix='/api/cases',tags=['AI Demo'])
class Request(BaseModel):
    synthetic_only: bool = False
class TimelineEdit(BaseModel):
    text: str = Field(min_length=1,max_length=500)

@router.post('/{case_id}/analyze')
def run(case_id: UUID,payload: Request,user=Depends(get_current_user)):
    cid=str(case_id); uid=user['user_id']; get_owned_case(cid,uid,require_editable=True)
    db=create_admin_client()
    if not payload.synthetic_only: raise HTTPException(422,'Synthetic data only')
    if not has_ai_consent(db,cid,uid): raise HTTPException(403,'AI consent required')
    cfg=AISettings()
    if not cfg.AI_ENABLED or not cfg.AI_API_KEY: raise HTTPException(503,'AI disabled')
    # Use fixed synthetic fixtures only. Never transmit uploaded files or user narratives.
    rows=db.table('narratives').select('narrative_id,text_masked').eq('case_id',cid).limit(10).execute().data
    fixtures={'DEMO_OTP':'Một người tự xưng nhân viên ngân hàng yêu cầu cung cấp mã OTP ngay hôm nay.', 'DEMO_TRANSFER':'Người lạ yêu cầu chuyển tiền trước để nhận thưởng.', 'DEMO_UNKNOWN':'Tôi nhận một cuộc gọi nhưng không nhớ nội dung.'}
    sources={f'demo_{i+1}':fixtures[r['text_masked']] for i,r in enumerate(rows) if r['text_masked'] in fixtures}
    if not sources or len(sources)!=len(rows): raise HTTPException(422,'Use only DEMO_OTP, DEMO_TRANSFER or DEMO_UNKNOWN narratives')
    slot=db.rpc('reserve_ai_demo_call',{'p_case_id':cid,'p_user_id':uid}).execute().data
    if not slot: raise HTTPException(429,'AI quota exhausted or case unavailable')
    aid=str(slot)
    result=analyze(sources)
    result['source_map']={f'demo_{i+1}':str(r['narrative_id']) for i,r in enumerate(rows)}
    get_owned_case(cid,uid)
    if not has_ai_consent(db,cid,uid): raise HTTPException(403,'AI consent withdrawn')
    record=db.table('ai_analyses').update({'status':'completed' if result['status']=='completed' else 'failed','result_json':result,'model_version':cfg.AI_MODEL,'completed_at':datetime.now(timezone.utc).isoformat()}).eq('analysis_id',aid).execute().data
    return record[0] if record else result

@router.patch('/{case_id}/analysis/{analysis_id}/timeline/{index}')
def edit(case_id:UUID,analysis_id:UUID,index:int,payload:TimelineEdit,user=Depends(get_current_user)):
    cid=str(case_id); get_owned_case(cid,user['user_id'],require_editable=True)
    db=create_admin_client(); rows=db.table('ai_analyses').select('result_json').eq('case_id',cid).eq('analysis_id',str(analysis_id)).execute().data
    if not rows: raise HTTPException(404,'Analysis not found')
    result=rows[0]['result_json'] or {}; timeline=result.get('timeline',[])
    if not 0<=index<len(timeline): raise HTTPException(404,'Event not found')
    timeline[index]['user_correction']=payload.text
    db.table('ai_analyses').update({'result_json':result}).eq('analysis_id',str(analysis_id)).eq('case_id',cid).execute()
    return result
