# Family Shield — Standalone release (Windows)

Source commit: `a0d3fc48a23abc4b9d6c404c482dbd1329c9516d` — branch `feature/ai-knowledge`.

## Chạy nhanh (không cần cài backend)

1. Mở https://family-shield-demofamily-shield-dem.vercel.app/ để dùng bản online.
2. Đăng nhập Bà Hoa `owner@example.com` hoặc Chị Lan `helper@example.com`. Nhận mật khẩu riêng từ nhóm. Không gửi thông tin cá nhân thật khi demo.
3. Nếu muốn chạy giao diện local với API online: cài Python 3.14 (nhóm dùng 3.14.6), giải nén toàn bộ ZIP, chạy `run_frontend_online.bat`, mở http://127.0.0.1:5500/. Không cần Node.js. Cần Internet, tài khoản demo và CORS production cho origin này.

## Chạy đầy đủ trên máy mới

1. Cài Python 3.14 x64 từ https://www.python.org/downloads/ (chọn Add Python to PATH). Chạy `setup.bat` để tạo backend/.venv, cài requirements và Playwright/Chromium, tạo .env từ mẫu nếu chưa có. Nếu pip báo lỗi, xem thông báo và kiểm tra phiên bản Python/PyPI. Không tự ý bỏ pin dependency.
2. Tạo project Supabase riêng hoặc xin quyền dùng project thử nghiệm từ nhóm. Với project mới, chạy SQL 001 trước; tạo hai tài khoản trong Authentication > Users (xác nhận email), rồi chạy 002 và các migration 003–006 theo thứ tự. Đọc nội dung migration trước khi chạy. Kiểm tra private Storage bucket theo schema/README. Không chạy migration tùy tiện trên database đang dùng. Không sao chép dữ liệu thật.
3. Mở `backend/.env` và điền SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, SUPABASE_SECRET_KEY. Chỉ dùng key server trong backend. Để bật AI, điền AI_API_KEY, AI_MODEL theo cấu hình VietAPI được nhóm duyệt; bật AI_ENABLED=true và các cờ AI_KB_APPROVED, AI_KB_GENERAL_APPROVED, AI_KB_RELEASE_APPROVED chỉ khi có phê duyệt tương ứng. Xem .env.example và docs/knowledge_base.md. Không dùng key production nếu không cần. Mặc định AI tắt.
4. Chạy `run_backend.bat` (giữ cửa sổ mở). Kiểm tra http://127.0.0.1:8000/api/health và http://127.0.0.1:8000/docs. Health OK không chứng minh DB/AI hoạt động.
5. Chạy `run_frontend.bat` (giữ cửa sổ mở), mở http://127.0.0.1:5500/. Server local chỉ phục vụ index.html, demo.html, demo.js và thay URL API production trong JS khi trả response, không sửa source. Không phục vụ .env hoặc thư mục backend. Nếu báo thiếu URL production, kiểm tra demo.js. CORS backend phải cho phép http://127.0.0.1:5500.
6. Đăng nhập bằng tài khoản ở Supabase đã cấu hình, thử tạo hồ sơ, consent, phân tích AI, chia sẻ và thu hồi quyền. Dừng server bằng Ctrl+C.

## Kiểm thử

- `run_tests.bat`: unit test (không chủ động gọi AI production).
- `run_e2e_local.bat`: yêu cầu cả hai server local đang chạy, nhập mật khẩu demo của DB local. Có gọi AI thật nếu bật; dùng quota và tạo/xóa hồ sơ test.
- `run_e2e_online.bat`: chạy E2E production; chỉ dùng khi nhóm cấp quyền. Có tiêu thụ quota và thay đổi dữ liệu test.
- Kết quả đã báo cáo 03/12/2026: 37/37 unit, 32/32 E2E production, cleanup 3 hồ sơ HTTP 204. Quota cấu hình 200/ngày, 5/hồ sơ. Không phải kết quả kiểm thử lại ZIP này hoặc độ chính xác AI.

## Xử lý lỗi

- Python không nhận: cài Python, mở lại Terminal, chạy `py -3.14 --version` hoặc `python --version`.
- Port 5500/8000 bận: đóng server cũ. Không đổi port tùy tiện vì CORS và URL local đã cố định.
- 401: kiểm tra email, mật khẩu và Supabase project; 403: kiểm tra quyền/consent; 429: kiểm tra quota; 503: kiểm tra AI/key/cờ phê duyệt.
- API online có thể cold start. Không gửi lại nhiều lần khi AI đang xử lý.

## Tài liệu và giới hạn

Đọc README.md, API_CONTRACT.md, PATCH_NOTES_2026-12-03.md, backend/docs/FINAL_HANDOVER.md, FINAL_TEST_REPORT.md và user_guide.pdf. Báo cáo lịch sử trong backend/evaluation/. Ưu tiên patch notes và release update mới hơn nếu tài liệu cũ mâu thuẫn. Chưa OCR, entity graph đa kênh, bảng giao việc, xuất PDF hồ sơ. Regex PII không bảo đảm che mọi dữ liệu.

ZIP lấy từ commit remote, không gồm .git, môi trường ảo, .env thật hoặc database dump. Không kèm key/secret (Supabase, AI); nhận riêng qua kênh an toàn. Tài khoản demo chỉ chứa dữ liệu giả lập và được công khai cho giám khảo: `owner@example.com` / `helper@example.com`, mật khẩu `12345678`. Chưa xác nhận khả năng cài đặt trên máy Windows sạch; cần chạy setup và smoke test ở máy nhận.
