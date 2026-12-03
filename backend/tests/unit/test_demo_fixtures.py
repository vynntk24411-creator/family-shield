import unittest
from app.core.demo_fixtures import FIXTURES
from app.core.ai_knowledge import checklist
class DemoFixtureTests(unittest.TestCase):
    def test_exact_allowlist(self):
        self.assertEqual(set(FIXTURES), {'DEMO_OTP','DEMO_TRANSFER','DEMO_UNKNOWN','DEMO_RECOVERY'})
    def test_recovery_guidance(self):
        ids={x['guidance_id'] for x in checklist({'demo_1':FIXTURES['DEMO_RECOVERY']},True,True,True)}
        self.assertTrue({'KB04','KB06'} <= ids)
    def test_recovery_requires_approval(self):
        self.assertEqual(checklist({'demo_1':FIXTURES['DEMO_RECOVERY']},False,True,True),[])
