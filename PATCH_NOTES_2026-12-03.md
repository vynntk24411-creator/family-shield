# Bản vá 03/12/2026 – Lời kể tự do, lừa đảo lần hai, link mời người thân

Áp dụng lên nhánh `feature/ai-knowledge` (commit gốc `919c4ec`).

## Thay đổi

| # | Hạng mục | File |
|---|---|---|
| 1 | **AI nhận lời kể / tin nhắn tự do** (≤ 1.500 ký tự/lần, tối đa 3 lời kể gần nhất). Lời kể mẫu `DEMO_*` vẫn dùng được. | `backend/app/routers/ai_demo.py` |
| 1 | **Che dữ liệu cá nhân trên server** trước khi lưu và trước khi gửi AI: SĐT, số tài khoản/thẻ, CCCD, email, OTP/mật khẩu/PIN. Giữ số tiền, giờ, ngày. Có 9 unit test. | `backend/app/core/pii.py`, `backend/app/routers/analysis.py`, `backend/tests/unit/test_pii.py` |
| 1 | Sau khi phân tích xong, ghi `risk_level` vào hồ sơ (để người thân thấy mức nghi ngờ). | `ai_demo.py` |
| 1 | Hạn mức AI toàn hệ thống 30 → **200 lượt/ngày** (vẫn 5 lượt/hồ sơ). | `supabase/006_raise_demo_quota.sql` |
| 2 | **Khối "Có người hứa lấy lại tiền"**: dán tin nhắn → AI phân tích với ngữ cảnh lừa đảo lần hai (`kind: "new_request"`). | `ai_demo.py`, `ai_service.py` (thêm tham số `context`), `demo.js` |
| 3 | **Mời người thân không cần User ID**: API nhận `helper_email`; giao diện chọn sẵn "Chị Lan (tài khoản demo)" và tạo **link mời** `?invite=…&code=…&case=…`. Mở link → đăng nhập Chị Lan → tự nhận lời mời. | `backend/app/schemas/invitations.py`, `backend/app/routers/invitations.py`, `demo.js`, `index.html` |
| 3 | Người thân xem **thẻ tóm tắt AI** (`ai_card`) theo phạm vi: Tóm tắt = mức nghi ngờ + tóm tắt + ≤ 3 dấu hiệu; Đầy đủ = thêm dòng thời gian, thông tin còn thiếu. Không có ảnh, không có trích dẫn gốc. | `invitations.py` |
| 4 | Trang tự **đánh thức máy chủ** khi mở và báo "Đang khởi động máy chủ…". `/api/health` nhận GET + HEAD. Workflow ping 10 phút/lần. | `demo.js`, `backend/app/main.py`, `.github/workflows/keep-alive.yml` |
| 5 | README + **Hướng dẫn sử dụng A4** mới (HTML nguồn + script tạo PDF có điền mật khẩu). | `README.md`, `backend/docs/user_guide.html`, `backend/docs/user_guide.pdf`, `backend/scripts/make_user_guide.py` |
| 6 | Kết quả hiển thị trực quan: thẻ dấu hiệu đánh số, **dòng thời gian dạng trục dọc** có trích dẫn, sửa từng mốc; hiện "Nội dung đã che được gửi cho AI". Thông báo lỗi tiếng Việt dễ hiểu (429, 503, hết quyền xem…). | `demo.js`, `index.html` |
| – | Test trình duyệt live cập nhật theo giao diện mới (+ kiểm tra che SĐT/OTP/số tài khoản). | `backend/tests/browser/test_demo_live.py` |

API cũ vẫn tương thích: `helper_user_id` vẫn nhận; narratives `DEMO_*` vẫn chạy; `tests/integration/ai_api.py` không cần sửa.

## Các bước triển khai (theo thứ tự)

1. **Supabase** → SQL Editor → chạy `supabase/006_raise_demo_quota.sql`.
2. **GitHub**: đưa các file trong bảng trên vào nhánh `feature/ai-knowledge` (giữ đúng thư mục) → commit.
3. **Render** (backend): tự deploy nếu đã nối Git; nếu không, bấm *Manual Deploy → Deploy latest commit*. Kiểm tra `…/api/health` trả `{"status":"ok"}`.
4. **Vercel** (frontend): deploy lại `index.html` + `demo.js` (+ `demo.html`).
5. Merge vào `main` để workflow keep-alive chạy theo lịch, **hoặc** tạo monitor UptimeRobot 5 phút tới `/api/health`.
6. Điền mật khẩu demo vào README và tạo lại PDF hướng dẫn:
   `cd backend && python scripts/make_user_guide.py --owner-password … --helper-password …`
7. Kiểm tra nhanh trên production (khoảng 5 phút, xem mục dưới) hoặc chạy `tests/browser/test_demo_live.py`.

## Kiểm tra nhanh bằng tay

- [ ] Mở web lần đầu → thấy "Đang khởi động máy chủ…" rồi "Máy chủ đã sẵn sàng".
- [ ] Bà Hoa → Tôi đang nghi ngờ → Tạo hồ sơ → gõ: *Có người gọi số 0901234567 tự xưng công an, đòi đọc mã OTP 482913 và chuyển 20.000.000đ vào tài khoản 190345678901* → Phân tích → kết quả có dấu hiệu + trích dẫn; mục "Nội dung đã che" hiện `[SĐT]`, `[OTP]`, `[SỐ TÀI KHOẢN]`, vẫn giữ `20.000.000đ`.
- [ ] Trang chủ → Có người hứa lấy lại tiền → Tạo hồ sơ → chạm mẫu "Hứa lấy lại tiền" → Phân tích → có cảnh báo lừa đảo lần hai.
- [ ] Trong hồ sơ → Tạo link mời → mở link ở cửa sổ ẩn danh → đăng nhập Chị Lan → thấy thẻ tóm tắt AI.
- [ ] Bà Hoa bấm Thu hồi → Chị Lan bấm "Xem hồ sơ được cấp quyền" → bị từ chối.

## Đã kiểm thử trong bản vá

- Unit test: 37/37 đạt (28 test cũ + 9 test che dữ liệu mới, `pytest tests/unit`).
- Backend khởi động được, `/api/health` GET/HEAD = 200, schema lời mời nhận `helper_email`.
- Giao diện: chạy Playwright với API giả lập (mock) qua 3 luồng: phân tích lời kể tự do, khối lấy lại tiền gửi `kind=new_request`, link mời → đăng nhập Chị Lan → hiện thẻ tóm tắt. Không có lỗi JavaScript, không tràn ngang ở 390px.
- **Chưa** kiểm thử với Supabase / VietAPI thật (không có khóa) → bước 7 là bắt buộc.

## Giới hạn còn lại (ghi rõ trong slide)

Chưa OCR/đọc ảnh bằng AI, chưa bản đồ liên kết thực thể đa kênh, chưa bảng giao việc giữa hai người, chưa xuất PDF hồ sơ. Che dữ liệu là theo mẫu (regex), không bảo đảm bắt mọi dạng dữ liệu cá nhân.
