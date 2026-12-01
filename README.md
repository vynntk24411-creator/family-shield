# Family Shield 🛡️

**AI Scam Response & Family Coordination** – hỗ trợ người dùng ví điện tử và người thân cùng xử lý tình huống nghi ngờ lừa đảo.

> Bài dự thi MoMo Tech Contest 2026. Đây là MVP demo độc lập, không phải sản phẩm hoặc dịch vụ chính thức của MoMo. Chỉ sử dụng dữ liệu giả lập.

## Sản phẩm & tài liệu

- **Website sản phẩm:** [https://family-shield-demofamily-shield-dem.vercel.app/](https://family-shield-demofamily-shield-dem.vercel.app/) (trang chính; production E2E 25/25 PASS theo log 01/12/2026).
- [Hướng dẫn sử dụng A4](backend/docs/user_guide.pdf).
- [Swagger API](https://family-shield-backend-xwgs.onrender.com/docs) · [Health check](https://family-shield-backend-xwgs.onrender.com/api/health).
- [Backend & AI README](backend/README.md) · [Hướng dẫn tích hợp](backend/docs/frontend_integration.md).

## Luồng demo

| Lối vào | Chức năng hoạt động trong MVP |
|---|---|
| Tôi đang nghi ngờ | Đăng nhập, tạo hồ sơ Prevention, chọn fixture có sẵn, cấp consent, phân tích, xem dẫn chứng và checklist. |
| Tôi đã chuyển tiền | Hướng dẫn bảo vệ ngay cả trước khi đăng nhập/AI, tạo hồ sơ Recovery, lưu ảnh giả lập, phân tích DEMO_RECOVERY, đọc và sửa timeline. |
| Có người hứa lấy lại tiền | Hướng dẫn không chuyển thêm tiền khi chưa xác minh; thử Recovery mẫu. Chưa phân tích yêu cầu mới tùy ý. |
| Người thân | Chủ hồ sơ cấp/thu hồi quyền; người thân chấp nhận lời mời bằng token và mã, xem metadata được phép. |

Hai tài khoản: `owner@example.com` (Bà Hoa) và `helper@example.com` (Chị Lan). Mật khẩu nhận riêng từ nhóm. Không ghi mật khẩu vào source.

AI chỉ phân tích bốn fixture văn bản (`DEMO_OTP`, `DEMO_TRANSFER`, `DEMO_UNKNOWN`, `DEMO_RECOVERY`). Ảnh chỉ được lưu làm bằng chứng, không OCR/Vision. Không có kết luận an toàn tuyệt đối, không tự động chuyển tiền, khóa tài khoản, gửi tin nhắn, thu hồi tiền hoặc xuất hồ sơ PDF sự cố. Các mục thiết kế mở rộng trong [API_CONTRACT.md](API_CONTRACT.md) không mặc nhiên là chức năng đã triển khai.

## Cấu trúc

```text
family-shield/
├── index.html         # Website thống nhất, giữ design system và trang chủ từ prototype
├── demo.js            # API client và điều hướng trong cùng trang
├── demo.html          # Chỉ chuyển hướng link cũ về trang chủ
├── backend/           # FastAPI, AI, tests, evaluation, docs
├── supabase/          # SQL migrations
├── API_CONTRACT.md    # Đặc tả thiết kế ban đầu (đọc cùng Swagger thực tế)
└── README.md
```

## Công nghệ và vận hành

HTML/CSS/JavaScript · FastAPI · PostgreSQL/Supabase Auth/Storage · VietAPI (`claude-sonnet-5.5`) · Render · Vercel.

Chạy local: tạo `.venv` trong `backend/`, cài `requirements.txt`, cấu hình `.env` theo `.env.example`, chạy `python -m uvicorn app.main:app --port 8000`. Frontend tĩnh hiện gọi API Render; xem tài liệu Backend nếu cần cấu hình local. Chỉ deploy ba file Frontend lên Vercel, không upload `.env`, thư viện, dữ liệu hoặc thư mục Git.

## Kiểm thử

Trong `backend/`:

```powershell
.\.venv\Scripts\python.exe scripts/verify_release.py --live --recovery
.\.venv\Scripts\python.exe tests/browser/test_demo_mock.py
.\.venv\Scripts\python.exe tests/browser/test_demo_live.py --url https://family-shield-demofamily-shield-dem.vercel.app/
```

Hai script trình duyệt cần Playwright/Chromium; mock không gọi dịch vụ thật, live dùng tài khoản demo và tối đa hai lượt AI trong luồng thành công. Không chạy live với dữ liệu thật. Giao diện hai trang trước đây đã PASS 22 kiểm tra live theo log 01/12/2026. Bản hợp nhất đã PASS 25 kiểm tra end-to-end trên production theo log 01/12/2026. Backend và SQL không đổi trong bản hợp nhất.

## Quy ước phối hợp

Không commit secret. API contract thực thi tham chiếu Swagger; cập nhật đặc tả nếu thay đổi API. Mọi thay đổi đi qua branch và PR; nhóm thống nhất branch tích hợp chính thức. Kiểm tra key, quyền truy cập và chi phí trước khi nộp. Chỉ dùng dữ liệu giả lập.


## Bàn giao cuối cùng

- [Final technical handover](backend/docs/FINAL_HANDOVER.md)
- [Final test report](backend/docs/FINAL_TEST_REPORT.md)
