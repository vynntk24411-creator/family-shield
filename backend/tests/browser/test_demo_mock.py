"""Offline browser test: simulated HTTP responses only, no secrets or external calls."""
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4
import copy
import json
import os
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[3]
BASE = 'https://family-shield-backend-xwgs.onrender.com/api'
cases, narratives, evidence, analyses, invitations = {}, {}, {}, {}, {}
consent = set()
calls, errors = [], []
passed = 0

def check(name, condition):
    global passed
    assert condition, name
    passed += 1
    print('[PASS] ' + name, flush=True)


def response(route):
    req = route.request
    path = urlparse(req.url).path.removeprefix('/api')
    method = req.method
    headers = {'access-control-allow-origin': '*', 'access-control-allow-headers': 'authorization,content-type', 'access-control-allow-methods': 'GET,POST,PATCH,DELETE,OPTIONS'}
    def send(code, data=None):
        route.fulfill(status=code, headers=headers, content_type='application/json', body='' if code == 204 else json.dumps(data, ensure_ascii=False))
    if method == 'OPTIONS':
        return send(204)
    calls.append((method, path))
    body = req.post_data_json if 'application/json' in req.headers.get('content-type', '') and req.post_data else {}
    if path == '/auth/login':
        uid = 'owner' if body['email'] == 'owner@example.com' else 'helper'
        return send(200, {'access_token': 'mock-'+uid, 'user': {'display_name': 'Bà Hoa' if uid == 'owner' else 'Chị Lan', 'user_id': uid}})
    uid = req.headers.get('authorization', '').removeprefix('Bearer mock-')
    if uid not in ('owner','helper'): return send(401, {'detail':'Missing session'})
    if path == '/cases':
        if method == 'GET': return send(200, {'items':[c for c in cases.values() if c['owner_id']==uid]})
        cid=str(uuid4()); c={'case_id':cid,'mode':body['mode'],'title':body['title'],'status':'draft','owner_id':uid};cases[cid]=c;narratives[cid]=[];evidence[cid]=[];return send(201,c)
    if path.startswith('/invites/') and path.endswith('/accept'):
        inv=invitations.get(path.split('/')[2]);
        if not inv or inv['helper_user_id']!=uid or inv['code']!=body.get('code') or inv['revoked_at']: return send(403,{'detail':'Denied'})
        inv['accepted_at']='accepted';return send(200,{'case_id':inv['case_id']})
    if path.startswith('/shared/cases/'):
        cid=path.split('/')[3];inv=next((v for v in invitations.values() if v['case_id']==cid and v['helper_user_id']==uid and v['accepted_at'] and not v['revoked_at']),None)
        if not inv:return send(403,{'detail':'Denied'})
        c=cases[cid];return send(200,{'case_id':cid,'mode':c['mode'],'status':c['status'],'risk_level':'suspicious','scope':inv['scope'],'allow_pdf':False})
    if not path.startswith('/cases/'):return send(404,{'detail':'Unknown endpoint'})
    parts=path.split('/');cid=parts[2];tail='/'.join(parts[3:]);c=cases.get(cid)
    if c is None:return send(404,{'detail':'Not found'})
    if c['owner_id']!=uid:return send(403,{'detail':'Denied'})
    if not tail:
        if method=='GET':return send(200,c)
        if method=='PATCH':c.update(body);return send(200,c)
        if method=='DELETE':cases.pop(cid);return send(204)
    if tail=='close':c['status']='closed';return send(200,c)
    if tail=='evidence':
        if method=='GET':return send(200,{'items':evidence[cid]})
        v={'evidence_id':str(uuid4()),'type':'image','status':'uploaded'};evidence[cid].append(v);return send(201,v)
    if tail=='consent':
        if body['agreed']:consent.add(cid)
        else:consent.discard(cid)
        return send(200,{'ai_consent':cid in consent})
    if tail=='narratives':
        if method=='GET':return send(200,{'items':narratives[cid]})
        if cid not in consent:return send(403,{'detail':'Consent required'})
        n={'text_masked':body['text']};narratives[cid].append(n);return send(201,n)
    if tail=='analyze':
        if cid not in consent:return send(403,{'detail':'Consent required'})
        fixture=narratives[cid][0]['text_masked'];assert body=={'synthetic_only':True}
        if fixture=='DEMO_UNKNOWN':
            output={'status':'insufficient_info','risk':'insufficient_info','reason':'provider_timeout','summary':'Chưa đủ thông tin','timeline':[],'checklist':[]};record_status='failed'
        else:
            summary='Đã chuyển tiền theo lời kể' if fixture=='DEMO_RECOVERY' else 'Yêu cầu OTP chưa được xác minh'
            guidance='Nếu nghi đã chuyển tiền hoặc cung cấp thông tin xác thực, hãy xác minh qua kênh chính thức.' if fixture=='DEMO_RECOVERY' else 'Không chia sẻ mã OTP hoặc mật khẩu.'
            output={'status':'completed','risk':'suspicious','summary':summary,'timeline':[{'text':'Sự kiện giả lập','evidence':{'source_id':'demo_1','quote':'nội dung mẫu'}}],'checklist':[{'text':guidance,'source_id':'mock','url':'https://www.momo.vn/'}]};record_status='completed'
        analyses[cid]={'analysis_id':str(uuid4()),'status':record_status,'result_json':output};return send(200,copy.deepcopy(analyses[cid]))
    if tail=='analysis':return send(200,copy.deepcopy(analyses.get(cid,{'status':'not_started','result_json':None})))
    if '/timeline/' in tail:analyses[cid]['result_json']['timeline'][int(tail.rsplit('/',1)[1])]['user_correction']=body['text'];return send(200,copy.deepcopy(analyses[cid]['result_json']))
    if tail=='invites':
        if method=='GET':return send(200,[v for v in invitations.values() if v['case_id']==cid])
        it=str(uuid4());inv={'invite_id':it,'token':it,'code':'12345678','case_id':cid,**body,'revoked_at':None,'accepted_at':None};invitations[it]=inv;return send(201,inv)
    if tail.startswith('invites/') and method=='DELETE':invitations[tail.split('/')[1]]['revoked_at']='revoked';return send(204)
    return send(404,{'detail':'Unhandled '+path})

url='about:blank'
def load_frontend(page):
    page.set_content((root/'index.html').read_text(encoding='utf-8').replace('<script src="demo.js"></script>', '<script>'+ (root/'demo.js').read_text(encoding='utf-8') +'</script>'))

def ready(page, error=False):
    page.wait_for_function("!Array.from(document.querySelectorAll('button')).some(b=>b.disabled)",timeout=15000)
    status=page.locator('#status');assert ('error' in (status.get_attribute('class') or '').split()) == error, status.inner_text()
    return status.inner_text()

def login(page, email):
    page.locator('#email').select_option(email);page.locator('#password').fill('not-a-real-password');page.locator('#loginForm button').click();ready(page)

def create(page,mode):
    assert page.locator('#mode').input_value()==mode
    page.locator('#title').fill('Synthetic UI mock');page.locator('#create').click();ready(page);assert page.locator('#casePanel').is_visible()
    return list(cases)[-1]

def analyze(page, fixture):
    page.locator('#fixture').select_option(fixture);page.locator('#consent').check();page.locator('#analyze').click();return ready(page)

try:
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE'));owner=b.new_page(viewport={'width':390,'height':844});helper=b.new_page(viewport={'width':1280,'height':800})
        for pg in [owner,helper]:
            pg.set_default_timeout(15000);pg.on('pageerror',lambda e:errors.append(str(e)))
            pg.route('**/*',lambda r:response(r) if r.request.url.startswith(BASE) else r.abort())
        load_frontend(owner);check('Home renders original illustration and tiles',owner.locator('#homeView .fs-tile').count()==3 and owner.locator('#homeView').is_visible())
        owner.locator('a[href="#prevention"]').click();check('Prevention entry requests login',owner.locator('#login').is_visible());login(owner,'owner@example.com');check('Login returns to requested workflow',owner.locator('#casesView').is_visible())
        cid=create(owner,'suspect');check('Real form constructs Prevention request',cases[cid]['mode']=='suspect');check('Prevention success rendered',analyze(owner,'DEMO_OTP')=='AI hoàn thành.' and owner.locator('#result').get_by_text('Không chia sẻ mã OTP hoặc mật khẩu.',exact=True).is_visible());check('Evidence quote rendered',owner.locator('#result blockquote').count()==1)
        owner.locator('#read').click();ready(owner);check('Read persisted response',owner.locator('#result').get_by_text('Yêu cầu OTP chưa được xác minh',exact=True).is_visible())
        owner.locator('#homeNav').click();owner.locator('a[href="#recovery"]').click();check('Recovery guidance appears before AI',owner.locator('#emergencyView').is_visible());owner.locator('#startRecovery').click();rid=create(owner,'incident');check('Recovery fixture selected',owner.locator('#fixture').input_value()=='DEMO_RECOVERY')
        import base64
        png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jHioAAAAASUVORK5CYII=');owner.locator('#file').set_input_files({'name':'mock.png','mimeType':'image/png','buffer':png});check('Image preview',owner.locator('#preview').is_visible());owner.locator('#upload').click();ready(owner);check('Evidence metadata',owner.locator('#evidence p').count()==1)
        check('Recovery result and checklist',analyze(owner,'DEMO_RECOVERY')=='AI hoàn thành.' and owner.locator('#result').get_by_text('Đã chuyển tiền theo lời kể',exact=True).is_visible());owner.locator('#result input').fill('Đã sửa');owner.get_by_role('button',name='Lưu chỉnh sửa').click();ready(owner);check('Timeline correction',owner.locator('#result').get_by_text('Đã sửa',exact=True).is_visible());owner.locator('#withdraw').click();ready(owner);check('Consent withdrawn',rid not in consent and not owner.locator('#consent').is_checked())
        load_frontend(helper);check('Old demo file contains only home redirect',"location.replace('./')" in (root/'demo.html').read_text(encoding='utf-8') and 'loginForm' not in (root/'demo.html').read_text(encoding='utf-8'));helper.locator('#helperNav').click();login(helper,'helper@example.com');check('Helper entry after login',helper.locator('#helperView').is_visible());helper.locator('#sharedId').fill(rid);helper.locator('#viewShared').click();check('Helper denied before invitation','HTTP 403' in ready(helper,True))
        owner.locator('#helperId').fill('helper');owner.locator('#invite').click();ready(owner);invite=list(invitations.values())[-1];helper.locator('#inviteToken').fill(invite['token']);helper.locator('#inviteCode').fill(invite['code']);helper.locator('#accept').click();ready(helper);check('Helper sees allowed metadata',helper.locator('#shared').is_visible() and rid in helper.locator('#shared').inner_text());owner.locator('#invites').get_by_role('button',name='Thu hồi').click();ready(owner);helper.locator('#viewShared').click();check('Helper denied after revocation','HTTP 403' in ready(helper,True) and helper.locator('#shared').is_hidden());owner.locator('#homeNav').click();owner.locator('a[href="#new-request"]').click();check('New request clearly limited',owner.locator('#urgentNote').get_by_text('Chưa có phân tích tin nhắn tùy ý.',exact=False).count()==1);owner.locator('#homeNav').click();owner.locator('a[href="#prevention"]').click();unknown=create(owner,'suspect');check('Fallback not shown as success','AI chưa hoàn thành' in analyze(owner,'DEMO_UNKNOWN') and owner.locator('#result').get_by_text('provider_timeout',exact=False).count()==1)
        check('One URL and responsive width',owner.url==url and helper.url==url and owner.evaluate('document.documentElement.scrollWidth <= innerWidth') and helper.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        owner.on('dialog',lambda d:d.accept());owner.locator('#delete').click();ready(owner);check('Delete removes current synthetic case',unknown not in cases and owner.locator('#casePanel').is_hidden());owner.locator('#logout').click();ready(owner);check('Logout clears session and protected data',owner.locator('#homeView').is_visible() and owner.locator('#workspace').is_hidden());check('No JavaScript errors',not errors);b.close()
finally:
    pass
print(f'MOCK UI PASSED: {passed} checks; no real service calls.')

