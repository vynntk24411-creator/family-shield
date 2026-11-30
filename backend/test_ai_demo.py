import unittest,json
from app.core.ai_service import validate,fallback
class Tests(unittest.TestCase):
    def setUp(self):
        self.sources={'x':'Yêu cầu cung cấp OTP'}
        self.data={'requester':None,'actions':[],'signals':[{'text':'Yêu cầu OTP','evidence':{'source_id':'x','quote':'OTP'}}],'timeline':[],'missing':[],'summary':'Lời kể có yêu cầu OTP','risk':'suspicious'}
    def test_valid(self): self.assertEqual(validate(json.dumps(self.data),self.sources)['risk'],'suspicious')
    def test_fake_quote(self):
        self.data['signals'][0]['evidence']['quote']='fake'
        with self.assertRaises(ValueError): validate(json.dumps(self.data),self.sources)
    def test_fake_source(self):
        self.data['signals'][0]['evidence']['source_id']='fake'
        with self.assertRaises(ValueError): validate(json.dumps(self.data),self.sources)
    def test_no_signal(self):
        self.data['signals']=[]
        with self.assertRaises(ValueError): validate(json.dumps(self.data),self.sources)
    def test_fallback(self): self.assertEqual(fallback('test')['risk'],'insufficient_info')
if __name__=='__main__': unittest.main()
