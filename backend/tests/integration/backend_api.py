"""Integration smoke tests for the Family Shield demo backend. Uses synthetic data only."""
import argparse
import getpass
import io
import sys
from uuid import uuid4
import httpx
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('--base-url', default='http://127.0.0.1:8080/api')
args = parser.parse_args()
base = args.base_url.rstrip('/')
client = httpx.Client(timeout=60, trust_env=not base.startswith(("http://127.0.0.1:", "http://localhost:")))
print('Testing API:', base)
results = []
case_ids = []

class TestFailure(Exception):
    pass

def check(name, method, path, expected, token=None, verify=None, **kwargs):
    try:
        headers = {'Authorization': f'Bearer {token}'} if token else {}
        r = client.request(method, base + path, headers=headers, **kwargs)
        if r.status_code != expected:
            raise TestFailure(f'HTTP {r.status_code}; expected {expected}')
        if verify and not verify(r):
            raise TestFailure('Response validation failed')
        results.append((name, True))
        print(f'[PASS] {name} | HTTP {r.status_code}')
        return r
    except Exception as e:
        results.append((name, False))
        # Never print response bodies, URLs, tokens or passwords.
        reason = str(e) if isinstance(e, TestFailure) else type(e).__name__
        print(f'[FAIL] {name} | {reason}')
        return None

def require(r):
    if r is None:
        raise TestFailure('Dependency failed')
    return r.json()

def group(name, fn):
    print('\n===== ' + name + ' =====')
    try:
        fn()
    except Exception as e:
        print('[SKIP] Remaining dependent checks in this group:', type(e).__name__)
        results.append((name + ' completion', False))

def new_case(owner):
    data = require(check('Create test case', 'POST', '/cases', 201, owner,
                         json={'mode':'incident','title':'AUTO TEST '+uuid4().hex[:10]}))
    cid = data['case_id']
    case_ids.append(cid)
    return cid, '/cases/'+cid

def image_bytes():
    buf = io.BytesIO()
    Image.new('RGB', (64,64), 'white').save(buf, format='PNG')
    return buf.getvalue()

def main():
    op = getpass.getpass('Nhap mat khau Ba Hoa: ')
    hp = getpass.getpass('Nhap mat khau Chi Lan: ')
    print('\n===== AUTHENTICATION =====')
    check('Health', 'GET', '/health', 200)
    o = check('Owner login','POST','/auth/login',200,json={'email':'owner@example.com','password':op})
    h = check('Helper login','POST','/auth/login',200,json={'email':'helper@example.com','password':hp})
    del op, hp
    if not o or not h:
        return
    owner = o.json()['access_token']; helper = h.json()['access_token']; hid = h.json()['user']['user_id']
    check('Owner JWT','GET','/auth/me',200,owner)
    check('Helper JWT','GET','/auth/me',200,helper)
    check('Missing token','GET','/auth/me',401)
    check('Invalid token','GET','/auth/me',401,'invalid-test-token')

    def cases():
        cid,p = new_case(owner)
        check('List cases','GET','/cases',200,owner,verify=lambda r:any(x['case_id']==cid for x in r.json()['items']))
        check('View case','GET',p,200,owner)
        check('Update case','PATCH',p,200,owner,json={'amount_vnd':20000000},verify=lambda r:r.json()['amount_vnd']==20000000)
        check('Persist update','GET',p,200,owner,verify=lambda r:r.json()['amount_vnd']==20000000)
        check('Helper cannot view private case','GET',p,403,helper)
        check('Helper cannot edit','PATCH',p,403,helper,json={'title':'Forbidden'})
        check('Close case','POST',p+'/close',200,owner,verify=lambda r:r.json()['status']=='closed')
        check('Reject editing closed case','PATCH',p,409,owner,json={'title':'Forbidden'})
    group('CASE MANAGEMENT',cases)

    def sharing():
        cid,p = new_case(owner); shared='/shared/cases/'+cid
        i = require(check('Create invitation','POST',p+'/invites',201,owner,json={'helper_user_id':hid,'helper_name':'Chi Lan','relation':'Con gai','scope':'summary','allow_pdf':False}))
        check('Before acceptance','GET',shared,403,helper)
        accept='/invites/'+i['token']+'/accept'
        wrong='00000000' if i['code']!='00000000' else '11111111'
        check('Reject wrong code','POST',accept,403,helper,json={'code':wrong})
        check('Accept correct code','POST',accept,200,helper,json={'code':i['code']})
        check('Summary privacy','GET',shared,200,helper,verify=lambda r:r.json().get('scope')=='summary' and not {'title','amount_vnd','owner_id'}.intersection(r.json()))
        check('Accepted helper cannot edit case','PATCH',p,403,helper,json={'amount_vnd':1})
        check('Accepted helper cannot close case','POST',p+'/close',403,helper)
        check('Revoke invitation','DELETE',p+'/invites/'+i['invite_id'],204,owner)
        check('After revocation','GET',shared,403,helper)
    group('FAMILY SHARING',sharing)

    def evidence():
        cid,p = new_case(owner); ep=p+'/evidence'; img=image_bytes()
        def upload(data, name='test.png', mime='image/png'):
            return {'files':{'file':(name,data,mime)},'data':{'channel':'zalo','type':'screenshot'}}
        check('Reject fake image','POST',ep,415,owner,**upload(b'not an image'))
        check('Reject oversized image','POST',ep,413,owner,**upload(b'x'*(5*1024*1024+1)))
        check('Helper cannot upload','POST',ep,403,helper,**upload(img))
        first=check('Upload PNG','POST',ep,201,owner,**upload(img))
        if first is not None:
            eid=first.json()['evidence_id']
            check('List evidence','GET',ep,200,owner,verify=lambda r:any(x['evidence_id']==eid for x in r.json()['items']))
            check('Download exact bytes','GET',ep+'/'+eid,200,owner,verify=lambda r:r.content==img)
            check('Helper cannot download','GET',ep+'/'+eid,403,helper)
            for n in range(2,7):
                check(f'Upload image {n}','POST',ep,201,owner,**upload(img))
            check('Reject seventh image','POST',ep,409,owner,**upload(img))
        check('Helper cannot delete case','DELETE',p,403,helper)
        deleted=check('Delete case with evidence','DELETE',p,204,owner)
        if deleted is not None:
            case_ids.remove(cid)
            check('Deleted case unavailable','GET',p,404,owner)
            check('Deleted evidence unavailable via API','GET',ep,404,owner)
    group('EVIDENCE AND DELETION',evidence)

    def analysis():
        cid,p=new_case(owner)
        check('AI input denied without consent','GET',p+'/ai-input',403,owner)
        check('Narrative denied without consent','POST',p+'/narratives',403,owner,json={'text':'Synthetic test'})
        check('Grant consent','POST',p+'/consent',200,owner,json={'agreed':True})
        text='Synthetic test email demo@example.com OTP 123456 phone 0901234567'
        check('Save masked narrative','POST',p+'/narratives',201,owner,json={'text':text},verify=lambda r:all(s not in r.json()['text_masked'] for s in ('demo@example.com','123456','0901234567')))
        check('Read narratives','GET',p+'/narratives',200,owner)
        check('Prepare AI input','GET',p+'/ai-input',200,owner,verify=lambda r:r.json().get('demo_only') is True)
        check('Read analysis status','GET',p+'/analysis',200,owner)
        check('Withdraw consent','POST',p+'/consent',200,owner,json={'agreed':False})
        check('AI input denied after withdrawal','GET',p+'/ai-input',403,owner)
    group('AI INPUT AND CONSENT',analysis)

    print('\n===== CLEANUP (ONLY CASES CREATED BY THIS RUN) =====')
    for cid in list(case_ids):
        r=check('Delete synthetic test case','DELETE','/cases/'+cid,204,owner)
        if r is not None: case_ids.remove(cid)
    if case_ids:
        print('Synthetic case IDs requiring cleanup:', ', '.join(case_ids))

if __name__=='__main__':
    try:
        main()
    except Exception as e:
        print('Runner stopped:',type(e).__name__)
        results.append(('Runner completion',False))
    finally:
        client.close()
    passed=sum(ok for _,ok in results); failed=len(results)-passed
    print(f'\nREPORT: {passed} passed / {failed} failed checks')
    if failed:
        print('FAILED CHECKS:')
        for name,ok in results:
            if not ok: print('-',name)
    print('RESULT:', 'PASS' if results and not failed else 'NEEDS FIX')
    sys.exit(0 if results and not failed else 1)
