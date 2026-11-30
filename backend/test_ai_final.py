import json, unittest
from unittest.mock import patch, MagicMock
import httpx
from app.core.ai_service import analyze, validate, AISettings
class Stage3Tests(unittest.TestCase):
    def setUp(self):
        self.sources={'x':'Yêu cầu OTP'}
        self.data={'requester':None,'actions':[],'signals':[{'text':'Yêu cầu OTP','evidence':{'source_id':'x','quote':'OTP'}}],'timeline':[],'missing':[],'summary':'Lời kể có yêu cầu OTP','risk':'suspicious'}
    def test_fenced_json(self):
        self.assertEqual(validate('```json\n'+json.dumps(self.data)+'\n```',self.sources)['risk'],'suspicious')
    def run_mock(self,reason=None,raw=None,status=200):
        cfg=AISettings(AI_ENABLED=True,AI_API_KEY='fake',AI_KB_APPROVED=False)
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
        self.assertIn('KB06',[x['guidance_id'] for x in checklist({'x':'Tôi đã chuyển tiền'},True,True)])
    def test_authority(self):
        from app.core.ai_knowledge import checklist
        self.assertIn('KB05',[x['guidance_id'] for x in checklist({'x':'Cơ quan chức năng yêu cầu chuyển tiền'},True,True)])
if __name__=='__main__': unittest.main()
