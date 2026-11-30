# Knowledge base approval – synthetic MVP

Three official MoMo pages checked 2026-11-30. Candidate rules are paraphrases, not a claim of team approval. No generated contact numbers. Review source and applicability before setting AI_KB_APPROVED=true in backend/.env. Default false. Rules are deliberately limited, not comprehensive.

| Rule | Source | Candidate applicability |
|---|---|---|
| KB01 | [SRC09](https://www.momo.vn/hoi-dap/nhan-biet-dau-hieu-lua-dao-nhu-the-nao) | OTP/password verification |
| KB02 | [SRC10](https://www.momo.vn/hoi-dap/toi-bi-mat-tien-trong-tai-khoan-momo) | Suspected MoMo transaction incident |
| KB03 | [SRC-V2-04](https://www.momo.vn/huong-dan/huong-dan-gui-yeu-cau-ho-tro-bang-tinh-nang-tro-giup) | MoMo support |

Reviewer: pending. Approval date: pending. Other Data Pack sources and guidance remain draft; do not publish them as approved. Keyword selection provides precautions only, never determines risk. No guarantee of recovery.

check_ai.py uses up to seven live calls (one through the API quota, six directly through the offline development benchmark). Benchmark is not covered by database daily quota; do not expose as API. DEV cases only; HOLDOUT not included. Report is a draft-label comparison and requires manual review for semantic accuracy and hallucination.
