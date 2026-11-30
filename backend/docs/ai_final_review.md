# AI final candidate — synthetic demo only

## Stage 3 audit (six DEV prevention examples)
- Completion 6/6; broad draft-label agreement 6/6; exact quotation/source ID 33/33; checklist nonempty 0/6; mean latency 11.415 s.
- PRE-007, PRE-008, PRE-013: requester/narrator confusion. PRE-015: unsupported self-claim, omitted loan request in actions. PRE-001: risk explanation partly supported by a different clause than quoted. No confirmed invented payment amount or contact number in these six outputs. Review is not an accuracy estimate.
- The evaluator merges normal and unclear categories into needs_check or insufficient_info. This is a coarse screening agreement, not three-class accuracy.

## Candidate guidance approval (new; default off)
Review these paraphrases and scope, then set AI_KB_GENERAL_APPROVED=true in backend/.env only after approval. Existing AI_KB_APPROVED must also be true. Sources checked via search 2026-11-30; verify full pages and suitability before team approval.
- KB04: verify payment request/recipient before transfer. https://mps.gov.vn/bai-viet/nang-cao-canh-giac-truoc-25-kich-ban-lua-dao-tren-khong-gian-mang-nam-2026-1788865614
- KB05: independently contact police when a purported authority requests money. https://mps.gov.vn/bai-viet/cong-an-phuong-kip-thoi-ngan-chan-vu-lua-dao-chuyen-200-trieu-dong-1794369614
- KB06: contact bank and police if suspected fraud after disclosing credentials or transferring funds. https://mps.gov.vn/bai-viet/canh-bao-thu-doan-gia-danh-co-quan-cong-an-gui-tin-nhan-phat-nguoi-kem-duong-link-gia-mao-de-lua-dao-chiem-doat-tai-san-1788945012
Reviewer / date: pending. Keyword rules are precautionary, not risk labels. No generated phone numbers.

## Testing
Run test_ai_final.py (offline); check_ai_final.py (one API integration call and up to nine DEV calls). Recovery checks are completion only; inspect events, requested actions, unknowns and summary manually. No HOLDOUT used or shipped in this package. Freeze prompt/model/rules and independently approve labels before a one-time HOLDOUT evaluation. Direct benchmarks bypass database quotas. Only fixed synthetic fixtures are accepted by deployed analyze endpoint; no user narratives or images transmitted. AI privacy, image/OCR, broader guidance, exact billing and real-data support are not validated. Do not expose actual customer data to gateway. Rotate previously disclosed Supabase secret and VietAPI keys before deployment.
