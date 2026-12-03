
# Family Shield — Backend, Database & AI

## 1. Tổng quan

Family Shield là giải pháp hỗ trợ người dùng nhận diện dấu hiệu lừa đảo, quản lý bằng chứng, kiểm chứng yêu cầu giao dịch và phối hợp với người thân khi gặp tình huống đáng ngờ.

Backend cung cấp các REST API phục vụ quản lý hồ sơ, xác thực người dùng, phân quyền, lưu trữ bằng chứng và phân tích AI.

### Trạng thái triển khai

- Release: MVP Demo.
- Backend: Deployed.
- Database: Connected.
- AI Integration: Deployed.
- Local Regression Testing: Passed.
- Online Regression Testing: Passed.
- Pull Request: Created.

Phiên bản hiện tại phục vụ demo cuộc thi MoMo Tech Contest, chưa phải phiên bản production.

## 2. Deployment & Repository

| Thành phần | Thông tin |
|---|---|
| Frontend | https://family-shield-demofamily-shield-dem.vercel.app |
| Backend Base URL | https://family-shield-backend-xwgs.onrender.com/api |
| Swagger UI | https://family-shield-backend-xwgs.onrender.com/docs |
| Health Check | https://family-shield-backend-xwgs.onrender.com/api/health |
| GitHub | https://github.com/vynntk24411-creator/family-shield |
| Development Branch | feature/ai-knowledge |
| Backend CORS/deployment đã ghi nhận | 035cb9a |
| Backend Hosting | Render |
| Frontend Hosting | Vercel |

Swagger UI là tài liệu tham chiếu chính khi tích hợp API.

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Backend Framework | FastAPI |
| Programming Language | Python |
| Database | PostgreSQL |
| Database Platform | Supabase |
| Authentication | Supabase Auth, JWT |
| File Storage | Supabase Storage |
| Data Validation | Pydantic |
| AI Gateway | VietAPI |
| AI Model ID | claude-sonnet-5.5 |
| HTTP Client | HTTPX |
| Image Validation | Pillow |
| Testing | Unittest, FastAPI TestClient, HTTP Integration Testing |
| Version Control | Git, GitHub |
| Deployment | Render |

## 4. System Architecture

```mermaid
flowchart TD
    U[Owner / Family Member]
    FE[Frontend - Vercel]
    API[FastAPI - Render]
    AUTH[Supabase Auth]
    DB[(Supabase PostgreSQL)]
    ST[Private Supabase Storage]
    AI[AI Service]
    LLM[VietAPI Gateway]
    KB[Approved Knowledge Base]
    V[Output Validation]

    U --> FE
    FE -->|HTTPS REST API| API
    API --> AUTH
    API --> DB
    API --> ST
    API --> AI
    AI -->|Synthetic fixtures only| LLM
    LLM --> V
    V --> AI
    KB --> AI
    AI --> DB
    API --> FE
```

### Nguyên tắc kiến trúc

- Frontend giao tiếp với Backend thông qua REST API.
- Backend chịu trách nhiệm xác thực và phân quyền.
- Supabase quản lý dữ liệu, tài khoản và bằng chứng.
- AI API Key chỉ được sử dụng phía server.
- Kết quả AI phải được kiểm tra trước khi lưu.
- Checklist được lấy từ Knowledge Base đã phê duyệt.
- AI không được kết luận giao dịch an toàn tuyệt đối.

## 5. Implementation Scope

### Backend & Database

| Nhiệm vụ | Trạng thái |
|---|---|
| Thiết kế ERD và Database Schema | Completed |
| CRUD và đóng hồ sơ | Completed |
| Đăng nhập tài khoản demo | Completed |
| Chia sẻ và thu hồi quyền truy cập | Completed |
| Upload bằng chứng và chuẩn bị dữ liệu AI | Completed - MVP |
| Xóa hồ sơ và dữ liệu liên quan | Completed - MVP |

### AI & Knowledge Base

| Task | Nội dung | Trạng thái |
|---|---|---|
| 31 | Model/API, cấu hình server và giới hạn sử dụng | Completed - MVP |
| 32 | Prompt và Structured JSON Output | Completed |
| 33 | Phân tích dấu hiệu rủi ro có dẫn chứng | Completed - Demo |
| 34 | Checklist từ nguồn tri thức được duyệt | Completed - Demo |
| 35 | Timeline và tóm tắt sự cố | Completed - Demo |
| 36 | Xử lý thiếu thông tin và fallback | Completed |
| 37 | Benchmark và đánh giá hallucination | Evaluated with limitations |

Timeline hỗ trợ chỉnh sửa từ người dùng. Chỉnh sửa trực tiếp summary chưa được cung cấp qua endpoint riêng.

## 6. Database Design

### Các bảng chính

| Table | Chức năng |
|---|---|
| users | Thông tin người dùng |
| cases | Hồ sơ tình huống |
| evidence | Metadata của bằng chứng |
| narratives | Lời kể đã qua masking cơ bản |
| invitations | Lời mời chia sẻ hồ sơ |
| consents | Lịch sử đồng ý và thu hồi consent |
| ai_analyses | Kết quả phân tích AI |
| ai_demo_daily | Quota AI theo ngày |

### Quan hệ dữ liệu ở mức logic

```mermaid
erDiagram
    USERS ||--o{ CASES : owns
    CASES ||--o{ EVIDENCE : contains
    CASES ||--o{ NARRATIVES : contains
    CASES ||--o{ INVITATIONS : shares
    CASES ||--o{ CONSENTS : requires
    CASES ||--o{ AI_ANALYSES : generates
    USERS ||--o{ CONSENTS : grants
```

Sơ đồ trên mô tả các quan hệ nghiệp vụ chính. Cấu trúc cột, foreign key, constraint và quyền truy cập thực tế được định nghĩa trong SQL migrations.

### Case Status

| Status | Ý nghĩa |
|---|---|
| draft | Hồ sơ đang được chuẩn bị |
| analyzing | Đang phân tích |
| analyzed | Đã phân tích |
| coordinating | Đang phối hợp với người thân |
| exported | Đã xuất hồ sơ |
| closed | Hồ sơ đã đóng |

Các giá trị trên thuộc mô hình trạng thái hồ sơ. Không mặc định mọi chuyển trạng thái đều đã được tự động hóa.

## 7. API Reference

Base URL:

```text
https://family-shield-backend-xwgs.onrender.com/api
```

Các endpoint bên dưới sử dụng đường dẫn tương đối so với Base URL.

### 7.1 Authentication

| Method | Endpoint | Chức năng |
|---|---|---|
| GET | /health | Kiểm tra Backend |
| POST | /auth/login | Đăng nhập |
| GET | /auth/me | Thông tin người dùng hiện tại |

### 7.2 Case Management

| Method | Endpoint | Chức năng |
|---|---|---|
| POST | /cases | Tạo hồ sơ |
| GET | /cases | Danh sách hồ sơ |
| GET | /cases/{case_id} | Chi tiết hồ sơ |
| PATCH | /cases/{case_id} | Cập nhật hồ sơ |
| POST | /cases/{case_id}/close | Đóng hồ sơ |
| DELETE | /cases/{case_id} | Xóa hồ sơ |

### 7.3 Family Sharing

| Method | Endpoint | Chức năng |
|---|---|---|
| POST | /cases/{case_id}/invites | Tạo lời mời |
| GET | /cases/{case_id}/invites | Danh sách lời mời |
| POST | /invites/{token}/accept | Chấp nhận lời mời |
| DELETE | /cases/{case_id}/invites/{invite_id} | Thu hồi quyền |
| GET | /shared/cases/{case_id} | Xem hồ sơ được chia sẻ |

### 7.4 Evidence Management

| Method | Endpoint | Chức năng |
|---|---|---|
| POST | /cases/{case_id}/evidence | Upload bằng chứng |
| GET | /cases/{case_id}/evidence | Danh sách bằng chứng |
| GET | /cases/{case_id}/evidence/{evidence_id} | Tải bằng chứng |

Giới hạn hiện tại:

- Hỗ trợ PNG và JPEG.
- Tối đa 5 MiB mỗi ảnh.
- Tối đa 6 ảnh mỗi hồ sơ.
- Kiểm tra nội dung ảnh, không chỉ phần mở rộng.
- Bằng chứng được lưu trong private storage.
- Người được chia sẻ không có quyền tải bằng chứng gốc qua API owner.

### 7.5 AI Integration

| Method | Endpoint | Chức năng |
|---|---|---|
| POST | /cases/{case_id}/consent | Đồng ý hoặc thu hồi consent |
| POST | /cases/{case_id}/narratives | Lưu lời kể |
| GET | /cases/{case_id}/narratives | Đọc lời kể |
| GET | /cases/{case_id}/ai-input | Chuẩn bị dữ liệu AI |
| POST | /cases/{case_id}/analyze | Chạy AI demo |
| GET | /cases/{case_id}/analysis | Đọc kết quả AI gần nhất |
| PATCH | /cases/{case_id}/analysis/{analysis_id}/timeline/{index} | Chỉnh sửa timeline |

Chi tiết request schema và response schema xem tại Swagger UI.

## 8. Frontend Integration Guide

### 8.1 Authentication

Demo accounts:

| Role | Email |
|---|---|
| Owner - Bà Hoa | owner@example.com |
| Helper - Chị Lan | helper@example.com |

Mật khẩu được chia sẻ riêng trong nhóm, không lưu trong GitHub.

Request:

```http
POST /api/auth/login
Content-Type: application/json
```

```json
{
  "email": "owner@example.com",
  "password": "<DEMO_PASSWORD>"
}
```

Sau khi đăng nhập thành công, sử dụng access_token trong các request yêu cầu xác thực.

```http
Authorization: Bearer <ACCESS_TOKEN>
```

### 8.2 Create Case

```http
POST /api/cases
```

```json
{
  "mode": "suspect",
  "title": "Hồ sơ nghi ngờ lừa đảo"
}
```

Lưu case_id từ response để sử dụng cho các bước tiếp theo.

### 8.3 Grant AI Consent

```http
POST /api/cases/{case_id}/consent
```

```json
{
  "agreed": true
}
```

Consent phải được ghi nhận trước khi gửi narrative hoặc yêu cầu AI phân tích.

### 8.4 Save Demo Narrative

```http
POST /api/cases/{case_id}/narratives
```

```json
{
  "text": "DEMO_OTP"
}
```

Các fixture được hỗ trợ:

| Fixture | Tình huống |
|---|---|
| DEMO_OTP | Giả danh nhân viên ngân hàng yêu cầu OTP |
| DEMO_TRANSFER | Yêu cầu chuyển tiền trước để nhận thưởng |
| DEMO_UNKNOWN | Cuộc gọi không rõ nội dung |
| DEMO_RECOVERY | Đã chuyển tiền COD, bị yêu cầu chuyển thêm |

Lưu ý quan trọng:

Endpoint analyze hiện chỉ chấp nhận các fixture trên. Không gửi lời kể tùy ý với kỳ vọng AI sẽ phân tích nội dung đó.

Frontend nên sử dụng case demo riêng hoặc chỉ lưu narrative thuộc fixture được hỗ trợ trong case cần phân tích.

### 8.5 Run AI Analysis

```http
POST /api/cases/{case_id}/analyze
```

```json
{
  "synthetic_only": true
}
```

AI chạy đồng bộ. Frontend cần:

- Hiển thị loading state.
- Vô hiệu hóa nút phân tích trong lúc request đang chạy.
- Không tự động gửi lại request nhiều lần.
- Xử lý timeout và HTTP error.
- Kiểm tra trạng thái phân tích trong response.

HTTP 200 không đồng nghĩa AI phân tích thành công.

Cần kiểm tra cả status của analysis record và result_json.status.

### 8.6 Display Analysis Result

```http
GET /api/cases/{case_id}/analysis
```

Kết quả phân tích được lưu trong result_json.

| Field | Nội dung |
|---|---|
| requester | Bên đưa ra yêu cầu, nếu xác định được từ nguồn |
| actions | Các yêu cầu và hành động quan trọng |
| signals | Tín hiệu rủi ro hoặc yếu tố giảm nghi ngờ |
| timeline | Trình tự sự kiện |
| missing | Thông tin còn thiếu |
| summary | Tóm tắt tình huống |
| risk | Mức độ rủi ro |
| checklist | Hướng dẫn từ Knowledge Base |
| source_map | Ánh xạ nguồn demo tới narrative |
| status | Trạng thái xử lý AI |
| reason | Nguyên nhân fallback, nếu có |
| model | Model ID được sử dụng khi phân tích hoàn thành |

Ví dụ finding:

```json
{
  "text": "Người liên hệ yêu cầu cung cấp mã OTP.",
  "evidence": {
    "source_id": "demo_1",
    "quote": "yêu cầu cung cấp mã OTP"
  }
}
```

Đây là ví dụ minh họa cấu trúc dữ liệu, không phải response cố định.

### 8.7 Risk Levels

| Risk | Nhãn giao diện đề xuất |
|---|---|
| very_suspicious | Rất đáng ngờ |
| suspicious | Đáng ngờ |
| needs_check | Cần kiểm chứng |
| insufficient_info | Chưa đủ thông tin |

Không hiển thị needs_check hoặc insufficient_info thành "An toàn".

### 8.8 Edit Timeline

```http
PATCH /api/cases/{case_id}/analysis/{analysis_id}/timeline/0
```

```json
{
  "text": "Người dùng bổ sung mô tả sự kiện."
}
```

Timeline index bắt đầu từ 0.

Backend lưu nội dung chỉnh sửa trong user_correction để giữ lại mô tả AI ban đầu.

Frontend nên phân biệt nội dung AI tạo và nội dung người dùng chỉnh sửa.

### 8.9 Withdraw Consent

```http
POST /api/cases/{case_id}/consent
```

```json
{
  "agreed": false
}
```

Sau khi thu hồi consent, các yêu cầu phân tích mới phải bị từ chối.

Thu hồi consent không đồng nghĩa tự động xóa kết quả phân tích đã lưu trước đó.

### 8.10 HTTP Error Handling

| HTTP Status | Ý nghĩa |
|---|---|
| 400 | Request không hợp lệ |
| 401 | Token không hợp lệ hoặc chưa đăng nhập |
| 403 | Không có quyền hoặc thiếu consent |
| 404 | Không tìm thấy tài nguyên |
| 409 | Xung đột trạng thái hoặc giới hạn tài nguyên |
| 413 | File vượt quá dung lượng |
| 415 | Định dạng file không được hỗ trợ |
| 422 | Dữ liệu không hợp lệ hoặc không thuộc demo fixture |
| 429 | Vượt quota AI hoặc không thể cấp lượt phân tích |
| 503 | AI chưa được cấu hình hoặc đang bị tắt |

Frontend cần sử dụng cả status code và detail trong response để hiển thị thông báo phù hợp.

## 9. AI Processing Pipeline

```mermaid
flowchart TD
    A[AI Analysis Request]
    B[Authentication and Ownership Check]
    C{Consent Granted?}
    D{Valid Synthetic Fixture?}
    E{Quota Available?}
    F[Build Prompt and Context]
    G[VietAPI Request]
    H[JSON Schema Validation]
    I[Evidence Quote Validation]
    J[Risk Validation]
    K[Approved Knowledge Base]
    L[Save Analysis]
    M[Return Structured Result]
    N[Reject Request]
    O[Fallback Result]

    A --> B
    B --> C
    C -->|No| N
    C -->|Yes| D
    D -->|No| N
    D -->|Yes| E
    E -->|No| N
    E -->|Yes| F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    G -->|Provider error| O
    H -->|Invalid JSON| O
    I -->|Invalid evidence| O
    J -->|Invalid risk| O
    O --> L
```

### 9.1 Grounded Analysis

AI được yêu cầu:

- Chỉ sử dụng nội dung được cung cấp.
- Không tự xác nhận danh tính người liên hệ.
- Không bịa số tiền, ngày giờ hoặc thông tin liên hệ.
- Trích dẫn nguyên văn bằng source_id và quote.
- Phân biệt yêu cầu, dự định và hành động đã thực hiện.
- Không xem số tiền nhỏ là căn cứ giảm rủi ro.
- Không kết luận giao dịch an toàn tuyệt đối.

Backend kiểm tra JSON schema, risk enum và sự tồn tại của evidence quote trong nguồn.

Kiểm tra quote nguyên văn không đảm bảo mọi diễn giải của AI đều chính xác về ngữ nghĩa.

### 9.2 Knowledge Base

Checklist được tạo từ các quy tắc cố định và nguồn tri thức đã được phê duyệt.

Nguồn tham khảo bao gồm:

- Hướng dẫn phòng chống lừa đảo của MoMo.
- Cảnh báo từ Bộ Công an.
- Hướng dẫn xác minh giao dịch.
- Hướng dẫn xử lý sau sự cố.

LLM không được tự tạo URL hoặc số điện thoại hỗ trợ.

Chi tiết xem tại:

- [AI Knowledge Base Review](docs/knowledge_base.md)
- [AI Final Review](docs/ai_final_review.md)
- [AI Holdout Audit](docs/holdout_audit.md)

### 9.3 Fallback

Khi provider hoặc output validation xảy ra lỗi, hệ thống có thể trả về:

```json
{
  "status": "insufficient_info",
  "risk": "insufficient_info",
  "reason": "provider_timeout",
  "summary": "Chưa đủ căn cứ để đánh giá.",
  "requester": null,
  "actions": [],
  "signals": [],
  "timeline": [],
  "missing": [
    "Cần thêm thông tin đã kiểm chứng."
  ],
  "checklist": []
}
```

Fallback không được hiển thị thành kết quả phân tích thành công.

### 9.4 Usage Limits

| Configuration | Limit |
|---|---|
| AI model | claude-sonnet-5.5 |
| Default HTTP timeout | 90 seconds |
| Maximum output tokens | 4096 |
| Combined prompt, schema and input budget | 12000 bytes |
| Analysis records per case | 5 |
| Daily demo quota | 30 |
| Automatic retry | Disabled |

Quota được quản lý bằng PostgreSQL.

SQL migration:

[005_ai_demo_quota.sql](../supabase/005_ai_demo_quota.sql)

Các giới hạn này áp dụng cho luồng AI demo qua API. Các benchmark script gọi AI service trực tiếp và không đi qua quota endpoint.

## 10. Security & Privacy

### Authentication and Authorization

- Supabase Auth và JWT.
- Kiểm tra quyền sở hữu hồ sơ phía server.
- Phân biệt Owner và Helper.
- Kiểm tra quyền trước khi đọc hoặc cập nhật tài nguyên.
- Từ chối chỉnh sửa hồ sơ đã đóng.

### Family Sharing

- Chia sẻ hồ sơ thông qua invitation.
- Kiểm tra mã xác nhận.
- Giới hạn số lần nhập mã sai.
- Có cơ chế thu hồi quyền.
- Người được chia sẻ chỉ nhận dữ liệu theo quyền được cấp.

### Evidence Protection

- Private Supabase Storage.
- Kiểm tra nội dung và kích thước file.
- Kiểm tra quyền truy cập.
- Không gửi ảnh lên AI provider trong phiên bản demo.

### Personal Data Protection

- Masking cơ bản đối với email, OTP/PIN và các chuỗi số nhạy cảm.
- Consent trước khi tiếp nhận narrative và chạy AI.
- Không truyền lời kể tùy ý tới VietAPI.
- API Key và Supabase Secret chỉ được lưu ở server.

Masking hiện tại chưa đủ để đảm bảo ẩn danh hoàn toàn dữ liệu thực tế.

### Retention and Deletion

- Hồ sơ có thời hạn lưu trữ mặc định 7 ngày.
- API kiểm tra thời hạn truy cập.
- Có chức năng xóa hồ sơ và dữ liệu liên quan.
- Kiểm thử đã xác nhận tài nguyên bị xóa không còn truy cập được qua API.

Cơ chế tự động dọn dữ liệu hết hạn, xóa vật lý toàn diện và các trường hợp concurrency vẫn cần kiểm chứng thêm.

## 11. Local Development Setup

### Prerequisites

- Python.
- Git.
- Supabase project đã được cấu hình.
- Các SQL migration cần thiết.
- VietAPI API Key nếu sử dụng AI.

Môi trường kiểm thử local sử dụng Python 3.14.6.

### Clone repository

```powershell
git clone https://github.com/vynntk24411-creator/family-shield.git

cd family-shield

git checkout feature/ai-knowledge

cd backend
```

### Create virtual environment

```powershell
python -m venv .venv
```

### Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Environment configuration

Tạo file backend/.env:

```dotenv
SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
SUPABASE_PUBLISHABLE_KEY=YOUR_PUBLISHABLE_KEY
SUPABASE_SECRET_KEY=YOUR_SECRET_KEY

AI_API_KEY=YOUR_VIETAPI_KEY
AI_MODEL=claude-sonnet-5.5
AI_ENABLED=false

AI_KB_APPROVED=false
AI_KB_GENERAL_APPROVED=false
AI_KB_RELEASE_APPROVED=false

AI_TIMEOUT_SECONDS=90
```

Chỉ bật AI_ENABLED khi đã cấu hình API Key.

Chỉ bật các biến AI_KB_*_APPROVED sau khi nguồn tri thức tương ứng được phê duyệt.

Không commit file .env lên GitHub.

### Run backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Local endpoints:

- http://127.0.0.1:8000/docs
- http://127.0.0.1:8000/api/health

## 12. Testing & Quality Assurance

### Historical release regression results (before cleanup)

| Test Suite | Passed | Failed |
|---|---:|---:|
| AI Offline Unit Tests | 22 | 0 |
| Backend Local Regression | 55 | 0 |
| AI Local Integration Checks | 16 | 0 |
| Backend Online Regression | 55 | 0 |
| AI Online Integration Checks | 16 | 0 |
| Total Test Executions | 164 | 0 |

Các kết quả được ghi nhận trong quá trình kiểm thử phiên bản MVP.

164 là tổng lượt kiểm thử, bao gồm những bài kiểm thử được thực hiện lại trên local và online, không phải 164 kịch bản độc lập.

### Run automated release verification

```powershell
.\.venv\Scripts\python.exe scripts/verify_release.py --live
```

Script kiểm tra:

- Offline AI unit tests.
- Local AI integration.
- Backend regression.
- Authentication.
- Case management.
- Family sharing.
- Evidence management.
- AI consent.
- Data cleanup.

Sử dụng tài khoản và dữ liệu demo. Không chạy trên hồ sơ người dùng thật.

### Run AI unit tests

```powershell
.\.venv\Scripts\python.exe scripts/verify_release.py
```

### Run AI integration without benchmark

```powershell
.\.venv\Scripts\python.exe tests/integration/ai_api.py
```

Integration không chạy benchmark và không ghi đè báo cáo. DEV benchmark: `python evaluation/benchmark_dev.py --limit 9` (có tính phí).

## 13. AI Evaluation

### Development Benchmark

| Metric | Final DEV Result |
|---|---|
| Completion | 9/9 |
| Prevention draft-label agreement | 6/6 |
| Recovery completion | 3/3 |
| Provider/validation fallback | 0/9 |
| Average observed latency | Approximately 13.87 seconds |

### HOLDOUT Benchmark

| Metric | HOLDOUT Result |
|---|---|
| Completion | 10/10 |
| Prevention draft-label agreement | 5/5 |
| Recovery completion | 5/5 |
| Evidence quote validation | 46/46 |
| Provider/validation fallback | 0/10 |
| Average observed latency | Approximately 11.12 seconds |
| Model | claude-sonnet-5.5 |

### Evaluation limitations

- Draft-label agreement không phải classification accuracy.
- Các nhãn phòng ngừa được ánh xạ vào nhóm risk enum.
- Recovery benchmark kiểm tra khả năng hoàn thành và được rà soát ngữ nghĩa riêng.
- Kiểm tra quote không tương đương kiểm tra toàn bộ hallucination.
- Tập dữ liệu thử nghiệm có quy mô nhỏ.
- HOLDOUT được thực hiện trước Safety Patch.
- Safety Patch đã vượt qua regression test nhưng chưa được đánh giá trên một tập HOLDOUT độc lập mới.
- Không tuyên bố độ chính xác 100%.

### Identified issues and improvements

Các vòng đánh giá đã phát hiện:

- Provider timeout.
- JSON validation errors.
- Thiếu requester.
- Thiếu action extraction.
- Checklist chưa bao phủ đủ trường hợp.
- Suy luận không phù hợp dựa trên giá trị giao dịch.

Các bản cập nhật đã bổ sung error diagnostics, prompt constraints, Knowledge Base và các quy tắc validation.

Chi tiết:

- [HOLDOUT Report](evaluation/reports/holdout_prepatch.json)
- [HOLDOUT Audit](docs/holdout_audit.md)
- [AI Release Review](docs/release_review.md)

Không sử dụng lại HOLDOUT cũ để tuyên bố kết quả đánh giá độc lập cho phiên bản đã chỉnh sửa dựa trên HOLDOUT đó.

## 14. Deployment

Backend được triển khai trên Render.

| Configuration | Value |
|---|---|
| Repository | vynntk24411-creator/family-shield |
| Branch | feature/ai-knowledge |
| Root Directory | backend |
| Tested Commit | 7b45a44 |
| Runtime | Python |
| Framework | FastAPI |

Environment variables được quản lý trong Render Dashboard.

Các bước kiểm tra sau deployment:

1. Kiểm tra Health Check.
2. Kiểm tra Swagger UI.
3. Kiểm tra authentication.
4. Chạy Backend regression.
5. Chạy AI online integration.
6. Kiểm tra lưu kết quả vào Supabase.
7. Kiểm tra consent withdrawal.

Kết quả kiểm thử online đã ghi nhận:

- Backend Regression: 55/55 PASS.
- AI Integration Script: 16/16 PASS.

Trong 16 AI integration checks, có 3 kiểm tra Knowledge Base chạy local và 13 kiểm tra luồng API online.

Không thay đổi branch deploy nếu chưa thống nhất với nhóm trưởng.

## 15. Known Limitations

Phiên bản hiện tại có các giới hạn sau:

- AI chỉ phân tích bốn synthetic fixtures qua API demo.
- Chưa hỗ trợ phân tích trực tiếp ảnh bằng OCR hoặc Vision Model.
- Chưa gửi lời kể tùy ý của người dùng đến LLM.
- Chưa hỗ trợ đầy đủ nghiệp vụ phân tích yêu cầu mới.
- Chưa cung cấp endpoint chỉnh sửa summary riêng.
- AI analysis chạy đồng bộ.
- Chưa có automatic model fallback hoặc retry.
- Checklist có thể rỗng nếu chưa có quy tắc phù hợp.
- Chưa có đánh giá độc lập mới sau Safety Patch.
- Chưa hoàn tất kiểm thử chịu tải production.
- Chưa xác minh đầy đủ cơ chế dọn dữ liệu tự động hết hạn.
- Cần đánh giá privacy và điều khoản xử lý dữ liệu của AI provider trước khi sử dụng dữ liệu thật.

Family Shield là công cụ hỗ trợ kiểm chứng và phối hợp xử lý tình huống, không phải hệ thống xác nhận giao dịch an toàn hoặc kết luận hành vi phạm pháp.

## 16. Handover Checklist

### Completed

- [x] Backend REST API
- [x] Database Schema
- [x] Authentication
- [x] Case Management
- [x] Family Sharing
- [x] Evidence Management
- [x] AI Consent
- [x] AI Demo Integration
- [x] Knowledge Base
- [x] AI Output Validation
- [x] AI Fallback
- [x] DEV Benchmark
- [x] HOLDOUT Benchmark before Safety Patch
- [x] Hallucination Audit
- [x] Safety Patch
- [x] Local Regression Testing
- [x] Online Regression Testing
- [x] GitHub Push
- [x] Render Deployment
- [x] Pull Request Created

### Team Integration

- [ ] Pull Request review and merge
- [ ] Frontend API integration
- [ ] End-to-end product testing
- [ ] UI loading and error states
- [ ] Verify secret rotation
- [ ] Confirm final deployment branch
- [ ] Prepare competition demo

### Future Development

- [ ] Arbitrary narrative analysis
- [ ] OCR and image analysis
- [ ] Additional recovery guidance
- [ ] Expanded Knowledge Base
- [ ] Independent AI evaluation
- [ ] Automated retention cleanup
- [ ] Production security and load testing

## 17. Documentation Index

| Document | Description |
|---|---|
| [docs/knowledge_base.md](docs/knowledge_base.md) | Knowledge Base review |
| [docs/ai_final_review.md](docs/ai_final_review.md) | AI final candidate review |
| [docs/holdout_audit.md](docs/holdout_audit.md) | HOLDOUT semantic audit and safety review |
| [AI_RELEASE_REVIEW.md](docs/release_review.md) | AI release evaluation |
| [evaluation/reports/holdout_prepatch.json](evaluation/reports/holdout_prepatch.json) | Original HOLDOUT results |
| [evaluation/reports/holdout_prepatch_hashes.json](evaluation/reports/holdout_prepatch_hashes.json) | Frozen evaluation version hashes |
| [Swagger UI](https://family-shield-backend-xwgs.onrender.com/docs) | Interactive API documentation |
| [005_ai_demo_quota.sql](../supabase/005_ai_demo_quota.sql) | AI quota migration |

---

Family Shield — MoMo Tech Contest

Backend, Database & AI Technical Handover

Last updated: 2026-12-01

Release status: MVP Demo — Deployed and Tested.


## 18. Repository layout (cleanup)

- `app/`: runtime code (unchanged).
- `tests/unit/`: consolidated offline AI tests.
- `tests/integration/`: backend and AI API checks.
- `evaluation/datasets/`: synthetic datasets.
- `evaluation/reports/`: historical evidence; `evaluation/runs/` is ignored.
- `scripts/`: release verification and diagnostics.
- `docs/`: AI technical reviews.

From `backend/`, run `python scripts/verify_release.py` for offline tests (no network), `python scripts/verify_release.py --live` for local regression, or `python scripts/verify_release.py --live --online` for deployed demo regression. Live checks use demo accounts and one AI call. The prior 164 checks are historical, not new results for this cleanup. The cleanup suite contained 25 offline tests, 16 AI integration checks and 57 backend integration checks. Backend regression after cleanup was reported as 57/57 PASS. The integration update below adds three offline tests and a separate Recovery path.

The original HOLDOUT report is preserved. Its hashes are prepatch hashes and reproduction is deliberately blocked while that report exists or runtime hashes differ.

Chi tiết thay đổi cấu trúc: [Cleanup report](docs/cleanup_report.md).

## 19. Website hợp nhất – Task 44 / 46 / 47

- Trang chính: [https://family-shield-demofamily-shield-dem.vercel.app/](https://family-shield-demofamily-shield-dem.vercel.app/); `index.html` tích hợp API trực tiếp, `demo.html` chỉ chuyển về trang chính. Không còn hai giao diện công khai.
- `DEMO_RECOVERY`: hồ sơ `mode=incident`, consent, narrative `DEMO_RECOVERY`, analyze với `synthetic_only=true`.
- Giao diện có điều hướng trang chủ / hồ sơ / người thân, giữ design system của prototype. Hướng dẫn khẩn cấp mở trước khi đăng nhập hoặc gọi AI.
- Không đổi Backend runtime, database, CORS, model, prompt hoặc quota trong bản hợp nhất. Domain Vercel mới đã được cấu hình ở commit Backend `035cb9a` theo log deployment.
- Giao diện trước khi hợp nhất: 22 kiểm tra chức năng live PASS (log 01/12/2026). Giao diện hợp nhất: 25 kiểm tra trình duyệt mock PASS; live cần chạy lại sau deploy, không suy diễn kết quả cũ sang phiên bản mới.
- Chạy `python tests/browser/test_demo_mock.py` không tốn credit; chạy `python tests/browser/test_demo_live.py --url https://family-shield-demofamily-shield-dem.vercel.app/ --headed` sau deploy, cần mật khẩu demo và tối đa hai lượt gọi AI nếu thành công.
- [Hướng dẫn A4](docs/user_guide.pdf) · [Tài liệu tích hợp](docs/frontend_integration.md).
