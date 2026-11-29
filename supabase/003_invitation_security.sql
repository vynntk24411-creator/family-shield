
BEGIN;

ALTER TABLE public.invitations
ADD COLUMN failed_attempts INTEGER NOT NULL DEFAULT 0
CHECK (failed_attempts >= 0 AND failed_attempts <= 5);

ALTER TABLE public.invitations
ADD CONSTRAINT accepted_helper_required
CHECK (
    accepted_at IS NULL
    OR helper_user_id IS NOT NULL
);

CREATE INDEX idx_invitations_active_helper
ON public.invitations (case_id, helper_user_id)
WHERE revoked_at IS NULL
AND accepted_at IS NOT NULL;

COMMIT;
