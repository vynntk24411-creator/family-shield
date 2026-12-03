import unittest
from app.core.pii import mask_pii, clean_narrative, MAX_NARRATIVE_CHARS
from app.core.demo_fixtures import FIXTURES


class PiiMaskTests(unittest.TestCase):
    def test_phone(self):
        for s in ('Số 0901234567 gọi tôi', 'gọi 0901 234 567 nhé', 'số +84 901 234 567', 'số 0901.234.567'):
            out = mask_pii(s)
            self.assertIn('[SĐT]', out, s)
            self.assertNotIn('234', out, s)

    def test_account(self):
        out = mask_pii('chuyển vào tài khoản 1903 4567 8901 23 Techcombank')
        self.assertIn('[SỐ TÀI KHOẢN]', out)
        self.assertNotIn('8901', out)
        self.assertIn('[SỐ TÀI KHOẢN]', mask_pii('STK: 123456789'))

    def test_id_card(self):
        self.assertIn('[SỐ GIẤY TỜ]', mask_pii('CCCD 001203004567'))
        self.assertIn('[SỐ GIẤY TỜ]', mask_pii('số căn cước là 079 203 004 567'))

    def test_otp_and_password(self):
        for s in ('mã OTP 482913', 'OTP: 4829', 'mã xác thực là 663102', 'mật khẩu: abc12345', 'mã 120394 vừa gửi'):
            out = mask_pii(s)
            self.assertIn('[OTP]', out, s)
            self.assertFalse(any(ch.isdigit() for ch in out), s)

    def test_email(self):
        self.assertEqual(mask_pii('gửi tới a.b@gmail.com'), 'gửi tới [EMAIL]')

    def test_keep_money_time_date(self):
        for s in ('chuyển 20.000.000đ', 'đã chuyển 185.000 đồng', 'nộp phí 2.000.000 VND', 'chuyển 20 triệu',
                  'lúc 9:30 ngày 26/11/2026', 'số tiền 1.500.000', 'chuyển 500000đ'):
            self.assertEqual(mask_pii(s), s, s)

    def test_fixtures_unchanged(self):
        for text in FIXTURES.values():
            self.assertEqual(mask_pii(text), text)

    def test_no_false_otp_on_words(self):
        s = 'Một người yêu cầu cung cấp mã OTP ngay hôm nay.'
        self.assertEqual(mask_pii(s), s)

    def test_length_limit(self):
        self.assertEqual(len(clean_narrative('a' * 5000)), MAX_NARRATIVE_CHARS)


if __name__ == '__main__':
    unittest.main()
