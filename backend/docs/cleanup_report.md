# Repository cleanup — Family Shield

## Scope

Source: uploaded `momo.zip`, `momo/family-shield/`. This is a structural cleanup of the backend and AI tooling, not a new AI release. `backend/app/`, `supabase/`, `index.html`, `API_CONTRACT.md`, `requirements.txt` and the original backend handover are byte-for-byte unchanged. Root README was updated only for paths, environment variables, demo accounts and explicit MVP limits.

## Consolidation

- `tests/unit/test_ai.py`: 22 release-patch tests plus 3 distinct legacy validation tests; overlapping Stage 1/3/Final tests removed.
- `tests/integration/backend_api.py`: unified local/remote backend runner; retains 55 checks and 2 older post-sharing authorization checks.
- `tests/integration/ai_api.py`: one local/remote runner, 16 checks, no benchmark or report overwrite.
- `evaluation/`: DEV and HOLDOUT datasets, historical reports and frozen hashes; no automatic HOLDOUT rerun.
- `scripts/verify_release.py`: offline by default; `--live` explicitly enables paid synthetic AI and backend integration; `--live --online` tests the deployed server.
- `docs/`: review records moved to one location; `backend/README.md` is the primary handover.
- `.env.example`: complete server variable template with no credentials.

## Verification

25/25 offline unit tests passed in the cleanup environment. Python syntax parsed for every delivered Python file. Source and SQL byte equality verified. No exact key/token/password values read from the uploaded `.env` were found in the delivered files. This is not a comprehensive secret or Git-history audit. The archive excludes `.git`, `.env`, `.venv`, logs, bytecode, and installation packages from previous stages.

Live integration tests were not executed in the cleanup environment (no credentials used; Supabase dependency not installed). The prior 164 checks and HOLDOUT metrics are historical evidence, not new test results. Run the live regression on your own demo environment before merging. The new expected full local run is 25 + 16 + 57 = 98 checks, if all pass.

The original HOLDOUT report was produced before the safety patch and is not an independent evaluation of current code. No AI prompt, API contract, database schema or model changes were made.

## Security

Your original ZIP contains `.env` and Git metadata. Do not publish it. Rotate previously disclosed keys; keep credentials server-side. The updater never reads, copies, removes or stages `.env` or `.git` content. It backs up affected source files outside the repository, and aborts before changing files if their contents differ from the uploaded snapshot.
