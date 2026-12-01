"""End-to-end test of deployed demo UI. Two paid AI calls; only synthetic cases; no credentials printed."""
from getpass import getpass
from io import BytesIO
from uuid import uuid4, UUID
import argparse, re, os
import httpx
from PIL import Image

p=argparse.ArgumentParser()
p.add_argument('--url', default='https://family-shield-demofamily-shield-dem.vercel.app/')
p.add_argument('--headed', action='store_true')
a=p.parse_args()
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    raise SystemExit('Install: python -m pip install playwright; python -m playwright install chromium')
owner_pw=getpass('Nhap mat khau Ba Hoa: ')
helper_pw=getpass('Nhap mat khau Chi Lan: ')
BASE='https://family-shield-backend-xwgs.onrender.com/api'
created=[]; owner_token=None; passed=0; cleanup_ok=True

def check(label, condition):
    global passed
    if not condition: raise AssertionError(label)
    passed+=1; print('[PASS] '+label,flush=True)

def ready(page, allow_error=False):
    page.wait_for_function("!Array.from(document.querySelectorAll('button')).some(b => b.disabled)",timeout=165000)
    message=page.locator('#status').inner_text()
    if not allow_error and 'error' in (page.locator('#status').get_attribute('class') or '').split():
        raise RuntimeError(message)
    return message

def login(page,email,password):
    page.goto(a.url,wait_until='domcontentloaded',timeout=90000)
    page.locator('#loginNav').click();page.locator('#email').select_option(email);page.locator('#password').fill(password)
    with page.expect_response(lambda r:r.url==BASE+'/auth/login' and r.request.method=='POST',timeout=120000) as resp:
        page.locator('#loginForm button').click()
    data=resp.value.json()
    if resp.value.status!=200: raise RuntimeError('Demo login HTTP '+str(resp.value.status))
    page.locator('#workspace').wait_for(state='visible',timeout=120000);ready(page)
    return data['access_token'],data['user']['user_id']

def create(page,mode):
    page.locator('#mode').select_option(mode);page.locator('#title').fill('UI TEST '+uuid4().hex[:8])
    with page.expect_response(lambda r:r.url==BASE+'/cases' and r.request.method=='POST',timeout=120000) as resp:page.locator('#create').click()
    if resp.value.status!=201:raise RuntimeError('Create case HTTP '+str(resp.value.status))
    cid=str(UUID(resp.value.json()['case_id']));created.append(cid);ready(page)
    check('Create '+mode+' through UI',page.locator('#casePanel').is_visible());return cid

def analyze(page,fixture):
    page.locator('#fixture').select_option(fixture);page.locator('#consent').check();page.locator('#analyze').click()
    msg=ready(page);check('AI '+fixture+' completed',msg=='AI hoàn thành.')
    check('Result rendered',page.locator('#result').get_by_text('Checklist kiểm chứng',exact=True).is_visible())
    check('Evidence rendered',page.locator('#result blockquote').count()>0)
    page.locator('#read').click();ready(page)
    check('Persisted analysis readable',page.locator('#result').get_by_text('Checklist kiểm chứng',exact=True).is_visible())

try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=not a.headed,executable_path=os.environ.get('CHROMIUM_EXECUTABLE'))
        owner=browser.new_page(viewport={'width':390,'height':844});helper=browser.new_page(viewport={'width':1280,'height':800})
        owner.set_default_timeout(165000);helper.set_default_timeout(165000)
        owner_token,_=login(owner,'owner@example.com',owner_pw);_,helper_id=login(helper,'helper@example.com',helper_pw)
        owner_pw=helper_pw=None;check('Owner and helper log in on deployed UI',True)
        owner.locator('#homeNav').click();owner.locator('a[href="#prevention"]').click();check('Prevention entry opens real case workflow',owner.locator('#mode').input_value()=='suspect' and owner.locator('#casesView').is_visible());cid=create(owner,'suspect');analyze(owner,'DEMO_OTP')
        check('OTP guidance shown',owner.locator('#result').get_by_text('Không chia sẻ mã OTP hoặc mật khẩu.',exact=False).count()>0)
        owner.locator('#homeNav').click();owner.locator('a[href="#recovery"]').click();check('Recovery guidance available from home before AI',owner.locator('#emergencyView').is_visible());owner.locator('#startRecovery').click();rid=create(owner,'incident');check('Immediate Recovery guidance visible before AI',owner.locator('#recovery').is_visible())
        img=BytesIO();Image.new('RGB',(80,50),'white').save(img,format='PNG')
        owner.locator('#file').set_input_files({'name':'synthetic.png','mimeType':'image/png','buffer':img.getvalue()})
        check('Image preview visible',owner.locator('#preview').is_visible());owner.locator('#upload').click();ready(owner);check('Evidence metadata listed',owner.locator('#evidence p').count()>0)
        analyze(owner,'DEMO_RECOVERY');check('Recovery guidance rendered',owner.locator('#result').get_by_text('Nếu nghi đã chuyển tiền hoặc cung cấp thông tin xác thực',exact=False).count()>0)
        owner.locator('#result input').first.fill('UI TEST: người dùng chỉnh lại sự kiện.');owner.get_by_role('button',name='Lưu chỉnh sửa').first.click();ready(owner)
        check('Timeline correction displayed',owner.locator('#result').get_by_text('UI TEST: người dùng chỉnh lại sự kiện.',exact=True).count()>0)
        owner.locator('#withdraw').click();ready(owner);check('Consent checkbox cleared',not owner.locator('#consent').is_checked())
        helper.locator('#helperNav').click();helper.locator('#sharedId').fill(rid);helper.locator('#viewShared').click();check('Helper denied before acceptance','HTTP 403' in ready(helper,True))
        owner.locator('#helperId').fill(helper_id);owner.locator('#invite').click();ready(owner)
        invite=owner.locator('#inviteData').inner_text();token=re.search(r'^Token: (.+)$',invite,re.M).group(1);code=re.search(r'^Mã: (\d{8})$',invite,re.M).group(1)
        helper.locator('#inviteToken').fill(token);helper.locator('#inviteCode').fill(code);helper.locator('#accept').click();ready(helper)
        check('Helper sees shared metadata',helper.locator('#shared').is_visible() and rid in helper.locator('#shared').inner_text())
        owner.locator('#invites').get_by_role('button',name='Thu hồi').first.click();ready(owner)
        helper.locator('#viewShared').click();check('Helper denied after revocation','HTTP 403' in ready(helper,True) and helper.locator('#shared').is_hidden())
        check('Single product URL',owner.url.split('#')[0].rstrip('/')==a.url.split('#')[0].rstrip('/'));check('Mobile width',owner.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        browser.close()
finally:
    if owner_token:
        with httpx.Client(timeout=60) as c:
            for cid in created:
                try:
                    r=c.delete(BASE+'/cases/'+cid,headers={'Authorization':'Bearer '+owner_token})
                    cleanup_ok = cleanup_ok and r.status_code in (204,404)
                    print(('[PASS]' if r.status_code in (204,404) else '[FAIL]')+' Cleanup synthetic case',r.status_code)
                except httpx.HTTPError:
                    cleanup_ok=False
                    print('[FAIL] Cleanup synthetic case; delete your UI TEST case manually')
if not cleanup_ok: raise SystemExit('UI checks completed, but cleanup failed.')
print('UI E2E PASSED:',passed,'functional checks. Review cleanup lines above.')
