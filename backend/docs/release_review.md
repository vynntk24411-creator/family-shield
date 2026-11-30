# Family Shield — AI MVP release review

Model: VietAPI `claude-sonnet-5.5` (gateway alias). Synthetic text only.

## Verified development results (reported by developer)
- Backend: 55/55 local and online before AI changes.
- Final AI: 25/25 checks; 16 integration checks, 6 prevention draft-label matches, 3 recovery completion checks.
- DEV completion: 9/9; exact evidence quotes and source IDs: 39/39; nonempty checklists: 9/9; mean latency: 13.87 s.
- No fabricated amount or contact number observed in these nine samples. Semantic accuracy is not established.

## Remaining findings
- PRE-001 and INC-004: action extraction incomplete.
- PRE-007: overly cautious classification; draft mapping does not distinguish normal and unclear labels strictly.
- PRE-015 and INC-004: requester role under-extracted.
- INC-002: prioritize wallet/account protection in recovery guidance; no loss is not proof of safety.
- Some findings use a quote that supports only part of the interpretation. Exact-match validation is not semantic entailment.
- Checklist source approval is a human responsibility; source presence alone is not verification.

## Evaluation protocol
Freeze ai_service.py and ai_knowledge.py; evaluate five prevention and five recovery HOLDOUT text cases from Data Pack v3.0 once. No tuning on HOLDOUT. The 11 new-request HOLDOUT cases are outside the current endpoint's capability and excluded. Draft label agreement is not accuracy. Recovery requires manual event, action, and summary review. No OCR or real user data tested.

## Deployment / handover
- POST /api/cases/{case_id}/analyze with JWT, consent and synthetic_only=true. Only fixed fixture narratives DEMO_OTP, DEMO_TRANSFER, DEMO_UNKNOWN accepted.
- GET /api/cases/{case_id}/analysis; PATCH /api/cases/{case_id}/analysis/{analysis_id}/timeline/{index} with text.
- SQL migration 005 required; use server-only AI_API_KEY, AI_MODEL, AI_ENABLED, AI_KB_APPROVED, AI_KB_GENERAL_APPROVED. Rotate previously disclosed keys before deployment. Do not commit .env, secrets or raw logs.
- Re-run 55 backend checks on AI build before release; verify online AI endpoint separately. HOLDOUT and regression results pending.
- Provider privacy, production rate/cost limits, actual file deletion, OCR/PII, concurrent requests and real data integration not certified. Do not enable real data.
