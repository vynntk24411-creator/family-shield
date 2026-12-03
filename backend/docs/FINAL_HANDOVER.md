# Family Shield — Final technical handover

Date: 2026-12-01 | Scope: synthetic MVP | Baseline source: `3529934` (frontend), backend deployment `035cb9a` as reported.

## Product and operation
- [Production website](https://family-shield-demofamily-shield-dem.vercel.app/): one unified interface; legacy demo.html redirects home.
- [Swagger](https://family-shield-backend-xwgs.onrender.com/docs) / [Health](https://family-shield-backend-xwgs.onrender.com/api/health).
- [Repository branch](https://github.com/vynntk24411-creator/family-shield/tree/feature/ai-knowledge).
- Vercel HTML/CSS/JS → Render FastAPI → Supabase PostgreSQL/Auth/private Storage and VietAPI AI gateway. Model identifier `claude-sonnet-5.5` is a gateway alias, not independently verified provider identity.
- Demo accounts: owner@example.com (Bà Hoa), helper@example.com (Chị Lan). Passwords distributed privately. Use synthetic data only.

## Delivered scope
Prevention: create suspect case, select fixed fixture, consent, AI risk findings, evidence references and checklist. Recovery: immediate guidance before AI, create incident, upload evidence, analyze fixed recovery fixture, read and correct timeline. Family coordination: invitation acceptance, shared metadata access and revocation. Backend provides case CRUD/close, authentication, evidence storage, consent and analysis persistence.

## Acceptance status
| Tasks | Scope | Proposed status |
|---|---|---|
| 25–30 | Backend/database | Ready for team review |
| 31–37 | AI/knowledge | Synthetic MVP ready for review; limitations below |
| 43 | Repository/PR | Branch pushed; merge not confirmed |
| 44 | Integrated deployment | Production E2E 25/25 reported |
| 45 | Security/cost controls | Partial; key rotation deferred |
| 46 | Demo accounts and scenarios | Both accounts and OTP/Recovery flows tested |
| 47 | Documentation | README, A4, API contract and technical docs available |

Task grouping is based on prior project discussion, not a fresh item-by-item audit of the original task sheet.

## Security and limitations
Server-side secrets, CORS, consent, access control and quotas (configured 5 analyses/case, 30/day; direct development benchmarks bypass quota). Exact billing and concurrent quota behavior are not certified. Previously exposed keys have not been rotated; owner elected to defer rotation. Do not commit secrets or real customer data. Knowledge-base reviewer approval is pending in existing records; source availability does not equal approval. AI accepts only DEMO_OTP, DEMO_TRANSFER, DEMO_UNKNOWN, DEMO_RECOVERY; no arbitrary narratives or image analysis/OCR. Evidence images are stored, not interpreted by AI. Separate summary editing, automated SMS, case PDF export and real-data privacy are not validated. No guarantee of recovery. Public access without Vercel share link and PR merge remain unconfirmed.

## Documentation
- [Final test report](FINAL_TEST_REPORT.md)
- [Frontend integration](frontend_integration.md), [A4 guide](user_guide.pdf), [API contract](../../API_CONTRACT.md), [Backend README](../README.md)
- [Knowledge base](knowledge_base.md), [AI review](ai_final_review.md), [Release review](release_review.md), [Holdout audit](holdout_audit.md), [Evaluation reports](../evaluation/reports/)

## Release operation
Deploy only index.html, demo.js, demo.html to existing Vercel project. Backend runtime and SQL unchanged by unified UI. For runtime changes, review environment and migrations; follow backend README. Do not deploy entire repository to static hosting. Documentation-only changes need no manual redeployment. Team should confirm public access, review PR and approve final submission.

## Release Update - 2026-12-03

- Patch commit: 220c8d6.
- Free-text AI analysis implemented and verified on production.
- Server-side PII masking implemented and tested.
- Email-based family invitation links implemented.
- Shared AI summary cards implemented.
- Supabase migration 006 applied and verified.
- AI quota: 200 calls/day, 5 calls/case.
- Backend health check: PASS.
- Vercel production deployment: Ready.
- Unit tests: 37/37 PASS.
- Production E2E: 32/32 PASS.
- Remaining limitations: no OCR, no cross-channel entity graph,
  no collaborative task board, no incident PDF export.
- Regex-based PII masking does not guarantee complete detection.
- Dedicated secondary-scam production test remains unconfirmed.
- Exact Render deployment commit remains unconfirmed.
