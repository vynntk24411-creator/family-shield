import json, unittest
from unittest.mock import patch, MagicMock
import httpx
from app.core.ai_service import analyze, validate, AISettings
class ProviderValidationTests(unittest.TestCase):
    def setUp(self):
        self.sources={'x':'Yêu cầu OTP'}
        self.data={'requester':None,'actions':[],'signals':[{'text':'Yêu cầu OTP','evidence':{'source_id':'x','quote':'OTP'}}],'timeline':[],'missing':[],'summary':'Lời kể có yêu cầu OTP','risk':'suspicious'}
    def test_fenced_json(self):
        self.assertEqual(validate('```json\n'+json.dumps(self.data)+'\n```',self.sources)['risk'],'suspicious')
    def run_mock(self,reason=None,raw=None,status=200):
        cfg=AISettings(_env_file=None, AI_ENABLED=True, AI_API_KEY='fake', AI_KB_APPROVED=False, AI_KB_GENERAL_APPROVED=False, AI_KB_RELEASE_APPROVED=False)
        req=httpx.Request('POST','https://example.invalid')
        response=httpx.Response(status,request=req,json={'choices':[{'message':{'content':raw if raw is not None else json.dumps(self.data)}}]})
        with patch('app.core.ai_service.AISettings',return_value=cfg),patch('app.core.ai_service.httpx.Client') as factory:
            post=factory.return_value.__enter__.return_value.post
            if reason: post.side_effect=reason
            else: post.return_value=response
            out=analyze(self.sources)
            self.assertEqual(post.call_count,1)
            return out
    def test_timeout(self): self.assertEqual(self.run_mock(httpx.ReadTimeout('test'))['reason'],'provider_timeout')
    def test_rate_limit(self): self.assertEqual(self.run_mock(status=429)['reason'],'provider_http_429')
    def test_invalid_json(self): self.assertEqual(self.run_mock(raw='bad')['reason'],'invalid_json')
    def test_invalid_schema(self): self.assertEqual(self.run_mock(raw='{}')['reason'],'invalid_schema')
    def test_fake_quote(self):
        self.data['signals'][0]['evidence']['quote']='invented'
        self.assertEqual(self.run_mock()['reason'],'invalid_evidence_quote_or_source')
    def test_valid(self): self.assertEqual(self.run_mock()['status'],'completed')
class KnowledgeTests(unittest.TestCase):
    def test_general_gate(self):
        from app.core.ai_knowledge import checklist
        self.assertEqual(checklist({'x':'chuyển tiền'},True,False),[])
        self.assertEqual(checklist({'x':'chuyển tiền'},False,True),[])
    def test_general_transfer(self):
        from app.core.ai_knowledge import checklist
        self.assertEqual(checklist({'x':'chuyển 123 đồng'},True,True)[0]['guidance_id'],'KB04')
    def test_unknown(self):
        from app.core.ai_knowledge import checklist
        self.assertEqual(checklist({'x':'Tôi nhận cuộc gọi'},True,True),[])
    def test_recovery(self):
        from app.core.ai_knowledge import checklist
        self.assertIn('KB06',[x['guidance_id'] for x in checklist({'x':'Tôi đã chuyển tiền cho tài khoản lạ tự xưng hỗ trợ'},True,True)])
    def test_authority(self):
        from app.core.ai_knowledge import checklist
        self.assertIn('KB05',[x['guidance_id'] for x in checklist({'x':'Cơ quan chức năng yêu cầu chuyển tiền'},True,True)])
class ReleaseTests(unittest.TestCase):
    def ids(self,text,release=True):
        from app.core.ai_knowledge import checklist
        return {x['guidance_id'] for x in checklist({'x':text},True,True,release)}
    def test_small_amount_is_not_mitigation(self):
        from app.core.ai_service import unsupported_low_amount_signal
        self.assertTrue(unsupported_low_amount_signal('Yếu tố giảm nhẹ: số tiền nhỏ.'))
    def test_invalid_reason_rejected(self):
        from app.core.ai_service import RiskError
        source={'x':'Khoản tiền nhỏ'}
        raw={'requester':None,'actions':[],'signals':[{'text':'Yếu tố giảm nhẹ: khoản tiền nhỏ','evidence':{'source_id':'x','quote':'Khoản tiền nhỏ'}}],'timeline':[],'missing':[],'summary':'Lời kể','risk':'needs_check'}
        with self.assertRaises(RiskError): validate(json.dumps(raw),source)
    def test_new_approval_gate(self):
        self.assertNotIn('KB08',self.ids('Tôi chuyển nhầm tiền',False))
    def test_normal_transfer_no_police_guidance(self):
        self.assertNotIn('KB06',self.ids('Tôi đã chuyển tiền trả nợ cho bạn thân'))
    def test_family_verification(self):
        self.assertIn('KB07',self.ids('Tài khoản mới tự nhận là người thân, hỏi mượn tiền'))
    def test_wrong_transfer(self):
        self.assertIn('KB08',self.ids('Tôi chuyển nhầm 500 nghìn, có người yêu cầu chuyển thêm tiền'))
    def test_image_context(self):
        self.assertIn('KB09',self.ids('Ảnh chụp bị cắt chỉ còn số tiền và nút xác nhận'))
    def test_momo_dispute(self):
        self.assertIn('KB10',self.ids('Giao dịch MoMo đang cần tra soát'))
    def test_no_momo_assumption(self):
        self.assertNotIn('KB10',self.ids('Giao dịch đang cần tra soát'))
    def test_vague_no_invented_source(self):
        self.assertEqual(self.ids('Tôi nhận cuộc gọi'),set())
from app.core.ai_service import fallback
class AdditionalValidationTests(unittest.TestCase):
    def setUp(self):
        self.sources={'x':'Yêu cầu cung cấp OTP'}
        self.data={'requester':None,'actions':[],'signals':[{'text':'Yêu cầu OTP','evidence':{'source_id':'x','quote':'OTP'}}],'timeline':[],'missing':[],'summary':'Lời kể có yêu cầu OTP','risk':'suspicious'}
    def test_fake_source(self):
        self.data['signals'][0]['evidence']['source_id']='fake'
        with self.assertRaises(ValueError): validate(json.dumps(self.data),self.sources)
    def test_no_signal(self):
        self.data['signals']=[]
        with self.assertRaises(ValueError): validate(json.dumps(self.data),self.sources)
    def test_fallback(self): self.assertEqual(fallback('test')['risk'],'insufficient_info')
if __name__=='__main__': unittest.main()

