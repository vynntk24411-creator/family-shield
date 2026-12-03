# Tích hợp Frontend – Backend – AI

## Website duy nhất

- URL: `https://family-shield-demofamily-shield-dem.vercel.app/` (sau khi deploy bản hợp nhất). `index.html` là app duy nhất. `demo.html` chỉ chuyển hướng tương thích link cũ; `demo.js` thực thi REST API. Không còn màn hình prototype với số liệu giả định hiển thị như dữ liệu thật.
- Giữ màu sắc, minh họa trang chủ, thẻ chức năng, banner và design system từ prototype; tổ chức lại những màn hình chưa có API thành luồng MVP thực tế. Bản prototype nguyên thủy vẫn có trong Git history và backup của installer.
- `Tôi đang nghi ngờ` → đăng nhập nếu cần → tạo hồ sơ suspect → chọn fixture và consent → AI → dẫn chứng/checklist. `Tôi đã chuyển tiền` → hướng dẫn khẩn cấp trước AI → tạo hồ sơ incident → bằng chứng/fixture → timeline. `Người thân` → đăng nhập và chấp nhận lời mời / xem metadata. Nút `Hồ sơ` để mở, chia sẻ, đóng hoặc xóa.
- `Có người hứa lấy lại tiền` chỉ hiển thị hướng dẫn và dẫn tới Recovery mẫu; không tự nhận có nghiệp vụ phân tích yêu cầu mới tùy ý.

## API và giới hạn

- Base URL: `https://family-shield-backend-xwgs.onrender.com/api`. JWT lưu trong bộ nhớ, không chứa API key phía client. Các API và payload cũ giữ nguyên.
- Người thân chỉ thấy metadata mà endpoint shared trả, không có nội dung AI hoặc ảnh gốc. Không giả lập SMS, ghi chú đồng bộ, trạng thái người thân đã xem, xuất hồ sơ PDF hay tra cứu tổng đài.
- Bốn fixture văn bản. Ảnh lưu làm bằng chứng, không OCR. Kết quả AI phải có status `completed` và record hoàn thành; fallback không coi là thành công. Không dùng dữ liệu thật.

## Test và deploy

- Chromium mock: 25 checks PASS, không gọi VietAPI/Supabase. Hai viewport 390 và 1280. Redirect cũ được kiểm tra ở mức markup (chưa test navigation live của redirect).
- Giao diện cũ hai trang đã PASS 22 kiểm tra online. Sau khi hợp nhất, cần deploy lại Vercel và chạy live test mới (25 chức năng dự kiến; hai lượt AI), cleanup hồ sơ thử nghiệm.
- Backend commit `035cb9a` đã được ghi nhận Live, chứa domain mới trong CORS. Bản hợp nhất không sửa runtime hoặc SQL, nên không bắt buộc deploy lại Render.
- Đối với Vercel Drop, upload lại **cùng project** với ba file `index.html`, `demo.js`, `demo.html`; hoặc liên kết GitHub để deploy đúng commit. Không tạo thêm project, không upload toàn repo. Nếu đổi domain thì cần cập nhật CORS chính xác.
- Trong `backend/`: `python tests/browser/test_demo_mock.py`; sau deploy: `python tests/browser/test_demo_live.py --url https://family-shield-demofamily-shield-dem.vercel.app/ --headed` (đã cài Playwright/Chromium). Không chạy lặp nếu provider lỗi.
- Key đã lộ phải được thu hồi/thay, không commit `.env`. Chỉ đánh dấu nghiệm thu UI mới sau khi test live.
