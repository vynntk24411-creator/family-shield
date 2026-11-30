# AI release review — synthetic demo only

## Frozen candidate results (before safety patch)
- HOLDOUT: 10/10 completion, 5/5 broad prevention draft agreement, 46/46 exact evidence references, 4/10 nonempty checklists, mean 11.124 s. All ten requester fields null. These are observed sample results, not accuracy.
- DEV: 25/25 checks, 9/9 completion. Backend 55/55 local and online before AI changes.
- The evaluator combines normal and unclear cases into overlapping risk categories; this does not measure three-class accuracy. Recovery has no approved classification labels.
- HOLDOUT cases are now development-visible; do not reuse them as independent validation of the new revision. Original hashes and report retained.

## Manual review
| Case | Finding |
|---|---|
| PRE-003 | Correct OTP warning; requester missing. |
| PRE-006 | Unverified relative; requester and checklist missing. A saved number does not establish successful verification. |
| PRE-010 | Ordinary repayment; unnecessary conditional fraud reporting advice. |
| PRE-014 | Missing context correctly identified; checklist empty; input is text describing an image, not image analysis. |
| PRE-017 | Amount discrepancy correctly retained; no checklist; uncertainty is not a mitigating signal. |
| INC-003 | Deposit and non-response captured; lack of legal proof is not mitigating evidence; guidance generic. |
| INC-007 | Dispute status captured; transaction support guidance not specific enough. |
| INC-010 | Wrong recipient recorded; no checklist. |
| INC-MC-004 | Unsupported inference that a small amount reduces risk; requester and checklist missing. |
| INC-MC-005 | Additional payment request recorded; critical checklist absent. |

## Safety patch
- Clarify requester role and action completeness in prompt. Do not treat amount or lack of confirmed loss as reducing fraud likelihood.
- Reject a narrow pattern of low-amount mitigation signals. This is not a comprehensive hallucination detector.
- Improve deterministic guidance routing, avoid KB06 for ordinary repayment without risk cues. Keyword-based guidance remains imperfect and conditional.
- New source-backed rules remain disabled until reviewer approval. Existing AI_KB_APPROVED and AI_KB_GENERAL_APPROVED must also be true.

## New sources for team approval
KB07 and KB09 — Ministry of Public Security, 04/09/2026: verify identity using a previously known number or in person; do not rely on payment screenshots or messages alone.
https://mps.gov.vn/bai-viet/phu-tho-canh-giac-thu-doan-dung-kich-ban-mao-danh-zalo-nguoi-quen-de-lua-dao-1788481818

KB08 — Ministry of Public Security, 06/02/2026: retain transfer evidence, contact bank for review, avoid additional fees demanded by strangers.
https://www.mps.gov.vn/bai-viet/canh-giac-thu-doan-lua-dao-va-quy-trinh-xu-ly-an-toan-khi-chuyen-nham-tien-qua-tai-khoan-1770361075

KB10 — MoMo support: request help via transaction detail for payment problems. Only used when MoMo is mentioned; not a general bank support link.
https://www.momo.vn/hoi-dap/khi-chuyen-tien-neu-gap-su-co-va-nguoi-nhan-khong-nhan-duoc-toi-phai-lam-sao

Reviewer/date: pending. Set AI_KB_RELEASE_APPROVED=true only after approval.

## Deployment requirements
- Run scripts/verify_release.py --live (historical suite: 55 backend checks; consolidated suite: 57 planned checks). The prior DEV and HOLDOUT reports are not overwritten. No independent benchmark of patched prompt claimed.
- Preserve existing SQL 005 and quota rules. Runtime changes only to ai_service.py and ai_knowledge.py.
- Rotate previously exposed Supabase secret and VietAPI API key; update server environment, verify backend after rotation. Never commit .env, keys or raw logs.
- Existing analyze endpoint supports DEMO_OTP, DEMO_TRANSFER and DEMO_UNKNOWN only. Does not transmit arbitrary narratives or images. Frontend must use fixed synthetic cases for demo; real data, OCR, model provider privacy and precise billing not validated.
- Recovery guidance still partial for non-MoMo pending transactions; do not invent provider-specific support links.
