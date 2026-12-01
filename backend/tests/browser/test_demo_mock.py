from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import urlparse
import json, os
root=Path(__file__).resolve().parents[3]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE')); page=browser.new_page(viewport={'width':390,'height':844}); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
 calls=[]; cases=[]; narratives=[]; current={}; result={}; revoked=False
 def route(r):
  global current,result,revoked
  req=r.request; path=urlparse(req.url).path; method=req.method; calls.append((method,path)); headers={'access-control-allow-origin':'*','access-control-allow-headers':'authorization,content-type','access-control-allow-methods':'GET,POST,PATCH,DELETE,OPTIONS'}
  if method=='OPTIONS':return r.fulfill(status=204,headers=headers)
  body=req.post_data_json if req.post_data and 'application/json' in req.headers.get('content-type','') else {}; status=200; d={}
  if path=='/api/auth/login':d={'access_token':'mock-token','user':{'display_name':'Bà Hoa','user_id':'u1'}}
  elif path=='/api/cases' and method=='GET':d={'items':cases}
  elif path=='/api/cases' and method=='POST':current={'case_id':'c1','mode':body['mode'],'title':body['title'],'status':'draft'};cases.append(current);status=201;d=current
  elif path=='/api/cases/c1' and method=='GET':d=current
  elif path.endswith('/evidence'):d={'items':[]}
  elif path.endswith('/invites') and method=='GET':d=[]
  elif path.endswith('/consent'):d={'ai_consent':body['agreed']}
  elif path.endswith('/narratives') and method=='GET':d={'items':narratives}
  elif path.endswith('/narratives') and method=='POST':narratives.append({'text_masked':body['text']});status=201;d=narratives[-1]
  elif path.endswith('/analyze'):result={'analysis_id':'a1','status':'completed','result_json':{'status':'completed','risk':'suspicious','summary':'Đã chuyển tiền theo lời kể','timeline':[{'text':'Sự kiện giả lập','evidence':{'source_id':'demo_1','quote':'đã chuyển'}}],'checklist':[]}};d=result
  elif path.endswith('/analysis'):d=result
  elif '/timeline/' in path:result['result_json']['timeline'][0]['user_correction']=body['text'];d=result['result_json']
  elif path.endswith('/invites') and method=='POST':status=201;d={'token':'mock-invite','code':'12345678'}
  elif path=='/api/cases/c1' and method=='DELETE':status=204;d=None
  else:status=404;d={'detail':'unhandled '+path}
  r.fulfill(status=status,headers=headers,content_type='application/json',body='' if status==204 else json.dumps(d))
 page.route('https://family-shield-backend-xwgs.onrender.com/**',route)
 page.set_content((root/'demo.html').read_text().replace('<script src="demo.js"></script>','<script>'+ (root/'demo.js').read_text()+'</script>'));page.route('https://family-shield-backend-xwgs.onrender.com/**',route);page.locator('#password').fill('fake');page.locator('#loginForm button').click();page.locator('#workspace').wait_for(state='visible');page.locator('#mode').select_option('incident');page.locator('#create').click();page.locator('#recovery').wait_for(state='visible');page.wait_for_function("!document.querySelector('#create').disabled");assert page.locator('#fixture').input_value()=='DEMO_RECOVERY';page.locator('#consent').check();page.locator('#analyze').click();page.get_by_text('Đã chuyển tiền theo lời kể',exact=True).wait_for();page.wait_for_function("!document.querySelector('#analyze').disabled");assert narratives[0]['text_masked']=='DEMO_RECOVERY';page.locator('#result input').fill('Đã sửa');page.get_by_role('button',name='Lưu chỉnh sửa').click();page.get_by_text('Đã sửa',exact=True).wait_for();page.wait_for_function("!document.querySelector('#withdraw').disabled");page.locator('#withdraw').click();page.wait_for_function("!document.querySelector('#withdraw').disabled");assert not page.locator('#consent').is_checked();page.locator('#helperId').fill('u2');page.locator('#invite').click();page.get_by_text('Token: mock-invite',exact=False).wait_for();page.wait_for_function("!document.querySelector('#delete').disabled");page.on('dialog',lambda d:d.accept());page.locator('#delete').click();page.locator('#casePanel').wait_for(state='hidden');assert not errors,errors;assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');print('PASS browser mocked API: login, incident create, fixture consent, analyze, timeline correction, withdrawal, invite, delete, mobile width; no JS errors');browser.close()
