# Final test report — Family Shield

Date: 2026-12-01. This report transcribes developer-supplied terminal results and summarizes historical repository reports. No new test execution is claimed.

| Suite | Result | Scope |
|---|---|---|
| Backend API historical | 55/55 local and online | Before AI changes; release_review.md |
| Release regression local | 57/57 reported | verify_release.py --live --recovery |
| Previous deployed UI | 22/22 | Before unified frontend |
| Unified production UI | 25/25 | Headless Chromium, production root URL |

## Final production evidence
Command (from backend, Windows PowerShell):
```powershell
.\.venv\Scripts\python.exe tests/browser/test_demo_live.py --url https://family-shield-demofamily-shield-dem.vercel.app/
```
The previous headed run stopped with TargetClosedError after login. Headless rerun passed. Credentials omitted. Log transcription:
```text
[PASS] Owner and helper log in on deployed UI
[PASS] Prevention entry opens real case workflow
[PASS] Create suspect through UI
[PASS] AI DEMO_OTP completed
[PASS] Result rendered
[PASS] Evidence rendered
[PASS] Persisted analysis readable
[PASS] OTP guidance shown
[PASS] Recovery guidance available from home before AI
[PASS] Create incident through UI
[PASS] Immediate Recovery guidance visible before AI
[PASS] Image preview visible
[PASS] Evidence metadata listed
[PASS] AI DEMO_RECOVERY completed
[PASS] Result rendered
[PASS] Evidence rendered
[PASS] Persisted analysis readable
[PASS] Recovery guidance rendered
[PASS] Timeline correction displayed
[PASS] Consent checkbox cleared
[PASS] Helper denied before acceptance
[PASS] Helper sees shared metadata
[PASS] Helper denied after revocation
[PASS] Single product URL
[PASS] Mobile width
[PASS] Cleanup synthetic case 204
[PASS] Cleanup synthetic case 204
UI E2E PASSED: 25 functional checks. Review cleanup lines above.
```
Two cleanup lines are separate from the 25 functional checks; HTTP 204 is not proof of physical deletion of every underlying object. Mobile width is not comprehensive device/accessibility testing. Mock test initially stopped after 14 passes due to Windows cp1252 decoding; explicit UTF-8 fix applied, user confirmed OK but complete local rerun log not supplied.

## AI evaluation history
See [release review](release_review.md) and [holdout audit](holdout_audit.md). Pre-safety-patch DEV: 9/9 completion, 6 prevention draft matches, 39/39 exact evidence references, 9/9 nonempty checklists. HOLDOUT: 10/10 completion, 5/5 broad prevention draft matches, 46/46 exact references, 4/10 nonempty checklists; requester null in all ten. These are sample observations, not accuracy or semantic entailment. HOLDOUT is now development-visible; no fresh independent post-patch benchmark. Historical files remain unchanged. Production E2E confirms two selected fixture workflows, not arbitrary AI inputs.

## Acceptance limits
No pooled pass count across overlapping suites. No independent security audit, load test, precise billing verification, OCR or real-data validation. Secret rotation deferred; public unauthenticated access and PR merge unconfirmed. Team review remains necessary.

## Production Validation - 2026-12-03

| Test category | Result |
|---|---|
| Unit testing | 37/37 PASS |
| Production E2E | 32/32 PASS |
| Backend health | PASS |
| Free-text AI analysis | PASS |
| PII masking before AI | PASS |
| Invitation link without User ID | PASS |
| Shared AI summary card | PASS |
| Access revocation | PASS |
| Prevention and Recovery regression | PASS |
| Mobile width | PASS |
| Synthetic case cleanup | 3/3 HTTP 204 |
| Daily quota configuration | 200 - verified |
| Per-case quota configuration | 5 - verified |

These results confirm functional behavior for the tested scenarios,
not general AI accuracy or complete PII protection.
