from uuid import UUID
from datetime import datetime,timezone
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.core.security import get_current_user
from app.core.permissions import get_owned_case
from app.core.supabase import create_admin_client
from app.routers.analysis import has_ai_consent
from app.core.ai_service import analyze, fallback, AISettings
from app.core.demo_fixtures import FIXTURES
from app.core.pii import mask_pii, MAX_NARRATIVE_CHARS

router=APIRouter(prefix='/api/cases',tags=['AI Demo'])

# Chỉ gửi tối đa 3 lời kể gần nhất và tối đa ~3.000 ký tự cho AI (giới hạn chi phí, NFR-10).
MAX_SOURCES=3
MAX_TOTAL_CHARS=2*MAX_NARRATIVE_CHARS

CONTEXTS={
    'case': '',
    'new_request': ('Người dùng có thể đã bị lừa trước đó và nay nhận một yêu cầu mới hứa lấy lại tiền. '
                    'Chú ý dấu hiệu lừa đảo lần hai: đòi nộp phí trước, hứa hoàn tiền, mạo danh cơ quan chức năng '
                    'hoặc đơn vị hỗ trợ. Chỉ nêu dấu hiệu có trích dẫn từ nguồn.'),
}

class Request(BaseModel):
    synthetic_only: bool = False  # người dùng xác nhận không nhập dữ liệu thật
    kind: Literal['case','new_request'] = 'case'
class TimelineEdit(BaseModel):
    text: str = Field(min_length=1,max_length=500)

def build_sources(rows):
    """Lời kể mẫu (DEMO_*) được thay bằng nội dung mẫu; lời kể tự do dùng bản ĐÃ CHE lưu trong DB.
    Che thêm một lần nữa trước khi gửi AI (phòng dữ liệu cũ lưu trước bản vá)."""
    rows=rows[-MAX_SOURCES:]
    sources={}; source_map={}; total=0
    for i,r in enumerate(rows):
        raw=r['text_masked'] or ''
        text=FIXTURES.get(raw.strip()) or mask_pii(raw)
        text=text[:max(0,MAX_TOTAL_CHARS-total)]
        if not text.strip(): continue
        key=f'demo_{i+1}'
        sources[key]=text; source_map[key]=str(r['narrative_id']); total+=len(text)
    return sources,source_map

@router.post('/{case_id}/analyze')
def run(case_id: UUID,payload: Request,user=Depends(get_current_user)):
    cid=str(case_id); uid=user['user_id']; get_owned_case(cid,uid,require_editable=True)
    db=create_admin_client()
    if not payload.synthetic_only: raise HTTPException(422,'Xác nhận chỉ dùng dữ liệu giả lập trước khi phân tích')
    if not has_ai_consent(db,cid,uid): raise HTTPException(403,'AI consent required')
    cfg=AISettings()
    if not cfg.AI_ENABLED or not cfg.AI_API_KEY: raise HTTPException(503,'AI disabled')
    rows=db.table('narratives').select('narrative_id,text_masked,created_at').eq('case_id',cid).order('created_at').limit(20).execute().data
    sources,source_map=build_sources(rows)
    if not sources: raise HTTPException(422,'Hãy nhập lời kể hoặc tin nhắn trước khi phân tích')
    slot=db.rpc('reserve_ai_demo_call',{'p_case_id':cid,'p_user_id':uid}).execute().data
    if not slot: raise HTTPException(429,'AI quota exhausted or case unavailable')
    aid=str(slot)
    result=analyze(sources,CONTEXTS[payload.kind])
    result['source_map']=source_map
    result['sources']=sources  # văn bản đã che, để giao diện hiển thị trích dẫn đúng ngữ cảnh
    result['kind']=payload.kind
    get_owned_case(cid,uid)
    if not has_ai_consent(db,cid,uid): raise HTTPException(403,'AI consent withdrawn')
    completed=result['status']=='completed'
    record=db.table('ai_analyses').update({'status':'completed' if completed else 'failed','result_json':result,'model_version':cfg.AI_MODEL,'completed_at':datetime.now(timezone.utc).isoformat()}).eq('analysis_id',aid).execute().data
    if completed and result.get('risk'):
        # Để người thân thấy mức nghi ngờ trong phạm vi chia sẻ (không phải kết luận).
        try: db.table('cases').update({'risk_level':result['risk']}).eq('case_id',cid).execute()
        except Exception: pass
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
