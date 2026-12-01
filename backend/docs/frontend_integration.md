# Tích hợp Frontend — Backend — AI (Task 44, 46, 47)

## Phạm vi
- `demo.html` + `demo.js` là trang demo thực thi API, không phải bản tích hợp từng màn của prototype Tvy. `index.html` chỉ thêm một liên kết đến trang mới.
- API origin: `https://family-shield-backend-xwgs.onrender.com/api`; không có API key ở client. JWT trong bộ nhớ, không lưu localStorage.
- Owner: login, tạo/mở/đổi tên/đóng/xóa hồ sơ, upload và preview ảnh giả lập, consent, phân tích fixture, đọc kết quả, sửa timeline, tạo/thu hồi lời mời. Helper: chấp nhận token + mã 8 chữ số, nhập case ID để xem metadata được cấp quyền. API shared hiện không trả toàn bộ bằng chứng hay nội dung AI, kể cả full scope.
- Recovery hiển thị việc cần làm ngay độc lập với AI. Fixture `DEMO_RECOVERY` được thêm vào allowlist server; không gửi văn bản tùy ý hoặc ảnh tới LLM. Không đổi SQL, API schema, quota, model hoặc prompt.
- Các hướng dẫn Recovery tĩnh dựa trên nguồn đã lưu trong KB của dự án; cần xác nhận nhóm duyệt nguồn trước demo.

## Test
- Unit test offline: 28/28. Kiểm tra cú pháp Python và JavaScript thành công.
- Chromium, API response giả lập: đăng nhập, tạo incident, consent + fixture, AI result, sửa timeline, thu hồi consent, tạo lời mời, xóa hồ sơ, chiều rộng 390px. Không phải test mạng thực.
- Chưa chạy với Supabase/VietAPI thật sau cập nhật. Chạy từ backend: `python scripts/verify_release.py --live --recovery` (hai lượt AI); sau deploy: `python scripts/verify_release.py --live --online --recovery`.
- Trên Vercel: mở `/demo.html`, thử Owner Prevention + Recovery, upload ảnh PNG giả lập, sửa timeline; Helper ở cửa sổ khác nhận lời mời và xem, Owner thu hồi; Helper tải lại phải bị từ chối. Kiểm tra fallback và lỗi mạng không hiển thị là thành công. Không dùng dữ liệu thật.

## Deploy
- Push bản cập nhật lên branch tích hợp theo thống nhất nhóm. Render phải deploy bản có `DEMO_RECOVERY` trước khi chạy luồng đó từ Frontend.
- Vercel phải deploy cùng bản code (production branch đã thống nhất, hoặc merge PR vào branch production); static root chứa `index.html`, `demo.html`, `demo.js`.
- Giữ URL Render/Vercel hiện tại. CORS đã cấu hình cho `https://family-shield-fawn.vercel.app` và localhost:5500; preview domain khác cần cấu hình CORS chính xác nếu sử dụng.
- Không đưa secret vào repo. Thu hồi key đã lộ, cập nhật server env. Task 44 chỉ được nghiệm thu sau khi thử luồng UI với API thật trên URL HTTPS.

## Kiểm thử E2E qua trình duyệt thật (sau deploy)

Từ `backend/`, cài `python -m pip install playwright`, chạy `python -m playwright install chromium`, sau đó `python tests/browser/test_demo_live.py`. Script hỏi mật khẩu demo tại máy, chạy hai tình huống qua UI thật, hai tài khoản, upload ảnh giả lập, timeline, chia sẻ, thu hồi và dọn hồ sơ do script tạo. Tốn tối đa hai lượt AI cho một lần chạy thành công; không chạy lặp nếu lỗi provider. Kiểm tra cả kết quả dọn dữ liệu. Script mới chỉ được kiểm tra cú pháp, chưa chạy live.
