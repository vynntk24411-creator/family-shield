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
| Tôi đang nghi ngờ | Đăng nhập, tạo hồ sơ, **kể lại bằng lời của mình** (hoặc chạm tình huống mẫu để điền nhanh), đồng ý, AI phân tích: mức nghi ngờ, dấu hiệu kèm trích dẫn, dòng thời gian, thông tin còn thiếu, checklist từ nguồn chính thức. |
| Tôi đã chuyển tiền | Việc cần làm ngay hiện trước khi đăng nhập / trước AI; lập hồ sơ, lưu ảnh giả lập, kể lại sự việc, AI sắp xếp dòng thời gian (sửa được, AI không ghi đè). |
| Có người hứa lấy lại tiền | **Dán tin nhắn mới** → AI phân tích với ngữ cảnh "lừa đảo lần hai" (đòi phí trước, hứa hoàn tiền, mạo danh cơ quan). |
| Người thân | Chủ hồ sơ chọn "Chị Lan (tài khoản demo)" và phạm vi → tạo **link mời** (hết hạn 24 giờ). Chị Lan mở link, đăng nhập là tự nhận lời mời và thấy **thẻ tóm tắt AI** trong phạm vi được chia sẻ. Thu hồi có hiệu lực ngay. |

### Tài khoản demo (dữ liệu giả lập, công khai cho giám khảo)

| Vai trò | Email | Mật khẩu |
|---|---|---|
| Bà Hoa – chủ hồ sơ | `owner@example.com` | `12345678` |
| Chị Lan – người thân | `helper@example.com` | `12345678` |

> Đây là tài khoản demo chỉ chứa dữ liệu giả lập. Không dùng lại mật khẩu này ở bất kỳ đâu khác.

### AI và bảo vệ dữ liệu

- AI nhận **lời kể / tin nhắn tự do** (tối đa 1.500 ký tự/lần, tối đa 3 lời kể gần nhất của hồ sơ). Bốn lời kể mẫu cũ (`DEMO_OTP`, `DEMO_TRANSFER`, `DEMO_UNKNOWN`, `DEMO_RECOVERY`) vẫn dùng được.
- **Che dữ liệu cá nhân trên server trước khi lưu và trước khi gửi AI** (`backend/app/core/pii.py`, có unit test): số điện thoại → `[SĐT]`, số tài khoản/thẻ → `[SỐ TÀI KHOẢN]`/`[SỐ THẺ]`, CCCD → `[SỐ GIẤY TỜ]`, email → `[EMAIL]`, OTP/mật khẩu/PIN → `[OTP]`. Số tiền, giờ, ngày được giữ để phân tích. Đây là lớp che theo mẫu, không phải kiểm định mọi dạng dữ liệu cá nhân.
- Mọi nhận định của AI phải có trích dẫn nguyên văn từ lời kể (đã che); nhận định không có căn cứ bị loại. Không có mức "an toàn".
- Hạn mức: 5 lượt/hồ sơ, 200 lượt/ngày toàn hệ thống (migration `006`).
- Ảnh chỉ được lưu làm bằng chứng, không OCR/Vision. Không có kết luận an toàn tuyệt đối, không tự động chuyển tiền, khóa tài khoản, gửi tin nhắn, thu hồi tiền hoặc xuất hồ sơ PDF sự cố. Các mục thiết kế mở rộng trong [API_CONTRACT.md](API_CONTRACT.md) không mặc nhiên là chức năng đã triển khai.

## Cấu trúc

```text
family-shield/
├── index.html         # Website thống nhất, giữ design system và trang chủ từ prototype
├── demo.js            # API client và điều hướng trong cùng trang
├── demo.html          # Chỉ chuyển hướng link cũ về trang chủ
├── backend/           # FastAPI, AI, tests, evaluation, docs
├── supabase/          # SQL migrations (001–006)
├── .github/workflows/ # keep-alive.yml: ping backend 10 phút/lần
├── API_CONTRACT.md    # Đặc tả thiết kế ban đầu (đọc cùng Swagger thực tế)
└── README.md
```

## Công nghệ và vận hành

HTML/CSS/JavaScript · FastAPI · PostgreSQL/Supabase Auth/Storage · VietAPI (`claude-sonnet-5.5`) · Render · Vercel.

Chạy local: tạo `.venv` trong `backend/`, cài `requirements.txt`, cấu hình `.env` theo `.env.example`, chạy `python -m uvicorn app.main:app --port 8000`. Frontend tĩnh hiện gọi API Render; xem tài liệu Backend nếu cần cấu hình local. Chỉ deploy ba file Frontend lên Vercel, không upload `.env`, thư viện, dữ liệu hoặc thư mục Git.

## Giữ máy chủ luôn sẵn sàng

Backend Render gói miễn phí ngủ sau ~15 phút không dùng; lần mở đầu mất 30–50 giây. Trang web tự gọi `/api/health` khi mở và hiện "Đang khởi động máy chủ…".

- **GitHub Actions** (`.github/workflows/keep-alive.yml`) ping 10 phút/lần. Lịch chỉ chạy trên nhánh mặc định (`main`).
- **UptimeRobot** (khuyến nghị thêm): tạo monitor HTTP(s) tới `https://family-shield-backend-xwgs.onrender.com/api/health`, chu kỳ 5 phút. Endpoint nhận cả GET và HEAD.

## Kiểm thử

Trong `backend/`:

```powershell
.\.venv\Scripts\python.exe scripts/verify_release.py --live --recovery
.\.venv\Scripts\python.exe tests/browser/test_demo_mock.py
.\.venv\Scripts\python.exe tests/browser/test_demo_live.py --url https://family-shield-demofamily-shield-dem.vercel.app/
```

Hai script trình duyệt cần Playwright/Chromium. `test_demo_live.py` đã cập nhật cho giao diện nhập lời kể tự do + link mời (3 lượt AI, gồm 1 lượt kiểm tra che SĐT/OTP/số tài khoản). `test_demo_mock.py` còn viết cho giao diện chọn fixture cũ, cần cập nhật trước khi dùng. Unit test: `python -m pytest tests/unit` (gồm `test_pii.py`). Không chạy live với dữ liệu thật. Giao diện hai trang trước đây đã PASS 22 kiểm tra live theo log 01/12/2026. Bản hợp nhất đã PASS 25 kiểm tra end-to-end trên production theo log 01/12/2026. Backend và SQL không đổi trong bản hợp nhất.

## Quy ước phối hợp

Không commit secret. API contract thực thi tham chiếu Swagger; cập nhật đặc tả nếu thay đổi API. Mọi thay đổi đi qua branch và PR; nhóm thống nhất branch tích hợp chính thức. Kiểm tra key, quyền truy cập và chi phí trước khi nộp. Chỉ dùng dữ liệu giả lập.


## Bàn giao cuối cùng

- [Final technical handover](backend/docs/FINAL_HANDOVER.md)
- [Final test report](backend/docs/FINAL_TEST_REPORT.md)
