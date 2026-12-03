"""Tạo Hướng dẫn sử dụng 1 trang A4 (PDF) từ docs/user_guide.html.
Cách dùng:  python scripts/make_user_guide.py --owner-password XXX --helper-password YYY
Cần: pip install playwright && python -m playwright install chromium
"""
import argparse, html
from pathlib import Path
from playwright.sync_api import sync_playwright

p = argparse.ArgumentParser()
p.add_argument('--owner-password', default='(xem README)')
p.add_argument('--helper-password', default='(xem README)')
p.add_argument('--out', default=str(Path(__file__).resolve().parents[1] / 'docs' / 'user_guide.pdf'))
a = p.parse_args()
src = Path(__file__).resolve().parents[1] / 'docs' / 'user_guide.html'
page_html = (src.read_text(encoding='utf-8')
             .replace('{{PASSWORD_OWNER}}', html.escape(a.owner_password))
             .replace('{{PASSWORD_HELPER}}', html.escape(a.helper_password)))
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page()
    pg.set_content(page_html, wait_until='load')
    pg.pdf(path=a.out, format='A4', print_background=True, prefer_css_page_size=True)
    b.close()
print('Saved', a.out)
