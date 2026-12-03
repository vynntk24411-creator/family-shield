# Family Shield — Backend & Database Handover

**Version:** MVP / as-built, 30 November 2026

## 1. Architecture and deployment
- Frontend: https://family-shield-fawn.vercel.app
- Backend: https://family-shield-backend-xwgs.onrender.com
- API reference: https://family-shield-backend-xwgs.onrender.com/docs
- OpenAPI: https://family-shield-backend-xwgs.onrender.com/openapi.json
- Source: https://github.com/vynntk24411-creator/family-shield/tree/feature/backend-database
- Stack: FastAPI, Supabase Auth, PostgreSQL, private Storage, Render, Vercel.
- Local integration test: 55/55 passed.
- Online integration test (Render): 55/55 passed.
- Local integration test: 55/55 passed.
- Online integration test (Render): 55/55 passed.
## 2. ERD (selected attributes)
```mermaid
erDiagram
    AUTH_USERS ||--o| USERS : authenticates
    USERS ||--o{ CASES : owns
    USERS o|--o{ INVITATIONS : receives
    USERS ||--o{ CONSENTS : grants
    CASES ||--o{ EVIDENCE : contains
    CASES ||--o{ NARRATIVES : contains
    CASES ||--o{ INVITATIONS : shares
    CASES o|--o{ CONSENTS : governs
    CASES ||--o{ AI_ANALYSES : generates
    USERS {
        uuid user_id PK,FK
        text display_name
    }
    CASES {
        uuid case_id PK
        uuid owner_id FK
        text status
    }
    EVIDENCE {
        uuid evidence_id PK
        uuid case_id FK
        text storage_key UK
    }
    NARRATIVES {
        uuid narrative_id PK
        uuid case_id FK
        text text_masked
    }
    INVITATIONS {
        uuid invite_id PK
        uuid case_id FK
        uuid helper_user_id FK
        text token_hash UK
        int failed_attempts
    }
    CONSENTS {
        uuid consent_id PK
        uuid user_id FK
        uuid case_id FK
    }
    AI_ANALYSES {
        uuid analysis_id PK
        uuid case_id FK
        jsonb result_json
    }
```

## 3. Data dictionary
Notation: NN = NOT NULL; PK = primary key; FK = foreign key; UQ = unique. Fields without NN are nullable. Defaults and constraints are based on migrations 001, 003 and 004, not a fresh introspection of the live database.

### `users` (4 fields)

| Field | Type | Constraint/default | Meaning |
|---|---|---|---|
| user_id | UUID | PK, FK auth.users.id, cascade | Auth identity |
| display_name | TEXT | NN | Display name |
| phone_masked | TEXT | — | Masked phone |
| created_at | TIMESTAMPTZ | NN; now() | Creation time |

### `cases` (13 fields)

| Field | Type | Constraint/default | Meaning |
|---|---|---|---|
| case_id | UUID | PK; generated UUID | Case identity |
| owner_id | UUID | NN; FK users | Owner |
| mode | TEXT | NN; suspect / incident | Case mode |
| status | TEXT | NN; draft default; analyzing / analyzed / coordinating / exported / closed also allowed | Lifecycle |
| title | TEXT | NN; Hồ sơ mới | Title |
| amount_vnd | BIGINT | >=0 | Amount in VND |
| transferred_at | TIMESTAMPTZ | — | Transfer time |
| triage_answers | JSONB | NN; empty object | Triage answers |
| risk_level | TEXT | very_suspicious / suspicious / needs_check / insufficient_info | Risk classification |
| retention_until | TIMESTAMPTZ | NN; now()+7 days | Retention deadline |
| created_at | TIMESTAMPTZ | NN; now() | Creation time |
| updated_at | TIMESTAMPTZ | NN; now(); update trigger | Modification time |
| deleted_at | TIMESTAMPTZ | — | Deletion marker |

### `evidence` (13 fields)

| Field | Type | Constraint/default | Meaning |
|---|---|---|---|
| evidence_id | UUID | PK; generated UUID | Evidence identity |
| case_id | UUID | NN; FK cases, cascade | Parent case |
| channel | TEXT | NN; call / zalo / sms / facebook / bank / ewallet / app / other | Evidence channel |
| type | TEXT | NN; screenshot / receipt / call_log / text_note | Evidence category |
| status | TEXT | NN; uploaded default; processing / readable / unreadable / rejected also allowed | Processing state |
| storage_key | TEXT | UQ; required for non-text_note | Private object key |
| sha256 | TEXT | 64 lowercase hex characters; required for non-text_note | Integrity checksum |
| mime | TEXT | image/png or image/jpeg; required for non-text_note | Media type |
| size_bytes | BIGINT | 1–5242880; required for non-text_note | Size |
| label | TEXT | — | Display label |
| ocr_text_masked | TEXT | — | Masked OCR output |
| reject_reason | TEXT | — | Rejection explanation |
| uploaded_at | TIMESTAMPTZ | NN; now() | Upload time |

### `narratives` (6 fields)

| Field | Type | Constraint/default | Meaning |
|---|---|---|---|
| narrative_id | UUID | PK; generated UUID | Narrative identity |
| case_id | UUID | NN; FK cases, cascade | Parent case |
| text_masked | TEXT | NN | Processed narrative |
| input_mode | TEXT | NN; text default / voice | Input mode |
| quick_tags | TEXT[] | NN; empty array | Tags |
| created_at | TIMESTAMPTZ | NN; now() | Creation time |

### `invitations` (16 fields)

| Field | Type | Constraint/default | Meaning |
|---|---|---|---|
| invite_id | UUID | PK; generated UUID | Invitation identity |
| case_id | UUID | NN; FK cases, cascade | Shared case |
| helper_user_id | UUID | FK users | Intended helper |
| helper_name | TEXT | NN | Helper name |
| relation | TEXT | — | Relationship |
| phone_masked | TEXT | — | Masked phone |
| token_hash | TEXT | NN; UQ | Token digest |
| code_hash | TEXT | NN | Verification code digest |
| scope | TEXT | NN; summary default / full | Sharing scope |
| allow_pdf | BOOLEAN | NN; false | PDF permission flag |
| created_at | TIMESTAMPTZ | NN; now() | Creation time |
| expires_at | TIMESTAMPTZ | NN; now()+24 hours; after created_at | Expiry |
| accepted_at | TIMESTAMPTZ | — | Acceptance time |
| revoked_at | TIMESTAMPTZ | — | Revocation time |
| last_seen_at | TIMESTAMPTZ | — | Last seen time |
| failed_attempts | INTEGER | NN; 0; range 0–5 | Verification attempt counter |

### `consents` (7 fields)

| Field | Type | Constraint/default | Meaning |
|---|---|---|---|
| consent_id | UUID | PK; generated UUID | Consent identity |
| user_id | UUID | NN; FK users | Granting user |
| case_id | UUID | FK cases, cascade | Optional parent case |
| purpose | TEXT | NN; ai_analysis / share_with_helper / export_document | Purpose |
| notice_version | TEXT | NN | Notice version |
| granted_at | TIMESTAMPTZ | NN; now() | Grant time |
| withdrawn_at | TIMESTAMPTZ | — | Withdrawal time |

### `ai_analyses` (7 fields)

| Field | Type | Constraint/default | Meaning |
|---|---|---|---|
| analysis_id | UUID | PK; generated UUID | Analysis identity |
| case_id | UUID | NN; FK cases, cascade | Parent case |
| status | TEXT | NN; pending default / processing / completed / failed | Job state |
| model_version | TEXT | — | Model identifier |
| result_json | JSONB | — | Result payload |
| created_at | TIMESTAMPTZ | NN; now() | Creation time |
| completed_at | TIMESTAMPTZ | — | Completion time |

**Total: 66 columns in 7 business tables.** Migration 003 also declares `accepted_helper_required`; its presence in the live database is unverified because the applied repair SQL did not include it.

## 4. Implemented API inventory
Base URL: backend host + `/api`. Except login and health, use the authenticated user's Supabase access token as Bearer token. The helper signs in with a separate account.

| Method | Path relative to /api | Purpose |
|---|---|---|
| GET | /health | Process health |
| POST | /auth/login | Demo account authentication |
| GET | /auth/me | Current profile |
| POST | /cases | Create case |
| GET | /cases | List owned cases |
| GET | /cases/{case_id} | Read owned case |
| PATCH | /cases/{case_id} | Edit case |
| POST | /cases/{case_id}/close | Close case |
| DELETE | /cases/{case_id} | Delete case and related data |
| POST | /cases/{case_id}/invites | Create targeted invitation |
| GET | /cases/{case_id}/invites | List invitations |
| POST | /invites/{token}/accept | Verify invitation code |
| DELETE | /cases/{case_id}/invites/{invite_id} | Revoke |
| GET | /shared/cases/{case_id} | Read permitted shared projection |
| POST | /cases/{case_id}/evidence | Upload multipart image |
| GET | /cases/{case_id}/evidence | List metadata |
| GET | /cases/{case_id}/evidence/{evidence_id} | Download owner image |
| POST | /cases/{case_id}/consent | Grant/withdraw AI consent |
| POST | /cases/{case_id}/narratives | Submit text |
| GET | /cases/{case_id}/narratives | Read narratives |
| GET | /cases/{case_id}/ai-input | Prepare demo AI input |
| GET | /cases/{case_id}/analysis | Read latest analysis state |

Inventory based on project implementation history and inspected case, invitation and analysis routers; live OpenAPI could not be retrieved during this review. Validate exact schemas against Swagger before frontend integration.

## 5. Integration examples
- Login: POST `/api/auth/login` with demo email/password. Keep credentials private.
- Create case: POST `/api/cases` with `{"mode":"suspect","title":"Demo case"}`.
- Consent: POST `/api/cases/{case_id}/consent` with `{"agreed":true}` (false withdraws).
- Narrative: POST `/api/cases/{case_id}/narratives` with `{"text":"Synthetic incident narrative"}`.
- Upload: multipart fields `file`, `channel`, `type`; do not manually set multipart boundary.
- Use the exact Swagger schema for other request bodies. Never expose Supabase secret key in frontend.

## 6. Contract reconciliation — blockers for frontend
The original API_CONTRACT.md v1.0 P0 is broader than the MVP and must not be silently replaced. Agree changes with the team.

| Topic | Original contract | Current implementation | Action |
|---|---|---|---|
| Consent | Global consent resource, ID-based withdrawal | Case-specific boolean AI consent | Agree route and response shape; implement other purposes if needed |
| Narrative | text, input_mode, quick_tags | text only; extra fields forbidden | Adapt request or extend schema |
| Helper auth | Separate helper token | Existing authenticated helper JWT | Agree authentication flow |
| AI | Analyze request, jobs and assessment | Demo input and read-only analysis status | Implement actual AI workflow/result writer |
| Errors | Structured error object | FastAPI detail; some HTTP codes differ | Normalize error contract |
| Duplicate requests | Idempotency-Key required | Not implemented in inspected handlers | Implement idempotency |
| Full model | Additional entity/event/gap/task and safety/export/audit resources | Seven business tables | Assign remaining scope |

## 7. Security and test evidence
- Direct business-table access is denied to anon/authenticated roles by migration grants. RLS is enabled; privileged backend service role must enforce authorization itself.
- Private evidence bucket; owner-only upload/download; image validation, SHA-256 and six-image application-level cap.
- Invitation code/token hashes, expiry, revocation and attempt limit. The counter reserves attempts before code verification; it is not strictly a count of failed guesses.
- Local and online integration tests: 55/55 passed in each environment.
- Authentication: 7/7.
- Case Management: 9/9.
- Family Sharing: 8/8.
- Evidence and Deletion: 18/18.
- AI Input and Consent: 10/10.
- Data Cleanup: 3/3.
- Open risks: no independent Storage deletion verification; upload/delete and upload-limit races; no scheduled retention purge; partial PII masking (including unprocessed images); no live AI processing. Do not use real sensitive data.
- Verify CORS from the actual Vercel origin; verify end-to-end UI flows; do not treat passing API tests as proof of security.

## 8. Handover checklist
- Export live OpenAPI to backend/openapi.json; compare to original contract with frontend team.
- Confirm live schema, particularly accepted_helper_required. Do not rerun migration 003 blindly after manual repair.
- Keep SQL migrations synchronized with applied changes.
- Confirm requirements.txt and Python runtime build; protect environment variables and rotate any accidentally published secret.
- Completed: 55/55 integration tests against the deployed Render URL.
- Next: Frontend and AI integration, followed by end-to-end UI testing.
- Commit this document to the feature branch; open PR for team review, not automatic merge.
- Public-repository Render deployment may require manual redeploy on new commits.

## 9. Source references
- https://github.com/vynntk24411-creator/family-shield/blob/feature/backend-database/supabase/001_core_schema.sql
- https://github.com/vynntk24411-creator/family-shield/blob/feature/backend-database/supabase/003_invitation_security.sql
- https://github.com/vynntk24411-creator/family-shield/blob/feature/backend-database/supabase/004_ai_analysis.sql
- https://github.com/vynntk24411-creator/family-shield/blob/main/API_CONTRACT.md
- https://github.com/vynntk24411-creator/family-shield/tree/feature/backend-database/backend/app/routers
